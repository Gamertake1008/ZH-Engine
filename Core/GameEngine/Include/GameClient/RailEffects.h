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

// FILE: RailEffects.h ////////////////////////////////////////////////////////////////////////////
// TheSuperHackers @feature Judgement 23/12/2026 What one sees of the shot of a railgun (General Mercer,
// WeaponTemplate::fireRailShot). The logic only reports, it gets nothing back: whether a report is
// drawn never changes the game.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Lib/BaseType.h"

class Object;

/// One shot: from the muzzle through the aim to the end, and what it hit on its way.
struct RailShot
{
	enum { MaxHits = 8 };

	const Object *shooter;
	Coord3D muzzle;
	Coord3D aim;							///< the middle of the target
	Coord3D end;							///< behind the target, or the target itself
	Real width;								///< of the beam, in world units
	Bool stopped;							///< it ends in the ground or in its last target, not in the open air
	Int hitCount;
	Coord3D hits[MaxHits];
	Real strengths[MaxHits];	///< 1 = the full damage
};

class RailEffects
{
public:
	virtual ~RailEffects() {}

	virtual void init() = 0;
	virtual void reset() = 0;
	virtual void ReleaseResources() = 0;
	virtual void ReAcquireResources() = 0;

	virtual void reportShot( const RailShot& shot ) = 0;
};

extern RailEffects *TheRailEffects;
