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

////////////////////////////////////////////////////////////////////////////////

// FILE: LightningEffects.h ///////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: bolts of lightning and the power cables of the general Thunder and Lightning
// (China). The logic only reports, it gets nothing back: whether a report is drawn never changes the game.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/GameType.h"
#include "Lib/BaseType.h"

/// One bolt, it flickers and is gone.
struct LightningBolt
{
	Coord3D start;
	Coord3D end;
	Real width;							///< in world units
	Int branches;
	UnsignedInt frames;			///< so long one sees it
	RGBColor colour;
};

/// Between two objects, from the bone LEITUNG01 to LEITUNG01. As long as it is reported.
struct LightningCable
{
	ObjectID from;
	ObjectID to;
	Bool powered;
};

/// The edge of a circle that has power. Circles of the same colour that touch are drawn as one area.
struct LightningArea
{
	Coord3D pos;
	Real range;
	Bool powered;
	Bool healing;						///< soldiers are healed in here, no power
	Bool planned;						///< of a mast that is still at the mouse: drawn by itself
};

class LightningEffects
{
public:
	virtual ~LightningEffects() {}

	virtual void init() = 0;
	virtual void reset() = 0;
	virtual void ReleaseResources() = 0;
	virtual void ReAcquireResources() = 0;

	virtual void reportBolt( const LightningBolt& bolt ) = 0;
	virtual void clearCables() = 0;
	virtual void reportCable( const LightningCable& cable ) = 0;
	virtual void clearAreas() = 0;
	virtual void reportArea( const LightningArea& area ) = 0;
};

extern LightningEffects *TheLightningEffects;
