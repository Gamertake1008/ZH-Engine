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

// FILE: BarrageCannonUpdate.h /////////////////////////////////////////////////////////////////////
// Desc:   A turret on a building that fires a row of shells across the map, one at each target it is given by the
//         special power of the building (OCLSpecialPower). The shells are objects with a StrikePathUpdate. The
//         building needs no AI for this; W3DModelDraw asks this module for the turret angles.
///////////////////////////////////////////////////////////////////////////////////////////////////

// TheSuperHackers @feature Kollege 23/12/2026 China's superweapons.

#pragma once

#include "GameLogic/Module/UpdateModule.h"

class FXList;

//-------------------------------------------------------------------------------------------------
class BarrageCannonUpdateModuleData : public UpdateModuleData
{
public:
	AsciiString m_shotObject;			///< the shell, with a StrikePathUpdate
	Coord3D m_turretOffset;				///< pivot of the barrel, from the center of the building
	Real m_muzzleLength;					///< from the pivot to the muzzle
	Real m_turnRate;							///< (radians per frame)
	Real m_pitchRate;
	Real m_idleAngle;
	Real m_idlePitch;
	Real m_readyPitch;						///< while the special power of the building is ready
	Real m_firePitch;
	UnsignedInt m_raiseFrames;		///< the barrel begins to rise this long before it is ready
	UnsignedInt m_firstDelay;			///< from the order to the first shot, at least
	UnsignedInt m_shotDelay;			///< between two shots, at least
	UnsignedInt m_recoilFrames;		///< how long the building shows FIRING_A after a shot
	const FXList* m_fireFX;				///< at the muzzle

	BarrageCannonUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class BarrageCannonUpdate : public UpdateModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( BarrageCannonUpdate, "BarrageCannonUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( BarrageCannonUpdate, BarrageCannonUpdateModuleData )

public:
	enum { MAX_SHOTS = 12 };

	BarrageCannonUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	/// The cannon of this object or nullptr.
	static BarrageCannonUpdate* find( const Object *obj );

	void startBarrage( const Coord3D *targets, Int count );
	void getTurretRotAndPitch( Real *angle, Real *pitch ) const { *angle = m_angle; *pitch = m_pitch; }

	virtual UpdateSleepTime update() override;

protected:
	void fire( const Coord3D &target );

	Coord3D m_targets[ MAX_SHOTS ];
	Int m_targetCount;
	Int m_nextTarget;
	UnsignedInt m_nextShotFrame;
	UnsignedInt m_recoilEndFrame;
	Real m_angle;									///< relative to the building
	Real m_pitch;
};
