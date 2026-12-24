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

// FILE: ScrapWeaponUpdate.cpp ////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the machines of the Scrap Baron (GLA).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/ModelState.h"
#include "Common/Player.h"
#include "Common/RandomValue.h"
#include "Common/ThingTemplate.h"
#include "Common/Upgrade.h"
#include "Common/Xfer.h"
#include "GameClient/FXList.h"
#include "GameLogic/AI.h"
#include "GameLogic/Dome.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/PhysicsUpdate.h"
#include "GameLogic/Module/ScrapWeaponUpdate.h"
#include "GameLogic/Module/StrikePathUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/ObjectIter.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Weapon.h"

static Real getDistanceSqr( const Coord3D *a, const Coord3D *b )
{
	return sqr( a->x - b->x ) + sqr( a->y - b->y );
}

//-------------------------------------------------------------------------------------------------
/** An enemy that is there and that obj's player sees. */
static Bool isEnemyInSight( const Object *obj, const Object *other )
{
	if (other == obj || other->isEffectivelyDead() || other->isDestroyed() || other->isContained() || obj->getRelationship( other ) != ENEMIES)
		return FALSE;
	if (other->testStatus( OBJECT_STATUS_STEALTHED ) && !other->testStatus( OBJECT_STATUS_DETECTED ) && !other->testStatus( OBJECT_STATUS_DISGUISED ))
		return FALSE;
	if (other->isKindOf( KINDOF_UNATTACKABLE ) || other->testStatus( OBJECT_STATUS_MASKED ))
		return FALSE;
	return other->getShroudedStatus( obj->getControllingPlayer()->getPlayerIndex() ) <= OBJECTSHROUD_PARTIAL_CLEAR;
}

///////////////////////////////////////////////////////////////////////////////////////////////////
// SideGunUpdate
///////////////////////////////////////////////////////////////////////////////////////////////////

static const UnsignedInt SideGunIdleDelay = 10;

//-------------------------------------------------------------------------------------------------
SideGunUpdateModuleData::SideGunUpdateModuleData() :
	m_weapon(nullptr),
	m_atGround(TRUE),
	m_atAircraft(FALSE),
	m_burst(1),
	m_burstDelay(3),
	m_reload(LOGICFRAMES_PER_SECOND)
{
}

//-------------------------------------------------------------------------------------------------
void SideGunUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "Upgrade",			INI::parseAsciiString,					nullptr, offsetof( SideGunUpdateModuleData, m_upgrade ) },
		{ "Weapon",				INI::parseWeaponTemplate,				nullptr, offsetof( SideGunUpdateModuleData, m_weapon ) },
		{ "Targets",			KindOfMaskType::parseFromINI,		nullptr, offsetof( SideGunUpdateModuleData, m_targets ) },
		{ "AtGround",			INI::parseBool,									nullptr, offsetof( SideGunUpdateModuleData, m_atGround ) },
		{ "AtAircraft",		INI::parseBool,									nullptr, offsetof( SideGunUpdateModuleData, m_atAircraft ) },
		{ "Burst",				INI::parseInt,									nullptr, offsetof( SideGunUpdateModuleData, m_burst ) },
		{ "BurstDelay",		INI::parseDurationUnsignedInt,	nullptr, offsetof( SideGunUpdateModuleData, m_burstDelay ) },
		{ "ReloadTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( SideGunUpdateModuleData, m_reload ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
SideGunUpdate::SideGunUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData ),
	m_shotsLeft(0),
	m_nextShot(0),
	m_target(INVALID_ID)
{
}

//-------------------------------------------------------------------------------------------------
SideGunUpdate::~SideGunUpdate()
{
}

//-------------------------------------------------------------------------------------------------
Bool SideGunUpdate::canShootAt( const Object *target ) const
{
	const SideGunUpdateModuleData *data = getSideGunUpdateModuleData();
	const Object *obj = getObject();
	if (!target || !isEnemyInSight( obj, target ) || !target->isAnyKindOf( data->m_targets ))
		return FALSE;
	if (target->isAirborneTarget() ? !data->m_atAircraft : !data->m_atGround)
		return FALSE;
	if (TheDomes && TheDomes->separates( obj, target ))
		return FALSE;
	WeaponBonus bonus;
	const Real range = data->m_weapon->getAttackRange( bonus ) + target->getGeometryInfo().getBoundingCircleRadius();
	return getDistanceSqr( obj->getPosition(), target->getPosition() ) <= sqr( range );
}

