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
//																																						//
//  (c) 2001-2003 Electronic Arts Inc.																				//
//																																						//
////////////////////////////////////////////////////////////////////////////////


// FILE: TakeoverSpecialPower.h ///////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: a field that takes over enemy vehicles (General Mercer: Overlord-Virus, TakeoverManager).
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameLogic/Module/SpecialPowerModule.h"

class Object;

//-------------------------------------------------------------------------------------------------
class TakeoverSpecialPowerModuleData : public SpecialPowerModuleData
{
public:

	TakeoverSpecialPowerModuleData();

	static void buildFieldParse( MultiIniFieldParse& p );

	Real m_fieldRadius;
	UnsignedInt m_warningFrames;			///< so long one sees the field before it strikes
	UnsignedInt m_takeoverFrames;			///< so long he has the vehicles
	Int m_maxTargets;

};

//-------------------------------------------------------------------------------------------------
class TakeoverSpecialPower : public SpecialPowerModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( TakeoverSpecialPower, "TakeoverSpecialPower" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( TakeoverSpecialPower, TakeoverSpecialPowerModuleData )

public:

	TakeoverSpecialPower( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool object

	virtual void doSpecialPowerAtLocation( const Coord3D *loc, Real angle, UnsignedInt commandOptions ) override;

};
