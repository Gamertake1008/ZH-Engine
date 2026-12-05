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

// TexCoords.h
// Texture coordinate generation and transformation of the D3D8 renderer
// (D3DTSS_TEXCOORDINDEX, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTS_TEXTUREn) and the
// bump environment matrix. All texture mappers of WW3D2 (mapper.cpp) are
// expressed through these states, so implementing the states covers them all.

#pragma once

#include <cstdint>

namespace render
{

/// Upper bits of D3DTSS_TEXCOORDINDEX.
enum class TexCoordSource : int32_t
{
	VertexUV = 0,                    ///< D3DTSS_TCI_PASSTHRU: texture coordinate set `uvIndex` of the vertex
	CameraSpaceNormal = 1,           ///< D3DTSS_TCI_CAMERASPACENORMAL
	CameraSpacePosition = 2,         ///< D3DTSS_TCI_CAMERASPACEPOSITION
	CameraSpaceReflection = 3,       ///< D3DTSS_TCI_CAMERASPACEREFLECTIONVECTOR
};

/// D3DTSS_TEXTURETRANSFORMFLAGS: COUNT1..4 plus PROJECTED.
struct TexCoordTransform
{
	uint32_t count = 0;      ///< 0 = D3DTTFF_DISABLE (no matrix)
	bool projected = false;  ///< D3DTTFF_PROJECTED: divide by the last used component
};

struct TextureStageCoords
{
	TexCoordSource source = TexCoordSource::VertexUV;
	uint32_t uvIndex = 0;
	TexCoordTransform transform;
	float matrix[4][4] = { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 }, { 0, 0, 0, 1 } }; ///< D3DTS_TEXTUREn, row-vector layout
};

/// Constant buffer of FixedFunction.hlsl (register b3, vertex shader).
struct TexCoordConstants
{
	int32_t stage0[4];    // source, uvIndex, count, projected
	int32_t stage1[4];
	float matrix0[4][4];
	float matrix1[4][4];
	int32_t stage2[4];    // stages 2 and 3: only read by translated pixel shaders (LegacyShader.h)
	int32_t stage3[4];
	float matrix2[4][4];
	float matrix3[4][4];
};
static_assert(sizeof(TexCoordConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

/// pretransformed: XYZRHW vertex format (no texture matrix; projection only with COUNT3/4).
TexCoordConstants texCoordConstants(const TextureStageCoords& stage0, const TextureStageCoords& stage1, bool pretransformed = false);
/// All four stages a ps.1.1 pixel shader can sample.
TexCoordConstants texCoordConstants(const TextureStageCoords stages[4], bool pretransformed = false);

/// D3DTSS_BUMPENVMAT00/01/10/11 and BUMPENVLSCALE/LOFFSET of the stage doing the bump operation (stage 0).
struct BumpEnvironment
{
	float matrix[4] = { 0, 0, 0, 0 }; ///< 00, 01, 10, 11 (Direct3D defaults are 0)
	float luminanceScale = 0.0f;
	float luminanceOffset = 0.0f;
};

} // namespace render
