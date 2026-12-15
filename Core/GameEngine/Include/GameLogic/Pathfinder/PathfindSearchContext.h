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

#include "GameLogic/Pathfinder/PathfindCell.h"
#include "GameLogic/Pathfinder/PathfindCellList.h"
#include "GameLogic/Pathfinder/PathfindZoneManager.h"

// TheSuperHackers @refactor The state that a path search writes and that is not part of the grid: the open
// and closed lists, the tunneling flag, the obstacle to ignore and the count of cells used this frame. It
// used to be members of Pathfinder. Keeping it in one object is a step towards running searches with a
// context of their own; for now Pathfinder has one context and Pathfinder::search() returns it.
class PathfindSearchContext
{
public:
	PathfindSearchContext() : m_isTunneling(false), m_ignoreObstacleID(INVALID_ID), m_cumulativeCellsAllocated(0),
		m_passable(nullptr), m_passableCount(0) { m_passableExtent.x = m_passableExtent.y = 0; }
	~PathfindSearchContext() { delete [] m_passable; }

	// The "marked passable" flag of each zone block. The searches clear and set it to limit a search to the
	// zone blocks of a hierarchical path. It used to be kept in ZoneBlock; it is the same flag, block for
	// block, with the same bounds checks as PathfindZoneManager had.
	void resetPassable(const ICoord2D& blockExtent); ///< new zone blocks: all passable, as a new ZoneBlock
	void clearPassableFlags() { memset(m_passable, 0, m_passableCount); }
	void setAllPassable() { memset(m_passable, 1, m_passableCount); }
	void setPassable(Int cellX, Int cellY, Bool passable)
	{
		Int blockX = cellX/PathfindZoneManager::ZONE_BLOCK_SIZE;
		Int blockY = cellY/PathfindZoneManager::ZONE_BLOCK_SIZE;
		if (blockX<0 || blockX>=m_passableExtent.x) {
			DEBUG_CRASH(("Invalid block."));
			return;
		}
		if (blockY<0 || blockY>=m_passableExtent.y) {
			DEBUG_CRASH(("Invalid block."));
			return;
		}
		m_passable[blockX*m_passableExtent.y + blockY] = passable ? 1 : 0;
	}
	Bool isPassable(Int cellX, Int cellY) const
	{
		Int blockX = cellX/PathfindZoneManager::ZONE_BLOCK_SIZE;
		Int blockY = cellY/PathfindZoneManager::ZONE_BLOCK_SIZE;
		if (blockX<0 || blockX>=m_passableExtent.x) {
			DEBUG_CRASH(("Invalid block."));
			return false;
		}
		if (blockY<0 || blockY>=m_passableExtent.y) {
			DEBUG_CRASH(("Invalid block."));
			return false;
		}
		return m_passable[blockX*m_passableExtent.y + blockY] != 0;
	}
	// The "blocked by ally" mark of a cell. A search sets it on the cells it examines and buildActualPath
	// reads it, also on cells that an earlier search marked (hierarchical paths do not set it), so the mark
	// stays on the cell between searches. This context keeps it on the cell.
	void setBlockedByAlly(PathfindCell* cell, Bool blocked) { cell->setBlockedByAlly(blocked); }
	Bool isBlockedByAlly(const PathfindCell* cell) const { return cell->isBlockedByAlly(); }

	Bool clipIsPassable(Int cellX, Int cellY) const
	{
		Int blockX = cellX/PathfindZoneManager::ZONE_BLOCK_SIZE;
		Int blockY = cellY/PathfindZoneManager::ZONE_BLOCK_SIZE;
		if (blockX<0 || blockX>=m_passableExtent.x) {
			return false;
		}
		if (blockY<0 || blockY>=m_passableExtent.y) {
			return false;
		}
		return m_passable[blockX*m_passableExtent.y + blockY] != 0;
	}

	PathfindCellList m_openList;    ///< Cells ready to be explored
	PathfindCellList m_closedList;  ///< Cells already explored
	Bool m_isTunneling;             ///< True if path started in an obstacle
	ObjectID m_ignoreObstacleID;    ///< Ignore the given obstacle
	Int m_cumulativeCellsAllocated; ///< Cells released by the searches of this frame, limits the queue
	PathfindInfoOverlay m_overlay;  ///< the cell infos of the running search

private:
	UnsignedByte* m_passable;       ///< one byte per zone block, x major as PathfindZoneManager
	Int m_passableCount;
	ICoord2D m_passableExtent;

	PathfindSearchContext(const PathfindSearchContext&);
	PathfindSearchContext& operator=(const PathfindSearchContext&);
};

inline void PathfindSearchContext::resetPassable(const ICoord2D& blockExtent)
{
	const Int count = blockExtent.x * blockExtent.y;
	if (count != m_passableCount) {
		delete [] m_passable;
		m_passable = count > 0 ? MSGNEW("PathfindPassable") UnsignedByte[count] : nullptr;
		m_passableCount = count;
	}
	m_passableExtent = blockExtent;
	setAllPassable();
}
