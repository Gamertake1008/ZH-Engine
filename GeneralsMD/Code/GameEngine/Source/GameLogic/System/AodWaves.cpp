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

// FILE: AodWaves.cpp /////////////////////////////////////////////////////////////////////////////
// Judgement 27/12/2026: the waves of an "Art of Defense" game.
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/INI.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameClient/Drawable.h"
#include "GameClient/InGameUI.h"
#include "GameLogic/AI.h"
#include "GameLogic/AIPathfind.h"
#include "GameLogic/AodWaves.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/CreateModule.h"
#include "GameLogic/Object.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/TerrainLogic.h"
#include "GameNetwork/GameInfo.h"

AodWaveManager *TheAodWaves = nullptr;

static const char *const RoadStart = "AOD_Weg_01";
static const char *const RoadEnd = "AOD_Kern";
static const Int AttackerStart = 4;								///< Player_5_Start
static const Real RoadHalfWidth = 100.0f;					///< nobody builds here
static const Real GoalRadius = 110.0f;						///< so close to the end of the road is through
static const Int Columns = 7;											///< vehicles side by side
static const Real LaneOffset = 20.0f;							///< between two of them, in x and in y
static const Real RowGap = 14.0f;									///< free space between two rows
static const UnsignedInt LongestRowDelay = 6 * LOGICFRAMES_PER_SECOND;	///< a vehicle that cannot move does not close the gate
static const UnsignedInt CheckDelay = 10;					///< frames between two looks at the vehicles

//-------------------------------------------------------------------------------------------------
static void parseGroup( INI *ini, void *instance, void *, const void *userData )
{
	AodWaveManager::Group group;
	group.boss = (intptr_t)userData == 1;
	group.antiAir = (intptr_t)userData == 2;
	group.name = ini->getNextToken();
	group.count = group.boss ? 1 : INI::scanInt( ini->getNextToken() );
	group.health = INI::scanPercentToReal( ini->getNextToken() );
	const char *scale = ini->getNextTokenOrNull();
	group.scale = scale ? INI::scanPercentToReal( scale ) : 1.0f;
	((AodWaveManager::Wave *)instance)->groups.push_back( group );
}

//-------------------------------------------------------------------------------------------------
static void parseWave( INI *ini, void *instance, void *, const void * )
{
	static const FieldParse fields[] =
	{
		{ "Unit", parseGroup, nullptr, 0 },
		{ "Boss", parseGroup, (const void *)1, 0 },
		{ "AntiAir", parseGroup, (const void *)2, 0 },
		{ nullptr, nullptr, nullptr, 0 }
	};
	AodWaveManager::Wave wave;
	ini->initFromINI( &wave, fields );
	((AodWaveManager::Definition *)instance)->waves.push_back( wave );
}

//-------------------------------------------------------------------------------------------------
void AodWaveManager::parseDefinition( INI *ini )
{
	static const char *const names[] = { "EASY", "MEDIUM", "HARD", nullptr };
	static const FieldParse fields[] =
	{
		{ "FirstDelay", INI::parseDurationUnsignedInt, nullptr, offsetof( Definition, firstDelay ) },
		{ "ClearDelay", INI::parseDurationUnsignedInt, nullptr, offsetof( Definition, clearDelay ) },
		{ "Reward", INI::parseInt, nullptr, offsetof( Definition, reward ) },
		{ "Bounty", INI::parsePercentToReal, nullptr, offsetof( Definition, bounty ) },
		{ "Wave", parseWave, nullptr, 0 },
		{ nullptr, nullptr, nullptr, 0 }
	};
	const Int difficulty = INI::scanIndexList( ini->getNextToken(), names );
	Definition definition = {};
	ini->initFromINI( &definition, fields );
	if (TheAodWaves)
		TheAodWaves->m_definitions[difficulty] = definition;
}

//-------------------------------------------------------------------------------------------------
void INI::parseAodWavesDefinition( INI *ini )
{
	AodWaveManager::parseDefinition( ini );
}

//-------------------------------------------------------------------------------------------------
AodWaveManager::AodWaveManager()
{
	reset();
}

