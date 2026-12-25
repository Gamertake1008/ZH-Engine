// FILE: MercerSpecialPower.cpp ///////////////////////////////////////////////////////////////////
// Judgement 25/12/2026: see MercerSpecialPower.h
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/BuildAssistant.h"
#include "Common/Player.h"
#include "Common/SpecialPower.h"
#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameClient/FXList.h"
#include "GameClient/GameText.h"
#include "GameClient/InGameUI.h"
#include "GameLogic/Dome.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/MercerSpecialPower.h"
#include "GameLogic/Object.h"
#include "GameLogic/ObjectCreationList.h"
#include "GameLogic/ObjectIter.h"
#include "GameLogic/PartitionManager.h"

static const char *const MercerActionNames[] = { "CHARGE_SHIELDS", "RECALL", "SHUTDOWN", "FORTRESS", "RADIO_SILENCE", "TURRET", nullptr };
static_assert(ARRAY_SIZE(MercerActionNames) == MERCER_ACTION_COUNT + 1, "Incorrect array size");

//-------------------------------------------------------------------------------------------------
MercerSpecialPowerModuleData::MercerSpecialPowerModuleData() :
	m_action(MERCER_CHARGE_SHIELDS),
	m_frames(0),
	m_fx(nullptr),
	m_targetFX(nullptr),
	m_ocl(nullptr)
{
}

//-------------------------------------------------------------------------------------------------
static void parseLevel( INI *ini, void * /*instance*/, void *store, const void * /*userData*/ )
{
	MercerSpecialPowerModuleData::Level level;
	level.science = SCIENCE_INVALID;
	const char *science = ini->getNextToken();
	if (stricmp( science, "NONE" ) != 0)
		level.science = INI::scanScience( science );
	const char *value = ini->getNextToken();
	level.value = strchr( value, '%' ) ? INI::scanPercentToReal( value ) : INI::scanReal( value );
	level.radius = INI::scanReal( ini->getNextToken() );
	((std::vector<MercerSpecialPowerModuleData::Level> *)store)->push_back( level );
}

