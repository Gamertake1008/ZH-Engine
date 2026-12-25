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

// FILE: Scrapyard.cpp ////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the scrap of the Scrap Baron (GLA).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/PlayerTemplate.h"
#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameLogic/AI.h"
#include "GameLogic/ExperienceTracker.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/CreateModule.h"
#include "GameLogic/Module/WreckUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Scrapyard.h"
#include "GameLogic/TerrainLogic.h"

ScrapyardManager *TheScrapyards = nullptr;

static const char *const WreckObject = "JudgementSchrottWrack";
static const char *const HeapObject = "JudgementSchrottHaufen";
static const Int MoneyPerScrap = 20;					///< a tank for 900 leaves 45
static const Int MinScrap = 10;
static const Int MaxScrap = 150;
static const UnsignedInt MaxDyingFrames = 15 * LOGICFRAMES_PER_SECOND;

//-------------------------------------------------------------------------------------------------
ScrapyardManager::ScrapyardManager()
{
	reset();
}

//-------------------------------------------------------------------------------------------------
void ScrapyardManager::reset()
{
	m_dying.clear();
	for (ScrapAccount& account : m_accounts)
		account = { 0, 0, 0, 0 };
}

//-------------------------------------------------------------------------------------------------
Bool ScrapyardManager::isCollector( const Player *player )
{
	return player && player->getPlayerTemplate() && player->getPlayerTemplate()->collectsWrecks();
}

