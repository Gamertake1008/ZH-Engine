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


// FILE: TakeoverSpecialPower.cpp /////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: a field that takes over enemy vehicles (General Mercer: Overlord-Virus, TakeoverManager).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Player.h"
#include "Common/SpecialPower.h"
#include "Common/Xfer.h"
#include "GameLogic/Module/TakeoverSpecialPower.h"
#include "GameLogic/Object.h"
#include "GameLogic/Takeover.h"

//-------------------------------------------------------------------------------------------------
TakeoverSpecialPowerModuleData::TakeoverSpecialPowerModuleData() :
	m_fieldRadius(100.0f),
	m_warningFrames(3 * LOGICFRAMES_PER_SECOND),
	m_takeoverFrames(15 * LOGICFRAMES_PER_SECOND),
	m_maxTargets(3)
{
}

//-------------------------------------------------------------------------------------------------
/*static*/ void TakeoverSpecialPowerModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	SpecialPowerModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "FieldRadius",		INI::parsePositiveNonZeroReal,	nullptr, offsetof( TakeoverSpecialPowerModuleData, m_fieldRadius ) },
		{ "WarningTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( TakeoverSpecialPowerModuleData, m_warningFrames ) },
		{ "TakeoverTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( TakeoverSpecialPowerModuleData, m_takeoverFrames ) },
		{ "MaxTargets",			INI::parseInt,									nullptr, offsetof( TakeoverSpecialPowerModuleData, m_maxTargets ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
TakeoverSpecialPower::TakeoverSpecialPower( Thing *thing, const ModuleData *moduleData ) : SpecialPowerModule( thing, moduleData )
{
}

//-------------------------------------------------------------------------------------------------
TakeoverSpecialPower::~TakeoverSpecialPower()
{
}

//-------------------------------------------------------------------------------------------------
void TakeoverSpecialPower::doSpecialPowerAtLocation( const Coord3D *loc, Real angle, UnsignedInt commandOptions )
{
	if (!canDoSpecialPower() || loc == nullptr)
		return;

	// call the base class action cause we are *EXTENDING* functionality
	SpecialPowerModule::doSpecialPowerAtLocation( loc, angle, commandOptions );

	const TakeoverSpecialPowerModuleData *data = getTakeoverSpecialPowerModuleData();
	const UnsignedInt longer = REAL_TO_INT( getObject()->getControllingPlayer()->getResearchBonus( RESEARCH_TAKEOVER_TIME, getObject()->getTemplate() ) * LOGICFRAMES_PER_SECOND );
	const Int more = REAL_TO_INT( getObject()->getControllingPlayer()->getResearchBonus( RESEARCH_TAKEOVER_TARGETS, getObject()->getTemplate() ) );
	TheTakeovers->addField( getObject()->getControllingPlayer(), loc, data->m_fieldRadius, data->m_warningFrames, data->m_takeoverFrames + longer, data->m_maxTargets + more );
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void TakeoverSpecialPower::crc( Xfer *xfer )
{
	SpecialPowerModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void TakeoverSpecialPower::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	SpecialPowerModule::xfer( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void TakeoverSpecialPower::loadPostProcess()
{
	SpecialPowerModule::loadPostProcess();
}