//-------------------------------------------------------------------------------------------------
void AodWaveManager::reset()
{
	for (Definition& definition : m_definitions)
		definition = Definition();
	m_queue.clear();
	m_units.clear();
	m_attackerSlot = -1;
	m_attacker = -1;
	m_difficulty = 0;
	m_wave = 0;
	m_waveFrame = 0;
	m_nextFrame = 0;
	m_rowFrame = 0;
	m_lost = FALSE;
	m_won = FALSE;
}

//-------------------------------------------------------------------------------------------------
/** One computer player attacks: the one who sits at the gate already, else the first. He gets the start
	* position at the gate, whoever had it takes his. All others are one team, computer players too. */
//-------------------------------------------------------------------------------------------------
void AodWaveManager::arrangeSlots( GameInfo *game )
{
	m_attackerSlot = -1;
	if (!game || !TheTerrainLogic->getWaypointByName( RoadStart ) || !TheTerrainLogic->getWaypointByName( RoadEnd ))
		return;

	Int attacker = -1;
	for (Int i = 0; i < MAX_SLOTS; ++i)
	{
		const GameSlot *slot = game->getConstSlot( i );
		if (slot && slot->isAI() && (attacker < 0 || slot->getStartPos() == AttackerStart))
			attacker = i;
	}
	if (attacker < 0)
		return;
	const SlotState state = game->getConstSlot( attacker )->getState();
	const Int difficulty = state == SLOT_EASY_AI ? 0 : state == SLOT_MED_AI ? 1 : 2;
	if (m_definitions[difficulty].waves.empty())
		return;

	const Int oldPos = game->getConstSlot( attacker )->getStartPos();
	for (Int i = 0; i < MAX_SLOTS; ++i)
	{
		GameSlot *slot = game->getSlot( i );
		if (!slot || !slot->isOccupied())
			continue;
		if (i == attacker)
			slot->setStartPos( AttackerStart );
		else if (slot->getStartPos() == AttackerStart)
			slot->setStartPos( oldPos );
		if (slot->getPlayerTemplate() != PLAYERTEMPLATE_OBSERVER)
			slot->setTeamNumber( i == attacker ? 1 : 0 );
	}
	m_attackerSlot = attacker;
	m_difficulty = difficulty;
}

//-------------------------------------------------------------------------------------------------
void AodWaveManager::begin()
{
	const Player *attacker = isActive() ? ThePlayerList->getPlayerFromSlotIndex( m_attackerSlot ) : nullptr;
	if (!attacker)
	{
		m_attackerSlot = -1;
		return;
	}
	m_attacker = attacker->getPlayerIndex();
	m_nextFrame = TheGameLogic->getFrame() + getDefinition().firstDelay;

	// The defenders see the whole road.
	for (Int i = 0; i < MAX_SLOTS; ++i)
	{
		const Player *player = i == m_attackerSlot ? nullptr : ThePlayerList->getPlayerFromSlotIndex( i );
		if (player)
			ThePartitionManager->revealMapForPlayerPermanently( player->getPlayerIndex() );
	}
}

//-------------------------------------------------------------------------------------------------
Player *AodWaveManager::getAttacker() const
{
	return isActive() && m_attacker >= 0 ? ThePlayerList->getNthPlayer( m_attacker ) : nullptr;
}

//-------------------------------------------------------------------------------------------------
Bool AodWaveManager::isAttacker( const Player *player ) const
{
	return isActive() && player && player->getPlayerIndex() == m_attacker;
}

//-------------------------------------------------------------------------------------------------
Bool AodWaveManager::isDefeated( const Player *player ) const
{
	return isAttacker( player ) ? m_won : m_lost;
}

//-------------------------------------------------------------------------------------------------
Real AodWaveManager::getBounty( const Player *player ) const
{
	return isActive() && !isAttacker( player ) ? getDefinition().bounty : 0.0f;
}

//-------------------------------------------------------------------------------------------------
std::vector<AsciiString> AodWaveManager::getThingNames() const
{
	std::vector<AsciiString> names;
	if (isActive())
	{
		for (const Wave& wave : getDefinition().waves)
		{
			for (const Group& group : wave.groups)
			{
				if (std::find( names.begin(), names.end(), group.name ) == names.end())
					names.push_back( group.name );
			}
		}
	}
	return names;
}

//-------------------------------------------------------------------------------------------------
Int AodWaveManager::getWaveCount() const
{
	return (Int)getDefinition().waves.size();
}

