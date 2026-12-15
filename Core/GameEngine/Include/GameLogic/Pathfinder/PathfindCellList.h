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

class PathfindCell;
class PathfindOpenIndex;

// TheSuperHackers @info The PathfindCellList class acts as a new management class for the pathfindcell open and closed lists
class PathfindCellList
{
	friend class PathfindCell;

public:
	PathfindCellList() : m_head(nullptr), m_tail(nullptr), m_index(nullptr) {}
	~PathfindCellList();

#if RETAIL_COMPATIBLE_PATHFINDING
	void reset(PathfindCell* newHead = nullptr) { m_head = newHead; m_tail = nullptr; }
#else
	void reset();
#endif

	PathfindCell* getHead() const { return m_head; }

	Bool empty() const { return m_head == nullptr; }

	Bool canReverseSort(PathfindCell& currentCell) const;

private:
	PathfindCellList(const PathfindCellList&);
	PathfindCellList& operator=(const PathfindCellList&);

	PathfindCell* m_head;
	PathfindCell* m_tail;
	PathfindOpenIndex* m_index; ///< open list only, see PathfindOpenIndex
};

// TheSuperHackers @performance The open list is a doubly linked list sorted by total cost, and a new cell goes
// after the last cell whose cost is lower or equal. The insertion sort found that place by walking the list,
// which costs a lot on long searches where the list holds thousands of cells. The total cost is 16 bits, so
// this index keeps, per cost value, the last cell with that cost, and a three level bitmap of the cost values
// present. Finding the place is then a few bit operations. The list itself, its order and every link stay
// exactly as the insertion sort made them, so the search result does not change.
class PathfindOpenIndex
{
public:
	enum { COST_COUNT = 65536 };

	PathfindOpenIndex();

	/// The highest cost present that is lower or equal to cost, or -1 if there is none.
	Int findLowerOrEqual(UnsignedInt cost) const;
	void set(UnsignedInt cost);
	void clear(UnsignedInt cost);
	void clearAll();

	PathfindCell* m_last[COST_COUNT]; ///< last cell of each cost present (stale where the bit is not set)
	UnsignedInt m_count;              ///< cells on the list

private:
	UnsignedInt m_bits0[COST_COUNT / 32];    ///< one bit per cost
	UnsignedInt m_bits1[COST_COUNT / 1024];  ///< one bit per word of m_bits0 that is not zero
	UnsignedInt m_bits2[COST_COUNT / 32768]; ///< one bit per word of m_bits1 that is not zero
};
