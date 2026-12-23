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

// FILE: StrikePathUpdate.cpp //////////////////////////////////////////////////////////////////////
// Desc:   see StrikePathUpdate.h
///////////////////////////////////////////////////////////////////////////////////////////////////

// INCLUDES ///////////////////////////////////////////////////////////////////////////////////////
#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Player.h"
#include "Common/Team.h"
#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameClient/Drawable.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/ObjectCreationList.h"
#include "GameLogic/ObjectIter.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Weapon.h"
#include "GameLogic/Module/StrikePathUpdate.h"

//-------------------------------------------------------------------------------------------------
StrikePathUpdateModuleData::StrikePathUpdateModuleData()
{
	m_duration = 0;
	m_speed = 0.0f;
	m_minLength = 0.0f;
	m_leadIn = 0.0f;
	m_height = 0.0f;
	m_arcHeight = 0.0f;
	m_faceUpAndDown = FALSE;
	m_sway = 0.0f;
	m_fadeFrames = 0;
	m_weapon = nullptr;
	m_weaponDelay = 0;
	m_boltOCL = nullptr;
	m_boltDelay = 0;
	m_boltRadius = 0.0f;
	m_trailOCL = nullptr;
	m_trailSpacing = 0.0f;
	m_endWeapon = nullptr;
}

