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

// LegacyShader.h
// Direct3D 8 shader bytecode (ps.1.0-1.3, vs.1.1) translated into HLSL for Direct3D 11.
//
// The game creates its shaders from Direct3D 8 bytecode: assembled .pso/.vso files
// from shaders.big / ShadersZH.big (terrain, roads, trees, filters, waves) and token
// arrays in the code (water). Renderer::Create_Pixel_Shader / Create_Vertex_Shader
// pass that bytecode on; the Direct3D 11 renderer turns it into HLSL here and
// compiles it at load time. So mod shaders work the same way.
//
// The translated pixel shaders read the same vertex output as FixedFunction.hlsl
// (VSOut), so they work after the fixed-function vertex shader as well as after a
// translated vertex shader. Fog and alpha test, which Direct3D 8 applies after the
// pixel shader, are part of the translation.

#pragma once

#include "RHI/RHI.h"

#include <cstdint>
#include <span>
#include <string>
#include <vector>

namespace render
{

struct FixedFunctionState;

constexpr uint32_t LegacyConstantsSlot = 4;     ///< b4 in the vertex and in the pixel shader
constexpr uint32_t LegacyVertexConstantCount = 96;
constexpr uint32_t LegacyPixelConstantCount = 8;
constexpr uint32_t LegacyPixelTextures = 4;     ///< t0..t3 (ps.1.1)

/// Constant buffer b4 of a translated vertex shader.
struct LegacyVertexConstants
{
	float c[LegacyVertexConstantCount][4];
	float viewport[4];        ///< x, y, width, height in pixels
	int32_t d3d8PixelCenters; ///< 1 = rasterise like Direct3D 8 (see setViewport in ShaderBits.h)
	int32_t pad[3];
};
static_assert(sizeof(LegacyVertexConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

/// Constant buffer b4 of a translated pixel shader.
struct LegacyPixelConstants
{
	float c[LegacyPixelConstantCount][4];
	float bumpMatrix[LegacyPixelTextures][4];    ///< per stage: BUMPENVMAT00, 01, 10, 11
	float bumpLuminance[LegacyPixelTextures][4]; ///< per stage: BUMPENVLSCALE, BUMPENVLOFFSET
	int32_t texStage[LegacyPixelTextures][4];    ///< per stage: TTFF count, projected
	int32_t alphaFunc;                           ///< D3DCMP of the alpha test, 0 = off
	int32_t fog;
	float alphaRef;
	float pad;
	float fogColor[4];
};
static_assert(sizeof(LegacyPixelConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

/// A translated shader.
struct LegacyShader
{
	bool pixel = false;
	uint32_t version = 0;        ///< major << 8 | minor
	std::string hlsl;            ///< entry point "main"
	const char* profile = "";    ///< vs_5_0 / ps_5_0
	/// Vertex shader: input layout from the declaration. Semantic "V", index = input register.
	std::vector<rhi::VertexElement> inputLayout;
	uint32_t streamCount = 0;
};

/// Number of tokens of a shader up to and including the end token, 0 if there is none
/// within maxTokens.
size_t legacyShaderLength(const uint32_t* code, size_t maxTokens = 1u << 16);

/// Translates Direct3D 8 bytecode. Vertex shaders need their declaration (D3DVSD
/// tokens). flatShading: pixel shader variant for D3DSHADE_FLAT (colours not
/// interpolated). False with a message in `error` for bytecode it cannot translate.
bool translateLegacyShader(std::span<const uint32_t> code, const uint32_t* declaration, bool flatShading, LegacyShader& out,
	std::string* error);

/// Constants of a translated vertex shader: SetVertexShaderConstant values of the state.
LegacyVertexConstants legacyVertexConstants(const FixedFunctionState& state, float x, float y, float width, float height,
	bool d3d8PixelCenters);

/// Constants of a translated pixel shader: SetPixelShaderConstant values, bump matrices,
/// projection, alpha test and fog of the state.
LegacyPixelConstants legacyPixelConstants(const FixedFunctionState& state);

} // namespace render
