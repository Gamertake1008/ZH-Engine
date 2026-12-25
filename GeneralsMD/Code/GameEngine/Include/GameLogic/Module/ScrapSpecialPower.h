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

// FILE: ScrapSpecialPower.h //////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the buttons of the Scrap Baron (GLA): what new vehicles may cost him in scrap,
// all wrecks of an area into the stock, or back to life, a single wreck for a welder, the giant sling.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameLogic/Module/SpecialPowerModule.h"

class FXList;
class Object;

enum ScrapAction CPP_11(: Int)
{
	SCRAP_LEVEL,
	SCRAP_COLLECT,
	SCRAP_REVIVE,
	SCRAP_WELD,
	SCRAP_SLING,
	SCRAP_DISMANTLE,						///< the own vehicle next to the target drives to the press
	SCRAP_BUY,									///< scrap for money
	SCRAP_SELL,									///< money for scrap

	SCRAP_ACTION_COUNT
};

//-------------------------------------------------------------------------------------------------
class ScrapSpecialPowerModuleData : public SpecialPowerModuleData
{
public:

	ScrapSpecialPowerModuleData();

	static void buildFieldParse( MultiIniFieldParse& p );

	Int m_action;
	Real m_radius;
	Int m_level;								///< SCRAP_LEVEL: the rank, 0 = none
	Int m_cost;									///< SCRAP_LEVEL: for each vehicle; SCRAP_BUY, SCRAP_SELL: so much scrap
	Int m_money;								///< SCRAP_BUY, SCRAP_SELL: for so much money
	Real m_health;							///< SCRAP_REVIVE: part of the full health
	const FXList *m_fx;					///< at each wreck

};

//-------------------------------------------------------------------------------------------------
class ScrapSpecialPower : public SpecialPowerModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( ScrapSpecialPower, "ScrapSpecialPower" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( ScrapSpecialPower, ScrapSpecialPowerModuleData )

public:

	ScrapSpecialPower( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool object

	virtual void doSpecialPower( UnsignedInt commandOptions ) override;
	virtual void doSpecialPowerAtLocation( const Coord3D *loc, Real angle, UnsignedInt commandOptions ) override;

	/// Is this the level that is on right now? For the button.
	Bool isLevelOn() const;
	Bool canTrade() const;				///< FALSE if he has too little for SCRAP_BUY or SCRAP_SELL

protected:

	void forEachWreck( const Coord3D *loc );

};
