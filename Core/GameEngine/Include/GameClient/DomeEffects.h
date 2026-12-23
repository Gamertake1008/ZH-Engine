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


// FILE: DomeEffects.h ////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: what one sees of a dome (General Mercer, DomeManager). The logic only reports
// what hits the hull, it gets nothing back: whether a report is drawn never changes the game. Where
// the domes are the drawing reads from the DomeManager itself.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Lib/BaseType.h"

class DomeEffects
{
public:
	virtual ~DomeEffects() {}

	virtual void init() = 0;
	virtual void reset() = 0;
	virtual void ReleaseResources() = 0;
	virtual void ReAcquireResources() = 0;

	/// Something was stopped at the hull. 1 = a shell, less for bullets, far more for a superweapon.
	virtual void reportHit( UnsignedInt dome, const Coord3D& pos, Real strength ) = 0;

	/// The dome of a building has no strength left and bursts, from here on.
	virtual void reportBreak( UnsignedInt dome, const Coord3D& pos ) = 0;
};

extern DomeEffects *TheDomeEffects;
