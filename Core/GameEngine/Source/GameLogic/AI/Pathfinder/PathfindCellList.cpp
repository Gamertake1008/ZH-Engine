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
#include "GameLogic/Pathfinder/PathfindCell.h"
#include "GameLogic/Pathfinder/PathfindCellList.h"

Bool PathfindCellList::canReverseSort(PathfindCell& currentCell) const
{
	if (m_head && m_tail)
		return m_head->getTotalCostDifference(currentCell) > m_tail->getTotalCostDifference(currentCell);

	return false;
}

PathfindCellList::~PathfindCellList()
{
	delete m_index;
}

#if !RETAIL_COMPATIBLE_PATHFINDING
void PathfindCellList::reset()
{
	m_head = nullptr;
	m_tail = nullptr;
	if (m_index && m_index->m_count != 0)
		m_index->clearAll();
}
#endif

static inline Int highestBit(UnsignedInt value)
{
#if defined(_MSC_VER)
	unsigned long index;
	_BitScanReverse(&index, value);
	return (Int)index;
#else
	return 31 - __builtin_clz(value);
#endif
}

/// Bits 0 to bit, both included.
static inline UnsignedInt bitsUpTo(UnsignedInt bit)
{
	return bit == 31 ? 0xFFFFFFFFu : (2u << bit) - 1u;
}

PathfindOpenIndex::PathfindOpenIndex() : m_count(0)
{
	memset(m_bits0, 0, sizeof(m_bits0));
	memset(m_bits1, 0, sizeof(m_bits1));
	memset(m_bits2, 0, sizeof(m_bits2));
}

void PathfindOpenIndex::clearAll()
{
	memset(m_bits0, 0, sizeof(m_bits0));
	memset(m_bits1, 0, sizeof(m_bits1));
	memset(m_bits2, 0, sizeof(m_bits2));
	m_count = 0;
}

void PathfindOpenIndex::set(UnsignedInt cost)
{
	m_bits0[cost >> 5] |= 1u << (cost & 31);
	m_bits1[cost >> 10] |= 1u << ((cost >> 5) & 31);
	m_bits2[cost >> 15] |= 1u << ((cost >> 10) & 31);
}

void PathfindOpenIndex::clear(UnsignedInt cost)
{
	m_bits0[cost >> 5] &= ~(1u << (cost & 31));
	if (m_bits0[cost >> 5] != 0)
		return;
	m_bits1[cost >> 10] &= ~(1u << ((cost >> 5) & 31));
	if (m_bits1[cost >> 10] != 0)
		return;
	m_bits2[cost >> 15] &= ~(1u << ((cost >> 10) & 31));
}

Int PathfindOpenIndex::findLowerOrEqual(UnsignedInt cost) const
{
	// The word of m_bits0 that holds cost.
	UnsignedInt word0 = cost >> 5;
	UnsignedInt bits = m_bits0[word0] & bitsUpTo(cost & 31);
	if (bits)
		return (Int)((word0 << 5) | highestBit(bits));
	if (word0 == 0)
		return -1;

	// A lower word of m_bits0, found in the word of m_bits1 that holds word0 - 1.
	UnsignedInt below0 = word0 - 1;
	UnsignedInt word1 = below0 >> 5;
	bits = m_bits1[word1] & bitsUpTo(below0 & 31);
	if (!bits) {
		if (word1 == 0)
			return -1;
		// A lower word of m_bits1, found in m_bits2.
		UnsignedInt below1 = word1 - 1;
		UnsignedInt word2 = below1 >> 5;
		bits = m_bits2[word2] & bitsUpTo(below1 & 31);
		while (!bits && word2 > 0) {
			--word2;
			bits = m_bits2[word2];
		}
		if (!bits)
			return -1;
		word1 = (word2 << 5) | highestBit(bits);
		bits = m_bits1[word1];
	}
	word0 = (word1 << 5) | highestBit(bits);
	return (Int)((word0 << 5) | highestBit(m_bits0[word0]));
}
