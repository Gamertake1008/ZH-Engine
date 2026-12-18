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

#include "GameLogic/Object.h"
#include "GameLogic/Pathfinder/PathfindCell.h"
#include "GameLogic/Pathfinder/PathfindCellInfo.h"
#include "GameLogic/Pathfinder/PathfindCellList.h"
#include "GameLogic/Pathfinder/PathfindConstants.h"
#include "GameLogic/Module/BodyModule.h"
#include <map>

/**
 * Constructor
 */
PathfindCell::PathfindCell() :m_info(nullptr), m_xIndex(0), m_yIndex(0)
{
	reset();
}

/**
 * Destructor
 */
PathfindCell::~PathfindCell()
{
	if (m_info) PathfindCellInfo::releaseACellInfo(m_info);
	m_info = nullptr;
	static Bool warn = true;
	if (warn) {
		warn = false;
		DEBUG_LOG( ("PathfindCell::~PathfindCell m_info Allocated."));
	}
}

/**
 * Reset the cell to default values
 */
void PathfindCell::reset()
{
	m_type = CELL_CLEAR;
	m_flags = NO_UNITS;
	m_zone = 0;
	m_aircraftGoal = false;
	m_pinched = false;
	DEBUG_ASSERTCRASH(PathfindInfoOverlay::s_active == nullptr, ("Cell reset during a search."));
	if (m_info) {
		m_info->m_obstacleID = INVALID_ID;
		PathfindCellInfo::releaseACellInfo(m_info);
		m_info = nullptr;
	}
	m_obstacleID = INVALID_ID;
	m_blockedByAlly = false;
	m_obstacleIsFence = false;
	m_obstacleIsTransparent = false;

	m_connectsToLayer = LAYER_INVALID;
	m_layer = LAYER_GROUND;

}

/**
 * Reset the pathfinding values in the cell.
 */
Bool PathfindCell::startPathfind( PathfindCell *goalCell  )
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	inf()->m_nextOpen = nullptr;
	inf()->m_prevOpen = nullptr;
	inf()->m_pathParent = nullptr;
	inf()->m_costSoFar = 0;		// start node, no cost to get here
	inf()->m_totalCost = 0;
	if (goalCell) {
		inf()->m_totalCost = costToGoal( goalCell );
	}
#if RETAIL_COMPATIBLE_PATHFINDING
	if (!s_useFixedPathfinding) {
		inf()->m_open = TRUE;
	} else
#endif
	{
		inf()->m_open = FALSE;
	}
	inf()->m_closed = FALSE;
	return true;
}

/**
 * Set the blocked by ally flag on the pathfind cell info.
 */
Bool PathfindCell::isBlockedByAlly() const
{
#if RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
	if (s_useFixedPathfinding) {
		return m_blockedByAlly;
	}

	return inf()->m_blockedByAlly;
#else
	return m_blockedByAlly;
#endif
}

void PathfindCell::setBlockedByAlly(Bool blocked)
{
#if RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
	if (s_useFixedPathfinding) {
		m_blockedByAlly = (blocked != 0);
		return;
	}

	inf()->m_blockedByAlly = (blocked != 0);
#else
	m_blockedByAlly = (blocked != 0);
#endif
}

/**
 * Determine absolute total path cost difference between two cells.
 * Returns UINT_MAX if used with an uninitialised cell, so will be sorted as maximally dissimilar.
 */
UnsignedInt PathfindCell::getTotalCostDifference(PathfindCell& other) const
{
	if (inf() && other.inf())
		return abs((Int)inf()->m_totalCost - (Int)other.inf()->m_totalCost);

	return UINT_MAX;
}

/**
 * Set the parent pointer.
 */
void PathfindCell::setParentCell( PathfindCell* parent  )
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	inf()->m_pathParent = parent->inf();
	Int dx = inf()->m_pos.x - parent->inf()->m_pos.x;
	Int dy = inf()->m_pos.y - parent->inf()->m_pos.y;
	if (dx<-1 || dx>1 || dy<-1 || dy>1) {
		DEBUG_CRASH(("Invalid parent index."));
	}
}

/**
 * Set the parent pointer.
 */
void PathfindCell::setParentCellHierarchical( PathfindCell* parent  )
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	inf()->m_pathParent = parent->inf();
}

/**
 * Reset the parent cell.
 */
void PathfindCell::clearParentCell(  )
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	inf()->m_pathParent = nullptr;
}


// TheSuperHackers @fix Judgement 18/12/2026 Save games. The grid keeps what earlier searches and units left in
// it: which unit stands in or heads for a cell, which of two overlapping structures owns a cell, cells blocked
// by allies, infos that are never given back (on structures). A loaded game built the grid again from the
// objects, in another order and without these, and searched paths differently. So every cell is saved as it is.
// Record: bits, obstacle; with an info: position, units, obstacle, costs, flags, parent, next and previous open.
enum { GRID_LINK_NONE = 0xffffffff };

void PathfindCell::saveGridState(std::vector<UnsignedInt> &out, const std::map<const PathfindCell *, UnsignedInt> &cellNumbers) const
{
	auto gridLinkOf = [](const PathfindCellInfo *info, const std::map<const PathfindCell *, UnsignedInt> &numbers) -> UnsignedInt
	{
		if (info == nullptr || info->m_cell == nullptr)
			return GRID_LINK_NONE;
		std::map<const PathfindCell *, UnsignedInt>::const_iterator it = numbers.find(info->m_cell);
		return it == numbers.end() ? (UnsignedInt)GRID_LINK_NONE : it->second;
	};
	const UnsignedInt bits = (UnsignedInt)m_type | ((UnsignedInt)m_flags << 4) | ((UnsignedInt)m_aircraftGoal << 8)
		| ((UnsignedInt)m_pinched << 9) | ((UnsignedInt)m_blockedByAlly << 10) | ((UnsignedInt)m_obstacleIsFence << 11)
		| ((UnsignedInt)m_obstacleIsTransparent << 12) | ((UnsignedInt)m_connectsToLayer << 16) | ((UnsignedInt)m_layer << 20)
		| ((m_info ? 1u : 0u) << 24);
	out.push_back(bits);
	out.push_back((UnsignedInt)m_obstacleID);
	if (!m_info)
		return;
	out.push_back((UnsignedInt)m_info->m_pos.x);
	out.push_back((UnsignedInt)m_info->m_pos.y);
	out.push_back((UnsignedInt)m_info->m_goalUnitID);
	out.push_back((UnsignedInt)m_info->m_posUnitID);
	out.push_back((UnsignedInt)m_info->m_goalAircraftID);
	out.push_back((UnsignedInt)m_info->m_obstacleID);
	out.push_back((UnsignedInt)m_info->m_totalCost | ((UnsignedInt)m_info->m_costSoFar << 16));
	out.push_back((UnsignedInt)m_info->m_openListCost | ((UnsignedInt)m_info->m_blockedByAlly << 16)
		| ((UnsignedInt)m_info->m_obstacleIsFence << 17) | ((UnsignedInt)m_info->m_obstacleIsTransparent << 18)
		| ((UnsignedInt)m_info->m_open << 19) | ((UnsignedInt)m_info->m_closed << 20));
	out.push_back(gridLinkOf(m_info->m_pathParent, cellNumbers));
	out.push_back(gridLinkOf(m_info->m_nextOpen, cellNumbers));
	out.push_back(gridLinkOf(m_info->m_prevOpen, cellNumbers));
}

