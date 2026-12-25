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

////////////////////////////////////////////////////////////////////////////////

// FILE: W3DLightningFx.cpp ///////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: bolts of lightning and power cables (W3DLightningFx.h).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "Lib/BaseType.h"
#include "WWLib/always.h"
#include "W3DDevice/GameClient/W3DLightningFx.h"
#include "Common/FramePacer.h"
#include "Common/GameUtility.h"
#include "Common/Player.h"
#include "Common/RandomValue.h"
#include "GameClient/ClientRandomValue.h"
#include "GameClient/Display.h"
#include "GameClient/Drawable.h"
#include "GameClient/EnergyColour.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/TerrainLogic.h"
#include "WW3D2/Renderer.h"
#include "WW3D2/camera.h"
#include "WW3D2/indexbuffer.h"
#include "WW3D2/rinfo.h"
#include "WW3D2/sortingrenderer.h"
#include "WW3D2/vertexbuffer.h"

LightningEffects *TheLightningEffects = nullptr;

namespace
{

constexpr const Int MaxQuadsPerDraw = 2048;
constexpr const size_t MaxBolts = 192;
constexpr const Int MaxPieces = 32;					// of a bolt, a power of two
constexpr const Int CablePieces = 12;
constexpr const UnsignedInt StrikeFrames = 3;	// so long a bolt keeps its way
constexpr const Real BoltReach = 7.0f;			// the quad is so many widths wide to each side
constexpr const Real CableWidth = 0.55f;
constexpr const Real CableReach = 5.0f;
constexpr const Int AreaPieces = 144;				// of a full circle
constexpr const Real AreaWidth = 1.6f;
constexpr const Real AreaReach = 5.0f;
constexpr const Real AreaHeight = 3.0f;			// above the ground

// Kinds of the shader.
constexpr const Real KindBolt = 0.0f;
constexpr const Real KindFlash = 1.0f;
constexpr const Real KindCable = 2.0f;
constexpr const Real KindDeadCable = 3.0f;
constexpr const Real KindArea = 4.0f;

// The buffers count their vertices in 16 bits.
static_assert(MaxQuadsPerDraw * 4 < 0x10000, "too many vertices for a buffer");

inline Vector3 toVector3( const Coord3D& pos ) { return Vector3(pos.x, pos.y, pos.z); }

/// Random numbers that are the same for the same bolt in every picture. -1..1
class Dice
{
public:
	explicit Dice( UnsignedInt seed ) : m_state(seed * 2654435761u + 12345u) { }
	Real roll()
	{
		m_state ^= m_state << 13;
		m_state ^= m_state >> 17;
		m_state ^= m_state << 5;
		return (Real)(m_state & 0xFFFF) / 32767.5f - 1.0f;
	}
private:
	UnsignedInt m_state;
};

/// Two directions across this one.
void getAcross( const Vector3& direction, Vector3& a, Vector3& b )
{
	const Vector3 helper = fabs(direction.Z) < 0.9f ? Vector3(0.0f, 0.0f, 1.0f) : Vector3(1.0f, 0.0f, 0.0f);
	Vector3::Cross_Product(direction, helper, &a);
	a.Normalize();
	Vector3::Cross_Product(a, direction, &b);
}

} // namespace

