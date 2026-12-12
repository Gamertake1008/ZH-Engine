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

// FixedFunction.h
// Translation of the raw Direct3D 8 fixed-function state into Direct3D 11.
//
// The game sets render states and texture stage states one by one through the
// DX8Wrapper (Set_DX8_Render_State, Set_DX8_Texture_Stage_State), partly from
// DX8Wrapper::Apply_Shader, partly by hand (terrain, shadows, water, UI). The
// Direct3D 11 renderer keeps the same values in a FixedFunctionState and turns
// them into pipeline state and FixedFunction.hlsl constants at draw time. The values
// are those of d3d8types.h; this header does not need the Direct3D 8 SDK.
//
// Which combinations the game really uses: vault, Plan/Zeichenzustaende.

#pragma once

#include "RenderCheck/Lighting.h"
#include "RenderCheck/ShaderBits.h"
#include "RenderCheck/TexCoords.h"

#include <cstdint>

namespace render
{

/// The Direct3D 8 numbers this translation reads (d3d8types.h).
namespace d3d8
{
enum RenderState : uint32_t
{
	RS_ZENABLE = 7, RS_FILLMODE = 8, RS_SHADEMODE = 9, RS_ZWRITEENABLE = 14, RS_ALPHATESTENABLE = 15,
	RS_SRCBLEND = 19, RS_DESTBLEND = 20, RS_CULLMODE = 22, RS_ZFUNC = 23, RS_ALPHAREF = 24, RS_ALPHAFUNC = 25,
	RS_DITHERENABLE = 26, RS_ALPHABLENDENABLE = 27, RS_FOGENABLE = 28, RS_SPECULARENABLE = 29,
	RS_FOGCOLOR = 34, RS_FOGTABLEMODE = 35, RS_FOGSTART = 36, RS_FOGEND = 37, RS_FOGDENSITY = 38,
	RS_ZBIAS = 47, RS_RANGEFOGENABLE = 48,
	RS_STENCILENABLE = 52, RS_STENCILFAIL = 53, RS_STENCILZFAIL = 54, RS_STENCILPASS = 55, RS_STENCILFUNC = 56,
	RS_STENCILREF = 57, RS_STENCILMASK = 58, RS_STENCILWRITEMASK = 59, RS_TEXTUREFACTOR = 60,
	RS_WRAP0 = 128, RS_CLIPPING = 136, RS_LIGHTING = 137, RS_AMBIENT = 139, RS_FOGVERTEXMODE = 140,
	RS_COLORVERTEX = 141, RS_LOCALVIEWER = 142, RS_NORMALIZENORMALS = 143,
	RS_DIFFUSEMATERIALSOURCE = 145, RS_SPECULARMATERIALSOURCE = 146, RS_AMBIENTMATERIALSOURCE = 147,
	RS_EMISSIVEMATERIALSOURCE = 148, RS_POINTSIZE = 154, RS_POINTSPRITEENABLE = 156, RS_POINTSCALEENABLE = 157,
	RS_COLORWRITEENABLE = 168, RS_BLENDOP = 171,
};
enum StageState : uint32_t
{
	TSS_COLOROP = 1, TSS_COLORARG1 = 2, TSS_COLORARG2 = 3, TSS_ALPHAOP = 4, TSS_ALPHAARG1 = 5, TSS_ALPHAARG2 = 6,
	TSS_BUMPENVMAT00 = 7, TSS_BUMPENVMAT01 = 8, TSS_BUMPENVMAT10 = 9, TSS_BUMPENVMAT11 = 10,
	TSS_TEXCOORDINDEX = 11, TSS_ADDRESSU = 13, TSS_ADDRESSV = 14, TSS_BORDERCOLOR = 15,
	TSS_MAGFILTER = 16, TSS_MINFILTER = 17, TSS_MIPFILTER = 18, TSS_MIPMAPLODBIAS = 19, TSS_MAXMIPLEVEL = 20,
	TSS_MAXANISOTROPY = 21, TSS_BUMPENVLSCALE = 22, TSS_BUMPENVLOFFSET = 23, TSS_TEXTURETRANSFORMFLAGS = 24,
	TSS_ADDRESSW = 25, TSS_COLORARG0 = 26, TSS_ALPHAARG0 = 27, TSS_RESULTARG = 28,
};
// Values
constexpr uint32_t ZB_TRUE = 1;
constexpr uint32_t SHADE_FLAT = 1, SHADE_GOURAUD = 2;
constexpr uint32_t FILL_POINT = 1, FILL_WIREFRAME = 2, FILL_SOLID = 3;
constexpr uint32_t CULL_NONE = 1, CULL_CW = 2, CULL_CCW = 3;
constexpr uint32_t CMP_NEVER = 1, CMP_LESS = 2, CMP_EQUAL = 3, CMP_LESSEQUAL = 4, CMP_GREATER = 5, CMP_NOTEQUAL = 6,
	CMP_GREATEREQUAL = 7, CMP_ALWAYS = 8;
constexpr uint32_t BLEND_ZERO = 1, BLEND_ONE = 2, BLEND_SRCCOLOR = 3, BLEND_INVSRCCOLOR = 4, BLEND_SRCALPHA = 5,
	BLEND_INVSRCALPHA = 6, BLEND_DESTALPHA = 7, BLEND_INVDESTALPHA = 8, BLEND_DESTCOLOR = 9, BLEND_INVDESTCOLOR = 10,
	BLEND_SRCALPHASAT = 11, BLEND_BOTHSRCALPHA = 12, BLEND_BOTHINVSRCALPHA = 13;
constexpr uint32_t BLENDOP_ADD = 1;
constexpr uint32_t STENCILOP_KEEP = 1, STENCILOP_ZERO = 2, STENCILOP_REPLACE = 3, STENCILOP_INCRSAT = 4,
	STENCILOP_DECRSAT = 5, STENCILOP_INVERT = 6, STENCILOP_INCR = 7, STENCILOP_DECR = 8;
constexpr uint32_t FOG_NONE = 0, FOG_LINEAR = 3;
constexpr uint32_t MCS_MATERIAL = 0, MCS_COLOR1 = 1, MCS_COLOR2 = 2;
constexpr uint32_t TOP_DISABLE = 1, TOP_SELECTARG1 = 2, TOP_SELECTARG2 = 3, TOP_MODULATE = 4, TOP_MODULATE2X = 5, TOP_ADD = 7,
	TOP_BLENDTEXTUREALPHA = 13, TOP_DOTPRODUCT3 = 24, TOP_MULTIPLYADD = 25, TOP_LERP = 26;
constexpr uint32_t TA_DIFFUSE = 0, TA_CURRENT = 1, TA_TEXTURE = 2, TA_TFACTOR = 3, TA_SPECULAR = 4,
	TA_COMPLEMENT = 0x10, TA_ALPHAREPLICATE = 0x20;
constexpr uint32_t TCI_PASSTHRU = 0, TCI_CAMERASPACENORMAL = 0x10000, TCI_CAMERASPACEPOSITION = 0x20000,
	TCI_CAMERASPACEREFLECTIONVECTOR = 0x30000;
constexpr uint32_t TADDRESS_WRAP = 1, TADDRESS_MIRROR = 2, TADDRESS_CLAMP = 3, TADDRESS_BORDER = 4;
constexpr uint32_t TEXF_NONE = 0, TEXF_POINT = 1, TEXF_LINEAR = 2, TEXF_ANISOTROPIC = 3;
constexpr uint32_t TTFF_DISABLE = 0, TTFF_COUNT2 = 2, TTFF_PROJECTED = 256;
constexpr uint32_t COLORWRITE_RED = 1, COLORWRITE_GREEN = 2, COLORWRITE_BLUE = 4, COLORWRITE_ALPHA = 8, COLORWRITE_ALL = 0xf;
} // namespace d3d8

constexpr uint32_t FixedFunctionStages = 8;

/// The fixed-function state as a Direct3D 8 device holds it.
struct FixedFunctionState
{
	uint32_t renderStates[256];
	uint32_t stageStates[FixedFunctionStages][32];
	bool textureBound[FixedFunctionStages] = {};
	float textureMatrix[FixedFunctionStages][4][4]; ///< D3DTS_TEXTUREn, row-vector layout
	float vertexShaderConstants[96][4] = {};      ///< SetVertexShaderConstant (translated vertex shaders)
	float pixelShaderConstants[8][4] = {};        ///< SetPixelShaderConstant (translated pixel shaders)

