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

#pragma once

#include "PathfindCellInfo.h"
#include <map>
#include <vector>

class Object;
class PathfindCellList;
class PathfindInfoOverlay;

// TheSuperHackers @performance A path search can run on a PathfindInfoOverlay instead of the grid's cell
// infos. Every check for an active overlay in the cell's info accessors costs about 10 % of the pathfinding
// time, also when no overlay is active, so the overlay is built in only where searches need it (searches on
// other threads). Built in, it is used if the environment variable ZH_PATHFIND_OVERLAY is set.
#ifndef PATHFIND_INFO_OVERLAY
#define PATHFIND_INFO_OVERLAY (0)
#endif

typedef UnsignedShort zoneStorageType;

#if !RETAIL_COMPATIBLE_PATHFINDING
#undef RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
#endif

/**
 * This represents one cell in the pathfinding grid.
 * These cells categorize the world into idealized cellular states,
 * and are also used for efficient A* pathfinding.
 * @todo Optimize memory usage of pathfind grid.
 */
class PathfindCell
{
public:

	enum CellType
	{
		CELL_CLEAR		= 0x00,									///< clear, unobstructed ground
		CELL_WATER		= 0x01,									///< water area
		CELL_CLIFF		= 0x02,									///< steep altitude change
		CELL_RUBBLE		= 0x03,									///< Cell is occupied by rubble.
		CELL_OBSTACLE	= 0x04,									///< Occupied by a structure
		CELL_BRIDGE_IMPASSABLE = 0x05,				///< Piece of a bridge that is impassable.
		CELL_IMPASSABLE = 0x06								///< Just plain impassable except for aircraft.
	};

	enum CellFlags
	{
		NO_UNITS		= 0x00,						///< No units in this cell.
		UNIT_GOAL		= 0x01,						///< A unit is heading to this cell.
		UNIT_PRESENT_MOVING	= 0x02,		///< A unit is moving through this cell.
		UNIT_PRESENT_FIXED	= 0x03,		///< A unit is stationary in this cell.
		UNIT_GOAL_OTHER_MOVING	= 0x05		///< A unit is moving through this cell, and another unit has this as it's goal.
	};

	/// reset the cell
	void reset();

	PathfindCell();
	~PathfindCell();

	Bool setTypeAsObstacle( Object *obstacle, Bool isFence, const ICoord2D &pos );				///< flag this cell as an obstacle, from the given one
	Bool removeObstacle( Object *obstacle );				///< unflag this cell as an obstacle, from the given one
	void setType( CellType type );	///< set the cell type
	CellType getType() const { return (CellType)m_type; }				///< get the cell type
	CellFlags getFlags() const { return (CellFlags)m_flags; }				///< get the cell type
	Bool isAircraftGoal() const {return m_aircraftGoal != 0;}

	Bool isObstaclePresent( ObjectID objID ) const;					///< return true if the given object ID is registered as an obstacle in this cell
#if RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
	// TheSuperHackers @info isObstructionInvalid() and clearObstruction() only used during retail compatible pathfinding failover cleanup
	Bool isObstructionInvalid() const { return m_obstacleID != INVALID_ID && m_info == nullptr && (m_type == CELL_OBSTACLE || m_type == CELL_IMPASSABLE); }
	void clearObstruction() { m_type = CELL_CLEAR; m_obstacleID = INVALID_ID; m_obstacleIsFence = false; m_obstacleIsTransparent = false; }
#endif

	Bool isObstacleTransparent() const;
	Bool isObstacleFence() const;

	/// Return estimated cost from given cell to reach goal cell
	UnsignedInt costToGoal( PathfindCell *goal );

	UnsignedInt costToHierGoal( PathfindCell *goal );

	UnsignedInt costSoFar( PathfindCell *parent );

#if RETAIL_COMPATIBLE_PATHFINDING
	// Forward insertion sort that is 100% retail compatible
	void forwardInsertionSortRetailCompatible(PathfindCellList& list);
#endif

	// Forward insertion sort, in ascending cost order
	void forwardInsertionSort(PathfindCellList& list);

	// Reverse insertion sort, in ascending cost order
	void reverseInsertionSort(PathfindCellList& list);
#if !RETAIL_COMPATIBLE_PATHFINDING
	void indexedInsert(PathfindCellList& list);
#endif

