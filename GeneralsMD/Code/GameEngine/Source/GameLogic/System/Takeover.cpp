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

// FILE: Takeover.cpp /////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: a player controls enemy turrets and vehicles for some seconds (General
// Mercer: Ghost, Overlord-Virus). Afterwards they go back to the team they came from.
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/Radar.h"
#include "Common/ThingTemplate.h"
#include "Common/Xfer.h"
#include "GameClient/Eva.h"
#include "GameLogic/AI.h"
#include "GameLogic/Dome.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/BehaviorModule.h"
#include "GameLogic/Module/ContainModule.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include "GameLogic/Module/SlavedUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Takeover.h"

TakeoverManager *TheTakeovers = nullptr;

//-------------------------------------------------------------------------------------------------
TakeoverManager::TakeoverManager() :
	m_nextFieldID(1),
	m_switching(FALSE)
{
}

//-------------------------------------------------------------------------------------------------
void TakeoverManager::reset()
{
	m_takeovers.clear();
	m_fields.clear();
	m_nextFieldID = 1;
	m_switching = FALSE;
}

//-------------------------------------------------------------------------------------------------
const Takeover *TakeoverManager::find( ObjectID id ) const
{
	for (const Takeover& takeover : m_takeovers)
	{
		if (takeover.object == id)
			return &takeover;
	}
	return nullptr;
}

//-------------------------------------------------------------------------------------------------
UnsignedInt TakeoverManager::getEndFrame( ObjectID id ) const
{
	const Takeover *takeover = find( id );
	return takeover ? takeover->endFrame : 0;
}

//-------------------------------------------------------------------------------------------------
Bool TakeoverManager::canTakeOver( const Object *obj, const Player *by ) const
{
	if (!obj || !by || !by->getDefaultTeam() || by->isPlayerDead())
		return FALSE;
	if (obj->isEffectivelyDead() || obj->isDestroyed() || obj->isContained())
		return FALSE;
	if (obj->testStatus( OBJECT_STATUS_UNDER_CONSTRUCTION ) || obj->testStatus( OBJECT_STATUS_SOLD ))
		return FALSE;

	// From an enemy, not from a third player who has borrowed it, too.
	const Player *owner = obj->getControllingPlayer();
	if (!owner || obj->isNeutralControlled() || by->getRelationship( obj->getTeam() ) != ENEMIES || isTakenOver( obj->getID() ))
		return FALSE;

	// What there is only one of, like heroes and the Super-Mech.
	if (obj->getTemplate()->getMaxSimultaneousOfType() == 1)
		return FALSE;

	const ContainModuleInterface *contain = obj->getContain();
	if (obj->isKindOf( KINDOF_STRUCTURE ))
	{
		// A tunnel would take its whole network with it.
		return (obj->isKindOf( KINDOF_FS_BASE_DEFENSE ) || obj->isKindOf( KINDOF_TECH_BASE_DEFENSE ))
			&& !(contain && contain->isTunnelContain());
	}

	return obj->isKindOf( KINDOF_VEHICLE ) && !obj->isKindOf( KINDOF_AIRCRAFT ) && !obj->isKindOf( KINDOF_DOZER )
		&& !obj->isKindOf( KINDOF_DRONE ) && !obj->isDisabledByType( DISABLED_UNMANNED );
}

//-------------------------------------------------------------------------------------------------
Bool TakeoverManager::takeOver( Object *obj, Player *by, UnsignedInt frames )
{
	if (frames == 0 || !canTakeOver( obj, by ))
		return FALSE;

	const Takeover takeover = { obj->getID(), obj->getTeam()->getID(), obj->getControllingPlayer()->getPlayerIndex(),
		by->getPlayerIndex(), TheGameLogic->getFrame(), TheGameLogic->getFrame() + frames };

	// Tell the victim, like when a vehicle is stolen for good.
	TheRadar->tryInfiltrationEvent( obj );
	if (obj->isLocallyViewed())
		TheEva->setShouldPlay( obj->isKindOf( KINDOF_STRUCTURE ) ? EVA_BuildingStolen : EVA_VehicleStolen );

	m_takeovers.push_back( takeover );
	switchTeam( obj, by->getDefaultTeam() );
	return TRUE;
}

