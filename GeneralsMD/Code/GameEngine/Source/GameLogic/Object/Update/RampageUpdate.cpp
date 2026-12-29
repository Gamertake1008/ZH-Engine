// FILE: RampageUpdate.cpp //////////////////////////////////////////////////////////////////////
// Judgement 29/12/2026: see RampageUpdate.h
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/INI.h"
#include "Common/Xfer.h"
#include "GameClient/FXList.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/RampageUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Weapon.h"

//-------------------------------------------------------------------------------------------------
RampageUpdateModuleData::RampageUpdateModuleData() :
	m_emergeFrames(0),
	m_rampageFrames(LOGICFRAMES_PER_SECOND),
	m_burrowFrames(0),
	m_range(0.0f),
	m_digFX(nullptr),
	m_digFXFrames(LOGICFRAMES_PER_SECOND / 3),
	m_emergeFX(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
/*static*/ void RampageUpdateModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	UpdateModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "EmergeTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( RampageUpdateModuleData, m_emergeFrames ) },
		{ "RampageTime",	INI::parseDurationUnsignedInt,	nullptr, offsetof( RampageUpdateModuleData, m_rampageFrames ) },
		{ "BurrowTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( RampageUpdateModuleData, m_burrowFrames ) },
		{ "Range",				INI::parseReal,									nullptr, offsetof( RampageUpdateModuleData, m_range ) },
		{ "DigFX",				INI::parseFXList,								nullptr, offsetof( RampageUpdateModuleData, m_digFX ) },
		{ "DigFXDelay",		INI::parseDurationUnsignedInt,	nullptr, offsetof( RampageUpdateModuleData, m_digFXFrames ) },
		{ "EmergeFX",			INI::parseFXList,								nullptr, offsetof( RampageUpdateModuleData, m_emergeFX ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
RampageUpdate::RampageUpdate( Thing *thing, const ModuleData *moduleData ) : UpdateModule( thing, moduleData ),
	m_state(STATE_EMERGE),
	m_stateFrame(0),
	m_victimID(INVALID_ID)
{
	setWakeFrame( getObject(), UPDATE_SLEEP_NONE );
}

//-------------------------------------------------------------------------------------------------
RampageUpdate::~RampageUpdate()
{
}

//-------------------------------------------------------------------------------------------------
void RampageUpdate::setState( State state )
{
	Object *obj = getObject();
	m_state = state;
	m_stateFrame = TheGameLogic->getFrame();

	const Bool isDigging = state != STATE_RAMPAGE;
	if (isDigging)
	{
		if (AIUpdateInterface *ai = obj->getAIUpdateInterface())
			ai->aiIdle( CMD_FROM_AI );
		obj->setDisabled( DISABLED_HELD );
	}
	else
		obj->clearDisabled( DISABLED_HELD );
	obj->setStatus( MAKE_OBJECT_STATUS_MASK2( OBJECT_STATUS_NO_ATTACK, OBJECT_STATUS_NO_COLLISIONS ), isDigging );
	if (state == STATE_EMERGE)
		obj->setModelConditionState( MODELCONDITION_UNPACKING );
	else
		obj->clearModelConditionState( MODELCONDITION_UNPACKING );
	if (state == STATE_BURROW)
		obj->setModelConditionState( MODELCONDITION_PACKING );
}

//-------------------------------------------------------------------------------------------------
void RampageUpdate::attackClosest()
{
	Object *obj = getObject();
	AIUpdateInterface *ai = obj->getAIUpdateInterface();
	const Object *victim = TheGameLogic->findObjectByID( m_victimID );
	if (ai == nullptr || (victim && !victim->isEffectivelyDead() && !ai->isIdle()))
		return;

	PartitionFilterRelationship filterEnemies( obj, PartitionFilterRelationship::ALLOW_ENEMIES );
	PartitionFilterAlive filterAlive;
	PartitionFilterSameMapStatus filterMapStatus( obj );
	PartitionFilterPossibleToAttack filterAttack( ATTACK_NEW_TARGET, obj, CMD_FROM_AI );
	PartitionFilter *filters[] = { &filterEnemies, &filterAlive, &filterMapStatus, &filterAttack, nullptr };
	Object *closest = ThePartitionManager->getClosestObject( obj, getRampageUpdateModuleData()->m_range, FROM_BOUNDINGSPHERE_2D, filters );
	m_victimID = closest ? closest->getID() : INVALID_ID;
	if (closest)
	{
		// Units of a human player do not go after targets they picked themselves without this.
		ai->setAllowedToChase( TRUE );
		ai->aiAttackObject( closest, NO_MAX_SHOTS_LIMIT, CMD_FROM_AI );
	}
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime RampageUpdate::update()
{
	const RampageUpdateModuleData *data = getRampageUpdateModuleData();
	Object *obj = getObject();
	if (obj->isEffectivelyDead())
	{
		// Held, it could not fall over.
		obj->clearDisabled( DISABLED_HELD );
		return UPDATE_SLEEP_FOREVER;
	}
	if (m_stateFrame == 0)
		setState( STATE_EMERGE );

	const UnsignedInt frames = TheGameLogic->getFrame() - m_stateFrame;
	if (m_state == STATE_RAMPAGE)
	{
		if (frames >= data->m_rampageFrames)
		{
			setState( STATE_BURROW );
			return UPDATE_SLEEP_NONE;
		}
		attackClosest();
		return UPDATE_SLEEP( LOGICFRAMES_PER_SECOND / 3 );
	}

	if (frames >= (m_state == STATE_EMERGE ? data->m_emergeFrames : data->m_burrowFrames))
	{
		if (m_state == STATE_BURROW)
		{
			TheGameLogic->destroyObject( obj );
			return UPDATE_SLEEP_FOREVER;
		}
		FXList::doFXPos( data->m_emergeFX, obj->getPosition() );
		setState( STATE_RAMPAGE );
	}
	else if (frames % max( data->m_digFXFrames, 1u ) == 0)
		FXList::doFXPos( data->m_digFX, obj->getPosition() );
	return UPDATE_SLEEP_NONE;
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void RampageUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void RampageUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	UpdateModule::xfer( xfer );
	xfer->xferUser( &m_state, sizeof( State ) );
	xfer->xferUnsignedInt( &m_stateFrame );
	xfer->xferObjectID( &m_victimID );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void RampageUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
