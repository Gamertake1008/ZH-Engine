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

// vertexformat.cpp
// Sizes and offsets of the vertex formats (see vertexformat.h).

#include "vertexformat.h"
#include "WWDebug/wwdebug.h"
#include "WWLib/wwstring.h"

namespace
{
const RenderVertexFormat KnownBits =
	RenderVertex_XYZ | RenderVertex_XYZRHW | RenderVertex_Normal | RenderVertex_Diffuse | RenderVertex_Specular | RenderVertex_UV_Mask;
}

bool Is_Valid_Vertex_Format(RenderVertexFormat format)
{
	if ((format & ~KnownBits) != 0) {
		return false;
	}
	const bool xyz = (format & RenderVertex_XYZ) != 0;
	const bool xyzrhw = (format & RenderVertex_XYZRHW) != 0;
	if (xyz == xyzrhw) {
		return false;
	}
	if (xyzrhw && (format & RenderVertex_Normal)) {
		return false;
	}
	return Get_Vertex_UV_Count(format) <= MAX_VERTEX_UV_SETS;
}

unsigned VertexFormatInfoClass::Get_Vertex_Size(RenderVertexFormat format)
{
	WWASSERT(Is_Valid_Vertex_Format(format));
	unsigned size = (format & RenderVertex_XYZRHW) ? 4 * sizeof(float) : 3 * sizeof(float);
	if (format & RenderVertex_Normal) {
		size += 3 * sizeof(float);
	}
	if (format & RenderVertex_Diffuse) {
		size += sizeof(unsigned);
	}
	if (format & RenderVertex_Specular) {
		size += sizeof(unsigned);
	}
	size += Get_Vertex_UV_Count(format) * 2 * sizeof(float);
	return size;
}

VertexFormatInfoClass::VertexFormatInfoClass(RenderVertexFormat format)
	:
	Format(format),
	VertexSize(Get_Vertex_Size(format))
{
	NormalOffset = (format & RenderVertex_XYZRHW) ? 4 * sizeof(float) : 3 * sizeof(float);

	DiffuseOffset = NormalOffset;
	if (format & RenderVertex_Normal) {
		DiffuseOffset += 3 * sizeof(float);
	}

	SpecularOffset = DiffuseOffset;
	if (format & RenderVertex_Diffuse) {
		SpecularOffset += sizeof(unsigned);
	}

	UVOffset[0] = SpecularOffset;
	if (format & RenderVertex_Specular) {
		UVOffset[0] += sizeof(unsigned);
	}

	for (unsigned set = 1; set < MAX_VERTEX_UV_SETS; ++set) {
		UVOffset[set] = UVOffset[set - 1] + 2 * sizeof(float);
	}
}

unsigned VertexFormatInfoClass::Get_UV_Offset(unsigned set) const
{
	WWASSERT(set < MAX_VERTEX_UV_SETS);
	return UVOffset[set];
}

void VertexFormatInfoClass::Get_Format_Name(StringClass& name) const
{
	name = (Format & RenderVertex_XYZRHW) ? "XYZRHW" : "XYZ";
	if (Format & RenderVertex_Normal) {
		name += "|NORMAL";
	}
	if (Format & RenderVertex_Diffuse) {
		name += "|DIFFUSE";
	}
	if (Format & RenderVertex_Specular) {
		name += "|SPECULAR";
	}
	const unsigned uv_count = Get_Vertex_UV_Count(Format);
	if (uv_count) {
		StringClass uv;
		uv.Format("|UV%u", uv_count);
		name += uv;
	}
}