//-------------------------------------------------------------------------------------------------
Object *SideGunUpdate::findTarget() const
{
	const Object *obj = getObject();
	const AIUpdateInterface *ai = obj->getAI();
	Object *victim = ai ? ai->getCurrentVictim() : nullptr;
	if (canShootAt( victim ))
		return victim;

	WeaponBonus bonus;
	Object *best = nullptr;
	Real bestDistance = 0.0f;
	SimpleObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( obj->getPosition(), getSideGunUpdateModuleData()->m_weapon->getAttackRange( bonus ), FROM_CENTER_2D );
	MemoryPoolObjectHolder hold( iter );
	for (Object *other = iter->first(); other; other = iter->next())
	{
		// buildings only if the vehicle itself attacks them
		if (other->isKindOf( KINDOF_STRUCTURE ) && !other->isKindOf( KINDOF_FS_BASE_DEFENSE ))
			continue;
		if (!canShootAt( other ))
			continue;
		const Real distance = getDistanceSqr( obj->getPosition(), other->getPosition() );
		if (!best || distance < bestDistance || (distance == bestDistance && other->getID() < best->getID()))
		{
			best = other;
			bestDistance = distance;
		}
	}
	return best;
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime SideGunUpdate::update()
{
	const SideGunUpdateModuleData *data = getSideGunUpdateModuleData();
	Object *obj = getObject();
	if (obj->isEffectivelyDead() || !data->m_weapon)
		return UPDATE_SLEEP_FOREVER;
	const UpgradeTemplate *upgrade = TheUpgradeCenter->findUpgrade( data->m_upgrade );
	if (!upgrade || !obj->hasUpgrade( upgrade ))
		return UPDATE_SLEEP( LOGICFRAMES_PER_SECOND );

	const UnsignedInt now = TheGameLogic->getFrame();
	if (now < m_nextShot)
		return UPDATE_SLEEP( m_nextShot - now );
	if (obj->isContained() || obj->testStatus( OBJECT_STATUS_UNDER_CONSTRUCTION ))
		return UPDATE_SLEEP( SideGunIdleDelay );

	Object *target = m_shotsLeft > 0 ? TheGameLogic->findObjectByID( m_target ) : nullptr;
	if (!canShootAt( target ))
	{
		target = findTarget();
		m_shotsLeft = data->m_burst;
	}
	if (!target)
	{
		m_shotsLeft = 0;
		return UPDATE_SLEEP( SideGunIdleDelay );
	}
	m_target = target->getID();

	// TERTIARY: the model names the muzzle of the part for this slot.
	Weapon *weapon = TheWeaponStore->allocateNewWeapon( data->m_weapon, TERTIARY_WEAPON );
	weapon->loadAmmoNow( obj );
	weapon->fireWeapon( obj, target );
	deleteInstance( weapon );

	--m_shotsLeft;
	m_nextShot = now + max( m_shotsLeft > 0 ? data->m_burstDelay : data->m_reload, 1u );
	return UPDATE_SLEEP( m_nextShot - now );
}

// ------------------------------------------------------------------------------------------------
void SideGunUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
	xfer->xferUnsignedInt( &m_nextShot );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void SideGunUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UpdateModule::xfer( xfer );
	xfer->xferInt( &m_shotsLeft );
	xfer->xferUnsignedInt( &m_nextShot );
	xfer->xferObjectID( &m_target );
}

// ------------------------------------------------------------------------------------------------
void SideGunUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}

///////////////////////////////////////////////////////////////////////////////////////////////////
// AttachmentUpgrade
///////////////////////////////////////////////////////////////////////////////////////////////////

