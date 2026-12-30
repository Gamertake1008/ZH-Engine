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

// W3DEffects.h
// The effect shaders of the Direct3D 11 renderer: the things the game draws with a shader of
// their own instead of a W3D material (WW3D2/rendereffect.h describes each effect and what
// it computes). Each effect is one hand written HLSL file; its constants are here.
//
// Effects drawn over the W3D material and shader the caller set (terrain, roads ...) take their
// vertex part from the material shader (Shaders/W3DVertex.hlsli: lighting, texture mappers,
// fog) and its constant buffers b0 and b1 (W3DVertexConstants, W3DPixelConstants, filled by
// w3dMaterialConstants); their own constants are in b2.
//
// Matrices use the row-vector layout of the whole renderer: v' = v * M, m[row][column].

#pragma once

#include "RHI/RHI.h"

#include <cstdint>
#include <memory>

namespace render
{

//-----------------------------------------------------------------------------
// Projected layers (Shaders/Layers.hlsli): terrain (Terrain.hlsl) and roads (Road.hlsl)
//-----------------------------------------------------------------------------

// A texture laid over the world from above (WW3D2 RenderProjectedLayer) has a layer matrix
// in the effect's constants: the camera-space position of the vertex (x, y, z, 1) times it
// gives u and v. The renderer builds it as Direct3D 8 built the stage's texture matrix
// (inverse view, then the layer's origin, scale and offset), so the coordinates have the
// same bits.

/// register b2. Layer 0 is the clouds or (alone) the light map, layer 1 the light map.
struct ProjectedLayerConstants
{
	float layer[2][4][4];       // layer matrices
	int32_t layerTrilinear[4];  // layer 0, layer 1: MIPFILTER LINEAR on their stage (sampleStage)
	// Ground detail (Terrain.hlsl, Etappe 3b): y the strength of the large-scale variation,
	// w its frequency (1 / world units); x and z unused. y zero = off.
	float groundDetail[4];
};
static_assert(sizeof(ProjectedLayerConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

constexpr uint32_t MaxProjectedLayers = 2;

//-----------------------------------------------------------------------------
// Dynamic lights per pixel (Shaders/PixelLights.hlsli, Grafik C1): terrain and roads
//-----------------------------------------------------------------------------

constexpr uint32_t MaxPixelLights = 64;

/// register b5: the point lights of the frame in world space.
struct PixelLightConstants
{
	float info[4];                        ///< x count; y, z: map index = world xy * y + z; w unused
	float normalSize[4];                  ///< the normal map's width and height in texels
	float position[MaxPixelLights][4];    ///< world xyz, w the outer radius
	float diffuse[MaxPixelLights][4];     ///< rgb diffuse, w the inner radius
	float ambient[MaxPixelLights][4];     ///< rgb ambient, w 1 with far attenuation (LightClass::FAR_ATTENUATION)
};
static_assert(sizeof(PixelLightConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

/// register b6 of the lit material draws (W3DMaterial.hlsl PIXEL_LIGHTS): camera space to world
/// space with the view of the draw, as three rows (world = row . (camera xyz, 1)).
struct PixelLightViewConstants
{
	float viewToWorld[3][4];
	float pad[4];
};
static_assert(sizeof(PixelLightViewConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

namespace lightslot
{
constexpr uint32_t Constants = 5; ///< b5, pixel shader
constexpr uint32_t Normals = 6;   ///< t6: the terrain's normals, one texel per height sample
constexpr uint32_t View = 6;      ///< b6: PixelLightViewConstants (the lit material draws)
} // namespace lightslot

//-----------------------------------------------------------------------------
// Pretransformed vertices (Shaders/Screen.hlsl)
//-----------------------------------------------------------------------------

/// register b2: the device viewport in Direct3D 8 terms (x, y, width, height in pixels).
struct ScreenConstants
{
	float viewport[4];
};
static_assert(sizeof(ScreenConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

/// register b2 of Shaders/Monochrome.hlsl: c0 - c2 of monochrome.nvp.
struct MonochromeConstants
{
	float weights[4];
	float tint[4];
	float fade[4];
};
static_assert(sizeof(MonochromeConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

/// register b2 of Shaders/PointSprite.hlsl: the viewport, POINTSIZE, POINTSIZE_MIN,
/// POINTSIZE_MAX, POINTSCALEENABLE and POINTSCALE_A, _B, _C.
struct PointSpriteConstants
{
	float viewport[4];
	float pointSize[4];  // size, min, max, scaling on
	float pointScale[4]; // A, B, C
};
static_assert(sizeof(PointSpriteConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

//-----------------------------------------------------------------------------
// Trees (Shaders/Trees.hlsl): the vertex part of Trees.vso
//-----------------------------------------------------------------------------

constexpr uint32_t TreeSwayTypes = 10; ///< WW3D2 RenderTrees_MaxSwayTypes

/// register b2, the vertex shader constants of Trees.vso in its order (c4 - c18, c32, c33).
struct TreeConstants
{
	float transform[4][4];                 ///< c4 - c7: world-view-projection, one row per register
	float sway[TreeSwayTypes + 1][4];      ///< c8: no sway, c9 ..: the sway types
	float shroudOffset[4];                 ///< c32
	float shroudScale[4];                  ///< c33
};
static_assert(sizeof(TreeConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

//-----------------------------------------------------------------------------
// Shaders
//-----------------------------------------------------------------------------

/// Pixel shader variants: [layers in use][1 with the alpha test of the applied shader].
/// Terrain and roads: [..][..][1 with the dynamic lights per pixel].
struct W3DEffectShaders
{
	std::unique_ptr<rhi::Shader> layerVertexShader; ///< terrain and roads
	std::unique_ptr<rhi::Shader> terrainPixelShader[MaxProjectedLayers + 1][2][2];
	std::unique_ptr<rhi::Shader> roadPixelShader[MaxProjectedLayers + 1][2][2];
	/// Flat terrain (Shaders/FlatTerrain.hlsl, with layerVertexShader): [layers 0..3][alpha test].
	std::unique_ptr<rhi::Shader> flatTerrainPixelShader[4][2];
	/// Scorch marks (Shaders/Scorch.hlsl): texture.rgb * vertex.rgb, texture.a.
	std::unique_ptr<rhi::Shader> scorchVertexShader;
	std::unique_ptr<rhi::Shader> scorchPixelShader[2];
	/// Smudges (Shaders/Smudge.hlsl, with the scorch marks' vertex shader): texture.rgb * vertex.rgb, vertex.a.
	std::unique_ptr<rhi::Shader> smudgePixelShader[2];
	/// The same for pretransformed quads (Smudge.hlsl with SCREEN, with Screen.hlsl): the zoom blur filter.
	std::unique_ptr<rhi::Shader> smudgeScreenPixelShader[2];
	/// The effects of energy, in the order of Renderer::EnergyEffect: Shaders/Shield.hlsl, Rail.hlsl, Dome.hlsl,
	/// Ground.hlsl, Lightning.hlsl. The pixel shaders: [1 with the glow target].
	static constexpr const int ENERGY_EFFECTS = 5;
	std::unique_ptr<rhi::Shader> energyVertexShader[ENERGY_EFFECTS];
	std::unique_ptr<rhi::Shader> energyPixelShader[ENERGY_EFFECTS][2];
	/// The black and white filter (Shaders/Monochrome.hlsl, with Screen.hlsl), MonochromeConstants in b2.
	std::unique_ptr<rhi::Shader> monochromePixelShader;
	/// Grayscale 2D (Shaders/Grayscale.hlsl, with the scorch marks' vertex shader).
	std::unique_ptr<rhi::Shader> grayscalePixelShader;
	/// The vertex part for pretransformed vertices (Shaders/Screen.hlsl), ScreenConstants in b2,
	/// with the material shader's pixel part.
	std::unique_ptr<rhi::Shader> screenVertexShader;
	/// Trees (Shaders/Trees.hlsl): the vertex part, drawn with the material's pixel shader that
	/// writes the depth itself (W3DMaterial.hlsl with DEPTH_OUT, [alpha test]): so the pixels of
	/// equal depth pass in the order of the triangles on every card.
	std::unique_ptr<rhi::Shader> treeVertexShader;
	std::unique_ptr<rhi::Shader> treePixelShader[2];
	/// Point sprites as squares (Shaders/PointSprite.hlsl), PointSpriteConstants in b2, with the
	/// material shader's pixel part. One instance per point, four vertices per instance.
	std::unique_ptr<rhi::Shader> pointSpriteVertexShader;
	/// Water (Shaders/Water.hlsl): [0] rivers, [1] areas; pixel shaders [kind][alpha test].
	/// The projected layers (noise, the shroud of an area) in ProjectedLayerConstants, b2.
	std::unique_ptr<rhi::Shader> waterVertexShader[2];
	std::unique_ptr<rhi::Shader> waterPixelShader[2][2];
	/// The water of Grafik C4 (WATER_SURFACE), [kind]: WaterSurfaceConstants in b10, the depth without
	/// water in t7 (t8 multisampled), the picture without water in t9 with a clamping sampler s4.
	std::unique_ptr<rhi::Shader> waterSurfaceVertexShader[2];
	std::unique_ptr<rhi::Shader> waterSurfacePixelShader[2];
};

/// Water.hlsl, cbuffer WaterSurface.
struct WaterSurfaceConstants
{
	float pixelToView[4];
	float depthInfo[4];
	float viewInfo[4];
	float viewToWorld[3][4];
	float sun[4];
	float surfaceInfo[4];
};

bool createW3DEffectShaders(rhi::Device& device, W3DEffectShaders& out);

/// Register slots of the effect shaders.
namespace effectslot
{
constexpr uint32_t EffectConstants = 2; ///< b2, vertex and pixel shader
} // namespace effectslot

} // namespace render