void PathfindCell::releaseInfoForLoad()
{
	if (m_info)
	{
		m_info->m_nextOpen = nullptr;
		m_info->m_prevOpen = nullptr;
		PathfindCellInfo::releaseACellInfo(m_info);
		m_info = nullptr;
	}
}

Bool PathfindCell::loadGridState(const std::vector<UnsignedInt> &in, size_t &pos)
{
	if (pos + 2 > in.size())
		return FALSE;
	const UnsignedInt bits = in[pos++];
	m_type = bits & 0xf;
	m_flags = (bits >> 4) & 0xf;
	m_aircraftGoal = (bits >> 8) & 1;
	m_pinched = (bits >> 9) & 1;
	m_blockedByAlly = (bits >> 10) & 1;
	m_obstacleIsFence = (bits >> 11) & 1;
	m_obstacleIsTransparent = (bits >> 12) & 1;
	m_connectsToLayer = (bits >> 16) & 0xf;
	m_layer = (bits >> 20) & 0xf;
	m_obstacleID = (ObjectID)in[pos++];
	if (((bits >> 24) & 1) == 0)
		return TRUE;
	if (pos + 11 > in.size())
		return FALSE;
	ICoord2D infoPos;
	infoPos.x = (Int)in[pos++];
	infoPos.y = (Int)in[pos++];
	m_info = PathfindCellInfo::getACellInfo(this, infoPos);
	if (!m_info)
		return FALSE;
	m_info->m_goalUnitID = (ObjectID)in[pos++];
	m_info->m_posUnitID = (ObjectID)in[pos++];
	m_info->m_goalAircraftID = (ObjectID)in[pos++];
	m_info->m_obstacleID = (ObjectID)in[pos++];
	const UnsignedInt costs = in[pos++];
	m_info->m_totalCost = (UnsignedShort)(costs & 0xffff);
	m_info->m_costSoFar = (UnsignedShort)(costs >> 16);
	const UnsignedInt more = in[pos++];
	m_info->m_openListCost = (UnsignedShort)(more & 0xffff);
	m_info->m_blockedByAlly = (more >> 16) & 1;
	m_info->m_obstacleIsFence = (more >> 17) & 1;
	m_info->m_obstacleIsTransparent = (more >> 18) & 1;
	m_info->m_open = (more >> 19) & 1;
	m_info->m_closed = (more >> 20) & 1;
	pos += 3;	// links: loadGridLinks
	return TRUE;
}

Bool PathfindCell::loadGridLinks(const std::vector<UnsignedInt> &in, size_t &pos, const std::vector<PathfindCell *> &cells)
{
	if (pos + 2 > in.size())
		return FALSE;
	const UnsignedInt bits = in[pos];
	pos += 2;
	if (((bits >> 24) & 1) == 0)
		return TRUE;
	if (pos + 11 > in.size() || !m_info)
		return FALSE;
	pos += 8;
	PathfindCellInfo **links[3] = { &m_info->m_pathParent, &m_info->m_nextOpen, &m_info->m_prevOpen };
	for (Int k = 0; k < 3; ++k)
	{
		const UnsignedInt number = in[pos++];
		if (number == GRID_LINK_NONE)
		{
			*links[k] = nullptr;
			continue;
		}
		if (number >= cells.size() || cells[number]->m_info == nullptr)
			return FALSE;
		*links[k] = cells[number]->m_info;
	}
	return TRUE;
}

/**
 * Allocates an info record for a cell.
 */
Bool PathfindCell::allocateInfo( const ICoord2D &pos )
{
#if PATHFIND_INFO_OVERLAY
	if (PathfindInfoOverlay* overlay = PathfindInfoOverlay::s_active) {
		if (!overlay->infoOf(this)) {
			return overlay->allocate(this, pos) != nullptr;
		}
		return true;
	}
#endif
	if (!m_info) {
		m_info = PathfindCellInfo::getACellInfo(this, pos);
		return (m_info != nullptr);
	}
	return true;
}

/**
 * Releases an info record for a cell.
 */
void PathfindCell::releaseInfo()
{
	// TheSuperHackers @bugfix Mauller/SkyAero 05/06/2025 Parent cell links need clearing to prevent dangling pointers on starting points that can link them to an invalid parent cell.
	// Parent cells are only cleared within Pathfinder::prependCells, so cells that do not make it onto the final path do not get their parent cell cleared.
	// Cells with a special flags also do not get their PathfindCellInfo cleared and therefore can leave a parent cell set on a starting cell.
#if RETAIL_COMPATIBLE_PATHFINDING
	if (s_useFixedPathfinding)
#endif
	{
		if (inf()) {
			inf()->m_pathParent = nullptr;
		}
	}

	if (m_type == CELL_OBSTACLE || m_flags != NO_UNITS || m_aircraftGoal) {
		return;
	}

	if (!inf()) {
		return;
	}

	DEBUG_ASSERTCRASH(inf()->m_prevOpen==nullptr && inf()->m_nextOpen==nullptr, ("Shouldn't be linked."));
	DEBUG_ASSERTCRASH(inf()->m_open==0 && inf()->m_closed==0, ("Shouldn't be linked."));
	DEBUG_ASSERTCRASH(inf()->m_goalUnitID==INVALID_ID && inf()->m_posUnitID==INVALID_ID, ("Shouldn't be occupied."));
	DEBUG_ASSERTCRASH(inf()->m_goalAircraftID==INVALID_ID , ("Shouldn't be occupied by aircraft."));
	if (inf()->m_prevOpen || inf()->m_nextOpen || inf()->m_open || inf()->m_closed) {
		// Bad release.  Skip for now, better leak than crash.  jba.
		return;
	}

#if PATHFIND_INFO_OVERLAY
	if (PathfindInfoOverlay* overlay = PathfindInfoOverlay::s_active) {
		overlay->release(this);
		return;
	}
#endif
	PathfindCellInfo::releaseACellInfo(m_info);
	m_info = nullptr;

}