//-------------------------------------------------------------------------------------------------
/*static*/ void MercerSpecialPowerModuleData::buildFieldParse( MultiIniFieldParse& p )
{
	SpecialPowerModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "Action",						INI::parseIndexList,						MercerActionNames,	offsetof( MercerSpecialPowerModuleData, m_action ) },
		{ "Level",						parseLevel,											nullptr, offsetof( MercerSpecialPowerModuleData, m_levels ) },
		{ "Duration",					INI::parseDurationUnsignedInt,	nullptr, offsetof( MercerSpecialPowerModuleData, m_frames ) },
		{ "FX",								INI::parseFXList,								nullptr, offsetof( MercerSpecialPowerModuleData, m_fx ) },
		{ "TargetFX",					INI::parseFXList,								nullptr, offsetof( MercerSpecialPowerModuleData, m_targetFX ) },
		{ "OCL",							INI::parseObjectCreationList,		nullptr, offsetof( MercerSpecialPowerModuleData, m_ocl ) },
		{ "ReferenceObject",	INI::parseAsciiString,					nullptr, offsetof( MercerSpecialPowerModuleData, m_referenceName ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add( dataFieldParse );
}

//-------------------------------------------------------------------------------------------------
MercerSpecialPower::MercerSpecialPower( Thing *thing, const ModuleData *moduleData ) : SpecialPowerModule( thing, moduleData )
{
}

//-------------------------------------------------------------------------------------------------
MercerSpecialPower::~MercerSpecialPower()
{
}

//-------------------------------------------------------------------------------------------------
const MercerSpecialPowerModuleData::Level& MercerSpecialPower::getLevel() const
{
	static const MercerSpecialPowerModuleData::Level none = { SCIENCE_INVALID, 0.0f, 0.0f };
	const Player *player = getObject()->getControllingPlayer();
	const MercerSpecialPowerModuleData::Level *best = &none;
	for (const MercerSpecialPowerModuleData::Level& level : getMercerSpecialPowerModuleData()->m_levels)
		if (level.science == SCIENCE_INVALID || (player && player->hasScience( level.science )))
			best = &level;
	return *best;
}

//-------------------------------------------------------------------------------------------------
const ThingTemplate* MercerSpecialPower::getReferenceThingTemplate() const
{
	const AsciiString& name = getMercerSpecialPowerModuleData()->m_referenceName;
	return name.isEmpty() ? nullptr : TheThingFactory->findTemplate( name );
}

//-------------------------------------------------------------------------------------------------
Bool MercerSpecialPower::isLocationAllowed( const Coord3D *loc ) const
{
	const ThingTemplate *thing = getReferenceThingTemplate();
	if (thing == nullptr)
		return TRUE;
	return TheBuildAssistant->isLocationLegalToBuild( loc, thing, thing->getPlacementViewAngle(),
		BuildAssistant::TERRAIN_RESTRICTIONS | BuildAssistant::NO_OBJECT_OVERLAP | BuildAssistant::SHROUD_REVEALED | BuildAssistant::IGNORE_STEALTHED,
		getObject(), nullptr ) == LBC_OK;
}

//-------------------------------------------------------------------------------------------------
Bool MercerSpecialPower::isTarget( const Object *obj ) const
{
	if (obj->isEffectivelyDead() || obj->isDestroyed() || obj->testStatus( OBJECT_STATUS_UNDER_CONSTRUCTION ))
		return FALSE;
	const Player *player = getObject()->getControllingPlayer();
	switch (getMercerSpecialPowerModuleData()->m_action)
	{
		case MERCER_CHARGE_SHIELDS:
			return obj->getControllingPlayer() == player && obj->getBodyModule() && obj->getBodyModule()->canChargeShield();
		case MERCER_RECALL:
			return obj->getControllingPlayer() == player && obj->getAI() && !obj->isContained() && !obj->isKindOf( KINDOF_IMMOBILE )
				&& (obj->isKindOf( KINDOF_VEHICLE ) || obj->isKindOf( KINDOF_INFANTRY )) && !obj->isKindOf( KINDOF_AIRCRAFT )
				&& !obj->isKindOf( KINDOF_PROJECTILE ) && !obj->isAirborneTarget() && !obj->isDisabledByType( DISABLED_HELD );
		case MERCER_SHUTDOWN:
			return obj->isKindOf( KINDOF_STRUCTURE ) && obj->isFactionStructure() && player->getRelationship( obj->getTeam() ) == ENEMIES
				&& !(TheDomes && TheDomes->covers( player, obj ));
		default:
			return FALSE;
	}
}

//-------------------------------------------------------------------------------------------------
/** The closest ones first, the same order on all computers. */
void MercerSpecialPower::findTargets( const Coord3D *loc, std::vector<Object *>& targets ) const
{
	ObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( loc, getLevel().radius, FROM_CENTER_2D );
	MemoryPoolObjectHolder hold( iter );
	for (Object *obj = iter->first(); obj; obj = iter->next())
		if (isTarget( obj ))
			targets.push_back( obj );
	const Coord3D middle = *loc;
	std::sort( targets.begin(), targets.end(), [&middle]( const Object *a, const Object *b )
	{
		const Real da = sqr( a->getPosition()->x - middle.x ) + sqr( a->getPosition()->y - middle.y );
		const Real db = sqr( b->getPosition()->x - middle.x ) + sqr( b->getPosition()->y - middle.y );
		return da != db ? da < db : a->getID() < b->getID();
	} );
}

//-------------------------------------------------------------------------------------------------
void MercerSpecialPower::callHome( Object *obj ) const
{
	const Object *home = getObject();
	FindPositionOptions options;
	options.minRadius = home->getGeometryInfo().getBoundingCircleRadius() + obj->getGeometryInfo().getBoundingCircleRadius() + 5.0f;
	options.maxRadius = options.minRadius + 200.0f;
	options.startAngle = home->getOrientation();
	options.flags = FPF_CLEAR_CELLS_ONLY;
	Coord3D end;
	if (!ThePartitionManager->findPositionAround( home->getPosition(), &options, &end ))
		return;
	const FXList *fx = getMercerSpecialPowerModuleData()->m_targetFX;
	FXList::doFXObj( fx, obj );
	obj->getAI()->aiIdle( CMD_FROM_AI );
	obj->setLayer( LAYER_GROUND );
	obj->setPosition( &end );
	FXList::doFXObj( fx, obj );
}

//-------------------------------------------------------------------------------------------------
void MercerSpecialPower::doSpecialPower( UnsignedInt commandOptions )
{
	const MercerSpecialPowerModuleData *data = getMercerSpecialPowerModuleData();
	if (data->m_action != MERCER_FORTRESS || !canDoSpecialPower())
		return;

	const FXPlayerColour playerColour( getObject() );
	SpecialPowerModule::doSpecialPower( commandOptions );
	Player *player = getObject()->getControllingPlayer();
	player->startFortress( getLevel().value, data->m_frames );
	for (Object *obj = TheGameLogic->getFirstObject(); obj; obj = obj->getNextObject())
		if (obj->getControllingPlayer() == player && obj->isKindOf( KINDOF_STRUCTURE ) && !obj->isEffectivelyDead() && !obj->testStatus( OBJECT_STATUS_UNDER_CONSTRUCTION ))
			FXList::doFXObj( data->m_targetFX, obj );
}

//-------------------------------------------------------------------------------------------------
void MercerSpecialPower::doSpecialPowerAtObject( Object *obj, UnsignedInt commandOptions )
{
	const MercerSpecialPowerModuleData *data = getMercerSpecialPowerModuleData();
	if (data->m_action != MERCER_RADIO_SILENCE || !canDoSpecialPower() || obj == nullptr)
		return;
	Player *victim = obj->getControllingPlayer();
	if (victim == nullptr || getObject()->getControllingPlayer()->getRelationship( obj->getTeam() ) != ENEMIES)
		return;

	const FXPlayerColour playerColour( getObject() );
	SpecialPowerModule::doSpecialPowerAtObject( obj, commandOptions );
	const Int seconds = REAL_TO_INT( getLevel().value );
	victim->silenceRadar( seconds * LOGICFRAMES_PER_SECOND );
	FXList::doFXObj( data->m_targetFX, obj );
	if (victim->isLocalPlayer())
	{
		UnicodeString text;
		text.format( TheGameText->fetch( "MESSAGE:JudgementRadioSilence" ), seconds );
		TheInGameUI->message( text );
	}
}

//-------------------------------------------------------------------------------------------------
void MercerSpecialPower::doSpecialPowerAtLocation( const Coord3D *loc, Real angle, UnsignedInt commandOptions )
{
	const MercerSpecialPowerModuleData *data = getMercerSpecialPowerModuleData();
	if (!canDoSpecialPower() || loc == nullptr)
		return;

	if (data->m_action == MERCER_FORTRESS)
	{
		// from a script: the place does not matter
		doSpecialPower( commandOptions );
		return;
	}
	if (data->m_action == MERCER_RADIO_SILENCE)
	{
		// from a script: whoever owns the enemy structure closest to there
		PartitionFilterRelationship enemies( getObject(), PartitionFilterRelationship::ALLOW_ENEMIES );
		PartitionFilterAcceptByKindOf structures( MAKE_KINDOF_MASK( KINDOF_STRUCTURE ), KINDOFMASK_NONE );
		PartitionFilterAlive alive;
		PartitionFilter *filters[] = { &enemies, &structures, &alive, nullptr };
		Object *closest = ThePartitionManager->getClosestObject( loc, 500.0f, FROM_CENTER_2D, filters );
		if (closest)
			doSpecialPowerAtObject( closest, commandOptions );
		return;
	}

	std::vector<Object *> targets;
	if (data->m_action == MERCER_TURRET)
	{
		if (!isLocationAllowed( loc ))
			return;
	}
	else
	{
		findTargets( loc, targets );
		// Nothing to do there: it stays ready.
		if (targets.empty())
			return;
	}

	const FXPlayerColour playerColour( getObject() );
	const Coord3D place = *loc;
	SpecialPowerModule::doSpecialPowerAtLocation( loc, angle, commandOptions );
	FXList::doFXPos( data->m_fx, &place );

	const MercerSpecialPowerModuleData::Level level = getLevel();
	Int count = 0;
	for (Object *obj : targets)
	{
		switch (data->m_action)
		{
			case MERCER_CHARGE_SHIELDS:
				obj->getBodyModule()->chargeShield( level.value );
				FXList::doFXObj( data->m_targetFX, obj );
				break;
			case MERCER_RECALL:
				if (count < REAL_TO_INT( level.value ))
					callHome( obj );
				break;
			case MERCER_SHUTDOWN:
				obj->setDisabledUntil( DISABLED_HACKED, TheGameLogic->getFrame() + REAL_TO_INT( level.value * LOGICFRAMES_PER_SECOND ) );
				FXList::doFXObj( data->m_targetFX, obj );
				break;
		}
		++count;
	}
	if (data->m_action == MERCER_TURRET)
		ObjectCreationList::create( data->m_ocl, getObject(), &place, &place, INVALID_ANGLE );
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void MercerSpecialPower::crc( Xfer *xfer )
{
	SpecialPowerModule::crc( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void MercerSpecialPower::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );
	SpecialPowerModule::xfer( xfer );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void MercerSpecialPower::loadPostProcess()
{
	SpecialPowerModule::loadPostProcess();
}
