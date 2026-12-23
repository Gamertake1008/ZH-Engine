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


// FILE: Dome.h ///////////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: domes of energy (General Mercer: Aegis dome). The owner and his allies shoot
// out of them and walk through them, for everybody else the hull is a wall: shots, blasts, ground units.
// The dome of a building (ShieldDomeUpdate) is an open one: enemies on the ground walk in and fight there as
// always, and every shot it stops takes from its strength until it bursts. A superweapon bursts it at once
// and goes through.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/GameType.h"
#include "Common/Snapshot.h"
#include "Common/SubsystemInterface.h"

class Object;
class Path;
class Player;

//-------------------------------------------------------------------------------------------------
/** A ball around its center on the ground, so it also closes in valleys. */
struct Dome
{
	UnsignedInt id;
	Int owner;								///< player index
	Coord3D center;
	Real radius;
	UnsignedInt startFrame;
	UnsignedInt endFrame;
	ObjectID breaker;					///< who fires the superweapon it is catching, INVALID_ID = it is whole
	UnsignedInt breakFrame;		///< it falls apart then, unless more of that superweapon comes
	ObjectID firstNewObject;	///< objects from here on were made since the last update

	ObjectID caller = INVALID_ID;	///< the building that called it shows that it stands (MODELCONDITION_DEPLOYED), INVALID_ID = none

	// Only for an open dome.
	ObjectID generator = INVALID_ID;	///< the building that makes it, INVALID_ID = this is no open dome
	Real strength = 0.0f;			///< so much damage it still stops, 0 = it is down and no longer there for anybody
	Real maxStrength = 0.0f;
	UnsignedInt hitFrame = 0;	///< the last hit it stopped, 0 = none
	ObjectID blastSource = INVALID_ID;	///< a blast counts once, not for everybody in it who was protected
	UnsignedInt blastFrame = 0;

	/** Who is rightly in there, sorted. Whoever stood there when the dome appeared stays and fights as always, and
		so does what he makes there. Everybody else who gets in (aircraft, parachutes) still counts as outside. */
	std::vector<ObjectID> inside;

	Bool isOpen() const { return generator != INVALID_ID; }
	Bool isDown() const { return isOpen() && strength <= 0.0f; }
	Bool contains( const Coord3D *pos ) const;
	Bool isListed( ObjectID id ) const;
};

//-------------------------------------------------------------------------------------------------
class DomeManager : public SubsystemInterface, public Snapshot
{
public:

	DomeManager();

	virtual void init() override { }
	virtual void reset() override;
	virtual void update() override;		///< Before the objects update

	/// Returns the id of the dome.
	UnsignedInt create( const Player *owner, const Coord3D *center, Real radius, UnsignedInt frames, ObjectID caller = INVALID_ID );

	/// The dome of a building. It stands until it is broken, taken down or its building is gone.
	UnsignedInt createOpen( const Object *generator, Real radius, Real strength, Real maxStrength );
	void takeDown( UnsignedInt id );

	/// Null if it is no longer there.
	Dome *findStanding( UnsignedInt id );

	const std::vector<Dome>& getDomes() const { return m_domes; }

	/** Is there a hull between the two that the first one cannot get through? An open dome only stops shots:
		one may still aim at what is in it, or nobody would ever break it. */
	Bool separates( const Object *source, const Object *victim, Bool isShot = FALSE ) const;

	/// Is the victim in the dome of somebody who is no friend of this player? For what comes from no object.
	Bool covers( const Player *from, const Object *victim ) const;

	/** Does a hull keep this damage from the victim? The source is what does the damage, for a projectile that is
		the projectile itself. A superweapon breaks the dome. An open dome pays with the damage. */
	Bool blocksDamage( const Object *source, const Object *victim, Bool superweapon, Real damage = 0.0f );

	/** A shot that hits at once. Does it end at a hull before it reaches its target? Then hit is where.
		The victim may be null for a shot at the ground. */
	Bool blocksShot( const Object *source, const Coord3D *from, const Object *victim, const Coord3D *to, Bool superweapon, Real damage, Coord3D *hit );

	/** A beam from the sky that burns all in a circle. If a dome catches it, height is where it ends. */
	Bool catchesBeam( const Object *source, const Coord3D *pos, Real radius, Real *height );
	Bool isCoveredFromBeam( const Object *source, const Object *victim ) const;

	/** The same for a beam that is no superweapon: no dome breaks at once, an open one pays with the damage. Height
		is where the beam ends. Who is in there is protected by blocksDamage. */
	void stopsBeam( const Object *source, const Coord3D *pos, Real damage, Real *height );

	/// For the drawing: an explosion here is up at a hull and leaves no marks on the ground.
	Bool isUpAtHull( const Coord3D *pos ) const;

	/// For the pathfinder: may this object not go to this place?
	Bool keepsOut( const Object *obj, Real x, Real y ) const { return !m_domes.empty() && findWall( obj, x, y ) != nullptr; }
	Bool keepsOut( const Object *obj, Path *path ) const;

	/// Somewhere it cannot go: the place at the hull on the way there instead. TRUE if it changed something.
	Bool moveGoalOutside( const Object *obj, Coord3D *goal ) const;

protected:

	virtual void crc( Xfer *xfer ) override;
	virtual void xfer( Xfer *xfer ) override;
	virtual void loadPostProcess() override { }

private:

	UnsignedInt add( const Player *owner, const Coord3D *center, Real radius, UnsignedInt endFrame, ObjectID generator, Real strength, Real maxStrength );
	static Bool isFriend( const Dome& dome, const Object *obj );
	static Bool stopsBetween( const Dome& dome, const Object *source, const Object *victim );
	static void wear( Dome& dome, Real damage, const Coord3D *pos );
	static void burst( Dome& dome, const Coord3D *pos );
	static Bool isInside( const Dome& dome, const Object *obj, Int depth = 0 );
	static Bool holds( const Dome& dome, ObjectID shooter, Bool superweapon );
	const Dome *findWall( const Object *obj, Real x, Real y ) const;

	void remove( size_t index );
	void updateObjects( Dome& dome );
	void stopProjectile( Dome& dome, Object *obj );
	void pushOut( const Dome& dome, Object *obj );
	static void catchSuperweapon( Dome& dome, ObjectID shooter );
	Bool isSuperweaponComing( const Dome& dome ) const;

	std::vector<Dome> m_domes;		///< In the order they appeared, the same on all computers
	UnsignedInt m_nextID;

};

extern DomeManager *TheDomes;
