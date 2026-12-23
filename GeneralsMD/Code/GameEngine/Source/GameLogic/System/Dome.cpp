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


// FILE: Dome.cpp /////////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: domes of energy (General Mercer: Aegis dome). The owner and his allies shoot
// out of them and walk through them, for everybody else the hull is a wall: shots, blasts, ground units.
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/NameKeyGenerator.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameClient/DomeEffects.h"
#include "GameLogic/AIPathfind.h"
#include "GameLogic/Dome.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/ContainModule.h"
#include "GameLogic/Module/FireWeaponWhenDeadBehavior.h"
#include "GameLogic/Module/PhysicsUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Weapon.h"

DomeManager *TheDomes = nullptr;

// How long a dome still stands after the last hit of the superweapon that breaks it.
constexpr const UnsignedInt BreakFrames = 2 * LOGICFRAMES_PER_SECOND;

// Whoever got in without being allowed to is pushed out this fast, in world units per frame.
constexpr const Real PushStep = 8.0f;

// Projectiles that have just left are still found this far behind the hull.
constexpr const Real SearchMargin = 100.0f;

//-------------------------------------------------------------------------------------------------
/** Passengers are where their vehicle or building is. */
static const Object *getOutermost( const Object *obj )
{
	while (const Object *container = obj->getContainedBy())
		obj = container;
	return obj;
}

//-------------------------------------------------------------------------------------------------
/** Shells and missiles, and bombs that just fall. */
static Bool isInFlight( const Object *obj )
{
	if (obj->isKindOf( KINDOF_PROJECTILE ))
		return TRUE;
	if (!obj->isKindOf( KINDOF_UNATTACKABLE ) || !obj->isAboveTerrain())
		return FALSE;
	static const NameKeyType key_HeightDieUpdate = NAMEKEY( "HeightDieUpdate" );
	return obj->findUpdateModule( key_HeightDieUpdate ) != nullptr;
}

//-------------------------------------------------------------------------------------------------
/** What it would do down there. Bombs that just fall have it in the weapon they fire when they die. */
static Real getFlightDamage( const Object *obj )
{
	if (const ProjectileUpdateInterface *projectile = obj->getProjectileUpdateInterface())
		return projectile->projectileGetDamage();
	static const NameKeyType key_FireWeaponWhenDeadBehavior = NAMEKEY( "FireWeaponWhenDeadBehavior" );
	Real damage = 0.0f;
	for (BehaviorModule **module = obj->getBehaviorModules(); *module; ++module)
	{
		if ((*module)->getModuleNameKey() != key_FireWeaponWhenDeadBehavior)
			continue;
		if (const WeaponTemplate *weapon = static_cast<const FireWeaponWhenDeadBehavior *>(*module)->getDeathWeapon())
			damage += weapon->getDetonationDamage( 0 );
	}
	return damage;
}

//-------------------------------------------------------------------------------------------------
/** All shots of one superweapon have the same one. INVALID_ID = nobody knows, like for what is left burning. */
static ObjectID getShooter( const Object *source )
{
	const ProjectileUpdateInterface *projectile = source->getProjectileUpdateInterface();
	return projectile ? projectile->projectileGetLauncherID() : source->getProducerID();
}

//-------------------------------------------------------------------------------------------------
static Real getDistance2D( const Dome& dome, Real x, Real y )
{
	return WWMath::Sqrtf( sqr( x - dome.center.x ) + sqr( y - dome.center.y ) );
}

//-------------------------------------------------------------------------------------------------
Bool Dome::contains( const Coord3D *pos ) const
{
	return sqr( pos->x - center.x ) + sqr( pos->y - center.y ) + sqr( pos->z - center.z ) <= sqr( radius );
}

//-------------------------------------------------------------------------------------------------
Bool Dome::isListed( ObjectID id ) const
{
	return std::binary_search( inside.begin(), inside.end(), id );
}

//-------------------------------------------------------------------------------------------------
DomeManager::DomeManager() :
	m_nextID(1)
{
}

//-------------------------------------------------------------------------------------------------
void DomeManager::reset()
{
	m_domes.clear();
	m_nextID = 1;
}

//-------------------------------------------------------------------------------------------------
Bool DomeManager::isFriend( const Dome& dome, const Object *obj )
{
	const Player *owner = ThePlayerList->getNthPlayer( dome.owner );
	return owner && (obj->getControllingPlayer() == owner || owner->getRelationship( obj->getTeam() ) == ALLIES);
}

