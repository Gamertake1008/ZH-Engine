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

// FILE: OCLSpecialPower.cpp //////////////////////////////////////////////////////////////////////
// Author: Colin Day, April 2002
// Desc:   Special powers that are driven by object creation lists
///////////////////////////////////////////////////////////////////////////////////////////////////

// USER INCLUDES //////////////////////////////////////////////////////////////////////////////////
#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Player.h"
#include "Common/RandomValue.h"
#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/ObjectCreationList.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Weapon.h"
#include "GameLogic/Module/OCLSpecialPower.h"
#include "GameLogic/Module/NeutronMissileUpdate.h"
#include "GameLogic/Module/BarrageCannonUpdate.h"
#include "GameLogic/Module/StrikePathUpdate.h"

///////////////////////////////////////////////////////////////////////////////////////////////////
// MODULE DATA ////////////////////////////////////////////////////////////////////////////////////
///////////////////////////////////////////////////////////////////////////////////////////////////


enum
{
	CREATE_ABOVE_LOCATION_HEIGHT = 300,
	MAX_ADJUST_RADIUS = 500
};

static const char* const TheOCLCreateLocTypeNames[] =
{
	"CREATE_AT_EDGE_NEAR_SOURCE",
	"CREATE_AT_EDGE_NEAR_TARGET",
	"CREATE_AT_LOCATION",
	"USE_OWNER_OBJECT",
	"CREATE_ABOVE_LOCATION",
	"CREATE_AT_EDGE_FARTHEST_FROM_TARGET",
	nullptr
};
static_assert(ARRAY_SIZE(TheOCLCreateLocTypeNames) == OCL_CREATE_LOC_COUNT + 1, "Incorrect array size");

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
OCLSpecialPowerModuleData::OCLSpecialPowerModuleData()
{
	m_defaultOCL = nullptr;
	m_upgradeOCL.clear();
	m_createLoc = CREATE_AT_EDGE_NEAR_SOURCE;
	m_isOCLAdjustPositionToPassable = FALSE;
	m_mirvTargets = 0;
	m_mirvRadius = 0.0f;
	m_mirvOCL = nullptr;
	m_mirvMarkRadius = 0.0f;
	m_mirvSplit = FALSE;
	m_strikeLines = 1;
	m_strikeSpacing = 0.0f;
	m_strikeDelay = 0;
	m_driveToTarget = FALSE;
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
static void parseOCLUpgradePair( INI* ini, void * /*instance*/, void *store, const void* /*userData*/ )
{
	OCLSpecialPowerModuleData::Upgrades up;

	INI::parseScience(ini, nullptr, &up.m_science, nullptr);
	INI::parseObjectCreationList(ini, nullptr, &up.m_ocl, nullptr);

	std::vector<OCLSpecialPowerModuleData::Upgrades>* s = (std::vector<OCLSpecialPowerModuleData::Upgrades>*)store;
	s->push_back(up);
}

//-------------------------------------------------------------------------------------------------
static void parseUpgradeStrike( INI* ini, void * /*instance*/, void *store, const void* /*userData*/ )
{
	std::pair<ScienceType, AsciiString> strike;
	INI::parseScience( ini, nullptr, &strike.first, nullptr );
	INI::parseAsciiString( ini, nullptr, &strike.second, nullptr );
	((std::vector< std::pair<ScienceType, AsciiString> > *)store)->push_back( strike );
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
/* static */ void OCLSpecialPowerModuleData::buildFieldParse(MultiIniFieldParse& p)
{
	SpecialPowerModuleData::buildFieldParse( p );

	static const FieldParse dataFieldParse[] =
	{
		{ "UpgradeOCL", parseOCLUpgradePair, nullptr, offsetof( OCLSpecialPowerModuleData, m_upgradeOCL ) },
		{ "OCL", INI::parseObjectCreationList, nullptr, offsetof( OCLSpecialPowerModuleData, m_defaultOCL ) },
		{ "CreateLocation", INI::parseIndexList, TheOCLCreateLocTypeNames, offsetof( OCLSpecialPowerModuleData, m_createLoc ) },
		{ "ReferenceObject", INI::parseAsciiString, nullptr, offsetof( OCLSpecialPowerModuleData, m_referenceThingName ) },
		{ "OCLAdjustPositionToPassable", INI::parseBool, nullptr, offsetof( OCLSpecialPowerModuleData, m_isOCLAdjustPositionToPassable ) },
		{ "MirvTargets", INI::parseInt, nullptr, offsetof( OCLSpecialPowerModuleData, m_mirvTargets ) },
		{ "MirvRadius", INI::parseReal, nullptr, offsetof( OCLSpecialPowerModuleData, m_mirvRadius ) },
		{ "MirvOCL", INI::parseObjectCreationList, nullptr, offsetof( OCLSpecialPowerModuleData, m_mirvOCL ) },
		{ "MirvMarkRadius", INI::parseReal, nullptr, offsetof( OCLSpecialPowerModuleData, m_mirvMarkRadius ) },
		{ "StrikeObject", INI::parseAsciiString, nullptr, offsetof( OCLSpecialPowerModuleData, m_strikeObject ) },
		{ "UpgradeStrikeObject", parseUpgradeStrike, nullptr, offsetof( OCLSpecialPowerModuleData, m_upgradeStrike ) },
		{ "StrikeLines", INI::parseInt, nullptr, offsetof( OCLSpecialPowerModuleData, m_strikeLines ) },
		{ "StrikeSpacing", INI::parseReal, nullptr, offsetof( OCLSpecialPowerModuleData, m_strikeSpacing ) },
		{ "StrikeDelay", INI::parseDurationUnsignedInt, nullptr, offsetof( OCLSpecialPowerModuleData, m_strikeDelay ) },
		{ "DriveToTarget", INI::parseBool, nullptr, offsetof( OCLSpecialPowerModuleData, m_driveToTarget ) },
		{ "MirvSplit", INI::parseBool, nullptr, offsetof( OCLSpecialPowerModuleData, m_mirvSplit ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	p.add(dataFieldParse);

}

///////////////////////////////////////////////////////////////////////////////////////////////////
// MODULE /////////////////////////////////////////////////////////////////////////////////////////
///////////////////////////////////////////////////////////////////////////////////////////////////

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
OCLSpecialPower::OCLSpecialPower( Thing *thing, const ModuleData *moduleData )
							 : SpecialPowerModule( thing, moduleData )
{

}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
const ObjectCreationList* OCLSpecialPower::findOCL() const
{
	const OCLSpecialPowerModuleData* d = getOCLSpecialPowerModuleData();
	const Player* controller = getObject()->getControllingPlayer();
	if (controller != nullptr)
	{
		for (std::vector<OCLSpecialPowerModuleData::Upgrades>::const_iterator it = d->m_upgradeOCL.begin();
					it != d->m_upgradeOCL.end();
					++it)
		{
			if (controller->hasScience(it->m_science))
				return it->m_ocl;
		}
	}
	return d->m_defaultOCL;
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
OCLSpecialPower::~OCLSpecialPower()
{

}

//-------------------------------------------------------------------------------------------------
/** Execute the power */
//-------------------------------------------------------------------------------------------------
void OCLSpecialPower::doSpecialPowerAtLocation( const Coord3D *loc, Real angle, UnsignedInt commandOptions )
{
	if (!canDoSpecialPower())
		return;

	// sanity
	if( loc == nullptr )
		return;

	// get the module data
	const OCLSpecialPowerModuleData *modData = getOCLSpecialPowerModuleData();

	Coord3D targetCoord = *loc;

	if( modData->m_isOCLAdjustPositionToPassable )
	{
		FindPositionOptions fpOptions;
		fpOptions.flags = FPF_CLEAR_CELLS_ONLY;
		fpOptions.maxRadius = MAX_ADJUST_RADIUS;
		if ( ! ThePartitionManager->findPositionAround(&targetCoord, &fpOptions, &targetCoord) )
    {
    	// if findPosition() fails, then don't monkey with target Coord!
    	targetCoord = *loc;
    }


	}

	// call the base class action cause we are *EXTENDING* functionality
	SpecialPowerModule::doSpecialPowerAtLocation( &targetCoord, angle, commandOptions );

#if RETAIL_COMPATIBLE_CRC
	// TheSuperHackers @info Leave early when an update module refused the launch
	// and marked this power with an invalid ready frame.
	if (m_availableOnFrame == 0xFFFFFFFF)
		return;
#endif

	const ObjectCreationList* ocl = findOCL();

	// TheSuperHackers @feature Kollege 23/12/2026 China's superweapons: something that travels along the line between the
	// two clicked points, or a cannon on this building that shoots at the target and the MirvTargets around it.
	if (modData->m_strikeObject.isNotEmpty())
	{
		std::vector<Coord3D> extra;
		pickExtraTargets( targetCoord, extra );
		const Coord3D end = extra.empty() ? targetCoord : extra[0];
		AsciiString strike = modData->m_strikeObject;
		const Player *owner = getObject()->getControllingPlayer();
		for (size_t i = 0; owner && i < modData->m_upgradeStrike.size(); ++i)
			if (owner->hasScience( modData->m_upgradeStrike[i].first ))
			{
				strike = modData->m_upgradeStrike[i].second;
				break;
			}
		// side by side, one after the other
		Real dx = end.x - targetCoord.x, dy = end.y - targetCoord.y;
		const Real length = WWMath::Sqrt( dx*dx + dy*dy );
		dx = length > 1.0f ? dx / length : 1.0f;
		dy = length > 1.0f ? dy / length : 0.0f;
		for (Int line = 0; line < modData->m_strikeLines; ++line)
		{
			const Real side = ((Real)line - (Real)(modData->m_strikeLines - 1) * 0.5f) * modData->m_strikeSpacing;
			Coord3D from = targetCoord, to = end;
			from.x -= dy * side;
			from.y += dx * side;
			to.x -= dy * side;
			to.y += dx * side;
			StrikePathUpdate::create( strike, getObject(), from, to, FALSE, line * modData->m_strikeDelay );
		}
		return;
	}
	if (BarrageCannonUpdate *cannon = BarrageCannonUpdate::find( getObject() ))
	{
		std::vector<Coord3D> shots;
		pickExtraTargets( targetCoord, shots );
		shots.insert( shots.begin(), targetCoord );
		cannon->startBarrage( &shots[0], (Int)shots.size() );
		return;
	}

	// TheSuperHackers @feature Kollege 16/12/2026 MIRV: the extra warheads first, then the main warhead.
	// Haupt-PC 17/12/2026: with MirvSplit only the main missile is fired; it takes the extra targets along and
	// drops a warhead on each when it splits above its own target (NeutronMissileUpdate).
	if (modData->m_mirvTargets > 0 && modData->m_mirvSplit)
	{
		std::vector<Coord3D> extra;
		pickExtraTargets( targetCoord, extra );
		NeutronMissileUpdate::setPendingSplitTargets( extra.empty() ? nullptr : &extra[0], (Int)extra.size() );
		createOCLAt( ocl, targetCoord, angle );
		NeutronMissileUpdate::setPendingSplitTargets( nullptr, 0 );
		return;
	}
	if (modData->m_mirvTargets > 0 && modData->m_mirvOCL != nullptr)
	{
		std::vector<Coord3D> extra;
		pickExtraTargets( targetCoord, extra );
		for (size_t k = 0; k < extra.size(); ++k)
			createOCLAt( modData->m_mirvOCL, extra[k], angle );
	}
	createOCLAt( ocl, targetCoord, angle );
}

//-------------------------------------------------------------------------------------------------
static std::vector<Coord3D> s_pendingExtraTargets;

void OCLSpecialPower::setPendingExtraTargets( const Coord3D *targets, Int count )
{
	s_pendingExtraTargets.assign( targets, targets + (count > 0 ? count : 0) );
}

Int OCLSpecialPower::getExtraTargetCount() const
{
	const OCLSpecialPowerModuleData *d = getOCLSpecialPowerModuleData();
	return (d->m_mirvOCL || d->m_mirvSplit || d->m_strikeObject.isNotEmpty()) ? d->m_mirvTargets : 0;
}

Real OCLSpecialPower::getExtraTargetRadius() const
{
	// A line may be clicked as long as one likes: the first click and the direction count, the rest is cut off.
	const OCLSpecialPowerModuleData *d = getOCLSpecialPowerModuleData();
	return d->m_strikeObject.isNotEmpty() ? 0.0f : d->m_mirvRadius;
}

Real OCLSpecialPower::getExtraTargetMarkRadius() const
{
	return getOCLSpecialPowerModuleData()->m_mirvMarkRadius;
}

//-------------------------------------------------------------------------------------------------
/** The same lines as in doSpecialPowerAtLocation, only for the eye. */
void OCLSpecialPower::getStrikeLines( const Coord3D &first, const Coord3D &second, std::vector<Coord3D>& ends ) const
{
	const OCLSpecialPowerModuleData *d = getOCLSpecialPowerModuleData();
	const Player *owner = getObject()->getControllingPlayer();
	if (d->m_strikeObject.isEmpty() || d->m_mirvTargets < 1 || owner == nullptr)
		return;
	AsciiString strike = d->m_strikeObject;
	for (size_t i = 0; i < d->m_upgradeStrike.size(); ++i)
		if (owner->hasScience( d->m_upgradeStrike[i].first ))
		{
			strike = d->m_upgradeStrike[i].second;
			break;
		}
	Real dx = second.x - first.x, dy = second.y - first.y;
	Real length = sqrtf( dx*dx + dy*dy );
	dx = length > 1.0f ? dx / length : 1.0f;
	dy = length > 1.0f ? dy / length : 0.0f;
	length = StrikePathUpdate::getWayLength( strike, d->m_mirvRadius > 0.0f ? MIN( length, d->m_mirvRadius ) : length );
	for (Int line = 0; line < d->m_strikeLines; ++line)
	{
		const Real side = ((Real)line - (Real)(d->m_strikeLines - 1) * 0.5f) * d->m_strikeSpacing;
		Coord3D from = first;
		from.x -= dy * side;
		from.y += dx * side;
		Coord3D to = from;
		to.x += dx * length;
		to.y += dy * length;
		ends.push_back( from );
		ends.push_back( to );
	}
}

//-------------------------------------------------------------------------------------------------
/** The extra targets: the clicked ones (kept within MirvRadius of the main target), the rest on the most
		expensive enemy structures in range, the rest on a circle around the main target. */
void OCLSpecialPower::pickExtraTargets( const Coord3D &main, std::vector<Coord3D> &targets ) const
{
	const OCLSpecialPowerModuleData *d = getOCLSpecialPowerModuleData();
	const Real radius = d->m_mirvRadius > 0.0f ? d->m_mirvRadius : 200.0f;
	targets.clear();
	for (size_t k = 0; k < s_pendingExtraTargets.size() && (Int)targets.size() < d->m_mirvTargets; ++k)
	{
		Coord3D t = s_pendingExtraTargets[k];
		Real dx = t.x - main.x, dy = t.y - main.y;
		Real dist = sqrtf(dx*dx + dy*dy);
		if (dist > radius && dist > 0.0f)
		{
			t.x = main.x + dx*radius/dist;
			t.y = main.y + dy*radius/dist;
		}
		t.z = TheTerrainLogic->getGroundHeight( t.x, t.y );
		targets.push_back( t );
	}
	if ((Int)targets.size() < d->m_mirvTargets)
	{
		// Most expensive enemy structures in range, not on top of the main target or each other.
		PartitionFilterRelationship enemies( getObject(), PartitionFilterRelationship::ALLOW_ENEMIES );
		PartitionFilterAcceptByKindOf structures( MAKE_KINDOF_MASK( KINDOF_STRUCTURE ), KINDOFMASK_NONE );
		PartitionFilter *filters[] = { &enemies, &structures, nullptr };
		ObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( &main, radius, FROM_CENTER_2D, filters, ITER_FASTEST );
		MemoryPoolObjectHolder hold( iter );
		std::vector< std::pair<Int, Coord3D> > found;
		for (Object *obj = iter->first(); obj; obj = iter->next())
			found.push_back( std::make_pair( obj->getTemplate()->calcCostToBuild( obj->getControllingPlayer() ), *obj->getPosition() ) );
		// Stable order: cost, then position, so every client picks the same.
		for (size_t a = 1; a < found.size(); ++a)
			for (size_t b = a; b > 0; --b)
			{
				const std::pair<Int, Coord3D> &p = found[b-1], &q = found[b];
				if (p.first > q.first || (p.first == q.first && (p.second.x < q.second.x || (p.second.x == q.second.x && p.second.y <= q.second.y))))
					break;
				std::swap( found[b-1], found[b] );
			}
		const Real minSpacing = radius * 0.3f;
		for (size_t k = 0; k < found.size() && (Int)targets.size() < d->m_mirvTargets; ++k)
		{
			const Coord3D &c = found[k].second;
			Bool farEnough = sqr(c.x - main.x) + sqr(c.y - main.y) >= sqr(minSpacing);
			for (size_t t = 0; farEnough && t < targets.size(); ++t)
				farEnough = sqr(c.x - targets[t].x) + sqr(c.y - targets[t].y) >= sqr(minSpacing);
			if (farEnough)
				targets.push_back( c );
		}
		for (Int k = (Int)targets.size(); k < d->m_mirvTargets; ++k)
		{
			Real a = (2.0f * PI * k) / MAX(1, d->m_mirvTargets);
			Coord3D t;
			t.x = main.x + Cos(a) * radius * 0.6f;
			t.y = main.y + Sin(a) * radius * 0.6f;
			t.z = TheTerrainLogic->getGroundHeight( t.x, t.y );
			targets.push_back( t );
		}
	}
	s_pendingExtraTargets.clear();
}

//-------------------------------------------------------------------------------------------------
void OCLSpecialPower::createOCLAt( const ObjectCreationList *ocl, const Coord3D &targetCoordIn, Real angle )
{
	const OCLSpecialPowerModuleData *modData = getOCLSpecialPowerModuleData();
	Coord3D targetCoord = targetCoordIn;
	const ObjectID firstNew = TheGameLogic->getObjectIDCounter();

	// at what point will the "deliverer" come in
	Coord3D creationCoord;
	switch (modData->m_createLoc)
	{
		case CREATE_AT_EDGE_NEAR_SOURCE:
			creationCoord = TheTerrainLogic->findClosestEdgePoint( getObject()->getPosition() );
			ObjectCreationList::create( ocl, getObject(), &creationCoord, &targetCoord, angle );
			break;
		case CREATE_AT_EDGE_NEAR_TARGET:
			creationCoord = TheTerrainLogic->findClosestEdgePoint(&targetCoord);
			ObjectCreationList::create( ocl, getObject(), &creationCoord, &targetCoord, angle );
			break;
		case CREATE_AT_EDGE_FARTHEST_FROM_TARGET:
			creationCoord = TheTerrainLogic->findFarthestEdgePoint(&targetCoord);
			creationCoord.z += CREATE_ABOVE_LOCATION_HEIGHT;
			ObjectCreationList::create( ocl, getObject(), &creationCoord, &targetCoord, angle );
			break;
		case CREATE_AT_LOCATION:
			// this is the case where the special power stuff originates at the location of the mouse click
			creationCoord = targetCoord;
			ObjectCreationList::create( ocl, getObject(), &creationCoord, &targetCoord, angle );
			break;
		case USE_OWNER_OBJECT:
			creationCoord.set( targetCoord );
			ObjectCreationList::create( ocl, getObject(), &creationCoord, &targetCoord, angle, false );
			break;
		case CREATE_ABOVE_LOCATION:
			// this is the case where the special power stuff originates above the location of the mouse click
			creationCoord = targetCoord;
			creationCoord.z += CREATE_ABOVE_LOCATION_HEIGHT;
			ObjectCreationList::create( ocl, getObject(), &creationCoord, &targetCoord, angle );
			break;
	}

	if (!modData->m_driveToTarget)
		return;
	for (Object *obj = TheGameLogic->getFirstObject(); obj; obj = obj->getNextObject())
	{
		if (obj->getID() >= firstNew && obj->getControllingPlayer() == getObject()->getControllingPlayer() && obj->getAI())
			obj->getAI()->aiAttackMoveToPosition( &targetCoord, NO_MAX_SHOTS_LIMIT, CMD_FROM_AI );
	}
}

// ------------------------------------------------------------------------------------------------
// ------------------------------------------------------------------------------------------------
void OCLSpecialPower::doSpecialPowerAtObject( Object *obj, UnsignedInt commandOptions )
{
	if (getObject()->isDisabled())
		return;

	// convert to a location
	if( !obj )
		return;
	doSpecialPowerAtLocation( obj->getPosition(), INVALID_ANGLE, commandOptions );
}

// ------------------------------------------------------------------------------------------------
void OCLSpecialPower::doSpecialPower( UnsignedInt commandOptions )
{
	if (!canDoSpecialPower())
		return;

	Coord3D creationCoord;
	creationCoord.set( *getObject()->getPosition() );

	// call the base class action cause we are *EXTENDING* functionality
	SpecialPowerModule::doSpecialPowerAtLocation( &creationCoord, INVALID_ANGLE, commandOptions );

#if RETAIL_COMPATIBLE_CRC
	// TheSuperHackers @info Leave early when an update module refused the launch
	// and marked this power with an invalid ready frame.
	if (m_availableOnFrame == 0xFFFFFFFF)
		return;
#endif

	const ObjectCreationList* ocl = findOCL();
	ObjectCreationList::create( ocl, getObject(), &creationCoord, &creationCoord, false );
}

// ------------------------------------------------------------------------------------------------
const ThingTemplate* OCLSpecialPower::getReferenceThingTemplate() const
{
	return TheThingFactory->findTemplate( getOCLSpecialPowerModuleData()->m_referenceThingName );
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void OCLSpecialPower::crc( Xfer *xfer )
{

	// extend base class
	SpecialPowerModule::crc( xfer );

}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void OCLSpecialPower::xfer( Xfer *xfer )
{

	// version
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	// extend base class
	SpecialPowerModule::xfer( xfer );

}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void OCLSpecialPower::loadPostProcess()
{

	// extend base class
	SpecialPowerModule::loadPostProcess();

}

