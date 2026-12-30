// FILE: BeastGrowthUpdate.cpp //////////////////////////////////////////////////////////////////////
// Judgement 29/12/2026: see BeastGrowthUpdate.h
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/INI.h"
#include "Common/Player.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameClient/Drawable.h"
#include "GameClient/FXList.h"
#include "GameLogic/ExperienceTracker.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/BeastGrowthUpdate.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Object.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Weapon.h"

//-------------------------------------------------------------------------------------------------
BeastGrowthUpdateModuleData::BeastGrowthUpdateModuleData() :
	m_growthPerLevel(0.0f),
	m_healPerSoldier(0.0f),
	m_eatFX(nullptr),
	m_roarRadius(0.0f),
	m_roarDelay(15 * LOGICFRAMES_PER_SECOND),
	m_roarDuration(6 * LOGICFRAMES_PER_SECOND),
	m_fleeDistance(0.0f),
	m_roarFX(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
/*static*/ void BeastGrowthUpdateModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	UpdateModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "GrowthPerLevel",	INI::parsePercentToReal,				nullptr, offsetof( BeastGrowthUpdateModuleData, m_growthPerLevel ) },
		{ "HealPerSoldier",	INI::parsePercentToReal,				nullptr, offsetof( BeastGrowthUpdateModuleData, m_healPerSoldier ) },
		{ "EatFX",					INI::parseFXList,								nullptr, offsetof( BeastGrowthUpdateModuleData, m_eatFX ) },
		{ "RoarRadius",			INI::parseReal,									nullptr, offsetof( BeastGrowthUpdateModuleData, m_roarRadius ) },
		{ "RoarDelay",			INI::parseDurationUnsignedInt,	nullptr, offsetof( BeastGrowthUpdateModuleData, m_roarDelay ) },
		{ "RoarDuration",		INI::parseDurationUnsignedInt,	nullptr, offsetof( BeastGrowthUpdateModuleData, m_roarDuration ) },
		{ "FleeDistance",		INI::parseReal,									nullptr, offsetof( BeastGrowthUpdateModuleData, m_fleeDistance ) },
		{ "RoarFX",					INI::parseFXList,								nullptr, offsetof( BeastGrowthUpdateModuleData, m_roarFX ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
BeastGrowthUpdate::BeastGrowthUpdate( Thing *thing, const ModuleData *moduleData ) : UpdateModule( thing, moduleData ),
	m_nextRoarFrame(0)
{
	setWakeFrame( getObject(), UPDATE_SLEEP( LOGICFRAMES_PER_SECOND / 2 ) );
}

//-------------------------------------------------------------------------------------------------
BeastGrowthUpdate::~BeastGrowthUpdate()
{
}

//-------------------------------------------------------------------------------------------------
Real BeastGrowthUpdate::getWantedScale() const
{
	const Object *obj = getObject();
	return obj->getTemplate()->getAssetScale() * (1.0f + getBeastGrowthUpdateModuleData()->m_growthPerLevel * (Int)obj->getVeterancyLevel());
}

//-------------------------------------------------------------------------------------------------
void BeastGrowthUpdate::onKill( const Object *victim )
{
	const BeastGrowthUpdateModuleData *data = getBeastGrowthUpdateModuleData();
	Object *obj = getObject();
	if (data->m_healPerSoldier <= 0.0f || obj->isEffectivelyDead() || !victim->isKindOf( KINDOF_INFANTRY ))
		return;

	obj->attemptHealing( obj->getBodyModule()->getMaxHealth() * data->m_healPerSoldier, obj );
	FXList::doFXPos( data->m_eatFX, victim->getPosition() );
}

//-------------------------------------------------------------------------------------------------
/** Only in a fight: without an enemy around nobody has to be driven on. */
//-------------------------------------------------------------------------------------------------
Bool BeastGrowthUpdate::roar()
{
	const BeastGrowthUpdateModuleData *data = getBeastGrowthUpdateModuleData();
	Object *obj = getObject();

	PartitionFilterRelationship filterEnemies( obj, PartitionFilterRelationship::ALLOW_ENEMIES );
	PartitionFilterAlive filterAlive;
	PartitionFilterSameMapStatus filterMapStatus( obj );
	PartitionFilter *enemies[] = { &filterEnemies, &filterAlive, &filterMapStatus, nullptr };
	if (ThePartitionManager->getClosestObject( obj, data->m_roarRadius, FROM_CENTER_2D, enemies ) == nullptr)
		return FALSE;

	FXList::doFXObj( data->m_roarFX, obj );
	static NameKeyType key_BeastGrowthUpdate = NAMEKEY( "BeastGrowthUpdate" );
	PartitionFilter *all[] = { &filterAlive, &filterMapStatus, nullptr };
	SimpleObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( obj, data->m_roarRadius, FROM_CENTER_2D, all, ITER_SORTED_NEAR_TO_FAR );
	MemoryPoolObjectHolder hold( iter );
	for (Object *other = iter->first(); other; other = iter->next())
	{
		if (other->getControllingPlayer() == obj->getControllingPlayer())
		{
			if (other->findUpdateModule( key_BeastGrowthUpdate ))
				other->doTempWeaponBonus( WEAPONBONUSCONDITION_FRENZY_ONE, data->m_roarDuration );
			continue;
		}
		AIUpdateInterface *ai = other->getAIUpdateInterface();
		if (data->m_fleeDistance <= 0.0f || ai == nullptr || !other->isKindOf( KINDOF_INFANTRY ) || other->isDisabled() || obj->getRelationship( other ) != ENEMIES)
			continue;
		Coord3D pos = *other->getPosition();
		Coord2D away = { pos.x - obj->getPosition()->x, pos.y - obj->getPosition()->y };
		if (away.length() < 1.0f)
			continue;
		away.normalize();
		pos.x += away.x * data->m_fleeDistance;
		pos.y += away.y * data->m_fleeDistance;
		// Out of an attack the move would go to the victim instead of the position.
		ai->aiIdle( CMD_FROM_AI );
		ai->aiMoveToPosition( &pos, CMD_FROM_AI );
	}
	return TRUE;
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime BeastGrowthUpdate::update()
{
	const BeastGrowthUpdateModuleData *data = getBeastGrowthUpdateModuleData();
	Object *obj = getObject();
	if (obj->isEffectivelyDead())
		return UPDATE_SLEEP_FOREVER;

	if (data->m_roarRadius > 0.0f && obj->getVeterancyLevel() == LEVEL_HEROIC && !obj->isDisabled() && TheGameLogic->getFrame() >= m_nextRoarFrame && roar())
		m_nextRoarFrame = TheGameLogic->getFrame() + data->m_roarDelay;

	// It grows slowly, so that one can see it.
	if (Drawable *draw = obj->getDrawable())
	{
		const Real scale = draw->getInstanceScale(), wanted = getWantedScale();
		if (scale != wanted)
		{
			const Real step = 0.004f * obj->getTemplate()->getAssetScale();
			draw->setInstanceScale( fabs( wanted - scale ) <= step ? wanted : scale + (wanted > scale ? step : -step) );
			return UPDATE_SLEEP_NONE;
		}
	}
	return UPDATE_SLEEP( LOGICFRAMES_PER_SECOND / 2 );
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void BeastGrowthUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void BeastGrowthUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	UpdateModule::xfer( xfer );
	xfer->xferUnsignedInt( &m_nextRoarFrame );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void BeastGrowthUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
