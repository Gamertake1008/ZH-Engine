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

// FILE: StrikePathUpdate.h ////////////////////////////////////////////////////////////////////////
// Desc:   Moves an object along a straight line from A to B and hurts what lies on the way. Used by the
//         superweapons of China: the typhoon and the fire dragon that travel between the two clicked points, and
//         the shells of the rail cannon (with an arc and a weapon at the end).
///////////////////////////////////////////////////////////////////////////////////////////////////

// TheSuperHackers @feature Kollege 23/12/2026 China's superweapons.

#pragma once

#include "GameLogic/Module/UpdateModule.h"

class FXList;
class ObjectCreationList;
class WeaponTemplate;

//-------------------------------------------------------------------------------------------------
class StrikePathUpdateModuleData : public UpdateModuleData
{
public:
	UnsignedInt m_duration;				///< (frames) for the whole way; unused if Speed is set
	Real m_speed;									///< (distance per frame) instead of Duration
	Real m_minLength;							///< a shorter line is made this long
	Real m_maxLength;							///< and a longer one is cut off here, 0 = never
	Real m_leadIn;								///< the object starts this far before the first point and leaves this far behind the last
	Real m_height;								///< above the ground
	Real m_arcHeight;							///< the way rises this far above the line between both ends (shells)
	Bool m_faceUpAndDown;					///< the nose follows the arc
	Real m_sway;									///< swings this far to the left and right of the line
	UnsignedInt m_fadeFrames;			///< grows at the start and shrinks at the end (drawing only)
	Real m_approachSpeed;					///< (distance per frame) comes flying from the source to the start of the line; 0: appears there
	UnsignedInt m_approachMinFrames;	///< but takes at least this long
	Real m_approachHeight;				///< climbs this much higher on the way
	Coord3D m_launchOffset;				///< where it leaves the source (seen from the building)
	const WeaponTemplate* m_weapon;	///< fired at the ground below, all the way
	UnsignedInt m_weaponDelay;
	const FXList* m_weaponFX;			///< on the ground at each of these shots
	const ObjectCreationList* m_boltOCL;	///< lightning: created at a random enemy nearby
	UnsignedInt m_boltDelay;
	Real m_boltRadius;
	const ObjectCreationList* m_trailOCL;	///< left behind on the ground
	Real m_trailSpacing;
	const WeaponTemplate* m_endWeapon;	///< fired where the way ends

	StrikePathUpdateModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);
};

//-------------------------------------------------------------------------------------------------
class StrikePathUpdate : public UpdateModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( StrikePathUpdate, "StrikePathUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( StrikePathUpdate, StrikePathUpdateModuleData )

public:
	StrikePathUpdate( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool declaration

	/// Set off. With useStartHeight the way begins at the height of start (a muzzle), else above the ground.
	void launch( const Coord3D &start, const Coord3D &end, Bool useStartHeight );
	/// Create the object for source's player and set it off.
	static Object* create( const AsciiString &thingName, const Object *source, const Coord3D &start, const Coord3D &end, Bool useStartHeight, UnsignedInt delay = 0 );

	/// How long the way of such an object gets when the clicks are this far apart.
	static Real getWayLength( const AsciiString &thingName, Real clicked );

	virtual UpdateSleepTime update() override;

protected:
	void positionAt( Real t, Coord3D *pos ) const;
	void moveTo( Real t );
	void beginApproach( const Object *source );
	Bool updateApproach();				///< TRUE while it is still on the way to the line
	void strikeBolt();

	Bool m_moving;
	Coord3D m_start;
	Coord3D m_end;
	UnsignedInt m_startFrame;
	UnsignedInt m_frames;
	Real m_trailDist;
	Bool m_approaching;
	Coord3D m_approach[ 3 ];			///< curve from the source to m_start (the first three of its four points)
	Real m_approachT;							///< 0..1 along the curve
	Real m_approachDist;					///< flown so far
	Real m_approachStep;					///< distance per frame
};
