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


// FILE: DevourUpdate.h ///////////////////////////////////////////////////////////////////////////////
// Judgement 24/12/2026: General Mercer's Fressdrohne. Its weapon (LeapsAtTarget) makes it leap at the target. It lands
// inside an enemy vehicle, eats it up from within and comes out again when the vehicle is dead. Whatever it cannot get into
// (infantry, a vehicle whose shield stands or that is taken) gets a bite, and it drops off again.
// A repair in a workshop, or by an AutoHealBehavior with ExpelsParasites, throws it out and kills it.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/AudioEventRTS.h"
#include "GameLogic/AI.h"
#include "GameLogic/Module/UpdateModule.h"

class FXList;
class WeaponTemplate;

//-------------------------------------------------------------------------------------------------
class DevourUpdateModuleData : public UpdateModuleData
{
public:

	DevourUpdateModuleData();
	static void buildFieldParse( MultiIniFieldParse& p );

	UnsignedInt m_leapFrames;			///< from the ground onto the target
	UnsignedInt m_boreFrames;			///< on top of the vehicle until it is inside
	UnsignedInt m_dropFrames;			///< and back to the ground
	Real m_leapHeight;						///< of the arc
	Real m_damagePerSecond;				///< inside, no armor and no shield helps
	UnsignedInt m_pulseFrames;		///< between two times it does damage
	const WeaponTemplate *m_biteWeapon;
	const FXList *m_leapFX;				///< where it leaps off
	const FXList *m_boreFX;				///< at the drone, again and again while it bores
	const FXList *m_enterFX;			///< at the vehicle
	const FXList *m_eatFX;				///< at the vehicle, again and again
	const FXList *m_leaveFX;			///< where it comes out
	UnsignedInt m_boreFXFrames;		///< between two BoreFX
	UnsignedInt m_effectFrames;		///< between two EatFX
	AudioEventRTS m_eatSound;			///< a loop

};

//-------------------------------------------------------------------------------------------------
class DevourUpdate : public UpdateModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( DevourUpdate, "DevourUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( DevourUpdate, DevourUpdateModuleData )

public:

	DevourUpdate( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual void onDelete() override;
	virtual UpdateSleepTime update() override;
	virtual DisabledMaskType getDisabledTypesToProcess() const override { return DISABLEDMASK_ALL; }

	void leapAt( const Object *victim );

	static Bool canLeapAt( const Object *source, const Object *victim );
	static void expelFrom( Object *victim );		///< somebody repairs this vehicle

private:

	enum State CPP_11(: Int)
	{
		STATE_NONE,
		STATE_LEAP,
		STATE_DROP,
		STATE_INSIDE,
		STATE_BORE									// on top of the vehicle, everybody can still shoot it
	};
	Bool isLeaping() const { return m_state == STATE_LEAP || m_state == STATE_DROP || m_state == STATE_BORE; }

	static Bool canEnter( const Object *source, const Object *victim );
	static DevourUpdate *findInside( const Object *victim );		///< boring counts

	void setState( State state );
	Bool fly( const Coord3D& end, UnsignedInt frames );		///< TRUE when it is there
	void land( Object *victim );
	void bore( Object *victim );
	void enter( Object *victim );
	void leave( Object *victim );
	void dropFrom( const Object *victim );
	void hide( Bool hidden );
	void startSound( const Object *victim );
	void stopSound();
	Real heightAt( const Coord3D& pos ) const;		///< of the ground or the water

	State m_state;
	UnsignedInt m_stateFrame;			///< when it began
	ObjectID m_victimID;
	Real m_rideAngle;							///< boring: how it stands on the vehicle
	Bool m_wasEnemy;							///< of the vehicle it is in: when that changes sides, it comes out
	AICommandParmsStorage m_order;		///< came in while it was in the air, carried out after the landing
	Coord3D m_startPos;
	Coord3D m_endPos;							///< of a drop; of a leap: where the target was last

	// Not saved, it just starts again.
	AudioHandle m_soundHandle;

};
