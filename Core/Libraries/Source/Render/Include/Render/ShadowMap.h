/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2026 TheSuperHackers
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

// ShadowMap.h
// Soft shadows from a shadow map of the sun (Grafik C2, vault Plan/Schattenkarten.md).
//
// The meshes that cast the volume shadows are drawn into the depth of square maps, seen from the
// sun (orthographic), one map (layer) for each sun direction the casters take. Then, over the 3D
// view where the volume shadows' rectangle darkens the picture, each pixel's world position comes
// from a copy of the depth buffer and is looked up in every map with a soft filter; the strongest
// shadow counts (Shaders/ShadowMap.hlsl). The shadow colour is multiplied into the picture by the
// blending the caller gives (the rectangle's), 1 where there is no shadow.

#pragma once

#include "RHI/RHI.h"

#include <cstdint>
#include <map>
#include <memory>
#include <string>

namespace render
{

constexpr int MaxShadowLayers = 4; ///< MAX_LAYERS of Shaders/ShadowMap.hlsl

/// Constants of the resolve (cbuffer ShadowConstants of Shaders/ShadowMap.hlsl). Matrices map
/// column vectors (out = m * v), m[row][column].
struct ShadowResolveConstants
{
	float screenToWorld[4][4];                 ///< render target pixel x, y, depth buffer value, 1 -> world (homogeneous)
	float worldToMap[MaxShadowLayers][4][4];   ///< world -> map u, v (0..1), depth (0 at the sun .. 1)
	float layerInfo[MaxShadowLayers][4];       ///< filter radius in map units, depth bias, normal offset in world units, unused
	float shadowColour[4];                     ///< red, green, blue, alpha multiplied in where the shadow is full
	float cameraPos[4];                        ///< world position of the camera; the number of maps
	float viewInfo[4];                         ///< the view: x, y, width, height in pixels
};
static_assert(sizeof(ShadowResolveConstants) == 432, "ShadowResolveConstants must match the cbuffer");

/// Where the resolve may darken: the stencil test of the volume shadows (only pixels that are
/// no unit behind a building), and the blending of their rectangle.
struct ShadowResolveState
{
	rhi::CompareFunc stencilFunc = rhi::CompareFunc::Always;
	uint8_t stencilRef = 0;
	uint8_t stencilReadMask = 0xff;
	rhi::BlendState blend;
	bool multisampled = false; ///< the target and the depth copy are multisampled
};

class ShadowMap
{
public:
	static std::unique_ptr<ShadowMap> create(rhi::Device& device, std::string* error = nullptr);

	/// Makes map `layer` (size x size) if needed, binds it as the only target and clears it.
	/// The caller binds its own targets again afterwards. False if it could not be made.
	bool beginCasters(rhi::Device& device, uint32_t size, int layer);
	/// One caster: positions (3 floats each) and 16-bit indices of a triangle list; objectToMap
	/// maps a position to the map (x, y in -1..1, z the depth). Changes the pipeline, the
	/// vertex and index buffers and the vertex shader's constant buffer 7.
	void drawCaster(rhi::CommandContext& context, const rhi::Buffer& vertices, const rhi::Buffer& indices,
		uint32_t indexCount, const float objectToMap[4][4]);

	/// Darkens the bound target where the first `layers` maps shadow it. receiverDepth: a copy of
	/// the depth buffer (D24S8, readable; multisampled when state.multisampled). viewport: the 3D
	/// view. Changes the pipeline, the viewport, the stencil reference, the pixel shader's constant
	/// buffer 7, textures 7 to 12 and sampler 7 (the textures are unbound at the end).
	void resolve(rhi::Device& device, const rhi::Texture& receiverDepth, int layers, const ShadowResolveConstants& constants,
		const rhi::Viewport& viewport, const ShadowResolveState& state);

private:
	ShadowMap() = default;

	const rhi::Pipeline* resolvePipeline(rhi::Device& device, const ShadowResolveState& state);

	std::unique_ptr<rhi::Shader> m_casterShader;
	std::unique_ptr<rhi::Shader> m_screenShader;
	std::unique_ptr<rhi::Shader> m_resolveShader;
	std::unique_ptr<rhi::Shader> m_resolveShaderMS;
	std::unique_ptr<rhi::Pipeline> m_caster;
	std::map<uint64_t, std::unique_ptr<rhi::Pipeline>> m_resolve;
	std::unique_ptr<rhi::Sampler> m_compare;
	std::unique_ptr<rhi::Buffer> m_casterConstants;
	std::unique_ptr<rhi::Buffer> m_resolveConstants;
	std::unique_ptr<rhi::Texture> m_maps[MaxShadowLayers];
	uint32_t m_sizes[MaxShadowLayers] = {};
};

} // namespace render
