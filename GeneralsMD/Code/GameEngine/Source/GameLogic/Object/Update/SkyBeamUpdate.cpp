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


// FILE: SkyBeamUpdate.cpp ////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the beam of the Sonne (General Mercer).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#define DEFINE_DEATH_NAMES

#include "Common/GameAudio.h"
#include "Common/GlobalData.h"
#include "Common/Player.h"
#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameClient/Drawable.h"
#include "GameClient/EnergyColour.h"
#include "GameClient/FXList.h"
#include "GameClient/GameClient.h"
#include "GameClient/View.h"
#include "GameLogic/Dome.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/ObjectIter.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Weapon.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/LaserUpdate.h"
#include "GameLogic/Module/SkyBeamUpdate.h"

constexpr const Real WarnBeamWidth = 0.09f;		///< how much of the full beam shows during the warning
constexpr const Real SkyHeight = 500.0f;		///< so high the beams go, like those of the particle cannon

//-------------------------------------------------------------------------------------------------
SkyBeamUpdateModuleData::SkyBeamUpdateModuleData() :
	m_warnFrames( 2 * LOGICFRAMES_PER_SECOND ),
	m_burnFrames( 10 * LOGICFRAMES_PER_SECOND ),
	m_fadeFrames( LOGICFRAMES_PER_SECOND ),
	m_heatFrames( 6 * LOGICFRAMES_PER_SECOND ),
	m_pulseFrames( LOGICFRAMES_PER_SECOND / 5 ),
	m_minDamagePerSecond( 0.0f ),
	m_maxDamagePerSecond( 0.0f ),
	m_minRadius( 0.0f ),
	m_maxRadius( 0.0f ),
	m_creepSpeed( 0.0f ),
	m_revealRange( 0.0f ),
	m_damageType( DAMAGE_PARTICLE_BEAM ),
	m_deathType( DEATH_LASERED ),
	m_launchFX( nullptr ),
	m_impactFX( nullptr ),
	m_burnFX( nullptr ),
	m_hotFX( nullptr ),
	m_domeFX( nullptr ),
	m_effectFrames( LOGICFRAMES_PER_SECOND / 5 )
{
	m_launchOffset.zero();
}

