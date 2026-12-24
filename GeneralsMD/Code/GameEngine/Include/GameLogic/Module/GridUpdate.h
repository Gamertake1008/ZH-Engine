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

// FILE: GridUpdate.h /////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the general Thunder and Lightning (China), see PowerGrid.h.
// GridNodeUpdate: a mast, a driving mast or a power plant.
// GridUserUpdate: whoever is stronger with power.
// GroundingUpdate: the monk takes the charge off the vehicles around him.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/Science.h"
#include "GameLogic/Module/UpdateModule.h"

class FXList;
class Player;
class Thing;
class ThingTemplate;
struct GridNode;

//-------------------------------------------------------------------------------------------------
class GridNodeUpdateModuleData : public UpdateModuleData
{
public:

	Real m_range;
	Real m_linkRange;
	Bool m_source;
	Bool m_mobile;							///< works only after it has stood still for DeployTime
	UnsignedInt m_deployFrames;
	ScienceType m_betterScience;
	Real m_betterFactor;				///< with the science both ranges are so much greater

	GridNodeUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
	void getRanges( const Player *player, Real *range, Real *linkRange ) const;	///< of this player right now
};

//-------------------------------------------------------------------------------------------------
class GridNodeUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( GridNodeUpdate, "GridNodeUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( GridNodeUpdate, GridNodeUpdateModuleData )

public:

	GridNodeUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	static GridNodeUpdate *find( const Object *obj );
	/// Does one of these belong to a power net? With data if it is a mast or a power plant.
	static Bool usesGrid( const ThingTemplate *thing, const GridNodeUpdateModuleData **node );

	void describe( GridNode *node ) const;		///< How it is right now
	virtual UpdateSleepTime update() override;

protected:

	UnsignedInt m_standsSince;		///< 0 = it drives
	Bool m_deployed;

};

//-------------------------------------------------------------------------------------------------
class GridUserUpdateModuleData : public UpdateModuleData
{
public:

	std::vector<AsciiString> m_glow;	///< parts of the model that one sees only with power

	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
/** With power it uses its weapon set PLAYER_UPGRADE, else the one without a condition. */
class GridUserUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( GridUserUpdate, "GridUserUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( GridUserUpdate, GridUserUpdateModuleData )

public:

	GridUserUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual UpdateSleepTime update() override;

protected:

	Bool m_powered;
	Bool m_overcharged;
	Int m_shownGlow;							///< drawing only, not saved

};

//-------------------------------------------------------------------------------------------------
class GroundingUpdateModuleData : public UpdateModuleData
{
public:

	Real m_radius;
	UnsignedInt m_delay;
	UnsignedInt m_protectFrames;	///< so long the vehicle is safe from more of it
	const FXList *m_fx;

	GroundingUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class GroundingUpdate : public UpdateModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( GroundingUpdate, "GroundingUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( GroundingUpdate, GroundingUpdateModuleData )

public:

	GroundingUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual UpdateSleepTime update() override;

};
