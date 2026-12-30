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

// W3DMaterial.h
// The material shader of the Direct3D 11 renderer: every normal surface of the game
// (models, units, buildings, particles) is drawn with W3DMaterial.hlsl.
//
// The input is the W3D description of a surface, in W3D terms:
//  - ShaderClass bits (colour equation, fog, alpha test, specular, blending, depth, culling),
//  - VertexMaterialClass colours and colour sources,
//  - the lights (LightEnvironmentClass or a single LightClass),
//  - per texture stage a texture mapping (mapper input + matrix).
// There are no Direct3D 8 texture stages, texture ops or render states here. The
// formulas reproduce what the original looks like, including its quirks; they are
// written down in the vault (Plan/Material-Shader.md) and checked pixel by pixel
// against real Direct3D 8 with materialtest (--api w3d).
//
// Matrices use the row-vector layout of the whole renderer: v' = v * M, m[row][column].

#pragma once

#include "RHI/RHI.h"

#include <cstdint>
#include <memory>

namespace render
{

//-----------------------------------------------------------------------------
// ShaderClass bits: same layout and enum values as WW3D2/shader.h, so the 32-bit
// value of ShaderClass is passed through unchanged.
//-----------------------------------------------------------------------------
/// Trilinear filtering (MIPFILTER LINEAR) as Direct3D 8 drew it, measured with materialtest
/// --scene mipfilter: Direct3D 8 mixes two mip levels linearly on AMD and NVIDIA. Direct3D 11
/// on NVIDIA does the same, to the bit; Direct3D 11 on AMD shortens the blend. So only on AMD
/// does the shader mix the levels itself (sampleStage); elsewhere the sampler does, which on
/// NVIDIA is exact and the shader's mix is not (1 step off on 1.75 % of the pixels). Other
/// vendors are not measured and use the sampler.
inline bool mixLevelsInShader(const rhi::AdapterInfo& adapter)
{
	return adapter.vendorId == 0x1002; // AMD
}

/// The alpha test (ALPHAREF, pass when alpha >= reference) as Direct3D 8 drew it: on NVIDIA
/// it compares the alpha as the 8 bits it would write (measured in Weg Schritt 6g4: the float
/// compare let other edge texels of the trees through); on AMD it compares more exactly, the
/// float compare is the one that matches (measured in 6g7: the 8-bit compare gave 35 - 130
/// wrong edge pixels per image, the float compare none). Other vendors are not measured and
/// compare 8 bits (W3DPixel.hlsli, alphaTestDrops).
inline bool alphaTestIn8Bits(const rhi::AdapterInfo& adapter)
{
	return adapter.vendorId != 0x1002; // not AMD
}

/// D3DRS_ZBIAS as Direct3D 8 drew it on this card (zbiasDepthBias, zbiasSlopeScale): measured
/// on AMD and on NVIDIA (materialtest --scene zbias), the two differ. Other vendors are not
/// measured and use the NVIDIA rule.
inline bool zbiasAsOnAmd(const rhi::AdapterInfo& adapter)
{
	return adapter.vendorId == 0x1002; // AMD
}

/// What D3DTA_TEXTURE reads on a stage without texture when only the alpha operation uses it
/// (materialtest --scene drawstates, tiles 41/42): the alpha is 0 on AMD, 1 on NVIDIA. Other
/// vendors are not measured and use the NVIDIA value. The colour is not read in that case.
inline float missingTextureAlpha(const rhi::AdapterInfo& adapter)
{
	return adapter.vendorId == 0x1002 ? 0.0f : 1.0f; // AMD 0, else 1
}

namespace w3d
{
constexpr uint32_t SHIFT_DEPTHCOMPARE = 0, MASK_DEPTHCOMPARE = 7u << 0;
constexpr uint32_t SHIFT_DEPTHMASK = 3, MASK_DEPTHMASK = 1u << 3;
constexpr uint32_t SHIFT_COLORMASK = 4, MASK_COLORMASK = 1u << 4;
constexpr uint32_t SHIFT_DSTBLEND = 5, MASK_DSTBLEND = 7u << 5;
constexpr uint32_t SHIFT_FOG = 8, MASK_FOG = 3u << 8;
constexpr uint32_t SHIFT_PRIGRADIENT = 10, MASK_PRIGRADIENT = 7u << 10;
constexpr uint32_t SHIFT_SECGRADIENT = 13, MASK_SECGRADIENT = 1u << 13;
constexpr uint32_t SHIFT_SRCBLEND = 14, MASK_SRCBLEND = 3u << 14;
constexpr uint32_t SHIFT_TEXTURING = 16, MASK_TEXTURING = 1u << 16;
constexpr uint32_t SHIFT_NPATCHENABLE = 17, MASK_NPATCHENABLE = 1u << 17;
constexpr uint32_t SHIFT_ALPHATEST = 18, MASK_ALPHATEST = 1u << 18;
constexpr uint32_t SHIFT_CULLMODE = 19, MASK_CULLMODE = 1u << 19;
constexpr uint32_t SHIFT_POSTDETAILCOLORFUNC = 20, MASK_POSTDETAILCOLORFUNC = 15u << 20;
constexpr uint32_t SHIFT_POSTDETAILALPHAFUNC = 24, MASK_POSTDETAILALPHAFUNC = 7u << 24;

enum DepthCompare { PASS_NEVER, PASS_LESS, PASS_EQUAL, PASS_LEQUAL, PASS_GREATER, PASS_NOTEQUAL, PASS_GEQUAL, PASS_ALWAYS };
enum DstBlend { DSTBLEND_ZERO, DSTBLEND_ONE, DSTBLEND_SRC_COLOR, DSTBLEND_ONE_MINUS_SRC_COLOR, DSTBLEND_SRC_ALPHA, DSTBLEND_ONE_MINUS_SRC_ALPHA, DSTBLEND_MAX };
enum SrcBlend { SRCBLEND_ZERO, SRCBLEND_ONE, SRCBLEND_SRC_ALPHA, SRCBLEND_ONE_MINUS_SRC_ALPHA, SRCBLEND_MAX };
enum Fog { FOG_DISABLE, FOG_ENABLE, FOG_SCALE_FRAGMENT, FOG_WHITE };
enum PriGradient { GRADIENT_DISABLE, GRADIENT_MODULATE, GRADIENT_ADD, GRADIENT_BUMPENVMAP, GRADIENT_BUMPENVMAPLUMINANCE, GRADIENT_MODULATE2X };
enum DetailColor
{
	DETAILCOLOR_DISABLE, DETAILCOLOR_DETAIL, DETAILCOLOR_SCALE, DETAILCOLOR_INVSCALE, DETAILCOLOR_ADD, DETAILCOLOR_SUB,
	DETAILCOLOR_SUBR, DETAILCOLOR_BLEND, DETAILCOLOR_DETAILBLEND, DETAILCOLOR_ADDSIGNED, DETAILCOLOR_ADDSIGNED2X,
	DETAILCOLOR_SCALE2X, DETAILCOLOR_MODALPHAADDCOLOR,
};
enum DetailAlpha { DETAILALPHA_DISABLE, DETAILALPHA_DETAIL, DETAILALPHA_SCALE, DETAILALPHA_INVSCALE };

constexpr uint32_t make(uint32_t depthCompare, uint32_t depthMask, uint32_t colorMask, uint32_t srcBlend, uint32_t dstBlend,
	uint32_t fog, uint32_t priGradient, uint32_t secGradient, uint32_t texturing, uint32_t alphaTest, uint32_t cullMode,
	uint32_t detailColor, uint32_t detailAlpha)
{
	return depthCompare << SHIFT_DEPTHCOMPARE | depthMask << SHIFT_DEPTHMASK | colorMask << SHIFT_COLORMASK
		| dstBlend << SHIFT_DSTBLEND | fog << SHIFT_FOG | priGradient << SHIFT_PRIGRADIENT | secGradient << SHIFT_SECGRADIENT
		| srcBlend << SHIFT_SRCBLEND | texturing << SHIFT_TEXTURING | alphaTest << SHIFT_ALPHATEST | cullMode << SHIFT_CULLMODE
		| detailColor << SHIFT_POSTDETAILCOLORFUNC | detailAlpha << SHIFT_POSTDETAILALPHAFUNC;
}

inline uint32_t field(uint32_t bits, uint32_t mask, uint32_t shift) { return (bits & mask) >> shift; }

/// Alpha test of DX8Wrapper::Apply_Shader: pass when alpha >= 0x60 / 255. A fading mesh
/// (alpha override, meshrenderer.cpp) lowers the reference to int(0x60 * override).
constexpr uint32_t AlphaTestReference = 0x60;
} // namespace w3d

/// The part of a material that is pipeline state, not shader code.
struct MaterialPipelineState
{
	rhi::BlendState blend;
	rhi::DepthStencilState depthStencil;
	rhi::RasterState raster;
};

/// Blending, depth and culling of ShaderClass bits (DX8Wrapper::Apply_Shader).
MaterialPipelineState materialPipelineState(uint32_t shaderBits);

/// The source and destination blend factors of ShaderClass bits (srcBlendLUT, dstBlendLUT;
/// colour writes off = ZERO / ONE). Blending is on unless they are ONE / ZERO.
void materialBlendFactors(uint32_t shaderBits, rhi::BlendFactor& src, rhi::BlendFactor& dst);

/// Blending with these factors, as the Direct3D 8 device did it: the alpha channel blends
/// with the colour factors (their alpha equivalent in Direct3D 11).
rhi::BlendState materialBlendState(bool enable, rhi::BlendFactor src, rhi::BlendFactor dst);

/// D3DRS_ZBIAS (0..16, towards the camera) as Direct3D 11 depth bias, measured on Direct3D 8
/// (materialtest --scene zbias, sloped decals at sub-pixel resolution, slopes 0.25..4096).
/// Per card (zbiasAsOnAmd):
///  - AMD: 2 units of the D24 depth buffer per step, plus (0.25 + step / 8) times the depth
///    slope; ZBIAS 0 moves nothing, not even by the 0.25 of the slope;
///  - NVIDIA: 1 unit per step, plus step / 4 times the depth slope.
inline int32_t zbiasDepthBias(uint32_t zbias, bool asOnAmd) { return (asOnAmd ? -2 : -1) * int32_t(zbias); }
inline float zbiasSlopeScale(uint32_t zbias, bool asOnAmd)
{
	if (zbias == 0)
		return 0.0f;
	return asOnAmd ? -(0.25f + 0.125f * float(zbias)) : -0.25f * float(zbias);
}

//-----------------------------------------------------------------------------
// Lights and material colours
//-----------------------------------------------------------------------------

constexpr uint32_t MaxMaterialLights = 4;

/// The two kinds of light the game sends. (LightClass also knows spot lights, but
/// no caller sends one: LightEnvironmentClass turns weak point/spot lights into
/// ambient on the CPU and only W3DWater calls Renderer::Set_Light, with a
/// directional light. Unreachable cases are not rebuilt, see Entscheidungen.)
enum class RenderLightKind : int32_t { Directional = 0, Point = 1 };

struct RenderLight
{
	RenderLightKind kind = RenderLightKind::Directional;
	float diffuse[3] = {};
	float specular[3] = {};
	float ambient[3] = {};          ///< point lights of the light environment carry an ambient part
	float position[3] = {};         ///< world space (point)
	float direction[3] = { 0, 0, 1 }; ///< world space, the direction the light shines in (directional)
	float range = 0.0f;             ///< point: no contribution at all beyond this distance
	float attenuation[3] = { 1, 0, 0 }; ///< point: 1 / (a0 + a1 d + a2 d^2)
};

struct LightSet
{
	float sceneAmbient[3] = {};     ///< ambient light of the scene (light environment: Get_Equivalent_Ambient)
	uint32_t count = 0;
	RenderLight lights[MaxMaterialLights];
};

/// VertexMaterialClass::ColorSourceType: where a material colour comes from.
enum class MaterialColorSource : int32_t { Material = 0, Color1 = 1, Color2 = 2 };

/// VertexMaterialClass. Specular always comes from the material (the engine never changes that).
struct MaterialColors
{
	bool lighting = false;          ///< false: diffuse = vertex colour 1, specular = vertex colour 2
	float ambient[3] = { 1, 1, 1 };
	float diffuse[3] = { 1, 1, 1 };
	float opacity = 1.0f;           ///< alpha of the lit diffuse colour
	float specular[3] = {};
	float emissive[3] = {};
	float shininess = 1.0f;
	MaterialColorSource ambientSource = MaterialColorSource::Material;
	MaterialColorSource diffuseSource = MaterialColorSource::Material;
	MaterialColorSource emissiveSource = MaterialColorSource::Material;
};

//-----------------------------------------------------------------------------
// Texture mapping (WW3D2 texture mappers)
//-----------------------------------------------------------------------------

/// What a texture mapper feeds into its matrix. Generated inputs are in camera space.
enum class MappingInput : int32_t
{
	VertexUV = 0,         ///< (u, v, 1, 0) of vertex UV set `uvSet`
	CameraNormal = 1,     ///< (n, 1)
	CameraPosition = 2,   ///< (p, 1)
	CameraReflection = 3, ///< (r, 1), r = e - 2 (n.e) n, e = normalize(p)
};

/// One texture stage: mapped = input * matrix, uv = mapped.xy; projected mappers
/// (ScreenMapperClass, MatrixMapperClass PERSPECTIVE) divide by mapped.z per pixel.
/// Without a mapper: VertexUV, not transformed.
struct TextureMapping
{
	MappingInput input = MappingInput::VertexUV;
	uint32_t uvSet = 0;
	bool projected = false;
	/// TEXTURETRANSFORMFLAGS on: input * matrix. Off: input.xy as it is. Not the same as the
	/// identity matrix: a NaN in one coordinate (ZBValvStat.W3D stores some) would reach the
	/// other one through NaN * 0, while Direct3D 8 keeps it in its own coordinate.
	bool transformed = false;
	float matrix[4][4] = { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 }, { 0, 0, 0, 1 } };
};