	/// Starts with the defaults of a new Direct3D 8 device (with a depth buffer).
	FixedFunctionState();

	uint32_t rs(d3d8::RenderState state) const { return renderStates[state]; }
	uint32_t tss(uint32_t stage, d3d8::StageState state) const { return stageStates[stage][state]; }
	void setRs(d3d8::RenderState state, uint32_t value) { renderStates[state] = value; }
	void setTss(uint32_t stage, d3d8::StageState state, uint32_t value) { stageStates[stage][state] = value; }
	void setTssFloat(uint32_t stage, d3d8::StageState state, float value);
	float tssFloat(uint32_t stage, d3d8::StageState state) const;
	float rsFloat(d3d8::RenderState state) const;
};

/// Pipeline state plus the dynamic values that are not part of a D3D11 state object.
struct FixedFunctionPipeline
{
	MaterialPipelineState state;
	uint8_t stencilRef = 0;
	bool flatShading = false; ///< D3DRS_SHADEMODE FLAT: draw with MaterialShaders::pixelShaderFlat
};

/// zbiasAsOnAmd: ZBIAS as Direct3D 8 drew it on AMD or on NVIDIA (render::zbiasAsOnAmd).
FixedFunctionPipeline pipelineFromFixedFunction(const FixedFunctionState& state, bool zbiasAsOnAmd);

/// Number of stages the fixed-function cascade uses (stop at the first COLOROP DISABLE).
uint32_t activeStageCount(const FixedFunctionState& state);

/// FixedFunction.hlsl constants. Stages without texture behave as measured on Direct3D 8
/// (materialtest --scene drawstates): a colour operation that reads the texture turns
/// the stage off, an alpha operation reads alpha 0 on AMD, 1 on NVIDIA (missingTextureAlpha,
/// render::missingTextureAlpha).
MaterialConstants materialConstantsFromFixedFunction(const FixedFunctionState& state, float missingTextureAlpha);

/// Texture coordinate generation of stages 0 to 3 (2 and 3 for pixel shaders).
TexCoordConstants texCoordConstantsFromFixedFunction(const FixedFunctionState& state, bool pretransformed);

/// The lighting render states (D3DRS_LIGHTING, colour sources, ambient, normalisation,
/// local viewer) into the material and lighting state. Material colours and lights
/// come from D3DMATERIAL8 / D3DLIGHT8 and stay as they are.
void applyLightingStates(const FixedFunctionState& state, VertexMaterial& material, LightingState& lighting);

/// Sampler of a stage (filters and address modes).
rhi::SamplerDesc samplerFromFixedFunction(const FixedFunctionState& state, uint32_t stage);

} // namespace render
