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

// FILE: W3DDomeFx.h //////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the hull of a dome (DomeEffects.h, DomeManager).
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameClient/Color.h"
#include "GameClient/DomeEffects.h"
#include "WWMath/vector3.h"

#include <memory>
#include <vector>

class RenderInfoClass;
class DX8IndexBufferClass;
struct Dome;
struct VertexFormatXYZNDUV2;

/** Draws the domes: a ball of honeycombs around a place on the ground. The combs close one after the other when
	* it appears, a hit sends a wave over the hull, a superweapon makes it flicker until it bursts and all combs
	* fly off, and when its time is over they go out from the top down. Every comb is a piece of its own; the
	* picture on it comes from Shaders/Dome.hlsl. */
class W3DDomeFx final : public DomeEffects
{
public:
	W3DDomeFx();
	virtual ~W3DDomeFx() override;

	virtual void init() override;
	virtual void reset() override;
	virtual void ReleaseResources() override;
	virtual void ReAcquireResources() override;

	virtual void reportHit( UnsignedInt dome, const Coord3D& pos, Real strength ) override;
	virtual void reportBreak( UnsignedInt dome, const Coord3D& pos ) override;

	void render( RenderInfoClass &rinfo );

private:
	/// Kinds of the shader.
	enum Kind { KIND_APPEARS, KIND_STANDS, KIND_HOLDS, KIND_BREAKS, KIND_ENDS, KIND_HIT };

	struct Comb
	{
		Vector3 middle;
		Vector3 corners[6];		///< twelve combs of a ball have only five, their last one is there twice
		Real random;
	};

	/// A ball with radius 1, shared by all domes of about the same size.
	struct Ball
	{
		Int frequency;
		Real halfWidth;				///< from the middle of a comb to its border
		std::vector<Comb> combs;
	};

	struct Hit
	{
		UnsignedInt startFrame;
		UnsignedInt lastFrame;	///< a burst or a beam keeps it alight
		Vector3 direction;			///< from the center
		Real reach;							///< in radii
		Real strength;
		Real lifetime;
	};

	/// A comb that sticks out of the ground.
	struct Part
	{
		UnsignedShort comb;
		Vector3 places[7];	///< its middle and its corners
		Real heights[7];		///< above the ground
		Real facing[7];			///< in this picture: 1 = towards the eye, below 0 = seen from inside the ball
		Real seen;					///< 0 in the fog of war, 1 in sight
	};

	struct Hull
	{
		UnsignedInt dome;
		Vector3 center;
		Real radius;
		Kind kind;
		UnsignedInt startFrame;		///< of the kind
		Vector3 breakFrom;				///< where the superweapon hit
		Bool bursts;							///< the dome of a building lost its last strength
		Color colour;							///< of its player
		Real light;								///< of the standing hull: 1, less for the dome of a building
		const Ball *ball;
		std::vector<Part> parts;
		std::vector<Hit> hits;
	};

	const Ball *getBall( Int frequency );
	static void makeBall( Ball& ball, Int frequency );
	void addHull( const Dome& dome, UnsignedInt frame );
	void setKind( Hull& hull, Kind kind, UnsignedInt frame );
	void follow( UnsignedInt frame );
	void updateSight( UnsignedInt frame );
	static void look( Hull& hull, const Vector3& eye );
	void addCombs( const Hull& hull, Real frame, Bool farSide );
	void addPieces( const Hull& hull, Real frame, const Vector3& eye );
	void addHit( const Hull& hull, const Hit& hit, Real frame );
	VertexFormatXYZNDUV2 *addVertices();
	void flush();

	std::vector<std::unique_ptr<Ball>> m_balls;
	std::vector<Hull> m_hulls;
	std::vector<VertexFormatXYZNDUV2> m_vertices;		///< of the combs of this picture, seven each
	DX8IndexBufferClass *m_indices;
	UnsignedInt m_sightFrame;
};