/**
 * Sets the goal unit into the info record for a cell.
 */
void PathfindCell::setGoalUnit(ObjectID unitID, const ICoord2D &pos )
{
	if (unitID==INVALID_ID) {
		// removing goal.
		if (inf()) {
			inf()->m_goalUnitID = INVALID_ID;
			if (inf()->m_posUnitID == INVALID_ID) {
				// No units here.
				DEBUG_ASSERTCRASH(m_flags==UNIT_GOAL, ("Bad flags."));
				m_flags = NO_UNITS;
				releaseInfo();
			} else{
				m_flags = UNIT_PRESENT_MOVING;
			}
		}	else {
			DEBUG_ASSERTCRASH(m_flags == NO_UNITS, ("Bad flags."));
		}
	} else {
		// adding goal.
		if (!inf()) {
			DEBUG_ASSERTCRASH(m_flags == NO_UNITS, ("Bad flags."));
			allocateInfo(pos);
		}
		if (!inf()) {
			DEBUG_CRASH(("Ran out of pathfind cells - fatal error!!!!! jba."));
			return;
		}
		inf()->m_goalUnitID = unitID;
		if (unitID==inf()->m_posUnitID) {
			m_flags = UNIT_PRESENT_FIXED;
		} else if (inf()->m_posUnitID==INVALID_ID) {
			m_flags = UNIT_GOAL;
		}	else {
			m_flags = UNIT_GOAL_OTHER_MOVING;
		}
	}
}


/**
 * Sets the goal aircraft into the info record for a cell.
 */
void PathfindCell::setGoalAircraft(ObjectID unitID, const ICoord2D &pos )
{
	if (unitID==INVALID_ID) {
		// removing goal.
		if (inf()) {
			inf()->m_goalAircraftID = INVALID_ID;
			m_aircraftGoal = false;
			releaseInfo();
		}	else {
			DEBUG_ASSERTCRASH(m_aircraftGoal==false, ("Bad flags."));
		}
	} else {
		// adding goal.
		if (!inf()) {
			DEBUG_ASSERTCRASH(m_aircraftGoal==false, ("Bad flags."));
			allocateInfo(pos);
		}
		if (!inf()) {
			DEBUG_CRASH(("Ran out of pathfind cells - fatal error!!!!! jba."));
			return;
		}
		inf()->m_goalAircraftID = unitID;
		m_aircraftGoal = true;
	}
}


/**
 * Sets the position unit into the info record for a cell.
 */
void PathfindCell::setPosUnit(ObjectID unitID, const ICoord2D &pos )
{
	if (unitID==INVALID_ID) {
		// removing position.
		if (inf()) {
			inf()->m_posUnitID = INVALID_ID;
			if (inf()->m_goalUnitID == INVALID_ID) {
				// No units here.
				DEBUG_ASSERTCRASH(m_flags==UNIT_PRESENT_MOVING, ("Bad flags."));
				m_flags = NO_UNITS;
				releaseInfo();
			}	else {
				m_flags = UNIT_GOAL;
			}
		}	else {
			DEBUG_ASSERTCRASH(m_flags == NO_UNITS, ("Bad flags."));
		}
	} else {
		// adding goal.
		if (!inf()) {
			DEBUG_ASSERTCRASH(m_flags == NO_UNITS, ("Bad flags."));
			allocateInfo(pos);
		}
		if (!inf()) {
			DEBUG_CRASH(("Ran out of pathfind cells - fatal error!!!!! jba."));
			return;
		}
		if (inf()->m_goalUnitID!=INVALID_ID && (inf()->m_goalUnitID==inf()->m_posUnitID)) {
			// A unit is already occupying this cell.
			return;
		}
		inf()->m_posUnitID = unitID;
		if (unitID==inf()->m_goalUnitID) {
			m_flags = UNIT_PRESENT_FIXED;
		} else if (inf()->m_goalUnitID==INVALID_ID) {
			m_flags = UNIT_PRESENT_MOVING;
		}	else {
			m_flags = UNIT_GOAL_OTHER_MOVING;
		}
	}
}


/**
 * Return the relevant obstacle ID.
 */
ObjectID PathfindCell::getObstacleID() const
{
#if RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
	if (s_useFixedPathfinding) {
		return m_obstacleID;
	}

	return inf() ? inf()->m_obstacleID : INVALID_ID;
#else
	return m_obstacleID;
#endif
}


/**
 * Flag this cell as an obstacle, from the given one.
 * Return true if cell was flagged.
 */
Bool PathfindCell::setTypeAsObstacle( Object *obstacle, Bool isFence, const ICoord2D &pos )
{
	if (m_type!=CELL_CLEAR && m_type != CELL_IMPASSABLE) {
		return false;
	}

	Bool isRubble = false;
	if (obstacle->getBodyModule() && obstacle->getBodyModule()->getDamageState() == BODY_RUBBLE)
	{
		isRubble = true;
	}

	if (isRubble) {
		m_type = CELL_RUBBLE;
		m_obstacleID = INVALID_ID;
		m_obstacleIsFence = false;
		m_obstacleIsTransparent = false;
#if RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
		if (s_useFixedPathfinding) {
			return true;
		}

		if (inf()) {
			inf()->m_obstacleID = INVALID_ID;
			releaseInfo();
		}
#endif
		return true;
	}

	m_type = CELL_OBSTACLE;
	m_obstacleID = obstacle->getID();
	m_obstacleIsFence = isFence;
	m_obstacleIsTransparent = obstacle->isKindOf(KINDOF_CAN_SEE_THROUGH_STRUCTURE);
#if RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
	// TheSuperHackers @info In retail mode we need to track orphaned cells set as obstacles so we can cleanup and failover properly
	// So we always make sure to set and clear the local obstacle data on the PathfindCell regardless of retail compat or not
	if (s_useFixedPathfinding) {
		return true;
	}

	if (!m_info) {
		m_info = PathfindCellInfo::getACellInfo(this, pos);
		if (!m_info) {
			DEBUG_CRASH(("Not enough PathFindCellInfos in pool."));
			return false;
		}
	}
	m_info->m_obstacleID = obstacle->getID();
	m_info->m_obstacleIsFence = isFence;
	m_info->m_obstacleIsTransparent = obstacle->isKindOf(KINDOF_CAN_SEE_THROUGH_STRUCTURE);
#endif
	return true;
}