//-------------------------------------------------------------------------------------------------
Int AodWaveManager::getSecondsLeft() const
{
	const UnsignedInt now = TheGameLogic->getFrame();
	if (m_wave >= getWaveCount() || m_nextFrame == 0 || now >= m_nextFrame)
		return 0;
	return (m_nextFrame - now + LOGICFRAMES_PER_SECOND - 1) / LOGICFRAMES_PER_SECOND;
}

//-------------------------------------------------------------------------------------------------
const Object *AodWaveManager::getBoss() const
{
	for (const Unit& unit : m_units)
	{
		const Object *obj = unit.boss ? TheGameLogic->findObjectByID( unit.object ) : nullptr;
		if (obj && !obj->isEffectivelyDead())
			return obj;
	}
	return nullptr;
}

//-------------------------------------------------------------------------------------------------
Bool AodWaveManager::mayAttack( const Object *source, const Object *victim ) const
{
	return !isAttacker( source->getControllingPlayer() ) || victim->isAirborneTarget();
}

//-------------------------------------------------------------------------------------------------
Real AodWaveManager::getNormalHealth( const Object *obj ) const
{
	const Real health = obj->getBodyModule()->getMaxHealth();
	if (isActive() && isAttacker( obj->getControllingPlayer() ))
	{
		for (size_t i = 0; i < m_units.size(); ++i)
		{
			if (m_units[i].object == obj->getID())
				return health / max( 1.0f, m_units[i].health );
		}
	}
	return health;
}

//-------------------------------------------------------------------------------------------------
static Real getDistanceToSegmentSqr( const Coord3D& p, const Coord3D& a, const Coord3D& b )
{
	const Real dx = b.x - a.x, dy = b.y - a.y;
	const Real length = dx * dx + dy * dy;
	Real t = length > 0.0f ? ((p.x - a.x) * dx + (p.y - a.y) * dy) / length : 0.0f;
	t = max( 0.0f, min( 1.0f, t ) );
	return sqr( a.x + t * dx - p.x ) + sqr( a.y + t * dy - p.y );
}

//-------------------------------------------------------------------------------------------------
Bool AodWaveManager::isOnRoad( const Coord3D *pos, Real radius ) const
{
	if (!isActive())
		return FALSE;
	const Real limit = sqr( RoadHalfWidth + radius );
	for (const Waypoint *way = TheTerrainLogic->getWaypointByName( RoadStart ); way && way->getLink( 0 ); way = way->getLink( 0 ))
	{
		if (getDistanceToSegmentSqr( *pos, *way->getLocation(), *way->getLink( 0 )->getLocation() ) < limit)
			return TRUE;
	}
	return FALSE;
}

//-------------------------------------------------------------------------------------------------
/** The end of the piece of road that is closest. */
//-------------------------------------------------------------------------------------------------
const Waypoint *AodWaveManager::findNextWaypoint( const Coord3D *pos ) const
{
	const Waypoint *best = nullptr;
	Real bestDistance = 0.0f;
	for (const Waypoint *way = TheTerrainLogic->getWaypointByName( RoadStart ); way && way->getLink( 0 ); way = way->getLink( 0 ))
	{
		const Real distance = getDistanceToSegmentSqr( *pos, *way->getLocation(), *way->getLink( 0 )->getLocation() );
		if (!best || distance < bestDistance)
		{
			best = way->getLink( 0 );
			bestDistance = distance;
		}
	}
	return best;
}

//-------------------------------------------------------------------------------------------------
/** Exactly along the road, through each other: many vehicles never get stuck and need no path finding.
	* The road winds from north to south, so the offset is taken diagonally: it is to the side on every part. */
//-------------------------------------------------------------------------------------------------
void AodWaveManager::drive( Object *obj, Real offset, const Waypoint *from ) const
{
	AIUpdateInterface *ai = obj->getAIUpdateInterface();
	if (!ai || !from)
		return;
	ai->aiFollowWaypointPathExact( from, CMD_FROM_SCRIPT );
	const Coord2D side = { offset, offset };
	ai->setPathFromWaypoint( from, &side );
}

