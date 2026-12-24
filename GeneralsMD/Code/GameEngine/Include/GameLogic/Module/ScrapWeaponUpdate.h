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

// FILE: ScrapWeaponUpdate.h //////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the machines of the Scrap Baron (GLA).
// SideGunUpdate: a second weapon welded to a vehicle, it fires beside the first one.
// AttachmentUpgrade: a ram; the vehicle crushes more than before.
// MagnetCraneUpdate: lifts enemy vehicles and throws them at others.
// ScrapSlingUpdate: the giant sling, its scrap rain stays where it falls.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameLogic/Module/UpdateModule.h"
#include "GameLogic/Module/UpgradeModule.h"

class FXList;
class Thing;
class UpgradeTemplate;
class WeaponTemplate;

//-------------------------------------------------------------------------------------------------
class SideGunUpdateModuleData : public UpdateModuleData
{
public:

	AsciiString m_upgrade;			///< it is there only with this upgrade of the vehicle
	const WeaponTemplate *m_weapon;
	KindOfMaskType m_targets;
	Bool m_atGround;
	Bool m_atAircraft;
	Int m_burst;								///< shots in a row
	UnsignedInt m_burstDelay;
	UnsignedInt m_reload;

	SideGunUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class SideGunUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( SideGunUpdate, "SideGunUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( SideGunUpdate, SideGunUpdateModuleData )

public:

	SideGunUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual UpdateSleepTime update() override;

protected:

	Bool canShootAt( const Object *target ) const;
	Object *findTarget() const;

	Int m_shotsLeft;
	UnsignedInt m_nextShot;
	ObjectID m_target;

};

//-------------------------------------------------------------------------------------------------
class AttachmentUpgradeModuleData : public UpgradeModuleData
{
public:

	Int m_crusherLevel;

	AttachmentUpgradeModuleData() : m_crusherLevel(0) { }
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class AttachmentUpgrade : public UpgradeModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( AttachmentUpgrade, "AttachmentUpgrade" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( AttachmentUpgrade, AttachmentUpgradeModuleData )

public:

	AttachmentUpgrade( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype defined by MemoryPoolObject

protected:

	virtual void upgradeImplementation() override;
	virtual Bool isSubObjectsUpgrade() override { return false; }

};

//-------------------------------------------------------------------------------------------------
class MagnetCraneUpdateModuleData : public UpdateModuleData
{
public:

	Real m_range;
	Real m_throwRange;
	Real m_reach;								///< the magnet is so far in front of the middle of the crane
	Real m_height;							///< so high above the ground hangs what it holds
	UnsignedInt m_liftFrames;
	UnsignedInt m_holdFrames;
	UnsignedInt m_throwFrames;
	UnsignedInt m_reloadFrames;
	const WeaponTemplate *m_impactWeapon;	///< where the vehicle comes down
	Real m_fallDamage;					///< part of its full health that the thrown vehicle loses
	const FXList *m_liftFX;

	MagnetCraneUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class MagnetCraneUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( MagnetCraneUpdate, "MagnetCraneUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( MagnetCraneUpdate, MagnetCraneUpdateModuleData )

public:

	MagnetCraneUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual UpdateSleepTime update() override;

protected:

	enum CranePhase CPP_11(: Int) { PHASE_IDLE, PHASE_LIFT, PHASE_HOLD, PHASE_THROW };

	Bool canLift( const Object *target ) const;
	Object *findVictim() const;
	Bool findThrowTarget( Coord3D *where ) const;
	void getMagnetPos( Coord3D *pos ) const;
	void hold( Object *victim, const Coord3D& pos ) const;
	void land( Object *victim );
	void setPhase( CranePhase phase );

	Int m_phase;
	UnsignedInt m_phaseStart;
	ObjectID m_victim;
	Coord3D m_from;
	Coord3D m_to;

};

//-------------------------------------------------------------------------------------------------
class ScrapSlingUpdateModuleData : public UpdateModuleData
{
public:

	std::vector<AsciiString> m_pieces;	///< objects with StrikePathUpdate, one after the other
	Int m_count;
	Real m_radius;
	UnsignedInt m_firstDelay;
	UnsignedInt m_delay;
	Coord3D m_launchOffset;
	const FXList *m_launchFX;

	ScrapSlingUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class ScrapSlingUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( ScrapSlingUpdate, "ScrapSlingUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( ScrapSlingUpdate, ScrapSlingUpdateModuleData )

public:

	ScrapSlingUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	static ScrapSlingUpdate *find( const Object *obj );

	void shoot( const Coord3D *target );
	virtual UpdateSleepTime update() override;

protected:

	Coord3D m_target;
	Int m_left;									///< pieces that are still to fly
	UnsignedInt m_nextFrame;

};
