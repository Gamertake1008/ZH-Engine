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

// FILE: BarrageCannonUpdate.cpp ///////////////////////////////////////////////////////////////////
// Desc:   see BarrageCannonUpdate.h
///////////////////////////////////////////////////////////////////////////////////////////////////

// INCLUDES ///////////////////////////////////////////////////////////////////////////////////////
#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/GameState.h"
#include "Common/Xfer.h"
#include "GameClient/FXList.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/Module/BarrageCannonUpdate.h"
#include "GameLogic/Module/SpecialPowerModule.h"
#include "GameLogic/Module/StrikePathUpdate.h"

//-------------------------------------------------------------------------------------------------
BarrageCannonUpdateModuleData::BarrageCannonUpdateModuleData()
{
	m_turretOffset.zero();
	m_muzzleLength = 0.0f;
	m_turnRate = 0.02f;
	m_pitchRate = 0.01f;
	m_idleAngle = 0.0f;
	m_idlePitch = 0.0f;
	m_readyPitch = 0.0f;
	m_firePitch = 0.0f;
	m_raiseFrames = 0;
	m_firstDelay = 0;
	m_shotDelay = 30;
	m_recoilFrames = 0;
	m_fireFX = nullptr;
}

//-------------------------------------------------------------------------------------------------
/*static*/ void BarrageCannonUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	UpdateModuleData::buildFieldParse(p);

	static const FieldParse dataFieldParse[] =
	{
		{ "ShotObject",			INI::parseAsciiString,					nullptr, offsetof( BarrageCannonUpdateModuleData, m_shotObject ) },
		{ "TurretOffset",		INI::parseCoord3D,							nullptr, offsetof( BarrageCannonUpdateModuleData, m_turretOffset ) },
		{ "MuzzleLength",		INI::parseReal,									nullptr, offsetof( BarrageCannonUpdateModuleData, m_muzzleLength ) },
		{ "TurnRate",				INI::parseAngularVelocityReal,	nullptr, offsetof( BarrageCannonUpdateModuleData, m_turnRate ) },
		{ "PitchRate",			INI::parseAngularVelocityReal,	nullptr, offsetof( BarrageCannonUpdateModuleData, m_pitchRate ) },
		{ "IdleAngle",			INI::parseAngleReal,						nullptr, offsetof( BarrageCannonUpdateModuleData, m_idleAngle ) },
		{ "IdlePitch",			INI::parseAngleReal,						nullptr, offsetof( BarrageCannonUpdateModuleData, m_idlePitch ) },
		{ "ReadyPitch",			INI::parseAngleReal,						nullptr, offsetof( BarrageCannonUpdateModuleData, m_readyPitch ) },
		{ "FirePitch",			INI::parseAngleReal,						nullptr, offsetof( BarrageCannonUpdateModuleData, m_firePitch ) },
		{ "RaiseTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( BarrageCannonUpdateModuleData, m_raiseFrames ) },
		{ "FirstShotDelay",	INI::parseDurationUnsignedInt,	nullptr, offsetof( BarrageCannonUpdateModuleData, m_firstDelay ) },
		{ "ShotDelay",			INI::parseDurationUnsignedInt,	nullptr, offsetof( BarrageCannonUpdateModuleData, m_shotDelay ) },
		{ "RecoilTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( BarrageCannonUpdateModuleData, m_recoilFrames ) },
		{ "FireFX",					INI::parseFXList,								nullptr, offsetof( BarrageCannonUpdateModuleData, m_fireFX ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);
}

//-------------------------------------------------------------------------------------------------
BarrageCannonUpdate::BarrageCannonUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData )
{
	const BarrageCannonUpdateModuleData *d = getBarrageCannonUpdateModuleData();
	for (Int i = 0; i < MAX_SHOTS; ++i)
		m_targets[ i ].zero();
	m_targetCount = 0;
	m_nextTarget = 0;
	m_nextShotFrame = 0;
	m_recoilEndFrame = 0;
	m_angle = d->m_idleAngle;
	m_pitch = d->m_idlePitch;
}

//-------------------------------------------------------------------------------------------------
BarrageCannonUpdate::~BarrageCannonUpdate()
{
}

//-------------------------------------------------------------------------------------------------
BarrageCannonUpdate* BarrageCannonUpdate::find( const Object *obj )
{
	static NameKeyType key = NAMEKEY( "BarrageCannonUpdate" );
	return obj ? (BarrageCannonUpdate *)obj->findUpdateModule( key ) : nullptr;
}

//-------------------------------------------------------------------------------------------------
void BarrageCannonUpdate::startBarrage( const Coord3D *targets, Int count )
{
	m_targetCount = MIN( count, (Int)MAX_SHOTS );
	for (Int i = 0; i < m_targetCount; ++i)
		m_targets[ i ] = targets[ i ];
	m_nextTarget = 0;
	m_nextShotFrame = TheGameLogic->getFrame() + getBarrageCannonUpdateModuleData()->m_firstDelay;
}

//-------------------------------------------------------------------------------------------------
/** Turn value towards goal by at most rate; TRUE when it is there. */
static Bool turnTowards( Real *value, Real goal, Real rate )
{
	const Real diff = normalizeAngle( goal - *value );
	if (WWMath::Fabs( diff ) <= rate)
	{
		*value = normalizeAngle( goal );
		return TRUE;
	}
	*value = normalizeAngle( *value + (diff > 0.0f ? rate : -rate) );
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
void BarrageCannonUpdate::fire( const Coord3D &target )
{
	const BarrageCannonUpdateModuleData *d = getBarrageCannonUpdateModuleData();
	const Object *obj = getObject();
	const Real facing = obj->getOrientation();
	const Coord3D *pos = obj->getPosition();
	const Real reach = Cos( m_pitch ) * d->m_muzzleLength;
	Coord3D muzzle;
	muzzle.x = pos->x + Cos( facing ) * d->m_turretOffset.x - Sin( facing ) * d->m_turretOffset.y + Cos( facing + m_angle ) * reach;
	muzzle.y = pos->y + Sin( facing ) * d->m_turretOffset.x + Cos( facing ) * d->m_turretOffset.y + Sin( facing + m_angle ) * reach;
	muzzle.z = pos->z + d->m_turretOffset.z + Sin( m_pitch ) * d->m_muzzleLength;

	StrikePathUpdate::create( d->m_shotObject, obj, muzzle, target, TRUE );
	if (d->m_fireFX)
	{
		// facing along the barrel, for effects with a direction
		Matrix3D mx( TRUE );
		mx.Set_Translation( Vector3( muzzle.x, muzzle.y, muzzle.z ) );
		mx.Rotate_Z( facing + m_angle );
		mx.Rotate_Y( -m_pitch );
		FXList::doFXPos( d->m_fireFX, &muzzle, &mx, 0.0f, &target );
	}
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime BarrageCannonUpdate::update()
{
	const BarrageCannonUpdateModuleData *d = getBarrageCannonUpdateModuleData();
	Object *obj = getObject();
	const UnsignedInt now = TheGameLogic->getFrame();
	if (obj->isEffectivelyDead() || obj->testStatus( OBJECT_STATUS_UNDER_CONSTRUCTION ))
		return UPDATE_SLEEP_NONE;

	if (m_recoilEndFrame != 0 && now >= m_recoilEndFrame)
	{
		m_recoilEndFrame = 0;
		obj->clearModelConditionState( MODELCONDITION_FIRING_A );
	}

	if (m_nextTarget < m_targetCount)
	{
		const Coord3D &target = m_targets[ m_nextTarget ];
		const Coord3D *pos = obj->getPosition();
		const Real facing = obj->getOrientation();
		const Real px = pos->x + Cos( facing ) * d->m_turretOffset.x - Sin( facing ) * d->m_turretOffset.y;
		const Real py = pos->y + Sin( facing ) * d->m_turretOffset.x + Cos( facing ) * d->m_turretOffset.y;
		const Bool turned = turnTowards( &m_angle, WWMath::Atan2( target.y - py, target.x - px ) - facing, d->m_turnRate );
		const Bool raised = turnTowards( &m_pitch, d->m_firePitch, d->m_pitchRate );
		if (turned && raised && now >= m_nextShotFrame)
		{
			fire( target );
			++m_nextTarget;
			m_nextShotFrame = now + d->m_shotDelay;
			if (d->m_recoilFrames > 0)
			{
				m_recoilEndFrame = now + d->m_recoilFrames;
				obj->setModelConditionState( MODELCONDITION_FIRING_A );
			}
		}
	}
	else if (now >= m_nextShotFrame)
	{
		// the barrel rises shortly before the special power is ready
		Bool ready = FALSE;
		for (BehaviorModule **m = obj->getBehaviorModules(); *m; ++m)
		{
			const SpecialPowerModuleInterface *sp = (*m)->getSpecialPower();
			if (sp && sp->getReadyFrame() < now + d->m_raiseFrames)
				ready = TRUE;
		}
		turnTowards( &m_angle, d->m_idleAngle, d->m_turnRate * 0.5f );
		turnTowards( &m_pitch, ready ? d->m_readyPitch : d->m_idlePitch, d->m_pitchRate * 0.5f );
	}
	return UPDATE_SLEEP_NONE;
}

// ------------------------------------------------------------------------------------------------
void BarrageCannonUpdate::crc( Xfer *xfer )
{
	// extend base class
	UpdateModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void BarrageCannonUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	// extend base class
	UpdateModule::xfer( xfer );

	xfer->xferInt( &m_targetCount );
	if (m_targetCount < 0 || m_targetCount > MAX_SHOTS)
	{
		DEBUG_CRASH(( "BarrageCannonUpdate::xfer - bad target count %d", m_targetCount ));
		throw SC_INVALID_DATA;
	}
	for (Int i = 0; i < m_targetCount; ++i)
		xfer->xferCoord3D( &m_targets[ i ] );
	xfer->xferInt( &m_nextTarget );
	xfer->xferUnsignedInt( &m_nextShotFrame );
	xfer->xferUnsignedInt( &m_recoilEndFrame );
	xfer->xferReal( &m_angle );
	xfer->xferReal( &m_pitch );
}

// ------------------------------------------------------------------------------------------------
void BarrageCannonUpdate::loadPostProcess()
{
	// extend base class
	UpdateModule::loadPostProcess();
}
