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

// FILE: WreckUpdate.h ////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the Scrap Baron (GLA).
// WreckUpdate: a wreck or a heap of scrap on the battlefield.
// WreckHaulerUpdate: his truck fetches them on its own and brings them to the next press.
// WreckWelderUpdate: his worker puts a wreck together again.
// ScrapYardUpdate: the press, where the scrap becomes a stock.
// 25/12/2026: a wreck can be a trap or a mountain of scrap that never quite runs out; ScrapMountainUpdate
// puts one beside the headquarters. The press takes own vehicles apart.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/Science.h"
#include "GameLogic/Module/UpdateModule.h"

class FXList;
class Thing;
class ThingTemplate;
class WeaponTemplate;

//-------------------------------------------------------------------------------------------------
class WreckUpdateModuleData : public UpdateModuleData
{
public:

	UnsignedInt m_lifetime;			///< (frames) so long it lies there
	UnsignedInt m_fadeFrames;
	Int m_scrap;								///< if nobody has set it: what lies there after the scrap rain
	Int m_supply;								///< a mountain: a truck takes m_scrap each time; after so much it takes longest
	Int m_slowest;							///< so many times as long as at first
	const WeaponTemplate *m_trapWeapon;	///< when it has become a trap
	Real m_trapRange;
	UnsignedInt m_trapFrames;		///< so long the trap stays

	WreckUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class WreckUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( WreckUpdate, "WreckUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( WreckUpdate, WreckUpdateModuleData )

public:

	WreckUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	static WreckUpdate *find( const Object *obj );

	void setWreck( const AsciiString& thing, Int scrap, Int origins );
	const ThingTemplate *getThing() const;		///< What it was, null for a heap
	Int getScrap() const { return m_scrap; }
	Int getOrigins() const { return m_origins; }

	/// So that two trucks do not drive to the same wreck.
	Bool isFreeFor( ObjectID hauler ) const;
	void claim( ObjectID hauler ) { m_claimedBy = hauler; }

	Bool isMountain() const { return getWreckUpdateModuleData()->m_supply > 0; }
	UnsignedInt getLoadFrames( UnsignedInt frames ) const;		///< the emptier the mountain the longer
	Int takeLoad();																						///< from the mountain

	void makeTrap( const Player *player );
	Bool isTrap() const { return m_trapPlayer >= 0; }
	Bool isTrapOf( const Player *player ) const;							///< or of an ally: he knows of it

	virtual UpdateSleepTime update() override;

protected:

	Bool springTrap();

	AsciiString m_thing;
	Int m_scrap;
	Int m_origins;							///< ScrapOrigin bits
	ObjectID m_claimedBy;
	UnsignedInt m_endFrame;
	Bool m_fading;
	Int m_trapPlayer;						///< who has made it a trap, else -1
	Int m_mined;								///< so much scrap has been taken from the mountain
	Int m_shownHeaps;						///< drawing only, not saved
	Bool m_painted;							///< drawing only, not saved
	Bool m_placed;							///< in the map of the pathfinder; not saved, after loading the game puts everything there itself

};

//-------------------------------------------------------------------------------------------------
class WreckHaulerUpdateModuleData : public UpdateModuleData
{
public:

	Int m_capacity;							///< so many wrecks it carries
	Real m_searchRange;
	UnsignedInt m_loadFrames;
	UnsignedInt m_unloadFrames;
	UnsignedInt m_restFrames;		///< after an order of the player it waits so long before it looks for wrecks again

	WreckHaulerUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class WreckHaulerUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( WreckHaulerUpdate, "WreckHaulerUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( WreckHaulerUpdate, WreckHaulerUpdateModuleData )

public:

	WreckHaulerUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	Int getCargo() const { return m_cargo; }
	virtual UpdateSleepTime update() override;

protected:

	enum HaulerTask CPP_11(: Int) { TASK_SEEK, TASK_TO_WRECK, TASK_LOAD, TASK_TO_YARD, TASK_UNLOAD };

	void setTask( HaulerTask task, UnsignedInt frames = 0 );
	void letGo();
	Bool driveTo( const Coord3D *pos, Real reach );		///< TRUE when it is there
	Object *findWreck() const;
	Object *findYard() const;

	Int m_task;
	ObjectID m_target;
	ObjectID m_unreachable;			///< the last one it could not get to
	Int m_cargo;
	Int m_origins;
	Int m_wrecks;								///< on its back
	UnsignedInt m_nextFrame;
	Int m_tries;

};

//-------------------------------------------------------------------------------------------------
class WreckWelderUpdateModuleData : public UpdateModuleData
{
public:

	UnsignedInt m_weldFrames;
	Real m_health;							///< part of its health that the vehicle has then
	Real m_price;								///< part of the build cost
	ScienceType m_fasterScience;	///< with it the welding takes half the time
	const FXList *m_weldFX;
	const FXList *m_doneFX;
	Bool m_makesTraps;					///< it does not put the wreck together, it hides a charge in it

	WreckWelderUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class WreckWelderUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( WreckWelderUpdate, "WreckWelderUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( WreckWelderUpdate, WreckWelderUpdateModuleData )

public:

	WreckWelderUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	static WreckWelderUpdate *find( const Object *obj );
	Bool canWorkOn( const Object *wreck ) const;
	Object *findWreckNear( const Coord3D *pos, Real radius ) const;

	void weld( Object *wreck );
	virtual UpdateSleepTime update() override;

protected:

	void stop();

	ObjectID m_wreck;
	Bool m_welding;
	UnsignedInt m_doneFrame;

};

//-------------------------------------------------------------------------------------------------
class ScrapYardUpdateModuleData : public UpdateModuleData
{
public:

	ScienceType m_americanLoot;		///< granted when the first wreck of this side comes in
	ScienceType m_chineseLoot;
	ScienceType m_glaLoot;
	Int m_scrapPerHeap;						///< so much scrap shows the next heap (HAUFEN01..)
	UnsignedInt m_pressFrames;		///< so long the press moves
	std::vector<AsciiString> m_notPressed;	///< never taken apart, e.g. what comes in packs for the price of one
	const FXList *m_deliverFX;

	ScrapYardUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class ScrapYardUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( ScrapYardUpdate, "ScrapYardUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( ScrapYardUpdate, ScrapYardUpdateModuleData )

public:

	ScrapYardUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	static ScrapYardUpdate *find( const Object *obj );

	void deliver( Int scrap, Int origins );
	/// The own vehicle closest to this point drives here and becomes scrap. FALSE if there is none.
	Bool orderToPress( const Coord3D *pos, Real radius );
	virtual UpdateSleepTime update() override;

protected:

	struct Ordered
	{
		ObjectID object;
		Int tries;
	};

	void pressOrdered();

	UnsignedInt m_pressEndFrame;
	std::vector<Ordered> m_ordered;	///< on their way here to be taken apart
	Int m_shownHeaps;							///< drawing only, not saved

};

//-------------------------------------------------------------------------------------------------
class ScrapMountainUpdateModuleData : public UpdateModuleData
{
public:

	AsciiString m_thing;					///< with a WreckUpdate that has a Supply
	Real m_minDistance;
	Real m_maxDistance;
	Real m_spacing;								///< none if there is already one so close

	ScrapMountainUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
/** Puts the mountain on the side of the building that is away from the middle of the map. */
class ScrapMountainUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( ScrapMountainUpdate, "ScrapMountainUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( ScrapMountainUpdate, ScrapMountainUpdateModuleData )

public:

	ScrapMountainUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual UpdateSleepTime update() override;

protected:

	Bool isMountainNear() const;
	Bool place();

	Bool m_done;
	Int m_tries;

};
