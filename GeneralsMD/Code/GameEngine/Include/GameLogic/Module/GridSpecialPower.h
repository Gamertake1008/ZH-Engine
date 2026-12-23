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

// FILE: GridSpecialPower.h ///////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: abilities of the general Thunder and Lightning (China) that need his power net:
// the net is overcharged for a while; the heroine leaps from mast to mast.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameLogic/Module/SpecialPowerModule.h"

class FXList;
class Object;

enum GridAction CPP_11(: Int)
{
	GRID_OVERCHARGE,
	GRID_LEAP,

	GRID_ACTION_COUNT
};

//-------------------------------------------------------------------------------------------------
class GridSpecialPowerModuleData : public SpecialPowerModuleData
{
public:

	GridSpecialPowerModuleData();

	static void buildFieldParse( MultiIniFieldParse& p );

	Int m_action;
	UnsignedInt m_frames;				///< GRID_OVERCHARGE: so long
	Real m_range;								///< GRID_LEAP: a mast must be this close to her and to the target
	const FXList *m_fx;					///< GRID_LEAP: from where she was to where she is

};

//-------------------------------------------------------------------------------------------------
class GridSpecialPower : public SpecialPowerModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( GridSpecialPower, "GridSpecialPower" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( GridSpecialPower, GridSpecialPowerModuleData )

public:

	GridSpecialPower( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool object

	virtual void doSpecialPower( UnsignedInt commandOptions ) override;
	virtual void doSpecialPowerAtLocation( const Coord3D *loc, Real angle, UnsignedInt commandOptions ) override;

};
