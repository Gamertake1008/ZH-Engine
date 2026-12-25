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

// FILE: PowerIncomeUpdate.cpp ////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the server farm turns spare power into money (General Mercer).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Energy.h"
#include "Common/GameUtility.h"
#include "Common/Money.h"
#include "Common/Player.h"
#include "Common/ScoreKeeper.h"
#include "Common/Xfer.h"
#include "GameClient/Color.h"
#include "GameClient/GameText.h"
#include "GameClient/InGameUI.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/PowerIncomeUpdate.h"
#include "GameLogic/Object.h"

//-------------------------------------------------------------------------------------------------
PowerIncomeUpdateModuleData::PowerIncomeUpdateModuleData() :
	m_interval(0),
	m_maxPower(0),
	m_moneyPerPower(0.0f)
{
}

//-------------------------------------------------------------------------------------------------
void PowerIncomeUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "PayInterval",			INI::parseDurationUnsignedInt,	nullptr, offsetof( PowerIncomeUpdateModuleData, m_interval ) },
		{ "MaxPower",					INI::parseInt,									nullptr, offsetof( PowerIncomeUpdateModuleData, m_maxPower ) },
		{ "MoneyPerPower",		INI::parseReal,									nullptr, offsetof( PowerIncomeUpdateModuleData, m_moneyPerPower ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
PowerIncomeUpdate::PowerIncomeUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData ),
	m_payFrame(0)
{
}

//-------------------------------------------------------------------------------------------------
PowerIncomeUpdate::~PowerIncomeUpdate()
{
}

//-------------------------------------------------------------------------------------------------
/** The new owner does not get the money the old one has waited for. */
//-------------------------------------------------------------------------------------------------
void PowerIncomeUpdate::onCapture( Player *oldOwner, Player *newOwner )
{
	m_payFrame = 0;
	setWakeFrame( getObject(), UPDATE_SLEEP_NONE );
}

//-------------------------------------------------------------------------------------------------
Bool PowerIncomeUpdate::isWorking() const
{
	const Object *obj = getObject();
	return !obj->isEffectivelyDead()
		&& !obj->testStatus( OBJECT_STATUS_UNDER_CONSTRUCTION )
		&& !obj->testStatus( OBJECT_STATUS_SOLD )
		&& !obj->isDisabled()
		&& !obj->isNeutralControlled();
}

//-------------------------------------------------------------------------------------------------
struct OlderFarms
{
	ObjectID before;
	NameKeyType module;
	Int power;
};

//-------------------------------------------------------------------------------------------------
void PowerIncomeUpdate::addPowerOfOlderFarms( Object *obj, void *userData )
{
	OlderFarms *farms = static_cast<OlderFarms *>(userData);
	if (obj->getID() >= farms->before)
		return;

	const PowerIncomeUpdate *farm = static_cast<const PowerIncomeUpdate *>(obj->findUpdateModule( farms->module ));
	if (farm && farm->isWorking())
		farms->power += farm->getPowerIncomeUpdateModuleData()->m_maxPower;
}

//-------------------------------------------------------------------------------------------------
Int PowerIncomeUpdate::getUsedPower() const
{
	const Player *player = getObject()->getControllingPlayer();
	if (!player || !isWorking())
		return 0;

	const Energy *energy = player->getEnergy();
	Int spare = energy->getProduction() - energy->getConsumption();
	if (spare <= 0)
		return 0;

	// The older farms take theirs first.
	OlderFarms farms = { getObject()->getID(), getModuleNameKey(), 0 };
	player->iterateObjects( addPowerOfOlderFarms, &farms );
	spare -= farms.power;
	return clamp( 0, spare, getPowerIncomeUpdateModuleData()->m_maxPower );
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime PowerIncomeUpdate::startInterval()
{
	const UnsignedInt interval = max( getPowerIncomeUpdateModuleData()->m_interval, 1u );
	m_payFrame = TheGameLogic->getFrame() + interval;
	return UPDATE_SLEEP( interval );
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime PowerIncomeUpdate::update()
{
	const UnsignedInt now = TheGameLogic->getFrame();

	// While it is disabled it is not updated: whoever comes back too late starts over.
	if (!isWorking() || m_payFrame == 0 || now > m_payFrame)
		return startInterval();
	if (now < m_payFrame)
		return UPDATE_SLEEP( m_payFrame - now );

	Player *player = getObject()->getControllingPlayer();
	const Int money = REAL_TO_INT_FLOOR( getUsedPower() * getPowerIncomeUpdateModuleData()->m_moneyPerPower
		* (1.0f + (player ? player->getResearchBonus( RESEARCH_POWER_INCOME ) : 0.0f)) );
	if (money > 0)
	{
		Object *obj = getObject();
		player->getMoney()->deposit( money );
		player->getScoreKeeper()->addMoneyEarned( money );

		// Only for those who can see the farm.
		if (obj->getShroudedStatus( rts::getObservedOrLocalPlayerIndex_Safe() ) <= OBJECTSHROUD_PARTIAL_CLEAR)
		{
			UnicodeString text;
			text.format( TheGameText->fetch( "GUI:AddCash" ), money );
			Coord3D pos = *obj->getPosition();
			pos.z += 10.0f;
			TheInGameUI->addFloatingText( text, &pos, player->getPlayerColor() | GameMakeColor( 0, 0, 0, 230 ) );
		}
	}
	return startInterval();
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void PowerIncomeUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
	xfer->xferUnsignedInt( &m_payFrame );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void PowerIncomeUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UpdateModule::xfer( xfer );
	xfer->xferUnsignedInt( &m_payFrame );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void PowerIncomeUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
