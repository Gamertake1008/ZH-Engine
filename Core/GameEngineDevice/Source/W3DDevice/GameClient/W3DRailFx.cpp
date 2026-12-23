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

// FILE: W3DRailFx.cpp ////////////////////////////////////////////////////////////////////////////
// TheSuperHackers @feature Judgement 23/12/2026 The beam of a railgun (W3DRailFx.h).

#include "Lib/BaseType.h"
#include "WWLib/always.h"
#include "W3DDevice/GameClient/W3DRailFx.h"
#include "Common/FramePacer.h"
#include "Common/GameUtility.h"
#include "Common/Player.h"
#include "Common/RandomValue.h"
#include "GameClient/ClientRandomValue.h"
#include "GameClient/Display.h"
#include "GameClient/EnergyColour.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/PartitionManager.h"
#include "WW3D2/Renderer.h"
#include "WW3D2/camera.h"
#include "WW3D2/indexbuffer.h"
#include "WW3D2/rinfo.h"
#include "WW3D2/sortingrenderer.h"
#include "WW3D2/vertexbuffer.h"

RailEffects *TheRailEffects = nullptr;

namespace
{

constexpr const Real Lifetime = 34.0f;			// logic frames (30 per second)
constexpr const Int BeamPieces = 8;					// per half of the beam: it faces the camera all along
constexpr const Real BeamReach = 6.5f;			// the quad is so many beam widths wide to each side
constexpr const Int MaxQuadsPerDraw = 2048;
constexpr const size_t MaxBeams = 256;

// Kinds of the shader.
constexpr const Real KindBeam = 0.0f;
constexpr const Real KindFlash = 1.0f;
constexpr const Real KindRing = 2.0f;

// The buffers count their vertices in 16 bits.
static_assert(MaxQuadsPerDraw * 4 < 0x10000, "too many vertices for a buffer");

inline Vector3 toVector3( const Coord3D& pos ) { return Vector3(pos.x, pos.y, pos.z); }

/// The plane of a ring around the beam. It leans towards the camera: from the side one would only see its edge.
void getRingPlane( const Vector3& direction, const Vector3& toEye, Vector3& right, Vector3& up )
{
	Vector3 normal = direction * (Vector3::Dot_Product(direction, toEye) < 0.0f ? -1.0f : 1.0f) + toEye * 0.55f;
	normal.Normalize();
	const Vector3 helper = fabs(normal.Z) < 0.9f ? Vector3(0.0f, 0.0f, 1.0f) : Vector3(1.0f, 0.0f, 0.0f);
	Vector3::Cross_Product(normal, helper, &right);
	right.Normalize();
	Vector3::Cross_Product(right, normal, &up);
}

} // namespace

