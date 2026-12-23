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

// FILE: W3DDomeFx.cpp ////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the hull of a dome (W3DDomeFx.h).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "Lib/BaseType.h"
#include "WWLib/always.h"
#include "W3DDevice/GameClient/W3DDomeFx.h"
#include "Common/AudioEventRTS.h"
#include "Common/FramePacer.h"
#include "Common/GameAudio.h"
#include "Common/GameUtility.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "GameClient/Display.h"
#include "GameClient/EnergyColour.h"
#if RTS_ZEROHOUR
#include "GameLogic/Dome.h"
#endif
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

#include <cmath>
#include <map>
#include <tuple>

DomeEffects *TheDomeEffects = nullptr;

namespace
{

constexpr const Int VerticesPerComb = 7;
constexpr const Int IndicesPerComb = 18;
constexpr const Int MaxCombsPerDraw = 2048;
constexpr const Real CombWidth = 11.0f;				// about, in world units
constexpr const Real CollapseSpread = 0.30f;	// Dome.hlsl, kind 3: the last comb flies off that late

// The buffers count their vertices and indices in 16 bits.
static_assert(MaxCombsPerDraw * VerticesPerComb < 0x10000, "too many vertices for a buffer");
static_assert(MaxCombsPerDraw * IndicesPerComb < 0x10000, "too many indices for a buffer");

// Logic frames (30 per second), by kind. Dome.hlsl counts the seconds of the kinds 1 and 2 like this.
constexpr const Real KindFrames[] = { 48.0f, 600.0f * 30.0f, 30.0f * 30.0f, 78.0f, 42.0f };

constexpr const Real SuperweaponStrength = 5.0f;	// from here on a hit shakes all of the hull
constexpr const size_t MaxHitsPerHull = 40;
constexpr const Real SightStep = 1.0f / 10.0f;		// per frame: the combs come out of the fog of war softly
constexpr const UnsignedInt HitSoundGap = 4;			// frames

// The dome of a building stands for the whole game, so it is quieter. The less strength it has, the fainter.
constexpr const Real OpenLightEmpty = 0.22f;
constexpr const Real OpenLightFull = 0.60f;

// Sounds (GameData/Judgement/SoundEffects/Mercer.ini).
constexpr const char *const SoundAppears = "JGDomeUp";
constexpr const char *const SoundHit = "JGDomeHit";
constexpr const char *const SoundHolds = "JGDomeCatch";
constexpr const char *const SoundBreaks = "JGDomeBreak";
constexpr const char *const SoundEnds = "JGDomeOff";

inline Vector3 toVector3( const Coord3D& pos ) { return Vector3(pos.x, pos.y, pos.z); }
inline Coord3D toCoord3D( const Vector3& pos ) { Coord3D c; c.set(pos.X, pos.Y, pos.Z); return c; }
inline Real dot( const Vector3& a, const Vector3& b ) { return Vector3::Dot_Product(a, b); }
inline Real part( Real x ) { return x - floorf(x); }

#if RTS_ZEROHOUR
Real getLight( const Dome& dome )
{
	if (!dome.isOpen())
		return 1.0f;
	const Real full = dome.maxStrength > 0.0f ? clamp(0.0f, dome.strength / dome.maxStrength, 1.0f) : 1.0f;
	return OpenLightEmpty + (OpenLightFull - OpenLightEmpty) * full;
}

Color getColour( const Dome& dome )
{
	const Player *owner = ThePlayerList->getNthPlayer(dome.owner);
	return owner != nullptr ? owner->getPlayerColor() : 0;
}
#endif

/** For the player at this screen, not in the fog of war. */
Bool isInSight( const Coord3D& pos )
{
	const Player *player = rts::getObservedOrLocalPlayer();
	return player == nullptr || ThePartitionManager == nullptr
		|| ThePartitionManager->getShroudStatusForPlayer(player->getPlayerIndex(), &pos) == CELLSHROUD_CLEAR;
}

void play( const char *name, const Vector3& pos )
{
	const Coord3D place = toCoord3D(pos);
	if (TheAudio == nullptr || !isInSight(place))
		return;
	AudioEventRTS sound(name, &place);
	TheAudio->addAudioEvent(&sound);
}

Vector3 rotate( const Vector3& v, const Vector3& axis, Real angle )
{
	const Real c = cosf(angle), s = sinf(angle);
	Vector3 cross;
	Vector3::Cross_Product(axis, v, &cross);
	return v * c + cross * s + axis * (dot(axis, v) * (1.0f - c));
}

} // namespace