//-----------------------------------------------------------------------------
// One draw
//-----------------------------------------------------------------------------

struct W3DMaterialDraw
{
	uint32_t shaderBits = 0;
	/// Alpha test reference 0..255 (with ALPHATEST_ENABLE). 0x60, lower while a mesh fades out.
	uint32_t alphaReference = w3d::AlphaTestReference;
	float world[4][4] = { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 }, { 0, 0, 0, 1 } };
	float view[4][4] = { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 }, { 0, 0, 0, 1 } };
	float projection[4][4] = { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 }, { 0, 0, 0, 1 } };
	bool normalizeNormals = false;  ///< the object is scaled (Get_ObjectScale() != 1)

	bool vertexHasColor1 = true;    ///< the vertex format has a diffuse colour
	bool vertexHasColor2 = true;    ///< the vertex format has a specular colour
	MaterialColors material;
	LightSet lights;

	TextureMapping mapping[2];
	bool hasTexture[2] = { false, false }; ///< a missing texture switches its part of the colour equation off
	/// The shader mixes the two mip levels of the stage itself (W3DPixel.hlsli, sampleStage):
	/// MIPFILTER LINEAR on a device where mixLevelsInShader says so. Otherwise the sampler's
	/// own mip filter does it.
	bool trilinear[2] = { false, false };
	/// The alpha test compares 8 bits (alphaTestIn8Bits), else the float alpha.
	bool alphaTest8Bits = true;
	/// The alpha a missing detail texture reads when only the detail alpha uses it
	/// (missingTextureAlpha).
	float missingTextureAlpha = 1.0f;
	/// WW3D::Enable_Coloring when stage 0 was last set (DX8Wrapper::Apply_Shader): stage 0's
	/// colour and alpha are the texture factor (SELECTARG2 TFACTOR), lighting is off.
	bool coloring = false;
	uint32_t textureFactor = 0;     ///< TEXTUREFACTOR, 0xAARRGGBB

	bool sceneFog = false;          ///< fog of the scene is on (DX8Wrapper::Get_Fog_Enable)
	uint32_t fogColor = 0;          ///< 0xRRGGBB
	float fogStart = 0.0f;          ///< linear fog by distance to the camera
	float fogEnd = 1.0f;

	/// BumpEnvTextureMapperClass of stage 0: rotating du/dv matrix (00, 01, 10, 11).
	/// Engine start-up state: identity.
	float bumpMatrix[4] = { 1, 0, 0, 1 };
	/// GRADIENT_BUMPENVMAPLUMINANCE: detail texture * saturate(T0.b * scale + offset).
	/// The engine sets 1 / 0 on texture stage 1, Direct3D 8 reads the stage doing the
	/// bump (stage 0, default 0 / 0): materialtest --scene w3d checks which one holds.
	float bumpLuminance[2] = { 0, 0 };
};