//-------------------------------------------------------------------------------------------------
/** Not where it is, but where it counts: see Dome::inside. */
Bool DomeManager::isInside( const Dome& dome, const Object *obj, Int depth )
{
	obj = getOutermost( obj );
	if (dome.isListed( obj->getID() ))
		return TRUE;
	if (obj->getID() < dome.firstNewObject || depth >= 4)
		return FALSE;

	// Just made, so it belongs where its maker is.
	const Object *maker = TheGameLogic->findObjectByID( getShooter( obj ) );
	return maker && maker != obj && isInside( dome, maker, depth + 1 );
}

//-------------------------------------------------------------------------------------------------
/** Out of an open dome everybody may shoot. */
Bool DomeManager::stopsBetween( const Dome& dome, const Object *source, const Object *victim )
{
	if (dome.isDown() || isFriend( dome, source ))
		return FALSE;
	const Bool victimIn = dome.contains( getOutermost( victim )->getPosition() );
	if (dome.isOpen())
		return victimIn && !isInside( dome, source );
	return isInside( dome, source ) != victimIn;
}

//-------------------------------------------------------------------------------------------------
/** An open dome pays for what it stops. It stays in the list until the next update: this happens in loops over it. */
void DomeManager::wear( Dome& dome, Real damage, const Coord3D *pos )
{
	if (!dome.isOpen() || dome.isDown())
		return;
	dome.hitFrame = TheGameLogic->getFrame();
	dome.strength -= max( damage, 0.0f );
	if (dome.strength <= 0.0f)
		burst( dome, pos );
}

//-------------------------------------------------------------------------------------------------
void DomeManager::burst( Dome& dome, const Coord3D *pos )
{
	dome.strength = 0.0f;
	if (TheDomeEffects)
		TheDomeEffects->reportBreak( dome.id, *pos );
}

//-------------------------------------------------------------------------------------------------
/** It only holds against the first superweapon. */
Bool DomeManager::holds( const Dome& dome, ObjectID shooter, Bool superweapon )
{
	return !superweapon || dome.breaker == INVALID_ID || shooter == INVALID_ID || dome.breaker == shooter;
}

//-------------------------------------------------------------------------------------------------
void DomeManager::catchSuperweapon( Dome& dome, ObjectID shooter )
{
	if (shooter == INVALID_ID)
		return;
	dome.breaker = shooter;
	dome.breakFrame = TheGameLogic->getFrame() + BreakFrames;
}

//-------------------------------------------------------------------------------------------------
UnsignedInt DomeManager::create( const Player *owner, const Coord3D *center, Real radius, UnsignedInt frames, ObjectID caller )
{
	const UnsignedInt id = add( owner, center, radius, TheGameLogic->getFrame() + frames, INVALID_ID, 0.0f, 0.0f );
	if (Object *building = TheGameLogic->findObjectByID( caller ))
	{
		m_domes.back().caller = caller;
		building->setModelConditionState( MODELCONDITION_DEPLOYED );
	}
	return id;
}

//-------------------------------------------------------------------------------------------------
void DomeManager::remove( size_t index )
{
	const ObjectID caller = m_domes[index].caller;
	m_domes.erase( m_domes.begin() + index );
	if (caller == INVALID_ID)
		return;
	for (const Dome& dome : m_domes)
	{
		if (dome.caller == caller)
			return;
	}
	if (Object *building = TheGameLogic->findObjectByID( caller ))
		building->clearModelConditionState( MODELCONDITION_DEPLOYED );
}

//-------------------------------------------------------------------------------------------------
UnsignedInt DomeManager::createOpen( const Object *generator, Real radius, Real strength, Real maxStrength )
{
	return add( generator->getControllingPlayer(), generator->getPosition(), radius, UINT_MAX, generator->getID(), strength, maxStrength );
}

//-------------------------------------------------------------------------------------------------
void DomeManager::takeDown( UnsignedInt id )
{
	if (Dome *dome = findStanding( id ))
		dome->strength = 0.0f;
}

//-------------------------------------------------------------------------------------------------
Dome *DomeManager::findStanding( UnsignedInt id )
{
	for (Dome& dome : m_domes)
	{
		if (dome.id == id)
			return dome.isDown() ? nullptr : &dome;
	}
	return nullptr;
}