//-------------------------------------------------------------------------------------------------
W3DLightningFx::W3DLightningFx() :
	m_indices(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
W3DLightningFx::~W3DLightningFx()
{
	ReleaseResources();
}

//-------------------------------------------------------------------------------------------------
void W3DLightningFx::init()
{
	ReAcquireResources();
}

//-------------------------------------------------------------------------------------------------
void W3DLightningFx::reset()
{
	m_bolts.clear();
	m_cables.clear();
	m_areas.clear();
}

//-------------------------------------------------------------------------------------------------
void W3DLightningFx::ReleaseResources()
{
	REF_PTR_RELEASE(m_indices);
}

//-------------------------------------------------------------------------------------------------
void W3DLightningFx::ReAcquireResources()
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
void W3DLightningFx::reportBolt( const LightningBolt& report )
{
	// The player at this screen sees it when either end of it is out of the fog.
	if (const Player *player = rts::getObservedOrLocalPlayer())
	{
		const Int index = player->getPlayerIndex();
		if (ThePartitionManager->getShroudStatusForPlayer(index, &report.start) != CELLSHROUD_CLEAR
			&& ThePartitionManager->getShroudStatusForPlayer(index, &report.end) != CELLSHROUD_CLEAR)
			return;
	}

	Bolt bolt;
	bolt.report = report;
	bolt.report.frames = max(report.frames, 1u);
	bolt.startFrame = TheGameLogic->getFrame();
	bolt.seed = (UnsignedInt)GameClientRandomValue(1, 1000000);	// the logic does not use these random numbers
	const Color colour = GameMakeColor((UnsignedByte)(report.colour.red * 255.0f), (UnsignedByte)(report.colour.green * 255.0f), (UnsignedByte)(report.colour.blue * 255.0f), 255);
	bolt.colour = packEnergyColour(colour);
	if (m_bolts.size() >= MaxBolts)
		m_bolts.erase(m_bolts.begin());
	m_bolts.push_back(bolt);

	// It lights up what is around it, for a moment.
	const RGBColor light = getEnergyLight(colour, 0.2f, 0.1f);
	Coord3D pos = report.end;
	pos.z += 5.0f;
	TheDisplay->createLightPulse(&pos, &light, 1.0f, 45.0f + 25.0f * report.width, 1, bolt.report.frames);
}

//-------------------------------------------------------------------------------------------------
void W3DLightningFx::addVertex( const Vector3& pos, Real width, Real seed, Real length, Real strength, Real u, Real across, Real age, Real kind, Real colour )
{
	VertexFormatXYZNDUV2 v;
	v.x = pos.X;
	v.y = pos.Y;
	v.z = pos.Z;
	v.nx = width;
	v.ny = seed;
	v.nz = length;
	v.diffuse = ((UnsignedInt)(clamp(0.0f, strength, 1.0f) * 255.0f) << 24) | 0x00FFFFFF;
	v.u1 = u;
	v.v1 = across;
	v.u2 = age;
	v.v2 = kind + 8.0f * colour;
	m_vertices.push_back(v);
}

//-------------------------------------------------------------------------------------------------
/** A ribbon along the points that faces the camera. In a bend its edges meet. */
//-------------------------------------------------------------------------------------------------
void W3DLightningFx::addPath( const Vector3 *points, Int count, Real width, Real endWidth, Real reach, Real kind, Real colour, Real age, Real strength, Real seed, const Vector3& eye )
{
	Real length = 0.0f;
	for (Int i = 1; i < count; ++i)
		length += (points[i] - points[i - 1]).Length();
	if (length < 0.1f)
		return;

	Vector3 last[2];
	Real lastWidth = width;
	Real lastWay = 0.0f;
	Real way = 0.0f;
	for (Int i = 0; i < count; ++i)
	{
		if (i > 0)
			way += (points[i] - points[i - 1]).Length();
		const Vector3 direction = points[min(i + 1, count - 1)] - points[max(i - 1, 0)];
		Vector3 side;
		Vector3::Cross_Product(direction, eye - points[i], &side);
		if (side.Length2() > 0.0f)
			side.Normalize();
		const Real nowWidth = width + (endWidth - width) * way / length;
		const Vector3 now[2] = { points[i] - side * (nowWidth * reach), points[i] + side * (nowWidth * reach) };
		if (i > 0)
		{
			addVertex(last[0], lastWidth, seed, length, strength, lastWay, -lastWidth * reach, age, kind, colour);
			addVertex(last[1], lastWidth, seed, length, strength, lastWay, lastWidth * reach, age, kind, colour);
			addVertex(now[0], nowWidth, seed, length, strength, way, -nowWidth * reach, age, kind, colour);
			addVertex(now[1], nowWidth, seed, length, strength, way, nowWidth * reach, age, kind, colour);
		}
		last[0] = now[0];
		last[1] = now[1];
		lastWidth = nowWidth;
		lastWay = way;
	}
}

//-------------------------------------------------------------------------------------------------
void W3DLightningFx::addJagged( const Vector3& start, const Vector3& end, Real width, Int branches, UnsignedInt seed, Real colour, Real age, Real strength, const Vector3& eye )
{
	Vector3 direction = end - start;
	const Real length = direction.Length();
	if (length < 1.0f)
		return;
	direction *= 1.0f / length;
	Vector3 a, b;
	getAcross(direction, a, b);

	Int pieces = 4;
	while (pieces < MaxPieces && length / pieces > 9.0f)
		pieces *= 2;

	// The middle of each piece is moved aside, then the middles of the halves by less, and so on.
	Dice dice(seed);
	Vector3 points[MaxPieces + 1];
	points[0] = start;
	points[pieces] = end;
	Real aside = length * 0.13f;
	for (Int step = pieces; step > 1; step /= 2)
	{
		for (Int i = step / 2; i < pieces; i += step)
		{
			points[i] = (points[i - step / 2] + points[i + step / 2]) * 0.5f;
			points[i] += a * (dice.roll() * aside);
			points[i] += b * (dice.roll() * aside);
		}
		aside *= 0.56f;
	}
	addPath(points, pieces + 1, width, width * 0.75f, BoltReach, KindBolt, colour, age, strength, (Real)(seed % 97) / 97.0f, eye);

	for (Int i = 0; i < branches; ++i)
	{
		const Int from = clamp(1, (Int)((0.5f + 0.42f * dice.roll()) * pieces), pieces - 1);
		const Real reach = length * (0.16f + 0.10f * dice.roll());
		const Vector3 to = points[from] + direction * (reach * 0.75f) + a * (dice.roll() * reach) + b * (dice.roll() * reach);
		addJagged(points[from], to, width * 0.45f, 0, seed + 31u * (UnsignedInt)(i + 1), colour, age, strength * 0.7f, eye);
	}
}

//-------------------------------------------------------------------------------------------------
void W3DLightningFx::addFlash( const Vector3& middle, const Vector3& right, const Vector3& up, Real colour, Real age, Real strength, Real seed )
{
	for (Int i = 0; i < 4; ++i)
	{
		const Real x = (i & 1) ? 1.0f : -1.0f;
		const Real y = (i & 2) ? 1.0f : -1.0f;
		addVertex(middle + right * x + up * y, 1.0f, seed, 1.0f, strength, x, y, age, KindFlash, colour);
	}
}

//-------------------------------------------------------------------------------------------------
void W3DLightningFx::addCable( const LightningCable& cable, Real seconds, const Vector3& eye )
{
	Vector3 ends[2];
	for (Int i = 0; i < 2; ++i)
	{
		const Object *obj = TheGameLogic->findObjectByID(i == 0 ? cable.from : cable.to);
		const Drawable *draw = obj ? obj->getDrawable() : nullptr;
		if (!draw || draw->isDrawableEffectivelyHidden())
			return;
		Matrix3D transform;
		if (draw->getCurrentWorldspaceClientBonePositions("LEITUNG01", transform))
			ends[i] = transform.Get_Translation();
		else
			ends[i] = toVector3(*obj->getPosition()) + Vector3(0.0f, 0.0f, obj->getGeometryInfo().getMaxHeightAbovePosition());
	}
	const Vector3 way = ends[1] - ends[0];
	const Real length = way.Length();
	if (length < 1.0f)
		return;
	const Real slack = min(length * 0.07f, 16.0f);
	Vector3 points[CablePieces + 1];
	for (Int i = 0; i <= CablePieces; ++i)
	{
		const Real t = (Real)i / CablePieces;
		points[i] = ends[0] + way * t;
		points[i].Z -= slack * 4.0f * t * (1.0f - t);
	}
	addPath(points, CablePieces + 1, CableWidth, CableWidth, CableReach, cable.powered ? KindCable : KindDeadCable, packEnergyColour(GameMakeColor(90, 190, 255, 255)),
		seconds, 1.0f, (Real)((UnsignedInt)cable.to % 61) / 61.0f, eye);
}

//-------------------------------------------------------------------------------------------------
/** The part of the circle that is not inside another one of its kind, so that together they get one edge. */
//-------------------------------------------------------------------------------------------------
void W3DLightningFx::addArea( const LightningArea& area, Real seconds, const Vector3& eye )
{
	const auto isCovered = [&]( Real x, Real y )
	{
		if (area.planned)
			return false;
		for (const LightningArea& other : m_areas)
		{
			if (&other != &area && !other.planned && other.powered == area.powered && other.healing == area.healing
				&& sqr(other.pos.x - x) + sqr(other.pos.y - y) < sqr(max(other.range - 0.5f, 0.0f)))
				return true;
		}
		return false;
	};
	const Real colour = packEnergyColour(area.healing ? GameMakeColor(80, 235, 110, 255) : area.powered ? GameMakeColor(70, 165, 255, 255) : GameMakeColor(255, 60, 35, 255));
	Vector3 points[AreaPieces + 1];
	Int count = 0;
	for (Int i = 0; i <= AreaPieces; ++i)
	{
		const Real angle = i * TWO_PI / AreaPieces;
		const Real x = area.pos.x + cosf(angle) * area.range;
		const Real y = area.pos.y + sinf(angle) * area.range;
		const Bool covered = isCovered(x, y);
		if (!covered)
			points[count++] = Vector3(x, y, TheTerrainLogic->getGroundHeight(x, y) + AreaHeight);
		if ((covered || i == AreaPieces) && count > 0)
		{
			if (count > 1)
				addPath(points, count, AreaWidth, AreaWidth, AreaReach, KindArea, colour, seconds, area.planned ? 1.0f : 0.7f, 0.0f, eye);
			count = 0;
		}
	}
}

//-------------------------------------------------------------------------------------------------
void W3DLightningFx::flush()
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
		Renderer::Begin_Energy(Renderer::EnergyEffect::Lightning);
		Renderer::Draw_Triangles(0, count / 2, 0, count);
		Renderer::End_Energy();
		next += count;
	}
	m_vertices.clear();
}

