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

// FILE: PowerGrid.cpp ////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the power net of the general Thunder and Lightning (China).
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Energy.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameClient/LightningEffects.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/GridUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/PowerGrid.h"

PowerGridManager *TheGrids = nullptr;

static const UnsignedInt GridDelay = 10;						///< frames between two looks at the net
static const Real ShockLimit = 100.0f;							///< for a vehicle with ShockHealth
static const Real ShockHealth = 400.0f;
static const Real ShockLossPerFrame = 12.0f / LOGICFRAMES_PER_SECOND;
static const UnsignedInt ShockRestFrames = 6 * LOGICFRAMES_PER_SECOND;		///< so long nobody can paralyse it again

static Real getDistanceSqr( const Coord3D& a, const Coord3D& b )
{
	return sqr( a.x - b.x ) + sqr( a.y - b.y );
}

//-------------------------------------------------------------------------------------------------
PowerGridManager::PowerGridManager()
{
	reset();
}

//-------------------------------------------------------------------------------------------------
void PowerGridManager::reset()
{
	m_nodes.clear();
	m_links.clear();
	m_feeds.clear();
	m_shocks.clear();
	for (UnsignedInt& until : m_overchargedUntil)
		until = 0;
	m_nextFrame = 0;
}

//-------------------------------------------------------------------------------------------------
void PowerGridManager::addNode( ObjectID id )
{
	for (const GridNode& node : m_nodes)
	{
		if (node.object == id)
			return;
	}
	GridNode node = {};
	node.object = id;
	node.player = -1;
	m_nodes.push_back( node );
	m_nextFrame = 0;
}

//-------------------------------------------------------------------------------------------------
/** From the power plants on every mast hangs on the nearest one that is connected already. What remains
	* is connected with each other in the same way, but is dead. */
//-------------------------------------------------------------------------------------------------
void PowerGridManager::connect()
{
	m_links.clear();
	const size_t count = m_nodes.size();
	std::vector<char> done( count, 0 );
	for (size_t i = 0; i < count; ++i)
	{
		GridNode& node = m_nodes[i];
		node.powered = FALSE;
		if (!node.working)
		{
			done[i] = 1;
			continue;
		}
		const Player *player = ThePlayerList->getNthPlayer( node.player );
		if (node.source && player && player->getEnergy()->hasSufficientPower())
		{
			node.powered = TRUE;
			done[i] = 1;
		}
	}

	for (;;)
	{
		Int bestFrom = -1;
		Int bestTo = -1;
		Real bestDistance = 0.0f;
		for (size_t to = 0; to < count; ++to)
		{
			if (done[to])
				continue;
			for (size_t from = 0; from < count; ++from)
			{
				const GridNode& a = m_nodes[from];
				const GridNode& b = m_nodes[to];
				if (!done[from] || !a.working || a.player != b.player)
					continue;
				const Real distance = getDistanceSqr( a.pos, b.pos );
				if (distance > sqr( max( a.linkRange, b.linkRange ) ))
					continue;
				// with power first, then the shortest cable, then the older one
				const Bool better = bestTo < 0 || (a.powered && !m_nodes[bestFrom].powered)
					|| (a.powered == m_nodes[bestFrom].powered && distance < bestDistance);
				if (better)
				{
					bestFrom = (Int)from;
					bestTo = (Int)to;
					bestDistance = distance;
				}
			}
		}
		if (bestTo < 0)
		{
			// a new, dead net begins with the oldest one that is left
			size_t next = 0;
			while (next < count && done[next])
				++next;
			if (next == count)
				return;
			done[next] = 1;
			continue;
		}
		done[bestTo] = 1;
		m_nodes[bestTo].powered = m_nodes[bestFrom].powered;
		m_links.push_back( { m_nodes[bestFrom].object, m_nodes[bestTo].object, m_nodes[bestFrom].powered } );
	}
}

