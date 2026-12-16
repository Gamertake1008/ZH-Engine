/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2026 TheSuperHackers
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

// TheSuperHackers @feature Judgement 16/12/2026 Glowing ground (Plan/Grafik-Gesamtplan E1): where the particle
// cannon's beam touched the ground, the terrain glows. Fresh it is blue white plasma, within seconds it
// cools over orange to glowing embers in a net of cracks and fades out; the scorch marks stay below.
// Drawing only: the logic reports the beam's ground point each frame (GameClient::addGroundGlow) and
// reads nothing back. The age counts in logic frames, so captures repeat exactly.

#pragma once

#include <deque>
#include "WWMath/vector3.h"
#include "Lib/BaseType.h"

class TextureClass;
class DX8IndexBufferClass;
class DX8VertexBufferClass;
class WorldHeightMap;

class W3DGroundGlow
{
public:
	W3DGroundGlow();
	~W3DGroundGlow();

	void allocateBuffers(); ///< makes the buffers and the texture while the map loads, so the first beam does not stutter
	void freeBuffers();     ///< releases the buffers and the texture (draw makes them again if needed)
	void clearAll();        ///< forgets every glowing point (new map)
	void add(const Vector3 &location, Real radius, const Vector3 &color); ///< color: the beam's, 0..1, tints the fresh plasma
	void draw(WorldHeightMap &map);

private:
	struct GlowPoint
	{
		Vector3 location;
		Real radius;
		UnsignedInt birthFrame;
		Real seed;          ///< 0..1, from the position: flicker phase
		Vector3 plasma;     ///< colour of the fresh plasma (from the beam's colour)
	};

	enum
	{
		MAX_POINTS = 600,
		MAX_VERTICES = 32768,
		MAX_INDICES = 65535,
		LIFE_FRAMES = 900,  ///< 30 s at 30 logic frames a second
		TEXTURE_SIZE = 128,
	};

	bool makeTexture();

	std::deque<GlowPoint> m_points;
	DX8VertexBufferClass *m_vertices;
	DX8IndexBufferClass *m_indices;
	TextureClass *m_texture;
};
