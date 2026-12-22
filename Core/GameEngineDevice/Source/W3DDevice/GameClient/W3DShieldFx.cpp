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
#include "Common/FramePacer.h"
#include "Common/GameUtility.h"
#include "Common/Player.h"
#include "Common/RandomValue.h"
#include "GameClient/ClientRandomValue.h"
#include "GameClient/Drawable.h"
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

// The mesh of an effect: rings around the direction of the hit, all of the same number of vertices.
constexpr const Int Segments = 24;
constexpr const Int CapRings = 9;			// without the first, a point
constexpr const Int SphereRings = 16;
constexpr const Int CapVertices = (CapRings + 1) * (Segments + 1);
constexpr const Int SphereVertices = (SphereRings + 1) * (Segments + 1);
constexpr const Int CapTriangles = CapRings * Segments * 2;
constexpr const Int SphereTriangles = SphereRings * Segments * 2;
constexpr const Real CapAngle = 1.4f;	// the shader fades out before

constexpr const Int MaxPerDraw = 24;	// effects in one draw
constexpr const Int MaxEffects = 512;
constexpr const Int MaxHitsPerObject = 6;

// The buffers count their vertices and indices in 16 bits.
static_assert(MaxPerDraw * SphereVertices < 0x10000, "too many vertices for a buffer");
static_assert(MaxPerDraw * SphereTriangles * 3 < 0x10000, "too many indices for a buffer");

// Life in logic frames (30 per second).
constexpr const Real Lifetime[] = { 20.0f, 34.0f, 36.0f };

constexpr const UnsignedInt ShieldColor = 0x00741AFF; // neon violet. The team colour magenta is FF00FF: this one has less than half its red.

DX8IndexBufferClass *makeIndices(Int rings, Int vertices)
{
	DX8IndexBufferClass *buffer = NEW_REF(DX8IndexBufferClass, (MaxPerDraw * rings * Segments * 6));
	DX8IndexBufferClass::WriteLockClass lock(buffer);
	UnsignedShort *ib = lock.Get_Index_Array();
	for (Int e = 0; e < MaxPerDraw; ++e)
	{
		for (Int r = 0; r < rings; ++r)
		{
			for (Int s = 0; s < Segments; ++s)
			{
				const Int a = e * vertices + r * (Segments + 1) + s;
				const Int b = a + Segments + 1;
				*ib++ = (UnsignedShort)a;
				*ib++ = (UnsignedShort)b;
				*ib++ = (UnsignedShort)(a + 1);
				*ib++ = (UnsignedShort)(a + 1);
				*ib++ = (UnsignedShort)b;
				*ib++ = (UnsignedShort)(b + 1);
			}
		}
	}
	return buffer;
}

void toOctahedral(const Vector3& v, Real& x, Real& y)
{
	const Real sum = fabs(v.X) + fabs(v.Y) + fabs(v.Z);
	x = v.X / sum;
	y = v.Y / sum;
	if (v.Z < 0.0f)
	{
		const Real ox = x;
		x = (1.0f - fabs(y)) * (ox >= 0.0f ? 1.0f : -1.0f);
		y = (1.0f - fabs(ox)) * (y >= 0.0f ? 1.0f : -1.0f);
	}
}

} // namespace

//-------------------------------------------------------------------------------------------------
W3DShieldFx::W3DShieldFx() :
	m_capIndices(nullptr),
	m_sphereIndices(nullptr)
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
	REF_PTR_RELEASE(m_capIndices);
	REF_PTR_RELEASE(m_sphereIndices);
}

//-------------------------------------------------------------------------------------------------
void W3DShieldFx::ReAcquireResources()
{
	ReleaseResources();
	m_capIndices = makeIndices(CapRings, CapVertices);
	m_sphereIndices = makeIndices(SphereRings, SphereVertices);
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
	// Around the box with room for its corners.
	effect.radius.Set(extentX * 1.30f + 1.0f, extentY * 1.35f + 1.0f, height * 0.75f + 1.5f);
	// Not flatter than this: the box of a helicopter is only as wide as its hull.
	const Real least = max(effect.radius.X, effect.radius.Y) * 0.6f;
	effect.radius.X = max(effect.radius.X, least);
	effect.radius.Y = max(effect.radius.Y, least);
	effect.centerHeight = height * 0.5f;
	effect.transform = *obj->getDrawable()->getTransformMatrix();

	// Where it lands: on the side of the attacker, a little scattered so that a burst does not draw into
	// one comb. Client random numbers: the logic does not use these.
	Vector3 dir(GameClientRandomValueReal(-1.0f, 1.0f), GameClientRandomValueReal(-1.0f, 1.0f), 0.8f);
	if (attacker != nullptr && attacker != obj)
	{
		Vector3 from(attacker->getPosition()->x - obj->getPosition()->x,
			attacker->getPosition()->y - obj->getPosition()->y,
			attacker->getPosition()->z - obj->getPosition()->z);
		if (from.Length2() > 1.0f)
		{
			from.Normalize();
			Vector3 local;
			Matrix3D::Inverse_Rotate_Vector(effect.transform, from, &local);
			dir = local;
			dir.Z = max(dir.Z, 0.0f) + 0.15f; // above the ground
			dir.X += GameClientRandomValueReal(-0.28f, 0.28f);
			dir.Y += GameClientRandomValueReal(-0.28f, 0.28f);
			dir.Z += GameClientRandomValueReal(-0.10f, 0.28f);
		}
	}
	dir.Normalize();
	effect.direction = dir;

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
			if (effect.startFrame - other.startFrame <= 2 && Vector3::Dot_Product(other.direction, dir) > 0.7f)
			{
				other.strength = min(other.strength + strength * 0.3f, 1.0f);
				return;
			}
			if (count++ == 0)
				oldest = i;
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
}

