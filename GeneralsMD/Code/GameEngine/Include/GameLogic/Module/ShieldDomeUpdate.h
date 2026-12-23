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

// FILE: ShieldDomeUpdate.h ///////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: a building that keeps an open dome over the base (General Mercer, DomeManager).
// The dome has a strength of its own. It bursts when that is used up, and comes back when enough of it is
// charged again. Without power it goes out.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameLogic/Module/UpdateModule.h"

class Thing;

//-------------------------------------------------------------------------------------------------
class ShieldDomeUpdateModuleData : public UpdateModuleData
{
public:

	Real m_radius;
	Real m_strength;								///< So much damage the full dome stops
	UnsignedInt m_rechargeDelay;		///< Frames without a hit before it charges
	UnsignedInt m_rechargeTime;			///< Frames from empty to full
	Real m_restartPart;							///< It appears (again) with this part of its strength

	ShieldDomeUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class ShieldDomeUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( ShieldDomeUpdate, "ShieldDomeUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( ShieldDomeUpdate, ShieldDomeUpdateModuleData )

public:

	ShieldDomeUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual void onCapture( Player *oldOwner, Player *newOwner ) override;
	virtual UpdateSleepTime update() override;
	virtual DisabledMaskType getDisabledTypesToProcess() const override { return DISABLEDMASK_ALL; }

	/// For the bar over the building. Leaves both as they are for anything that makes no dome.
	static void getStrengthOf( const Object *obj, Real& strength, Real& maxStrength );

protected:

	Bool isWorking() const;
	Real getMaxStrength() const;
	void switchOff();

	UnsignedInt m_dome;							///< In the DomeManager, 0 = it is down
	Real m_strength;								///< As of the last update
	UnsignedInt m_chargeFrame;			///< It charges from here on

};
