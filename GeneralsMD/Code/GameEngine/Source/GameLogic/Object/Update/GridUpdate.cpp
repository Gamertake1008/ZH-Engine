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

// FILE: GridUpdate.cpp ///////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the general Thunder and Lightning (China), see PowerGrid.h.
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/ModelState.h"
#include "Common/Player.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameClient/Drawable.h"
#include "GameClient/FXList.h"
#include "GameLogic/AI.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/GridUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/ObjectIter.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/PowerGrid.h"
#include "GameLogic/Weapon.h"

static const UnsignedInt GridUpdateDelay = 10;

///////////////////////////////////////////////////////////////////////////////////////////////////
// GridNodeUpdate
///////////////////////////////////////////////////////////////////////////////////////////////////

//-------------------------------------------------------------------------------------------------
GridNodeUpdateModuleData::GridNodeUpdateModuleData() :
	m_range(200.0f),
	m_linkRange(300.0f),
	m_source(FALSE),
	m_mobile(FALSE),
	m_deployFrames(0),
	m_betterScience(SCIENCE_INVALID),
	m_betterFactor(1.0f)
{
}

//-------------------------------------------------------------------------------------------------
void GridNodeUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "PowerRange",			INI::parseReal,									nullptr, offsetof( GridNodeUpdateModuleData, m_range ) },
		{ "LinkRange",			INI::parseReal,									nullptr, offsetof( GridNodeUpdateModuleData, m_linkRange ) },
		{ "IsPowerPlant",		INI::parseBool,									nullptr, offsetof( GridNodeUpdateModuleData, m_source ) },
		{ "IsMobile",				INI::parseBool,									nullptr, offsetof( GridNodeUpdateModuleData, m_mobile ) },
		{ "DeployTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( GridNodeUpdateModuleData, m_deployFrames ) },
		{ "BetterScience",	INI::parseScience,							nullptr, offsetof( GridNodeUpdateModuleData, m_betterScience ) },
		{ "BetterFactor",		INI::parsePercentToReal,				nullptr, offsetof( GridNodeUpdateModuleData, m_betterFactor ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
GridNodeUpdate::GridNodeUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData ),
	m_standsSince(0),
	m_deployed(FALSE)
{
}

//-------------------------------------------------------------------------------------------------
GridNodeUpdate::~GridNodeUpdate()
{
}

//-------------------------------------------------------------------------------------------------
GridNodeUpdate *GridNodeUpdate::find( const Object *obj )
{
	static const NameKeyType key = NAMEKEY( "GridNodeUpdate" );
	return obj ? static_cast<GridNodeUpdate *>(obj->findUpdateModule( key )) : nullptr;
}

//-------------------------------------------------------------------------------------------------
Bool GridNodeUpdate::usesGrid( const ThingTemplate *thing, const GridNodeUpdateModuleData **node )
{
	Bool uses = FALSE;
	*node = nullptr;
	const ModuleInfo& modules = thing->getBehaviorModuleInfo();
	for (Int i = 0; i < modules.getCount(); ++i)
	{
		if (modules.getNthName( i ) == "GridNodeUpdate")
		{
			*node = static_cast<const GridNodeUpdateModuleData *>(modules.getNthData( i ));
			uses = TRUE;
		}
		else if (modules.getNthName( i ) == "GridUserUpdate")
			uses = TRUE;
	}
	return uses;
}

//-------------------------------------------------------------------------------------------------
void GridNodeUpdateModuleData::getRanges( const Player *player, Real *range, Real *linkRange ) const
{
	const Bool better = player && m_betterScience != SCIENCE_INVALID && player->hasScience( m_betterScience );
	const Real factor = (better ? m_betterFactor : 1.0f) * (TheGrids->isOvercharged( player ) ? 1.25f : 1.0f);
	*range = m_range * factor;
	*linkRange = m_linkRange * (better ? m_betterFactor : 1.0f);
}

//-------------------------------------------------------------------------------------------------
void GridNodeUpdate::describe( GridNode *node ) const
{
	const GridNodeUpdateModuleData *data = getGridNodeUpdateModuleData();
	const Object *obj = getObject();
	const Player *player = obj->getControllingPlayer();
	node->player = player ? player->getPlayerIndex() : -1;
	node->pos = *obj->getPosition();
	data->getRanges( player, &node->range, &node->linkRange );
	node->source = data->m_source;

	DisabledMaskType disabled = obj->getDisabledFlags();
	disabled.set( DISABLED_UNDERPOWERED, 0 );		// the net asks for the power itself
	node->working = player && !obj->isNeutralControlled() && !disabled.any() && !obj->isContained()
		&& !obj->testStatus( OBJECT_STATUS_UNDER_CONSTRUCTION ) && !obj->testStatus( OBJECT_STATUS_SOLD )
		&& (!data->m_mobile || data->m_deployFrames == 0 || m_deployed);
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime GridNodeUpdate::update()
{
	const GridNodeUpdateModuleData *data = getGridNodeUpdateModuleData();
	Object *obj = getObject();
	if (obj->isEffectivelyDead())
		return UPDATE_SLEEP_FOREVER;
	TheGrids->addNode( obj->getID() );
	if (!data->m_mobile || data->m_deployFrames == 0)
		return UPDATE_SLEEP( LOGICFRAMES_PER_SECOND );

	// The mast goes up when the truck stands, and down when it drives.
	const AIUpdateInterface *ai = obj->getAI();
	const UnsignedInt now = TheGameLogic->getFrame();
	if (ai && ai->isMoving())
	{
		if (m_standsSince != 0)
		{
			m_standsSince = 0;
			m_deployed = FALSE;
			obj->clearAndSetModelConditionFlags( MAKE_MODELCONDITION_MASK2( MODELCONDITION_DEPLOYED, MODELCONDITION_UNPACKING ), MAKE_MODELCONDITION_MASK( MODELCONDITION_PACKING ) );
		}
		return UPDATE_SLEEP( 5 );
	}
	if (m_standsSince == 0)
	{
		m_standsSince = now;
		obj->clearAndSetModelConditionFlags( MAKE_MODELCONDITION_MASK2( MODELCONDITION_DEPLOYED, MODELCONDITION_PACKING ), MAKE_MODELCONDITION_MASK( MODELCONDITION_UNPACKING ) );
	}
	else if (!m_deployed && now >= m_standsSince + data->m_deployFrames)
	{
		m_deployed = TRUE;
		obj->clearAndSetModelConditionFlags( MAKE_MODELCONDITION_MASK2( MODELCONDITION_UNPACKING, MODELCONDITION_PACKING ), MAKE_MODELCONDITION_MASK( MODELCONDITION_DEPLOYED ) );
	}
	return UPDATE_SLEEP( 5 );
}

// ------------------------------------------------------------------------------------------------
void GridNodeUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
	xfer->xferBool( &m_deployed );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void GridNodeUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UpdateModule::xfer( xfer );
	xfer->xferUnsignedInt( &m_standsSince );
	xfer->xferBool( &m_deployed );
}

// ------------------------------------------------------------------------------------------------
void GridNodeUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}

///////////////////////////////////////////////////////////////////////////////////////////////////
// GridUserUpdate
///////////////////////////////////////////////////////////////////////////////////////////////////

//-------------------------------------------------------------------------------------------------
void GridUserUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "Glow",	INI::parseAsciiStringVector,	nullptr, offsetof( GridUserUpdateModuleData, m_glow ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
GridUserUpdate::GridUserUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData ),
	m_powered(FALSE),
	m_overcharged(FALSE),
	m_shownGlow(-1)
{
}

//-------------------------------------------------------------------------------------------------
GridUserUpdate::~GridUserUpdate()
{
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime GridUserUpdate::update()
{
	Object *obj = getObject();
	if (obj->isEffectivelyDead())
	{
		TheGrids->setFeed( obj->getID(), INVALID_ID );
		return UPDATE_SLEEP_FOREVER;
	}

	const Player *player = obj->getControllingPlayer();
	const Bool ready = !obj->testStatus( OBJECT_STATUS_UNDER_CONSTRUCTION ) && !obj->testStatus( OBJECT_STATUS_SOLD );
	const GridNode *node = ready ? TheGrids->findPower( player, obj->getPosition() ) : nullptr;
	const Bool powered = node != nullptr;
	if (powered != m_powered)
	{
		m_powered = powered;
		if (powered)
			obj->setWeaponSetFlag( WEAPONSET_PLAYER_UPGRADE );
		else
			obj->clearWeaponSetFlag( WEAPONSET_PLAYER_UPGRADE );
	}
	const Bool overcharged = powered && TheGrids->isOvercharged( player );
	if (overcharged != m_overcharged)
	{
		m_overcharged = overcharged;
		if (overcharged)
			obj->setWeaponBonusCondition( WEAPONBONUSCONDITION_FRENZY_THREE );
		else
			obj->clearWeaponBonusCondition( WEAPONBONUSCONDITION_FRENZY_THREE );
	}

	// From here on drawing only: the cable to a building, and what glows.
	if (obj->isKindOf( KINDOF_STRUCTURE ))
		TheGrids->setFeed( obj->getID(), node && node->object != obj->getID() ? node->object : INVALID_ID );
	Drawable *draw = obj->getDrawable();
	if (draw && m_shownGlow != (Int)powered)
	{
		for (const AsciiString& name : getGridUserUpdateModuleData()->m_glow)
			draw->showSubObject( name, powered );
		draw->updateSubObjects();
		m_shownGlow = powered;
	}
	return UPDATE_SLEEP( GridUpdateDelay );
}

// ------------------------------------------------------------------------------------------------
void GridUserUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
	xfer->xferBool( &m_powered );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void GridUserUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UpdateModule::xfer( xfer );
	xfer->xferBool( &m_powered );
	xfer->xferBool( &m_overcharged );
}

// ------------------------------------------------------------------------------------------------
void GridUserUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}