	/// put self on "open" list in ascending cost order
	void putOnSortedOpenList( PathfindCellList &list );

	/// remove self from "open" list
	void removeFromOpenList( PathfindCellList &list );

	/// put self on "closed" list, return new list
	void putOnClosedList( PathfindCellList &list );

	/// remove self from "closed" list
	void removeFromClosedList( PathfindCellList &list );

	/// remove all cells from closed list.
	static Int releaseClosedList( PathfindCellList &list );

	/// remove all cells from closed list.
	static Int releaseOpenList( PathfindCellList &list );

	__forceinline PathfindCell *getNextOpen() {PathfindCellInfo* info = inf(); return info->m_nextOpen?info->m_nextOpen->m_cell: nullptr;}
	__forceinline PathfindCell *getPrevOpen() {PathfindCellInfo* info = inf(); return info->m_prevOpen?info->m_prevOpen->m_cell: nullptr;}

	// TheSuperHackers @refactor The cell keeps its own grid position, set when the grid is made, so the
	// position is known without a PathfindCellInfo. A cell that has an info still answers with the position
	// stored in the info: Pathfinder::getMoveAwayFromPath gives the start cell a position one cell off in x
	// (it moves startPos.x twice, where y was meant), and the search depends on that. Such infos are counted;
	// while there is none, the cell's own position is the answer.
	Bool hasOwnPosition(const ICoord2D &pos) const { return pos.x == (Int)m_xIndex && pos.y == (Int)m_yIndex; }
	__forceinline UnsignedShort getXIndex() const {if (!hasShiftedInfos()) return m_xIndex; PathfindCellInfo* info = inf(); return info ? (UnsignedShort)info->m_pos.x : m_xIndex;}
	__forceinline UnsignedShort getYIndex() const {if (!hasShiftedInfos()) return m_yIndex; PathfindCellInfo* info = inf(); return info ? (UnsignedShort)info->m_pos.y : m_yIndex;}
	void setIndex(Int x, Int y) { m_xIndex = (UnsignedShort)x; m_yIndex = (UnsignedShort)y; }

	/// save games: the cell exactly as it is, with its info. Links between infos are written as numbers
	/// of cells (cellNumbers, in the order Pathfinder::xferRequestQueue writes the cells).
	void saveGridState(std::vector<UnsignedInt> &out, const std::map<const PathfindCell *, UnsignedInt> &cellNumbers) const;
	void releaseInfoForLoad();	///< save games: give the info back, whatever the cell is
	Bool loadGridState(const std::vector<UnsignedInt> &in, size_t &pos);	///< save games: fields and info, without links
	Bool loadGridLinks(const std::vector<UnsignedInt> &in, size_t &pos, const std::vector<PathfindCell *> &cells);	///< save games: the links

	Bool isBlockedByAlly() const;
	void setBlockedByAlly(Bool blocked);

	__forceinline Bool getOpen() const {return inf()->m_open;}
	__forceinline Bool getClosed() const {return inf()->m_closed;}
	__forceinline UnsignedInt getCostSoFar() const {return inf()->m_costSoFar;}
	__forceinline UnsignedInt getTotalCost() const {return inf()->m_totalCost;}

	UnsignedInt getTotalCostDifference(PathfindCell& other) const;

	__forceinline void setCostSoFar(UnsignedInt cost) { PathfindCellInfo* info = inf(); if( info ) info->m_costSoFar = cost;}
	__forceinline void setTotalCost(UnsignedInt cost) { PathfindCellInfo* info = inf(); if( info ) info->m_totalCost = cost;}

	void setParentCell(PathfindCell* parent);
	void clearParentCell();
	void setParentCellHierarchical(PathfindCell* parent);
	__forceinline PathfindCell* getParentCell() const {PathfindCellInfo* info = inf(); return info ? info->m_pathParent ? info->m_pathParent->m_cell : nullptr : nullptr;}

	Bool startPathfind( PathfindCell *goalCell );
	Bool getPinched() const {return m_pinched;}
	void setPinched(Bool pinch) {m_pinched = pinch;	}

