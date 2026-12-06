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
// The vertex formats of the engine (WW3D2/vertexformat.h, RenderVertexFormat): which parts
// a vertex has. This module decodes such a format into the byte layout of one vertex and
// builds the matching Direct3D 11 input layout.
//
// The layout feeds one fixed input signature (position, normal, two colours,
// eight texture coordinate sets). Attributes a format does not contain are read
// from a second vertex buffer with stride 0 that holds the values the game expects
// for missing attributes (white diffuse, black specular, zero normal and texture
// coordinates). So every format works with the same shader, without copying or
// expanding vertex data.

#pragma once

#include "RHI/RHI.h"

#include <cstdint>

namespace render
{

/// The bits of RenderVertexFormat (WW3D2/vertexformat.h), same values.
namespace vertex
{
constexpr uint32_t XYZ = 1u << 0;      ///< x y z, transformed by world, view and projection
constexpr uint32_t XYZRHW = 1u << 4;   ///< x y z rhw in screen pixels: no transform, no lighting
constexpr uint32_t Normal = 1u << 5;
constexpr uint32_t Diffuse = 1u << 6;
constexpr uint32_t Specular = 1u << 7;
constexpr uint32_t UVShift = 8;
constexpr uint32_t UVMask = 0xFu << UVShift;
/// n uv sets of 2 floats each
constexpr uint32_t uv(uint32_t count) { return count << UVShift; }
} // namespace vertex

constexpr uint32_t MaxTexCoordSets = 8;

/// Decoded vertex format. Offsets are in bytes, -1 when the attribute is absent.
/// Every texture coordinate set has 2 components.
struct VertexFormat
{
	uint32_t code = 0;
	uint32_t stride = 0;
	bool pretransformed = false;   ///< XYZRHW: screen-space position, no transform, no lighting
	int32_t normalOffset = -1;
	int32_t diffuseOffset = -1;
	int32_t specularOffset = -1;
	uint32_t texCoordSets = 0;
	int32_t texCoordOffset[MaxTexCoordSets] = { -1, -1, -1, -1, -1, -1, -1, -1 };
};

/// Decodes a vertex format. Returns false for invalid codes (as Is_Valid_Vertex_Format):
/// not exactly one position, a normal on screen positions, more than 8 uv sets, unknown bits.
bool decodeVertexFormat(uint32_t code, VertexFormat& out);

/// Input layout of the fixed signature: slot 0 = vertex data, slot 1 = VertexDefaults (stride 0).
constexpr uint32_t VertexInputElements = 12;
struct VertexInputLayout
{
	rhi::VertexElement elements[VertexInputElements];
};
VertexInputLayout vertexInputLayout(const VertexFormat& format);

constexpr uint32_t VertexDefaultsSlot = 1;

/// Content of the defaults vertex buffer: the values of missing attributes (as Direct3D 8).
struct VertexDefaults
{
	float normal[3] = { 0.0f, 0.0f, 0.0f };
	uint32_t diffuse = 0xFFFFFFFF;  ///< D3DCOLOR white
	uint32_t specular = 0x00000000; ///< black
	float texCoord[2] = { 0.0f, 0.0f };
};
static_assert(sizeof(VertexDefaults) == 28, "layout used by vertexInputLayout");

} // namespace render