//-------------------------------------------------------------------------------------------------
void PowerGridManager::update()
{
	if (m_nodes.empty() && m_shocks.empty())
		return;
	const UnsignedInt now = TheGameLogic->getFrame();
	if (now < m_nextFrame)
		return;
	m_nextFrame = now + GridDelay;

	for (size_t i = 0; i < m_nodes.size(); )
	{
		const Object *obj = TheGameLogic->findObjectByID( m_nodes[i].object );
		const GridNodeUpdate *module = GridNodeUpdate::find( obj );
		if (!module || obj->isDestroyed() || obj->isEffectivelyDead())
		{
			m_nodes.erase( m_nodes.begin() + i );
			continue;
		}
		module->describe( &m_nodes[i] );
		++i;
	}
	connect();

	m_feeds.erase( std::remove_if( m_feeds.begin(), m_feeds.end(), []( const GridLink& feed )
		{ return !TheGameLogic->findObjectByID( feed.to ) || !TheGameLogic->findObjectByID( feed.from ); } ), m_feeds.end() );
	m_shocks.erase( std::remove_if( m_shocks.begin(), m_shocks.end(), [now]( const Shock& shock )
		{ return now >= shock.safeUntil && (Real)(now - shock.lastFrame) * ShockLossPerFrame >= shock.charge; } ), m_shocks.end() );

	// The cables are only drawn.
	if (TheLightningEffects)
	{
		TheLightningEffects->clearCables();
		for (const std::vector<GridLink> *links : { &m_links, &m_feeds })
		{
			for (const GridLink& link : *links)
				TheLightningEffects->reportCable( { link.from, link.to, link.powered } );
		}
	}
}

//-------------------------------------------------------------------------------------------------
const GridNode *PowerGridManager::findPower( const Player *player, const Coord3D *pos ) const
{
	const GridNode *best = nullptr;
	Real bestDistance = 0.0f;
	for (const GridNode& node : m_nodes)
	{
		if (!node.powered || !player || node.player != player->getPlayerIndex())
			continue;
		const Real distance = getDistanceSqr( node.pos, *pos );
		if (distance <= sqr( node.range ) && (!best || distance < bestDistance))
		{
			best = &node;
			bestDistance = distance;
		}
	}
	return best;
}

//-------------------------------------------------------------------------------------------------
const GridNode *PowerGridManager::findNearestPowered( const Player *player, const Coord3D *pos, Real range ) const
{
	const GridNode *best = nullptr;
	Real bestDistance = sqr( range );
	for (const GridNode& node : m_nodes)
	{
		if (!node.powered || !player || node.player != player->getPlayerIndex())
			continue;
		const Real distance = getDistanceSqr( node.pos, *pos );
		if (distance < bestDistance)
		{
			best = &node;
			bestDistance = distance;
		}
	}
	return best;
}

//-------------------------------------------------------------------------------------------------
void PowerGridManager::overcharge( const Player *player, UnsignedInt frames )
{
	m_overchargedUntil[ player->getPlayerIndex() ] = TheGameLogic->getFrame() + frames;
}

//-------------------------------------------------------------------------------------------------
Bool PowerGridManager::isOvercharged( const Player *player ) const
{
	return player && TheGameLogic->getFrame() < m_overchargedUntil[ player->getPlayerIndex() ];
}

//-------------------------------------------------------------------------------------------------
PowerGridManager::Shock& PowerGridManager::findShock( ObjectID id )
{
	for (Shock& shock : m_shocks)
	{
		if (shock.object == id)
			return shock;
	}
	const Shock shock = { id, 0.0f, TheGameLogic->getFrame(), 0 };
	m_shocks.push_back( shock );
	return m_shocks.back();
}