///////////////////////////////////////////////////////////////////////////////////////////////////
// GroundingUpdate
///////////////////////////////////////////////////////////////////////////////////////////////////

//-------------------------------------------------------------------------------------------------
GroundingUpdateModuleData::GroundingUpdateModuleData() :
	m_radius(100.0f),
	m_delay(LOGICFRAMES_PER_SECOND),
	m_protectFrames(8 * LOGICFRAMES_PER_SECOND),
	m_fx(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
void GroundingUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);
	static const FieldParse dataFieldParse[] =
	{
		{ "Radius",				INI::parseReal,									nullptr, offsetof( GroundingUpdateModuleData, m_radius ) },
		{ "Delay",				INI::parseDurationUnsignedInt,	nullptr, offsetof( GroundingUpdateModuleData, m_delay ) },
		{ "ProtectTime",	INI::parseDurationUnsignedInt,	nullptr, offsetof( GroundingUpdateModuleData, m_protectFrames ) },
		{ "GroundFX",			INI::parseFXList,								nullptr, offsetof( GroundingUpdateModuleData, m_fx ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
GroundingUpdate::GroundingUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData )
{
}

//-------------------------------------------------------------------------------------------------
GroundingUpdate::~GroundingUpdate()
{
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime GroundingUpdate::update()
{
	const GroundingUpdateModuleData *data = getGroundingUpdateModuleData();
	const Object *obj = getObject();
	if (obj->isEffectivelyDead())
		return UPDATE_SLEEP_FOREVER;
	const UpdateSleepTime sleep = UPDATE_SLEEP( max( data->m_delay, 1u ) );
	if (obj->isContained())
		return sleep;

	static const DisabledType Charges[] = { DISABLED_PARALYZED, DISABLED_EMP, DISABLED_SUBDUED, DISABLED_HACKED };
	SimpleObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( obj->getPosition(), data->m_radius, FROM_CENTER_2D );
	MemoryPoolObjectHolder hold( iter );
	for (Object *other = iter->first(); other; other = iter->next())
	{
		if (!other->isKindOf( KINDOF_VEHICLE ) || other->isEffectivelyDead() || other->isDestroyed() || obj->getRelationship( other ) != ALLIES)
			continue;
		Bool charged = FALSE;
		for (DisabledType type : Charges)
		{
			if (other->isDisabledByType( type ))
			{
				other->clearDisabled( type );
				charged = TRUE;
			}
		}
		if (charged)
		{
			TheGrids->ground( other, data->m_protectFrames );
			FXList::doFXObj( data->m_fx, other, obj );
		}
	}
	return sleep;
}

// ------------------------------------------------------------------------------------------------
void GroundingUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void GroundingUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	UpdateModule::xfer( xfer );
}

// ------------------------------------------------------------------------------------------------
void GroundingUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
