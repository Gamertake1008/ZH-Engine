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
#include "Render/ShaderBits.h"

#include <cstddef>

namespace render
{

bool decodeVertexFormat(uint32_t code, VertexFormat& out)
{
	out = VertexFormat();
	out.code = code;
	uint32_t offset = 0;

	switch (code & fvf::PositionMask)
	{
	case fvf::XYZ: offset = 12; break;
	case fvf::XYZRHW: offset = 16; out.pretransformed = true; break;
	case fvf::XYZB1: offset = 12; out.blendValues = 1; break;
	case fvf::XYZB2: offset = 12; out.blendValues = 2; break;
	case fvf::XYZB3: offset = 12; out.blendValues = 3; break;
	case fvf::XYZB4: offset = 12; out.blendValues = 4; break;
	case fvf::XYZB5: offset = 12; out.blendValues = 5; break;
	default: return false;
	}
	// Blend weights (the last one may be UBYTE4 indices, same size) are skipped.
	offset += out.blendValues * 4;

	if (code & fvf::Normal)
	{
		out.normalOffset = int32_t(offset);
		offset += 12;
	}
	if (code & fvf::PSize)
	{
		out.pointSizeOffset = int32_t(offset);
		offset += 4;
	}
	if (code & fvf::Diffuse)
	{
		out.diffuseOffset = int32_t(offset);
		offset += 4;
	}
	if (code & fvf::Specular)
	{
		out.specularOffset = int32_t(offset);
		offset += 4;
	}

	out.texCoordSets = (code & fvf::TexCountMask) >> fvf::TexCountShift;
	if (out.texCoordSets > MaxTexCoordSets)
		return false;
	for (uint32_t set = 0; set < out.texCoordSets; ++set)
	{
		static const uint32_t sizeFromBits[4] = { 2, 3, 4, 1 };
		const uint32_t size = sizeFromBits[(code >> (set * 2 + 16)) & 3];
		out.texCoordOffset[set] = int32_t(offset);
		out.texCoordSize[set] = size;
		offset += size * 4;
	}
	out.stride = offset;
	return true;
}

VertexInputLayout vertexInputLayout(const VertexFormat& format)
{
	using rhi::Format;
	static const Format floatFormats[5] = { Format::Unknown, Format::R32_Float, Format::R32G32_Float, Format::R32G32B32_Float, Format::R32G32B32A32_Float };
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
		*e++ = set < format.texCoordSets ? fromVertex(semanticTexCoord, set, floatFormats[format.texCoordSize[set]], format.texCoordOffset[set])
			: fromDefaults(semanticTexCoord, set, Format::R32G32_Float, offsetof(VertexDefaults, texCoord));
	}
	return layout;
}

void setViewport(MaterialTransform& out, float x, float y, float width, float height, bool d3d8PixelCenters)
{
	out.viewport[0] = x;
	out.viewport[1] = y;
	out.viewport[2] = width;
	out.viewport[3] = height;
	out.d3d8PixelCenters = d3d8PixelCenters;
}

void setVertexFormat(MaterialTransform& out, const VertexFormat& format)
{
	out.pretransformed = format.pretransformed;
	for (uint32_t set = 0; set < MaxTexCoordSets; ++set)
		out.texCoordSize[set] = int32_t(set < format.texCoordSets ? format.texCoordSize[set] : 2);
}

} // namespace render