//-------------------------------------------------------------------------------------------------
W3DDomeFx::W3DDomeFx() :
	m_indices(nullptr),
	m_sightFrame(0)
{
}

//-------------------------------------------------------------------------------------------------
W3DDomeFx::~W3DDomeFx()
{
	ReleaseResources();
}

//-------------------------------------------------------------------------------------------------
void W3DDomeFx::init()
{
	ReAcquireResources();
}

//-------------------------------------------------------------------------------------------------
void W3DDomeFx::reset()
{
	m_hulls.clear();
	m_sightFrame = 0;
}

//-------------------------------------------------------------------------------------------------
void W3DDomeFx::ReleaseResources()
{
	REF_PTR_RELEASE(m_indices);
}

//-------------------------------------------------------------------------------------------------
void W3DDomeFx::ReAcquireResources()
{
	ReleaseResources();
	m_indices = NEW_REF(DX8IndexBufferClass, (MaxCombsPerDraw * IndicesPerComb));
	DX8IndexBufferClass::WriteLockClass lock(m_indices);
	UnsignedShort *ib = lock.Get_Index_Array();
	for (Int c = 0; c < MaxCombsPerDraw; ++c)
	{
		for (Int k = 0; k < 6; ++k)
		{
			*ib++ = (UnsignedShort)(c * VerticesPerComb);
			*ib++ = (UnsignedShort)(c * VerticesPerComb + 1 + k);
			*ib++ = (UnsignedShort)(c * VerticesPerComb + 1 + (k + 1) % 6);
		}
	}
}

//-------------------------------------------------------------------------------------------------
const W3DDomeFx::Ball *W3DDomeFx::getBall( Int frequency )
{
	for (const std::unique_ptr<Ball>& ball : m_balls)
	{
		if (ball->frequency == frequency)
			return ball.get();
	}
	m_balls.push_back(std::make_unique<Ball>());
	makeBall(*m_balls.back(), frequency);
	return m_balls.back().get();
}

//-------------------------------------------------------------------------------------------------
/** Hexagons do not close to a ball, so this is one like a football: the triangles of an icosahedron are cut into
	* small ones, and around every corner of these there is a comb. Only its twelve own corners get five sides. */
