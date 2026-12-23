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

// FILE: W3DRailFx.h //////////////////////////////////////////////////////////////////////////////
// TheSuperHackers @feature Judgement 23/12/2026 The beam of a railgun (RailEffects.h).
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameClient/RailEffects.h"
#include "WWMath/vector3.h"

#include <vector>

class RenderInfoClass;
class DX8IndexBufferClass;
struct VertexFormatXYZNDUV2;

/** Draws the shots of railguns: a white hot beam that is gone at once, a spiral around it that opens and
	* fades, and at everything it went through a flash and a ring that runs outward around the beam. The
	* picture on the quads comes from Shaders/Rail.hlsl. */
class W3DRailFx final : public RailEffects
{
public:
	W3DRailFx();
	virtual ~W3DRailFx() override;

	virtual void init() override;
	virtual void reset() override;
	virtual void ReleaseResources() override;
	virtual void ReAcquireResources() override;

	virtual void reportShot( const RailShot& shot ) override;

	void render( RenderInfoClass &rinfo );

private:
	struct Mark
	{
		Vector3 pos;
		Real strength;
	};

	struct Beam
	{
		UnsignedInt startFrame;		///< logic frame, the age goes by the game's time: it stands still in a pause
		Vector3 points[3];				///< muzzle, target, end
		Real width;
		Real colour;							///< of its player, packed (EnergyColour.h)
		Real turn;								///< where its spiral begins, 0..1
		Bool stopped;
		Int markCount;						///< the first one is the muzzle
		Mark marks[RailShot::MaxHits + 1];
	};

	void addBeam( const Beam& beam, Real age, const Vector3& eye );
	void addQuad( const Vector3& middle, const Vector3& right, const Vector3& up, Real kind, Real colour, Real age, Real strength, Real turn );
	void flush();

	std::vector<Beam> m_beams;
	std::vector<VertexFormatXYZNDUV2> m_vertices;	///< of the quads of this picture, four each
	DX8IndexBufferClass *m_indices;
};