//-------------------------------------------------------------------------------------------------
void TakeoverManager::switchTeam( Object *obj, Team *team )
{
	Player *oldOwner = obj->getControllingPlayer();

	// Whatever is being bought there is paid back to the one who bought it.
	if (ProductionUpdateInterface *production = obj->getProductionUpdateInterface())
		production->cancelAndRefundAllProduction();

	// Passengers get out before, still on their own side: a garrisoned building goes back to its first
	// team with the last man who leaves. The driver of a motorcycle stays, see RiderChangeContain::onCapture.
	ContainModuleInterface *contain = obj->getContain();
	if (contain && contain->isKickOutOnCapture() && !contain->isRiderChangeContain() && contain->getContainCount() > 0)
		contain->removeAllContained( TRUE );

	// Drones and the soldiers of a Stinger site belong to it.
	std::vector<Object *> slaves;
	for (Object *other = TheGameLogic->getFirstObject(); other; other = other->getNextObject())
	{
		if (other->isEffectivelyDead())
			continue;
		for (BehaviorModule **module = other->getBehaviorModules(); *module; ++module)
		{
			const SlavedUpdateInterface *slaved = (*module)->getSlavedUpdateInterface();
			if (slaved && slaved->getSlaverID() == obj->getID())
			{
				slaves.push_back( other );
				break;
			}
		}
	}

	m_switching = TRUE;
	obj->setTeam( team );
	for (Object *slave : slaves)
		slave->setTeam( team );
	m_switching = FALSE;

	// Nobody finishes an order of the other side.
	slaves.push_back( obj );
	for (Object *changed : slaves)
	{
		if (AIUpdateInterface *ai = changed->getAIUpdateInterface())
			ai->aiIdle( CMD_FROM_AI );
		if (oldOwner && oldOwner != changed->getControllingPlayer())
			TheGameLogic->deselectObject( changed, oldOwner->getPlayerMask(), TRUE );
	}
}

//-------------------------------------------------------------------------------------------------
void TakeoverManager::giveBack( const Takeover& takeover )
{
	Object *obj = TheGameLogic->findObjectByID( takeover.object );
	if (!obj || obj->isEffectivelyDead() || obj->isDestroyed())
		return;

	// Someone else has it for good by now: hijacked, or without its driver.
	const Player *owner = obj->getControllingPlayer();
	if (!owner || owner->getPlayerIndex() != takeover.borrower)
		return;

	Player *home = ThePlayerList->getNthPlayer( takeover.homePlayer );
	if (!home || home->isPlayerDead())
	{
		obj->kill();	// like all the others of this player
		return;
	}

	Team *team = TheTeamFactory->findTeamByID( takeover.homeTeam );
	if (!team || team->getControllingPlayer() != home)
		team = home->getDefaultTeam();
	switchTeam( obj, team );
}

//-------------------------------------------------------------------------------------------------
void TakeoverManager::update()
{
	const UnsignedInt now = TheGameLogic->getFrame();
	for (size_t i = 0; i < m_takeovers.size(); )
	{
		const Takeover takeover = m_takeovers[i];
		const Object *obj = TheGameLogic->findObjectByID( takeover.object );
		const Bool gone = !obj || obj->isEffectivelyDead() || !obj->getControllingPlayer()
			|| obj->getControllingPlayer()->getPlayerIndex() != takeover.borrower;
		if (!gone && now < takeover.endFrame)
		{
			++i;
			continue;
		}

		m_takeovers.erase( m_takeovers.begin() + i );
		if (!gone)
			giveBack( takeover );
	}

	for (size_t i = 0; i < m_fields.size(); )
	{
		if (now < m_fields[i].strikeFrame)
		{
			++i;
			continue;
		}
		const TakeoverField field = m_fields[i];
		m_fields.erase( m_fields.begin() + i );
		strike( field );
	}
}

//-------------------------------------------------------------------------------------------------
void TakeoverManager::addField( const Player *player, const Coord3D *center, Real radius, UnsignedInt warningFrames, UnsignedInt frames, Int maxTargets )
{
	const UnsignedInt now = TheGameLogic->getFrame();
	const TakeoverField field = { m_nextFieldID++, player->getPlayerIndex(), *center, radius, now, now + warningFrames, frames, maxTargets };
	m_fields.push_back( field );
}