//-------------------------------------------------------------------------------------------------
void W3DDomeFx::makeBall( Ball& ball, Int frequency )
{
	const Real t = 1.6180340f;
	static const Int Faces[20][3] = {
		{ 0, 11, 5 }, { 0, 5, 1 }, { 0, 1, 7 }, { 0, 7, 10 }, { 0, 10, 11 }, { 1, 5, 9 }, { 5, 11, 4 }, { 11, 10, 2 }, { 10, 7, 6 }, { 7, 1, 8 },
		{ 3, 9, 4 }, { 3, 4, 2 }, { 3, 2, 6 }, { 3, 6, 8 }, { 3, 8, 9 }, { 4, 9, 5 }, { 2, 4, 11 }, { 6, 2, 10 }, { 8, 6, 7 }, { 9, 8, 1 } };
	Vector3 corners[12] = {
		Vector3(-1, t, 0), Vector3(1, t, 0), Vector3(-1, -t, 0), Vector3(1, -t, 0), Vector3(0, -1, t), Vector3(0, 1, t),
		Vector3(0, -1, -t), Vector3(0, 1, -t), Vector3(t, 0, -1), Vector3(t, 0, 1), Vector3(-t, 0, -1), Vector3(-t, 0, 1) };
	for (Vector3& corner : corners)
	{
		// Turned a little: no comb with five sides at the top, and the rows do not run along the map.
		corner = rotate(rotate(corner, Vector3(1, 0, 0), 0.31f), Vector3(0, 0, 1), 0.47f);
		corner.Normalize();
	}

	std::map<std::tuple<Int, Int, Int>, Int> known;		// points two faces share
	std::vector<std::vector<Vector3>> around;					// the middles of the triangles at a point
	std::vector<Vector3> points;
	const auto getPoint = [&]( const Int *face, Int i, Int j )
	{
		Vector3 p = corners[face[0]] * (Real)(frequency - i - j) + corners[face[1]] * (Real)i + corners[face[2]] * (Real)j;
		p.Normalize();
		const auto key = std::make_tuple((Int)floorf(p.X * 2000.0f + 0.5f), (Int)floorf(p.Y * 2000.0f + 0.5f), (Int)floorf(p.Z * 2000.0f + 0.5f));
		// Rounding may put the same point into the next box.
		for (Int n = 0; n < 27; ++n)
		{
			const auto found = known.find(std::make_tuple(std::get<0>(key) + n % 3 - 1, std::get<1>(key) + n / 3 % 3 - 1, std::get<2>(key) + n / 9 - 1));
			if (found != known.end())
				return found->second;
		}
		known[key] = (Int)points.size();
		points.push_back(p);
		around.emplace_back();
		return (Int)points.size() - 1;
	};
	const auto addTriangle = [&]( Int a, Int b, Int c )
	{
		Vector3 middle = points[a] + points[b] + points[c];
		middle.Normalize();
		around[a].push_back(middle);
		around[b].push_back(middle);
		around[c].push_back(middle);
	};
	for (const Int (&face)[3] : Faces)
	{
		for (Int i = 0; i < frequency; ++i)
		{
			for (Int j = 0; i + j < frequency; ++j)
			{
				addTriangle(getPoint(face, i, j), getPoint(face, i + 1, j), getPoint(face, i, j + 1));
				if (i + j < frequency - 1)
					addTriangle(getPoint(face, i + 1, j), getPoint(face, i + 1, j + 1), getPoint(face, i, j + 1));
			}
		}
	}

	ball.frequency = frequency;
	ball.combs.resize(points.size());
	Real width = 0.0f;
	for (size_t i = 0; i < points.size(); ++i)
	{
		Comb& comb = ball.combs[i];
		comb.middle = points[i];
		comb.random = part(sinf((Real)i * 12.9898f) * 43758.547f);

		// The corners in their order around the middle.
		Vector3 right, up;
		Vector3::Cross_Product(fabs(comb.middle.Z) < 0.9f ? Vector3(0, 0, 1) : Vector3(1, 0, 0), comb.middle, &right);
		right.Normalize();
		Vector3::Cross_Product(comb.middle, right, &up);
		std::vector<Vector3>& ring = around[i];
		std::sort(ring.begin(), ring.end(), [&]( const Vector3& a, const Vector3& b )
			{ return atan2f(dot(a, up), dot(a, right)) < atan2f(dot(b, up), dot(b, right)); });
		for (Int k = 0; k < 6; ++k)
			comb.corners[k] = ring[min((size_t)k, ring.size() - 1)];
		width += ((comb.corners[0] + comb.corners[1]) * 0.5f - comb.middle).Length();
	}
	ball.halfWidth = width / points.size();
}

//-------------------------------------------------------------------------------------------------
void W3DDomeFx::addHull( const Dome& dome, UnsignedInt frame )
{
#if RTS_ZEROHOUR
	Hull hull;
	hull.dome = dome.id;
	hull.center = toVector3(dome.center);
	hull.radius = dome.radius;
	hull.kind = KIND_APPEARS;
	hull.startFrame = dome.startFrame;
	hull.breakFrom = Vector3(0, 0, 1);
	hull.bursts = FALSE;
	hull.light = getLight(dome);
	hull.colour = getColour(dome);
	// The combs have about the same width in every dome.
	hull.ball = getBall(clamp(5, (Int)(dome.radius * 1.2f / CombWidth + 0.5f), 28));

	for (size_t i = 0; i < hull.ball->combs.size(); ++i)
	{
		const Comb& comb = hull.ball->combs[i];
		Part piece;
		piece.comb = (UnsignedShort)i;
		piece.seen = 0.0f;
		Real highest = -1.0f;
		for (Int k = 0; k < VerticesPerComb; ++k)
		{
			const Vector3 place = hull.center + (k == 0 ? comb.middle : comb.corners[k - 1]) * hull.radius;
			piece.places[k] = place;
			piece.heights[k] = place.Z - TheTerrainLogic->getGroundHeight(place.X, place.Y);
			piece.facing[k] = 0.0f;
			highest = max(highest, piece.heights[k]);
		}
		if (highest > 0.0f)
			hull.parts.push_back(piece);
	}
	m_hulls.push_back(hull);

	if ((Real)(frame - dome.startFrame) < KindFrames[KIND_APPEARS])
		play(SoundAppears, hull.center);
#endif
}

