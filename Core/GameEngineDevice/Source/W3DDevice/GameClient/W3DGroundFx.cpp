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


// FILE: W3DGroundFx.cpp //////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: neon pictures on the ground (W3DGroundFx.h).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "Lib/BaseType.h"
#include "WWLib/always.h"
#include "W3DDevice/GameClient/W3DGroundFx.h"
#include "Common/AudioEventRTS.h"
#include "Common/FramePacer.h"
#include "Common/GameAudio.h"
#include "Common/GameUtility.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "GameClient/Display.h"
#include "GameClient/Drawable.h"
#include "GameClient/EnergyColour.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/SystemScanUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Takeover.h"
#include "GameLogic/TerrainLogic.h"
#include "WW3D2/Renderer.h"
#include "WW3D2/camera.h"
#include "WW3D2/indexbuffer.h"
#include "WW3D2/rinfo.h"
#include "WW3D2/sortingrenderer.h"
#include "WW3D2/vertexbuffer.h"

#include <algorithm>

W3DGroundFx *TheW3DGroundFx = nullptr;

namespace
{

constexpr const Real CellSize = 10.0f;				// MAP_XY_FACTOR: a cell of the terrain
constexpr const Int VerticesPerCell = 5;			// the corners and the middle, which lies on both diagonals
constexpr const Int IndicesPerCell = 12;
constexpr const Int MaxCellsPerDraw = 4096;
constexpr const Real StrikeFrames = 27.0f;		// logic frames (30 per second)
constexpr const Real RingEndFrames = 15.0f;
constexpr const Real ScanEndFrames = 18.0f;
constexpr const Real AboveGround = 0.4f;
constexpr const size_t GroundCellsPerPicture = 24;	// so many heights of a ground are asked again in each picture
constexpr const Real TowardsCamera = 2.5f;		// moves nothing on the screen, but the ground does not poke through

constexpr const Real Corners[VerticesPerCell][2] = { { 0.0f, 0.0f }, { 1.0f, 0.0f }, { 1.0f, 1.0f }, { 0.0f, 1.0f }, { 0.5f, 0.5f } };

static_assert(MaxCellsPerDraw * VerticesPerCell < 0x10000, "too many vertices for a buffer");
static_assert(MaxCellsPerDraw * IndicesPerCell < 0x10000, "too many indices for a buffer");

// Sounds (GameData/Judgement/SoundEffects/Mercer.ini).
constexpr const char *const SoundField = "JGVirusScan";
constexpr const char *const SoundStrike = "JGVirusStrike";
constexpr const char *const SoundEnds = "JGTakeoverEnd";
constexpr const char *const SoundScan = "JGSystemScan";

inline Vector3 toVector3( const Coord3D& pos ) { return Vector3(pos.x, pos.y, pos.z); }

Bool isInSight( const Vector3& pos )
{
	const Player *player = rts::getObservedOrLocalPlayer();
	if (player == nullptr || ThePartitionManager == nullptr)
		return TRUE;
	Coord3D place;
	place.set(pos.X, pos.Y, pos.Z);
	return ThePartitionManager->getShroudStatusForPlayer(player->getPlayerIndex(), &place) == CELLSHROUD_CLEAR;
}

/** Not in the fog, not a hidden unit (stealth, inside a transport). */
Bool isSeen( const Object *obj )
{
	const Drawable *draw = obj->getDrawable();
	if (draw == nullptr || draw->isDrawableEffectivelyHidden())
		return FALSE;
	const Player *player = rts::getObservedOrLocalPlayer();
	return player == nullptr || obj->getShroudedStatus(player->getPlayerIndex()) <= OBJECTSHROUD_PARTIAL_CLEAR;
}

/** The one who called the field and his allies see it on ground they do not see, too. */
Bool isOnSideOf( Int playerIndex )
{
	const Player *viewer = rts::getObservedOrLocalPlayer();
	const Player *owner = ThePlayerList->getNthPlayer(playerIndex);
	return viewer == nullptr || owner == viewer
		|| (owner != nullptr && viewer->getDefaultTeam() != nullptr && owner->getRelationship(viewer->getDefaultTeam()) == ALLIES);
}

Color getColour( Int playerIndex )
{
	const Player *player = ThePlayerList->getNthPlayer(playerIndex);
	return player != nullptr ? player->getPlayerColor() : 0;
}

void play( const char *name, const Vector3& pos, Bool everywhere )
{
	if (TheAudio == nullptr || !(everywhere || isInSight(pos)))
		return;
	Coord3D place;
	place.set(pos.X, pos.Y, pos.Z);
	AudioEventRTS sound(name, &place);
	TheAudio->addAudioEvent(&sound);
}

/** The height of the ground, or of the water over it. */
Real getHeight( Real x, Real y, PathfindLayerEnum layer )
{
	if (layer != LAYER_GROUND)
		return TheTerrainLogic->getLayerHeight(x, y, layer);
	Real water = 0.0f;
	Real ground = 0.0f;
	if (TheTerrainLogic->isUnderwater(x, y, &water, &ground))
		return water;
	return TheTerrainLogic->getGroundHeight(x, y);
}

/** The bridge over this place, or the ground. */
PathfindLayerEnum getTopLayer( Real x, Real y )
{
	Coord3D above;
	above.set(x, y, 100000.0f);
	return TheTerrainLogic->getHighestLayerForDestination(&above);
}

} // namespace

