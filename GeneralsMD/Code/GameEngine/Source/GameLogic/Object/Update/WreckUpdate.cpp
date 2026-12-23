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

// FILE: WreckUpdate.cpp //////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: wrecks, the truck that hauls them, the worker that welds them and the press
// of the Scrap Baron (GLA).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/DrawModule.h"
#include "Common/GameUtility.h"
#include "Common/ModelState.h"
#include "Common/Money.h"
#include "Common/Player.h"
#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameClient/Color.h"
#include "GameClient/Drawable.h"
#include "GameClient/FXList.h"
#include "GameClient/GameText.h"
#include "GameClient/InGameUI.h"
#include "GameClient/Shadow.h"
#include "GameLogic/AI.h"
#include "GameLogic/AIPathfind.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/WreckUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/ObjectIter.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Scrapyard.h"

static Real getDistanceSqr( const Coord3D *a, const Coord3D *b )
{
	return sqr( a->x - b->x ) + sqr( a->y - b->y );
}

//-------------------------------------------------------------------------------------------------
/** Only for those who can see it. */
static void showAmount( const Object *obj, const char *label, Int amount )
{
	if (obj->getShroudedStatus( rts::getObservedOrLocalPlayerIndex_Safe() ) > OBJECTSHROUD_PARTIAL_CLEAR)
		return;
	UnicodeString text;
	text.format( TheGameText->fetch( label ), amount );
	Coord3D pos = *obj->getPosition();
	pos.z += 20.0f;
	TheInGameUI->addFloatingText( text, &pos, GameMakeColor( 255, 170, 60, 255 ) );
}

///////////////////////////////////////////////////////////////////////////////////////////////////
// WreckUpdate
///////////////////////////////////////////////////////////////////////////////////////////////////

//-------------------------------------------------------------------------------------------------
WreckUpdateModuleData::WreckUpdateModuleData() :
	m_lifetime(180 * LOGICFRAMES_PER_SECOND),
	m_fadeFrames(2 * LOGICFRAMES_PER_SECOND),
	m_scrap(0)
{
}

