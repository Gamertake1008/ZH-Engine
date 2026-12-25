// FILE: StompUpdate.cpp //////////////////////////////////////////////////////////////////////////
// Judgement 25/12/2026: see StompUpdate.h
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Player.h"
#include "Common/Xfer.h"
#include "GameLogic/Module/PhysicsUpdate.h"
#include "GameLogic/Module/StompUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/Weapon.h"

//-------------------------------------------------------------------------------------------------
StompUpdateModuleData::StompUpdateModuleData() :
	m_weapon(nullptr),
	m_delay(LOGICFRAMES_PER_SECOND)
{
}

//-------------------------------------------------------------------------------------------------
/*static*/ void StompUpdateModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	UpdateModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "Weapon",		INI::parseWeaponTemplate,				nullptr, offsetof( StompUpdateModuleData, m_weapon ) },
		{ "Delay",		INI::parseDurationUnsignedInt,	nullptr, offsetof( StompUpdateModuleData, m_delay ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
StompUpdate::StompUpdate( Thing *thing, const ModuleData *moduleData ) : UpdateModule( thing, moduleData )
{
	setWakeFrame( getObject(), UPDATE_SLEEP( max( getStompUpdateModuleData()->m_delay, 1u ) ) );
}

//-------------------------------------------------------------------------------------------------
StompUpdate::~StompUpdate()
{
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime StompUpdate::update()
{
	const StompUpdateModuleData *data = getStompUpdateModuleData();
	Object *obj = getObject();
	if (obj->isEffectivelyDead())
		return UPDATE_SLEEP_FOREVER;

	const Player *player = obj->getControllingPlayer();
	const PhysicsBehavior *physics = obj->getPhysics();
	if (data->m_weapon && player && player->getResearchBonus( RESEARCH_STOMP, obj->getTemplate() ) > 0.0f
		&& physics && physics->getVelocityMagnitude() > 0.1f && !obj->isDisabled())
		TheWeaponStore->createAndFireTempWeapon( data->m_weapon, obj, obj->getPosition() );
	return UPDATE_SLEEP( max( data->m_delay, 1u ) );
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void StompUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void StompUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	UpdateModule::xfer( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void StompUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