	Bool allocateInfo(const ICoord2D &pos);
	void releaseInfo();
	__forceinline Bool hasInfo() const {return inf()!=nullptr;}
	zoneStorageType getZone() const {return m_zone;}
	void setZone(zoneStorageType zone) {m_zone = zone;}
	void setGoalUnit(ObjectID unit, const ICoord2D &pos );
	void setGoalAircraft(ObjectID unit, const ICoord2D &pos );
	void setPosUnit(ObjectID unit, const ICoord2D &pos );
	__forceinline ObjectID getGoalUnit() const {PathfindCellInfo* info = inf(); return info?info->m_goalUnitID:INVALID_ID;}
	__forceinline ObjectID getGoalAircraft() const {PathfindCellInfo* info = inf(); return info?info->m_goalAircraftID:INVALID_ID;}
	__forceinline ObjectID getPosUnit() const {PathfindCellInfo* info = inf(); return info?info->m_posUnitID:INVALID_ID;}

	ObjectID getObstacleID() const;

	void setLayer( PathfindLayerEnum layer ) { m_layer = layer; }	///< set the cell layer
	PathfindLayerEnum getLayer() const { return (PathfindLayerEnum)m_layer; }				///< get the cell layer

	void setConnectLayer( PathfindLayerEnum layer ) { m_connectsToLayer = layer; }	///< set the cell layer	connect id
	PathfindLayerEnum getConnectLayer() const { return (PathfindLayerEnum)m_connectsToLayer; }				///< get the cell layer connect id

	static Bool typesMatch(const PathfindCell& targetCell, const PathfindCell& sourceCell);
	static Bool waterGround(const PathfindCell& targetCell, const PathfindCell& sourceCell);
	static Bool groundRubble(const PathfindCell& targetCell, const PathfindCell& sourceCell);
	static Bool terrain(const PathfindCell& targetCell, const PathfindCell& sourceCell);
	static Bool crusherGround(const PathfindCell& targetCell, const PathfindCell& sourceCell);
	static Bool groundCliff(const PathfindCell& targetCell, const PathfindCell& sourceCell);

private:
	friend class PathfindInfoOverlay;
	PathfindCellInfo* inf() const;	///< the cell's info, from the active PathfindInfoOverlay if there is one
	static Bool hasShiftedInfos();	///< an info, in the grid or in the active overlay, has another position than its cell

	PathfindCellInfo *m_info;
	ObjectID m_obstacleID;	                  ///< the object ID who overlaps this cell
	UnsignedShort m_xIndex;                   ///< grid position of this cell
	UnsignedShort m_yIndex;
	UnsignedInt m_blockedByAlly : 1;          ///< True if this cell is blocked by an allied unit.
	UnsignedInt m_obstacleIsFence : 1;        ///< True if occupied by a fence.
	UnsignedInt m_obstacleIsTransparent : 1;  ///< True if obstacle is transparent (undefined if obstacleid is invalid)

	zoneStorageType m_zone : 14;              ///< Zone. Each zone is a set of adjacent terrain type.  If from & to in the same zone, you can successfully pathfind.  If not,
	                                          /// you still may be able to if you can cross multiple terrain types.
	UnsignedShort m_aircraftGoal : 1;         ///< This is an aircraft goal cell.
	UnsignedShort m_pinched : 1;              ///< This cell is surrounded by obstacle cells.
	UnsignedByte m_type : 4;                  ///< what type of cell terrain this is.
	UnsignedByte m_flags : 4;                 ///< what type of units are in or moving through this cell.
	UnsignedByte m_connectsToLayer : 4;       ///< This cell can pathfind onto this layer, if > LAYER_TOP.
	UnsignedByte m_layer : 4;                 ///< Layer of this cell.
};

typedef PathfindCell *PathfindCellP;

// TheSuperHackers @refactor The PathfindCellInfos that a path search reads and writes. A search used to
// write them into the grid directly. While an overlay is active (s_active), a cell takes its info from
// the overlay: the first time a search touches a cell, the overlay copies the cell's info, if it has one;
// infos that the search allocates and releases come from the overlay's own pool. The overlay counts the
// infos left in the shared pool as the shared pool would, so a search runs out of infos at the same
// point. apply() writes the result into the grid: it releases and allocates the shared infos the search
// released and allocated, and copies the values, with the links between infos turned into grid infos.
// This keeps everything a search changes in the cell infos in one place, a step towards searches that do
// not write the shared grid while they run.
class PathfindInfoOverlay
{
public:
	PathfindInfoOverlay();
	~PathfindInfoOverlay();

