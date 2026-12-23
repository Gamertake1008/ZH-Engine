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


// FILE: W3DGroundFx.h ////////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: neon pictures on the ground: the field of the Overlord virus before it strikes, and
// the ring around what is taken over (General Mercer). Reads everything from the TakeoverManager and changes
// nothing there.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/GameType.h"
#include "GameClient/Color.h"
#include "WWMath/vector2.h"
#include "WWMath/vector3.h"

#include <vector>

class RenderInfoClass;
class DX8IndexBufferClass;
struct VertexFormatXYZNDUV2;

/** Lays cells over the ground, bridges and water under a picture; the picture itself comes from
	* Shaders/Ground.hlsl. A ring shows how much of its time is left, like a clock. */
class W3DGroundFx
{
public:
	W3DGroundFx();
	~W3DGroundFx();

	void init();
	void reset();
	void ReleaseResources();
	void ReAcquireResources();

	void render( RenderInfoClass &rinfo );

private:

	enum Kind { KIND_FIELD, KIND_STRIKE, KIND_RING, KIND_RING_ENDS, KIND_SCAN, KIND_SCAN_ENDS };

	/// One picture of this frame.
	struct Picture
	{
		Kind kind;
		Real age;							///< 0..1
		Real seconds;					///< since it began
		Real secondsLeft;
		Real secondsInAll;
		Vector3 middle;
		Real radius;
		Real reach;						///< so far from the middle there is something to draw
		Real random;					///< 0..1
		Color colour;					///< of its player
		PathfindLayerEnum layer;		///< a ring lies only on this one
		Bool everywhere;			///< the player at this screen sees it in the fog of war too
	};

	/// What was there in the last picture. Is it gone, then its end plays.
	struct Known
	{
		UnsignedInt id;
		UnsignedInt startFrame;
		UnsignedInt endFrame;
		Color colour;					///< of its player
		Vector3 middle;
		Real radius;
		PathfindLayerEnum layer;
		Bool everywhere;
		Bool seen;
		Bool stillThere;
	};

	/// A square of the ground, its corners and its middle.
	struct Cell
	{
		Real x;
		Real y;
		Real size;
		PathfindLayerEnum layer;
		Real height[5];
	};

	/// The cells under a picture that stays where it is. Asking for their heights every time costs too much.
	struct Ground
	{
		Vector3 middle;
		Real radius;
		std::vector<Cell> cells;
		size_t next;					///< to be asked again next: the ground can change
		Bool stillThere;
	};

	struct Ending
	{
		Kind kind;
		UnsignedInt startFrame;
		Known what;
	};

	void updateFields( UnsignedInt frame, Real phase );
	void updateRings( UnsignedInt frame, Real phase );
	void updateScans( UnsignedInt frame, Real phase );
	void updateEndings( UnsignedInt frame, Real phase );
	Known *findKnown( std::vector<Known>& list, UnsignedInt id );
	void retire( std::vector<Known>& list, UnsignedInt frame, Kind ending );

	Ground& getGround( const Picture& picture );
	static void addCell( std::vector<Cell>& cells, Real x, Real y, Real size, PathfindLayerEnum layer );
	static void collectCells( std::vector<Cell>& cells, const Vector3& middle, Real reach, const PathfindLayerEnum *only );
	void addPicture( const Picture& picture, const std::vector<Cell>& cells, const Vector3& eye );
	void flush();

	std::vector<Known> m_fields;
	std::vector<Known> m_rings;
	std::vector<Known> m_scans;
	std::vector<Ending> m_endings;
	std::vector<Picture> m_pictures;
	std::vector<Ground> m_grounds;
	std::vector<Cell> m_ringCells;
	std::vector<VertexFormatXYZNDUV2> m_vertices;		///< of the cells of this picture, five each
	DX8IndexBufferClass *m_indices;
};

extern W3DGroundFx *TheW3DGroundFx;