//-------------------------------------------------------------------------------------------------
void AodWaveManager::spawn( const Pending& pending )
{
	Player *attacker = getAttacker();
	const Waypoint *start = TheTerrainLogic->getWaypointByName( RoadStart );
	const ThingTemplate *thing = TheThingFactory->findTemplate( pending.name );
	if (!attacker || !start || !start->getLink( 0 ) || !thing)
		return;
	Object *obj = TheThingFactory->newObject( thing, attacker->getDefaultTeam() );
	if (!obj)
		return;

	Coord3D pos = *start->getLocation();
	pos.x += pending.offset;
	pos.y += pending.offset;
	pos.z = TheTerrainLogic->getGroundHeight( pos.x, pos.y );
	const Coord3D *next = start->getLink( 0 )->getLocation();
	obj->setOrientation( atan2( next->y - start->getLocation()->y, next->x - start->getLocation()->x ) );
	obj->setPosition( &pos );
	for (BehaviorModule **m = obj->getBehaviorModules(); *m; ++m)
	{
		if (CreateModuleInterface *create = (*m)->getCreate())
			create->onBuildComplete();
	}
	attacker->getDefaultTeam()->setActive();
	TheAI->pathfinder()->addObjectToPathfindMap( obj );

	// They only drive, except for the anti-aircraft vehicles.
	if (!pending.antiAir)
		obj->setStatus( MAKE_OBJECT_STATUS_MASK( OBJECT_STATUS_NO_ATTACK ) );
	if (BodyModuleInterface *body = obj->getBodyModule())
		body->setMaxHealth( body->getMaxHealth() * pending.health, FULLY_HEAL );
	if (Drawable *draw = obj->getDrawable())
	{
		draw->setInstanceScale( draw->getInstanceScale() * pending.scale );
		if (pending.boss)
			draw->setTerrainDecal( TERRAIN_DECAL_BOSS );
	}

	const Unit unit = { obj->getID(), pending.offset, pending.boss, pending.health };
	m_units.push_back( unit );
	drive( obj, pending.offset, start->getLink( 0 ) );
}

//-------------------------------------------------------------------------------------------------
/** The row before is far enough away for the next one, however long and slow its vehicles are. */
//-------------------------------------------------------------------------------------------------
Bool AodWaveManager::isGateFree() const
{
	const ThingTemplate *next = TheThingFactory->findTemplate( m_queue.front().name );
	if (!next || m_units.empty() || TheGameLogic->getFrame() >= m_rowFrame + LongestRowDelay)
		return TRUE;

	const Real nextLength = next->getTemplateGeometryInfo().getMajorRadius() * m_queue.front().scale;
	const Coord3D *start = TheTerrainLogic->getWaypointByName( RoadStart )->getLocation();
	for (size_t i = m_units.size() > (size_t)Columns ? m_units.size() - Columns : 0; i < m_units.size(); ++i)
	{
		const Object *obj = TheGameLogic->findObjectByID( m_units[i].object );
		if (!obj || obj->isEffectivelyDead())
			continue;
		const Coord3D *pos = obj->getPosition();
		const Real free = obj->getGeometryInfo().getMajorRadius() + nextLength + RowGap;
		if (sqr( pos->x - m_units[i].offset - start->x ) + sqr( pos->y - m_units[i].offset - start->y ) < sqr( free ))
			return FALSE;
	}
	return TRUE;
}

//-------------------------------------------------------------------------------------------------
void AodWaveManager::startWave()
{
	const Definition& definition = getDefinition();
	Int column = 0;
	for (const Group& group : definition.waves[m_wave].groups)
	{
		if (group.boss)
			column = 0;
		for (Int i = 0; i < group.count; ++i)
		{
			Pending pending;
			pending.name = group.name;
			pending.newRow = column == 0;
			pending.health = group.health;
			pending.scale = group.scale;
			pending.offset = group.boss ? 0.0f : (column - Columns / 2) * LaneOffset;
			pending.boss = group.boss;
			pending.antiAir = group.antiAir;
			m_queue.push_back( pending );
			if (group.boss || ++column == Columns)
				column = 0;
		}
	}

	// Money for the wave before.
	if (m_wave > 0 && definition.reward > 0)
	{
		for (Int i = 0; i < MAX_SLOTS; ++i)
		{
			Player *player = i == m_attackerSlot ? nullptr : ThePlayerList->getPlayerFromSlotIndex( i );
			if (player && !player->isPlayerObserver() && player->isPlayerActive())
			{
				player->getMoney()->deposit( definition.reward );
				player->getScoreKeeper()->addMoneyEarned( definition.reward );
			}
		}
	}
	++m_wave;
	m_waveFrame = TheGameLogic->getFrame();
	m_nextFrame = 0;
}