//-------------------------------------------------------------------------------------------------
void W3DLightningFx::render( RenderInfoClass &rinfo )
{
	if ((m_bolts.empty() && m_cables.empty() && m_areas.empty()) || m_indices == nullptr)
		return;

	const UnsignedInt frame = TheGameLogic->getFrame();
	const Real phase = TheFramePacer->getLogicFramePhase();
	const Matrix3D& camera = rinfo.Camera.Get_Transform();
	const Vector3 eye = camera.Get_Translation();
	const Vector3 right = camera.Get_X_Vector();
	const Vector3 up = camera.Get_Y_Vector();

	// The time only has to run on evenly, a float would lose the fractions in a long game.
	const Real seconds = ((Real)(frame % 9000) + phase) / LOGICFRAMES_PER_SECOND;
	for (const LightningCable& cable : m_cables)
		addCable(cable, seconds, eye);
	for (const LightningArea& area : m_areas)
		addArea(area, seconds, eye);

	size_t kept = 0;
	for (size_t i = 0; i < m_bolts.size(); ++i)
	{
		const Bolt bolt = m_bolts[i];
		const UnsignedInt frames = frame < bolt.startFrame ? bolt.report.frames : frame - bolt.startFrame;
		const Real age = ((Real)frames + phase) / bolt.report.frames;
		if (age >= 1.0f)
			continue;
		m_bolts[kept++] = bolt;

		const Vector3 start = toVector3(bolt.report.start);
		const Vector3 end = toVector3(bolt.report.end);
		if (rinfo.Camera.Cull_Sphere(SphereClass((start + end) * 0.5f, (end - start).Length() * 0.7f + bolt.report.width * 10.0f)))
			continue;
		const UnsignedInt seed = bolt.seed + 1009u * (frames / StrikeFrames);
		addJagged(start, end, bolt.report.width, bolt.report.branches, seed, bolt.colour, age, 1.0f, eye);
		for (Int k = 0; k < 2; ++k)
		{
			const Vector3 pos = k == 0 ? start : end;
			Vector3 toEye = eye - pos;
			toEye.Normalize();
			// A little towards the camera, or the hull it hit would cover it.
			const Real size = bolt.report.width * (k == 0 ? 6.0f : 11.0f);
			addFlash(pos + toEye * (k == 0 ? 2.0f : 7.0f), right * size, up * size, bolt.colour, age, k == 0 ? 0.7f : 1.0f, (Real)(seed % 89) / 89.0f);
		}
	}
	m_bolts.resize(kept);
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
