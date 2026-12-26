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


// FILE: SwarmRocketUpdate.cpp ////////////////////////////////////////////////////////////////////////
// Judgement 26/12/2026: a rocket of the Hagel (General Mercer).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/GlobalData.h"
#include "Common/Xfer.h"
#include "GameClient/Drawable.h"
#include "GameClient/EnergyColour.h"
#include "GameClient/FXList.h"
#include "GameClient/GameClient.h"
#include "GameClient/ParticleSys.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Weapon.h"
#include "GameLogic/Module/SwarmLauncherUpdate.h"
#include "GameLogic/Module/SwarmRocketUpdate.h"

constexpr const Real MinGroundDistance = 25.0f;		///< on the way to its cell

//-------------------------------------------------------------------------------------------------
SwarmRocketUpdateModuleData::SwarmRocketUpdateModuleData() :
	m_riseFrames( LOGICFRAMES_PER_SECOND / 2 ),
	m_flyFrames( 3 * LOGICFRAMES_PER_SECOND / 2 ),
	m_turnFrames( LOGICFRAMES_PER_SECOND / 3 ),
	m_diveFrames( LOGICFRAMES_PER_SECOND / 2 ),
	m_riseHeight( 40.0f ),
	m_curve( 100.0f ),
	m_hoverHeight( 100.0f ),
	m_hoverBack( 0.0f ),
	m_waveSpeed( 0.0f ),
	m_igniteFX( nullptr ),
	m_diveFX( nullptr ),
	m_cellRadius( 0.0f )
{
}

