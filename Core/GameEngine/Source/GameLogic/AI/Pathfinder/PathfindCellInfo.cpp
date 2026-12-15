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

#include "PreRTS.h"
#include "GameLogic/Pathfinder/PathfindCellInfo.h"
#include "GameLogic/Pathfinder/PathfindCell.h"

constexpr const UnsignedInt CELL_INFOS_TO_ALLOCATE = 30000;
#if !PRESERVE_RETAIL_PATHFIND_CELL_INFO_POOL
// The pool has an info for every cell of the map, so one search takes at most this many infos.
// Without the limit a search that finds its goal far away runs through the whole map.
constexpr const Int CELL_INFOS_PER_SEARCH = 30000;
Int PathfindCellInfo::s_searchBase = -1;
Bool PathfindCellInfo::s_searchRanOut = false;
#endif

PathfindCellInfo *PathfindCellInfo::s_infoArray = nullptr;
PathfindCellInfo *PathfindCellInfo::s_firstFree = nullptr;
Int PathfindCellInfo::s_freeCount = 0;
Int PathfindCellInfo::s_shiftedCount = 0;
Int PathfindCellInfo::s_poolSize = 0;

Int PathfindCellInfo::getPoolSize()
{
	return s_poolSize;
}

#if RETAIL_COMPATIBLE_PATHFINDING
void PathfindCellInfo::forceCleanPathFindCellInfos()
{
	for (Int i = 0; i < s_poolSize - 1; i++) {
		s_infoArray[i].m_nextOpen = nullptr;
		s_infoArray[i].m_prevOpen = nullptr;
		s_infoArray[i].m_open = FALSE;
		s_infoArray[i].m_closed = FALSE;
	}
}
#endif

/**
 * Allocates a pool of pathfind cell infos.
 */
void PathfindCellInfo::allocateCellInfos(Int count)
{
	releaseCellInfos();
	s_poolSize = count > (Int)CELL_INFOS_TO_ALLOCATE ? count : (Int)CELL_INFOS_TO_ALLOCATE;
	s_infoArray = MSGNEW("PathfindCellInfo") PathfindCellInfo[s_poolSize];	// pool[]ify
	s_infoArray[s_poolSize-1].m_pathParent = nullptr;
	s_infoArray[s_poolSize-1].m_isFree = true;
	s_firstFree = s_infoArray;
	s_freeCount = s_poolSize;
	s_shiftedCount = 0;
	for (Int i=0; i<s_poolSize-1; i++) {
		s_infoArray[i].m_pathParent = &s_infoArray[i+1];
		s_infoArray[i].m_isFree = true;
	}
}

/**
 * Releases a pool of pathfind cell infos.
 */
void PathfindCellInfo::releaseCellInfos()
{
	if (s_infoArray==nullptr) {
		return; // haven't allocated any yet.
	}
	Int count=0;
	while (s_firstFree) {
		count++;
		DEBUG_ASSERTCRASH(s_firstFree->m_isFree, ("Should be freed."));
		s_firstFree = s_firstFree->m_pathParent;
	}
	DEBUG_ASSERTCRASH(count==s_poolSize, ("Error - Allocated cellinfos."));
	delete[] s_infoArray;
	s_infoArray = nullptr;
	s_firstFree = nullptr;
	s_freeCount = 0;
	s_shiftedCount = 0;
	s_poolSize = 0;
}

/**
 * Gets a pathfindcellinfo.
 */
PathfindCellInfo *PathfindCellInfo::getACellInfo(PathfindCell *cell,const ICoord2D &pos)
{
#if !PRESERVE_RETAIL_PATHFIND_CELL_INFO_POOL
	if (s_searchBase >= 0 && (s_poolSize - s_freeCount) - s_searchBase >= CELL_INFOS_PER_SEARCH) {
		s_searchRanOut = true;
		return nullptr;	// this search used up its share, as if the pool had run out
	}
	if (!s_firstFree) {
		s_searchRanOut = true;
	}
#endif
	PathfindCellInfo *info = s_firstFree;
	if (s_firstFree) {
		DEBUG_ASSERTCRASH(s_firstFree->m_isFree, ("Should be freed."));
		s_firstFree = s_firstFree->m_pathParent;
		--s_freeCount;
		info->init(cell, pos);
		if (!cell->hasOwnPosition(pos)) {
			++s_shiftedCount;
		}
	}
	return info;
}

/**
 * Sets the values of a newly allocated info.
 */
void PathfindCellInfo::init(PathfindCell *cell, const ICoord2D &pos)
{
	m_isFree = false;  // Just allocated it.
	m_cell = cell;
	m_pos = pos;

	m_nextOpen = nullptr;
	m_prevOpen = nullptr;
	m_pathParent = nullptr;
	m_costSoFar = 0;
	m_totalCost = 0;
	m_openListCost = 0;
	m_open = 0;
	m_closed = 0;
	m_obstacleID = INVALID_ID;
	m_goalUnitID = INVALID_ID;
	m_posUnitID = INVALID_ID;
	m_goalAircraftID = INVALID_ID;
	m_obstacleIsFence = false;
	m_obstacleIsTransparent = false;
	m_blockedByAlly = false;
}

/**
 * Returns a pathfindcellinfo.
 */
void PathfindCellInfo::releaseACellInfo(PathfindCellInfo *theInfo)
{
	DEBUG_ASSERTCRASH(!theInfo->m_isFree, ("Shouldn't be free."));
	//@ todo -fix this assert on usa04.  jba.
	//DEBUG_ASSERTCRASH(theInfo->m_obstacleID==0, ("Shouldn't be obstacle."));
	if (!theInfo->m_cell->hasOwnPosition(theInfo->m_pos)) {
		--s_shiftedCount;
	}
	theInfo->m_pathParent = s_firstFree;
	s_firstFree = theInfo;
	s_firstFree->m_isFree = true;
	++s_freeCount;
}
