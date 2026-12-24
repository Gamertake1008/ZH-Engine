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

// FILE: W3DLightningFx.h /////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: bolts of lightning and power cables (LightningEffects.h).
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameClient/LightningEffects.h"
#include "WWMath/vector3.h"
#include <vector>

class RenderInfoClass;
class DX8IndexBufferClass;
struct VertexFormatXYZNDUV2;

/** A bolt is a jagged line that takes another way every few frames, with branches, and a flash at each end.
	* A cable hangs between two masts; if it has power light runs along it. The picture on the quads comes from
	* Shaders/Lightning.hlsl. */
class W3DLightningFx final : public LightningEffects
{
public:
	W3DLightningFx();
	virtual ~W3DLightningFx() override;

	virtual void init() override;
	virtual void reset() override;
	virtual void ReleaseResources() override;
	virtual void ReAcquireResources() override;

	virtual void reportBolt( const LightningBolt& bolt ) override;
	virtual void clearCables() override { m_cables.clear(); }
	virtual void reportCable( const LightningCable& cable ) override { m_cables.push_back(cable); }
	virtual void clearAreas() override { m_areas.clear(); }
	virtual void reportArea( const LightningArea& area ) override { m_areas.push_back(area); }

	void render( RenderInfoClass &rinfo );

private:
	struct Bolt
	{
		LightningBolt report;
		UnsignedInt startFrame;		///< logic frame: it stands still in a pause
		UnsignedInt seed;
		Real colour;							///< packed (EnergyColour.h)
	};

	void addPath( const Vector3 *points, Int count, Real width, Real endWidth, Real reach, Real kind, Real colour, Real age, Real strength, Real seed, const Vector3& eye );
	void addJagged( const Vector3& start, const Vector3& end, Real width, Int branches, UnsignedInt seed, Real colour, Real age, Real strength, const Vector3& eye );
	void addFlash( const Vector3& middle, const Vector3& right, const Vector3& up, Real colour, Real age, Real strength, Real seed );
	void addCable( const LightningCable& cable, Real seconds, const Vector3& eye );
	void addArea( const LightningArea& area, Real seconds, const Vector3& eye );
	void addVertex( const Vector3& pos, Real width, Real seed, Real length, Real strength, Real u, Real v, Real age, Real kind, Real colour );
	void flush();

	std::vector<Bolt> m_bolts;
	std::vector<LightningCable> m_cables;
	std::vector<LightningArea> m_areas;
	std::vector<VertexFormatXYZNDUV2> m_vertices;	///< of the quads of this picture, four each
	DX8IndexBufferClass *m_indices;
};
