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


// FILE: DomeSpecialPower.cpp /////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: calls a dome of energy to a place (General Mercer: Aegis dome, DomeManager).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Player.h"
#include "Common/SpecialPower.h"
#include "Common/Xfer.h"
#include "GameLogic/Dome.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/DomeSpecialPower.h"
#include "GameLogic/Object.h"

//-------------------------------------------------------------------------------------------------
DomeSpecialPowerModuleData::DomeSpecialPowerModuleData() :
	m_domeRadius(150.0f),
	m_domeFrames(45 * LOGICFRAMES_PER_SECOND),
	m_enemyCommandCenterGap(100.0f)
{
}

//-------------------------------------------------------------------------------------------------
/*static*/ void DomeSpecialPowerModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	SpecialPowerModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "DomeRadius",								INI::parsePositiveNonZeroReal,		nullptr, offsetof( DomeSpecialPowerModuleData, m_domeRadius ) },
		{ "DomeDuration",							INI::parseDurationUnsignedInt,		nullptr, offsetof( DomeSpecialPowerModuleData, m_domeFrames ) },
		{ "EnemyCommandCenterGap",		INI::parseReal,										nullptr, offsetof( DomeSpecialPowerModuleData, m_enemyCommandCenterGap ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
DomeSpecialPower::DomeSpecialPower( Thing *thing, const ModuleData *moduleData ) : SpecialPowerModule( thing, moduleData )
{
}

//-------------------------------------------------------------------------------------------------
DomeSpecialPower::~DomeSpecialPower()
{
}

//-------------------------------------------------------------------------------------------------
/** Nobody shall lock in a command center: whoever loses his cannot be helped from outside any more. Those of
	* allies and all other buildings do not count. One that the player does not see does: a dome must not end up
	* around it by chance either. */
Bool DomeSpecialPower::isLocationAllowed( const Coord3D *loc ) const
{
	const DomeSpecialPowerModuleData *data = getDomeSpecialPowerModuleData();
	for (const Object *obj = TheGameLogic->getFirstObject(); obj; obj = obj->getNextObject())
	{
		if (!isForbiddenCenter( obj ))
			continue;
		const Real least = data->m_domeRadius + data->m_enemyCommandCenterGap + obj->getGeometryInfo().getBoundingCircleRadius();
		if (sqr( obj->getPosition()->x - loc->x ) + sqr( obj->getPosition()->y - loc->y ) < sqr( least ))
			return FALSE;
	}
	return TRUE;
}

//-------------------------------------------------------------------------------------------------
Bool DomeSpecialPower::isForbiddenCenter( const Object *obj ) const
{
	return obj->isKindOf( KINDOF_COMMANDCENTER ) && !obj->isEffectivelyDead() && !obj->isDestroyed()
		&& getObject()->getControllingPlayer()->getRelationship( obj->getTeam() ) == ENEMIES;
}

//-------------------------------------------------------------------------------------------------
/** The hull must stay outside of these circles. Command centers that the player has never seen are left out,
	* the circle would give them away. */
void DomeSpecialPower::getForbiddenZones( std::vector<ForbiddenZone>& zones ) const
{
	const DomeSpecialPowerModuleData *data = getDomeSpecialPowerModuleData();
	const Int playerIndex = getObject()->getControllingPlayer()->getPlayerIndex();
	for (const Object *obj = TheGameLogic->getFirstObject(); obj; obj = obj->getNextObject())
	{
		if (!isForbiddenCenter( obj ) || obj->getShroudedStatus( playerIndex ) >= OBJECTSHROUD_SHROUDED)
			continue;
		ForbiddenZone zone;
		zone.center = *obj->getPosition();
		zone.radius = data->m_enemyCommandCenterGap + obj->getGeometryInfo().getBoundingCircleRadius();
		zones.push_back( zone );
	}
}

//-------------------------------------------------------------------------------------------------
void DomeSpecialPower::doSpecialPowerAtLocation( const Coord3D *loc, Real angle, UnsignedInt commandOptions )
{
	if (!canDoSpecialPower() || loc == nullptr)
		return;

	// call the base class action cause we are *EXTENDING* functionality
	SpecialPowerModule::doSpecialPowerAtLocation( loc, angle, commandOptions );

	const DomeSpecialPowerModuleData *data = getDomeSpecialPowerModuleData();
	const UnsignedInt longer = REAL_TO_INT( getObject()->getControllingPlayer()->getResearchBonus( RESEARCH_DOME_TIME, getObject()->getTemplate() ) * LOGICFRAMES_PER_SECOND );
	TheDomes->create( getObject()->getControllingPlayer(), loc, data->m_domeRadius, data->m_domeFrames + longer, getObject()->getID() );
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void DomeSpecialPower::crc( Xfer *xfer )
{
	SpecialPowerModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void DomeSpecialPower::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	SpecialPowerModule::xfer( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void DomeSpecialPower::loadPostProcess()
{
	SpecialPowerModule::loadPostProcess();
}