//-------------------------------------------------------------------------------------------------
void W3DDomeFx::setKind( Hull& hull, Kind kind, UnsignedInt frame )
{
	hull.kind = kind;
	hull.startFrame = frame;
	if (kind == KIND_BREAKS || kind == KIND_ENDS)
		play(kind == KIND_BREAKS ? SoundBreaks : SoundEnds, hull.center);
	if (kind == KIND_BREAKS && isInSight(toCoord3D(hull.center)))
	{
		const Coord3D pos = toCoord3D(hull.center + Vector3(0, 0, hull.radius * 0.5f));
		const RGBColor colour = getEnergyLight(hull.colour, 0.9f, 0.2f);
		TheDisplay->createLightPulse(&pos, &colour, hull.radius * 0.6f, hull.radius * 1.2f, 2, 26);
	}
}

//-------------------------------------------------------------------------------------------------
/** What has become of the domes since the last picture? */
//-------------------------------------------------------------------------------------------------
void W3DDomeFx::follow( UnsignedInt frame )
{
#if RTS_ZEROHOUR
	const std::vector<Dome>& domes = TheDomes->getDomes();
	for (const Dome& dome : domes)
	{
		const auto known = std::find_if(m_hulls.begin(), m_hulls.end(), [&]( const Hull& hull ) { return hull.dome == dome.id; });
		if (dome.isDown())
			continue;
		if (known == m_hulls.end())
			addHull(dome, frame);
		else
		{
			known->light = getLight(dome);
			known->colour = getColour(dome);	// somebody can capture the building
		}
	}

	for (size_t i = m_hulls.size(); i-- > 0;)
	{
		Hull& hull = m_hulls[i];
		const Real age = (Real)frame - (Real)hull.startFrame;
		if (hull.kind >= KIND_BREAKS)
		{
			if (age >= KindFrames[hull.kind])
				m_hulls.erase(m_hulls.begin() + i);
			continue;
		}
		const auto dome = std::find_if(domes.begin(), domes.end(), [&]( const Dome& d ) { return d.id == hull.dome && !d.isDown(); });
		if (dome == domes.end())
			setKind(hull, hull.kind == KIND_HOLDS || hull.bursts ? KIND_BREAKS : KIND_ENDS, frame);
		else if (dome->breaker != INVALID_ID && hull.kind != KIND_HOLDS)
			setKind(hull, KIND_HOLDS, frame);
		else if (hull.kind == KIND_APPEARS && age >= KindFrames[KIND_APPEARS])
			setKind(hull, KIND_STANDS, hull.startFrame);
	}
#endif
}

//-------------------------------------------------------------------------------------------------
/** The hull shows only where the player at this screen sees something, like all that moves. */
//-------------------------------------------------------------------------------------------------
void W3DDomeFx::updateSight( UnsignedInt frame )
{
	if (frame == m_sightFrame)
		return;
	m_sightFrame = frame;
	for (Hull& hull : m_hulls)
	{
		for (Part& piece : hull.parts)
		{
			const Bool seen = isInSight(toCoord3D(hull.center + hull.ball->combs[piece.comb].middle * hull.radius));
			piece.seen = clamp(0.0f, piece.seen + (seen ? SightStep : -SightStep), 1.0f);
		}
	}
}

