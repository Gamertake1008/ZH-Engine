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

// FILE: Scrapyard.h //////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the scrap of the Scrap Baron (GLA). While he is in the game destroyed vehicles
// leave a wreck, aircraft and buildings a heap. His haulers bring them to his press; there the scrap is a
// stock of the player. With it his new vehicles come out of the factory as veterans, elites or heroes, as
// he has switched it. His welders put a wreck together again.
// 25/12/2026: the scrap is his second money. Units and upgrades have a ScrapCost, he can trade it, he takes
// his own vehicles apart, and beside his headquarters is a mountain of it.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/GameCommon.h"
#include "Common/GameType.h"
#include "Common/Snapshot.h"
#include "Common/SubsystemInterface.h"

class Object;
class Player;

//-------------------------------------------------------------------------------------------------
/** From whom the scrap is. The first wreck of each side shows the baron how its weapon works. */
enum ScrapOrigin CPP_11(: Int)
{
	SCRAP_FROM_AMERICA = 1 << 0,
	SCRAP_FROM_CHINA = 1 << 1,
	SCRAP_FROM_GLA = 1 << 2,
};

//-------------------------------------------------------------------------------------------------
struct ScrapAccount
{
	Int stock;
	Int level;					///< VeterancyLevel of new vehicles, 0: he keeps his scrap
	Int cost;						///< for each of them
	Int delivered;			///< ScrapOrigin bits
};

//-------------------------------------------------------------------------------------------------
class ScrapyardManager : public SubsystemInterface, public Snapshot
{
public:

	ScrapyardManager();

	virtual void init() override { }
	virtual void reset() override;
	virtual void update() override;		///< What has died and is gone now leaves its wreck. Before the objects update

	Bool isCollecting() const;				///< Is there a player who collects wrecks? If not nothing here changes the game
	static Bool isCollector( const Player *player );

	void onDeath( const Object *obj );

	const ScrapAccount& getAccount( const Player *player ) const;
	void deliver( const Player *player, Int scrap, Int origins );
	Bool canPay( const Player *player, Int scrap ) const { return scrap <= 0 || (player && getAccount( player ).stock >= scrap); }
	Bool pay( const Player *player, Int scrap );			///< FALSE and nothing taken if there is not enough
	void refund( const Player *player, Int scrap );
	/// What the press makes of it: as much as its wreck, and half of the scrap it has cost.
	static Int getScrapOf( const Object *obj );
	void setLevel( const Player *player, Int level, Int cost );
	void onVehicleBuilt( Object *obj );		///< Pays for its rank if there is enough

	Object *createHeap( const Coord3D *pos, Real angle, Int scrap, Int origins );
	/// The wreck drives again, for this player. The wreck is gone then.
	Object *revive( Object *wreck, Player *player, Real healthPercent );
	Bool canRevive( const Object *wreck, const Player *player ) const;

protected:

	virtual void crc( Xfer *xfer ) override;
	virtual void xfer( Xfer *xfer ) override;
	virtual void loadPostProcess() override { }

private:

	struct Dying
	{
		ObjectID object;
		AsciiString thing;				///< empty: only a heap
		Coord3D pos;							///< where it was last
		Real angle;
		Int scrap;
		Int origins;
		UnsignedInt since;
	};

	Object *createWreck( const Dying& dying );

	std::vector<Dying> m_dying;		///< In the order they died, the same on all computers
	ScrapAccount m_accounts[ MAX_PLAYER_COUNT ];

};

extern ScrapyardManager *TheScrapyards;
