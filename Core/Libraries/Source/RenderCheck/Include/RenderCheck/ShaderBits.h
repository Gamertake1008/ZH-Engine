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

// ShaderBits.h
// Translation of the W3D material description (ShaderClass::ShaderBits, see
// WW3D2/shader.h) into the texture stage constants of FixedFunction.hlsl. The bit
// layout (Render/W3DMaterial.h) is identical to ShaderClass, so the 32-bit value can
// be passed through unchanged.
//
// The behaviour reproduces DX8Wrapper::Apply_Shader of the D3D8 renderer exactly,
// including its quirks (see Plan/Material-Shader.md in the project vault):
//  - source blend 3 ("ONE_MINUS_SRC_ALPHA") actually blends with DESTCOLOR
//  - DETAILCOLOR_SUB/SUBR, BLEND are computed as the code does, not as the
//    comments in shader.h describe
//  - alpha test reference is fixed at 0x60, compare "greater or equal"

#pragma once

#include "RHI/RHI.h"
#include "Render/W3DMaterial.h"
#include "RenderCheck/TexCoords.h"

#include <cstdint>

namespace render
{

/// The ShaderClass bit layout lives with the material shader (Render/W3DMaterial.h).
namespace sb = w3d;
using w3d::AlphaTestReference;

// Operations of the texture stages, as evaluated in FixedFunction.hlsl. The values are
// those of D3DTEXTUREOP, so raw Direct3D 8 texture stage states can be passed on
// unchanged (FixedFunction.h). Values must match the constants in FixedFunction.hlsl.
enum class StageOp : int32_t
{
	Disable = 1,        ///< stage off (stage 0: result = diffuse; later stages end the cascade)
	SelectArg1, SelectArg2, Modulate, Modulate2x, Modulate4x, Add, AddSigned, AddSigned2x, Subtract, AddSmooth,
	BlendDiffuseAlpha, BlendTextureAlpha, BlendFactorAlpha, BlendTextureAlphaPM, BlendCurrentAlpha, PreModulate,
	ModulateAlphaAddColor, ModulateColorAddAlpha, ModulateInvAlphaAddColor, ModulateInvColorAddAlpha,
	BumpEnvMap, BumpEnvMapLuminance, DotProduct3, MultiplyAdd, Lerp,
};
/// Values of D3DTA_*: a selector plus the modifier bits below.
enum class StageArg : int32_t { Diffuse = 0, Current = 1, Texture = 2, TFactor = 3, Specular = 4 };
constexpr int32_t StageArgComplement = 0x10;     ///< D3DTA_COMPLEMENT: 1 - value
constexpr int32_t StageArgAlphaReplicate = 0x20; ///< D3DTA_ALPHAREPLICATE: alpha into all channels

/// Constant buffer of FixedFunction.hlsl (register b1). 16-byte aligned like HLSL.
struct MaterialConstants
{
	int32_t stage0[8];   // colorOp, colorArg1, colorArg2, colorArg0, alphaOp, alphaArg1, alphaArg2, alphaArg0
	int32_t stage1[8];
	int32_t alphaFunc;   // D3DCMPFUNC of the alpha test, 0 = no alpha test
	int32_t fog;         // 1 = apply fog
	int32_t specular;    // 1 = add vertex specular colour
	int32_t texturing;
	float alphaRef;
	int32_t textureBound[2]; // a texture is bound to stage 0 / 1 (else D3DTA_TEXTURE reads unboundTexture)
	float pad0;
	float fogColor[4];
	float bumpMatrix[4]; // 00, 01, 10, 11
	float bumpLuminance[2]; // scale, offset
	float pad1[2];
	float textureFactor[4]; // D3DRS_TEXTUREFACTOR as r, g, b, a
	float unboundTexture[4]; // what D3DTA_TEXTURE gives on a stage without texture
};
static_assert(sizeof(MaterialConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

/// Global render settings that DX8Wrapper::Apply_Shader reads from DX8Wrapper.
struct MaterialGlobals
{
	bool fogEnabled = false;    ///< DX8Wrapper::Get_Fog_Enable() and fog allowed
	uint32_t fogColor = 0;      ///< 0xRRGGBB
};

MaterialConstants materialConstantsFromShaderBits(uint32_t bits, const MaterialGlobals& globals, const BumpEnvironment& bump = {});

/// Vertex shader + pixel shader of FixedFunction.hlsl.
struct MaterialShaders
{
	std::unique_ptr<rhi::Shader> vertexShader;
	std::unique_ptr<rhi::Shader> pixelShader;
	std::unique_ptr<rhi::Shader> pixelShaderFlat; ///< D3DSHADE_FLAT: colours not interpolated
};

/// Constant buffer of FixedFunction.hlsl (register b0), per draw.
struct MaterialTransform
{
	float worldView[4][4];
	float projection[4][4];
	float normalMatrix[4][4]; ///< inverse transpose of worldView (upper 3x3 used)
	float fogStart;
	float fogEnd;
	int32_t rangeFog;        ///< D3DRS_RANGEFOGENABLE: fog by distance to the eye instead of camera z
	int32_t pretransformed;  ///< XYZRHW vertices (set by setVertexFormat)
	float viewport[4];       ///< x, y, width, height in pixels (set by setViewport)
	int32_t d3d8PixelCenters; ///< 1 = rasterise like Direct3D 8 (pixel centres on integer coordinates)
	int32_t pad[3];
	int32_t texCoordSize[8]; ///< components of each vertex texture coordinate set (set by setVertexFormat)
};
static_assert(sizeof(MaterialTransform) % 16 == 0, "constant buffer size must be a multiple of 16");

struct VertexFormat;
/// Viewport of the draw. d3d8PixelCenters shifts the image by half a pixel so it
/// lands on exactly the pixels Direct3D 8 would cover (D3D8 samples pixels at
/// integer coordinates, D3D10+ at half-integers).
void setViewport(MaterialTransform& out, float x, float y, float width, float height, bool d3d8PixelCenters);
/// Vertex format of the draw (texture coordinate sizes, pre-transformed positions).
void setVertexFormat(MaterialTransform& out, const VertexFormat& format);

bool createMaterialShaders(rhi::Device& device, MaterialShaders& out);

} // namespace render
