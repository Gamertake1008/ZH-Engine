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


// FILE: SystemScanUpdate.cpp /////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the scan of an area (General Mercer: System-Scan).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Player.h"
#include "Common/Xfer.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/Module/SystemScanUpdate.h"

std::vector<const SystemScanUpdate *> SystemScanUpdate::s_scans;

//-------------------------------------------------------------------------------------------------
/*static*/ void SystemScanUpdateModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	UpdateModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "ScanTime",		INI::parseDurationUnsignedInt,	nullptr, offsetof( SystemScanUpdateModuleData, m_scanFrames ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
SystemScanUpdate::SystemScanUpdate( Thing *thing, const ModuleData *moduleData ) : UpdateModule( thing, moduleData )
{
	const UnsignedInt frames = max( getSystemScanUpdateModuleData()->m_scanFrames, 1u );
	m_startFrame = TheGameLogic->getFrame();
	m_extended = FALSE;
	m_endFrame = m_startFrame + frames;
	setWakeFrame( getObject(), UPDATE_SLEEP( frames ) );
	s_scans.push_back( this );
}

//-------------------------------------------------------------------------------------------------
SystemScanUpdate::~SystemScanUpdate()
{
	stl::find_and_erase( s_scans, this );
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime SystemScanUpdate::update()
{
	// Judgement 25/12/2026: with RESEARCH_SCAN_TIME it goes on for a while, once
	const Player *owner = getObject()->getControllingPlayer();
	const UnsignedInt longer = owner && !m_extended ? REAL_TO_INT( owner->getResearchBonus( RESEARCH_SCAN_TIME ) * LOGICFRAMES_PER_SECOND ) : 0;
	m_extended = TRUE;
	if( longer > 0 )
	{
		m_endFrame = TheGameLogic->getFrame() + longer;
		return UPDATE_SLEEP( longer );
	}
	TheGameLogic->destroyObject( getObject() );
	return UPDATE_SLEEP_FOREVER;
}

//-------------------------------------------------------------------------------------------------
Bool SystemScanUpdate::isFor( const Player *viewer ) const
{
	const Player *owner = getObject()->getControllingPlayer();
	if( viewer == nullptr || owner == nullptr )
		return FALSE;
	return owner == viewer || (viewer->getDefaultTeam() != nullptr && owner->getRelationship( viewer->getDefaultTeam() ) == ALLIES);
}

//-------------------------------------------------------------------------------------------------
/*static*/ Bool SystemScanUpdate::isScannedFor( const Object *obj, const Player *viewer )
{
	const Coord3D *pos = obj->getPosition();
	for( const SystemScanUpdate *scan : s_scans )
	{
		const Coord3D *middle = scan->getMiddle();
		if( sqr( pos->x - middle->x ) + sqr( pos->y - middle->y ) <= sqr( scan->getRadius() ) && scan->isFor( viewer ) )
			return TRUE;
	}
	return FALSE;
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void SystemScanUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void SystemScanUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 2;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	UpdateModule::xfer( xfer );
	xfer->xferUnsignedInt( &m_startFrame );
	xfer->xferUnsignedInt( &m_endFrame );
	if( version >= 2 )
		xfer->xferBool( &m_extended );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void SystemScanUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
