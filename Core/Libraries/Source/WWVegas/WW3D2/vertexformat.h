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

// vertexformat.h
// The layout of one vertex in a vertex buffer or in Renderer::Draw_User_Primitives.
//
// A vertex holds its parts always in this order, each one only if the format has it:
//   position     x y z (3 floats, RenderVertex_XYZ: transformed by world, view and projection)
//             or x y z rhw (4 floats, RenderVertex_XYZRHW: already in screen pixels, not lit)
//   normal       3 floats
//   diffuse      packed colour 0xAARRGGBB (packedcolor.h)
//   specular     packed colour 0xAARRGGBB
//   uv sets      0 to 8 sets of u v (2 floats each)
// This is everything the game draws with. A missing diffuse colour is white, a missing
// specular colour black.
//
// The bit values are our own: every backend turns them into its own description at one
// place (the Direct3D 8 backend into an FVF code, To_D3D_FVF in dx8wrapper.h; the
// Direct3D 11 renderer into an input layout, Render/VertexFormat.h). A valid format never
// has the bits 0x00E set, so a Direct3D 8 FVF code passed by mistake is caught.

#pragma once

#include "WWLib/always.h"

class StringClass;

typedef unsigned int RenderVertexFormat;
enum RenderVertexFormat_ CPP_11(: RenderVertexFormat)
{
	RenderVertex_XYZ = 1 << 0,
	RenderVertex_XYZRHW = 1 << 4,
	RenderVertex_Normal = 1 << 5,
	RenderVertex_Diffuse = 1 << 6,
	RenderVertex_Specular = 1 << 7,

	// Number of uv sets in bits 8..11.
	RenderVertex_UV_Shift = 8,
	RenderVertex_UV_Mask = 0xF << RenderVertex_UV_Shift,
	RenderVertex_UV1 = 1 << RenderVertex_UV_Shift,
	RenderVertex_UV2 = 2 << RenderVertex_UV_Shift,
	RenderVertex_UV3 = 3 << RenderVertex_UV_Shift,
	RenderVertex_UV4 = 4 << RenderVertex_UV_Shift,
	RenderVertex_UV5 = 5 << RenderVertex_UV_Shift,
	RenderVertex_UV6 = 6 << RenderVertex_UV_Shift,
	RenderVertex_UV7 = 7 << RenderVertex_UV_Shift,
	RenderVertex_UV8 = 8 << RenderVertex_UV_Shift,

	// The formats the game uses most, named like their structures below.
	RenderVertex_XYZN = RenderVertex_XYZ | RenderVertex_Normal,
	RenderVertex_XYZNUV1 = RenderVertex_XYZ | RenderVertex_Normal | RenderVertex_UV1,
	RenderVertex_XYZNUV2 = RenderVertex_XYZ | RenderVertex_Normal | RenderVertex_UV2,
	RenderVertex_XYZNDUV1 = RenderVertex_XYZ | RenderVertex_Normal | RenderVertex_Diffuse | RenderVertex_UV1,
	RenderVertex_XYZNDUV2 = RenderVertex_XYZ | RenderVertex_Normal | RenderVertex_Diffuse | RenderVertex_UV2,
	RenderVertex_XYZDUV1 = RenderVertex_XYZ | RenderVertex_Diffuse | RenderVertex_UV1,
	RenderVertex_XYZDUV2 = RenderVertex_XYZ | RenderVertex_Diffuse | RenderVertex_UV2,
	RenderVertex_XYZUV1 = RenderVertex_XYZ | RenderVertex_UV1,
	RenderVertex_XYZUV2 = RenderVertex_XYZ | RenderVertex_UV2,
};

const unsigned MAX_VERTEX_UV_SETS = 8;

// A format with RenderVertex_UVn for n uv sets (0..8).
WWINLINE RenderVertexFormat Vertex_Format_UV(unsigned count)
{
	return count << RenderVertex_UV_Shift;
}

WWINLINE unsigned Get_Vertex_UV_Count(RenderVertexFormat format)
{
	return (format & RenderVertex_UV_Mask) >> RenderVertex_UV_Shift;
}

// Exactly one position, no normal on screen positions, at most 8 uv sets, no unknown bits.
bool Is_Valid_Vertex_Format(RenderVertexFormat format);

// Size and position of the parts of one vertex. Built for any valid format.
class VertexFormatInfoClass
{
	W3DMPO_CODE(VertexFormatInfoClass)

	RenderVertexFormat				Format;
	unsigned							VertexSize;
	unsigned							NormalOffset;
	unsigned							DiffuseOffset;
	unsigned							SpecularOffset;
	unsigned							UVOffset[MAX_VERTEX_UV_SETS];

public:
	VertexFormatInfoClass(RenderVertexFormat format);

	static unsigned Get_Vertex_Size(RenderVertexFormat format);

	RenderVertexFormat Get_Format() const { return Format; }
	unsigned Get_Vertex_Size() const { return VertexSize; }

	// Byte offsets inside one vertex. A part the format does not have gets the offset it
	// would have, so code may compute it but must not write there.
	unsigned Get_Location_Offset() const { return 0; }
	unsigned Get_Normal_Offset() const { return NormalOffset; }
	unsigned Get_Diffuse_Offset() const { return DiffuseOffset; }
	unsigned Get_Specular_Offset() const { return SpecularOffset; }
	unsigned Get_UV_Offset(unsigned set) const;

	void Get_Format_Name(StringClass& name) const;	// For debug output
};

// ----------------------------------------------------------------------------
//
// Structures of the common formats. Cast the pointer of a locked vertex buffer to one
// of these.
//
// ----------------------------------------------------------------------------

struct VertexFormatXYZ
{
	float x;
	float y;
	float z;
};

struct VertexFormatXYZNUV1
{
	float x;
	float y;
	float z;
	float nx;
	float ny;
	float nz;
	float u1;
	float v1;
};

struct VertexFormatXYZNUV2
{
	float x;
	float y;
	float z;
	float nx;
	float ny;
	float nz;
	float u1;
	float v1;
	float u2;
	float v2;
};

struct VertexFormatXYZN
{
	float x;
	float y;
	float z;
	float nx;
	float ny;
	float nz;
};

struct VertexFormatXYZNDUV1
{
	float x;
	float y;
	float z;
	float nx;
	float ny;
	float nz;
	unsigned diffuse;
	float u1;
	float v1;
};

struct VertexFormatXYZNDUV2
{
	float x;
	float y;
	float z;
	float nx;
	float ny;
	float nz;
	unsigned diffuse;
	float u1;
	float v1;
	float u2;
	float v2;
};

struct VertexFormatXYZDUV1
{
	float x;
	float y;
	float z;
	unsigned diffuse;
	float u1;
	float v1;
};

struct VertexFormatXYZDUV2
{
	float x;
	float y;
	float z;
	unsigned diffuse;
	float u1;
	float v1;
	float u2;
	float v2;
};

struct VertexFormatXYZUV1
{
	float x;
	float y;
	float z;
	float u1;
	float v1;
};

struct VertexFormatXYZUV2
{
	float x;
	float y;
	float z;
	float u1;
	float v1;
	float u2;
	float v2;
};
