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


// FILE: SwarmRocketUpdate.h //////////////////////////////////////////////////////////////////////////
// Judgement 26/12/2026: a rocket of the Hagel (General Mercer). It is thrown up without a flame, ignites in the air,
// flies to its place above its own cell of the pattern on the ground and waits there for the others. Then all of them
// dive. It flies on rails, not with physics: only so the formation is exactly the pattern on the ground.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameClient/RadiusDecal.h"
#include "GameLogic/Module/UpdateModule.h"
#include "WWMath/vector3.h"

class FXList;

//-------------------------------------------------------------------------------------------------
class SwarmRocketUpdateModuleData : public UpdateModuleData
{
public:

	SwarmRocketUpdateModuleData();

	static void buildFieldParse( MultiIniFieldParse& p );

	UnsignedInt m_riseFrames;
	UnsignedInt m_flyFrames;
	UnsignedInt m_turnFrames;			///< above its cell it turns its nose down
	UnsignedInt m_diveFrames;
	Real m_riseHeight;
	Real m_curve;									///< how far it keeps to its first direction before it turns to its cell
	Real m_hoverHeight;						///< above its cell
	Real m_hoverBack;							///< towards the launcher, so it dives a little forwards
	Real m_waveSpeed;							///< per second: the ones closer to the launcher dive a moment earlier, 0 = all at once
	const FXList *m_igniteFX;
	const FXList *m_diveFX;
	Real m_cellRadius;
	RadiusDecalTemplate m_cellDecal;

};

//-------------------------------------------------------------------------------------------------
class SwarmRocketUpdate : public UpdateModule, public ProjectileUpdateInterface
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( SwarmRocketUpdate, "SwarmRocketUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( SwarmRocketUpdate, SwarmRocketUpdateModuleData )

public:

	SwarmRocketUpdate( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual void onDelete() override;
	virtual UpdateSleepTime update() override;
	virtual ProjectileUpdateInterface *getProjectileUpdateInterface() override { return this; }

	virtual void projectileLaunchAtObjectOrPosition( const Object *victim, const Coord3D *victimPos, const Object *launcher, WeaponSlotType wslot, Int specificBarrelToUse, const WeaponTemplate *detWeap, const ParticleSystemTemplate *exhaustSysOverride ) override;
	virtual void projectileFireAtObjectOrPosition( const Object *victim, const Coord3D *victimPos, const WeaponTemplate *detWeap, const ParticleSystemTemplate *exhaustSysOverride ) override { }
	virtual Bool projectileIsArmed() const override { return m_phase != PHASE_RISE; }
	virtual ObjectID projectileGetLauncherID() const override { return m_launcherID; }
	virtual Bool projectileHandleCollision( Object *other ) override { return TRUE; }
	virtual void setFramesTillCountermeasureDiversionOccurs( UnsignedInt frames ) override { }
	virtual void projectileNowJammed() override { }
	virtual Bool projectileIsSuperweapon() const override { return FALSE; }
	virtual Real projectileGetDamage() const override;
	virtual void projectileShowDetonation( const Coord3D *pos ) const override;

private:

	enum Phase CPP_11(: Int)
	{
		PHASE_RISE,
		PHASE_FLY,
		PHASE_HOVER,
		PHASE_DIVE,
		PHASE_OVER
	};

	void setPhase( Phase phase );
	void ignite();
	void moveTo( const Vector3& pos, Vector3 direction );
	void detonate();
	void showEffects();

	Phase m_phase;
	UnsignedInt m_phaseFrame;			///< when it began
	UnsignedInt m_diveFrame;
	ObjectID m_launcherID;
	Vector3 m_start;							///< of the way it is on
	Vector3 m_direction;					///< at the start of that way
	Vector3 m_hover;
	Vector3 m_target;
	WeaponBonusConditionFlags m_extraBonusFlags;
	const WeaponTemplate *m_weapon;
	const ParticleSystemTemplate *m_exhaust;

	// Not saved, it is just drawn again.
	RadiusDecal m_decal;

};
