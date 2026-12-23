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

// FILE: GridSpecialPower.cpp /////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: abilities of the general Thunder and Lightning (China) that need his power net.
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Player.h"
#include "Common/SpecialPower.h"
#include "Common/Xfer.h"
#include "GameClient/FXList.h"
#include "GameLogic/AI.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/GridSpecialPower.h"
#include "GameLogic/Object.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/PowerGrid.h"

static const char *const GridActionNames[] = { "OVERCHARGE", "LEAP", nullptr };
static_assert(ARRAY_SIZE(GridActionNames) == GRID_ACTION_COUNT + 1, "Incorrect array size");

//-------------------------------------------------------------------------------------------------
GridSpecialPowerModuleData::GridSpecialPowerModuleData() :
	m_action(GRID_OVERCHARGE),
	m_frames(30 * LOGICFRAMES_PER_SECOND),
	m_range(200.0f),
	m_fx(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
/*static*/ void GridSpecialPowerModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	SpecialPowerModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "Action",					INI::parseIndexList,						GridActionNames,	offsetof( GridSpecialPowerModuleData, m_action ) },
		{ "OverchargeTime",	INI::parseDurationUnsignedInt,	nullptr, offsetof( GridSpecialPowerModuleData, m_frames ) },
		{ "MastRange",			INI::parseReal,									nullptr, offsetof( GridSpecialPowerModuleData, m_range ) },
		{ "LeapFX",					INI::parseFXList,								nullptr, offsetof( GridSpecialPowerModuleData, m_fx ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
GridSpecialPower::GridSpecialPower( Thing *thing, const ModuleData *moduleData ) : SpecialPowerModule( thing, moduleData )
{
}

//-------------------------------------------------------------------------------------------------
GridSpecialPower::~GridSpecialPower()
{
}

//-------------------------------------------------------------------------------------------------
void GridSpecialPower::doSpecialPower( UnsignedInt commandOptions )
{
	const GridSpecialPowerModuleData *data = getGridSpecialPowerModuleData();
	if (data->m_action != GRID_OVERCHARGE || !canDoSpecialPower())
		return;

	// call the base class action cause we are *EXTENDING* functionality
	SpecialPowerModule::doSpecialPower( commandOptions );
	TheGrids->overcharge( getObject()->getControllingPlayer(), data->m_frames );
}

//-------------------------------------------------------------------------------------------------
void GridSpecialPower::doSpecialPowerAtLocation( const Coord3D *loc, Real angle, UnsignedInt commandOptions )
{
	const GridSpecialPowerModuleData *data = getGridSpecialPowerModuleData();
	Object *obj = getObject();
	if (data->m_action != GRID_LEAP || !canDoSpecialPower() || loc == nullptr || obj->isContained())
		return;

	// Without a mast here and there nothing happens, and it is ready at once again.
	const Player *player = obj->getControllingPlayer();
	const GridNode *from = TheGrids->findNearestPowered( player, obj->getPosition(), data->m_range );
	const GridNode *to = TheGrids->findNearestPowered( player, loc, data->m_range );
	if (!from || !to || from->object == to->object)
		return;

	FindPositionOptions options;
	options.minRadius = 10.0f;
	options.maxRadius = 60.0f;
	Coord3D end;
	if (!ThePartitionManager->findPositionAround( &to->pos, &options, &end ))
		return;

	SpecialPowerModule::doSpecialPowerAtLocation( loc, angle, commandOptions );
	const Coord3D start = *obj->getPosition();
	if (obj->getAI())
		obj->getAI()->aiIdle( CMD_FROM_AI );
	obj->setLayer( LAYER_GROUND );
	obj->setPosition( &end );
	FXList::doFXPos( data->m_fx, &start, nullptr, 0.0f, &end );
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void GridSpecialPower::crc( Xfer *xfer )
{
	SpecialPowerModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void GridSpecialPower::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	SpecialPowerModule::xfer( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void GridSpecialPower::loadPostProcess()
{
	SpecialPowerModule::loadPostProcess();
}