//-------------------------------------------------------------------------------------------------
/*static*/ void SkyBeamUpdateModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	UpdateModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "WarnTime",						INI::parseDurationUnsignedInt,	nullptr, offsetof( SkyBeamUpdateModuleData, m_warnFrames ) },
		{ "BurnTime",						INI::parseDurationUnsignedInt,	nullptr, offsetof( SkyBeamUpdateModuleData, m_burnFrames ) },
		{ "FadeTime",						INI::parseDurationUnsignedInt,	nullptr, offsetof( SkyBeamUpdateModuleData, m_fadeFrames ) },
		{ "HeatTime",						INI::parseDurationUnsignedInt,	nullptr, offsetof( SkyBeamUpdateModuleData, m_heatFrames ) },
		{ "PulseTime",					INI::parseDurationUnsignedInt,	nullptr, offsetof( SkyBeamUpdateModuleData, m_pulseFrames ) },
		{ "MinDamagePerSecond",	INI::parseReal,									nullptr, offsetof( SkyBeamUpdateModuleData, m_minDamagePerSecond ) },
		{ "MaxDamagePerSecond",	INI::parseReal,									nullptr, offsetof( SkyBeamUpdateModuleData, m_maxDamagePerSecond ) },
		{ "MinRadius",					INI::parseReal,									nullptr, offsetof( SkyBeamUpdateModuleData, m_minRadius ) },
		{ "MaxRadius",					INI::parseReal,									nullptr, offsetof( SkyBeamUpdateModuleData, m_maxRadius ) },
		{ "CreepSpeed",					INI::parseReal,									nullptr, offsetof( SkyBeamUpdateModuleData, m_creepSpeed ) },
		{ "RevealRange",				INI::parseReal,									nullptr, offsetof( SkyBeamUpdateModuleData, m_revealRange ) },
		{ "DamageType",					DamageTypeFlags::parseSingleBitFromINI,	nullptr, offsetof( SkyBeamUpdateModuleData, m_damageType ) },
		{ "DeathType",					INI::parseIndexList,						TheDeathNames, offsetof( SkyBeamUpdateModuleData, m_deathType ) },
		{ "LaunchOffset",				INI::parseCoord3D,							nullptr, offsetof( SkyBeamUpdateModuleData, m_launchOffset ) },
		{ "LaunchBeam",					INI::parseAsciiString,					nullptr, offsetof( SkyBeamUpdateModuleData, m_launchBeamName ) },
		{ "TargetBeam",					INI::parseAsciiString,					nullptr, offsetof( SkyBeamUpdateModuleData, m_targetBeamName ) },
		{ "LaunchFX",						INI::parseFXList,								nullptr, offsetof( SkyBeamUpdateModuleData, m_launchFX ) },
		{ "ImpactFX",						INI::parseFXList,								nullptr, offsetof( SkyBeamUpdateModuleData, m_impactFX ) },
		{ "BurnFX",							INI::parseFXList,								nullptr, offsetof( SkyBeamUpdateModuleData, m_burnFX ) },
		{ "HotFX",							INI::parseFXList,								nullptr, offsetof( SkyBeamUpdateModuleData, m_hotFX ) },
		{ "DomeFX",							INI::parseFXList,								nullptr, offsetof( SkyBeamUpdateModuleData, m_domeFX ) },
		{ "EffectTime",					INI::parseDurationUnsignedInt,	nullptr, offsetof( SkyBeamUpdateModuleData, m_effectFrames ) },
		{ "BurnSound",					INI::parseAudioEventRTS,				nullptr, offsetof( SkyBeamUpdateModuleData, m_burnSound ) },
		{ "WarnDecal",					RadiusDecalTemplate::parseRadiusDecalTemplate,	nullptr, offsetof( SkyBeamUpdateModuleData, m_decalTemplate ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
SkyBeamUpdate::SkyBeamUpdate( Thing *thing, const ModuleData *moduleData ) : UpdateModule( thing, moduleData ),
	m_phase( PHASE_WARN ),
	m_phaseFrame( TheGameLogic->getFrame() ),
	m_launcherID( INVALID_ID ),
	m_heat( 0.0f ),
	m_domeHeight( 0.0f ),
	m_launchBeamID( INVALID_DRAWABLE_ID ),
	m_targetBeamID( INVALID_DRAWABLE_ID ),
	m_soundHandle( 0 )
{
	m_launchPos.zero();
	m_targetPos.zero();
}

//-------------------------------------------------------------------------------------------------
SkyBeamUpdate::~SkyBeamUpdate()
{
}

//-------------------------------------------------------------------------------------------------
void SkyBeamUpdate::onDelete()
{
	if (Object *launcher = TheGameLogic->findObjectByID( m_launcherID ))
		launcher->clearModelConditionState( MODELCONDITION_USER_1 );
	removeEffects();
}

//-------------------------------------------------------------------------------------------------
void SkyBeamUpdate::projectileLaunchAtObjectOrPosition( const Object *victim, const Coord3D *victimPos, const Object *launcher, WeaponSlotType wslot, Int specificBarrelToUse, const WeaponTemplate *detWeap, const ParticleSystemTemplate *exhaustSysOverride )
{
	m_launcherID = launcher->getID();
	m_targetPos = victim ? *victim->getPosition() : *victimPos;
	m_targetPos.z = TheTerrainLogic->getGroundHeight( m_targetPos.x, m_targetPos.y );
	getObject()->setPosition( &m_targetPos );
	if (launcher->getIndicatorColor() != getObject()->getIndicatorColor())
		getObject()->setCustomIndicatorColor( launcher->getIndicatorColor() );

	Vector3 pos;
	const Coord3D& offset = getSkyBeamUpdateModuleData()->m_launchOffset;
	launcher->getTransformMatrix()->mulVector3( Vector3( offset.x, offset.y, offset.z ), pos );
	m_launchPos.set( pos.X, pos.Y, pos.Z );

	if (Object *shooter = TheGameLogic->findObjectByID( m_launcherID ))
		shooter->setModelConditionState( MODELCONDITION_USER_1 );
	setPhase( PHASE_WARN );
}

//-------------------------------------------------------------------------------------------------
void SkyBeamUpdate::setPhase( Phase phase )
{
	m_phase = phase;
	m_phaseFrame = TheGameLogic->getFrame();
	if (phase == PHASE_FADE)
	{
		if (Object *launcher = TheGameLogic->findObjectByID( m_launcherID ))
			launcher->clearModelConditionState( MODELCONDITION_USER_1 );
	}
}

//-------------------------------------------------------------------------------------------------
/** It ends at once when he is gone, packs up, is out of order or fights for somebody else. */
Bool SkyBeamUpdate::isLauncherReady( const Object *launcher ) const
{
	if (!launcher || launcher->isEffectivelyDead() || launcher->isDisabled() || !launcher->testStatus( OBJECT_STATUS_DEPLOYED )
		|| launcher->getControllingPlayer() != getObject()->getControllingPlayer())
		return FALSE;
	const Weapon *weapon = launcher->getCurrentWeapon();
	return weapon && weapon->getJammedUntil() <= TheGameLogic->getFrame();
}

//-------------------------------------------------------------------------------------------------
Bool SkyBeamUpdate::creep( const Object *launcher )
{
	const Real step = getSkyBeamUpdateModuleData()->m_creepSpeed / LOGICFRAMES_PER_SECOND;
	const AIUpdateInterface *ai = launcher->getAIUpdateInterface();
	if (step <= 0.0f || !ai)
		return FALSE;

	const Object *victim = ai->getCurrentVictim();
	const Coord3D *goal = victim ? victim->getPosition() : ai->getCurrentVictimPos();
	if (!goal)
		return FALSE;

	const Real dx = goal->x - m_targetPos.x, dy = goal->y - m_targetPos.y;
	const Real distance = WWMath::Sqrtf( sqr( dx ) + sqr( dy ) );
	if (distance < 0.1f)
		return FALSE;

	const Real part = min( step / distance, 1.0f );
	Coord3D next;
	next.x = m_targetPos.x + dx * part;
	next.y = m_targetPos.y + dy * part;
	next.z = TheTerrainLogic->getGroundHeight( next.x, next.y );
	const Weapon *weapon = launcher->getCurrentWeapon();
	if (!weapon->isWithinAttackRange( launcher, &next ) || weapon->isTooClose( launcher, &next ))
		return FALSE;

	m_targetPos = next;
	getObject()->setPosition( &m_targetPos );
	return TRUE;
}

//-------------------------------------------------------------------------------------------------
void SkyBeamUpdate::burn( const Object *launcher )
{
	const SkyBeamUpdateModuleData *data = getSkyBeamUpdateModuleData();

	WeaponBonus bonus;
	if (TheGlobalData->m_weaponBonusSet)
		TheGlobalData->m_weaponBonusSet->appendBonuses( launcher->getWeaponBonusCondition(), bonus );
	const Real damage = getStrength( data->m_minDamagePerSecond, data->m_maxDamagePerSecond ) * bonus.getField( WeaponBonus::DAMAGE )
		* data->m_pulseFrames / LOGICFRAMES_PER_SECOND;

	DamageInfo damageInfo;
	damageInfo.in.m_amount = damage;
	damageInfo.in.m_sourceID = m_launcherID;
	damageInfo.in.m_sourcePlayerMask = launcher->getControllingPlayer()->getPlayerMask();
	damageInfo.in.m_damageType = data->m_damageType;
	damageInfo.in.m_deathType = data->m_deathType;

	m_domeHeight = 0.0f;
	// Where the shooter stands counts: the beam itself is always right on the target, so inside the dome.
	if (TheDomes)
		TheDomes->stopsBeam( launcher, &m_targetPos, damage, &m_domeHeight );

	PartitionFilterAlive filterAlive;
	PartitionFilter *filters[] = { &filterAlive, nullptr };
	ObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( &m_targetPos, getStrength( data->m_minRadius, data->m_maxRadius ), FROM_BOUNDINGSPHERE_2D, filters );
	MemoryPoolObjectHolder hold( iter );
	for (Object *obj = iter->first(); obj; obj = iter->next())
	{
		if (obj == getObject() || (TheDomes && TheDomes->blocksDamage( launcher, obj, FALSE, damage )))
			continue;
		if (BodyModuleInterface *body = obj->getBodyModule())
			body->attemptDamage( &damageInfo );
	}
}

//-------------------------------------------------------------------------------------------------
UpdateSleepTime SkyBeamUpdate::update()
{
	const SkyBeamUpdateModuleData *data = getSkyBeamUpdateModuleData();
	const UnsignedInt now = TheGameLogic->getFrame();
	const Object *launcher = TheGameLogic->findObjectByID( m_launcherID );

	if (m_phase != PHASE_FADE && !isLauncherReady( launcher ))
		setPhase( PHASE_FADE );
	else if (m_phase == PHASE_WARN && now >= m_phaseFrame + data->m_warnFrames)
		setPhase( PHASE_BURN );
	else if (m_phase == PHASE_BURN && now >= m_phaseFrame + data->m_burnFrames)
		setPhase( PHASE_FADE );
	else if (m_phase == PHASE_FADE && now >= m_phaseFrame + data->m_fadeFrames)
	{
		TheGameLogic->destroyObject( getObject() );
		return UPDATE_SLEEP_FOREVER;
	}

	if (m_phase == PHASE_BURN)
	{
		const Real change = 1.0f / max( data->m_heatFrames, 1u );
		m_heat = clamp( 0.0f, creep( launcher ) ? m_heat - change : m_heat + change, 1.0f );
		if ((now - m_phaseFrame) % max( data->m_pulseFrames, 1u ) == 0)
		{
			burn( launcher );
			if (data->m_revealRange > 0.0f)
			{
				const PlayerMaskType mask = launcher->getControllingPlayer()->getPlayerMask();
				ThePartitionManager->doShroudReveal( m_targetPos.x, m_targetPos.y, data->m_revealRange, mask );
				ThePartitionManager->undoShroudReveal( m_targetPos.x, m_targetPos.y, data->m_revealRange, mask );
			}
		}
	}

	showBeams();
	showEffects();
	return UPDATE_SLEEP_NONE;
}

//-------------------------------------------------------------------------------------------------
/** From here on it is only for the eyes and ears. */
void SkyBeamUpdate::showBeams()
{
	const SkyBeamUpdateModuleData *data = getSkyBeamUpdateModuleData();
	const UnsignedInt age = TheGameLogic->getFrame() - m_phaseFrame;

	Real launchWidth = 1.0f, targetWidth = 0.0f;
	if (m_phase == PHASE_WARN)
	{
		launchWidth = min( (Real)age / (LOGICFRAMES_PER_SECOND / 2), 1.0f );
		targetWidth = WarnBeamWidth * launchWidth;	// a needle of light shows from far away where it will come down
	}
	else
	{
		targetWidth = getStrength( data->m_minRadius / data->m_maxRadius, 1.0f );
		if (m_phase == PHASE_FADE)
		{
			launchWidth = 1.0f - (Real)age / max( data->m_fadeFrames, 1u );
			targetWidth = m_targetBeamID == INVALID_DRAWABLE_ID ? 0.0f : targetWidth * launchWidth;
		}
		else
			targetWidth *= min( (Real)(age + 1) / 4, 1.0f );
	}
	const Real flicker = GameClientRandomValueReal( 0.92f, 1.0f );

	Coord3D top = m_launchPos;
	top.z += SkyHeight;
	showBeam( &m_launchBeamID, data->m_launchBeamName, top, m_launchPos, launchWidth * flicker );
	if (targetWidth > 0.0f)
	{
		Coord3D bottom = m_targetPos;
		top = m_targetPos;
		top.z += SkyHeight;
		bottom.z = max( bottom.z, m_domeHeight );
		showBeam( &m_targetBeamID, data->m_targetBeamName, top, bottom, targetWidth * flicker );
	}
}

//-------------------------------------------------------------------------------------------------
void SkyBeamUpdate::showBeam( DrawableID *id, const AsciiString& name, const Coord3D& top, const Coord3D& bottom, Real width )
{
	Drawable *beam = TheGameClient->findDrawableByID( *id );
	if (!beam)
	{
		const ThingTemplate *thing = TheThingFactory->findTemplate( name );
		beam = thing ? TheThingFactory->newDrawable( thing ) : nullptr;
		if (!beam)
			return;
		*id = beam->getID();
	}
	static const NameKeyType key_LaserUpdate = NAMEKEY( "LaserUpdate" );
	if (LaserUpdate *laser = (LaserUpdate *)beam->findClientUpdateModule( key_LaserUpdate ))
	{
		laser->setColourSource( getObject() );
		laser->setWidthScale( width );
		laser->initLaser( nullptr, nullptr, &top, &bottom, "" );
	}
}

//-------------------------------------------------------------------------------------------------
void SkyBeamUpdate::showEffects()
{
	const SkyBeamUpdateModuleData *data = getSkyBeamUpdateModuleData();
	const UnsignedInt now = TheGameLogic->getFrame();

	if (m_phase == PHASE_FADE)
	{
		m_decal.clear();
		if (m_soundHandle)
			TheAudio->removeAudioEvent( m_soundHandle );
		m_soundHandle = 0;
		return;
	}

	if (m_decal.isEmpty())
	{
		data->m_decalTemplate.createRadiusDecal( m_targetPos, data->m_maxRadius, getObject()->getControllingPlayer(), m_decal );
		m_decal.setColor( getEnergyLight( getObject()->getIndicatorColor(), 1.0f, 0.35f ).getAsInt() );
	}
	m_decal.setPosition( m_targetPos );
	m_decal.update();

	const FXPlayerColour colour( getObject() );
	const Bool isTime = (now - m_phaseFrame) % max( data->m_effectFrames, 1u ) == 0;
	if (isTime)
		FXList::doFXPos( data->m_launchFX, &m_launchPos );
	const RGBColor light = getEnergyColour( getObject()->getIndicatorColor() );
	if (m_phase != PHASE_BURN)
	{
		if (TheGlobalData->m_useGroundGlow)
			TheGameClient->addGroundGlow( &m_targetPos, data->m_minRadius, light );
		return;
	}

	if (!m_soundHandle && data->m_burnSound.getEventName().isNotEmpty())
	{
		AudioEventRTS sound = data->m_burnSound;
		sound.setObjectID( getObject()->getID() );
		m_soundHandle = TheAudio->addAudioEvent( &sound );
	}

	const Bool isStopped = m_domeHeight > m_targetPos.z;
	Coord3D end = m_targetPos;
	end.z = max( end.z, m_domeHeight );
	const Real radius = getStrength( data->m_minRadius, data->m_maxRadius );
	if (TheGlobalData->m_useGroundGlow && !isStopped)
		TheGameClient->addGroundGlow( &m_targetPos, radius, light );
	if (TheGlobalData->m_useLensFlare && TheTacticalView)
		TheTacticalView->addLensFlare( &end, getStrength( 0.35f, 0.9f ), light );
	if (now == m_phaseFrame && !isStopped)
		FXList::doFXPos( data->m_impactFX, &m_targetPos );
	if (isTime)
	{
		FXList::doFXPos( isStopped ? data->m_domeFX : m_heat > 0.75f && data->m_hotFX ? data->m_hotFX : data->m_burnFX, &end );
		if (!isStopped)
			TheGameClient->addScorch( &m_targetPos, radius, (Scorches)GameClientRandomValue( SCORCH_1, SCORCH_4 ) );
	}
}

//-------------------------------------------------------------------------------------------------
void SkyBeamUpdate::removeEffects()
{
	for (DrawableID *id : { &m_launchBeamID, &m_targetBeamID })
	{
		if (Drawable *beam = TheGameClient->findDrawableByID( *id ))
			TheGameClient->destroyDrawable( beam );
		*id = INVALID_DRAWABLE_ID;
	}
	m_decal.clear();
	if (m_soundHandle)
		TheAudio->removeAudioEvent( m_soundHandle );
	m_soundHandle = 0;
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void SkyBeamUpdate::crc( Xfer *xfer )
{
	UpdateModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void SkyBeamUpdate::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	UpdateModule::xfer( xfer );
	xfer->xferUser( &m_phase, sizeof( m_phase ) );
	xfer->xferUnsignedInt( &m_phaseFrame );
	xfer->xferObjectID( &m_launcherID );
	xfer->xferCoord3D( &m_launchPos );
	xfer->xferCoord3D( &m_targetPos );
	xfer->xferReal( &m_heat );
	xfer->xferReal( &m_domeHeight );
	xfer->xferDrawableID( &m_launchBeamID );
	xfer->xferDrawableID( &m_targetBeamID );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void SkyBeamUpdate::loadPostProcess()
{
	UpdateModule::loadPostProcess();
}