//-------------------------------------------------------------------------------------------------
void W3DShieldFx::render( RenderInfoClass &rinfo )
{
	if (m_effects.empty() || m_capIndices == nullptr || m_sphereIndices == nullptr)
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

	for (Int pass = 0; pass < 2; ++pass)
	{
		const Bool cap = pass == 0;
		const Int rings = cap ? CapRings : SphereRings;
		const Int vertices = cap ? CapVertices : SphereVertices;
		const Int triangles = cap ? CapTriangles : SphereTriangles;
		const Real angleStep = (cap ? CapAngle : PI) / rings;

		size_t next = 0;
		while (next < m_effects.size())
		{
			// The effects of this draw.
			const Effect *batch[MaxPerDraw];
			Int count = 0;
			for (; next < m_effects.size() && count < MaxPerDraw; ++next)
			{
				const Effect& effect = m_effects[next];
				if ((effect.kind == KIND_HIT) != cap)
					continue;
				if (rinfo.Camera.Cull_Sphere(SphereClass(effect.transform.Get_Translation(), effect.radius.Length() * 1.5f + effect.centerHeight)))
					continue;
				batch[count++] = &effect;
			}
			if (count == 0)
				continue;

			DynamicVBAccessClass vb(BUFFER_TYPE_DYNAMIC_DX8, dynamic_vertex_format, count * vertices);
			{
				DynamicVBAccessClass::WriteLockClass lock(&vb);
				VertexFormatXYZNDUV2 *v = lock.Get_Formatted_Vertex_Array();
				for (Int e = 0; e < count; ++e)
				{
					const Effect& effect = *batch[e];
					const Real age = ((Real)(frame - effect.startFrame) + phase) / Lifetime[effect.kind];
					// Broken combs fly apart, fast at first.
					const Real scale = effect.kind == KIND_BREAK ? 1.0f + 0.35f * (1.0f - (1.0f - age) * (1.0f - age)) : 1.0f;
					const Vector3 radius = effect.radius * scale;

					Vector3 hitWorld;
					Matrix3D::Rotate_Vector(effect.transform, effect.direction, &hitWorld);
					Real hitX, hitY;
					toOctahedral(hitWorld, hitX, hitY);
					const UnsignedInt color = ((UnsignedInt)(effect.strength * 255.0f) << 24) | ShieldColor;

					const Vector3& z = effect.direction;
					const Vector3 up = fabs(z.Z) > 0.95f ? Vector3(1.0f, 0.0f, 0.0f) : Vector3(0.0f, 0.0f, 1.0f);
					Vector3 x, y;
					Vector3::Cross_Product(up, z, &x);
					x.Normalize();
					Vector3::Cross_Product(z, x, &y);

					for (Int r = 0; r <= rings; ++r)
					{
						const Real away = sinf(r * angleStep);
						const Real along = cosf(r * angleStep);
						for (Int s = 0; s <= Segments; ++s)
						{
							const Real around = (s % Segments) * (2.0f * PI / Segments);
							const Vector3 dir = z * along + x * (away * cosf(around)) + y * (away * sinf(around));
							const Vector3 local(dir.X * radius.X, dir.Y * radius.Y, dir.Z * radius.Z + effect.centerHeight);
							Vector3 pos, normal;
							Matrix3D::Transform_Vector(effect.transform, local, &pos);
							Matrix3D::Rotate_Vector(effect.transform, dir, &normal);
							v->x = pos.X;
							v->y = pos.Y;
							v->z = pos.Z;
							v->nx = normal.X;
							v->ny = normal.Y;
							v->nz = normal.Z;
							v->diffuse = color;
							v->u1 = hitX;
							v->v1 = hitY;
							v->u2 = age;
							v->v2 = (Real)effect.kind;
							++v;
						}
					}
				}
			}

			Renderer::Set_Index_Buffer(cap ? m_capIndices : m_sphereIndices, 0);
			Renderer::Set_Vertex_Buffer(vb);
			Renderer::Begin_Shields();
			Renderer::Draw_Triangles(0, count * triangles, 0, count * vertices);
			Renderer::End_Shields();
		}
	}
}
