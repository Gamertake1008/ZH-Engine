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


// FILE: SwarmLauncherUpdate.cpp //////////////////////////////////////////////////////////////////////
// Judgement 26/12/2026: the launcher of the Hagel (General Mercer).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameClient/Drawable.h"
#include "GameClient/EnergyColour.h"
#include "GameClient/GameClient.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Weapon.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/LaserUpdate.h"
#include "GameLogic/Module/SwarmLauncherUpdate.h"

constexpr const UnsignedInt IdleFrames = LOGICFRAMES_PER_SECOND / 2;	///< without a shot for so long: it has stopped

//-------------------------------------------------------------------------------------------------
SwarmLauncherUpdateModuleData::SwarmLauncherUpdateModuleData() :
	m_leadFrames( 3 * LOGICFRAMES_PER_SECOND ),
	m_cellRadius( 0.0f )
{
}

//-------------------------------------------------------------------------------------------------
/*static*/ void SwarmLauncherUpdateModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	UpdateModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "Cell",				parseCell,											nullptr, 0 },
		{ "LeadTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( SwarmLauncherUpdateModuleData, m_leadFrames ) },
		{ "ScanBeam",		INI::parseAsciiString,					nullptr, offsetof( SwarmLauncherUpdateModuleData, m_scanBeamName ) },
		{ "ScanBone",		INI::parseAsciiString,					nullptr, offsetof( SwarmLauncherUpdateModuleData, m_scanBoneName ) },
		{ "CellRadius",	INI::parseReal,									nullptr, offsetof( SwarmLauncherUpdateModuleData, m_cellRadius ) },
		{ "CellDecal",	RadiusDecalTemplate::parseRadiusDecalTemplate,	nullptr, offsetof( SwarmLauncherUpdateModuleData, m_cellDecal ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
/*static*/ void SwarmLauncherUpdateModuleData::parseCell( INI *ini, void *instance, void * /*store*/, const void * /*userData*/ )
{
	SwarmLauncherUpdateModuleData *self = static_cast<SwarmLauncherUpdateModuleData *>(instance);
	Coord2D cell;
	cell.x = cell.y = 0.0f;
	INI::parseCoord2D( ini, nullptr, &cell, nullptr );
	self->m_cells.push_back( cell );

	std::vector<Coord2D>& cells = self->m_cells;
	self->m_scanOrder.assign( cells.size(), 0 );
	for (size_t i = 0; i < cells.size(); ++i)
	{
		for (size_t j = 0; j < cells.size(); ++j)
		{
			if (cells[j].y > cells[i].y || (cells[j].y == cells[i].y && cells[j].x < cells[i].x))
				++self->m_scanOrder[i];
		}
	}
}

//-------------------------------------------------------------------------------------------------
SwarmLauncherUpdate::SwarmLauncherUpdate( Thing *thing, const ModuleData *moduleData ) : UpdateModule( thing, moduleData ),
	m_isLocked( FALSE ),
	m_lockFrame( 0 ),
	m_aimFrame( 0 ),
	m_lastShotFrame( 0 ),
	m_diveFrame( 0 ),
	m_scanBeamID( INVALID_DRAWABLE_ID )
{
	m_middle.zero();
}

//-------------------------------------------------------------------------------------------------
SwarmLauncherUpdate::~SwarmLauncherUpdate()
{
}

//-------------------------------------------------------------------------------------------------
void SwarmLauncherUpdate::onDelete()
{
	unlock();
}

//-------------------------------------------------------------------------------------------------
void SwarmLauncherUpdate::lock( const Coord3D& goal )
{
	unlock();
	m_isLocked = TRUE;
	m_middle = goal;
	m_lockFrame = TheGameLogic->getFrame();
	m_diveFrame = 0;
}

//-------------------------------------------------------------------------------------------------
void SwarmLauncherUpdate::unlock()
{
	m_isLocked = FALSE;
	removeScanBeam();
	for (RadiusDecal& decal : m_decals)
		decal.clear();
}

//-------------------------------------------------------------------------------------------------
Int SwarmLauncherUpdate::getShotsFired( const Weapon *weapon ) const
{
	return weapon->getClipSize() - (Int)weapon->getRemainingAmmo();
}

//-------------------------------------------------------------------------------------------------
Coord3D SwarmLauncherUpdate::getCell( Int index ) const
{
	const std::vector<Coord2D>& cells = getSwarmLauncherUpdateModuleData()->m_cells;
	Coord3D pos = m_middle;
	if (!cells.empty())
	{
		pos.x += cells[index % cells.size()].x;
		pos.y += cells[index % cells.size()].y;
	}
	pos.z = TheTerrainLogic->getGroundHeight( pos.x, pos.y );
	return pos;
}

//-------------------------------------------------------------------------------------------------
void SwarmLauncherUpdate::takeCell( const Coord3D& goal, Coord3D *cell, UnsignedInt *diveFrame )
{
	const UnsignedInt now = TheGameLogic->getFrame();
	const Weapon *weapon = getObject()->getWeaponInWeaponSlot( PRIMARY_WEAPON );
	if (!m_isLocked)
		lock( goal );

	// The weapon counts this shot only when the rocket is on its way.
	const Int shot = getShotsFired( weapon );
	if (m_diveFrame == 0)
	{
		const Int left = max( weapon->getClipSize() - 1 - shot, 0 );
		m_diveFrame = now + left * weapon->getDelayBetweenShots( getObject() ) + getSwarmLauncherUpdateModuleData()->m_leadFrames;
	}
	m_lastShotFrame = now;
	*cell = getCell( shot );
	*diveFrame = m_diveFrame;
	setWakeFrame( getObject(), UPDATE_SLEEP_NONE );
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime SwarmLauncherUpdate::update()
{
	const UnsignedInt now = TheGameLogic->getFrame();
	const Object *obj = getObject();
	const Weapon *weapon = obj->getWeaponInWeaponSlot( PRIMARY_WEAPON );
	const AIUpdateInterface *ai = obj->getAIUpdateInterface();
	if (!weapon || !ai || obj->isEffectivelyDead())
	{
		unlock();
		return UPDATE_SLEEP_FOREVER;
	}

	const WeaponStatus status = weapon->getStatus();
	if (status == PRE_ATTACK)
	{
		// It aims at something new if this is another moment to be ready than the last time.
		if (!m_isLocked || weapon->getPreAttackFinishedFrame() != m_aimFrame)
		{
			const Object *victim = ai->getCurrentVictim();
			const Coord3D *goal = victim ? victim->getPosition() : ai->getCurrentVictimPos();
			if (goal)
			{
				lock( *goal );
				m_aimFrame = weapon->getPreAttackFinishedFrame();
			}
		}
	}
	else if (m_isLocked && (status == RELOADING_CLIP || now > max( m_aimFrame, max( m_lastShotFrame, m_lockFrame ) ) + IdleFrames))
		unlock();

	if (!m_isLocked)
		return UPDATE_SLEEP( 2 );
	showCells( weapon );
	return UPDATE_SLEEP_NONE;
}

//-------------------------------------------------------------------------------------------------
/** From here on it is only for the eyes. A cell whose rocket is on its way is drawn by the rocket. */
void SwarmLauncherUpdate::showCells( const Weapon *weapon )
{
	const SwarmLauncherUpdateModuleData *data = getSwarmLauncherUpdateModuleData();
	const UnsignedInt now = TheGameLogic->getFrame();
	const Int count = min( (Int)data->m_cells.size(), (Int)MaxCells );
	const Real progress = m_aimFrame > m_lockFrame ? min( (Real)(now - m_lockFrame + 1) / (m_aimFrame - m_lockFrame), 1.0f ) : 1.0f;
	const Int fired = getShotsFired( weapon );

	for (Int i = 0; i < count; ++i)
	{
		RadiusDecal& decal = m_decals[i];
		if (i < fired)
		{
			decal.clear();
			continue;
		}
		if (data->m_scanOrder[i] >= progress * count)
			continue;
		if (decal.isEmpty())
		{
			data->m_cellDecal.createRadiusDecal( getCell( i ), data->m_cellRadius, getObject()->getControllingPlayer(), decal );
			decal.setColor( getEnergyLight( getObject()->getIndicatorColor(), 1.0f, 0.35f ).getAsInt() );
		}
		decal.update();
	}

	if (progress < 1.0f)
		showScanBeam( progress );
	else
		removeScanBeam();
}

//-------------------------------------------------------------------------------------------------
void SwarmLauncherUpdate::showScanBeam( Real progress )
{
	const SwarmLauncherUpdateModuleData *data = getSwarmLauncherUpdateModuleData();
	if (data->m_scanBeamName.isEmpty() || data->m_cells.empty())
		return;

	Drawable *beam = TheGameClient->findDrawableByID( m_scanBeamID );
	if (!beam)
	{
		const ThingTemplate *thing = TheThingFactory->findTemplate( data->m_scanBeamName );
		beam = thing ? TheThingFactory->newDrawable( thing ) : nullptr;
		if (!beam)
			return;
		m_scanBeamID = beam->getID();
	}

	// It glides from cell to cell.
	const Int count = (Int)data->m_cells.size();
	const Real place = progress * (count - 1);
	const Int from = min( (Int)place, count - 1 );
	Coord3D ends[2] = { m_middle, m_middle };
	for (Int i = 0; i < count; ++i)
	{
		if (data->m_scanOrder[i] == from)
			ends[0] = getCell( i );
		if (data->m_scanOrder[i] == min( from + 1, count - 1 ))
			ends[1] = getCell( i );
	}
	const Real part = place - from;
	Coord3D end;
	end.x = ends[0].x + (ends[1].x - ends[0].x) * part;
	end.y = ends[0].y + (ends[1].y - ends[0].y) * part;
	end.z = ends[0].z + (ends[1].z - ends[0].z) * part;

	static const NameKeyType key_LaserUpdate = NAMEKEY( "LaserUpdate" );
	if (LaserUpdate *laser = (LaserUpdate *)beam->findClientUpdateModule( key_LaserUpdate ))
		laser->initLaser( getObject(), nullptr, nullptr, &end, data->m_scanBoneName );
}

//-------------------------------------------------------------------------------------------------
void SwarmLauncherUpdate::removeScanBeam()
{
	if (Drawable *beam = TheGameClient->findDrawableByID( m_scanBeamID ))
		TheGameClient->destroyDrawable( beam );
	m_scanBeamID = INVALID_DRAWABLE_ID;
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void SwarmLauncherUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void SwarmLauncherUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	UpdateModule::xfer( xfer );
	xfer->xferBool( &m_isLocked );
	xfer->xferCoord3D( &m_middle );
	xfer->xferUnsignedInt( &m_lockFrame );
	xfer->xferUnsignedInt( &m_aimFrame );
	xfer->xferUnsignedInt( &m_lastShotFrame );
	xfer->xferUnsignedInt( &m_diveFrame );
	xfer->xferDrawableID( &m_scanBeamID );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void SwarmLauncherUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
