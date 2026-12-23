/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2025 Electronic Arts Inc.
**
**	This program is free software: you can redistribute it and/or modify
**	it under the terms of the GNU General Public License as published by
**	the Free Software Foundation, either version 3 of the License, or
**	(at your option) any later version.
**
**	This program is distributed in the hope that it will be useful,
**	but WITHOUT ANY WARRANTY; without even the implied warranty of
**	MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
**	GNU General Public License for more details.
**
**	You should have received a copy of the GNU General Public License
**	along with this program.  If not, see <http://www.gnu.org/licenses/>.
*/

// FILE: W3DShieldFx.cpp //////////////////////////////////////////////////////////////////////////
// TheSuperHackers @feature Judgement 22/12/2026 Energy shields: hits, break and power failure (W3DShieldFx.h).

#include "Lib/BaseType.h"
#include "WWLib/always.h"
#include "W3DDevice/GameClient/W3DShieldFx.h"
#include "Common/AudioEventRTS.h"
#include "Common/FramePacer.h"
#include "Common/GameAudio.h"
#include "Common/GameUtility.h"
#include "Common/Player.h"
#include "Common/RandomValue.h"
#include "GameClient/ClientRandomValue.h"
#include "GameClient/Drawable.h"
#include "GameClient/EnergyColour.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "WW3D2/Renderer.h"
#include "WW3D2/camera.h"
#include "WW3D2/indexbuffer.h"
#include "WW3D2/rinfo.h"
#include "WW3D2/sortingrenderer.h"
#include "WW3D2/vertexbuffer.h"

ShieldEffects *TheShieldEffects = nullptr;

namespace
{

// The mesh of an effect: a bent wall in front of the unit.
constexpr const Int Columns = 20;
constexpr const Int Rows = 6;
constexpr const Int WallVertices = (Columns + 1) * (Rows + 1);
constexpr const Int WallTriangles = Columns * Rows * 2;
constexpr const Real WallAngle = 1.10f;		// the wall reaches this far to each side (radians)
constexpr const Real CombsAcross = 9.0f;	// at least: the combs of a tank are bigger than those of a soldier
constexpr const Real LargestComb = 3.4f;	// but not bigger than this, a big unit has more of them

constexpr const Int MaxPerDraw = 64;	// effects in one draw
constexpr const Int MaxEffects = 512;
constexpr const Int MaxHitsPerObject = 5;

// The buffers count their vertices and indices in 16 bits.
static_assert(MaxPerDraw * WallVertices < 0x10000, "too many vertices for a buffer");
static_assert(MaxPerDraw * WallTriangles * 3 < 0x10000, "too many indices for a buffer");

// Life in logic frames (30 per second).
constexpr const Real Lifetime[] = { 20.0f, 34.0f, 36.0f };

// Sounds, one per kind (GameData/Judgement/SoundEffects/Mercer.ini).
constexpr const char *const SoundName[] = { "JGShieldHit", "JGShieldBreak", "JGShieldOff" };
constexpr const UnsignedInt HitSoundGap = 6;	// frames between two hits of one object that one hears

// Kinds of the shader beyond W3DShieldFx::Kind.
constexpr const Real OlderHit = 3.0f;

} // namespace