/**
 * Flag this cell as given type.
 */
void PathfindCell::setType( CellType type )
{
#if RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
	if (s_useFixedPathfinding) {
		if (m_obstacleID != INVALID_ID) {
			DEBUG_ASSERTCRASH(type == CELL_OBSTACLE, ("Wrong type."));
			m_type = CELL_OBSTACLE;
			return;
		}
	}

	if (inf() && (inf()->m_obstacleID != INVALID_ID)) {
		DEBUG_ASSERTCRASH(type==CELL_OBSTACLE, ("Wrong type."));
		m_type = CELL_OBSTACLE;
		return;
	}
#else
	if (m_obstacleID != INVALID_ID) {
		DEBUG_ASSERTCRASH(type == CELL_OBSTACLE, ("Wrong type."));
		m_type = CELL_OBSTACLE;
		return;
	}
#endif
	m_type = type;
}

/**
 * Unflag this cell as an obstacle, from the given one.
 * Return true if this cell was previously flagged as an obstacle by this object.
 */
Bool PathfindCell::removeObstacle( Object *obstacle )
{
	if (m_type == CELL_RUBBLE) {
		m_type = CELL_CLEAR;
	}
#if RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
	if (s_useFixedPathfinding) {
		if (m_obstacleID != obstacle->getID()) return false;
		m_type = CELL_CLEAR;
		m_obstacleID = INVALID_ID;
		m_obstacleIsFence = false;
		m_obstacleIsTransparent = false;
		return true;
	}

	if (!inf()) return false;
	if (inf()->m_obstacleID != obstacle->getID()) return false;
	m_type = CELL_CLEAR;
	inf()->m_obstacleID = INVALID_ID;
	releaseInfo();

#else
	if (m_obstacleID != obstacle->getID()) return false;
	m_type = CELL_CLEAR;
#endif
	m_obstacleID = INVALID_ID;
	m_obstacleIsFence = false;
	m_obstacleIsTransparent = false;
	return true;
}

#if RETAIL_COMPATIBLE_PATHFINDING
// Retail compatible insertion sort
void PathfindCell::forwardInsertionSortRetailCompatible(PathfindCellList& list)
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	DEBUG_ASSERTCRASH(inf()->m_closed == FALSE && inf()->m_open == FALSE, ("Serious error - Invalid flags. jba"));

	// mark the newCell as being on the open list
	inf()->m_open = true;
	inf()->m_closed = false;

	if (list.m_head == nullptr)
	{
		list.m_head = this;
		inf()->m_prevOpen = nullptr;
		inf()->m_nextOpen = nullptr;
		return;
	}

	// insertion sort
	PathfindCell* currentCell = list.m_head;
	PathfindCell* previousCell = nullptr;
	UnsignedInt cellCount = 0;
	while (currentCell && cellCount < PATHFIND_CELLS_PER_FRAME && currentCell->inf()->m_totalCost <= inf()->m_totalCost)
	{
		// Prevent a retail crash where a pathfindCell has an m_info with a dangling nextOpen pointer
		if (currentCell->inf()->m_nextOpen && !currentCell->inf()->m_nextOpen->m_cell->inf())
		{
			currentCell->inf()->m_nextOpen->m_cell = nullptr;
			currentCell->inf()->m_nextOpen = nullptr;
		}

		cellCount++;
		previousCell = currentCell;
		currentCell = currentCell->getNextOpen();
	}

	if (currentCell)
	{
		// insert just before "currentCell"
		if (currentCell->inf()->m_prevOpen)
			currentCell->inf()->m_prevOpen->m_nextOpen = this->inf();
		else
			list.m_head = this;

		inf()->m_prevOpen = currentCell->inf()->m_prevOpen;
		currentCell->inf()->m_prevOpen = this->inf();

		inf()->m_nextOpen = currentCell->inf();

	}
	else
	{
		// append after "previousCell" - we are at the end of the list
		previousCell->inf()->m_nextOpen = this->inf();
		inf()->m_prevOpen = previousCell->inf();
		inf()->m_nextOpen = nullptr;
	}
}
#endif

// Forward insertion sort, returns early if the list is being initialized or we are prepending the list
void PathfindCell::forwardInsertionSort(PathfindCellList& list)
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	DEBUG_ASSERTCRASH(inf()->m_closed == FALSE && inf()->m_open == FALSE, ("Serious error - Invalid flags. jba"));

	// mark the new cell as being on the open list
	inf()->m_open = true;
	inf()->m_closed = false;

	if (list.m_head == nullptr) {
		inf()->m_prevOpen = nullptr;
		inf()->m_nextOpen = nullptr;
		list.m_head = this;
		list.m_tail = this;
		return;
	}

	// If the node needs inserting before the current list head
	if (inf()->m_totalCost < list.m_head->inf()->m_totalCost) {
		inf()->m_prevOpen = nullptr;
		list.m_head->inf()->m_prevOpen = this->inf();
		inf()->m_nextOpen = list.m_head->inf();
		list.m_head = this;
		return;
	}

	// Traverse the list to find correct position
	PathfindCell* current = list.m_head;
	while (current->inf()->m_nextOpen && current->inf()->m_nextOpen->m_totalCost <= inf()->m_totalCost) {
		current = current->getNextOpen();
	}

	// Insert the new node in the correct position
	inf()->m_nextOpen = current->inf()->m_nextOpen;
	if (current->inf()->m_nextOpen != nullptr) {
		current->inf()->m_nextOpen->m_prevOpen = this->inf();
	}
	else {
		list.m_tail = this;
	}

	current->inf()->m_nextOpen = this->inf();
	inf()->m_prevOpen = current->inf();
}

