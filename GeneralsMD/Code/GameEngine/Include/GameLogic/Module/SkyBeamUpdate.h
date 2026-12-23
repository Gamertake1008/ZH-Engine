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


// FILE: SkyBeamUpdate.h //////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the beam of the Sonne (General Mercer), a small orbital cannon on wheels. It is the
// ProjectileObject of a weapon: a warning circle, then a beam from the sky that burns hotter the longer it stays in
// one place. It creeps after its shooter's target and cools down on the way.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/AudioEventRTS.h"
#include "GameClient/RadiusDecal.h"
#include "GameLogic/Damage.h"
#include "GameLogic/Module/UpdateModule.h"

class FXList;
class LaserUpdate;

//-------------------------------------------------------------------------------------------------
class SkyBeamUpdateModuleData : public UpdateModuleData
{
public:

	SkyBeamUpdateModuleData();

	static void buildFieldParse( MultiIniFieldParse& p );

	UnsignedInt m_warnFrames;			///< only the circle on the ground, no damage yet
	UnsignedInt m_burnFrames;
	UnsignedInt m_fadeFrames;			///< no damage any more
	UnsignedInt m_heatFrames;			///< so long in one place until it is as strong as it can be
	UnsignedInt m_pulseFrames;		///< between two times it does damage
	Real m_minDamagePerSecond;
	Real m_maxDamagePerSecond;
	Real m_minRadius;
	Real m_maxRadius;
	Real m_creepSpeed;						///< per second, 0 = it stays where it hit first
	Real m_revealRange;
	DamageType m_damageType;
	DeathType m_deathType;

	Coord3D m_launchOffset;				///< where it leaves the shooter, in his own coordinates
	AsciiString m_launchBeamName;
	AsciiString m_targetBeamName;
	const FXList *m_launchFX;			///< again and again where it leaves the shooter
	const FXList *m_impactFX;			///< once, when it hits the ground
	const FXList *m_burnFX;				///< again and again where it burns
	const FXList *m_hotFX;				///< instead of BurnFX when it is hotter than three quarters
	const FXList *m_domeFX;				///< instead of both when it ends at a dome
	UnsignedInt m_effectFrames;		///< between two of them
	AudioEventRTS m_burnSound;
	RadiusDecalTemplate m_decalTemplate;

};

//-------------------------------------------------------------------------------------------------
class SkyBeamUpdate : public UpdateModule, public ProjectileUpdateInterface
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( SkyBeamUpdate, "SkyBeamUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( SkyBeamUpdate, SkyBeamUpdateModuleData )

public:

	SkyBeamUpdate( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual void onDelete() override;
	virtual UpdateSleepTime update() override;
	virtual ProjectileUpdateInterface *getProjectileUpdateInterface() override { return this; }

	virtual void projectileLaunchAtObjectOrPosition( const Object *victim, const Coord3D *victimPos, const Object *launcher, WeaponSlotType wslot, Int specificBarrelToUse, const WeaponTemplate *detWeap, const ParticleSystemTemplate *exhaustSysOverride ) override;
	virtual void projectileFireAtObjectOrPosition( const Object *victim, const Coord3D *victimPos, const WeaponTemplate *detWeap, const ParticleSystemTemplate *exhaustSysOverride ) override { }
	virtual Bool projectileIsArmed() const override { return FALSE; }
	virtual ObjectID projectileGetLauncherID() const override { return m_launcherID; }
	virtual Bool projectileHandleCollision( Object *other ) override { return TRUE; }
	virtual void setFramesTillCountermeasureDiversionOccurs( UnsignedInt frames ) override { }
	virtual void projectileNowJammed() override { }
	virtual Bool projectileIsSuperweapon() const override { return FALSE; }
	virtual Real projectileGetDamage() const override { return getSkyBeamUpdateModuleData()->m_maxDamagePerSecond; }
	virtual void projectileShowDetonation( const Coord3D *pos ) const override { }

private:

	enum Phase CPP_11(: Int)
	{
		PHASE_WARN,
		PHASE_BURN,
		PHASE_FADE
	};

	void setPhase( Phase phase );
	Bool isLauncherReady( const Object *launcher ) const;
	Bool creep( const Object *launcher );		///< TRUE if it moved
	void burn( const Object *launcher );
	Real getStrength( Real low, Real high ) const { return low + (high - low) * m_heat; }

	void showBeams();
	void showBeam( DrawableID *id, const AsciiString& name, const Coord3D& top, const Coord3D& bottom, Real width );
	void showEffects();
	void removeEffects();

	Phase m_phase;
	UnsignedInt m_phaseFrame;			///< when it began
	ObjectID m_launcherID;
	Coord3D m_launchPos;
	Coord3D m_targetPos;
	Real m_heat;									///< 0 to 1
	Real m_domeHeight;						///< where a dome stops it, 0 = none does

	DrawableID m_launchBeamID;
	DrawableID m_targetBeamID;

	// Not saved, they just start again.
	RadiusDecal m_decal;
	AudioHandle m_soundHandle;

};