//-------------------------------------------------------------------------------------------------
W3DShieldFx::W3DShieldFx() :
	m_indices(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
W3DShieldFx::~W3DShieldFx()
{
	ReleaseResources();
}

//-------------------------------------------------------------------------------------------------
void W3DShieldFx::init()
{
	ReAcquireResources();
}

//-------------------------------------------------------------------------------------------------
void W3DShieldFx::reset()
{
	m_effects.clear();
}

//-------------------------------------------------------------------------------------------------
void W3DShieldFx::ReleaseResources()
{
	REF_PTR_RELEASE(m_indices);
}

//-------------------------------------------------------------------------------------------------
void W3DShieldFx::ReAcquireResources()
{
	ReleaseResources();
	m_indices = NEW_REF(DX8IndexBufferClass, (MaxPerDraw * WallTriangles * 3));
	DX8IndexBufferClass::WriteLockClass lock(m_indices);
	UnsignedShort *ib = lock.Get_Index_Array();
	for (Int e = 0; e < MaxPerDraw; ++e)
	{
		for (Int r = 0; r < Rows; ++r)
		{
			for (Int s = 0; s < Columns; ++s)
			{
				const Int a = e * WallVertices + r * (Columns + 1) + s;
				const Int b = a + Columns + 1;
				*ib++ = (UnsignedShort)a;
				*ib++ = (UnsignedShort)b;
				*ib++ = (UnsignedShort)(a + 1);
				*ib++ = (UnsignedShort)(a + 1);
				*ib++ = (UnsignedShort)b;
				*ib++ = (UnsignedShort)(b + 1);
			}
		}
	}
}

//-------------------------------------------------------------------------------------------------
/** Only what the player at this screen sees: not in the fog, not a hidden unit (stealth, inside a transport). */
//-------------------------------------------------------------------------------------------------
Bool W3DShieldFx::isSeen( const Object *obj ) const
{
	const Drawable *draw = obj->getDrawable();
	if (draw == nullptr || draw->isDrawableEffectivelyHidden())
		return FALSE;
	const Player *player = rts::getObservedOrLocalPlayer();
	return player == nullptr || obj->getShroudedStatus(player->getPlayerIndex()) <= OBJECTSHROUD_PARTIAL_CLEAR;
}

//-------------------------------------------------------------------------------------------------
void W3DShieldFx::reportHit( const Object *obj, const Object *attacker, Real strength )
{
	add(obj, attacker, KIND_HIT, clamp(0.45f, 0.45f + strength * 3.0f, 1.0f));
}

//-------------------------------------------------------------------------------------------------
void W3DShieldFx::reportBreak( const Object *obj, const Object *attacker )
{
	add(obj, attacker, KIND_BREAK, 1.0f);
}

//-------------------------------------------------------------------------------------------------
void W3DShieldFx::reportCollapse( const Object *obj )
{
	add(obj, nullptr, KIND_COLLAPSE, 1.0f);
}

//-------------------------------------------------------------------------------------------------
void W3DShieldFx::add( const Object *obj, const Object *attacker, Kind kind, Real strength )
{
	if (!isSeen(obj))
		return;

	const GeometryInfo& geom = obj->getGeometryInfo();
	const Real extentX = max(geom.getMajorRadius(), 2.0f);
	const Real extentY = geom.getGeomType() == GEOMETRY_BOX ? max(geom.getMinorRadius(), 2.0f) : extentX;
	const Real height = max(geom.getMaxHeightAbovePosition(), 4.0f);

	Effect effect;
	effect.object = obj->getID();
	effect.kind = kind;
	effect.startFrame = TheGameLogic->getFrame();
	effect.strength = strength;
	effect.newest = TRUE;
	effect.heard = TRUE;
	effect.colour = packEnergyColour(obj->getIndicatorColor());
	// In front of the unit, whatever side the hit came from: the shield protects from all sides, but it is
	// drawn only here (wish of the player: not all around the unit).
	effect.reach = extentX * 1.30f + 2.0f;
	effect.halfWidth = max(extentY * 1.30f + 1.0f, effect.reach * 0.55f);
	effect.height = height * 1.20f + 2.0f;
	effect.foot = obj->isAboveTerrain() ? -height * 0.15f : 0.0f;
	effect.transform = *obj->getDrawable()->getTransformMatrix();

	// Where it lands on the wall: on the side of the attacker, a little scattered so that a burst does not
	// draw into one comb. Client random numbers: the logic does not use these.
	effect.hitAcross = GameClientRandomValueReal(-0.35f, 0.35f);
	effect.hitUp = GameClientRandomValueReal(0.30f, 0.65f);
	if (attacker != nullptr && attacker != obj)
	{
		const Vector3 from(attacker->getPosition()->x - obj->getPosition()->x,
			attacker->getPosition()->y - obj->getPosition()->y, 0.0f);
		if (from.Length2() > 1.0f)
		{
			Vector3 local;
			Matrix3D::Inverse_Rotate_Vector(effect.transform, from, &local);
			effect.hitAcross += clamp(-0.55f, atan2f(local.Y, local.X) / WallAngle, 0.55f);
		}
	}

	if (kind == KIND_HIT)
	{
		// Machine guns and beams hit many times a second: a hit right after another at the same place
		// makes that one stronger, and an object has only a few at once (the oldest gives way).
		Int count = 0;
		size_t oldest = 0;
		for (size_t i = 0; i < m_effects.size(); ++i)
		{
			Effect& other = m_effects[i];
			if (other.object != effect.object || other.kind != KIND_HIT)
				continue;
			if (effect.startFrame - other.startFrame <= 2 && fabs(other.hitAcross - effect.hitAcross) < 0.3f)
			{
				other.strength = min(other.strength + strength * 0.3f, 1.0f);
				return;
			}
			if (other.heard && effect.startFrame - other.startFrame < HitSoundGap)
				effect.heard = FALSE;
			if (count++ == 0)
				oldest = i;
			other.newest = FALSE;	// the faint wall behind the hit only once
		}
		if (count >= MaxHitsPerObject)
			m_effects.erase(m_effects.begin() + oldest);
	}
	else
	{
		// The whole shield goes: its hits go with it.
		for (size_t i = m_effects.size(); i-- > 0;)
		{
			if (m_effects[i].object == effect.object)
				m_effects.erase(m_effects.begin() + i);
		}
	}

	if (m_effects.size() >= MaxEffects)
		m_effects.erase(m_effects.begin());
	m_effects.push_back(effect);

	if (effect.heard && TheAudio != nullptr)
	{
		AudioEventRTS sound(SoundName[kind], obj->getPosition());
		TheAudio->addAudioEvent(&sound);
	}
}

//-------------------------------------------------------------------------------------------------
void W3DShieldFx::render( RenderInfoClass &rinfo )
{
	if (m_effects.empty() || m_indices == nullptr)
		return;

	const UnsignedInt frame = TheGameLogic->getFrame();
	const Real phase = TheFramePacer->getLogicFramePhase();

	// Age them, follow the units.
	size_t kept = 0;
	for (size_t i = 0; i < m_effects.size(); ++i)
	{
		Effect& effect = m_effects[i];
		if (frame < effect.startFrame || (Real)(frame - effect.startFrame) + phase >= Lifetime[effect.kind])
			continue;
		if (const Object *obj = TheGameLogic->findObjectByID(effect.object))
		{
			if (!isSeen(obj))
				continue;
			effect.transform = *obj->getDrawable()->getTransformMatrix();
		}
		if (kept != i)
			m_effects[kept] = effect;
		++kept;
	}
	m_effects.resize(kept);
	if (m_effects.empty())
		return;

	SortingRendererClass::Flush();	// the particles behind them first

	// The vertices are in world space.
	Matrix4x4 identity(true);
	Matrix3D view;
	rinfo.Camera.Get_View_Matrix(&view);
	Renderer::Set_Transform(RenderTransform_World, identity);
	Renderer::Set_Transform(RenderTransform_View, view);

	size_t next = 0;
	while (next < m_effects.size())
	{
		// The effects of this draw.
		const Effect *batch[MaxPerDraw];
		Int count = 0;
		for (; next < m_effects.size() && count < MaxPerDraw; ++next)
		{
			const Effect& effect = m_effects[next];
			if (rinfo.Camera.Cull_Sphere(SphereClass(effect.transform.Get_Translation(), (effect.reach + effect.halfWidth + effect.height) * 1.5f)))
				continue;
			batch[count++] = &effect;
		}
		if (count == 0)
			continue;

		DynamicVBAccessClass vb(BUFFER_TYPE_DYNAMIC_DX8, dynamic_vertex_format, count * WallVertices);
		{
			DynamicVBAccessClass::WriteLockClass lock(&vb);
			VertexFormatXYZNDUV2 *v = lock.Get_Formatted_Vertex_Array();
			for (Int e = 0; e < count; ++e)
			{
				const Effect& effect = *batch[e];
				const Real age = ((Real)(frame - effect.startFrame) + phase) / Lifetime[effect.kind];
				// Broken combs fly apart, fast at first.
				const Real scale = effect.kind == KIND_BREAK ? 1.0f + 0.30f * (1.0f - (1.0f - age) * (1.0f - age)) : 1.0f;
				const Real kind = effect.kind == KIND_HIT && !effect.newest ? OlderHit : (Real)effect.kind;
				const Real kindAndColour = kind + 8.0f * effect.colour;

				// The wall in combs: as wide as it is long along its bend, about.
				const Real comb = min(effect.halfWidth * WallAngle / (CombsAcross * 0.5f), LargestComb);
				const Real halfCombs = effect.halfWidth * WallAngle / comb;
				const Real upCombs = min(effect.height / comb, 25.0f);

				for (Int r = 0; r <= Rows; ++r)
				{
					const Real up = (Real)r / Rows;
					const Real lean = cosf(up * 0.60f);	// the top bends back towards the unit
					for (Int s = 0; s <= Columns; ++s)
					{
						const Real across = (Real)s / Columns * 2.0f - 1.0f;
						const Real angle = across * WallAngle;
						const Vector3 local(effect.reach * cosf(angle) * lean * scale,
							effect.halfWidth * 1.12f * sinf(angle) * lean * scale,
							effect.foot + effect.height * up * scale);
						Vector3 pos;
						Matrix3D::Transform_Vector(effect.transform, local, &pos);
						v->x = pos.X;
						v->y = pos.Y;
						v->z = pos.Z;
						v->nx = effect.hitAcross * halfCombs;
						v->ny = effect.hitUp * upCombs;
						v->nz = halfCombs;
						v->diffuse = ((UnsignedInt)(effect.strength * 255.0f) << 24)
							| ((UnsignedInt)((across * 0.5f + 0.5f) * 255.0f) << 16)
							| ((UnsignedInt)(up * 255.0f) << 8)
							| (UnsignedInt)(upCombs * 10.0f + 0.5f);
						v->u1 = across * halfCombs;
						v->v1 = up * upCombs;
						v->u2 = age;
						v->v2 = kindAndColour;
						++v;
					}
				}
			}
		}

		Renderer::Set_Index_Buffer(m_indices, 0);
		Renderer::Set_Vertex_Buffer(vb);
		Renderer::Begin_Energy(Renderer::EnergyEffect::Shield);
		Renderer::Draw_Triangles(0, count * WallTriangles, 0, count * WallVertices);
		Renderer::End_Energy();
	}
}