//-------------------------------------------------------------------------------------------------
void TakeoverManager::strike( const TakeoverField& field )
{
	Player *player = ThePlayerList->getNthPlayer( field.player );
	if (!player)
		return;

	struct Target
	{
		Real distanceSqr;
		Object *obj;
	};
	std::vector<Target> targets;
	{
		SimpleObjectIterator *iter = ThePartitionManager->iterateObjectsInRange( &field.center, field.radius, FROM_CENTER_2D );
		MemoryPoolObjectHolder hold( iter );
		for (Object *obj = iter->first(); obj; obj = iter->next())
		{
			if (!obj->isKindOf( KINDOF_VEHICLE ) || !canTakeOver( obj, player ) || TheDomes->covers( player, obj ))
				continue;
			const Coord3D *pos = obj->getPosition();
			targets.push_back( { sqr( pos->x - field.center.x ) + sqr( pos->y - field.center.y ), obj } );
		}
	}
	std::sort( targets.begin(), targets.end(), []( const Target& a, const Target& b )
		{ return a.distanceSqr != b.distanceSqr ? a.distanceSqr < b.distanceSqr : a.obj->getID() < b.obj->getID(); } );

	Int taken = 0;
	for (const Target& target : targets)
	{
		if (taken >= field.maxTargets)
			break;
		if (takeOver( target.obj, player, field.frames ))
			++taken;
	}
}

//-------------------------------------------------------------------------------------------------
void TakeoverManager::endAllOf( const Player *player )
{
	const Int index = player->getPlayerIndex();
	m_fields.erase( std::remove_if( m_fields.begin(), m_fields.end(), [index]( const TakeoverField& field ) { return field.player == index; } ), m_fields.end() );
	for (size_t i = 0; i < m_takeovers.size(); )
	{
		const Takeover takeover = m_takeovers[i];
		if (takeover.homePlayer != index && takeover.borrower != index)
		{
			++i;
			continue;
		}

		m_takeovers.erase( m_takeovers.begin() + i );
		giveBack( takeover );
	}
}

//-------------------------------------------------------------------------------------------------
Bool TakeoverManager::hasLent( const Player *player, const KindOfMaskType& mustBe, const KindOfMaskType& mustNotBe ) const
{
	for (const Takeover& takeover : m_takeovers)
	{
		if (takeover.homePlayer != player->getPlayerIndex())
			continue;
		const Object *obj = TheGameLogic->findObjectByID( takeover.object );
		if (obj && !obj->isEffectivelyDead() && !obj->isDestroyed() && obj->isKindOfMulti( mustBe, mustNotBe )
			&& obj->getControllingPlayer() && obj->getControllingPlayer()->getPlayerIndex() == takeover.borrower)
			return TRUE;
	}
	return FALSE;
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void TakeoverManager::crc( Xfer *xfer )
{
	for (Takeover& takeover : m_takeovers)
	{
		xfer->xferObjectID( &takeover.object );
		xfer->xferUnsignedInt( &takeover.endFrame );
	}
	for (TakeoverField& field : m_fields)
	{
		xfer->xferUnsignedInt( &field.id );
		xfer->xferUnsignedInt( &field.strikeFrame );
	}
}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version
	* 2: When a takeover began, the fields */
// ------------------------------------------------------------------------------------------------
void TakeoverManager::xfer( Xfer *xfer )
{
	XferVersion currentVersion = 2;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	UnsignedShort count = (UnsignedShort)m_takeovers.size();
	xfer->xferUnsignedShort( &count );
	if (xfer->getXferMode() == XFER_LOAD)
		m_takeovers.assign( count, Takeover() );
	for (Takeover& takeover : m_takeovers)
	{
		xfer->xferObjectID( &takeover.object );
		xfer->xferUser( &takeover.homeTeam, sizeof(takeover.homeTeam) );
		xfer->xferInt( &takeover.homePlayer );
		xfer->xferInt( &takeover.borrower );
		xfer->xferUnsignedInt( &takeover.endFrame );
		if (version >= 2)
			xfer->xferUnsignedInt( &takeover.startFrame );
	}
	if (version < 2)
		return;

	xfer->xferUnsignedInt( &m_nextFieldID );
	count = (UnsignedShort)m_fields.size();
	xfer->xferUnsignedShort( &count );
	if (xfer->getXferMode() == XFER_LOAD)
		m_fields.assign( count, TakeoverField() );
	for (TakeoverField& field : m_fields)
	{
		xfer->xferUnsignedInt( &field.id );
		xfer->xferInt( &field.player );
		xfer->xferCoord3D( &field.center );
		xfer->xferReal( &field.radius );
		xfer->xferUnsignedInt( &field.startFrame );
		xfer->xferUnsignedInt( &field.strikeFrame );
		xfer->xferUnsignedInt( &field.frames );
		xfer->xferInt( &field.maxTargets );
	}
}
