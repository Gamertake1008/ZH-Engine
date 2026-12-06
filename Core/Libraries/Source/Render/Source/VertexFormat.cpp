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

// VertexFormat.cpp

#include "Render/VertexFormat.h"

#include <cstddef>

namespace render
{

bool decodeVertexFormat(uint32_t code, VertexFormat& out)
{
	out = VertexFormat();
	out.code = code;

	const uint32_t known = vertex::XYZ | vertex::XYZRHW | vertex::Normal | vertex::Diffuse | vertex::Specular | vertex::UVMask;
	const bool xyz = (code & vertex::XYZ) != 0;
	const bool xyzrhw = (code & vertex::XYZRHW) != 0;
	if ((code & ~known) != 0 || xyz == xyzrhw || (xyzrhw && (code & vertex::Normal)))
		return false;
	out.texCoordSets = (code & vertex::UVMask) >> vertex::UVShift;
	if (out.texCoordSets > MaxTexCoordSets)
		return false;

	out.pretransformed = xyzrhw;
	uint32_t offset = xyzrhw ? 16 : 12;
	if (code & vertex::Normal)
	{
		out.normalOffset = int32_t(offset);
		offset += 12;
	}
	if (code & vertex::Diffuse)
	{
		out.diffuseOffset = int32_t(offset);
		offset += 4;
	}
	if (code & vertex::Specular)
	{
		out.specularOffset = int32_t(offset);
		offset += 4;
	}
	for (uint32_t set = 0; set < out.texCoordSets; ++set)
	{
		out.texCoordOffset[set] = int32_t(offset);
		offset += 8;
	}
	out.stride = offset;
	return true;
}

VertexInputLayout vertexInputLayout(const VertexFormat& format)
{
	using rhi::Format;
	static const char* const semanticPosition = "POSITION";
	static const char* const semanticNormal = "NORMAL";
	static const char* const semanticColor = "COLOR";
	static const char* const semanticTexCoord = "TEXCOORD";

	VertexInputLayout layout;
	rhi::VertexElement* e = layout.elements;
	auto fromVertex = [](const char* semantic, uint32_t index, Format f, int32_t offset) {
		return rhi::VertexElement{ semantic, index, f, 0, uint32_t(offset) };
	};
	auto fromDefaults = [](const char* semantic, uint32_t index, Format f, size_t offset) {
		return rhi::VertexElement{ semantic, index, f, VertexDefaultsSlot, uint32_t(offset) };
	};

	// Position: (x, y, z) is padded to w = 1 by the input assembler; XYZRHW carries rhw in w.
	*e++ = fromVertex(semanticPosition, 0, format.pretransformed ? Format::R32G32B32A32_Float : Format::R32G32B32_Float, 0);
	*e++ = format.normalOffset >= 0 ? fromVertex(semanticNormal, 0, Format::R32G32B32_Float, format.normalOffset)
		: fromDefaults(semanticNormal, 0, Format::R32G32B32_Float, offsetof(VertexDefaults, normal));
	*e++ = format.diffuseOffset >= 0 ? fromVertex(semanticColor, 0, Format::B8G8R8A8_UNorm_Vertex, format.diffuseOffset)
		: fromDefaults(semanticColor, 0, Format::B8G8R8A8_UNorm_Vertex, offsetof(VertexDefaults, diffuse));
	*e++ = format.specularOffset >= 0 ? fromVertex(semanticColor, 1, Format::B8G8R8A8_UNorm_Vertex, format.specularOffset)
		: fromDefaults(semanticColor, 1, Format::B8G8R8A8_UNorm_Vertex, offsetof(VertexDefaults, specular));
	for (uint32_t set = 0; set < MaxTexCoordSets; ++set)
	{
		*e++ = set < format.texCoordSets ? fromVertex(semanticTexCoord, set, Format::R32G32_Float, format.texCoordOffset[set])
			: fromDefaults(semanticTexCoord, set, Format::R32G32_Float, offsetof(VertexDefaults, texCoord));
	}
	return layout;
}

} // namespace render