//-------------------------------------------------------------------------------------------------
UnsignedInt DomeManager::add( const Player *owner, const Coord3D *center, Real radius, UnsignedInt endFrame, ObjectID generator, Real strength, Real maxStrength )
{
	Dome dome;
	dome.id = m_nextID++;
	dome.owner = owner->getPlayerIndex();
	dome.center = *center;
	dome.center.z = TheTerrainLogic->getGroundHeight( center->x, center->y );
	dome.radius = radius;
	dome.startFrame = TheGameLogic->getFrame();
	dome.endFrame = endFrame;
	dome.breaker = INVALID_ID;
	dome.breakFrame = 0;
	dome.firstNewObject = TheGameLogic->getObjectIDCounter();
	dome.generator = generator;
	dome.strength = strength;
	dome.maxStrength = maxStrength;
	dome.hitFrame = 0;
	dome.blastSource = INVALID_ID;
	dome.blastFrame = 0;

	// Whoever is there now stays. Also the men in a tunnel that has an entrance here.
	for (const Object *obj = TheGameLogic->getFirstObject(); obj; obj = obj->getNextObject())
	{
		if (dome.contains( getOutermost( obj )->getPosition() ))
			dome.inside.push_back( obj->getID() );
	}
	std::sort( dome.inside.begin(), dome.inside.end() );
	m_domes.push_back( dome );

	// Whoever is on a way through it needs another one. The move states ask for it when they have none.
	for (Object *obj = TheGameLogic->getFirstObject(); obj; obj = obj->getNextObject())
	{
		AIUpdateInterface *ai = obj->getAIUpdateInterface();
		if (ai && ai->getPath() && ai->isDoingGroundMovement() && keepsOut( obj, ai->getPath() ))
			ai->destroyPath();
	}
	return dome.id;
}

//-------------------------------------------------------------------------------------------------
void DomeManager::update()
{
	const UnsignedInt now = TheGameLogic->getFrame();
	for (size_t i = 0; i < m_domes.size(); )
	{
		Dome& dome = m_domes[i];
		if (dome.isOpen())
		{
			const Object *generator = TheGameLogic->findObjectByID( dome.generator );
			if (dome.isDown() || !generator || generator->isEffectivelyDead())
			{
				remove( i );
				continue;
			}
		}
		if (dome.breaker != INVALID_ID && now >= dome.breakFrame && isSuperweaponComing( dome ))
			dome.breakFrame = now + 1;
		if (now >= (dome.breaker != INVALID_ID ? dome.breakFrame : dome.endFrame))
		{
			remove( i );
			continue;
		}
		updateObjects( dome );
		++i;
	}
}

