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

// FILE: ShieldEffects.h //////////////////////////////////////////////////////////////////////////
// TheSuperHackers @feature Judgement 22/12/2026 What one sees of the energy shields of units (General
// Mercer, ActiveBody::getShield). The logic only reports, it gets nothing back: whether a report is
// shown or not changes nothing in the game. Not there in the headless game.

#pragma once

#include "Lib/BaseType.h"

class Object;

class ShieldEffects
{
public:
	virtual ~ShieldEffects() {}

	virtual void init() = 0;
	virtual void reset() = 0;
	virtual void ReleaseResources() = 0;
	virtual void ReAcquireResources() = 0;

	/// The shield of the object stopped a hit. attacker may be null; strength = the part of the full shield it took.
	virtual void reportHit( const Object *obj, const Object *attacker, Real strength ) = 0;
	/// A hit took the last of the shield.
	virtual void reportBreak( const Object *obj, const Object *attacker ) = 0;
	/// The shield went out without a hit: no power, an EMP.
	virtual void reportCollapse( const Object *obj ) = 0;
};

extern ShieldEffects *TheShieldEffects;