//-------------------------------------------------------------------------------------------------
void AodWaveManager::update()
{
	Player *attacker = getAttacker();
	if (!attacker || m_lost || m_won)
		return;
	const UnsignedInt now = TheGameLogic->getFrame();

	if (m_wave < getWaveCount() && m_nextFrame != 0 && now >= m_nextFrame)
		startWave();

	if (!m_queue.empty() && isGateFree())
	{
		size_t row = 1;
		while (row < m_queue.size() && !m_queue[row].newRow)
			++row;
		for (size_t i = 0; i < row; ++i)
			spawn( m_queue[i] );
		m_queue.erase( m_queue.begin(), m_queue.begin() + row );
		m_rowFrame = now;
	}

	if (now % CheckDelay != 0)
		return;

	const Coord3D *goal = TheTerrainLogic->getWaypointByName( RoadEnd )->getLocation();
	for (size_t i = 0; i < m_units.size(); )
	{
		Object *obj = TheGameLogic->findObjectByID( m_units[i].object );
		if (!obj || obj->isDestroyed() || obj->isEffectivelyDead())
		{
			m_units.erase( m_units.begin() + i );
			continue;
		}
		if (obj->getControllingPlayer() != attacker)
		{
			// somebody took it: now it is a normal vehicle
			obj->clearStatus( MAKE_OBJECT_STATUS_MASK( OBJECT_STATUS_NO_ATTACK ) );
			if (m_units[i].boss && obj->getDrawable())
				obj->getDrawable()->setTerrainDecal( TERRAIN_DECAL_NONE );
			m_units.erase( m_units.begin() + i );
			continue;
		}
		const Coord3D *pos = obj->getPosition();
		if (sqr( pos->x - goal->x ) + sqr( pos->y - goal->y ) < sqr( GoalRadius ))
		{
			m_lost = TRUE;
			TheInGameUI->message( "GUI:AodThrough" );
			return;
		}
		const AIUpdateInterface *ai = obj->getAIUpdateInterface();
		if (ai && ai->isIdle())
			drive( obj, m_units[i].offset, findNextWaypoint( pos ) );
		++i;
	}

	if (m_units.empty() && m_queue.empty())
	{
		if (m_wave >= getWaveCount())
			m_won = TRUE;
		else if (m_wave > 0 && m_nextFrame == 0)
			m_nextFrame = now + getDefinition().clearDelay;
	}
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void AodWaveManager::crc( Xfer *xfer )
{
	xfer->xferInt( &m_wave );
	xfer->xferUnsignedInt( &m_nextFrame );
	for (Unit& unit : m_units)
		xfer->xferObjectID( &unit.object );
}

// ------------------------------------------------------------------------------------------------
/** Xfer method. The waves themselves come from the map.ini again.
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void AodWaveManager::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	xfer->xferInt( &m_attackerSlot );
	xfer->xferInt( &m_attacker );
	xfer->xferInt( &m_difficulty );
	xfer->xferInt( &m_wave );
	xfer->xferUnsignedInt( &m_waveFrame );
	xfer->xferUnsignedInt( &m_nextFrame );
	xfer->xferUnsignedInt( &m_rowFrame );
	xfer->xferBool( &m_lost );
	xfer->xferBool( &m_won );

	UnsignedShort count = (UnsignedShort)m_queue.size();
	xfer->xferUnsignedShort( &count );
	if (xfer->getXferMode() == XFER_LOAD)
		m_queue.assign( count, Pending() );
	for (Pending& pending : m_queue)
	{
		xfer->xferAsciiString( &pending.name );
		xfer->xferBool( &pending.newRow );
		xfer->xferReal( &pending.health );
		xfer->xferReal( &pending.scale );
		xfer->xferReal( &pending.offset );
		xfer->xferBool( &pending.boss );
		xfer->xferBool( &pending.antiAir );
	}

	count = (UnsignedShort)m_units.size();
	xfer->xferUnsignedShort( &count );
	if (xfer->getXferMode() == XFER_LOAD)
		m_units.assign( count, Unit() );
	for (Unit& unit : m_units)
	{
		xfer->xferObjectID( &unit.object );
		xfer->xferReal( &unit.offset );
		xfer->xferBool( &unit.boss );
		xfer->xferReal( &unit.health );
	}
}