// Reverse insertion sort, returns early if the list is being initialized or we are appending the list
void PathfindCell::reverseInsertionSort(PathfindCellList& list)
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	DEBUG_ASSERTCRASH(inf()->m_closed == FALSE && inf()->m_open == FALSE, ("Serious error - Invalid flags. jba"));

	// mark the new cell as being on the open list
	inf()->m_open = true;
	inf()->m_closed = false;

	if (list.m_tail == nullptr) {
		inf()->m_prevOpen = nullptr;
		inf()->m_nextOpen = nullptr;
		list.m_tail = this;
		list.m_head = this;
		return;
	}

	// If the node needs inserting after the current list tail
	if (inf()->m_totalCost >= list.m_tail->inf()->m_totalCost) {
		inf()->m_prevOpen = list.m_tail->inf();
		list.m_tail->inf()->m_nextOpen = this->inf();
		inf()->m_nextOpen = nullptr;
		list.m_tail = this;
		return;
	}

	// Traverse the list to find correct position
	PathfindCell* current = list.m_tail;
	while (current->inf()->m_prevOpen && current->inf()->m_prevOpen->m_totalCost > inf()->m_totalCost) {
		current = current->getPrevOpen();
	}

	// Insert the new node in the correct position
	inf()->m_prevOpen = current->inf()->m_prevOpen;
	if (current->inf()->m_prevOpen != nullptr) {
		current->inf()->m_prevOpen->m_nextOpen = this->inf();
	}
	else {
		list.m_head = this;
	}

	current->inf()->m_prevOpen = this->inf();
	inf()->m_nextOpen = current->inf();
}

#if !RETAIL_COMPATIBLE_PATHFINDING
// Insert at the same place as forwardInsertionSort and reverseInsertionSort, after the last cell whose cost is
// lower or equal, but find that place with the index instead of walking the list.
void PathfindCell::indexedInsert(PathfindCellList& list)
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	DEBUG_ASSERTCRASH(inf()->m_closed == FALSE && inf()->m_open == FALSE, ("Serious error - Invalid flags. jba"));

	PathfindOpenIndex& index = *list.m_index;

	// mark the new cell as being on the open list
	inf()->m_open = true;
	inf()->m_closed = false;

	const UnsignedInt cost = inf()->m_totalCost;
	inf()->m_openListCost = inf()->m_totalCost;

	const Int lowerOrEqual = index.findLowerOrEqual(cost);
	if (lowerOrEqual < 0) {
		// all cells cost more, insert at the head
		inf()->m_prevOpen = nullptr;
		inf()->m_nextOpen = list.m_head ? list.m_head->inf() : nullptr;
		if (list.m_head)
			list.m_head->inf()->m_prevOpen = this->inf();
		else
			list.m_tail = this;
		list.m_head = this;
	}
	else {
		// insert after the last cell of that cost
		PathfindCell* current = index.m_last[lowerOrEqual];
		inf()->m_nextOpen = current->inf()->m_nextOpen;
		if (current->inf()->m_nextOpen != nullptr)
			current->inf()->m_nextOpen->m_prevOpen = this->inf();
		else
			list.m_tail = this;
		current->inf()->m_nextOpen = this->inf();
		inf()->m_prevOpen = current->inf();
	}

	index.m_last[cost] = this;
	index.set(cost);
	++index.m_count;
}
#endif

/// put self on "open" list in ascending cost order, return new list
void PathfindCell::putOnSortedOpenList( PathfindCellList &list )
{
#if RETAIL_COMPATIBLE_PATHFINDING
	if (!s_useFixedPathfinding) {
		forwardInsertionSortRetailCompatible(list);
		return;
	}
#else
	if (!list.m_index)
		list.m_index = MSGNEW("PathfindOpenIndex") PathfindOpenIndex;
	indexedInsert(list);
	return;
#endif

	// TheSuperHackers @performance Mauller 20/03/2026 Implement reverse insertion sorting.
	// Long and complex paths often append PathfindCell's, with high total path costs, to the open list.
	// Appending and reverse traversal allow faster insertion of these cells, reducing pathfinding overhead by 50 - 66%.
	if (list.canReverseSort(*this)) {
		reverseInsertionSort(list);
	}
	else {
		forwardInsertionSort(list);
	}
}

/// remove self from "open" list
void PathfindCell::removeFromOpenList( PathfindCellList &list )
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	DEBUG_ASSERTCRASH(inf()->m_closed==FALSE && inf()->m_open==TRUE, ("Serious error - Invalid flags. jba"));
#if !RETAIL_COMPATIBLE_PATHFINDING
	// The callers may have changed m_totalCost already, the cell is filed under m_openListCost.
	if (list.m_index) {
		PathfindOpenIndex& index = *list.m_index;
		const UnsignedInt cost = inf()->m_openListCost;
		if (index.m_last[cost] == this) {
			PathfindCellInfo* prev = inf()->m_prevOpen;
			if (prev && prev->m_openListCost == cost)
				index.m_last[cost] = prev->m_cell;
			else
				index.clear(cost);
		}
		--index.m_count;
	}
#endif
	if (inf()->m_nextOpen)
		inf()->m_nextOpen->m_prevOpen = inf()->m_prevOpen;
	else {
		list.m_tail = getPrevOpen();
	}

	if (inf()->m_prevOpen)
		inf()->m_prevOpen->m_nextOpen = inf()->m_nextOpen;
	else
		list.m_head = getNextOpen();

	inf()->m_open = false;
	inf()->m_nextOpen = nullptr;
	inf()->m_prevOpen = nullptr;

}

/// remove all cells from "open" list
Int PathfindCell::releaseOpenList( PathfindCellList &list )
{
	Int count = 0;
	while (list.m_head) {
		count++;
		DEBUG_ASSERTCRASH(list.m_head->inf(), ("Has to have info."));
		DEBUG_ASSERTCRASH(list.m_head->inf()->m_closed==FALSE && list.m_head->inf()->m_open==TRUE, ("Serious error - Invalid flags. jba"));
		PathfindCell *cur = list.m_head;
		PathfindCellInfo *curInfo = list.m_head->inf();

#if RETAIL_COMPATIBLE_PATHFINDING
		// TheSuperHackers @info This is only here to catch a crash point in the retail compatible pathfinding
		// One crash mode is where a cell has no PathfindCellInfo, resulting in a nullptr access and a crash.
		// Therefore we signal that we need to clean the maps cells and the PathfindCellInfos
		if(!curInfo && !s_useFixedPathfinding) {
			s_useFixedPathfinding = true;
			s_forceCleanCells = true;
			return count;
		}
#endif

#if !RETAIL_COMPATIBLE_PATHFINDING
		if (list.m_index) {
			list.m_index->clear(curInfo->m_openListCost);
			--list.m_index->m_count;
		}
#endif
		if (curInfo->m_nextOpen) {
			list.m_head = curInfo->m_nextOpen->m_cell;
		} else {
			list.reset();
		}
		DEBUG_ASSERTCRASH(cur == curInfo->m_cell, ("Bad backpointer in PathfindCellInfo"));
		curInfo->m_nextOpen = nullptr;
		curInfo->m_prevOpen = nullptr;
		curInfo->m_open = FALSE;
		cur->releaseInfo();
	}
	return count;
}