//-------------------------------------------------------------------------------------------------
void WreckUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "Lifetime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( WreckUpdateModuleData, m_lifetime ) },
		{ "FadeTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( WreckUpdateModuleData, m_fadeFrames ) },
		{ "Scrap",			INI::parseInt,									nullptr, offsetof( WreckUpdateModuleData, m_scrap ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
WreckUpdate::WreckUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData ),
	m_origins(0),
	m_claimedBy(INVALID_ID),
	m_fading(FALSE),
	m_painted(FALSE),
	m_placed(FALSE)
{
	const WreckUpdateModuleData *data = getWreckUpdateModuleData();
	m_scrap = data->m_scrap;
	m_endFrame = TheGameLogic->getFrame() + data->m_lifetime;
}

//-------------------------------------------------------------------------------------------------
WreckUpdate::~WreckUpdate()
{
}

//-------------------------------------------------------------------------------------------------
WreckUpdate *WreckUpdate::find( const Object *obj )
{
	static const NameKeyType key = NAMEKEY( "WreckUpdate" );
	return obj ? static_cast<WreckUpdate *>(obj->findUpdateModule( key )) : nullptr;
}

//-------------------------------------------------------------------------------------------------
const ThingTemplate *WreckUpdate::getThing() const
{
	return m_thing.isEmpty() ? nullptr : TheThingFactory->findTemplate( m_thing );
}

//-------------------------------------------------------------------------------------------------
Bool WreckUpdate::isFreeFor( ObjectID hauler ) const
{
	if (m_fading)
		return FALSE;
	return m_claimedBy == INVALID_ID || m_claimedBy == hauler || TheGameLogic->findObjectByID( m_claimedBy ) == nullptr;
}

//-------------------------------------------------------------------------------------------------
void WreckUpdate::setWreck( const AsciiString& name, Int scrap, Int origins )
{
	m_thing = name;
	m_scrap = scrap;
	m_origins = origins;

	// It looks like what it was, badly damaged. Its draw module stores the name of the model.
	Object *obj = getObject();
	const ThingTemplate *thing = getThing();
	Drawable *draw = obj->getDrawable();
	if (!thing || !draw)
		return;
	obj->setGeometryInfo( thing->getTemplateGeometryInfo() );

	AsciiString model;
	const ModuleInfo& info = thing->getDrawModuleInfo();
	for (Int i = 0; i < info.getCount() && model.isEmpty(); ++i)
	{
		if (info.getNthData( i ))
			model = info.getNthData( i )->getWreckModelName();
	}
	for (DrawModule **dm = draw->getDrawModules(); *dm && model.isNotEmpty(); ++dm)
	{
		DebrisDrawInterface *debris = (*dm)->getDebrisDrawInterface();
		if (debris)
			debris->setModelName( model, 0, SHADOW_VOLUME );
	}
	draw->setInstanceScale( thing->getAssetScale() );
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime WreckUpdate::update()
{
	Object *obj = getObject();
	Drawable *draw = obj->getDrawable();
	if (draw && !m_painted)
	{
		static const RGBColor Rust = { -0.42f, -0.50f, -0.56f };
		draw->colorTint( &Rust );
		m_painted = TRUE;
	}

	// The big pieces of the scrap rain are in the way.
	if (!m_placed && obj->isKindOf( KINDOF_STRUCTURE ))
		TheAI->pathfinder()->addObjectToPathfindMap( obj );
	m_placed = TRUE;

	const UnsignedInt now = TheGameLogic->getFrame();
	if (now < m_endFrame)
		return UPDATE_SLEEP( m_endFrame - now );
	if (!m_fading)
	{
		m_fading = TRUE;
		m_endFrame = now + max( getWreckUpdateModuleData()->m_fadeFrames, 1u );
		if (draw)
			draw->fadeOut( getWreckUpdateModuleData()->m_fadeFrames );
		return UPDATE_SLEEP( m_endFrame - now );
	}
	TheGameLogic->destroyObject( obj );
	return UPDATE_SLEEP_FOREVER;
}

// ------------------------------------------------------------------------------------------------
void WreckUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
	xfer->xferInt( &m_scrap );
	xfer->xferObjectID( &m_claimedBy );
	xfer->xferUnsignedInt( &m_endFrame );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void WreckUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UpdateModule::xfer( xfer );
	xfer->xferAsciiString( &m_thing );
	xfer->xferInt( &m_scrap );
	xfer->xferInt( &m_origins );
	xfer->xferObjectID( &m_claimedBy );
	xfer->xferUnsignedInt( &m_endFrame );
	xfer->xferBool( &m_fading );
}

// ------------------------------------------------------------------------------------------------
void WreckUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}

///////////////////////////////////////////////////////////////////////////////////////////////////
// WreckHaulerUpdate
///////////////////////////////////////////////////////////////////////////////////////////////////

static const UnsignedInt HaulerDelay = 5;				///< frames between two looks around
static const UnsignedInt HaulerIdleDelay = 30;
static const Int HaulerMaxTries = 4;

//-------------------------------------------------------------------------------------------------
WreckHaulerUpdateModuleData::WreckHaulerUpdateModuleData() :
	m_capacity(1),
	m_searchRange(600.0f),
	m_loadFrames(3 * LOGICFRAMES_PER_SECOND),
	m_unloadFrames(2 * LOGICFRAMES_PER_SECOND),
	m_restFrames(3 * LOGICFRAMES_PER_SECOND)
{
}

//-------------------------------------------------------------------------------------------------
void WreckHaulerUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "Capacity",			INI::parseInt,									nullptr, offsetof( WreckHaulerUpdateModuleData, m_capacity ) },
		{ "SearchRange",	INI::parseReal,									nullptr, offsetof( WreckHaulerUpdateModuleData, m_searchRange ) },
		{ "LoadTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( WreckHaulerUpdateModuleData, m_loadFrames ) },
		{ "UnloadTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( WreckHaulerUpdateModuleData, m_unloadFrames ) },
		{ "RestTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( WreckHaulerUpdateModuleData, m_restFrames ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
WreckHaulerUpdate::WreckHaulerUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData ),
	m_task(TASK_SEEK),
	m_target(INVALID_ID),
	m_unreachable(INVALID_ID),
	m_cargo(0),
	m_origins(0),
	m_wrecks(0),
	m_nextFrame(0),
	m_tries(0)
{
}

//-------------------------------------------------------------------------------------------------
WreckHaulerUpdate::~WreckHaulerUpdate()
{
}

//-------------------------------------------------------------------------------------------------
void WreckHaulerUpdate::setTask( HaulerTask task, UnsignedInt frames )
{
	m_task = task;
	m_tries = 0;
	m_nextFrame = TheGameLogic->getFrame() + frames;
	if (task == TASK_LOAD || task == TASK_UNLOAD)
		getObject()->setModelConditionState( MODELCONDITION_DOCKING );
	else
		getObject()->clearModelConditionState( MODELCONDITION_DOCKING );
}

//-------------------------------------------------------------------------------------------------
void WreckHaulerUpdate::letGo()
{
	WreckUpdate *wreck = WreckUpdate::find( TheGameLogic->findObjectByID( m_target ) );
	if (wreck && wreck->isFreeFor( getObject()->getID() ))
		wreck->claim( INVALID_ID );
	m_target = INVALID_ID;
}

//-------------------------------------------------------------------------------------------------
Bool WreckHaulerUpdate::driveTo( const Coord3D *pos, Real reach )
{
	Object *obj = getObject();
	AIUpdateInterface *ai = obj->getAI();
	if (getDistanceSqr( obj->getPosition(), pos ) <= sqr( reach ))
	{
		ai->aiIdle( CMD_FROM_AI );
		return TRUE;
	}
	if (ai->isIdle())
	{
		++m_tries;
		ai->aiMoveToPosition( pos, CMD_FROM_AI );
	}
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
Object *WreckHaulerUpdate::findWreck() const
{
	const Object *obj = getObject();
	const Int player = obj->getControllingPlayer()->getPlayerIndex();
	Object *best = nullptr;
	Real bestDistance = 0.0f;
	SimpleObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( obj->getPosition(), getWreckHaulerUpdateModuleData()->m_searchRange, FROM_CENTER_2D );
	MemoryPoolObjectHolder hold( iter );
	for (Object *other = iter->first(); other; other = iter->next())
	{
		const WreckUpdate *wreck = other->getID() != m_unreachable && !other->isDestroyed() ? WreckUpdate::find( other ) : nullptr;
		if (!wreck || !wreck->isFreeFor( obj->getID() ))
			continue;
		if (ThePartitionManager->getShroudStatusForPlayer( player, other->getPosition() ) == CELLSHROUD_SHROUDED)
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
struct NextYard
{
	const Object *from;
	Object *best;
	Real distance;
};

static void lookAtYard( Object *obj, void *userData )
{
	NextYard *next = static_cast<NextYard *>(userData);
	if (obj->isEffectivelyDead() || obj->testStatus( OBJECT_STATUS_UNDER_CONSTRUCTION ) || obj->testStatus( OBJECT_STATUS_SOLD ) || !ScrapYardUpdate::find( obj ))
		return;
	const Real distance = getDistanceSqr( next->from->getPosition(), obj->getPosition() );
	if (!next->best || distance < next->distance || (distance == next->distance && obj->getID() < next->best->getID()))
	{
		next->best = obj;
		next->distance = distance;
	}
}

Object *WreckHaulerUpdate::findYard() const
{
	NextYard next = { getObject(), nullptr, 0.0f };
	getObject()->getControllingPlayer()->iterateObjects( lookAtYard, &next );
	return next.best;
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime WreckHaulerUpdate::update()
{
	const WreckHaulerUpdateModuleData *data = getWreckHaulerUpdateModuleData();
	Object *obj = getObject();
	AIUpdateInterface *ai = obj->getAI();
	const UnsignedInt now = TheGameLogic->getFrame();
	if (!ai || obj->isEffectivelyDead() || !obj->getControllingPlayer() || obj->isNeutralControlled())
		return UPDATE_SLEEP( HaulerIdleDelay );

	// The player always comes first.
	if (!ai->isIdle() && ai->getLastCommandSource() != CMD_FROM_AI)
	{
		letGo();
		setTask( TASK_SEEK, data->m_restFrames );
		m_unreachable = INVALID_ID;
		return UPDATE_SLEEP( HaulerDelay );
	}

	switch (m_task)
	{
		case TASK_SEEK:
		{
			if (now < m_nextFrame)
				return UPDATE_SLEEP( m_nextFrame - now );
			if (m_wrecks < data->m_capacity)
			{
				Object *wreck = findWreck();
				if (wreck)
				{
					m_target = wreck->getID();
					WreckUpdate::find( wreck )->claim( obj->getID() );
					setTask( TASK_TO_WRECK );
					return UPDATE_SLEEP_NONE;
				}
			}
			m_unreachable = INVALID_ID;
			if (m_wrecks > 0)
			{
				setTask( TASK_TO_YARD );
				return UPDATE_SLEEP_NONE;
			}
			return UPDATE_SLEEP( HaulerIdleDelay );
		}

		case TASK_TO_WRECK:
		{
			const Object *target = TheGameLogic->findObjectByID( m_target );
			const WreckUpdate *wreck = WreckUpdate::find( target );
			if (!wreck || !wreck->isFreeFor( obj->getID() ) || m_tries > HaulerMaxTries)
			{
				const ObjectID given = wreck ? m_target : INVALID_ID;
				letGo();
				m_unreachable = given;
				setTask( TASK_SEEK );
				return UPDATE_SLEEP_NONE;
			}
			const Real reach = obj->getGeometryInfo().getBoundingCircleRadius() + target->getGeometryInfo().getBoundingCircleRadius() + 5.0f;
			if (driveTo( target->getPosition(), reach ))
				setTask( TASK_LOAD, data->m_loadFrames );
			return UPDATE_SLEEP( HaulerDelay );
		}

		case TASK_LOAD:
		{
			if (now < m_nextFrame)
				return UPDATE_SLEEP( m_nextFrame - now );
			Object *target = TheGameLogic->findObjectByID( m_target );
			const WreckUpdate *wreck = WreckUpdate::find( target );
			if (wreck && wreck->isFreeFor( obj->getID() ))
			{
				m_cargo += wreck->getScrap();
				m_origins |= wreck->getOrigins();
				++m_wrecks;
				obj->setModelConditionState( MODELCONDITION_CARRYING );
				TheGameLogic->destroyObject( target );
			}
			m_target = INVALID_ID;
			setTask( TASK_SEEK );
			return UPDATE_SLEEP_NONE;
		}

		case TASK_TO_YARD:
		{
			const Object *yard = findYard();
			if (!yard)
				return UPDATE_SLEEP( HaulerIdleDelay );
			// the entrance is at the front
			const Real radius = yard->getGeometryInfo().getMajorRadius();
			Coord3D pos = *yard->getPosition();
			pos.x += Cos( yard->getOrientation() ) * (radius + 15.0f);
			pos.y += Sin( yard->getOrientation() ) * (radius + 15.0f);
			if (driveTo( &pos, 25.0f ) || (m_tries > HaulerMaxTries && getDistanceSqr( obj->getPosition(), yard->getPosition() ) < sqr( radius * 2.0f + 40.0f )))
				setTask( TASK_UNLOAD, data->m_unloadFrames );
			return UPDATE_SLEEP( HaulerDelay );
		}

		case TASK_UNLOAD:
		{
			if (now < m_nextFrame)
				return UPDATE_SLEEP( m_nextFrame - now );
			ScrapYardUpdate *yard = ScrapYardUpdate::find( findYard() );
			if (yard)
			{
				yard->deliver( m_cargo, m_origins );
				m_cargo = 0;
				m_origins = 0;
				m_wrecks = 0;
				obj->clearModelConditionState( MODELCONDITION_CARRYING );
			}
			setTask( TASK_SEEK );
			return UPDATE_SLEEP_NONE;
		}
	}
	return UPDATE_SLEEP( HaulerIdleDelay );
}

// ------------------------------------------------------------------------------------------------
void WreckHaulerUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
	xfer->xferInt( &m_task );
	xfer->xferObjectID( &m_target );
	xfer->xferInt( &m_cargo );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void WreckHaulerUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UpdateModule::xfer( xfer );
	xfer->xferInt( &m_task );
	xfer->xferObjectID( &m_target );
	xfer->xferObjectID( &m_unreachable );
	xfer->xferInt( &m_cargo );
	xfer->xferInt( &m_origins );
	xfer->xferInt( &m_wrecks );
	xfer->xferUnsignedInt( &m_nextFrame );
	xfer->xferInt( &m_tries );
}

// ------------------------------------------------------------------------------------------------
void WreckHaulerUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}

///////////////////////////////////////////////////////////////////////////////////////////////////
// WreckWelderUpdate
///////////////////////////////////////////////////////////////////////////////////////////////////

static const UnsignedInt WelderDelay = 5;

//-------------------------------------------------------------------------------------------------
WreckWelderUpdateModuleData::WreckWelderUpdateModuleData() :
	m_weldFrames(10 * LOGICFRAMES_PER_SECOND),
	m_health(0.5f),
	m_price(0.3f),
	m_fasterScience(SCIENCE_INVALID),
	m_weldFX(nullptr),
	m_doneFX(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
void WreckWelderUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "WeldTime",				INI::parseDurationUnsignedInt,	nullptr, offsetof( WreckWelderUpdateModuleData, m_weldFrames ) },
		{ "HealthPercent",	INI::parsePercentToReal,				nullptr, offsetof( WreckWelderUpdateModuleData, m_health ) },
		{ "PricePercent",		INI::parsePercentToReal,				nullptr, offsetof( WreckWelderUpdateModuleData, m_price ) },
		{ "FasterScience",	INI::parseScience,							nullptr, offsetof( WreckWelderUpdateModuleData, m_fasterScience ) },
		{ "WeldFX",					INI::parseFXList,								nullptr, offsetof( WreckWelderUpdateModuleData, m_weldFX ) },
		{ "DoneFX",					INI::parseFXList,								nullptr, offsetof( WreckWelderUpdateModuleData, m_doneFX ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
WreckWelderUpdate::WreckWelderUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData ),
	m_wreck(INVALID_ID),
	m_welding(FALSE),
	m_doneFrame(0)
{
}

//-------------------------------------------------------------------------------------------------
WreckWelderUpdate::~WreckWelderUpdate()
{
}

//-------------------------------------------------------------------------------------------------
WreckWelderUpdate *WreckWelderUpdate::find( const Object *obj )
{
	static const NameKeyType key = NAMEKEY( "WreckWelderUpdate" );
	return obj ? static_cast<WreckWelderUpdate *>(obj->findUpdateModule( key )) : nullptr;
}

//-------------------------------------------------------------------------------------------------
Object *WreckWelderUpdate::findWreckNear( const Coord3D *pos, Real radius, const Player *player )
{
	Object *best = nullptr;
	Real bestDistance = 0.0f;
	SimpleObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( pos, radius, FROM_CENTER_2D );
	MemoryPoolObjectHolder hold( iter );
	for (Object *other = iter->first(); other; other = iter->next())
	{
		if (!TheScrapyards->canRevive( other, player ))
			continue;
		const Real distance = getDistanceSqr( pos, other->getPosition() );
		if (!best || distance < bestDistance || (distance == bestDistance && other->getID() < best->getID()))
		{
			best = other;
			bestDistance = distance;
		}
	}
	return best;
}

//-------------------------------------------------------------------------------------------------
void WreckWelderUpdate::weld( Object *wreck )
{
	stop();
	if (!wreck || !getObject()->getAI())
		return;
	m_wreck = wreck->getID();
	WreckUpdate::find( wreck )->claim( getObject()->getID() );	// no truck takes it away now
	getObject()->getAI()->aiMoveToPosition( wreck->getPosition(), CMD_FROM_AI );
	setWakeFrame( getObject(), UPDATE_SLEEP_NONE );
}

//-------------------------------------------------------------------------------------------------
void WreckWelderUpdate::stop()
{
	WreckUpdate *wreck = WreckUpdate::find( TheGameLogic->findObjectByID( m_wreck ) );
	if (wreck && wreck->isFreeFor( getObject()->getID() ))
		wreck->claim( INVALID_ID );
	if (m_welding)
		getObject()->clearModelConditionState( MODELCONDITION_ACTIVELY_CONSTRUCTING );
	m_wreck = INVALID_ID;
	m_welding = FALSE;
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime WreckWelderUpdate::update()
{
	if (m_wreck == INVALID_ID)
		return UPDATE_SLEEP_FOREVER;		// weld wakes it

	const WreckWelderUpdateModuleData *data = getWreckWelderUpdateModuleData();
	Object *obj = getObject();
	AIUpdateInterface *ai = obj->getAI();
	Player *player = obj->getControllingPlayer();
	Object *wreck = TheGameLogic->findObjectByID( m_wreck );
	const UnsignedInt now = TheGameLogic->getFrame();
	if (obj->isEffectivelyDead() || !ai || !player || !TheScrapyards->canRevive( wreck, player )
		|| (!ai->isIdle() && ai->getLastCommandSource() != CMD_FROM_AI))
	{
		stop();
		return UPDATE_SLEEP_FOREVER;
	}

	if (!m_welding)
	{
		const Real reach = obj->getGeometryInfo().getBoundingCircleRadius() + wreck->getGeometryInfo().getBoundingCircleRadius() + 6.0f;
		if (getDistanceSqr( obj->getPosition(), wreck->getPosition() ) > sqr( reach ))
		{
			if (!ai->isIdle())
				return UPDATE_SLEEP( WelderDelay );
			stop();												// no way to it
			return UPDATE_SLEEP_FOREVER;
		}
		ai->aiIdle( CMD_FROM_AI );

		const Int price = REAL_TO_INT_FLOOR( WreckUpdate::find( wreck )->getThing()->calcCostToBuild( player ) * data->m_price );
		if (player->getMoney()->countMoney() < (UnsignedInt)price)
		{
			if (obj->isLocallyControlled())
				TheInGameUI->message( "GUI:NotEnoughMoneyToBuild" );
			stop();
			return UPDATE_SLEEP_FOREVER;
		}
		player->getMoney()->withdraw( price );
		m_welding = TRUE;
		const Bool faster = data->m_fasterScience != SCIENCE_INVALID && player->hasScience( data->m_fasterScience );
		m_doneFrame = now + (faster ? data->m_weldFrames / 2 : data->m_weldFrames);
		obj->setModelConditionState( MODELCONDITION_ACTIVELY_CONSTRUCTING );
		obj->setOrientation( WWMath::Atan2( wreck->getPosition()->y - obj->getPosition()->y, wreck->getPosition()->x - obj->getPosition()->x ) );
	}

	if (now < m_doneFrame)
	{
		FXList::doFXObj( data->m_weldFX, wreck );
		return UPDATE_SLEEP( min( m_doneFrame - now, WelderDelay * 2 ) );
	}
	Object *vehicle = TheScrapyards->revive( wreck, player, data->m_health );
	if (vehicle)
		FXList::doFXObj( data->m_doneFX, vehicle );
	stop();
	return UPDATE_SLEEP_FOREVER;
}

// ------------------------------------------------------------------------------------------------
void WreckWelderUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
	xfer->xferObjectID( &m_wreck );
	xfer->xferUnsignedInt( &m_doneFrame );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void WreckWelderUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UpdateModule::xfer( xfer );
	xfer->xferObjectID( &m_wreck );
	xfer->xferBool( &m_welding );
	xfer->xferUnsignedInt( &m_doneFrame );
}

// ------------------------------------------------------------------------------------------------
void WreckWelderUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}

///////////////////////////////////////////////////////////////////////////////////////////////////
// ScrapYardUpdate
///////////////////////////////////////////////////////////////////////////////////////////////////

static const Int MaxHeaps = 4;

//-------------------------------------------------------------------------------------------------
ScrapYardUpdateModuleData::ScrapYardUpdateModuleData() :
	m_americanLoot(SCIENCE_INVALID),
	m_chineseLoot(SCIENCE_INVALID),
	m_glaLoot(SCIENCE_INVALID),
	m_scrapPerHeap(100),
	m_pressFrames(2 * LOGICFRAMES_PER_SECOND),
	m_deliverFX(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
void ScrapYardUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "AmericanLoot",	INI::parseScience,							nullptr, offsetof( ScrapYardUpdateModuleData, m_americanLoot ) },
		{ "ChineseLoot",	INI::parseScience,							nullptr, offsetof( ScrapYardUpdateModuleData, m_chineseLoot ) },
		{ "GLALoot",			INI::parseScience,							nullptr, offsetof( ScrapYardUpdateModuleData, m_glaLoot ) },
		{ "ScrapPerHeap",	INI::parseInt,									nullptr, offsetof( ScrapYardUpdateModuleData, m_scrapPerHeap ) },
		{ "PressTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( ScrapYardUpdateModuleData, m_pressFrames ) },
		{ "DeliverFX",		INI::parseFXList,								nullptr, offsetof( ScrapYardUpdateModuleData, m_deliverFX ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
ScrapYardUpdate::ScrapYardUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData ),
	m_pressEndFrame(0),
	m_shownHeaps(-1)
{
}

//-------------------------------------------------------------------------------------------------
ScrapYardUpdate::~ScrapYardUpdate()
{
}

//-------------------------------------------------------------------------------------------------
ScrapYardUpdate *ScrapYardUpdate::find( const Object *obj )
{
	static const NameKeyType key = NAMEKEY( "ScrapYardUpdate" );
	return obj ? static_cast<ScrapYardUpdate *>(obj->findUpdateModule( key )) : nullptr;
}

//-------------------------------------------------------------------------------------------------
void ScrapYardUpdate::deliver( Int scrap, Int origins )
{
	const ScrapYardUpdateModuleData *data = getScrapYardUpdateModuleData();
	Object *obj = getObject();
	Player *player = obj->getControllingPlayer();
	if (!player)
		return;
	TheScrapyards->deliver( player, scrap, origins );

	const struct { Int origin; ScienceType science; } loots[] =
	{
		{ SCRAP_FROM_AMERICA, data->m_americanLoot }, { SCRAP_FROM_CHINA, data->m_chineseLoot }, { SCRAP_FROM_GLA, data->m_glaLoot },
	};
	for (const auto& loot : loots)
	{
		if ((origins & loot.origin) && loot.science != SCIENCE_INVALID && !player->hasScience( loot.science ))
			player->grantScience( loot.science );
	}

	showAmount( obj, "GUI:JudgementSchrottDazu", scrap );
	FXList::doFXObj( data->m_deliverFX, obj );
	m_pressEndFrame = TheGameLogic->getFrame() + data->m_pressFrames;
	obj->setModelConditionState( MODELCONDITION_FIRING_A );
	setWakeFrame( obj, UPDATE_SLEEP_NONE );
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime ScrapYardUpdate::update()
{
	Object *obj = getObject();
	const Player *player = obj->getControllingPlayer();
	if (m_pressEndFrame != 0 && TheGameLogic->getFrame() >= m_pressEndFrame)
	{
		m_pressEndFrame = 0;
		obj->clearModelConditionState( MODELCONDITION_FIRING_A );
	}

	// One sees how much there is. Drawing only.
	Drawable *draw = obj->getDrawable();
	if (draw && player)
	{
		const Int stock = TheScrapyards->getAccount( player ).stock;
		const Int perHeap = max( getScrapYardUpdateModuleData()->m_scrapPerHeap, 1 );
		const Int heaps = min( (stock + perHeap - 1) / perHeap, MaxHeaps );
		if (heaps != m_shownHeaps)
		{
			for (Int i = 0; i < MaxHeaps; ++i)
			{
				AsciiString name;
				name.format( "HAUFEN%02d", i + 1 );
				draw->showSubObject( name, i == heaps - 1 );		// each is a whole heap
			}
			draw->updateSubObjects();
			m_shownHeaps = heaps;
		}
	}
	return UPDATE_SLEEP( 15 );
}

// ------------------------------------------------------------------------------------------------
void ScrapYardUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
	xfer->xferUnsignedInt( &m_pressEndFrame );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void ScrapYardUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UpdateModule::xfer( xfer );
	xfer->xferUnsignedInt( &m_pressEndFrame );
}

// ------------------------------------------------------------------------------------------------
void ScrapYardUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
