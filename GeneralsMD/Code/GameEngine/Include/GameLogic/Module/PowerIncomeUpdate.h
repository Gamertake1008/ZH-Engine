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

// FILE: PowerIncomeUpdate.h //////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the server farm turns spare power into money (General Mercer).
// Only power that nothing uses counts. Several farms share it, none of it is paid twice.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameLogic/Module/UpdateModule.h"

class Thing;

//-------------------------------------------------------------------------------------------------
class PowerIncomeUpdateModuleData : public UpdateModuleData
{
public:

	UnsignedInt m_interval;			///< Frames between two payments
	Int m_maxPower;							///< So much spare power one farm can use
	Real m_moneyPerPower;				///< Money for each unit of power, every payment

	PowerIncomeUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class PowerIncomeUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( PowerIncomeUpdate, "PowerIncomeUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( PowerIncomeUpdate, PowerIncomeUpdateModuleData )

public:

	PowerIncomeUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual void onCapture( Player *oldOwner, Player *newOwner ) override;
	virtual UpdateSleepTime update() override;

	Int getUsedPower() const;		///< The part of the spare power that this farm uses right now

protected:

	Bool isWorking() const;
	UpdateSleepTime startInterval();
	static void addPowerOfOlderFarms( Object *obj, void *userData );

	UnsignedInt m_payFrame;			///< The next payment, 0 = the interval has not started

};