//-------------------------------------------------------------------------------------------------
void AttachmentUpgradeModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpgradeModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "CrusherLevel",	INI::parseInt,	nullptr, offsetof( AttachmentUpgradeModuleData, m_crusherLevel ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
AttachmentUpgrade::AttachmentUpgrade( Thing *thing, const ModuleData* moduleData ) : UpgradeModule( thing, moduleData )
{
}

//-------------------------------------------------------------------------------------------------
AttachmentUpgrade::~AttachmentUpgrade()
{
}

//-------------------------------------------------------------------------------------------------
void AttachmentUpgrade::upgradeImplementation()
{
	getObject()->raiseCrusherLevel( (UnsignedByte)getAttachmentUpgradeModuleData()->m_crusherLevel );
}

// ------------------------------------------------------------------------------------------------
void AttachmentUpgrade::crc( Xfer *xfer )
{
	UpgradeModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void AttachmentUpgrade::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	UpgradeModule::xfer( xfer );
}

// ------------------------------------------------------------------------------------------------
void AttachmentUpgrade::loadPostProcess()
{
	UpgradeModule::loadPostProcess();
	if (isAlreadyUpgraded())		// the object does not save it
		upgradeImplementation();
}

///////////////////////////////////////////////////////////////////////////////////////////////////
// MagnetCraneUpdate
///////////////////////////////////////////////////////////////////////////////////////////////////

static const UnsignedInt CraneIdleDelay = 10;
static const Real CraneThrowArc = 45.0f;

//-------------------------------------------------------------------------------------------------
MagnetCraneUpdateModuleData::MagnetCraneUpdateModuleData() :
	m_range(150.0f),
	m_throwRange(250.0f),
	m_reach(45.0f),
	m_height(45.0f),
	m_liftFrames(45),
	m_holdFrames(20),
	m_throwFrames(25),
	m_reloadFrames(6 * LOGICFRAMES_PER_SECOND),
	m_impactWeapon(nullptr),
	m_fallDamage(0.7f),
	m_liftFX(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
void MagnetCraneUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "Range",				INI::parseReal,									nullptr, offsetof( MagnetCraneUpdateModuleData, m_range ) },
		{ "ThrowRange",		INI::parseReal,									nullptr, offsetof( MagnetCraneUpdateModuleData, m_throwRange ) },
		{ "MagnetReach",	INI::parseReal,									nullptr, offsetof( MagnetCraneUpdateModuleData, m_reach ) },
		{ "MagnetHeight",	INI::parseReal,									nullptr, offsetof( MagnetCraneUpdateModuleData, m_height ) },
		{ "LiftTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( MagnetCraneUpdateModuleData, m_liftFrames ) },
		{ "HoldTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( MagnetCraneUpdateModuleData, m_holdFrames ) },
		{ "ThrowTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( MagnetCraneUpdateModuleData, m_throwFrames ) },
		{ "ReloadTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( MagnetCraneUpdateModuleData, m_reloadFrames ) },
		{ "ImpactWeapon",	INI::parseWeaponTemplate,				nullptr, offsetof( MagnetCraneUpdateModuleData, m_impactWeapon ) },
		{ "FallDamage",		INI::parsePercentToReal,				nullptr, offsetof( MagnetCraneUpdateModuleData, m_fallDamage ) },
		{ "LiftFX",				INI::parseFXList,								nullptr, offsetof( MagnetCraneUpdateModuleData, m_liftFX ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
MagnetCraneUpdate::MagnetCraneUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData ),
	m_phase(PHASE_IDLE),
	m_phaseStart(0),
	m_victim(INVALID_ID)
{
	m_from.zero();
	m_to.zero();
}

//-------------------------------------------------------------------------------------------------
MagnetCraneUpdate::~MagnetCraneUpdate()
{
}

//-------------------------------------------------------------------------------------------------
/** Vehicles on the ground. Not what a player can only have once. */
//-------------------------------------------------------------------------------------------------
Bool MagnetCraneUpdate::canLift( const Object *target ) const
{
	return target && isEnemyInSight( getObject(), target ) && target->isKindOf( KINDOF_VEHICLE ) && !target->isKindOf( KINDOF_AIRCRAFT )
		&& !target->isKindOf( KINDOF_STRUCTURE ) && !target->isKindOf( KINDOF_BOAT ) && !target->isKindOf( KINDOF_IMMOBILE )
		&& !target->isSignificantlyAboveTerrain() && !target->isDisabledByType( DISABLED_HELD )
		&& target->getTemplate()->getMaxSimultaneousOfType() != 1
		&& !(TheDomes && TheDomes->separates( getObject(), target ))
		&& getDistanceSqr( getObject()->getPosition(), target->getPosition() ) <= sqr( getMagnetCraneUpdateModuleData()->m_range );
}

//-------------------------------------------------------------------------------------------------
Object *MagnetCraneUpdate::findVictim() const
{
	const Object *obj = getObject();
	Object *victim = obj->getAI() ? obj->getAI()->getCurrentVictim() : nullptr;
	if (canLift( victim ))
		return victim;

	Object *best = nullptr;
	Real bestDistance = 0.0f;
	SimpleObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( obj->getPosition(), getMagnetCraneUpdateModuleData()->m_range, FROM_CENTER_2D );
	MemoryPoolObjectHolder hold( iter );
	for (Object *other = iter->first(); other; other = iter->next())
	{
		if (!canLift( other ))
			continue;
		const Real distance = getDistanceSqr( obj->getPosition(), other->getPosition() );
		if (!best || distance < bestDistance || (distance == bestDistance && other->getID() < best->getID()))
		{
			best = other;
			bestDistance = distance;
		}
	}
	return best;
}

//-------------------------------------------------------------------------------------------------
Bool MagnetCraneUpdate::findThrowTarget( Coord3D *where ) const
{
	const Object *obj = getObject();
	const Object *best = nullptr;
	Real bestDistance = 0.0f;
	SimpleObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( obj->getPosition(), getMagnetCraneUpdateModuleData()->m_throwRange, FROM_CENTER_2D );
	MemoryPoolObjectHolder holder( iter );
	for (const Object *other = iter->first(); other; other = iter->next())
	{
		if (other->getID() == m_victim || other->isAirborneTarget() || !isEnemyInSight( obj, other ))
			continue;
		if (!other->isKindOf( KINDOF_VEHICLE ) && !other->isKindOf( KINDOF_INFANTRY ) && !other->isKindOf( KINDOF_STRUCTURE ))
			continue;
		const Real distance = getDistanceSqr( obj->getPosition(), other->getPosition() );
		if (!best || distance < bestDistance || (distance == bestDistance && other->getID() < best->getID()))
		{
			best = other;
			bestDistance = distance;
		}
	}
	if (best)
		*where = *best->getPosition();
	return best != nullptr;
}

//-------------------------------------------------------------------------------------------------
void MagnetCraneUpdate::getMagnetPos( Coord3D *pos ) const
{
	const MagnetCraneUpdateModuleData *data = getMagnetCraneUpdateModuleData();
	const Object *obj = getObject();
	Real turn = 0.0f;
	Real pitch = 0.0f;
	const AIUpdateInterface *ai = obj->getAI();
	if (ai)
		ai->getTurretRotAndPitch( TURRET_MAIN, &turn, &pitch );
	const Real angle = obj->getOrientation() + turn;
	*pos = *obj->getPosition();
	pos->x += Cos( angle ) * data->m_reach;
	pos->y += Sin( angle ) * data->m_reach;
	pos->z += data->m_height;
}

//-------------------------------------------------------------------------------------------------
/** While it is held it neither drives nor shoots nor falls. If the crane dies it falls some frames later. */
//-------------------------------------------------------------------------------------------------
void MagnetCraneUpdate::hold( Object *victim, const Coord3D& pos ) const
{
	victim->setDisabledUntil( DISABLED_HELD, TheGameLogic->getFrame() + 4 );
	victim->setPosition( &pos );
	PhysicsBehavior *physics = victim->getPhysics();
	if (physics)
	{
		physics->scrubVelocity2D( 0.0f );
		physics->scrubVelocityZ( 0.0f );
	}
}

//-------------------------------------------------------------------------------------------------
void MagnetCraneUpdate::land( Object *victim )
{
	const MagnetCraneUpdateModuleData *data = getMagnetCraneUpdateModuleData();
	Object *obj = getObject();
	const Coord3D where = m_to;
	if (victim)
	{
		victim->clearDisabled( DISABLED_HELD );
		DamageInfo damage;
		damage.in.m_damageType = DAMAGE_UNRESISTABLE;
		damage.in.m_deathType = DEATH_NORMAL;
		damage.in.m_sourceID = obj->getID();
		damage.in.m_sourcePlayerMask = obj->getControllingPlayer()->getPlayerMask();
		damage.in.m_amount = victim->getBodyModule()->getMaxHealth() * data->m_fallDamage;
		victim->attemptDamage( &damage );
	}
	if (data->m_impactWeapon)
		TheWeaponStore->createAndFireTempWeapon( data->m_impactWeapon, obj, &where );
}

//-------------------------------------------------------------------------------------------------
void MagnetCraneUpdate::setPhase( CranePhase phase )
{
	m_phase = phase;
	m_phaseStart = TheGameLogic->getFrame();
	if (phase == PHASE_LIFT)
		getObject()->setModelConditionState( MODELCONDITION_FIRING_B );
	else if (phase == PHASE_IDLE)
	{
		getObject()->clearModelConditionState( MODELCONDITION_FIRING_B );
		m_victim = INVALID_ID;
	}
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime MagnetCraneUpdate::update()
{
	const MagnetCraneUpdateModuleData *data = getMagnetCraneUpdateModuleData();
	Object *obj = getObject();
	if (obj->isEffectivelyDead())
		return UPDATE_SLEEP_FOREVER;
	const UnsignedInt now = TheGameLogic->getFrame();
	const UnsignedInt age = now - m_phaseStart;

	if (m_phase == PHASE_IDLE)
	{
		if (m_phaseStart != 0 && age < data->m_reloadFrames)
			return UPDATE_SLEEP( data->m_reloadFrames - age );
		Object *victim = obj->isContained() ? nullptr : findVictim();
		if (!victim)
			return UPDATE_SLEEP( CraneIdleDelay );
		m_victim = victim->getID();
		m_from = *victim->getPosition();
		if (victim->getAI())
			victim->getAI()->aiIdle( CMD_FROM_AI );
		if (obj->getAI() && obj->getAI()->isIdle())
			obj->getAI()->aiAttackObject( victim, 1, CMD_FROM_AI );		// the crane turns to it
		setPhase( PHASE_LIFT );
		FXList::doFXObj( data->m_liftFX, victim );
		return UPDATE_SLEEP_NONE;
	}

	Object *victim = TheGameLogic->findObjectByID( m_victim );
	if (!victim || victim->isEffectivelyDead())
	{
		// shot down on the magnet: in the air it is still a missile
		if (m_phase == PHASE_THROW)
			land( nullptr );
		setPhase( PHASE_IDLE );
		return UPDATE_SLEEP_NONE;
	}

	Coord3D magnet;
	getMagnetPos( &magnet );
	switch (m_phase)
	{
		case PHASE_LIFT:
		{
			const Real t = min( (Real)age / (Real)max( data->m_liftFrames, 1u ), 1.0f );
			const Real s = t * t * (3.0f - 2.0f * t);
			Coord3D pos;
			pos.x = m_from.x + (magnet.x - m_from.x) * s;
			pos.y = m_from.y + (magnet.y - m_from.y) * s;
			pos.z = m_from.z + (magnet.z - m_from.z) * s;
			hold( victim, pos );
			if (t >= 1.0f)
				setPhase( PHASE_HOLD );
			break;
		}

		case PHASE_HOLD:
		{
			hold( victim, magnet );
			if (age < data->m_holdFrames)
				break;
			m_from = magnet;
			if (!findThrowTarget( &m_to ))
				m_to = magnet;								// nobody else there: down it goes, that hurts, too
			m_to.z = TheTerrainLogic->getGroundHeight( m_to.x, m_to.y );
			setPhase( PHASE_THROW );
			break;
		}

		case PHASE_THROW:
		{
			const Real t = min( (Real)age / (Real)max( data->m_throwFrames, 1u ), 1.0f );
			const Bool wide = getDistanceSqr( &m_from, &m_to ) > sqr( 20.0f );
			Coord3D pos;
			pos.x = m_from.x + (m_to.x - m_from.x) * t;
			pos.y = m_from.y + (m_to.y - m_from.y) * t;
			pos.z = m_from.z + (m_to.z - m_from.z) * (wide ? t : t * t) + (wide ? CraneThrowArc * 4.0f * t * (1.0f - t) : 0.0f);
			hold( victim, pos );
			if (t >= 1.0f)
			{
				land( victim );
				setPhase( PHASE_IDLE );
			}
			break;
		}
	}
	return UPDATE_SLEEP_NONE;
}

// ------------------------------------------------------------------------------------------------
void MagnetCraneUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
	xfer->xferInt( &m_phase );
	xfer->xferObjectID( &m_victim );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void MagnetCraneUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UpdateModule::xfer( xfer );
	xfer->xferInt( &m_phase );
	xfer->xferUnsignedInt( &m_phaseStart );
	xfer->xferObjectID( &m_victim );
	xfer->xferCoord3D( &m_from );
	xfer->xferCoord3D( &m_to );
}

// ------------------------------------------------------------------------------------------------
void MagnetCraneUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}

///////////////////////////////////////////////////////////////////////////////////////////////////
// ScrapSlingUpdate
///////////////////////////////////////////////////////////////////////////////////////////////////

//-------------------------------------------------------------------------------------------------
ScrapSlingUpdateModuleData::ScrapSlingUpdateModuleData() :
	m_count(12),
	m_radius(120.0f),
	m_firstDelay(LOGICFRAMES_PER_SECOND),
	m_delay(LOGICFRAMES_PER_SECOND / 2),
	m_launchFX(nullptr)
{
	m_launchOffset.zero();
}

//-------------------------------------------------------------------------------------------------
void ScrapSlingUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "Pieces",				INI::parseAsciiStringVector,		nullptr, offsetof( ScrapSlingUpdateModuleData, m_pieces ) },
		{ "Count",				INI::parseInt,									nullptr, offsetof( ScrapSlingUpdateModuleData, m_count ) },
		{ "Radius",				INI::parseReal,									nullptr, offsetof( ScrapSlingUpdateModuleData, m_radius ) },
		{ "FirstDelay",		INI::parseDurationUnsignedInt,	nullptr, offsetof( ScrapSlingUpdateModuleData, m_firstDelay ) },
		{ "Delay",				INI::parseDurationUnsignedInt,	nullptr, offsetof( ScrapSlingUpdateModuleData, m_delay ) },
		{ "LaunchOffset",	INI::parseCoord3D,							nullptr, offsetof( ScrapSlingUpdateModuleData, m_launchOffset ) },
		{ "LaunchFX",			INI::parseFXList,								nullptr, offsetof( ScrapSlingUpdateModuleData, m_launchFX ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
ScrapSlingUpdate::ScrapSlingUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData ),
	m_left(0),
	m_nextFrame(0)
{
	m_target.zero();
}

//-------------------------------------------------------------------------------------------------
ScrapSlingUpdate::~ScrapSlingUpdate()
{
}

//-------------------------------------------------------------------------------------------------
ScrapSlingUpdate *ScrapSlingUpdate::find( const Object *obj )
{
	static const NameKeyType key = NAMEKEY( "ScrapSlingUpdate" );
	return obj ? static_cast<ScrapSlingUpdate *>(obj->findUpdateModule( key )) : nullptr;
}

//-------------------------------------------------------------------------------------------------
void ScrapSlingUpdate::shoot( const Coord3D *target )
{
	const ScrapSlingUpdateModuleData *data = getScrapSlingUpdateModuleData();
	m_target = *target;
	m_left = data->m_pieces.empty() ? 0 : data->m_count;
	m_nextFrame = TheGameLogic->getFrame() + data->m_firstDelay;
	getObject()->setModelConditionState( MODELCONDITION_FIRING_A );
	setWakeFrame( getObject(), UPDATE_SLEEP_NONE );
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime ScrapSlingUpdate::update()
{
	const ScrapSlingUpdateModuleData *data = getScrapSlingUpdateModuleData();
	Object *obj = getObject();
	if (m_left <= 0 || obj->isEffectivelyDead())
	{
		obj->clearModelConditionState( MODELCONDITION_FIRING_A );
		return UPDATE_SLEEP_FOREVER;		// shoot wakes it
	}
	const UnsignedInt now = TheGameLogic->getFrame();
	if (now < m_nextFrame)
		return UPDATE_SLEEP( m_nextFrame - now );

	const Real facing = obj->getOrientation();
	Coord3D start = *obj->getPosition();
	start.x += Cos( facing ) * data->m_launchOffset.x - Sin( facing ) * data->m_launchOffset.y;
	start.y += Sin( facing ) * data->m_launchOffset.x + Cos( facing ) * data->m_launchOffset.y;
	start.z += data->m_launchOffset.z;

	// The first one hits the middle.
	Coord3D end = m_target;
	if (m_left < data->m_count)
	{
		const Real angle = GameLogicRandomValueReal( 0.0f, 2.0f * PI );
		const Real distance = WWMath::Sqrt( GameLogicRandomValueReal( 0.0f, 1.0f ) ) * data->m_radius;
		end.x += Cos( angle ) * distance;
		end.y += Sin( angle ) * distance;
	}
	const size_t piece = (size_t)(data->m_count - m_left) % data->m_pieces.size();
	StrikePathUpdate::create( data->m_pieces[ piece ], obj, start, end, TRUE );
	FXList::doFXPos( data->m_launchFX, &start );

	--m_left;
	m_nextFrame = now + max( data->m_delay, 1u );
	return UPDATE_SLEEP( m_nextFrame - now );
}

// ------------------------------------------------------------------------------------------------
void ScrapSlingUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
	xfer->xferInt( &m_left );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void ScrapSlingUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UpdateModule::xfer( xfer );
	xfer->xferCoord3D( &m_target );
	xfer->xferInt( &m_left );
	xfer->xferUnsignedInt( &m_nextFrame );
}

// ------------------------------------------------------------------------------------------------
void ScrapSlingUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
