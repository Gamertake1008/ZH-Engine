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

// FILE: Takeover.h ///////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: a player controls enemy turrets and vehicles for some seconds (General
// Mercer: Ghost, Overlord-Virus). Afterwards they go back to the team they came from.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/GameType.h"
#include "Common/KindOf.h"
#include "Common/Snapshot.h"
#include "Common/SubsystemInterface.h"
#include "Common/Team.h"

class Object;
class Player;

//-------------------------------------------------------------------------------------------------
class TakeoverManager : public SubsystemInterface, public Snapshot
{
public:

	TakeoverManager();

	virtual void init() override { }
	virtual void reset() override;
	virtual void update() override;		///< Gives back what is due. Before the objects update

	/** Turrets, and vehicles on the ground. Not: aircraft, dozers (they could build the enemy's buildings),
		tunnels, motorcycles without their driver, and what a player can only have once. */
	Bool canTakeOver( const Object *obj, const Player *by ) const;
	Bool takeOver( Object *obj, Player *by, UnsignedInt frames );

	/// Everything that this player has borrowed or lent goes back now, for example because he has lost.
	void endAllOf( const Player *player );

	Bool isTakenOver( ObjectID id ) const { return find( id ) != nullptr; }
	UnsignedInt getEndFrame( ObjectID id ) const;		///< 0 = not taken over

	/// While an object changes sides here it is not captured for good: no score, the computer does not sell it.
	Bool isSwitching() const { return m_switching; }

	/// Has the player lent something of this kind? It is still his when it comes to losing the game.
	Bool hasLent( const Player *player, const KindOfMaskType& mustBe, const KindOfMaskType& mustNotBe ) const;

protected:

	virtual void crc( Xfer *xfer ) override;
	virtual void xfer( Xfer *xfer ) override;
	virtual void loadPostProcess() override { }

private:

	struct Takeover
	{
		ObjectID object;
		TeamID homeTeam;
		Int homePlayer;
		Int borrower;
		UnsignedInt endFrame;
	};

	const Takeover *find( ObjectID id ) const;
	void giveBack( const Takeover& takeover );
	void switchTeam( Object *obj, Team *team );

	std::vector<Takeover> m_takeovers;		///< In the order they happened, the same on all computers
	Bool m_switching;

};

extern TakeoverManager *TheTakeovers;