	void clearCellBlocks();																///< the grid is gone
	void addCellBlock(const PathfindCell* first, Int count);	///< a block of grid cells, the ground first
	Int getCellCount() const { return m_cellCount; }			///< cells in all blocks

	void begin(Int cellCount);	///< start of a search; cellCount is the number of cells of the grid
	void apply();								///< end of a search: write the infos into the grid

	__forceinline PathfindCellInfo* infoOf(const PathfindCell* cell)
	{
		Slot& slot = m_slots[numberOf(cell)];
		if (slot.m_generation == m_generation)
			return slot.m_info;
		return firstTouch(cell, slot);
	}
	PathfindCellInfo* allocate(PathfindCell* cell, const ICoord2D& pos);	///< as PathfindCellInfo::getACellInfo
	void release(PathfindCell* cell);																			///< as PathfindCellInfo::releaseACellInfo

	static PathfindInfoOverlay* s_active;	///< the overlay of the running search, or null
	Bool hasShiftedInfos() const { return m_shifted != 0; }	///< the search allocated an info with another position than its cell

private:
	struct Slot
	{
		UnsignedInt m_generation;	///< the slot is valid if it equals m_generation
		UnsignedInt m_listed;			///< the cell is in m_touched if it equals m_generation
		PathfindCellInfo* m_info;	///< the cell's info during the search, null if it has none
	};

	struct CellBlock
	{
		const PathfindCell* m_first;
		const PathfindCell* m_end;
		Int m_number;							///< number of m_first
	};
	enum { MAX_CELL_BLOCKS = LAYER_LAST + 2 };

	/// The number of a cell in the whole grid: its block's first number plus its place in the block.
	__forceinline Int numberOf(const PathfindCell* cell) const
	{
		if (cell >= m_blocks[0].m_first && cell < m_blocks[0].m_end)
			return (Int)(cell - m_blocks[0].m_first);
		return layerNumberOf(cell);
	}
	Int layerNumberOf(const PathfindCell* cell) const;

	PathfindCellInfo* firstTouch(const PathfindCell* cell, Slot& slot);
	PathfindCellInfo* newInfo();
	PathfindCellInfo* toGrid(PathfindCellInfo* info) const;
	void copyToGrid(PathfindCell* cell, const PathfindCellInfo* info);
	Bool isOwn(const PathfindCellInfo* info) const { return info >= m_pool && info < m_pool + m_poolSize; }
	void list(PathfindCell* cell, Slot& slot)
	{
		if (slot.m_listed != m_generation) {
			slot.m_listed = m_generation;
			m_touched[m_touchedCount++] = cell;
		}
	}

	PathfindInfoOverlay(const PathfindInfoOverlay&);
	PathfindInfoOverlay& operator=(const PathfindInfoOverlay&);

	CellBlock m_blocks[MAX_CELL_BLOCKS];	///< the cell blocks of the grid, the ground first
	Int m_blockCount;
	Int m_cellCount;
	Slot* m_slots;									///< one per cell, by numberOf()
	Int m_slotCount;
	UnsignedInt m_generation;
	PathfindCell** m_touched;				///< the cells that had or got an info during the search
	Int m_touchedCount;
	PathfindCellInfo* m_pool;				///< infos of the overlay
	Int m_poolSize;
	Int m_poolUsed;
	PathfindCellInfo* m_poolFree;		///< released infos of the overlay, linked by m_pathParent
	Int m_free;											///< infos left in the shared pool, as the search sees it
	Int m_shifted;									///< infos allocated in this search with another position than their cell
};

__forceinline Bool PathfindCell::hasShiftedInfos()
{
	if (PathfindCellInfo::getShiftedCount() != 0)
		return true;
#if PATHFIND_INFO_OVERLAY
	PathfindInfoOverlay* overlay = PathfindInfoOverlay::s_active;
	return overlay && overlay->hasShiftedInfos();
#else
	return false;
#endif
}

__forceinline PathfindCellInfo* PathfindCell::inf() const
{
#if PATHFIND_INFO_OVERLAY
	PathfindInfoOverlay* overlay = PathfindInfoOverlay::s_active;
	return overlay ? overlay->infoOf(this) : m_info;
#else
	return m_info;
#endif
}