//-------------------------------------------------------------------------------------------------
void W3DDomeFx::reportHit( UnsignedInt dome, const Coord3D& pos, Real strength )
{
	const auto hull = std::find_if(m_hulls.begin(), m_hulls.end(), [&]( const Hull& h ) { return h.dome == dome; });
	if (hull == m_hulls.end())
		return;

	const UnsignedInt frame = TheGameLogic->getFrame();
	const Bool superweapon = strength >= SuperweaponStrength;
	Hit hit;
	hit.startFrame = frame;
	hit.lastFrame = frame;
	hit.direction = toVector3(pos) - hull->center;
	if (hit.direction.Length2() < 0.01f)
		return;
	hit.direction.Normalize();
	hit.reach = superweapon ? 2.0f : min((30.0f + 34.0f * strength) / hull->radius, 1.0f);
	hit.strength = superweapon ? 1.0f : clamp(0.60f, 0.45f + strength * 0.55f, 1.00f);
	hit.lifetime = superweapon ? 55.0f : 20.0f + 8.0f * strength;
	if (superweapon)
		hull->breakFrom = hit.direction;

	// Machine guns and beams: a hit right after another at the same place only keeps that one alight.
	const Real closeBy = superweapon ? 0.5f : 9.0f / hull->radius;
	Bool heard = TRUE;
	for (Hit& other : hull->hits)
	{
		if (other.lastFrame + (superweapon ? 12 : 3) >= frame && fabs(other.reach - hit.reach) < 0.5f && (other.direction - hit.direction).Length2() < sqr(closeBy)
			&& other.startFrame + (superweapon ? 14 : 5) > frame)
		{
			other.lastFrame = frame;
			other.strength = min(other.strength + hit.strength * 0.25f, 1.0f);
			return;
		}
		if (other.startFrame + HitSoundGap > frame)
			heard = FALSE;
	}
	if (hull->hits.size() >= MaxHitsPerHull)
		hull->hits.erase(hull->hits.begin());
	hull->hits.push_back(hit);

	if (superweapon)
	{
		play(SoundHolds, toVector3(pos));
		if (isInSight(pos))
		{
			const RGBColor colour = getEnergyLight(hull->colour, 1.0f, 0.35f);
			TheDisplay->createLightPulse(&pos, &colour, hull->radius * 0.4f, hull->radius * 1.0f, 2, 26);
		}
	}
	else if (heard)
		play(SoundHit, toVector3(pos));
}

//-------------------------------------------------------------------------------------------------
void W3DDomeFx::reportBreak( UnsignedInt dome, const Coord3D& pos )
{
	const auto hull = std::find_if(m_hulls.begin(), m_hulls.end(), [&]( const Hull& h ) { return h.dome == dome; });
	if (hull == m_hulls.end())
		return;
	hull->bursts = TRUE;
	const Vector3 from = toVector3(pos) - hull->center;
	if (from.Length2() > 0.01f)
	{
		hull->breakFrom = from;
		hull->breakFrom.Normalize();
	}
}

//-------------------------------------------------------------------------------------------------
/** How the hull stands to the eye, once for each picture: the hull and all its hits need it. */
//-------------------------------------------------------------------------------------------------
void W3DDomeFx::look( Hull& hull, const Vector3& eye )
{
	const Real part = 1.0f / hull.radius;
	for (Part& piece : hull.parts)
	{
		if (piece.seen <= 0.0f)
			continue;
		for (Int k = 0; k < VerticesPerComb; ++k)
		{
			const Vector3& place = piece.places[k];
			const Real x = eye.X - place.X, y = eye.Y - place.Y, z = eye.Z - place.Z;
			const Real along = (place.X - hull.center.X) * x + (place.Y - hull.center.Y) * y + (place.Z - hull.center.Z) * z;
			piece.facing[k] = along * part / std::sqrt(x * x + y * y + z * z + 0.0001f);
		}
	}
}

//-------------------------------------------------------------------------------------------------
/** Room for one comb. */
//-------------------------------------------------------------------------------------------------
VertexFormatXYZNDUV2 *W3DDomeFx::addVertices()
{
	const size_t first = m_vertices.size();
	m_vertices.resize(first + VerticesPerComb);
	return &m_vertices[first];
}

//-------------------------------------------------------------------------------------------------
/** The combs of the far side or of the near one. */
//-------------------------------------------------------------------------------------------------
void W3DDomeFx::addCombs( const Hull& hull, Real frame, Bool farSide )
{
	const Real playerColour = 2.0f * packEnergyColour(hull.colour);
	const Real passed = max(frame - (Real)hull.startFrame, 0.0f);
	const Real age = hull.kind == KIND_STANDS ? part(passed / KindFrames[KIND_STANDS]) : passed / KindFrames[hull.kind];
	const Real state = (Real)hull.kind + min(age, 0.999f);
	const UnsignedInt widthByte = (UnsignedInt)min(hull.ball->halfWidth * hull.radius * 10.0f + 0.5f, 255.0f);
	const Real upwards = 1.0f / hull.radius;

	for (const Part& piece : hull.parts)
	{
		if (piece.seen <= 0.0f || (piece.facing[0] < 0.0f) != farSide)
			continue;
		const Comb& comb = hull.ball->combs[piece.comb];
		Real phase = comb.random;
		const Real up = clamp(0.0f, comb.middle.Z, 1.0f);
		if (hull.kind == KIND_APPEARS)
			phase = 0.80f * up + 0.20f * comb.random;
		else if (hull.kind == KIND_ENDS)
			phase = 1.0f - 0.80f * up - 0.20f * comb.random;

		const UnsignedInt colour = (UnsignedInt)(hull.light * 255.0f) << 24 | (UnsignedInt)(comb.random * 255.0f) << 16 | widthByte << 8 | (UnsignedInt)(piece.seen * 255.0f);
		VertexFormatXYZNDUV2 *v = addVertices();
		for (Int k = 0; k < VerticesPerComb; ++k, ++v)
		{
			v->x = piece.places[k].X;
			v->y = piece.places[k].Y;
			v->z = piece.places[k].Z;
			v->nx = piece.facing[k];
			v->ny = (piece.places[k].Z - hull.center.Z) * upwards;
			v->nz = piece.heights[k];
			v->diffuse = colour;
			v->u1 = (k == 0 ? 1.0f : 0.0f) + playerColour;
			v->v1 = phase;
			v->u2 = state;
			v->v2 = 0.0f;
		}
	}
}