//-------------------------------------------------------------------------------------------------
W3DGroundFx::W3DGroundFx() :
	m_indices(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
W3DGroundFx::~W3DGroundFx()
{
	ReleaseResources();
}

//-------------------------------------------------------------------------------------------------
void W3DGroundFx::init()
{
	ReAcquireResources();
}

//-------------------------------------------------------------------------------------------------
void W3DGroundFx::reset()
{
	m_fields.clear();
	m_rings.clear();
	m_scans.clear();
	m_endings.clear();
	m_pictures.clear();
	m_grounds.clear();
}

//-------------------------------------------------------------------------------------------------
void W3DGroundFx::ReleaseResources()
{
	REF_PTR_RELEASE(m_indices);
}

//-------------------------------------------------------------------------------------------------
void W3DGroundFx::ReAcquireResources()
{
	ReleaseResources();
	m_indices = NEW_REF(DX8IndexBufferClass, (MaxCellsPerDraw * IndicesPerCell));
	DX8IndexBufferClass::WriteLockClass lock(m_indices);
	UnsignedShort *ib = lock.Get_Index_Array();
	for (Int cell = 0; cell < MaxCellsPerDraw; ++cell)
	{
		const Int first = cell * VerticesPerCell;
		for (Int side = 0; side < 4; ++side)
		{
			*ib++ = (UnsignedShort)(first + side);
			*ib++ = (UnsignedShort)(first + ((side + 1) & 3));
			*ib++ = (UnsignedShort)(first + 4);
		}
	}
}

//-------------------------------------------------------------------------------------------------
W3DGroundFx::Known *W3DGroundFx::findKnown( std::vector<Known>& list, UnsignedInt id )
{
	for (Known& known : list)
	{
		if (known.id == id)
			return &known;
	}
	return nullptr;
}

//-------------------------------------------------------------------------------------------------
/** Forgets what is no longer there and lets its end play. */
//-------------------------------------------------------------------------------------------------
void W3DGroundFx::retire( std::vector<Known>& list, UnsignedInt frame, Kind ending )
{
	for (size_t i = 0; i < list.size(); )
	{
		if (list[i].stillThere)
		{
			list[i].stillThere = FALSE;		// asked again in the next picture
			++i;
			continue;
		}
		const Known gone = list[i];
		list.erase(list.begin() + i);

		// A field whose owner has lost before does not strike.
		if (ending == KIND_STRIKE && frame < gone.endFrame)
			continue;
		if (!gone.seen)
			continue;
		m_endings.push_back({ ending, frame, gone });
		if (ending != KIND_SCAN_ENDS)
			play(ending == KIND_STRIKE ? SoundStrike : SoundEnds, gone.middle, gone.everywhere);
		if (ending == KIND_STRIKE && (gone.everywhere || isInSight(gone.middle)))
		{
			const RGBColor light = getEnergyLight(gone.colour, 0.55f);
			Coord3D pos;
			pos.set(gone.middle.X, gone.middle.Y, gone.middle.Z + 25.0f);
			TheDisplay->createLightPulse(&pos, &light, gone.radius * 0.5f, gone.radius * 1.3f, 2, 14);
		}
	}
}

//-------------------------------------------------------------------------------------------------
void W3DGroundFx::updateFields( UnsignedInt frame, Real phase )
{
	for (const TakeoverField& field : TheTakeovers->getFields())
	{
		Known *known = findKnown(m_fields, field.id);
		if (known == nullptr)
		{
			Known add;
			add.id = field.id;
			add.startFrame = field.startFrame;
			add.endFrame = field.strikeFrame;
			add.middle.Set(field.center.x, field.center.y, getHeight(field.center.x, field.center.y, LAYER_GROUND));
			add.radius = field.radius;
			add.colour = getColour(field.player);
			add.layer = LAYER_GROUND;
			add.seen = TRUE;
			m_fields.push_back(add);
			known = &m_fields.back();
			known->everywhere = isOnSideOf(field.player);
			if (frame <= field.startFrame + 3)		// not again in a loaded game
				play(SoundField, known->middle, known->everywhere);
		}
		known->stillThere = TRUE;
		known->everywhere = isOnSideOf(field.player);

		const Real passed = (Real)(frame - field.startFrame) + phase;
		const Real all = (Real)max(field.strikeFrame - field.startFrame, 1u);
		Picture picture;
		picture.kind = KIND_FIELD;
		picture.age = passed / all;
		picture.seconds = passed * SECONDS_PER_LOGICFRAME_REAL;
		picture.secondsLeft = max(all - passed, 0.0f) * SECONDS_PER_LOGICFRAME_REAL;
		picture.secondsInAll = all * SECONDS_PER_LOGICFRAME_REAL;
		picture.middle = known->middle;
		picture.colour = known->colour;
		picture.radius = field.radius;
		picture.reach = field.radius * 1.05f;
		picture.random = (Real)(field.id * 37 % 101) / 101.0f;
		picture.layer = LAYER_GROUND;
		picture.everywhere = known->everywhere;
		m_pictures.push_back(picture);
	}
	retire(m_fields, frame, KIND_STRIKE);
}

//-------------------------------------------------------------------------------------------------
void W3DGroundFx::updateRings( UnsignedInt frame, Real phase )
{
	for (const Takeover& takeover : TheTakeovers->getTakeovers())
	{
		const Object *obj = TheGameLogic->findObjectByID(takeover.object);
		if (obj == nullptr || obj->isDestroyed() || obj->isEffectivelyDead())
			continue;		// it goes out where it was

		Known *known = findKnown(m_rings, (UnsignedInt)takeover.object);
		if (known == nullptr)
		{
			m_rings.push_back(Known());
			known = &m_rings.back();
			known->id = (UnsignedInt)takeover.object;
		}
		known->startFrame = takeover.startFrame;
		known->endFrame = takeover.endFrame;
		known->colour = getColour(takeover.borrower);
		known->radius = obj->getGeometryInfo().getBoundingCircleRadius() * 1.12f + 3.0f;
		known->layer = obj->getLayer();
		known->everywhere = FALSE;
		known->seen = isSeen(obj);
		known->stillThere = TRUE;
		if (const Drawable *draw = obj->getDrawable())
			known->middle = draw->getTransformMatrix()->Get_Translation();
		else
			known->middle = toVector3(*obj->getPosition());
		if (!known->seen)
			continue;

		const Real passed = (Real)(frame - takeover.startFrame) + phase;
		const Real all = (Real)max(takeover.endFrame - takeover.startFrame, 1u);
		Picture picture;
		picture.kind = KIND_RING;
		picture.age = passed / all;
		picture.seconds = passed * SECONDS_PER_LOGICFRAME_REAL;
		picture.secondsLeft = max(all - passed, 0.0f) * SECONDS_PER_LOGICFRAME_REAL;
		picture.secondsInAll = all * SECONDS_PER_LOGICFRAME_REAL;
		picture.middle = known->middle;
		picture.colour = known->colour;
		picture.radius = known->radius;
		picture.reach = known->radius * (picture.seconds < 0.45f ? 2.8f : 1.25f);
		picture.random = 0.0f;
		picture.layer = known->layer;
		picture.everywhere = TRUE;		// one sees the object, so its ring too
		m_pictures.push_back(picture);
	}
	retire(m_rings, frame, KIND_RING_ENDS);
}

//-------------------------------------------------------------------------------------------------
/** Only who sees more by it sees the scan itself. The others are not told. */
//-------------------------------------------------------------------------------------------------
void W3DGroundFx::updateScans( UnsignedInt frame, Real phase )
{
	const Player *viewer = rts::getObservedOrLocalPlayer();
	for (const SystemScanUpdate *scan : SystemScanUpdate::getScans())
	{
		if (!scan->isFor(viewer))
			continue;

		const UnsignedInt id = (UnsignedInt)scan->getID();
		Known *known = findKnown(m_scans, id);
		if (known == nullptr)
		{
			const Coord3D *pos = scan->getMiddle();
			Known add;
			add.id = id;
			add.startFrame = scan->getStartFrame();
			add.endFrame = scan->getEndFrame();
			add.middle.Set(pos->x, pos->y, getHeight(pos->x, pos->y, LAYER_GROUND));
			add.radius = scan->getRadius();
			add.colour = scan->getColour();
			add.layer = LAYER_GROUND;
			add.everywhere = TRUE;
			add.seen = TRUE;
			m_scans.push_back(add);
			known = &m_scans.back();
			if (frame <= add.startFrame + 3)		// not again in a loaded game
				play(SoundScan, known->middle, TRUE);
		}
		known->stillThere = TRUE;

		const Real passed = (Real)(frame - known->startFrame) + phase;
		const Real all = (Real)max(known->endFrame - known->startFrame, 1u);
		Picture picture;
		picture.kind = KIND_SCAN;
		picture.age = passed / all;
		picture.seconds = passed * SECONDS_PER_LOGICFRAME_REAL;
		picture.secondsLeft = max(all - passed, 0.0f) * SECONDS_PER_LOGICFRAME_REAL;
		picture.secondsInAll = all * SECONDS_PER_LOGICFRAME_REAL;
		picture.middle = known->middle;
		picture.colour = known->colour;
		picture.radius = known->radius;
		picture.reach = known->radius * 1.03f;
		picture.random = 0.0f;
		picture.layer = LAYER_GROUND;
		picture.everywhere = TRUE;
		m_pictures.push_back(picture);
	}
	retire(m_scans, frame, KIND_SCAN_ENDS);
}

//-------------------------------------------------------------------------------------------------
void W3DGroundFx::updateEndings( UnsignedInt frame, Real phase )
{
	size_t kept = 0;
	for (size_t i = 0; i < m_endings.size(); ++i)
	{
		const Ending ending = m_endings[i];
		const Real passed = frame < ending.startFrame ? 0.0f : (Real)(frame - ending.startFrame) + phase;
		const Real all = ending.kind == KIND_STRIKE ? StrikeFrames : ending.kind == KIND_SCAN_ENDS ? ScanEndFrames : RingEndFrames;
		if (passed >= all)
			continue;
		m_endings[kept++] = ending;

		Picture picture;
		picture.kind = ending.kind;
		picture.age = passed / all;
		picture.seconds = passed * SECONDS_PER_LOGICFRAME_REAL;
		picture.secondsLeft = (all - passed) * SECONDS_PER_LOGICFRAME_REAL;
		picture.secondsInAll = all * SECONDS_PER_LOGICFRAME_REAL;
		picture.middle = ending.what.middle;
		picture.colour = ending.what.colour;
		picture.radius = ending.what.radius;
		picture.reach = ending.what.radius * (ending.kind == KIND_STRIKE ? 1.02f : ending.kind == KIND_SCAN_ENDS ? 1.03f : 1.8f);
		picture.random = ending.kind == KIND_STRIKE ? (Real)(ending.what.id * 37 % 101) / 101.0f : 0.0f;
		picture.layer = ending.what.layer;
		picture.everywhere = ending.what.everywhere;
		m_pictures.push_back(picture);
	}
	m_endings.resize(kept);
}

//-------------------------------------------------------------------------------------------------
void W3DGroundFx::addCell( std::vector<Cell>& cells, Real x, Real y, Real size, PathfindLayerEnum layer )
{
	Cell cell;
	cell.x = x;
	cell.y = y;
	cell.size = size;
	cell.layer = layer;
	for (Int i = 0; i < VerticesPerCell; ++i)
		cell.height[i] = getHeight(x + Corners[i][0] * size, y + Corners[i][1] * size, layer);
	cells.push_back(cell);
}

//-------------------------------------------------------------------------------------------------
/** The cells of the terrain: so the picture lies on it without a gap. */
//-------------------------------------------------------------------------------------------------
void W3DGroundFx::collectCells( std::vector<Cell>& cells, const Vector3& middle, Real reach, const PathfindLayerEnum *only )
{
	const Int left = REAL_TO_INT_FLOOR((middle.X - reach) / CellSize);
	const Int right = REAL_TO_INT_FLOOR((middle.X + reach) / CellSize);
	const Int bottom = REAL_TO_INT_FLOOR((middle.Y - reach) / CellSize);
	const Int top = REAL_TO_INT_FLOOR((middle.Y + reach) / CellSize);
	const Real reachSqr = sqr(reach);
	for (Int cy = bottom; cy <= top; ++cy)
	{
		for (Int cx = left; cx <= right; ++cx)
		{
			const Real x = cx * CellSize;
			const Real y = cy * CellSize;
			const Real nearX = clamp(x, middle.X, x + CellSize) - middle.X;
			const Real nearY = clamp(y, middle.Y, y + CellSize) - middle.Y;
			if (sqr(nearX) + sqr(nearY) > reachSqr)
				continue;
			if (only != nullptr)
			{
				addCell(cells, x, y, CellSize, *only);
				continue;
			}

			addCell(cells, x, y, CellSize, LAYER_GROUND);

			// On a bridge over it as well, in smaller cells: its edge goes across the cells.
			const Real small = CellSize * 0.5f;
			for (Int part = 0; part < 4; ++part)
			{
				const Real px = x + (part & 1) * small;
				const Real py = y + (part >> 1) * small;
				const PathfindLayerEnum layer = getTopLayer(px + small * 0.5f, py + small * 0.5f);
				if (layer != LAYER_GROUND && getTopLayer(px, py) == layer && getTopLayer(px + small, py) == layer
					&& getTopLayer(px, py + small) == layer && getTopLayer(px + small, py + small) == layer)
					addCell(cells, px, py, small, layer);
			}
		}
	}
}

//-------------------------------------------------------------------------------------------------
/** The field and its strike, the scan and its end lie on the same ground. */
//-------------------------------------------------------------------------------------------------
W3DGroundFx::Ground& W3DGroundFx::getGround( const Picture& picture )
{
	for (Ground& ground : m_grounds)
	{
		if (ground.middle == picture.middle && ground.radius == picture.radius)
		{
			ground.stillThere = TRUE;
			const size_t count = min(GroundCellsPerPicture, ground.cells.size());
			for (size_t i = 0; i < count; ++i)
			{
				Cell& cell = ground.cells[ground.next];
				for (Int corner = 0; corner < VerticesPerCell; ++corner)
					cell.height[corner] = getHeight(cell.x + Corners[corner][0] * cell.size, cell.y + Corners[corner][1] * cell.size, cell.layer);
				ground.next = (ground.next + 1) % ground.cells.size();
			}
			return ground;
		}
	}
	m_grounds.push_back(Ground());
	Ground& ground = m_grounds.back();
	ground.middle = picture.middle;
	ground.radius = picture.radius;
	ground.next = 0;
	ground.stillThere = TRUE;
	collectCells(ground.cells, picture.middle, picture.radius * 1.05f, nullptr);
	return ground;
}

//-------------------------------------------------------------------------------------------------
void W3DGroundFx::addPicture( const Picture& picture, const std::vector<Cell>& cells, const Vector3& eye )
{
	const size_t first = m_vertices.size();
	m_vertices.resize(first + cells.size() * VerticesPerCell);
	VertexFormatXYZNDUV2 *v = m_vertices.data() + first;
	const UnsignedInt randomAndColour = (UnsignedInt)(picture.random * 255.0f) << 16 | (UnsignedInt)packEnergyColour(picture.colour);
	const Real kindAndAge = (Real)picture.kind + clamp(0.0f, picture.age, 0.999f);
	for (const Cell& cell : cells)
	{
		for (Int i = 0; i < VerticesPerCell; ++i, ++v)
		{
			const Vector3 pos(cell.x + Corners[i][0] * cell.size, cell.y + Corners[i][1] * cell.size, cell.height[i] + AboveGround);
			const Bool seen = picture.everywhere || isInSight(pos);
			const Vector3 toEye = eye - pos;
			const Real towards = TowardsCamera / sqrtf(toEye.Length2());

			v->x = pos.X + toEye.X * towards;
			v->y = pos.Y + toEye.Y * towards;
			v->z = pos.Z + toEye.Z * towards;
			v->nx = picture.radius;
			v->ny = picture.secondsLeft;
			v->nz = picture.secondsInAll;
			v->diffuse = (seen ? 0xFF000000 : 0) | randomAndColour;
			v->u1 = pos.X - picture.middle.X;
			v->v1 = pos.Y - picture.middle.Y;
			v->u2 = kindAndAge;
			v->v2 = picture.seconds;
		}
	}
}

//-------------------------------------------------------------------------------------------------
void W3DGroundFx::flush()
{
	size_t next = 0;
	while (next < m_vertices.size())
	{
		const Int count = (Int)min(m_vertices.size() - next, (size_t)MaxCellsPerDraw * VerticesPerCell);
		DynamicVBAccessClass vb(BUFFER_TYPE_DYNAMIC_DX8, dynamic_vertex_format, count);
		{
			DynamicVBAccessClass::WriteLockClass lock(&vb);
			memcpy(lock.Get_Formatted_Vertex_Array(), &m_vertices[next], count * sizeof(VertexFormatXYZNDUV2));
		}
		Renderer::Set_Index_Buffer(m_indices, 0);
		Renderer::Set_Vertex_Buffer(vb);
		Renderer::Begin_Energy(Renderer::EnergyEffect::Ground);
		Renderer::Draw_Triangles(0, count / VerticesPerCell * (IndicesPerCell / 3), 0, count);
		Renderer::End_Energy();
		next += count;
	}
	m_vertices.clear();
}

//-------------------------------------------------------------------------------------------------
void W3DGroundFx::render( RenderInfoClass &rinfo )
{
	if (TheTakeovers == nullptr || m_indices == nullptr)
		return;
	if (TheTakeovers->getFields().empty() && TheTakeovers->getTakeovers().empty() && SystemScanUpdate::getScans().empty()
		&& m_fields.empty() && m_rings.empty() && m_scans.empty() && m_endings.empty())
	{
		m_grounds.clear();
		return;
	}

	const UnsignedInt frame = TheGameLogic->getFrame();
	const Real phase = TheFramePacer->getLogicFramePhase();
	m_pictures.clear();
	updateFields(frame, phase);
	updateRings(frame, phase);
	updateScans(frame, phase);
	updateEndings(frame, phase);

	const Vector3 eye = rinfo.Camera.Get_Transform().Get_Translation();
	for (Ground& ground : m_grounds)
		ground.stillThere = FALSE;
	for (const Picture& picture : m_pictures)
	{
		const Bool ring = picture.kind == KIND_RING || picture.kind == KIND_RING_ENDS;
		const Ground *ground = ring ? nullptr : &getGround(picture);

		// The ground can be higher or lower at its edge than in the middle.
		if (rinfo.Camera.Cull_Sphere(SphereClass(picture.middle, picture.reach * 1.5f)))
			continue;
		if (ground != nullptr)
		{
			addPicture(picture, ground->cells, eye);
			continue;
		}
		// A ring goes with its object, and lies only where it is: on the bridge or below it.
		m_ringCells.clear();
		collectCells(m_ringCells, picture.middle, picture.reach, &picture.layer);
		addPicture(picture, m_ringCells, eye);
	}
	m_grounds.erase(std::remove_if(m_grounds.begin(), m_grounds.end(), []( const Ground& ground ) { return !ground.stillThere; }), m_grounds.end());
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
