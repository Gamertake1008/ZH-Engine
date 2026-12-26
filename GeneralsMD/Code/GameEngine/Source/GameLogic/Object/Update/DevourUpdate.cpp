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


// FILE: DevourUpdate.cpp /////////////////////////////////////////////////////////////////////////////
// Judgement 24/12/2026: General Mercer's Fressdrohne, see DevourUpdate.h.
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/GameAudio.h"
#include "Common/Player.h"
#include "Common/Radar.h"
#include "Common/Xfer.h"
#include "GameClient/Drawable.h"
#include "GameClient/EnergyColour.h"
#include "GameClient/FXList.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Weapon.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/DevourUpdate.h"

constexpr const Real HullHeight = 0.6f;		///< where in the height of a vehicle it goes in

//-------------------------------------------------------------------------------------------------
DevourUpdateModuleData::DevourUpdateModuleData() :
	m_leapFrames( LOGICFRAMES_PER_SECOND / 2 ),
	m_boreFrames( 0 ),
	m_dropFrames( LOGICFRAMES_PER_SECOND / 3 ),
	m_leapHeight( 15.0f ),
	m_damagePerSecond( 0.0f ),
	m_pulseFrames( LOGICFRAMES_PER_SECOND / 5 ),
	m_biteWeapon( nullptr ),
	m_leapFX( nullptr ),
	m_boreFX( nullptr ),
	m_enterFX( nullptr ),
	m_eatFX( nullptr ),
	m_leaveFX( nullptr ),
	m_boreFXFrames( LOGICFRAMES_PER_SECOND / 10 ),
	m_effectFrames( LOGICFRAMES_PER_SECOND / 3 )
{
}

