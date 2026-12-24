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

// FILE: PowerGrid.h //////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the power net of the general Thunder and Lightning (China). Masts carry the power
// from the power plants to the front. Close to a mast that has power his weapons are at full strength and
// paralyse vehicles, elsewhere they are weak. If a mast falls everything behind it is dead.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/GameCommon.h"
#include "Common/GameType.h"
#include "Common/Snapshot.h"
#include "Common/SubsystemInterface.h"

class Object;
class Player;

//-------------------------------------------------------------------------------------------------
struct GridNode
{
	ObjectID object;
	Int player;
	Coord3D pos;
	Real range;							///< weapons this close have power
	Real linkRange;					///< another mast this close can be connected
	Bool source;						///< a power plant
	Bool working;						///< it stands and is not disabled
	Bool powered;
};

//-------------------------------------------------------------------------------------------------
/** A cable. For drawing. */
struct GridLink
{
	ObjectID from;
	ObjectID to;
	Bool powered;
};

//-------------------------------------------------------------------------------------------------
class PowerGridManager : public SubsystemInterface, public Snapshot
{
public:

	PowerGridManager();

	virtual void init() override { }
	virtual void reset() override;
	virtual void update() override;		///< Before the objects update

	void addNode( ObjectID id );				///< Knows it already: nothing happens

	/// The nearest node of this player that gives power here.
	const GridNode *findPower( const Player *player, const Coord3D *pos ) const;
	/// The nearest one to this place at all that has power.
	const GridNode *findNearestPowered( const Player *player, const Coord3D *pos, Real range ) const;

	void overcharge( const Player *player, UnsignedInt frames );
	Bool isOvercharged( const Player *player ) const;

	/// A hit of a lightning weapon. Enough of them, and the vehicle stands still for a while.
	void shock( Object *victim, Real charge, UnsignedInt frames );
	/// Takes the charge off and protects against more of it for a while.
	void ground( Object *obj, UnsignedInt frames );

	/// For the drawing.
	const std::vector<GridNode>& getNodes() const { return m_nodes; }
	const std::vector<GridLink>& getLinks() const { return m_links; }
	void setFeed( ObjectID user, ObjectID node );		///< the cable to a building, INVALID_ID: none
	const std::vector<GridLink>& getFeeds() const { return m_feeds; }

protected:

	virtual void crc( Xfer *xfer ) override;
	virtual void xfer( Xfer *xfer ) override;
	virtual void loadPostProcess() override;

private:

	struct Shock
	{
		ObjectID object;
		Real charge;
		UnsignedInt lastFrame;
		UnsignedInt safeUntil;
	};

	Shock& findShock( ObjectID id );
	void connect();

	std::vector<GridNode> m_nodes;			///< In the order they came, the same on all computers
	std::vector<GridLink> m_links;
	std::vector<GridLink> m_feeds;			///< Drawing only, not saved
	std::vector<Shock> m_shocks;
	UnsignedInt m_overchargedUntil[ MAX_PLAYER_COUNT ];
	UnsignedInt m_nextFrame;

};

extern PowerGridManager *TheGrids;