/// remove all cells from "closed" list
Int PathfindCell::releaseClosedList( PathfindCellList &list )
{
	Int count = 0;
	while (list.m_head) {
		count++;
		DEBUG_ASSERTCRASH(list.m_head->inf(), ("Has to have info."));
		DEBUG_ASSERTCRASH(list.m_head->inf()->m_closed==TRUE && list.m_head->inf()->m_open==FALSE, ("Serious error - Invalid flags. jba"));
		PathfindCell *cur = list.m_head;
		PathfindCellInfo *curInfo = list.m_head->inf();
#if RETAIL_COMPATIBLE_PATHFINDING
		// TheSuperHackers @info This is only here to catch a crash point in the retail compatible pathfinding
		// One crash mode is where a cell has no PathfindCellInfo, resulting in a nullptr access and a crash.
		// Therefore we signal that we need to clean the maps cells and the PathfindCellInfos
		if(!curInfo && !s_useFixedPathfinding) {
			s_useFixedPathfinding = true;
			s_forceCleanCells = true;
			return count;
		}
#endif

		if (curInfo->m_nextOpen) {
			list.m_head = curInfo->m_nextOpen->m_cell;
		} else {
			list.reset();
		}
		DEBUG_ASSERTCRASH(cur == curInfo->m_cell, ("Bad backpointer in PathfindCellInfo"));
		curInfo->m_nextOpen = nullptr;
		curInfo->m_prevOpen = nullptr;
		curInfo->m_closed = FALSE;
		cur->releaseInfo();
	}
	return count;
}

/// put self on "closed" list, return new list
void PathfindCell::putOnClosedList( PathfindCellList &list )
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	DEBUG_ASSERTCRASH(inf()->m_closed==FALSE && inf()->m_open==FALSE, ("Serious error - Invalid flags. jba"));
	// only put on list if not already on it
	if (inf()->m_closed == FALSE)
	{
		inf()->m_closed = FALSE;
		inf()->m_closed = TRUE;

		inf()->m_prevOpen = nullptr;
		inf()->m_nextOpen = list.m_head ? list.m_head->inf() : nullptr;
		if (list.m_head)
#if RETAIL_COMPATIBLE_PATHFINDING
		// TheSuperHackers @info This is only here to catch a crash point in the retail compatible pathfinding
		// This crash mode occurs due to the closed list head not having an m_info associated with it
		// A node cannot be put onto the closed list without an m_info under normal conditions
		{
			if (list.m_head->inf())
			{
				list.m_head->inf()->m_prevOpen = this->inf();
			}
		}
#else
			list.m_head->inf()->m_prevOpen = this->inf();
#endif

		list.m_head = this;
	}

}

/// remove self from "closed" list
void PathfindCell::removeFromClosedList( PathfindCellList &list )
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	DEBUG_ASSERTCRASH(inf()->m_closed==TRUE && inf()->m_open==FALSE, ("Serious error - Invalid flags. jba"));
	if (inf()->m_nextOpen)
		inf()->m_nextOpen->m_prevOpen = inf()->m_prevOpen;

	if (inf()->m_prevOpen)
		inf()->m_prevOpen->m_nextOpen = inf()->m_nextOpen;
	else
		list.m_head = getNextOpen();

	inf()->m_closed = false;
	inf()->m_nextOpen = nullptr;
	inf()->m_prevOpen = nullptr;

}

/**
 * Return true if the given object ID is registered as an obstacle in this cell
 */
Bool PathfindCell::isObstaclePresent(ObjectID objID) const
{
	if (objID != INVALID_ID && (getType() == CELL_OBSTACLE))
	{
#if RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
		if (s_useFixedPathfinding) {
			return m_obstacleID == objID;
		}

		DEBUG_ASSERTCRASH(inf(), ("Should have info to be obstacle."));
		return (inf() && inf()->m_obstacleID == objID);
#else
		return m_obstacleID == objID;
#endif
	}

	return false;
}


/**
 * return true if the obstacle in the cell is KINDOF_CAN_SEE_THROUGHT_STRUCTURE
 */
Bool PathfindCell::isObstacleTransparent() const
{
#if RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
	if (s_useFixedPathfinding) {
		return m_obstacleIsTransparent;
	}

	return inf() ? inf()->m_obstacleIsTransparent : false;
#else
	return m_obstacleIsTransparent;
#endif
}

/**
 * return true if the given obstacle in the cell is a fence.
 */
Bool PathfindCell::isObstacleFence() const
{
#if RETAIL_COMPATIBLE_PATHFINDING_ALLOCATION
	if (s_useFixedPathfinding) {
		return m_obstacleIsFence;
	}

	return inf() ? inf()->m_obstacleIsFence : false;
#else
	return m_obstacleIsFence;
#endif
}

UnsignedInt PathfindCell::costToGoal( PathfindCell *goal )
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	Int dx = inf()->m_pos.x - goal->getXIndex();
	Int dy = inf()->m_pos.y - goal->getYIndex();
#define NO_REAL_DIST
#ifdef REAL_DIST
	Int cost = COST_ORTHOGONAL*WWMath::Sqrt((float)(dx*dx + dy*dy));
#else
	if (dx<0) dx = -dx;
	if (dy<0) dy = -dy;
	Int cost;
	if (dx>dy) {
		cost= COST_ORTHOGONAL*dx + (COST_ORTHOGONAL*dy)/2;
	}	else {
		cost= COST_ORTHOGONAL*dy + (COST_ORTHOGONAL*dx)/2;
	}

#endif


	return cost;
}

UnsignedInt PathfindCell::costToHierGoal( PathfindCell *goal )
{
	if( !inf() )
	{
		DEBUG_CRASH( ("Has to have info.") );
		return 100000; //...patch hack 1.01
	}
	Int dx = inf()->m_pos.x - goal->getXIndex();
	Int dy = inf()->m_pos.y - goal->getYIndex();
	Int cost = REAL_TO_INT_FLOOR(COST_ORTHOGONAL*WWMath::Sqrt((float)(dx*dx + dy*dy)) + 0.5f);
	return cost;
}