//-------------------------------------------------------------------------------------------------
/** The warheads of a missile that has split come one after the other. */
Bool DomeManager::isSuperweaponComing( const Dome& dome ) const
{
	for (const Object *obj = TheGameLogic->getFirstObject(); obj; obj = obj->getNextObject())
	{
		if (obj->isKindOf( KINDOF_PROJECTILE ) && !obj->isEffectivelyDead() && !obj->isDestroyed() && getShooter( obj ) == dome.breaker)
			return TRUE;
	}
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
static void addWithPassengers( std::vector<ObjectID>& ids, const Object *obj )
{
	ids.push_back( obj->getID() );
	const ContainModuleInterface *contain = obj->getContain();
	if (!contain || contain->isTunnelContain())
		return;
	if (const ContainedItemsList *items = contain->getContainedItemsList())
	{
		for (const Object *item : *items)
			addWithPassengers( ids, item );
	}
}

//-------------------------------------------------------------------------------------------------
/** Into an open dome everybody may walk. Who flies over the base does not get through that easily. */
static Bool mayWalkIn( const Dome& dome, const Object *obj )
{
	return dome.isOpen() && !isInFlight( obj ) && !(obj->isKindOf( KINDOF_AIRCRAFT ) && obj->isAboveTerrain());
}

//-------------------------------------------------------------------------------------------------
void DomeManager::updateObjects( Dome& dome )
{
	// First all of them, because some are moved or removed below.
	std::vector<Object *> objects;
	{
		SimpleObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( &dome.center, dome.radius + SearchMargin, FROM_CENTER_2D );
		MemoryPoolObjectHolder hold( iter );
		for (Object *obj = iter->first(); obj; obj = iter->next())
			objects.push_back( obj );
	}

	std::vector<ObjectID> inside;
	std::vector<Object *> toStop, toPush;
	for (Object *obj : objects)
	{
		if (obj->isDestroyed())
			continue;
		const Bool isIn = dome.contains( obj->getPosition() );
		const Bool mayBeIn = isFriend( dome, obj ) || isInside( dome, obj ) || mayWalkIn( dome, obj );
		if (isIn && mayBeIn)
			addWithPassengers( inside, obj );
		else if (obj->isEffectivelyDead())
			continue;
		else if (isInFlight( obj ))
		{
			if (isIn || (!dome.isOpen() && isInside( dome, obj )))
				toStop.push_back( obj );
		}
		else if (isIn && !dome.isOpen())
			toPush.push_back( obj );
	}

	// Who stood here is still in the tunnel.
	for (const ObjectID id : dome.inside)
	{
		const Object *obj = TheGameLogic->findObjectByID( id );
		const Object *container = obj ? obj->getContainedBy() : nullptr;
		if (container && container->getContain() && container->getContain()->isTunnelContain())
			inside.push_back( id );
	}

	for (Object *obj : toStop)
	{
		if (!isFriend( dome, obj ))
			stopProjectile( dome, obj );
	}
	for (Object *obj : toPush)
		pushOut( dome, obj );

	std::sort( inside.begin(), inside.end() );
	inside.erase( std::unique( inside.begin(), inside.end() ), inside.end() );
	dome.inside = inside;
	dome.firstNewObject = TheGameLogic->getObjectIDCounter();
}

//-------------------------------------------------------------------------------------------------
/** It goes off at the hull, a superweapon just disappears there. */
void DomeManager::stopProjectile( Dome& dome, Object *obj )
{
	ProjectileUpdateInterface *projectile = obj->getProjectileUpdateInterface();
	const Bool superweapon = obj->getTemplate()->isSuperweapon() || (projectile && projectile->projectileIsSuperweapon());
	const ObjectID shooter = getShooter( obj );
	if (dome.isDown() || !holds( dome, shooter, superweapon ))
		return;
	if (superweapon && dome.isOpen())
	{
		burst( dome, obj->getPosition() );
		return;
	}
	if (superweapon)
		catchSuperweapon( dome, shooter );

	// It has come a little too far since the last frame.
	const Coord3D *pos = obj->getPosition();
	Coord3D away;
	away.set( pos->x - dome.center.x, pos->y - dome.center.y, pos->z - dome.center.z );
	const Real distance = away.length();
	Coord3D hit = *pos;
	if (distance > 1.0f)
	{
		away.scale( dome.radius / distance );
		hit.set( dome.center.x + away.x, dome.center.y + away.y, dome.center.z + away.z );
	}

	if (TheDomeEffects)
		TheDomeEffects->reportHit( dome.id, hit, superweapon ? 10.0f : 1.0f );
	wear( dome, getFlightDamage( obj ), &hit );
	if (projectile && !superweapon)
		projectile->projectileShowDetonation( &hit );
	TheGameLogic->destroyObject( obj );
}

//-------------------------------------------------------------------------------------------------
/** Aircraft only fly through, and whoever still hangs on his parachute lands first. */
void DomeManager::pushOut( const Dome& dome, Object *obj )
{
	if ((!obj->isKindOf( KINDOF_INFANTRY ) && !obj->isKindOf( KINDOF_VEHICLE )) || obj->isKindOf( KINDOF_AIRCRAFT )
		|| obj->getContainedBy() || obj->isSignificantlyAboveTerrain())
		return;

	Coord3D pos = *obj->getPosition();
	const Real distance = getDistance2D( dome, pos.x, pos.y );
	const Real edge = WWMath::Sqrtf( max( sqr( dome.radius ) - sqr( pos.z - dome.center.z ), 0.0f ) ) + 0.5f;
	const Real moved = min( distance + PushStep, edge );
	if (distance > 0.1f)
	{
		pos.x = dome.center.x + (pos.x - dome.center.x) * moved / distance;
		pos.y = dome.center.y + (pos.y - dome.center.y) * moved / distance;
	}
	else
		pos.x += moved;

	const Real above = pos.z - TheTerrainLogic->getLayerHeight( obj->getPosition()->x, obj->getPosition()->y, obj->getLayer() );
	pos.z = TheTerrainLogic->getLayerHeight( pos.x, pos.y, obj->getLayer() ) + above;
	obj->setPosition( &pos );
	if (PhysicsBehavior *physics = obj->getPhysics())
		physics->scrubVelocity2D( 0.0f );

	AIUpdateInterface *ai = obj->getAIUpdateInterface();
	if (ai && ai->getPath() && keepsOut( obj, ai->getPath() ))
		ai->destroyPath();
}

//-------------------------------------------------------------------------------------------------
Bool DomeManager::separates( const Object *source, const Object *victim, Bool isShot ) const
{
	for (const Dome& dome : m_domes)
	{
		if ((isShot || !dome.isOpen()) && stopsBetween( dome, source, victim ))
			return TRUE;
	}
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
Bool DomeManager::covers( const Player *from, const Object *victim ) const
{
	for (const Dome& dome : m_domes)
	{
		const Player *owner = ThePlayerList->getNthPlayer( dome.owner );
		const Bool friendly = owner && (owner == from || owner->getRelationship( from->getDefaultTeam() ) == ALLIES);
		if (!friendly && !dome.isDown() && dome.contains( getOutermost( victim )->getPosition() ))
			return TRUE;
	}
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
Bool DomeManager::blocksDamage( const Object *source, const Object *victim, Bool superweapon, Real damage )
{
	if (m_domes.empty() || !source || !victim || source == victim)
		return FALSE;

	for (Dome& dome : m_domes)
	{
		if (!stopsBetween( dome, source, victim ))
			continue;
		if (dome.isOpen())
		{
			if (superweapon)
			{
				burst( dome, source->getPosition() );
				continue;
			}
			const UnsignedInt now = TheGameLogic->getFrame();
			if (dome.blastSource != source->getID() || dome.blastFrame != now)
			{
				dome.blastSource = source->getID();
				dome.blastFrame = now;
				wear( dome, damage, source->getPosition() );
			}
			return TRUE;
		}
		const ObjectID shooter = getShooter( source );
		if (!holds( dome, shooter, superweapon ))
			continue;
		if (superweapon)
			catchSuperweapon( dome, shooter );
		return TRUE;
	}
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
Bool DomeManager::blocksShot( const Object *source, const Coord3D *from, const Object *victim, const Coord3D *to, Bool superweapon, Real damage, Coord3D *hit )
{
	Dome *hitDome = nullptr;
	Real hitWay = 2.0f;		// 0 = at the shooter, 1 = at the target

	const Real dx = to->x - from->x, dy = to->y - from->y, dz = to->z - from->z;
	const Real lengthSqr = sqr( dx ) + sqr( dy ) + sqr( dz );
	for (Dome& dome : m_domes)
	{
		if (dome.isDown() || isFriend( dome, source ) || !holds( dome, source->getID(), superweapon ))
			continue;
		const Bool sourceIn = isInside( dome, source );
		if (sourceIn && dome.isOpen())
			continue;
		const Bool victimIn = dome.contains( victim ? getOutermost( victim )->getPosition() : to );
		if (sourceIn && victimIn)
			continue;

		// Where the line goes into the ball and out of it.
		const Real cx = from->x - dome.center.x, cy = from->y - dome.center.y, cz = from->z - dome.center.z;
		const Real b = cx * dx + cy * dy + cz * dz;
		const Real root = sqr( b ) - lengthSqr * (sqr( cx ) + sqr( cy ) + sqr( cz ) - sqr( dome.radius ));
		Real enter = 1.0f, leave = 1.0f;
		Bool crosses = FALSE;
		if (lengthSqr > 0.01f && root > 0.0f)
		{
			enter = (-b - WWMath::Sqrtf( root )) / lengthSqr;
			leave = (-b + WWMath::Sqrtf( root )) / lengthSqr;
			crosses = enter < 1.0f && leave > 0.0f;
		}
		// The feet of the target can be inside and the middle of it already outside.
		if (!crosses && sourceIn == victimIn)
			continue;

		if (superweapon && dome.isOpen())
		{
			burst( dome, to );
			continue;
		}

		const Real way = crosses ? clamp( 0.0f, sourceIn ? leave : enter, 1.0f ) : 1.0f;
		if (way < hitWay)
		{
			hitWay = way;
			hitDome = &dome;
		}
	}
	if (!hitDome)
		return FALSE;

	hit->set( from->x + dx * hitWay, from->y + dy * hitWay, from->z + dz * hitWay );
	if (superweapon)
		catchSuperweapon( *hitDome, source->getID() );
	if (TheDomeEffects)
		TheDomeEffects->reportHit( hitDome->id, *hit, superweapon ? 10.0f : 0.4f );
	wear( *hitDome, damage, hit );
	return TRUE;
}

//-------------------------------------------------------------------------------------------------
Bool DomeManager::catchesBeam( const Object *source, const Coord3D *pos, Real radius, Real *height )
{
	Bool caught = FALSE;
	for (Dome& dome : m_domes)
	{
		const Real distance = getDistance2D( dome, pos->x, pos->y );
		if (distance > dome.radius + radius || dome.isDown() || isFriend( dome, source ) || !holds( dome, source->getID(), TRUE ))
			continue;
		if (dome.isOpen())
		{
			burst( dome, pos );
			continue;
		}
		catchSuperweapon( dome, source->getID() );
		caught = TRUE;

		if (distance < dome.radius)
		{
			*height = max( *height, dome.center.z + WWMath::Sqrtf( sqr( dome.radius ) - sqr( distance ) ) );
			Coord3D hit;
			hit.set( pos->x, pos->y, *height );
			if (TheDomeEffects)
				TheDomeEffects->reportHit( dome.id, hit, 10.0f );
		}
	}
	return caught;
}

//-------------------------------------------------------------------------------------------------
/** What comes from the sky comes from outside, also when the cannon itself stands in the dome. */
Bool DomeManager::isCoveredFromBeam( const Object *source, const Object *victim ) const
{
	for (const Dome& dome : m_domes)
	{
		if (dome.breaker == source->getID() && !isFriend( dome, source ) && dome.contains( getOutermost( victim )->getPosition() ))
			return TRUE;
	}
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
void DomeManager::stopsBeam( const Object *source, const Coord3D *pos, Real damage, Real *height )
{
	for (Dome& dome : m_domes)
	{
		const Real distance = getDistance2D( dome, pos->x, pos->y );
		if (distance >= dome.radius || dome.isDown() || isFriend( dome, source ) || isInside( dome, source ) || !holds( dome, getShooter( source ), FALSE ))
			continue;

		Coord3D hit;
		hit.set( pos->x, pos->y, dome.center.z + WWMath::Sqrtf( sqr( dome.radius ) - sqr( distance ) ) );
		*height = max( *height, hit.z );
		if (TheDomeEffects)
			TheDomeEffects->reportHit( dome.id, hit, 0.4f );
		dome.blastSource = source->getID();		// blocksDamage does not count it again
		dome.blastFrame = TheGameLogic->getFrame();
		wear( dome, damage, &hit );
	}
}

//-------------------------------------------------------------------------------------------------
Bool DomeManager::isUpAtHull( const Coord3D *pos ) const
{
	for (const Dome& dome : m_domes)
	{
		const Real distance = WWMath::Sqrtf( sqr( pos->x - dome.center.x ) + sqr( pos->y - dome.center.y ) + sqr( pos->z - dome.center.z ) );
		if (WWMath::Fabs( distance - dome.radius ) < 1.0f)
			return pos->z > TheTerrainLogic->getGroundHeight( pos->x, pos->y ) + 5.0f;
	}
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
const Dome *DomeManager::findWall( const Object *obj, Real x, Real y ) const
{
	for (const Dome& dome : m_domes)
	{
		if (!dome.isOpen() && sqr( x - dome.center.x ) + sqr( y - dome.center.y ) <= sqr( dome.radius ) && !isFriend( dome, obj ) && !isInside( dome, obj ))
			return &dome;
	}
	return nullptr;
}

//-------------------------------------------------------------------------------------------------
Bool DomeManager::keepsOut( const Object *obj, Path *path ) const
{
	if (!obj || !path)
		return FALSE;
	for (const Dome& dome : m_domes)
	{
		if (dome.isOpen() || isFriend( dome, obj ) || isInside( dome, obj ))
			continue;
		const Coord3D *from = obj->getPosition();
		for (const PathNode *node = path->getFirstNode(); node; node = node->getNext())
		{
			// How close does this piece of the way come to the center?
			const Coord3D *to = node->getPosition();
			const Real dx = to->x - from->x, dy = to->y - from->y;
			const Real lengthSqr = sqr( dx ) + sqr( dy );
			const Real way = lengthSqr > 0.01f ? clamp( 0.0f, ((dome.center.x - from->x) * dx + (dome.center.y - from->y) * dy) / lengthSqr, 1.0f ) : 0.0f;
			if (getDistance2D( dome, from->x + dx * way, from->y + dy * way ) <= dome.radius)
				return TRUE;
			from = to;
		}
	}
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
Bool DomeManager::moveGoalOutside( const Object *obj, Coord3D *goal ) const
{
	const AIUpdateInterface *ai = obj->getAIUpdateInterface();
	if (m_domes.empty() || !ai || !ai->isDoingGroundMovement())
		return FALSE;

	Bool changed = FALSE;
	for (const Dome& dome : m_domes)
	{
		const Real reach = dome.radius + obj->getGeometryInfo().getBoundingCircleRadius() + PATHFIND_CELL_SIZE_F;
		if (dome.isOpen() || getDistance2D( dome, goal->x, goal->y ) >= reach || isFriend( dome, obj ) || isInside( dome, obj ))
			continue;

		// Where the straight way there meets the hull.
		const Coord3D *from = obj->getPosition();
		const Real cx = from->x - dome.center.x, cy = from->y - dome.center.y;
		const Real distance = WWMath::Sqrtf( sqr( cx ) + sqr( cy ) );
		if (distance <= reach)
		{
			// It is there already.
			const Real part = distance > 0.1f ? reach / distance : 0.0f;
			goal->x = dome.center.x + (part > 0.0f ? cx * part : reach);
			goal->y = dome.center.y + cy * part;
		}
		else
		{
			const Real dx = goal->x - from->x, dy = goal->y - from->y;
			const Real lengthSqr = sqr( dx ) + sqr( dy );
			const Real b = cx * dx + cy * dy;
			const Real root = max( sqr( b ) - lengthSqr * (sqr( distance ) - sqr( reach )), 0.0f );
			const Real way = clamp( 0.0f, (-b - WWMath::Sqrtf( root )) / lengthSqr, 1.0f );
			goal->x = from->x + dx * way;
			goal->y = from->y + dy * way;
		}
		goal->z = TheTerrainLogic->getGroundHeight( goal->x, goal->y );
		changed = TRUE;
	}
	return changed;
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void DomeManager::crc( Xfer *xfer )
{
	for (Dome& dome : m_domes)
	{
		xfer->xferUnsignedInt( &dome.id );
		xfer->xferUnsignedInt( &dome.endFrame );
		xfer->xferUnsignedInt( &dome.breakFrame );
		xfer->xferReal( &dome.strength );
	}
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version
	* 2: Open domes
	* 3: The building that called it */
// ------------------------------------------------------------------------------------------------
void DomeManager::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 3;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	xfer->xferUnsignedInt( &m_nextID );
	UnsignedShort count = (UnsignedShort)m_domes.size();
	xfer->xferUnsignedShort( &count );
	if (xfer->getXferMode() == XFER_LOAD)
		m_domes.assign( count, Dome() );
	for (Dome& dome : m_domes)
	{
		xfer->xferUnsignedInt( &dome.id );
		xfer->xferInt( &dome.owner );
		xfer->xferCoord3D( &dome.center );
		xfer->xferReal( &dome.radius );
		xfer->xferUnsignedInt( &dome.startFrame );
		xfer->xferUnsignedInt( &dome.endFrame );
		xfer->xferObjectID( &dome.breaker );
		xfer->xferUnsignedInt( &dome.breakFrame );
		xfer->xferObjectID( &dome.firstNewObject );
		if (version >= 2)
		{
			xfer->xferObjectID( &dome.generator );
			xfer->xferReal( &dome.strength );
			xfer->xferReal( &dome.maxStrength );
			xfer->xferUnsignedInt( &dome.hitFrame );
			xfer->xferObjectID( &dome.blastSource );
			xfer->xferUnsignedInt( &dome.blastFrame );
		}
		if (version >= 3)
			xfer->xferObjectID( &dome.caller );

		UnsignedShort insideCount = (UnsignedShort)dome.inside.size();
		xfer->xferUnsignedShort( &insideCount );
		if (xfer->getXferMode() == XFER_LOAD)
			dome.inside.assign( insideCount, INVALID_ID );
		for (ObjectID& id : dome.inside)
			xfer->xferObjectID( &id );
	}
}