//-------------------------------------------------------------------------------------------------
/** It is broken: every comb flies its own way, turns and falls. */
//-------------------------------------------------------------------------------------------------
void W3DDomeFx::addPieces( const Hull& hull, Real frame, const Vector3& eye )
{
	const Real playerColour = 2.0f * packEnergyColour(hull.colour);
	const Real age = clamp(0.0f, (frame - (Real)hull.startFrame) / KindFrames[KIND_BREAKS], 0.999f);
	const UnsignedInt widthByte = (UnsignedInt)min(hull.ball->halfWidth * hull.radius * 10.0f + 0.5f, 255.0f);

	for (const Part& piece : hull.parts)
	{
		if (piece.seen <= 0.0f)
			continue;
		const Comb& comb = hull.ball->combs[piece.comb];
		const Real phase = 0.35f * (1.0f - dot(comb.middle, hull.breakFrom)) + 0.30f * comb.random;
		const Real late = phase * CollapseSpread;
		const Real way = clamp(0.0f, (age - late) / (1.0f - late), 1.0f);
		const Real other = part(comb.random * 13.7f);
		Vector3 middle = piece.places[0] + comb.middle * (hull.radius * (0.14f + 0.46f * other) * (1.0f - (1.0f - way) * (1.0f - way)));
		middle.Z -= hull.radius * 0.45f * way * way;
		Vector3 axis(comb.random - 0.5f, other - 0.5f, part(comb.random * 37.1f) - 0.5f);
		axis.Normalize();
		const Real angle = way * (2.0f + 5.0f * other);
		const Real scale = 1.0f - 0.45f * way;
		Vector3 facing = eye - middle;
		facing.Normalize();

		const UnsignedInt colour = 0xFF000000 | (UnsignedInt)(comb.random * 255.0f) << 16 | widthByte << 8 | (UnsignedInt)(piece.seen * 255.0f);
		VertexFormatXYZNDUV2 *v = addVertices();
		for (Int k = 0; k < VerticesPerComb; ++k, ++v)
		{
			const Vector3 place = k == 0 ? middle : middle + rotate(piece.places[k] - piece.places[0], axis, angle) * scale;
			v->x = place.X;
			v->y = place.Y;
			v->z = place.Z;
			v->nx = dot(comb.middle, facing);
			v->ny = comb.middle.Z;
			v->nz = piece.heights[k];
			v->diffuse = colour;
			v->u1 = (k == 0 ? 1.0f : 0.0f) + playerColour;
			v->v1 = phase;
			v->u2 = (Real)KIND_BREAKS + age;
			v->v2 = 0.0f;
		}
	}
}

