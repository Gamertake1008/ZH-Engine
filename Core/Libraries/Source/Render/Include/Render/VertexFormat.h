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

// VertexFormat.h
// The vertex formats of the engine are Direct3D 8 "flexible vertex format" codes
// (FVF, see WW3D2/dx8fvf.h). This module decodes such a code into the byte layout
// of one vertex and builds the matching Direct3D 11 input layout.
//
// The layout feeds one fixed input signature (position, normal, two colours,
// eight texture coordinate sets). Attributes a format does not contain are read
// from a second vertex buffer with stride 0 that holds the values Direct3D 8
// uses for missing attributes (white diffuse, black specular, zero normal and
// texture coordinates). So every format works with the same shader, without
// copying or expanding vertex data. Today FixedFunction.hlsl of the check library
// (RenderCheck) uses it; whether the native material shader keeps this signature
// is decided when that shader is written.

#pragma once

#include "RHI/RHI.h"

#include <cstdint>

namespace render
{

/// D3DFVF_* bit values (d3d8types.h), so callers need no Direct3D headers.
namespace fvf
{
constexpr uint32_t XYZ = 0x002;
constexpr uint32_t XYZRHW = 0x004;
constexpr uint32_t XYZB1 = 0x006;
constexpr uint32_t XYZB2 = 0x008;
constexpr uint32_t XYZB3 = 0x00a;
constexpr uint32_t XYZB4 = 0x00c;
constexpr uint32_t XYZB5 = 0x00e;
constexpr uint32_t PositionMask = 0x00e;
constexpr uint32_t Normal = 0x010;
constexpr uint32_t PSize = 0x020;
constexpr uint32_t Diffuse = 0x040;
constexpr uint32_t Specular = 0x080;
constexpr uint32_t TexCountMask = 0xf00;
constexpr uint32_t TexCountShift = 8;
constexpr uint32_t LastBetaUByte4 = 0x1000;
constexpr uint32_t tex(uint32_t count) { return count << TexCountShift; }
/// D3DFVF_TEXCOORDSIZEn(set): 2 components need no bits.
constexpr uint32_t texCoordSize1(uint32_t set) { return 3u << (set * 2 + 16); }
constexpr uint32_t texCoordSize3(uint32_t set) { return 1u << (set * 2 + 16); }
constexpr uint32_t texCoordSize4(uint32_t set) { return 2u << (set * 2 + 16); }
} // namespace fvf

constexpr uint32_t MaxTexCoordSets = 8;

/// Decoded FVF code. Offsets are in bytes, -1 when the attribute is absent.
struct VertexFormat
{
	uint32_t code = 0;
	uint32_t stride = 0;
	bool pretransformed = false;   ///< XYZRHW: screen-space position, no transform, no lighting
	uint32_t blendValues = 0;      ///< floats after the position (XYZB1..5), not used by the shader
	int32_t normalOffset = -1;
	int32_t pointSizeOffset = -1;
	int32_t diffuseOffset = -1;
	int32_t specularOffset = -1;
	uint32_t texCoordSets = 0;
	int32_t texCoordOffset[MaxTexCoordSets] = { -1, -1, -1, -1, -1, -1, -1, -1 };
	uint32_t texCoordSize[MaxTexCoordSets] = {}; ///< components per set (1..4), 0 when absent
};

/// Decodes an FVF code. Returns false for codes Direct3D 8 rejects (no position).
bool decodeVertexFormat(uint32_t code, VertexFormat& out);

/// Input layout of the fixed signature: slot 0 = vertex data, slot 1 = VertexDefaults (stride 0).
constexpr uint32_t VertexInputElements = 12;
struct VertexInputLayout
{
	rhi::VertexElement elements[VertexInputElements];
};
VertexInputLayout vertexInputLayout(const VertexFormat& format);

constexpr uint32_t VertexDefaultsSlot = 1;

/// Content of the defaults vertex buffer: what Direct3D 8 feeds for missing attributes.
struct VertexDefaults
{
	float normal[3] = { 0.0f, 0.0f, 0.0f };
	uint32_t diffuse = 0xFFFFFFFF;  ///< D3DCOLOR white
	uint32_t specular = 0x00000000; ///< black
	float texCoord[2] = { 0.0f, 0.0f };
};
static_assert(sizeof(VertexDefaults) == 28, "layout used by vertexInputLayout");

} // namespace render
