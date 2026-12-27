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

// FILE: AodWaves.h ///////////////////////////////////////////////////////////////////////////////
// Judgement 27/12/2026: "Art of Defense". A computer player sends waves along one road, everybody else defends
// the end of it together. The first vehicle that gets there ends the game.
//
// A map becomes an AOD map by blocks "AodWaves EASY|MEDIUM|HARD" in its map.ini and by the waypoints AOD_Weg_01
// (linked with each other up to) AOD_Kern. The difficulty of the computer player chooses the block.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/GameCommon.h"
#include "Common/GameType.h"
#include "Common/Snapshot.h"
#include "Common/SubsystemInterface.h"

class GameInfo;
class INI;
class Object;
class Player;
class ThingTemplate;
class Waypoint;

//-------------------------------------------------------------------------------------------------
class AodWaveManager : public SubsystemInterface, public Snapshot
{
public:
	enum { DIFFICULTIES = 3 };

	/// one line of a wave
	struct Group
	{
		AsciiString name;
		Int count;
		Real health;						///< factor for the hit points
		Real scale;							///< factor for the size of the model
		Bool boss;
		Bool antiAir;						///< shoots at aircraft while it drives
	};
	struct Wave
	{
		std::vector<Group> groups;
	};
	/// one "AodWaves" block
	struct Definition
	{
		UnsignedInt firstDelay;		///< frames until the first wave comes
		UnsignedInt clearDelay;		///< frames from the end of a wave to the next one
		Int reward;								///< money for every defender per wave
		Real bounty;							///< part of the price of a destroyed vehicle that is paid out
		std::vector<Wave> waves;
	};

	AodWaveManager();
	virtual void init() override {}
	virtual void reset() override;
	virtual void update() override;

	static void parseDefinition( INI *ini );

	void arrangeSlots( GameInfo *game );				///< map is loaded, sides are not made yet: who attacks and from where
	void begin();																///< players exist

	Bool isActive() const { return m_attackerSlot >= 0; }
	Bool isAttackerSlot( Int slot ) const { return slot >= 0 && slot == m_attackerSlot; }
	Bool isAttacker( const Player *player ) const;
	Bool isDefeated( const Player *player ) const;	///< only for active games, on top of the usual rules
	Bool mayAttack( const Object *source, const Object *victim ) const;	///< the vehicles of the waves only shoot at aircraft
	Real getNormalHealth( const Object *obj ) const;	///< hit points without the factor of the wave, for everything that heals a percentage
	Bool isOnRoad( const Coord3D *pos, Real radius ) const;
	Real getBounty( const Player *player ) const;
	std::vector<AsciiString> getThingNames() const;	///< everything the waves of this game bring

	// for drawing
	Int getWave() const { return m_wave; }			///< 0: none yet
	Int getWaveCount() const;
	Int getSecondsLeft() const;									///< until the next wave, 0: this one is not over yet, or no more
	Int getEnemyCount() const { return (Int)(m_units.size() + m_queue.size()); }
	const Object *getBoss() const;							///< the one that came first
	UnsignedInt getWaveFrame() const { return m_waveFrame; }
	Bool isLost() const { return m_lost; }
	Bool isWon() const { return m_won; }

protected:
	virtual void crc( Xfer *xfer ) override;
	virtual void xfer( Xfer *xfer ) override;
	virtual void loadPostProcess() override {}

private:
	struct Pending
	{
		AsciiString name;
		Bool newRow;
		Real health;
		Real scale;
		Real offset;						///< to the side of the middle of the road
		Bool boss;
		Bool antiAir;
	};
	struct Unit
	{
		ObjectID object;
		Real offset;
		Bool boss;
		Real health;						///< factor for the hit points
	};

	const Definition& getDefinition() const { return m_definitions[m_difficulty]; }
	Player *getAttacker() const;
	void startWave();
	Bool isGateFree() const;
	void spawn( const Pending& pending );
	void drive( Object *obj, Real offset, const Waypoint *from ) const;
	const Waypoint *findNextWaypoint( const Coord3D *pos ) const;

	Definition m_definitions[DIFFICULTIES];
	std::vector<Pending> m_queue;
	std::vector<Unit> m_units;
	Int m_attackerSlot;
	Int m_attacker;						///< player index
	Int m_difficulty;
	Int m_wave;
	UnsignedInt m_waveFrame;	///< the last wave began
	UnsignedInt m_nextFrame;	///< the next wave begins, 0: when this one is destroyed
	UnsignedInt m_rowFrame;		///< the last row came out of the gate
	Bool m_lost;
	Bool m_won;
};

extern AodWaveManager *TheAodWaves;
