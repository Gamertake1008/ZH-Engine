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


// FILE: SwarmLauncherUpdate.h ////////////////////////////////////////////////////////////////////////
// Judgement 26/12/2026: the launcher of the Hagel (General Mercer). When it takes aim it nails a pattern of cells to
// the ground: a beam runs over them, one after the other lights up, and that is where the salvo comes down. Whoever
// moves away in time is not hit. Every rocket (SwarmRocketUpdate) gets one cell, and all of them dive together.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameClient/RadiusDecal.h"
#include "GameLogic/Module/UpdateModule.h"

class Weapon;

//-------------------------------------------------------------------------------------------------
class SwarmLauncherUpdateModuleData : public UpdateModuleData
{
public:

	SwarmLauncherUpdateModuleData();

	static void buildFieldParse( MultiIniFieldParse& p );

	std::vector<Coord2D> m_cells;		///< around the middle of the pattern, one for each shot of the clip, in this order
	std::vector<Int> m_scanOrder;		///< the place of each cell when the beam runs over them, row by row
	UnsignedInt m_leadFrames;				///< from the last shot of the clip until all of them dive
	AsciiString m_scanBeamName;
	AsciiString m_scanBoneName;
	Real m_cellRadius;
	RadiusDecalTemplate m_cellDecal;

private:

	static void parseCell( INI *ini, void *instance, void *store, const void *userData );

};

//-------------------------------------------------------------------------------------------------
class SwarmLauncherUpdate : public UpdateModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( SwarmLauncherUpdate, "SwarmLauncherUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( SwarmLauncherUpdate, SwarmLauncherUpdateModuleData )

public:

	SwarmLauncherUpdate( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual void onDelete() override;
	virtual UpdateSleepTime update() override;

	/// For the rocket that is being fired: where it comes down and when all of them dive. goal = what the weapon aims at.
	void takeCell( const Coord3D& goal, Coord3D *cell, UnsignedInt *diveFrame );

private:

	enum { MaxCells = 32 };

	void lock( const Coord3D& goal );
	void unlock();
	Int getShotsFired( const Weapon *weapon ) const;
	Coord3D getCell( Int index ) const;

	void showCells( const Weapon *weapon );
	void showScanBeam( Real progress );
	void removeScanBeam();

	Bool m_isLocked;
	Coord3D m_middle;
	UnsignedInt m_lockFrame;
	UnsignedInt m_aimFrame;					///< when it is ready to fire
	UnsignedInt m_lastShotFrame;
	UnsignedInt m_diveFrame;				///< 0 = no rocket of this pattern is on its way

	DrawableID m_scanBeamID;

	// Not saved, they are just drawn again.
	RadiusDecal m_decals[MaxCells];

};