//-------------------------------------------------------------------------------------------------
void W3DDomeFx::addHit( const Hull& hull, const Hit& hit, Real frame )
{
	const Real playerColour = 2.0f * packEnergyColour(hull.colour);
	const Real age = (frame - (Real)hit.startFrame) / hit.lifetime;
	if (age < 0.0f || age >= 1.0f)
		return;
	const Real state = (Real)KIND_HIT + min(age, 0.999f);
	const UnsignedInt widthByte = (UnsignedInt)min(hull.ball->halfWidth * hull.radius * 10.0f + 0.5f, 255.0f);
	const Real farthest = hit.reach + 2.0f * hull.ball->halfWidth;
	const Real least = 1.0f - 0.5f * sqr(farthest);		// of the dot product: distance^2 = 2 - 2 * dot
	const Real toBall = 1.0f / hull.radius, toReach = 1.0f / hit.reach;

	for (const Part& piece : hull.parts)
	{
		const Comb& comb = hull.ball->combs[piece.comb];
		const Real close = comb.middle.X * hit.direction.X + comb.middle.Y * hit.direction.Y + comb.middle.Z * hit.direction.Z;
		if (close < least || piece.seen <= 0.0f)
			continue;
		const Real phase = std::sqrt(max(2.0f - 2.0f * close, 0.0f)) * toReach;
		const UnsignedInt colour = (UnsignedInt)(hit.strength * 255.0f) << 24 | (UnsignedInt)(comb.random * 255.0f) << 16 | widthByte << 8
			| (UnsignedInt)(piece.seen * 255.0f);
		VertexFormatXYZNDUV2 *v = addVertices();
		for (Int k = 0; k < VerticesPerComb; ++k, ++v)
		{
			const Real x = (piece.places[k].X - hull.center.X) * toBall, y = (piece.places[k].Y - hull.center.Y) * toBall, z = (piece.places[k].Z - hull.center.Z) * toBall;
			v->x = piece.places[k].X;
			v->y = piece.places[k].Y;
			v->z = piece.places[k].Z;
			v->nx = piece.facing[k];
			v->ny = z;
			v->nz = piece.heights[k];
			v->diffuse = colour;
			v->u1 = (k == 0 ? 1.0f : 0.0f) + playerColour;
			v->v1 = phase;
			v->u2 = state;
			v->v2 = std::sqrt(sqr(x - hit.direction.X) + sqr(y - hit.direction.Y) + sqr(z - hit.direction.Z)) * toReach;
		}
	}
}

//-------------------------------------------------------------------------------------------------
void W3DDomeFx::flush()
{
	size_t next = 0;
	while (next < m_vertices.size())
	{
		const Int combs = (Int)min((m_vertices.size() - next) / VerticesPerComb, (size_t)MaxCombsPerDraw);
		const Int count = combs * VerticesPerComb;
		DynamicVBAccessClass vb(BUFFER_TYPE_DYNAMIC_DX8, dynamic_vertex_format, count);
		{
			DynamicVBAccessClass::WriteLockClass lock(&vb);
			memcpy(lock.Get_Formatted_Vertex_Array(), &m_vertices[next], count * sizeof(VertexFormatXYZNDUV2));
		}
		Renderer::Set_Index_Buffer(m_indices, 0);
		Renderer::Set_Vertex_Buffer(vb);
		Renderer::Begin_Energy(Renderer::EnergyEffect::Dome);
		Renderer::Draw_Triangles(0, combs * 6, 0, count);
		Renderer::End_Energy();
		next += count;
	}
	m_vertices.clear();
}

//-------------------------------------------------------------------------------------------------
void W3DDomeFx::render( RenderInfoClass &rinfo )
{
#if RTS_ZEROHOUR
	if (TheDomes == nullptr || m_indices == nullptr || (m_hulls.empty() && TheDomes->getDomes().empty()))
		return;

	const UnsignedInt logicFrame = TheGameLogic->getFrame();
	follow(logicFrame);
	updateSight(logicFrame);

	const Real frame = (Real)logicFrame + TheFramePacer->getLogicFramePhase();
	const Vector3 eye = rinfo.Camera.Get_Transform().Get_Translation();
	for (Hull& hull : m_hulls)
	{
		for (size_t i = hull.hits.size(); i-- > 0;)
		{
			if (frame - (Real)hull.hits[i].startFrame >= hull.hits[i].lifetime)
				hull.hits.erase(hull.hits.begin() + i);
		}
		if (rinfo.Camera.Cull_Sphere(SphereClass(hull.center, hull.radius * (hull.kind == KIND_BREAKS ? 1.7f : 1.02f))))
			continue;
		if (hull.kind == KIND_BREAKS)
		{
			addPieces(hull, frame, eye);
			continue;
		}
		look(hull, eye);
		addCombs(hull, frame, TRUE);
		addCombs(hull, frame, FALSE);
		if (hull.kind != KIND_ENDS)
		{
			for (const Hit& hit : hull.hits)
				addHit(hull, hit, frame);
		}
	}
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
#endif
}
