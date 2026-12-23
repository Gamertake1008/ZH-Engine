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

// FILE: ShieldDomeUpdate.cpp /////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: a building that keeps an open dome over the base (General Mercer, DomeManager).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Energy.h"
#include "Common/NameKeyGenerator.h"
#include "Common/Player.h"
#include "Common/Science.h"
#include "Common/Xfer.h"
#include "GameLogic/Dome.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/ShieldDomeUpdate.h"
#include "GameLogic/Object.h"

//-------------------------------------------------------------------------------------------------
ShieldDomeUpdateModuleData::ShieldDomeUpdateModuleData() :
	m_radius(150.0f),
	m_strength(1000.0f),
	m_rechargeDelay(0),
	m_rechargeTime(0),
	m_restartPart(0.3f)
{
}

//-------------------------------------------------------------------------------------------------
void ShieldDomeUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "DomeRadius",				INI::parsePositiveNonZeroReal,	nullptr, offsetof( ShieldDomeUpdateModuleData, m_radius ) },
		{ "DomeStrength",			INI::parsePositiveNonZeroReal,	nullptr, offsetof( ShieldDomeUpdateModuleData, m_strength ) },
		{ "RechargeDelay",		INI::parseDurationUnsignedInt,	nullptr, offsetof( ShieldDomeUpdateModuleData, m_rechargeDelay ) },
		{ "RechargeTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( ShieldDomeUpdateModuleData, m_rechargeTime ) },
		{ "RestartAt",				INI::parsePercentToReal,				nullptr, offsetof( ShieldDomeUpdateModuleData, m_restartPart ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
ShieldDomeUpdate::ShieldDomeUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData ),
	m_dome(0),
	m_strength(0.0f),
	m_chargeFrame(0)
{
}

//-------------------------------------------------------------------------------------------------
ShieldDomeUpdate::~ShieldDomeUpdate()
{
}

//-------------------------------------------------------------------------------------------------
/** The new owner has to charge it himself. */
//-------------------------------------------------------------------------------------------------
void ShieldDomeUpdate::onCapture( Player *oldOwner, Player *newOwner )
{
	if (oldOwner != newOwner)
		switchOff();
}

//-------------------------------------------------------------------------------------------------
/** Like the shields of the units: whatever turns it off leaves it empty. */
//-------------------------------------------------------------------------------------------------
void ShieldDomeUpdate::switchOff()
{
	if (m_dome)
		TheDomes->takeDown( m_dome );
	m_dome = 0;
	m_strength = 0.0f;
	m_chargeFrame = TheGameLogic->getFrame() + getShieldDomeUpdateModuleData()->m_rechargeDelay;
}

//-------------------------------------------------------------------------------------------------
Bool ShieldDomeUpdate::isWorking() const
{
	const Object *obj = getObject();
	const Player *player = obj->getControllingPlayer();
	return player
		&& !obj->isEffectivelyDead()
		&& !obj->testStatus( OBJECT_STATUS_UNDER_CONSTRUCTION )
		&& !obj->testStatus( OBJECT_STATUS_SOLD )
		&& !obj->isDisabled()
		&& !obj->isNeutralControlled()
		// Both: after a sabotage the energy is back a frame before the player notices.
		&& !player->isBrownOut()
		&& player->getEnergy()->hasSufficientPower();
}

//-------------------------------------------------------------------------------------------------
Real ShieldDomeUpdate::getMaxStrength() const
{
	const Object *obj = getObject();
	const Player *player = obj->getControllingPlayer();
	const Real bonus = player && player->hasResearchEffects() ? player->getResearchBonus( RESEARCH_SHIELD, obj->getTemplate() ) : 0.0f;
	return getShieldDomeUpdateModuleData()->m_strength * (1.0f + bonus);
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime ShieldDomeUpdate::update()
{
	if (!isWorking())
	{
		switchOff();
		return UPDATE_SLEEP_NONE;
	}

	const ShieldDomeUpdateModuleData *data = getShieldDomeUpdateModuleData();
	const Object *obj = getObject();
	const Player *player = obj->getControllingPlayer();
	const UnsignedInt now = TheGameLogic->getFrame();

	// What has the enemy left of it?
	Dome *dome = nullptr;
	if (m_dome)
	{
		dome = TheDomes->findStanding( m_dome );
		if (dome)
		{
			m_strength = dome->strength;
			if (dome->hitFrame)
				m_chargeFrame = max( m_chargeFrame, dome->hitFrame + data->m_rechargeDelay );
		}
		else
			switchOff();	// it has burst
	}

	const Real maxStrength = getMaxStrength();
	if (now >= m_chargeFrame)
	{
		const Real bonus = player->hasResearchEffects() ? player->getResearchBonus( RESEARCH_SHIELD_RECHARGE, obj->getTemplate() ) : 0.0f;
		m_strength += data->m_rechargeTime ? maxStrength / (Real)data->m_rechargeTime * (1.0f + bonus) : maxStrength;
	}
	m_strength = min( m_strength, maxStrength );

	if (dome)
	{
		dome->strength = m_strength;
		dome->maxStrength = maxStrength;
	}
	else if (m_strength > 0.0f && m_strength >= maxStrength * data->m_restartPart)
		m_dome = TheDomes->createOpen( obj, data->m_radius, m_strength, maxStrength );

	return UPDATE_SLEEP_NONE;
}

//-------------------------------------------------------------------------------------------------
/*static*/ void ShieldDomeUpdate::getStrengthOf( const Object *obj, Real& strength, Real& maxStrength )
{
	if (!obj || !obj->isKindOf( KINDOF_STRUCTURE ))
		return;
	static const NameKeyType key_ShieldDomeUpdate = NAMEKEY( "ShieldDomeUpdate" );
	const ShieldDomeUpdate *update = static_cast<const ShieldDomeUpdate *>(obj->findUpdateModule( key_ShieldDomeUpdate ));
	if (!update)
		return;
	strength = update->m_strength;
	maxStrength = update->getMaxStrength();
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void ShieldDomeUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
	xfer->xferUnsignedInt( &m_dome );
	xfer->xferReal( &m_strength );
	xfer->xferUnsignedInt( &m_chargeFrame );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void ShieldDomeUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UpdateModule::xfer( xfer );

	xfer->xferUnsignedInt( &m_dome );
	xfer->xferReal( &m_strength );
	xfer->xferUnsignedInt( &m_chargeFrame );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void ShieldDomeUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
