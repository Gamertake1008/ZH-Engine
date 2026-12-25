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

// FILE: ScrapSpecialPower.cpp ////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the buttons of the Scrap Baron (GLA).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Money.h"
#include "Common/Player.h"
#include "Common/SpecialPower.h"
#include "Common/Xfer.h"
#include "GameClient/FXList.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/ScrapSpecialPower.h"
#include "GameLogic/Module/ScrapWeaponUpdate.h"
#include "GameLogic/Module/WreckUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/ObjectIter.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Scrapyard.h"

static const char *const ScrapActionNames[] = { "LEVEL", "COLLECT", "REVIVE", "WELD", "SLING", "DISMANTLE", "BUY", "SELL", nullptr };
static_assert(ARRAY_SIZE(ScrapActionNames) == SCRAP_ACTION_COUNT + 1, "Incorrect array size");

//-------------------------------------------------------------------------------------------------
ScrapSpecialPowerModuleData::ScrapSpecialPowerModuleData() :
	m_action(SCRAP_LEVEL),
	m_radius(100.0f),
	m_level(0),
	m_cost(0),
	m_money(0),
	m_health(0.5f),
	m_fx(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
/*static*/ void ScrapSpecialPowerModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	SpecialPowerModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "Action",					INI::parseIndexList,			ScrapActionNames,	offsetof( ScrapSpecialPowerModuleData, m_action ) },
		{ "Radius",					INI::parseReal,						nullptr, offsetof( ScrapSpecialPowerModuleData, m_radius ) },
		{ "Level",					INI::parseInt,						nullptr, offsetof( ScrapSpecialPowerModuleData, m_level ) },
		{ "ScrapCost",			INI::parseInt,						nullptr, offsetof( ScrapSpecialPowerModuleData, m_cost ) },
		{ "Money",					INI::parseInt,						nullptr, offsetof( ScrapSpecialPowerModuleData, m_money ) },
		{ "HealthPercent",	INI::parsePercentToReal,	nullptr, offsetof( ScrapSpecialPowerModuleData, m_health ) },
		{ "WreckFX",				INI::parseFXList,					nullptr, offsetof( ScrapSpecialPowerModuleData, m_fx ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
ScrapSpecialPower::ScrapSpecialPower( Thing *thing, const ModuleData *moduleData ) : SpecialPowerModule( thing, moduleData )
{
}

//-------------------------------------------------------------------------------------------------
ScrapSpecialPower::~ScrapSpecialPower()
{
}

//-------------------------------------------------------------------------------------------------
Bool ScrapSpecialPower::isLevelOn() const
{
	const ScrapSpecialPowerModuleData *data = getScrapSpecialPowerModuleData();
	const Player *player = getObject()->getControllingPlayer();
	return data->m_action == SCRAP_LEVEL && player && TheScrapyards->getAccount( player ).level == data->m_level;
}

//-------------------------------------------------------------------------------------------------
Bool ScrapSpecialPower::canTrade() const
{
	const ScrapSpecialPowerModuleData *data = getScrapSpecialPowerModuleData();
	const Player *player = getObject()->getControllingPlayer();
	if (!player)
		return FALSE;
	if (data->m_action == SCRAP_BUY)
		return player->getMoney()->countMoney() >= (UnsignedInt)data->m_money;
	return data->m_action != SCRAP_SELL || TheScrapyards->canPay( player, data->m_cost );
}

//-------------------------------------------------------------------------------------------------
void ScrapSpecialPower::doSpecialPower( UnsignedInt commandOptions )
{
	const ScrapSpecialPowerModuleData *data = getScrapSpecialPowerModuleData();
	const Bool trade = data->m_action == SCRAP_BUY || data->m_action == SCRAP_SELL;
	if ((data->m_action != SCRAP_LEVEL && !trade) || !canDoSpecialPower() || !canTrade())
		return;

	// call the base class action cause we are *EXTENDING* functionality
	SpecialPowerModule::doSpecialPower( commandOptions );
	Player *player = getObject()->getControllingPlayer();
	if (data->m_action == SCRAP_BUY)
	{
		player->getMoney()->withdraw( data->m_money );
		TheScrapyards->refund( player, data->m_cost );
	}
	else if (data->m_action == SCRAP_SELL)
	{
		TheScrapyards->pay( player, data->m_cost );
		player->getMoney()->deposit( data->m_money );
	}
	else
	{
		TheScrapyards->setLevel( player, data->m_level, data->m_cost );
	}
}

//-------------------------------------------------------------------------------------------------
void ScrapSpecialPower::doSpecialPowerAtLocation( const Coord3D *loc, Real angle, UnsignedInt commandOptions )
{
	const ScrapSpecialPowerModuleData *data = getScrapSpecialPowerModuleData();
	if (data->m_action == SCRAP_LEVEL || data->m_action == SCRAP_BUY || data->m_action == SCRAP_SELL || !canDoSpecialPower() || loc == nullptr)
		return;

	if (data->m_action == SCRAP_DISMANTLE)
	{
		ScrapYardUpdate *yard = ScrapYardUpdate::find( getObject() );
		if (yard && yard->orderToPress( loc, data->m_radius ))
			SpecialPowerModule::doSpecialPowerAtLocation( loc, angle, commandOptions );
		return;
	}

	if (data->m_action == SCRAP_WELD)
	{
		// No wreck there: nothing happens, and it is ready at once again.
		WreckWelderUpdate *welder = WreckWelderUpdate::find( getObject() );
		Object *wreck = welder ? welder->findWreckNear( loc, data->m_radius ) : nullptr;
		if (!welder || !wreck)
			return;
		SpecialPowerModule::doSpecialPowerAtLocation( loc, angle, commandOptions );
		welder->weld( wreck );
		return;
	}

	SpecialPowerModule::doSpecialPowerAtLocation( loc, angle, commandOptions );
	if (data->m_action == SCRAP_SLING)
	{
		ScrapSlingUpdate *sling = ScrapSlingUpdate::find( getObject() );
		if (sling)
			sling->shoot( loc );
		return;
	}
	forEachWreck( loc );
}

//-------------------------------------------------------------------------------------------------
void ScrapSpecialPower::forEachWreck( const Coord3D *loc )
{
	const ScrapSpecialPowerModuleData *data = getScrapSpecialPowerModuleData();
	Player *player = getObject()->getControllingPlayer();

	// First all of them: reviving puts new objects into the partition.
	std::vector<Object *> wrecks;
	{
		SimpleObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( loc, data->m_radius, FROM_CENTER_2D );
		MemoryPoolObjectHolder hold( iter );
		for (Object *other = iter->first(); other; other = iter->next())
		{
			const WreckUpdate *wreck = other->isDestroyed() ? nullptr : WreckUpdate::find( other );
			if (wreck && !wreck->isMountain())
				wrecks.push_back( other );
		}
	}
	std::sort( wrecks.begin(), wrecks.end(), []( const Object *a, const Object *b ) { return a->getID() < b->getID(); } );

	for (Object *obj : wrecks)
	{
		if (data->m_action == SCRAP_REVIVE)
		{
			Object *vehicle = TheScrapyards->revive( obj, player, data->m_health );
			if (vehicle)
				FXList::doFXObj( data->m_fx, vehicle );
			continue;
		}
		const WreckUpdate *wreck = WreckUpdate::find( obj );
		FXList::doFXObj( data->m_fx, obj );
		// Through a press if there is one: it learns the weapons of the enemies, too.
		ScrapYardUpdate *yard = ScrapYardUpdate::find( getObject() );
		if (yard)
			yard->deliver( wreck->getScrap(), wreck->getOrigins() );
		else
			TheScrapyards->deliver( player, wreck->getScrap(), wreck->getOrigins() );
		TheGameLogic->destroyObject( obj );
	}
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void ScrapSpecialPower::crc( Xfer *xfer )
{
	SpecialPowerModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void ScrapSpecialPower::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	SpecialPowerModule::xfer( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void ScrapSpecialPower::loadPostProcess()
{
	SpecialPowerModule::loadPostProcess();
}