UnsignedInt PathfindCell::costSoFar( PathfindCell *parent )
{
	DEBUG_ASSERTCRASH(inf(), ("Has to have info."));
	// very first node in path - no turns, no cost
	if (parent == nullptr)
		return 0;

	// add in number of turns in path so far
	ICoord2D prevDir;
	Int cost;

	prevDir.x = parent->getXIndex() - inf()->m_pos.x;
	prevDir.y = parent->getYIndex() - inf()->m_pos.y;

	// diagonal moves cost a bit more than orthogonal ones
	if (prevDir.x == 0 || prevDir.y == 0)
		cost = parent->getCostSoFar() + COST_ORTHOGONAL;
	else
		cost = parent->getCostSoFar() + COST_DIAGONAL;
	if (getPinched()) {
		cost += 1*COST_DIAGONAL;
	}

#if 1
	// Increase cost of turns.
	Int numTurns = 0;
	PathfindCell *prevCell = parent->getParentCell();
	if (prevCell) {

#if RETAIL_COMPATIBLE_PATHFINDING
		// TheSuperHackers @info this is a possible crash point in the retail pathfinding, we just prevent the crash at this point
		// External code should catch the issue in another block and cleanup the pathfinding before switching to the fixed pathfinding.
		if (!prevCell->hasInfo())
		{
			return cost;
		}
#endif

		ICoord2D dir;
		dir.x = prevCell->getXIndex() - parent->getXIndex();
		dir.y = prevCell->getYIndex() - parent->getYIndex();

		// count number of direction changes
		if (dir.x != prevDir.x || dir.y != prevDir.y)
		{
			Int dot = dir.x * prevDir.x + dir.y * prevDir.y;
			if (dot > 0)
				numTurns=4;				// 45 degree turn
			else if (dot == 0)
				numTurns = 8;		// 90 degree turn
			else
				numTurns = 16;		// 135 degree turn
		}
	}

	return cost + numTurns;
#else
	return cost;
#endif

}

Bool PathfindCell::typesMatch(const PathfindCell& targetCell, const PathfindCell& sourceCell)
{
	CellType targetType = targetCell.getType();
	CellType srcType = sourceCell.getType();
	if (targetType == srcType)
	{
		return true;
	}

	return false;
}

Bool PathfindCell::waterGround(const PathfindCell& targetCell, const PathfindCell& sourceCell)
{
	CellType targetType = targetCell.getType();
	CellType srcType = sourceCell.getType();
	if ((targetType == CELL_CLEAR &&
	     (srcType & CELL_WATER)))
	{
		return true;
	}
	if ((srcType == CELL_CLEAR &&
	     (targetType & CELL_WATER)))
	{
		return true;
	}

	return false;
}

Bool PathfindCell::groundRubble(const PathfindCell& targetCell, const PathfindCell& sourceCell)
{
	CellType targetType = targetCell.getType();
	CellType srcType = sourceCell.getType();
	if ((targetType == CELL_CLEAR &&
	     (srcType == CELL_RUBBLE)))
	{
		return true;
	}
	if ((srcType == CELL_CLEAR &&
	     (targetType == CELL_RUBBLE)))
	{
		return true;
	}

	return false;
}

Bool PathfindCell::terrain(const PathfindCell& targetCell, const PathfindCell& sourceCell)
{
	Int targetType = targetCell.getType();
	Int srcType = sourceCell.getType();
	if (targetType == CELL_OBSTACLE)
	{
		targetType = CELL_CLEAR;
	}
	if (srcType == CELL_OBSTACLE)
	{
		srcType = CELL_CLEAR;
	}
	if (targetType == srcType)
	{
		return true;
	}
	return false;
}

Bool PathfindCell::crusherGround(const PathfindCell& targetCell, const PathfindCell& sourceCell)
{
	Int targetType = targetCell.getType();
	Int srcType = sourceCell.getType();
	if (targetType == CELL_OBSTACLE)
	{
		if (targetCell.isObstacleFence())
		{
			if (srcType == CELL_CLEAR)
			{
				return true;
			}
		}
	}
	if (srcType == CELL_OBSTACLE)
	{
		if (sourceCell.isObstacleFence())
		{
			if (targetType == CELL_CLEAR)
			{
				return true;
			}
		}
	}
	return false;
}

Bool PathfindCell::groundCliff(const PathfindCell& targetCell, const PathfindCell& sourceCell)
{
	CellType targetType = targetCell.getType();
	CellType srcType = sourceCell.getType();

	if ((targetType == CELL_CLIFF) &&
	    (srcType == CELL_CLEAR))
	{
		return true;
	}
	if ((targetType == CELL_CLEAR) &&
	    (srcType == CELL_CLIFF))
	{
		return true;
	}
	return false;
}

//-----------------------------------------------------------------------------
// PathfindInfoOverlay
//-----------------------------------------------------------------------------

PathfindInfoOverlay* PathfindInfoOverlay::s_active = nullptr;

PathfindInfoOverlay::PathfindInfoOverlay() :
	m_blockCount(0), m_cellCount(0), m_slots(nullptr), m_slotCount(0), m_generation(1), m_touched(nullptr), m_touchedCount(0),
	m_pool(nullptr), m_poolSize(0), m_poolUsed(0), m_poolFree(nullptr), m_free(0), m_shifted(0)
{
	m_blocks[0].m_first = nullptr;
	m_blocks[0].m_end = nullptr;
}

PathfindInfoOverlay::~PathfindInfoOverlay()
{
	delete [] m_slots;
	delete [] m_touched;
	delete [] m_pool;
}

void PathfindInfoOverlay::clearCellBlocks()
{
	m_blockCount = 0;
	m_cellCount = 0;
	m_blocks[0].m_first = nullptr;
	m_blocks[0].m_end = nullptr;
}

void PathfindInfoOverlay::addCellBlock(const PathfindCell* first, Int count)
{
	if (first == nullptr || count <= 0) {
		return;
	}
	if (m_blockCount >= MAX_CELL_BLOCKS) {
		RELEASE_CRASH(("PathfindInfoOverlay: too many cell blocks."));
	}
	CellBlock& block = m_blocks[m_blockCount++];
	block.m_first = first;
	block.m_end = first + count;
	block.m_number = m_cellCount;
	m_cellCount += count;
}

Int PathfindInfoOverlay::layerNumberOf(const PathfindCell* cell) const
{
	for (Int i = 1; i < m_blockCount; ++i) {
		if (cell >= m_blocks[i].m_first && cell < m_blocks[i].m_end) {
			return m_blocks[i].m_number + (Int)(cell - m_blocks[i].m_first);
		}
	}
	RELEASE_CRASH(("PathfindInfoOverlay: cell is not in the grid."));
	return 0;
}