//-----------------------------------------------------------------------------
// Constant buffers of W3DMaterial.hlsl (16-byte aligned like HLSL)
//-----------------------------------------------------------------------------

struct W3DLightConstants
{
	float kindRange[4];   // kind, range
	float diffuse[4];
	float specular[4];
	float ambient[4];
	float position[4];    // camera space
	float direction[4];   // camera space, normalised, direction to the light
	float attenuation[4];
};

/// register b0, vertex shader
struct W3DVertexConstants
{
	float worldView[4][4];
	float worldViewProjection[4][4]; // world * view * projection
	float normalMatrix[4][4]; // inverse transpose of worldView (upper 3x3 used)
	float mapping0[4][4];
	float mapping1[4][4];
	int32_t mappingInput[4];  // input0, uvSet0, input1, uvSet1
	int32_t projected[4];     // projected stage 0, stage 1; transformed stage 0, stage 1
	int32_t lighting[4];      // on, lightCount, normalizeNormals, specular
	int32_t colorSources[4];  // ambient, diffuse, emissive
	int32_t vertexColors[4];  // has colour 1, has colour 2
	float fog[4];             // start, end
	float sceneAmbient[4];
	float materialAmbient[4];
	float materialDiffuse[4]; // rgb, opacity
	float materialSpecular[4]; // rgb, shininess
	float materialEmissive[4];
	W3DLightConstants lights[MaxMaterialLights];
};
static_assert(sizeof(W3DVertexConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

/// register b1, pixel shader
struct W3DPixelConstants
{
	int32_t shading[4];       // primary gradient, detail colour, detail alpha, texturing
	int32_t flags[4];         // has texture 0, has texture 1, add specular, fog
	float fogColor[4];
	float bumpMatrix[4];
	float bumpLuminance[4];   // scale, offset
	float alphaReference[4];  // reference / 255, compare in 8 bits (1) or as float (0)
	int32_t trilinear[4];     // stage 0, stage 1: mip levels mixed in the shader
	int32_t coloring[4];      // stage 0 selects the texture factor (WW3D::Enable_Coloring)
	float textureFactor[4];   // TEXTUREFACTOR, r g b a
	float missingTexture[4];  // what stage 1 reads without texture (only the alpha is used)
};
static_assert(sizeof(W3DPixelConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

void w3dMaterialConstants(const W3DMaterialDraw& draw, W3DVertexConstants& vs, W3DPixelConstants& ps);

//-----------------------------------------------------------------------------
// Shaders
//-----------------------------------------------------------------------------

/// The vertex shader and the two pixel shader variants. The alpha test is a variant,
/// not a branch: a pixel shader that can `discard` loses early depth writes even when
/// it never discards (Entscheidungen in the vault).
struct W3DMaterialShaders
{
	std::unique_ptr<rhi::Shader> vertexShader;
	std::unique_ptr<rhi::Shader> pixelShader;
	std::unique_ptr<rhi::Shader> pixelShaderAlphaTest;

	// Selective glow (Render/PostEffects.h): the variants that write a second target,
	// [alpha test]. Emit: additive draws; block: alpha-blended draws.
	std::unique_ptr<rhi::Shader> pixelShaderGlowEmit[2];
	std::unique_ptr<rhi::Shader> pixelShaderGlowBlock[2];
	std::unique_ptr<rhi::Shader> pixelShaderGlowPremultiplied[2]; ///< ONE / INV_SRC_ALPHA (particle atlas)
	std::unique_ptr<rhi::Shader> pixelShaderGlowEmissiveMap[2];   ///< SRC_ALPHA / ONE with lighting (building night pass)

	// Dynamic lights per pixel (PixelLights.hlsli, vault Plan/Licht-pro-Pixel.md): the lit vertex
	// part, which hands the pixel its normal and material colours, and the lit pixel variants
	// [alpha test] of the draws with lighting: plain, and the two glow variants lit draws take.
	std::unique_ptr<rhi::Shader> vertexShaderLit;
	std::unique_ptr<rhi::Shader> pixelShaderLit[2];
	/// Relief and gloss of opaque models (SURFACE_DETAIL), with the lit vertex part [alpha test].
	std::unique_ptr<rhi::Shader> pixelShaderDetail[2];
	/// The same with lit panes, writes the glow target too (GLOW_WINDOWS) [alpha test].
	std::unique_ptr<rhi::Shader> pixelShaderWindows[2];
	/// Night passes of buildings and lamps that shine more (NIGHT_LAMPS) [lit][alpha test].
	std::unique_ptr<rhi::Shader> pixelShaderNightLamps[2][2];
	std::unique_ptr<rhi::Shader> pixelShaderGlowBlockLit[2];
	std::unique_ptr<rhi::Shader> pixelShaderGlowEmissiveMapLit[2];

	const rhi::Shader* pixelShaderFor(uint32_t shaderBits) const
	{
		return (shaderBits & w3d::MASK_ALPHATEST) ? pixelShaderAlphaTest.get() : pixelShader.get();
	}
};

bool createW3DMaterialShaders(rhi::Device& device, W3DMaterialShaders& out);

/// Register slots of W3DMaterial.hlsl.
/// Soft particles (W3DMaterial.hlsl, b3): the billboard particles fade where they meet the
/// scene. All zero = off. mode: 1 fades the alpha, 2 the colour, 3 both.
struct SoftParticleConstants
{
	float mode;
	float inverseDistance;  ///< 1 / the depth over which a particle fades, world units
	float multisampled;     ///< 1: the depth copy is multisampled (t5), 0: t4
	float pad;
	float projection[4];    ///< P22, P32, P23, P33 of the row-vector projection
	float depthRange[4];    ///< the viewport's min z and its range
};

/// Damage marks (W3DMaterial.hlsl, b4, Plan/Grafik-Gesamtplan D1): soot and cracks where a
/// building was hit. All zero = none.
struct DamageMarkConstants
{
	float info[4];           ///< number of marks, 0, 0, 0
	float viewToWorld[3][4]; ///< rows: camera space offsets to world space offsets
	float marks[16][4];      ///< centre in camera space, radius
	float params[16][4];     ///< strength 0..1, seed 0..1, 0, 0
};

/// Skins (W3DVertex.hlsli, b8): the bones of the figure being drawn. All zero = no skin.
constexpr uint32_t MaxSkinBones = 256;
struct SkinConstants
{
	float info[4];                    ///< 1 = the draw is a skin, 0, 0, 0
	float bones[MaxSkinBones * 3][4]; ///< the rows of each bone's matrix, to world space
};

namespace skinslot
{
constexpr uint32_t Constants = 8; ///< b8, vertex shader
} // namespace skinslot

namespace damageslot
{
constexpr uint32_t Constants = 4; ///< b4, pixel shader
} // namespace damageslot

namespace softslot
{
constexpr uint32_t Constants = 3; ///< b3, pixel shader
constexpr uint32_t Depth = 4;     ///< t4: the depth copy, t5 when multisampled
} // namespace softslot

namespace w3dslot
{
constexpr uint32_t VertexConstants = 0; ///< b0, vertex shader
constexpr uint32_t PixelConstants = 1;  ///< b1, pixel shader
constexpr uint32_t Texture0 = 0;        ///< t0 / s0: stage 0 (base or bump du/dv)
constexpr uint32_t Texture1 = 1;        ///< t1 / s1: stage 1 (detail)
} // namespace w3dslot

} // namespace render