//-------------------------------------------------------------------------------------------------
/*static*/ void DevourUpdateModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	UpdateModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "LeapTime",					INI::parseDurationUnsignedInt,	nullptr, offsetof( DevourUpdateModuleData, m_leapFrames ) },
		{ "BoreTime",					INI::parseDurationUnsignedInt,	nullptr, offsetof( DevourUpdateModuleData, m_boreFrames ) },
		{ "DropTime",					INI::parseDurationUnsignedInt,	nullptr, offsetof( DevourUpdateModuleData, m_dropFrames ) },
		{ "LeapHeight",				INI::parseReal,									nullptr, offsetof( DevourUpdateModuleData, m_leapHeight ) },
		{ "DamagePerSecond",	INI::parseReal,									nullptr, offsetof( DevourUpdateModuleData, m_damagePerSecond ) },
		{ "PulseTime",				INI::parseDurationUnsignedInt,	nullptr, offsetof( DevourUpdateModuleData, m_pulseFrames ) },
		{ "BiteWeapon",				INI::parseWeaponTemplate,				nullptr, offsetof( DevourUpdateModuleData, m_biteWeapon ) },
		{ "LeapFX",						INI::parseFXList,								nullptr, offsetof( DevourUpdateModuleData, m_leapFX ) },
		{ "BoreFX",						INI::parseFXList,								nullptr, offsetof( DevourUpdateModuleData, m_boreFX ) },
		{ "BoreEffectTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( DevourUpdateModuleData, m_boreFXFrames ) },
		{ "EnterFX",					INI::parseFXList,								nullptr, offsetof( DevourUpdateModuleData, m_enterFX ) },
		{ "EatFX",						INI::parseFXList,								nullptr, offsetof( DevourUpdateModuleData, m_eatFX ) },
		{ "LeaveFX",					INI::parseFXList,								nullptr, offsetof( DevourUpdateModuleData, m_leaveFX ) },
		{ "EffectTime",				INI::parseDurationUnsignedInt,	nullptr, offsetof( DevourUpdateModuleData, m_effectFrames ) },
		{ "EatSound",					INI::parseAudioEventRTS,				nullptr, offsetof( DevourUpdateModuleData, m_eatSound ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
DevourUpdate::DevourUpdate( Thing *thing, const ModuleData *moduleData ) : UpdateModule( thing, moduleData ),
	m_state( STATE_NONE ),
	m_stateFrame( 0 ),
	m_victimID( INVALID_ID ),
	m_rideAngle( 0.0f ),
	m_wasEnemy( FALSE ),
	m_soundHandle( 0 )
{
	m_startPos.zero();
	m_endPos.zero();
	m_order.store( AICommandParms( AICMD_NO_COMMAND, CMD_FROM_AI ) );
	setWakeFrame( getObject(), UPDATE_SLEEP_FOREVER );
}

//-------------------------------------------------------------------------------------------------
DevourUpdate::~DevourUpdate()
{
}

//-------------------------------------------------------------------------------------------------
void DevourUpdate::onDelete()
{
	stopSound();
	UpdateModule::onDelete();
}

//-------------------------------------------------------------------------------------------------
/** What it may be sent at: soldiers and vehicles on the ground. No buildings and no aircraft. */
//-------------------------------------------------------------------------------------------------
/*static*/ Bool DevourUpdate::canLeapAt( const Object *source, const Object *victim )
{
	if (victim->isEffectivelyDead() || victim->isKindOf( KINDOF_AIRCRAFT ) || victim->isKindOf( KINDOF_STRUCTURE ))
		return FALSE;
	if (victim->isKindOf( KINDOF_INFANTRY ))
		return TRUE;
	// Not a second one: the first does its work, and this one is worth more somewhere else.
	return victim->isKindOf( KINDOF_VEHICLE ) && !findInside( victim );
}

//-------------------------------------------------------------------------------------------------
/** Energy shields keep it out as long as they stand. By itself it only goes for enemies, but on order into any vehicle. */
//-------------------------------------------------------------------------------------------------
/*static*/ Bool DevourUpdate::canEnter( const Object *source, const Object *victim )
{
	return canLeapAt( source, victim ) && victim->isKindOf( KINDOF_VEHICLE ) && !victim->isKindOf( KINDOF_DRONE )
		&& victim->getBodyModule()->getShield() <= 0.0f;
}

//-------------------------------------------------------------------------------------------------
/*static*/ DevourUpdate *DevourUpdate::findInside( const Object *victim )
{
	static NameKeyType key_DevourUpdate = NAMEKEY( "DevourUpdate" );
	Object *parasite = TheGameLogic->findObjectByID( victim->getParasiteID() );
	DevourUpdate *devour = parasite ? (DevourUpdate *)parasite->findUpdateModule( key_DevourUpdate ) : nullptr;
	return devour && (devour->m_state == STATE_INSIDE || devour->m_state == STATE_BORE) && devour->m_victimID == victim->getID() ? devour : nullptr;
}

//-------------------------------------------------------------------------------------------------
/*static*/ void DevourUpdate::expelFrom( Object *victim )
{
	if (DevourUpdate *devour = findInside( victim ))
	{
		devour->leave( victim );
		devour->getObject()->kill();
	}
}

//-------------------------------------------------------------------------------------------------
/** In the air and inside it is held: it neither walks nor falls. In the air the AI waits as well. */
//-------------------------------------------------------------------------------------------------
void DevourUpdate::setState( State state )
{
	Object *obj = getObject();
	m_state = state;
	m_stateFrame = TheGameLogic->getFrame();
	m_startPos = *obj->getPosition();

	const Bool isBusy = state != STATE_NONE;
	if (isBusy)
		obj->setDisabled( DISABLED_HELD );
	else
		obj->clearDisabled( DISABLED_HELD );
	obj->setStatus( MAKE_OBJECT_STATUS_MASK( OBJECT_STATUS_NO_COLLISIONS ), isBusy );
	obj->setStatus( MAKE_OBJECT_STATUS_MASK3( OBJECT_STATUS_MASKED, OBJECT_STATUS_UNSELECTABLE, OBJECT_STATUS_NO_ATTACK ), state == STATE_INSIDE );
	if (isLeaping())
		obj->setModelConditionState( MODELCONDITION_CLIMBING );
	else
		obj->clearModelConditionState( MODELCONDITION_CLIMBING );
	// In the air it would drop an order that is out of reach for the moment.
	AIUpdateInterface *ai = obj->getAIUpdateInterface();
	ai->setWaiting( isLeaping() ? &m_order : nullptr );
	if (!isLeaping())
	{
		AICommandParms order( AICMD_NO_COMMAND, CMD_FROM_AI );
		if (!isBusy)
			m_order.reconstitute( order );
		m_order.store( AICommandParms( AICMD_NO_COMMAND, CMD_FROM_AI ) );
		if (order.m_cmd != AICMD_NO_COMMAND)
			ai->aiDoCommand( &order );
	}
	setWakeFrame( obj, isBusy ? UPDATE_SLEEP_NONE : UPDATE_SLEEP_FOREVER );
}

//-------------------------------------------------------------------------------------------------
void DevourUpdate::leapAt( const Object *victim )
{
	Object *obj = getObject();
	if (m_state != STATE_NONE || obj->isEffectivelyDead() || !canLeapAt( obj, victim ))
		return;

	m_victimID = victim->getID();
	m_endPos = *victim->getPosition();
	setState( STATE_LEAP );
	const FXPlayerColour colour( obj );
	FXList::doFXObj( getDevourUpdateModuleData()->m_leapFX, obj );
}

//-------------------------------------------------------------------------------------------------
Bool DevourUpdate::fly( const Coord3D& end, UnsignedInt frames )
{
	Object *obj = getObject();
	const Real way = min( 1.0f, (Real)(TheGameLogic->getFrame() - m_stateFrame) / (Real)max( frames, 1u ) );
	Coord3D pos;
	pos.x = m_startPos.x + (end.x - m_startPos.x) * way;
	pos.y = m_startPos.y + (end.y - m_startPos.y) * way;
	pos.z = m_startPos.z + (end.z - m_startPos.z) * way + 4.0f * getDevourUpdateModuleData()->m_leapHeight * way * (1.0f - way) * (m_state == STATE_LEAP ? 1.0f : 0.4f);
	obj->setPosition( &pos );
	return way >= 1.0f;
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime DevourUpdate::update()
{
	const DevourUpdateModuleData *data = getDevourUpdateModuleData();
	Object *obj = getObject();
	if (m_state == STATE_NONE)
		return UPDATE_SLEEP_FOREVER;
	if (obj->isEffectivelyDead())
	{
		stopSound();
		return UPDATE_SLEEP_FOREVER;
	}

	Object *victim = TheGameLogic->findObjectByID( m_victimID );
	switch (m_state)
	{
		case STATE_LEAP:
		{
			if (victim)
				m_endPos = *victim->getPosition();
			Coord3D end = m_endPos;
			if (victim)
				end.z += victim->getGeometryInfo().getMaxHeightAbovePosition() * HullHeight;
			if (end.x != m_startPos.x || end.y != m_startPos.y)
				obj->setOrientation( atan2( end.y - m_startPos.y, end.x - m_startPos.x ) );
			if (fly( end, data->m_leapFrames ))
				land( victim );
			break;
		}

		case STATE_DROP:
			if (fly( m_endPos, data->m_dropFrames ))
				setState( STATE_NONE );
			break;

		case STATE_BORE:
		{
			if (victim == nullptr || victim->isEffectivelyDead())
			{
				if (victim)
					victim->setParasiteID( INVALID_ID );
				stopSound();
				dropFrom( victim );
				break;
			}
			// It stands on the hull, rides along and sinks in, slowly at first.
			const UnsignedInt frames = TheGameLogic->getFrame() - m_stateFrame;
			const Real way = min( 1.0f, (Real)frames / (Real)max( data->m_boreFrames, 1u ) );
			const Real height = victim->getGeometryInfo().getMaxHeightAbovePosition();
			Coord3D pos = *victim->getPosition();
			pos.z += height * HullHeight * (1.0f - way * way);
			obj->setPosition( &pos );
			obj->setOrientation( victim->getOrientation() + m_rideAngle );
			startSound( victim );
			if (frames % max( data->m_boreFXFrames, 1u ) == 0)
			{
				const FXPlayerColour colour( obj );
				FXList::doFXObj( data->m_boreFX, obj, victim );
			}
			if (way >= 1.0f)
				enter( victim );
			break;
		}

		case STATE_INSIDE:
		{
			if (victim == nullptr || victim->isEffectivelyDead() || (m_wasEnemy && victim->getRelationship( obj ) != ENEMIES))
			{
				leave( victim );
				break;
			}
			// Loading puts it back on the map.
			if (obj->friend_getPartitionData())
				hide( TRUE );
			obj->setPosition( victim->getPosition() );
			obj->setOrientation( victim->getOrientation() );

			const UnsignedInt frames = TheGameLogic->getFrame() - m_stateFrame;
			if (frames % max( data->m_effectFrames, 1u ) == 0)
			{
				const FXPlayerColour colour( obj );
				FXList::doFXObj( data->m_eatFX, victim, obj );
			}
			startSound( victim );

			const UnsignedInt pulse = max( data->m_pulseFrames, 1u );
			if (frames % pulse == 0)
			{
				DamageInfo damageInfo;
				damageInfo.in.m_damageType = DAMAGE_UNRESISTABLE;
				damageInfo.in.m_deathType = DEATH_EXPLODED;
				damageInfo.in.m_sourceID = obj->getID();
				damageInfo.in.m_sourcePlayerMask = obj->getControllingPlayer()->getPlayerMask();
				damageInfo.in.m_ignoresShield = TRUE;
				damageInfo.in.m_amount = data->m_damagePerSecond * pulse / LOGICFRAMES_PER_SECONDS_REAL;
				victim->attemptDamage( &damageInfo );
			}
			break;
		}
	}
	return m_state == STATE_NONE ? UPDATE_SLEEP_FOREVER : UPDATE_SLEEP_NONE;
}

//-------------------------------------------------------------------------------------------------
void DevourUpdate::land( Object *victim )
{
	if (victim && canEnter( getObject(), victim ))
	{
		bore( victim );
		return;
	}
	const WeaponTemplate *bite = getDevourUpdateModuleData()->m_biteWeapon;
	if (bite && victim && !victim->isEffectivelyDead())
		TheWeaponStore->createAndFireTempWeapon( bite, getObject(), victim );
	dropFrom( victim );
}

//-------------------------------------------------------------------------------------------------
void DevourUpdate::bore( Object *victim )
{
	victim->setParasiteID( getObject()->getID() );
	m_wasEnemy = victim->getRelationship( getObject() ) == ENEMIES;
	m_rideAngle = getObject()->getOrientation() - victim->getOrientation();
	setState( STATE_BORE );
}

//-------------------------------------------------------------------------------------------------
void DevourUpdate::enter( Object *victim )
{
	Object *obj = getObject();
	const FXPlayerColour colour( obj );
	FXList::doFXObj( getDevourUpdateModuleData()->m_enterFX, victim, obj );
	if (m_wasEnemy)
		TheRadar->tryInfiltrationEvent( victim );

	setState( STATE_INSIDE );
	TheGameLogic->deselectObject( obj, PLAYERMASK_ALL, TRUE );
	obj->leaveGroup();
	if (AIUpdateInterface *ai = obj->getAIUpdateInterface())
		ai->aiIdle( CMD_FROM_AI );
	hide( TRUE );
}

//-------------------------------------------------------------------------------------------------
void DevourUpdate::leave( Object *victim )
{
	Object *obj = getObject();
	if (victim)
		victim->setParasiteID( INVALID_ID );
	stopSound();
	hide( FALSE );
	const FXPlayerColour colour( obj );
	FXList::doFXPos( getDevourUpdateModuleData()->m_leaveFX, obj->getPosition(), nullptr, 0.0f, nullptr );
	dropFrom( victim );
}

//-------------------------------------------------------------------------------------------------
Real DevourUpdate::heightAt( const Coord3D& pos ) const
{
	Real waterZ;
	const PathfindLayerEnum layer = getObject()->getLayer();
	if (layer == LAYER_GROUND && TheTerrainLogic->isUnderwater( pos.x, pos.y, &waterZ ))
		return waterZ;
	return TheTerrainLogic->getLayerHeight( pos.x, pos.y, layer );
}

//-------------------------------------------------------------------------------------------------
/** To the ground beside the target, on the side it came from. */
//-------------------------------------------------------------------------------------------------
void DevourUpdate::dropFrom( const Object *victim )
{
	Object *obj = getObject();
	Coord3D pos = *obj->getPosition();
	if (victim)
	{
		const Real distance = victim->getGeometryInfo().getBoundingCircleRadius() + obj->getGeometryInfo().getBoundingCircleRadius();
		pos.x -= Cos( obj->getOrientation() ) * distance;
		pos.y -= Sin( obj->getOrientation() ) * distance;
		obj->setLayer( victim->getLayer() );
	}
	pos.z = heightAt( pos );

	FindPositionOptions options;
	options.minRadius = 0.0f;
	options.maxRadius = 60.0f;
	options.sourceToPathToDest = obj;
	if (TheTerrainLogic->isUnderwater( pos.x, pos.y ) && obj->getAIUpdateInterface()->hasLocomotorForSurface( LOCOMOTORSURFACE_WATER ))
		options.flags = FPF_IGNORE_WATER;
	Coord3D free;
	if (obj->getLayer() == LAYER_GROUND && ThePartitionManager->findPositionAround( &pos, &options, &free ))
	{
		pos = free;
		pos.z = heightAt( pos );
	}
	setState( STATE_DROP );
	m_endPos = pos;
}

//-------------------------------------------------------------------------------------------------
/** Like the hijacker in his car: nobody can see, hit or bump into it. */
//-------------------------------------------------------------------------------------------------
void DevourUpdate::hide( Bool hidden )
{
	Object *obj = getObject();
	if (hidden)
		ThePartitionManager->unRegisterObject( obj );
	else if (!obj->friend_getPartitionData())
		ThePartitionManager->registerObject( obj );
	if (Drawable *draw = obj->getDrawable())
		draw->setDrawableHidden( hidden );
}

//-------------------------------------------------------------------------------------------------
void DevourUpdate::startSound( const Object *victim )
{
	const AudioEventRTS& eat = getDevourUpdateModuleData()->m_eatSound;
	if (m_soundHandle || eat.getEventName().isEmpty())
		return;
	AudioEventRTS sound = eat;
	sound.setObjectID( victim->getID() );
	m_soundHandle = TheAudio->addAudioEvent( &sound );
}

//-------------------------------------------------------------------------------------------------
void DevourUpdate::stopSound()
{
	if (m_soundHandle)
		TheAudio->removeAudioEvent( m_soundHandle );
	m_soundHandle = 0;
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void DevourUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version
	* 2: m_rideAngle, m_wasEnemy */
// ------------------------------------------------------------------------------------------------
void DevourUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 2;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	UpdateModule::xfer( xfer );
	xfer->xferUser( &m_state, sizeof( m_state ) );
	xfer->xferUnsignedInt( &m_stateFrame );
	xfer->xferObjectID( &m_victimID );
	xfer->xferCoord3D( &m_startPos );
	xfer->xferCoord3D( &m_endPos );
	m_order.doXfer( xfer );
	if (version >= 2)
	{
		xfer->xferReal( &m_rideAngle );
		xfer->xferBool( &m_wasEnemy );
	}
	else
		m_wasEnemy = TRUE;
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void DevourUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();

	if (AIUpdateInterface *ai = getObject()->getAIUpdateInterface())
		ai->setWaiting( isLeaping() ? &m_order : nullptr );

	// The vehicle does not save who is in it, the one inside knows.
	if (m_state == STATE_INSIDE || m_state == STATE_BORE)
		if (Object *victim = TheGameLogic->findObjectByID( m_victimID ))
			victim->setParasiteID( getObject()->getID() );
}
