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

#include "GameLogic/Pathfinder/PathfindCellList.h"

// TheSuperHackers @refactor The state that a path search writes and that is not part of the grid: the open
// and closed lists, the tunneling flag, the obstacle to ignore and the count of cells used this frame. It
// used to be members of Pathfinder. Keeping it in one object is a step towards running searches with a
// context of their own; for now Pathfinder has one context and Pathfinder::search() returns it.
class PathfindSearchContext
{
public:
	PathfindSearchContext() : m_isTunneling(false), m_ignoreObstacleID(INVALID_ID), m_cumulativeCellsAllocated(0) {}

	PathfindCellList m_openList;    ///< Cells ready to be explored
	PathfindCellList m_closedList;  ///< Cells already explored
	Bool m_isTunneling;             ///< True if path started in an obstacle
	ObjectID m_ignoreObstacleID;    ///< Ignore the given obstacle
	Int m_cumulativeCellsAllocated; ///< Cells released by the searches of this frame, limits the queue

private:
	PathfindSearchContext(const PathfindSearchContext&);
	PathfindSearchContext& operator=(const PathfindSearchContext&);
};