//-------------------------------------------------------------------------------------------------
/*static*/ void StrikePathUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);

	static const FieldParse dataFieldParse[] =
	{
		{ "Duration",				INI::parseDurationUnsignedInt,	nullptr, offsetof( StrikePathUpdateModuleData, m_duration ) },
		{ "Speed",					INI::parseVelocityReal,					nullptr, offsetof( StrikePathUpdateModuleData, m_speed ) },
		{ "MinLength",			INI::parseReal,									nullptr, offsetof( StrikePathUpdateModuleData, m_minLength ) },
		{ "LeadIn",					INI::parseReal,									nullptr, offsetof( StrikePathUpdateModuleData, m_leadIn ) },
		{ "Height",					INI::parseReal,									nullptr, offsetof( StrikePathUpdateModuleData, m_height ) },
		{ "ArcHeight",			INI::parseReal,									nullptr, offsetof( StrikePathUpdateModuleData, m_arcHeight ) },
		{ "FaceUpAndDown",	INI::parseBool,									nullptr, offsetof( StrikePathUpdateModuleData, m_faceUpAndDown ) },
		{ "Sway",						INI::parseReal,									nullptr, offsetof( StrikePathUpdateModuleData, m_sway ) },
		{ "FadeTime",				INI::parseDurationUnsignedInt,	nullptr, offsetof( StrikePathUpdateModuleData, m_fadeFrames ) },
		{ "Weapon",					INI::parseWeaponTemplate,				nullptr, offsetof( StrikePathUpdateModuleData, m_weapon ) },
		{ "WeaponDelay",		INI::parseDurationUnsignedInt,	nullptr, offsetof( StrikePathUpdateModuleData, m_weaponDelay ) },
		{ "BoltOCL",				INI::parseObjectCreationList,		nullptr, offsetof( StrikePathUpdateModuleData, m_boltOCL ) },
		{ "BoltDelay",			INI::parseDurationUnsignedInt,	nullptr, offsetof( StrikePathUpdateModuleData, m_boltDelay ) },
		{ "BoltRadius",			INI::parseReal,									nullptr, offsetof( StrikePathUpdateModuleData, m_boltRadius ) },
		{ "TrailOCL",				INI::parseObjectCreationList,		nullptr, offsetof( StrikePathUpdateModuleData, m_trailOCL ) },
		{ "TrailSpacing",		INI::parseReal,									nullptr, offsetof( StrikePathUpdateModuleData, m_trailSpacing ) },
		{ "EndWeapon",			INI::parseWeaponTemplate,				nullptr, offsetof( StrikePathUpdateModuleData, m_endWeapon ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
StrikePathUpdate::StrikePathUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData )
{
	m_moving = FALSE;
	m_start.zero();
	m_end.zero();
	m_startFrame = 0;
	m_frames = 1;
	m_trailDist = 0.0f;
}

//-------------------------------------------------------------------------------------------------
StrikePathUpdate::~StrikePathUpdate()
{
}

//-------------------------------------------------------------------------------------------------
Object* StrikePathUpdate::create( const AsciiString &thingName, const Object *source, const Coord3D &start, const Coord3D &end, Bool useStartHeight )
{
	const ThingTemplate *tmpl = TheThingFactory->findTemplate( thingName );
	if (tmpl == nullptr || source == nullptr || source->getControllingPlayer() == nullptr)
		return nullptr;
	Object *obj = TheThingFactory->newObject( tmpl, source->getControllingPlayer()->getDefaultTeam() );
	if (obj == nullptr)
		return nullptr;
	obj->setProducer( source );
	static NameKeyType key = NAMEKEY( "StrikePathUpdate" );
	StrikePathUpdate *path = (StrikePathUpdate *)obj->findUpdateModule( key );
	DEBUG_ASSERTCRASH( path, ("%s has no StrikePathUpdate", thingName.str()) );
	if (path)
		path->launch( start, end, useStartHeight );
	return obj;
}

//-------------------------------------------------------------------------------------------------
void StrikePathUpdate::launch( const Coord3D &start, const Coord3D &end, Bool useStartHeight )
{
	const StrikePathUpdateModuleData *d = getStrikePathUpdateModuleData();
	m_start = start;
	m_end = end;

	Real dx = end.x - start.x, dy = end.y - start.y;
	Real length = WWMath::Sqrt( dx*dx + dy*dy );
	if (length < 1.0f)
	{
		// both clicks on one spot: keep to the direction the source looks to
		dx = 1.0f;
		dy = 0.0f;
		length = 1.0f;
	}
	dx /= length;
	dy /= length;
	const Real wanted = length < d->m_minLength ? d->m_minLength : length;
	m_start.x -= dx * d->m_leadIn;
	m_start.y -= dy * d->m_leadIn;
	m_end.x = start.x + dx * (wanted + d->m_leadIn);
	m_end.y = start.y + dy * (wanted + d->m_leadIn);
	if (!useStartHeight)
		m_start.z = TheTerrainLogic->getGroundHeight( m_start.x, m_start.y ) + d->m_height;
	m_end.z = TheTerrainLogic->getGroundHeight( m_end.x, m_end.y ) + d->m_height;

	const Real way = wanted + 2.0f * d->m_leadIn;
	m_frames = d->m_speed > 0.0f ? (UnsignedInt)REAL_TO_INT( way / d->m_speed ) : d->m_duration;
	if (m_frames < 1)
		m_frames = 1;
	m_startFrame = TheGameLogic->getFrame();
	m_trailDist = 0.0f;
	m_moving = TRUE;
	moveTo( 0.0f );
	setWakeFrame( getObject(), UPDATE_SLEEP_NONE );
}

//-------------------------------------------------------------------------------------------------
/** Where the object is after the part t (0..1) of its way. */
void StrikePathUpdate::positionAt( Real t, Coord3D *pos ) const
{
	const StrikePathUpdateModuleData *d = getStrikePathUpdateModuleData();
	const Real dx = m_end.x - m_start.x, dy = m_end.y - m_start.y;
	pos->x = m_start.x + dx * t;
	pos->y = m_start.y + dy * t;
	if (d->m_sway > 0.0f)
	{
		// three swings on the whole way, none at the ends
		const Real length = WWMath::Sqrt( dx*dx + dy*dy );
		if (length > 0.0f)
		{
			const Real side = d->m_sway * Sin( t * 6.0f * PI ) / length;
			pos->x -= dy * side;
			pos->y += dx * side;
		}
	}
	if (d->m_arcHeight > 0.0f)
		pos->z = m_start.z + (m_end.z - m_start.z) * t + d->m_arcHeight * 4.0f * t * (1.0f - t);
	else
		pos->z = TheTerrainLogic->getGroundHeight( pos->x, pos->y ) + d->m_height;
}

//-------------------------------------------------------------------------------------------------
void StrikePathUpdate::moveTo( Real t )
{
	const StrikePathUpdateModuleData *d = getStrikePathUpdateModuleData();
	Object *obj = getObject();
	Coord3D pos, ahead;
	positionAt( t, &pos );
	positionAt( t + 1.0f / (Real)m_frames, &ahead );

	if (d->m_faceUpAndDown)
	{
		Vector3 dir( ahead.x - pos.x, ahead.y - pos.y, ahead.z - pos.z );
		if (dir.Length2() > 0.0f)
		{
			dir.Normalize();
			Matrix3D mx;
			mx.buildTransformMatrix( Vector3( pos.x, pos.y, pos.z ), dir );
			obj->setTransformMatrix( &mx );
			return;
		}
	}
	obj->setOrientation( WWMath::Atan2( m_end.y - m_start.y, m_end.x - m_start.x ) );
	obj->setPosition( &pos );
}

//-------------------------------------------------------------------------------------------------
/** One bolt at a random enemy nearby, at a random spot if there is none. */
void StrikePathUpdate::strikeBolt()
{
	const StrikePathUpdateModuleData *d = getStrikePathUpdateModuleData();
	Object *obj = getObject();

	PartitionFilterRelationship enemies( obj, PartitionFilterRelationship::ALLOW_ENEMIES );
	PartitionFilterAlive alive;
	PartitionFilter *filters[] = { &enemies, &alive, nullptr };
	ObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( obj->getPosition(), d->m_boltRadius, FROM_CENTER_2D, filters, ITER_SORTED_NEAR_TO_FAR );
	MemoryPoolObjectHolder hold( iter );
	std::vector<Object *> found;
	for (Object *other = iter->first(); other; other = iter->next())
		if (other->isKindOf( KINDOF_STRUCTURE ) || other->isKindOf( KINDOF_VEHICLE ) || other->isKindOf( KINDOF_INFANTRY ))
			found.push_back( other );

	Coord3D pos = *obj->getPosition();
	Object *victim = nullptr;
	if (!found.empty())
	{
		victim = found[ GameLogicRandomValue( 0, (Int)found.size() - 1 ) ];
		pos = *victim->getPosition();
	}
	else
	{
		const Real angle = GameLogicRandomValueReal( 0.0f, 2.0f * PI );
		const Real dist = GameLogicRandomValueReal( 0.2f, 1.0f ) * d->m_boltRadius;
		pos.x += Cos( angle ) * dist;
		pos.y += Sin( angle ) * dist;
	}
	pos.z = TheTerrainLogic->getGroundHeight( pos.x, pos.y );
	if (d->m_boltOCL)
		ObjectCreationList::create( d->m_boltOCL, obj, &pos, &pos, INVALID_ANGLE );
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime StrikePathUpdate::update()
{
	const StrikePathUpdateModuleData *d = getStrikePathUpdateModuleData();
	Object *obj = getObject();
	if (!m_moving)
		return UPDATE_SLEEP_FOREVER;		// launch wakes it

	const UnsignedInt age = TheGameLogic->getFrame() - m_startFrame;
	const Real t = (Real)MIN( age, m_frames ) / (Real)m_frames;
	moveTo( t );

	if (d->m_fadeFrames > 0)
	{
		Drawable *draw = obj->getDrawable();
		if (draw)
		{
			const UnsignedInt left = m_frames - MIN( age, m_frames );
			const Real grow = (Real)MIN( MIN( age, left ), d->m_fadeFrames ) / (Real)d->m_fadeFrames;
			draw->setInstanceScale( MAX( 0.03f, grow * (2.0f - grow) ) );
		}
	}

	// The weapons hit the ground below, whatever the height of the object.
	Coord3D ground = *obj->getPosition();
	ground.z = TheTerrainLogic->getGroundHeight( ground.x, ground.y );
	if (d->m_weapon && d->m_weaponDelay > 0 && age % d->m_weaponDelay == 0)
		TheWeaponStore->createAndFireTempWeapon( d->m_weapon, obj, &ground );
	if (d->m_boltDelay > 0 && age % d->m_boltDelay == d->m_boltDelay - 1)
		strikeBolt();

	if (d->m_trailOCL && d->m_trailSpacing > 0.0f)
	{
		const Real dx = m_end.x - m_start.x, dy = m_end.y - m_start.y;
		const Real length = WWMath::Sqrt( dx*dx + dy*dy );
		const Real first = d->m_leadIn, last = length - d->m_leadIn;	// nothing on the lead in
		while (m_trailDist <= last && m_trailDist <= length * t)
		{
			if (m_trailDist >= first)
			{
				Coord3D pos;
				positionAt( length > 0.0f ? m_trailDist / length : 0.0f, &pos );
				pos.z = TheTerrainLogic->getGroundHeight( pos.x, pos.y );
				ObjectCreationList::create( d->m_trailOCL, obj, &pos, &pos, INVALID_ANGLE );
			}
			m_trailDist += d->m_trailSpacing;
		}
	}

	if (age >= m_frames)
	{
		m_moving = FALSE;
		if (d->m_endWeapon)
			TheWeaponStore->createAndFireTempWeapon( d->m_endWeapon, obj, &ground );
		TheGameLogic->destroyObject( obj );
		return UPDATE_SLEEP_FOREVER;
	}
	return UPDATE_SLEEP_NONE;
}

// ------------------------------------------------------------------------------------------------
void StrikePathUpdate::crc( Xfer *xfer )
{
	// extend base class
	UpdateModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void StrikePathUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	// extend base class
	UpdateModule::xfer( xfer );

	xfer->xferBool( &m_moving );
	xfer->xferCoord3D( &m_start );
	xfer->xferCoord3D( &m_end );
	xfer->xferUnsignedInt( &m_startFrame );
	xfer->xferUnsignedInt( &m_frames );
	xfer->xferReal( &m_trailDist );
}

// ------------------------------------------------------------------------------------------------
void StrikePathUpdate::loadPostProcess()
{
	// extend base class
	UpdateModule::loadPostProcess();
}