void PathfindInfoOverlay::begin(Int cellCount)
{
	DEBUG_ASSERTCRASH(m_touchedCount == 0, ("Overlay not applied."));
	if (cellCount != m_slotCount) {
		delete [] m_slots;
		delete [] m_touched;
		m_slots = MSGNEW("PathfindInfoOverlay") Slot[cellCount];
		memset(m_slots, 0, sizeof(Slot) * cellCount);
		m_touched = MSGNEW("PathfindInfoOverlay") PathfindCell*[cellCount];
		m_slotCount = cellCount;
		m_generation = 1;
	}
	if (m_pool == nullptr) {
		m_poolSize = PathfindCellInfo::getPoolSize();
		m_pool = MSGNEW("PathfindInfoOverlay") PathfindCellInfo[m_poolSize];
	}
	m_touchedCount = 0;
	m_poolUsed = 0;
	m_poolFree = nullptr;
	m_free = PathfindCellInfo::getFreeCount();
	m_shifted = 0;
}

PathfindCellInfo* PathfindInfoOverlay::newInfo()
{
	PathfindCellInfo* info = m_poolFree;
	if (info) {
		m_poolFree = info->m_pathParent;
		return info;
	}
	// The infos in use are copies of grid infos plus infos taken from m_free, so they never exceed the pool.
	if (m_poolUsed >= m_poolSize) {
		RELEASE_CRASH(("PathfindInfoOverlay ran out of infos."));
	}
	return &m_pool[m_poolUsed++];
}

PathfindCellInfo* PathfindInfoOverlay::firstTouch(const PathfindCell* cell, Slot& slot)
{
	slot.m_generation = m_generation;
	if (cell->m_info) {
		list(const_cast<PathfindCell*>(cell), slot);
		PathfindCellInfo* info = newInfo();
		*info = *cell->m_info;
		slot.m_info = info;
	} else {
		slot.m_info = nullptr;
	}
	return slot.m_info;
}

PathfindCellInfo* PathfindInfoOverlay::allocate(PathfindCell* cell, const ICoord2D& pos)
{
	Slot& slot = m_slots[numberOf(cell)];
	DEBUG_ASSERTCRASH(slot.m_generation == m_generation && slot.m_info == nullptr, ("Cell has an info."));
	if (m_free <= 0) {
		return nullptr;
	}
	--m_free;
	if (!cell->hasOwnPosition(pos)) {
		++m_shifted; // counted until the search ends, also if the info is released again
	}
	list(cell, slot);
	PathfindCellInfo* info = newInfo();
	info->init(cell, pos);
	slot.m_info = info;
	return info;
}

void PathfindInfoOverlay::release(PathfindCell* cell)
{
	Slot& slot = m_slots[numberOf(cell)];
	PathfindCellInfo* info = slot.m_info;
	DEBUG_ASSERTCRASH(slot.m_generation == m_generation && info != nullptr, ("Cell has no info."));
	slot.m_info = nullptr;
	info->m_pathParent = m_poolFree;
	info->m_isFree = true;
	m_poolFree = info;
	++m_free;
}

PathfindCellInfo* PathfindInfoOverlay::toGrid(PathfindCellInfo* info) const
{
	if (info == nullptr || !isOwn(info)) {
		return info; // a grid info the search did not change
	}
	if (info->m_isFree) {
		return nullptr; // released during the search
	}
	return info->m_cell->m_info;
}

void PathfindInfoOverlay::copyToGrid(PathfindCell* cell, const PathfindCellInfo* info)
{
	PathfindCellInfo* gridInfo = cell->m_info;
	if (!cell->hasOwnPosition(gridInfo->m_pos)) {
		--PathfindCellInfo::s_shiftedCount;
	}
	*gridInfo = *info;
	if (!cell->hasOwnPosition(gridInfo->m_pos)) {
		++PathfindCellInfo::s_shiftedCount;
	}
}

void PathfindInfoOverlay::apply()
{
	DEBUG_ASSERTCRASH(s_active != this, ("Overlay still active."));
	// One pass releases the grid infos the search released and writes back the infos that need nothing
	// else. Cells that still need a grid info, or whose info links to infos of the overlay, wait for the
	// second pass: they come after all releases, so the shared pool never runs short, and the links can
	// only be turned into grid infos once every cell has its grid info.
	Int waiting = 0;
	Int i;
	for (i = 0; i < m_touchedCount; ++i) {
		PathfindCell* cell = m_touched[i];
		PathfindCellInfo* info = m_slots[numberOf(cell)].m_info;
		if (info == nullptr) {
			if (cell->m_info) {
				PathfindCellInfo::releaseACellInfo(cell->m_info);
				cell->m_info = nullptr;
			}
		} else if (cell->m_info && !isOwn(info->m_nextOpen) && !isOwn(info->m_prevOpen) && !isOwn(info->m_pathParent)) {
			copyToGrid(cell, info);
		} else {
			m_touched[waiting++] = cell; // waiting <= i, the entry was read already
		}
	}
	for (i = 0; i < waiting; ++i) {
		PathfindCell* cell = m_touched[i];
		if (cell->m_info == nullptr) {
			cell->m_info = PathfindCellInfo::getACellInfo(cell, m_slots[numberOf(cell)].m_info->m_pos);
			if (cell->m_info == nullptr) {
				RELEASE_CRASH(("PathfindInfoOverlay: shared pool ran out of infos."));
			}
		}
	}
	for (i = 0; i < waiting; ++i) {
		PathfindCell* cell = m_touched[i];
		PathfindCellInfo* info = m_slots[numberOf(cell)].m_info;
		PathfindCellInfo* gridInfo = cell->m_info;
		copyToGrid(cell, info);
		gridInfo->m_nextOpen = toGrid(info->m_nextOpen);
		gridInfo->m_prevOpen = toGrid(info->m_prevOpen);
		gridInfo->m_pathParent = toGrid(info->m_pathParent);
	}
	DEBUG_ASSERTCRASH(PathfindCellInfo::getFreeCount() == m_free, ("Overlay and shared pool disagree."));

	m_touchedCount = 0;
	m_poolUsed = 0;
	m_poolFree = nullptr;
	if (++m_generation == 0) {
		memset(m_slots, 0, sizeof(Slot) * m_slotCount);
		m_generation = 1;
	}
}