//-------------------------------------------------------------------------------------------------
Bool ScrapyardManager::isCollecting() const
{
	for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
	{
		const Player *player = ThePlayerList->getNthPlayer( i );
		if (isCollector( player ) && !player->isPlayerDead())
			return TRUE;
	}
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
static Int getOrigin( const Player *player )
{
	const PlayerTemplate *side = player ? player->getPlayerTemplate() : nullptr;
	if (!side)
		return 0;
	if (side->getBaseSide().compareNoCase( "USA" ) == 0)
		return SCRAP_FROM_AMERICA;
	if (side->getBaseSide().compareNoCase( "China" ) == 0)
		return SCRAP_FROM_CHINA;
	if (side->getBaseSide().compareNoCase( "GLA" ) == 0)
		return SCRAP_FROM_GLA;
	return 0;
}

//-------------------------------------------------------------------------------------------------
void ScrapyardManager::onDeath( const Object *obj )
{
	// not a tree or a missile, not what sinks back into the ground because it was sold or never finished
	const Bool vehicle = obj->isKindOf( KINDOF_VEHICLE );
	const Bool structure = obj->isKindOf( KINDOF_STRUCTURE );
	if ((!vehicle && !structure) || obj->isKindOf( KINDOF_PROJECTILE ) || obj->isKindOf( KINDOF_HULK ) || obj->isKindOf( KINDOF_NO_COLLIDE ))
		return;
	if (obj->testStatus( OBJECT_STATUS_UNDER_CONSTRUCTION ) || obj->testStatus( OBJECT_STATUS_SOLD ) || obj->getContainedBy())
		return;
	const Int cost = obj->getTemplate()->friend_getBuildCost();
	if (cost <= 0 || obj->isNeutralControlled() || !isCollecting())
		return;

	Dying dying;
	dying.object = obj->getID();
	if (vehicle && !obj->isKindOf( KINDOF_AIRCRAFT ) && !obj->isKindOf( KINDOF_DRONE ) && !obj->isKindOf( KINDOF_BOAT ))
		dying.thing = obj->getTemplate()->getName();
	dying.pos = *obj->getPosition();
	dying.angle = obj->getOrientation();
	dying.scrap = clamp( MinScrap, cost / MoneyPerScrap, MaxScrap );
	dying.origins = getOrigin( obj->getControllingPlayer() );
	dying.since = TheGameLogic->getFrame();
	m_dying.push_back( dying );
}

//-------------------------------------------------------------------------------------------------
void ScrapyardManager::update()
{
	for (size_t i = 0; i < m_dying.size(); )
	{
		Dying& dying = m_dying[i];
		const Object *obj = TheGameLogic->findObjectByID( dying.object );
		if (obj && !obj->isDestroyed() && TheGameLogic->getFrame() < dying.since + MaxDyingFrames)
		{
			// an aircraft falls down first
			dying.pos = *obj->getPosition();
			dying.angle = obj->getOrientation();
			++i;
			continue;
		}
		const Dying gone = dying;
		m_dying.erase( m_dying.begin() + i );
		createWreck( gone );
	}
}

//-------------------------------------------------------------------------------------------------
static Object *place( const char *name, const Coord3D& where, Real angle )
{
	const ThingTemplate *thing = TheThingFactory->findTemplate( name );
	Player *neutral = ThePlayerList->getNeutralPlayer();
	if (!thing || !neutral)
		return nullptr;

	Region3D extent;
	TheTerrainLogic->getExtent( &extent );
	Coord3D pos = where;
	if (pos.x < extent.lo.x || pos.x > extent.hi.x || pos.y < extent.lo.y || pos.y > extent.hi.y)
		return nullptr;
	if (TheTerrainLogic->isUnderwater( pos.x, pos.y ))
		return nullptr;
	const PathfindLayerEnum layer = TheTerrainLogic->getLayerForDestination( &pos );
	pos.z = layer == LAYER_GROUND ? TheTerrainLogic->getGroundHeight( pos.x, pos.y ) : TheTerrainLogic->getLayerHeight( pos.x, pos.y, layer );

	Object *obj = TheThingFactory->newObject( thing, neutral->getDefaultTeam() );
	if (!obj)
		return nullptr;
	obj->setLayer( layer );
	obj->setPosition( &pos );
	obj->setOrientation( angle );
	return obj;
}

//-------------------------------------------------------------------------------------------------
Object *ScrapyardManager::createWreck( const Dying& dying )
{
	if (dying.thing.isEmpty())
		return createHeap( &dying.pos, dying.angle, dying.scrap, dying.origins );

	Object *obj = place( WreckObject, dying.pos, dying.angle );
	WreckUpdate *wreck = WreckUpdate::find( obj );
	if (wreck)
		wreck->setWreck( dying.thing, dying.scrap, dying.origins );
	return obj;
}

//-------------------------------------------------------------------------------------------------
Object *ScrapyardManager::createHeap( const Coord3D *pos, Real angle, Int scrap, Int origins )
{
	Object *obj = place( HeapObject, *pos, angle );
	WreckUpdate *wreck = WreckUpdate::find( obj );
	if (wreck)
		wreck->setWreck( AsciiString::TheEmptyString, scrap, origins );
	return obj;
}

//-------------------------------------------------------------------------------------------------
const ScrapAccount& ScrapyardManager::getAccount( const Player *player ) const
{
	return m_accounts[ player->getPlayerIndex() ];
}

//-------------------------------------------------------------------------------------------------
void ScrapyardManager::deliver( const Player *player, Int scrap, Int origins )
{
	ScrapAccount& account = m_accounts[ player->getPlayerIndex() ];
	account.stock += scrap;
	account.delivered |= origins;
}

//-------------------------------------------------------------------------------------------------
Bool ScrapyardManager::pay( const Player *player, Int scrap )
{
	if (!canPay( player, scrap ))
		return FALSE;
	if (scrap > 0)
		m_accounts[ player->getPlayerIndex() ].stock -= scrap;
	return TRUE;
}

//-------------------------------------------------------------------------------------------------
void ScrapyardManager::refund( const Player *player, Int scrap )
{
	if (player && scrap > 0)
		m_accounts[ player->getPlayerIndex() ].stock += scrap;
}

//-------------------------------------------------------------------------------------------------
Int ScrapyardManager::getScrapOf( const Object *obj )
{
	const ThingTemplate *thing = obj->getTemplate();
	return clamp( MinScrap, thing->friend_getBuildCost() / MoneyPerScrap, MaxScrap ) + thing->getScrapCost() / 2;
}

//-------------------------------------------------------------------------------------------------
void ScrapyardManager::setLevel( const Player *player, Int level, Int cost )
{
	ScrapAccount& account = m_accounts[ player->getPlayerIndex() ];
	account.level = clamp( (Int)LEVEL_REGULAR, level, (Int)LEVEL_HEROIC );
	account.cost = max( cost, 0 );
}

//-------------------------------------------------------------------------------------------------
void ScrapyardManager::onVehicleBuilt( Object *obj )
{
	const Player *player = obj->getControllingPlayer();
	if (!isCollector( player ) || !obj->isKindOf( KINDOF_VEHICLE ) || !obj->isAbleToAttack())
		return;
	ScrapAccount& account = m_accounts[ player->getPlayerIndex() ];
	ExperienceTracker *experience = obj->getExperienceTracker();
	if (account.level <= LEVEL_REGULAR || account.stock < account.cost || !experience || !experience->isTrainable()
		|| experience->getVeterancyLevel() >= account.level)
		return;
	account.stock -= account.cost;
	experience->setVeterancyLevel( (VeterancyLevel)account.level );
}

//-------------------------------------------------------------------------------------------------
Bool ScrapyardManager::canRevive( const Object *obj, const Player *player ) const
{
	const WreckUpdate *wreck = WreckUpdate::find( obj );
	if (!wreck || !player || obj->isDestroyed() || obj->isEffectivelyDead())
		return FALSE;
	const ThingTemplate *thing = wreck->getThing();
	return thing && player->canBuildMoreOfType( thing );
}

//-------------------------------------------------------------------------------------------------
Object *ScrapyardManager::revive( Object *wreck, Player *player, Real healthPercent )
{
	if (!canRevive( wreck, player ))
		return nullptr;
	const ThingTemplate *thing = WreckUpdate::find( wreck )->getThing();
	Object *obj = TheThingFactory->newObject( thing, player->getDefaultTeam() );
	if (!obj)
		return nullptr;

	obj->setLayer( wreck->getLayer() );
	obj->setPosition( wreck->getPosition() );
	obj->setOrientation( wreck->getOrientation() );
	player->onUnitCreated( nullptr, obj );
	for (BehaviorModule **m = obj->getBehaviorModules(); *m; ++m)
	{
		CreateModuleInterface *create = (*m)->getCreate();
		if (create)
			create->onBuildComplete();
	}
	BodyModuleInterface *body = obj->getBodyModule();
	if (body)
		body->internalChangeHealth( body->getMaxHealth() * healthPercent - body->getHealth() );
	TheGameLogic->destroyObject( wreck );
	return obj;
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void ScrapyardManager::crc( Xfer *xfer )
{
	for (Dying& dying : m_dying)
		xfer->xferObjectID( &dying.object );
	for (ScrapAccount& account : m_accounts)
	{
		if (account.stock == 0 && account.level == 0 && account.delivered == 0)
			continue;
		xfer->xferInt( &account.stock );
		xfer->xferInt( &account.level );
		xfer->xferInt( &account.cost );
		xfer->xferInt( &account.delivered );
	}
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void ScrapyardManager::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UnsignedShort count = (UnsignedShort)m_dying.size();
	xfer->xferUnsignedShort( &count );
	if (xfer->getXferMode() == XFER_LOAD)
		m_dying.assign( count, Dying() );
	for (Dying& dying : m_dying)
	{
		xfer->xferObjectID( &dying.object );
		xfer->xferAsciiString( &dying.thing );
		xfer->xferCoord3D( &dying.pos );
		xfer->xferReal( &dying.angle );
		xfer->xferInt( &dying.scrap );
		xfer->xferInt( &dying.origins );
		xfer->xferUnsignedInt( &dying.since );
	}

	count = MAX_PLAYER_COUNT;
	xfer->xferUnsignedShort( &count );
	for (Int i = 0; i < count; ++i)
	{
		ScrapAccount none = { 0, 0, 0, 0 };
		ScrapAccount& account = i < MAX_PLAYER_COUNT ? m_accounts[i] : none;
		xfer->xferInt( &account.stock );
		xfer->xferInt( &account.level );
		xfer->xferInt( &account.cost );
		xfer->xferInt( &account.delivered );
	}
}