//-------------------------------------------------------------------------------------------------
void PowerGridManager::shock( Object *victim, Real charge, UnsignedInt frames )
{
	if (!victim || victim->isEffectivelyDead() || !victim->isKindOf( KINDOF_VEHICLE ) || victim->isKindOf( KINDOF_AIRCRAFT )
		|| victim->isKindOf( KINDOF_STRUCTURE ) || !victim->getBodyModule())
		return;

	const UnsignedInt now = TheGameLogic->getFrame();
	Shock& shock = findShock( victim->getID() );
	if (now < shock.safeUntil)
		return;
	shock.charge = max( shock.charge - (Real)(now - shock.lastFrame) * ShockLossPerFrame, 0.0f ) + charge;
	shock.lastFrame = now;

	const Real limit = ShockLimit * clamp( 0.5f, victim->getBodyModule()->getMaxHealth() / ShockHealth, 3.0f );
	if (shock.charge < limit)
		return;

	// What there is only one of recovers in half the time.
	if (victim->getTemplate()->getMaxSimultaneousOfType() == 1)
		frames /= 2;
	shock.charge = 0.0f;
	shock.safeUntil = now + frames + ShockRestFrames;
	victim->setDisabledUntil( DISABLED_PARALYZED, now + frames );
}

//-------------------------------------------------------------------------------------------------
void PowerGridManager::ground( Object *obj, UnsignedInt frames )
{
	Shock& shock = findShock( obj->getID() );
	shock.charge = 0.0f;
	shock.lastFrame = TheGameLogic->getFrame();
	shock.safeUntil = max( shock.safeUntil, TheGameLogic->getFrame() + frames );
}

//-------------------------------------------------------------------------------------------------
void PowerGridManager::setFeed( ObjectID user, ObjectID node )
{
	for (size_t i = 0; i < m_feeds.size(); ++i)
	{
		if (m_feeds[i].to != user)
			continue;
		if (node == INVALID_ID)
			m_feeds.erase( m_feeds.begin() + i );
		else
			m_feeds[i].from = node;
		return;
	}
	if (node != INVALID_ID)
		m_feeds.push_back( { node, user, TRUE } );
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void PowerGridManager::crc( Xfer *xfer )
{
	for (GridNode& node : m_nodes)
	{
		xfer->xferObjectID( &node.object );
		xfer->xferBool( &node.powered );
	}
	for (Shock& shock : m_shocks)
	{
		xfer->xferObjectID( &shock.object );
		xfer->xferReal( &shock.charge );
	}
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void PowerGridManager::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UnsignedShort count = (UnsignedShort)m_nodes.size();
	xfer->xferUnsignedShort( &count );
	if (xfer->getXferMode() == XFER_LOAD)
		m_nodes.assign( count, GridNode() );
	for (GridNode& node : m_nodes)
	{
		xfer->xferObjectID( &node.object );
		xfer->xferInt( &node.player );
		xfer->xferCoord3D( &node.pos );
		xfer->xferReal( &node.range );
		xfer->xferReal( &node.linkRange );
		xfer->xferBool( &node.source );
		xfer->xferBool( &node.working );
		xfer->xferBool( &node.powered );
	}

	count = (UnsignedShort)m_shocks.size();
	xfer->xferUnsignedShort( &count );
	if (xfer->getXferMode() == XFER_LOAD)
		m_shocks.assign( count, Shock() );
	for (Shock& shock : m_shocks)
	{
		xfer->xferObjectID( &shock.object );
		xfer->xferReal( &shock.charge );
		xfer->xferUnsignedInt( &shock.lastFrame );
		xfer->xferUnsignedInt( &shock.safeUntil );
	}

	count = MAX_PLAYER_COUNT;
	xfer->xferUnsignedShort( &count );
	for (Int i = 0; i < count; ++i)
	{
		UnsignedInt none = 0;
		xfer->xferUnsignedInt( i < MAX_PLAYER_COUNT ? &m_overchargedUntil[i] : &none );
	}
	xfer->xferUnsignedInt( &m_nextFrame );
}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void PowerGridManager::loadPostProcess()
{
	m_links.clear();		// drawn again with the next look at the net
	m_feeds.clear();
}
