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

// AmbientOcclusion.h
// Ambient occlusion from the depth buffer (Grafik C3, vault Plan/Grafik-Gesamtplan.md): corners,
// the ground under vehicles and the foot of buildings see less of the sky and get darker.
//
// After the opaque objects, before water, glass and particles: the depth buffer as distances from
// the camera (half or full size), for each pixel how far the surroundings rise above its surface
// in a few directions (the horizons, Shaders/AmbientOcclusion.hlsl), smoothed without crossing
// edges, multiplied into the picture. Only the picture; nothing drawn when off.

#pragma once

#include "RHI/RHI.h"

#include <cstdint>
#include <map>
#include <memory>
#include <string>

namespace render
{

/// Constants of all passes (cbuffer OcclusionConstants of Shaders/AmbientOcclusion.hlsl).
struct OcclusionConstants
{
	float pixelToView[4]; ///< pixel centre x, y of the render target to view x / z, y / z: scale x, y, offset x, y
	float depthInfo[4];   ///< distance = x / (depth * z + w + y)
	float viewInfo[4];    ///< the 3D view: x, y, width, height in pixels
	float radiusInfo[4];  ///< radius in world units, pixels (full size) of one unit at distance 1, most pixels (full size), strength
	float passInfo[4];    ///< full pixels per occlusion pixel (1, 2), directions, steps to each side, exponent
	float blurInfo[4];    ///< blur direction x, y; unused
};
static_assert(sizeof(OcclusionConstants) == 96, "OcclusionConstants must match the cbuffer");

/// Where the picture may be darkened: the stencil test of the shadows (no unit behind a building).
struct OcclusionState
{
	rhi::CompareFunc stencilFunc = rhi::CompareFunc::Always;
	uint8_t stencilRef = 0;
	uint8_t stencilReadMask = 0xff;
	rhi::ColorWrite colourWrite = rhi::ColorWrite::All;
	bool multisampled = false; ///< the target and the depth copy are multisampled
	bool debug = false;        ///< diagnosis: the occlusion alone instead of the picture
};

class AmbientOcclusion
{
public:
	static std::unique_ptr<AmbientOcclusion> create(rhi::Device& device, std::string* error = nullptr);

	/// The occlusion of the 3D view (constants; blurInfo is set here) from a copy of the depth
	/// buffer (D24S8, readable, width x height). Changes the render targets, pipeline, viewport,
	/// the pixel shader's constant buffer 7 and textures 7 to 10. False if a texture could not be made.
	bool compute(rhi::Device& device, const rhi::Texture& depth, uint32_t width, uint32_t height, const OcclusionConstants& constants);
	/// Multiplies the last computed occlusion into the bound target. Changes the pipeline, viewport,
	/// stencil reference, constant buffer 7 and textures 7 to 10 (unbound at the end).
	void apply(rhi::Device& device, const rhi::Texture& depth, const OcclusionState& state);

private:
	AmbientOcclusion() = default;

	const rhi::Pipeline* applyPipeline(rhi::Device& device, const OcclusionState& state);
	void setConstants(rhi::CommandContext& context, const OcclusionConstants& constants);

	std::unique_ptr<rhi::Shader> m_screenShader;
	std::unique_ptr<rhi::Shader> m_distanceShader;
	std::unique_ptr<rhi::Shader> m_distanceShaderMS;
	std::unique_ptr<rhi::Shader> m_occlusionShader;
	std::unique_ptr<rhi::Shader> m_blurShader;
	std::unique_ptr<rhi::Shader> m_applyShader;
	std::unique_ptr<rhi::Shader> m_applyShaderMS;
	std::unique_ptr<rhi::Pipeline> m_distance;
	std::unique_ptr<rhi::Pipeline> m_distanceMS;
	std::unique_ptr<rhi::Pipeline> m_occlusion;
	std::unique_ptr<rhi::Pipeline> m_blur;
	std::map<uint32_t, std::unique_ptr<rhi::Pipeline>> m_apply;
	std::unique_ptr<rhi::Buffer> m_constants;
	std::unique_ptr<rhi::Texture> m_distances;    // R32F: distance from the camera
	std::unique_ptr<rhi::Texture> m_occlusions[2]; // R8: 1 = open; [0] holds the result
	OcclusionConstants m_last = {};
};

} // namespace render