//-------------------------------------------------------------------------------------------------
W3DRailFx::W3DRailFx() :
	m_indices(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
W3DRailFx::~W3DRailFx()
{
	ReleaseResources();
}

//-------------------------------------------------------------------------------------------------
void W3DRailFx::init()
{
	ReAcquireResources();
}

//-------------------------------------------------------------------------------------------------
void W3DRailFx::reset()
{
	m_beams.clear();
}

//-------------------------------------------------------------------------------------------------
void W3DRailFx::ReleaseResources()
{
	REF_PTR_RELEASE(m_indices);
}

//-------------------------------------------------------------------------------------------------
void W3DRailFx::ReAcquireResources()
{
	ReleaseResources();
	m_indices = NEW_REF(DX8IndexBufferClass, (MaxQuadsPerDraw * 6));
	DX8IndexBufferClass::WriteLockClass lock(m_indices);
	UnsignedShort *ib = lock.Get_Index_Array();
	for (Int q = 0; q < MaxQuadsPerDraw; ++q)
	{
		const Int a = q * 4;
		*ib++ = (UnsignedShort)a;
		*ib++ = (UnsignedShort)(a + 1);
		*ib++ = (UnsignedShort)(a + 2);
		*ib++ = (UnsignedShort)(a + 2);
		*ib++ = (UnsignedShort)(a + 1);
		*ib++ = (UnsignedShort)(a + 3);
	}
}

//-------------------------------------------------------------------------------------------------
void W3DRailFx::reportShot( const RailShot& shot )
{
	// The player at this screen sees it when either end of it is out of the fog. It gives away nothing else:
	// a hidden gun shows itself with its shot anyway.
	if (const Player *player = rts::getObservedOrLocalPlayer())
	{
		const Int index = player->getPlayerIndex();
		if (ThePartitionManager->getShroudStatusForPlayer(index, &shot.muzzle) != CELLSHROUD_CLEAR
			&& ThePartitionManager->getShroudStatusForPlayer(index, &shot.aim) != CELLSHROUD_CLEAR)
			return;
	}

	Beam beam;
	beam.startFrame = TheGameLogic->getFrame();
	beam.points[0] = toVector3(shot.muzzle);
	beam.points[1] = toVector3(shot.aim);
	beam.points[2] = toVector3(shot.end);
	beam.width = shot.width;
	const Color colour = shot.shooter->getIndicatorColor();
	beam.colour = packEnergyColour(colour);
	beam.turn = GameClientRandomValueReal(0.0f, 1.0f);	// the logic does not use these random numbers
	beam.stopped = shot.stopped;
	beam.markCount = 0;
	beam.marks[beam.markCount++] = { beam.points[0], 0.8f };
	for (Int i = 0; i < shot.hitCount; ++i)
		beam.marks[beam.markCount++] = { toVector3(shot.hits[i]), shot.strengths[i] };

	if (m_beams.size() >= MaxBeams)
		m_beams.erase(m_beams.begin());
	m_beams.push_back(beam);

	// It lights up what is around it, for a moment.
	const RGBColor light = getEnergyLight(colour, 0.55f);
	for (Int i = 0; i < beam.markCount; ++i)
	{
		Coord3D pos;
		pos.set(beam.marks[i].pos.X, beam.marks[i].pos.Y, beam.marks[i].pos.Z + 4.0f);
		TheDisplay->createLightPulse(&pos, &light, 1.0f, (30.0f + 25.0f * shot.width) * (0.5f + 0.5f * beam.marks[i].strength), 1, 11);
	}
}

//-------------------------------------------------------------------------------------------------
void W3DRailFx::addQuad( const Vector3& middle, const Vector3& right, const Vector3& up, Real kind, Real colour, Real age, Real strength, Real turn )
{
	for (Int i = 0; i < 4; ++i)
	{
		const Real x = (i & 1) ? 1.0f : -1.0f;
		const Real y = (i & 2) ? 1.0f : -1.0f;
		VertexFormatXYZNDUV2 v;
		const Vector3 pos = middle + right * x + up * y;
		v.x = pos.X;
		v.y = pos.Y;
		v.z = pos.Z;
		v.nx = 0.0f;
		v.ny = turn;
		v.nz = 0.0f;
		v.diffuse = ((UnsignedInt)(clamp(0.0f, strength, 1.0f) * 255.0f) << 24) | 0x00FFFFFF;
		v.u1 = x;
		v.v1 = y;
		v.u2 = age;
		v.v2 = kind + 8.0f * colour;
		m_vertices.push_back(v);
	}
}

//-------------------------------------------------------------------------------------------------
void W3DRailFx::addBeam( const Beam& beam, Real age, const Vector3& eye )
{
	const Real lengths[2] = { (beam.points[1] - beam.points[0]).Length(), (beam.points[2] - beam.points[1]).Length() };
	const Real length = lengths[0] + lengths[1];
	if (length < 0.1f)
		return;

	const Real reach = beam.width * BeamReach;
	Vector3 edges[2];			// the last two points across the beam
	Real edgeWay = 0.0f;
	Bool hasEdge = FALSE;
	Real way = 0.0f;
	for (Int half = 0; half < 2; ++half)
	{
		if (lengths[half] < 0.1f)
			continue;
		const Vector3 step = (beam.points[half + 1] - beam.points[half]) * (1.0f / BeamPieces);
		Vector3 direction = step;
		direction.Normalize();
		for (Int i = hasEdge ? 1 : 0; i <= BeamPieces; ++i)
		{
			const Vector3 pos = beam.points[half] + step * (Real)i;
			Vector3 side;
			Vector3::Cross_Product(direction, eye - pos, &side);
			side.Normalize();
			const Vector3 now[2] = { pos - side * reach, pos + side * reach };
			const Real nowWay = way + lengths[half] * i / BeamPieces;
			if (hasEdge)
			{
				for (Int k = 0; k < 4; ++k)
				{
					VertexFormatXYZNDUV2 v;
					const Vector3& corner = k < 2 ? edges[k] : now[k - 2];
					v.x = corner.X;
					v.y = corner.Y;
					v.z = corner.Z;
					v.nx = beam.width;
					v.ny = beam.turn;
					v.nz = beam.stopped ? length : -length;
					v.diffuse = 0xFFFFFFFF;
					v.u1 = k < 2 ? edgeWay : nowWay;
					v.v1 = (k & 1) ? reach : -reach;
					v.u2 = age;
					v.v2 = KindBeam + 8.0f * beam.colour;
					m_vertices.push_back(v);
				}
			}
			edges[0] = now[0];
			edges[1] = now[1];
			edgeWay = nowWay;
			hasEdge = TRUE;
		}
		way += lengths[half];
	}
}

//-------------------------------------------------------------------------------------------------
void W3DRailFx::flush()
{
	size_t next = 0;
	while (next < m_vertices.size())
	{
		const Int count = (Int)min(m_vertices.size() - next, (size_t)MaxQuadsPerDraw * 4);
		DynamicVBAccessClass vb(BUFFER_TYPE_DYNAMIC_DX8, dynamic_vertex_format, count);
		{
			DynamicVBAccessClass::WriteLockClass lock(&vb);
			memcpy(lock.Get_Formatted_Vertex_Array(), &m_vertices[next], count * sizeof(VertexFormatXYZNDUV2));
		}
		Renderer::Set_Index_Buffer(m_indices, 0);
		Renderer::Set_Vertex_Buffer(vb);
		Renderer::Begin_Energy(Renderer::EnergyEffect::Rail);
		Renderer::Draw_Triangles(0, count / 2, 0, count);
		Renderer::End_Energy();
		next += count;
	}
	m_vertices.clear();
}

//-------------------------------------------------------------------------------------------------
void W3DRailFx::render( RenderInfoClass &rinfo )
{
	if (m_beams.empty() || m_indices == nullptr)
		return;

	const UnsignedInt frame = TheGameLogic->getFrame();
	const Real phase = TheFramePacer->getLogicFramePhase();
	const Matrix3D& camera = rinfo.Camera.Get_Transform();
	const Vector3 eye = camera.Get_Translation();
	const Vector3 right = camera.Get_X_Vector();
	const Vector3 up = camera.Get_Y_Vector();

	size_t kept = 0;
	for (size_t i = 0; i < m_beams.size(); ++i)
	{
		const Beam beam = m_beams[i];
		const Real age = frame < beam.startFrame ? 1.0f : ((Real)(frame - beam.startFrame) + phase) / Lifetime;
		if (age >= 1.0f)
			continue;
		m_beams[kept++] = beam;

		const Vector3 middle = (beam.points[0] + beam.points[2]) * 0.5f;
		if (rinfo.Camera.Cull_Sphere(SphereClass(middle, (beam.points[2] - beam.points[0]).Length() * 0.5f + beam.width * 20.0f)))
			continue;

		addBeam(beam, age, eye);

		Vector3 direction = beam.points[1] - beam.points[0];
		if (direction.Length2() < 0.01f)
			continue;
		direction.Normalize();
		for (Int k = 0; k < beam.markCount; ++k)
		{
			const Mark& mark = beam.marks[k];
			const Real size = beam.width * (4.0f + 6.0f * mark.strength);
			Vector3 toEye = eye - mark.pos;
			toEye.Normalize();
			Vector3 ringRight, ringUp;
			getRingPlane(direction, toEye, ringRight, ringUp);
			addQuad(mark.pos, ringRight * size * 1.3f, ringUp * size * 1.3f, KindRing, beam.colour, age, mark.strength, beam.turn + 0.37f * k);
			// A little towards the camera, or the hull it hit would cover it.
			addQuad(mark.pos + toEye * (k == 0 ? 2.0f : 9.0f), right * size, up * size, KindFlash, beam.colour, age, mark.strength, beam.turn + 0.37f * k);
		}
	}
	m_beams.resize(kept);
	if (m_vertices.empty())
		return;

	SortingRendererClass::Flush();	// the particles behind them first

	// The vertices are in world space.
	Matrix4x4 identity(true);
	Matrix3D view;
	rinfo.Camera.Get_View_Matrix(&view);
	Renderer::Set_Transform(RenderTransform_World, identity);
	Renderer::Set_Transform(RenderTransform_View, view);
	flush();
}