//-------------------------------------------------------------------------------------------------
/*static*/ void SwarmRocketUpdateModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	UpdateModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "RiseTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( SwarmRocketUpdateModuleData, m_riseFrames ) },
		{ "FlyTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( SwarmRocketUpdateModuleData, m_flyFrames ) },
		{ "TurnTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( SwarmRocketUpdateModuleData, m_turnFrames ) },
		{ "DiveTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( SwarmRocketUpdateModuleData, m_diveFrames ) },
		{ "RiseHeight",		INI::parseReal,									nullptr, offsetof( SwarmRocketUpdateModuleData, m_riseHeight ) },
		{ "Curve",				INI::parseReal,									nullptr, offsetof( SwarmRocketUpdateModuleData, m_curve ) },
		{ "HoverHeight",	INI::parseReal,									nullptr, offsetof( SwarmRocketUpdateModuleData, m_hoverHeight ) },
		{ "HoverBack",		INI::parseReal,									nullptr, offsetof( SwarmRocketUpdateModuleData, m_hoverBack ) },
		{ "WaveSpeed",		INI::parseReal,									nullptr, offsetof( SwarmRocketUpdateModuleData, m_waveSpeed ) },
		{ "IgniteFX",			INI::parseFXList,								nullptr, offsetof( SwarmRocketUpdateModuleData, m_igniteFX ) },
		{ "DiveFX",				INI::parseFXList,								nullptr, offsetof( SwarmRocketUpdateModuleData, m_diveFX ) },
		{ "CellRadius",		INI::parseReal,									nullptr, offsetof( SwarmRocketUpdateModuleData, m_cellRadius ) },
		{ "CellDecal",		RadiusDecalTemplate::parseRadiusDecalTemplate,	nullptr, offsetof( SwarmRocketUpdateModuleData, m_cellDecal ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
SwarmRocketUpdate::SwarmRocketUpdate( Thing *thing, const ModuleData *moduleData ) : UpdateModule( thing, moduleData ),
	m_phase( PHASE_OVER ),
	m_phaseFrame( TheGameLogic->getFrame() ),
	m_diveFrame( 0 ),
	m_launcherID( INVALID_ID ),
	m_start( 0.0f, 0.0f, 0.0f ),
	m_direction( 0.0f, 0.0f, 1.0f ),
	m_hover( 0.0f, 0.0f, 0.0f ),
	m_target( 0.0f, 0.0f, 0.0f ),
	m_extraBonusFlags( 0 ),
	m_weapon( nullptr ),
	m_exhaust( nullptr )
{
}

//-------------------------------------------------------------------------------------------------
SwarmRocketUpdate::~SwarmRocketUpdate()
{
}

//-------------------------------------------------------------------------------------------------
void SwarmRocketUpdate::onDelete()
{
	m_decal.clear();
}

//-------------------------------------------------------------------------------------------------
void SwarmRocketUpdate::projectileLaunchAtObjectOrPosition( const Object *victim, const Coord3D *victimPos, const Object *launcher, WeaponSlotType wslot, Int specificBarrelToUse, const WeaponTemplate *detWeap, const ParticleSystemTemplate *exhaustSysOverride )
{
	const SwarmRocketUpdateModuleData *data = getSwarmRocketUpdateModuleData();
	Object *obj = getObject();
	const UnsignedInt now = TheGameLogic->getFrame();

	Weapon::positionProjectileForLaunch( obj, launcher, wslot, specificBarrelToUse );
	if (!launcher)
		return;

	m_launcherID = launcher->getID();
	m_weapon = detWeap;
	m_exhaust = exhaustSysOverride;
	m_extraBonusFlags = launcher->getWeaponBonusCondition();

	Coord3D cell = victim ? *victim->getPosition() : *victimPos;
	m_diveFrame = 0;
	static const NameKeyType key_SwarmLauncherUpdate = NAMEKEY( "SwarmLauncherUpdate" );
	if (Object *shooter = TheGameLogic->findObjectByID( m_launcherID ))
	{
		if (SwarmLauncherUpdate *swarm = (SwarmLauncherUpdate *)shooter->findUpdateModule( key_SwarmLauncherUpdate ))
			swarm->takeCell( cell, &cell, &m_diveFrame );
	}
	m_target.Set( cell.x, cell.y, cell.z );

	const Coord3D *from = launcher->getPosition();
	const Real dx = from->x - cell.x, dy = from->y - cell.y;
	const Real distance = max( WWMath::Sqrtf( sqr( dx ) + sqr( dy ) ), 1.0f );
	m_hover.Set( cell.x + dx / distance * data->m_hoverBack, cell.y + dy / distance * data->m_hoverBack, cell.z + data->m_hoverHeight );
	m_diveFrame = max( m_diveFrame, now + data->m_riseFrames + data->m_flyFrames );
	if (data->m_waveSpeed > 0.0f)
		m_diveFrame += REAL_TO_INT_FLOOR( distance / data->m_waveSpeed * LOGICFRAMES_PER_SECOND );

	m_direction = obj->getTransformMatrix()->Get_X_Vector();
	setPhase( PHASE_RISE );
}

//-------------------------------------------------------------------------------------------------
void SwarmRocketUpdate::setPhase( Phase phase )
{
	const Coord3D *pos = getObject()->getPosition();
	m_start.Set( pos->x, pos->y, pos->z );
	m_phase = phase;
	m_phaseFrame = TheGameLogic->getFrame();
}

//-------------------------------------------------------------------------------------------------
void SwarmRocketUpdate::moveTo( const Vector3& pos, Vector3 direction )
{
	const Real length = WWMath::Sqrtf( sqr( direction.X ) + sqr( direction.Y ) + sqr( direction.Z ) );
	if (length > 0.001f)
		direction *= 1.0f / length;
	else
		direction = getObject()->getTransformMatrix()->Get_X_Vector();
	Matrix3D transform;
	transform.buildTransformMatrix( pos, direction );
	getObject()->setTransformMatrix( &transform );
}

//-------------------------------------------------------------------------------------------------
void SwarmRocketUpdate::ignite()
{
	const FXPlayerColour colour( getObject() );
	FXList::doFXObj( getSwarmRocketUpdateModuleData()->m_igniteFX, getObject() );
	// It hangs on the object and ends with it, also after a load.
	if (m_exhaust)
		TheParticleSystemManager->createAttachedParticleSystemID( m_exhaust, getObject() );
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime SwarmRocketUpdate::update()
{
	if (m_phase == PHASE_OVER || getObject()->isEffectivelyDead())
	{
		m_decal.clear();
		return UPDATE_SLEEP_FOREVER;
	}

	const SwarmRocketUpdateModuleData *data = getSwarmRocketUpdateModuleData();
	const UnsignedInt now = TheGameLogic->getFrame();
	const Real age = (Real)(now - m_phaseFrame);
	switch (m_phase)
	{
		case PHASE_RISE:
		{
			// The magnets throw it, then only the weight pulls: it gets slower and hangs in the air for a moment.
			const Real t = min( age / max( data->m_riseFrames, 1u ), 1.0f );
			moveTo( m_start + m_direction * (data->m_riseHeight * t * (2.0f - t)), m_direction );
			if (t >= 1.0f)
			{
				setPhase( PHASE_FLY );
				ignite();
			}
			break;
		}

		case PHASE_FLY:
		{
			// A curve that begins in its own direction and ends at rest above its cell
			const Real t = min( age / max( data->m_flyFrames, 1u ), 1.0f );
			const Vector3 way = m_hover - m_start;
			const Vector3 tangent = m_direction * data->m_curve;
			const Real t2 = t * t, t3 = t2 * t;
			Vector3 pos = m_start + tangent * (t3 - 2.0f * t2 + t) + way * (3.0f * t2 - 2.0f * t3);
			const Vector3 speed = tangent * (3.0f * t2 - 4.0f * t + 1.0f) + way * (6.0f * t - 6.0f * t2);
			pos.Z = max( pos.Z, TheTerrainLogic->getGroundHeight( pos.X, pos.Y ) + MinGroundDistance );
			moveTo( pos, speed );
			if (t >= 1.0f)
			{
				setPhase( PHASE_HOVER );
				m_direction = getObject()->getTransformMatrix()->Get_X_Vector();
			}
			break;
		}

		case PHASE_HOVER:
		{
			const Real t = min( age / max( data->m_turnFrames, 1u ), 1.0f );
			const Vector3 way = m_target - m_start;
			const Real length = max( WWMath::Sqrtf( sqr( way.X ) + sqr( way.Y ) + sqr( way.Z ) ), 1.0f );
			moveTo( m_start, m_direction * (1.0f - t) + way * (t / length) );
			if (now >= m_diveFrame)
			{
				setPhase( PHASE_DIVE );
				const FXPlayerColour colour( getObject() );
				FXList::doFXObj( data->m_diveFX, getObject() );
			}
			break;
		}

		case PHASE_DIVE:
		{
			const Real t = min( age / max( data->m_diveFrames, 1u ), 1.0f );
			const Vector3 way = m_target - m_start;
			moveTo( m_start + way * (t * t), way );
			if (t >= 1.0f)
			{
				detonate();
				return UPDATE_SLEEP_FOREVER;
			}
			break;
		}

		default:
			break;
	}

	showEffects();
	return UPDATE_SLEEP_NONE;
}

//-------------------------------------------------------------------------------------------------
void SwarmRocketUpdate::detonate()
{
	Object *obj = getObject();
	m_phase = PHASE_OVER;
	m_decal.clear();
	// A small hot spot is left in the middle of the cell. Once only: twenty-four of them, laid again and again, drown everything in orange.
	if (TheGlobalData->m_useGroundGlow)
		TheGameClient->addGroundGlow( obj->getPosition(), getSwarmRocketUpdateModuleData()->m_cellRadius * 0.5f, getEnergyColour( obj->getIndicatorColor() ) );
	if (m_weapon)
		TheWeaponStore->handleProjectileDetonation( m_weapon, obj, obj->getPosition(), m_extraBonusFlags, TRUE );
	TheGameLogic->destroyObject( obj );
}

//-------------------------------------------------------------------------------------------------
Real SwarmRocketUpdate::projectileGetDamage() const
{
	return m_weapon ? m_weapon->getDetonationDamage( m_extraBonusFlags ) : 0.0f;
}

//-------------------------------------------------------------------------------------------------
void SwarmRocketUpdate::projectileShowDetonation( const Coord3D *pos ) const
{
	const FXPlayerColour colour( getObject() );
	if (m_weapon)
		FXList::doFXPos( m_weapon->getProjectileDetonateFX( getObject()->getVeterancyLevel() ), pos, nullptr, 0.0f, pos );
}

//-------------------------------------------------------------------------------------------------
/** From here on it is only for the eyes: its cell on the ground, brighter the closer it comes. */
void SwarmRocketUpdate::showEffects()
{
	const SwarmRocketUpdateModuleData *data = getSwarmRocketUpdateModuleData();
	const Color colour = getObject()->getIndicatorColor();
	Coord3D cell;
	cell.set( m_target.X, m_target.Y, m_target.Z );
	if (m_decal.isEmpty())
	{
		data->m_cellDecal.createRadiusDecal( cell, data->m_cellRadius, getObject()->getControllingPlayer(), m_decal );
		m_decal.setColor( getEnergyLight( colour, 1.0f, 0.35f ).getAsInt() );
	}
	m_decal.update();
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void SwarmRocketUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void SwarmRocketUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	UpdateModule::xfer( xfer );
	xfer->xferUser( &m_phase, sizeof( m_phase ) );
	xfer->xferUnsignedInt( &m_phaseFrame );
	xfer->xferUnsignedInt( &m_diveFrame );
	xfer->xferObjectID( &m_launcherID );
	for (Vector3 *point : { &m_start, &m_direction, &m_hover, &m_target })
	{
		xfer->xferReal( &point->X );
		xfer->xferReal( &point->Y );
		xfer->xferReal( &point->Z );
	}
	xfer->xferUnsignedInt( &m_extraBonusFlags );

	AsciiString weaponName = m_weapon ? m_weapon->getName() : AsciiString::TheEmptyString;
	xfer->xferAsciiString( &weaponName );
	AsciiString exhaustName = m_exhaust ? m_exhaust->getName() : AsciiString::TheEmptyString;
	xfer->xferAsciiString( &exhaustName );
	if (xfer->getXferMode() == XFER_LOAD)
	{
		m_weapon = weaponName.isEmpty() ? nullptr : TheWeaponStore->findWeaponTemplate( weaponName );
		m_exhaust = exhaustName.isEmpty() ? nullptr : TheParticleSystemManager->findTemplate( exhaustName );
	}
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void SwarmRocketUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
