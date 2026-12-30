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

// PostEffects.h
// Post effects on the finished picture of the 3D world (Etappe 3b of the vault's road map):
// drawn after the world and before the user interface, so they never touch the interface.
// With every effect off nothing is drawn and the picture stays as it was, bit for bit.
//
// Bloom: what the renderer collected as glowing (the additive draws: explosions, muzzle
// flashes, lasers, sparks; smoke over them covers them) is taken in linear light, blurred
// over a chain of textures each half the size of the one before, and added to the picture
// in linear light (Shaders/PostEffects.hlsl). White snow or a white wall do not glow.

#pragma once

#include "RHI/RHI.h"

#include <cstdint>
#include <memory>
#include <string>
#include <vector>

namespace render
{

struct PostEffectSettings
{
	bool bloom = false;
	float bloomStrength = 1.0f;  ///< share of the glow added to the picture
	float bloomThreshold = 0.05f; ///< brightness of the collected glow (linear) where it starts
	float bloomKnee = 0.05f;      ///< softness of the start, in brightness
	/// The added glow eases towards this brightness (linear), so that a large area of overlapping
	/// additive draws (superweapons) does not burn the picture white; 0 = no limit.
	float bloomLimit = 0.0f;
	/// A pixel of what glows counts at most this much (picture encoding, 1 = one white additive draw),
	/// however many draws overlap there; 0 = no limit.
	float bloomSourceLimit = 0.0f;
	bool debugGlow = false;       ///< diagnosis: show what glows (unblurred) instead of the picture
	/// Shockwaves, drawn in the composite: screen x, y, radius and strength in pixels.
	static constexpr int MaxShockwaves = 8;
	int shockwaveCount = 0;
	float shockwaves[MaxShockwaves][4] = {};
	/// Heat shimmer above what glows, drawn in the composite: strength in pixels of the
	/// picture (0 = off), and the time in seconds that moves it.
	float heatShimmer = 0.0f;
	float time = 0.0f;
	/// Lens flares, drawn in the composite: where a very bright light is (the particle cannon's
	/// beam on the ground), long thin bluish streaks across the picture, a halo and faint ghosts.
	/// Each: screen x, y in pixels, strength (0..1) and the size of the light in pixels.
	static constexpr int MaxLensFlares = 4;
	int lensFlareCount = 0;
	float lensFlares[MaxLensFlares][4] = {};
	float lensFlareColors[MaxLensFlares][4] = {}; ///< the light's colour: red, green, blue (0..1), unused

	/// Sharpness of the picture and colour grading, drawn in the composite, also without the
	/// glow: 0..1, 0 = off.
	float sharpness = 0.0f;
	float grading = 0.0f;

	bool glowActive() const { return bloom && bloomStrength > 0.0f; }
	bool anyActive() const { return glowActive() || sharpness > 0.0f || grading > 0.0f; }
};

class PostEffects
{
public:
	static std::unique_ptr<PostEffects> create(rhi::Device& device, std::string* error = nullptr);

	/// Draws the active effects. picture: a copy of the finished picture (B8G8R8A8, width x
	/// height, not multisampled), read only. glow: what glows (RGBA16F, the picture's
	/// encoding, may go above 1; same size, not multisampled; may be nullptr without the glow). target: where the result is
	/// written (all of it; may be multisampled; nullptr = the swap chain's back buffer), of
	/// the same size.
	/// Changes the render targets, pipeline, viewport, constant buffer 0 and the pixel
	/// shader's textures 0 and 1 and sampler 0; the caller binds its own again. False if a
	/// texture could not be made (nothing written then).
	bool apply(rhi::Device& device, const rhi::Texture& picture, const rhi::Texture* glow, rhi::Texture* target,
		uint32_t width, uint32_t height, const PostEffectSettings& settings);

private:
	PostEffects() = default;

	bool makeGlowChain(rhi::Device& device, uint32_t width, uint32_t height);
	void setConstants(rhi::CommandContext& context, uint32_t sourceWidth, uint32_t sourceHeight,
		float upsampleRadius, const PostEffectSettings& settings, uint32_t pictureWidth = 0, uint32_t pictureHeight = 0);
	void pass(rhi::CommandContext& context, const rhi::Pipeline* pipeline, rhi::Texture* target,
		uint32_t width, uint32_t height, const rhi::Texture* source, const rhi::Texture* second);

	std::unique_ptr<rhi::Shader> m_vertexShader;
	std::unique_ptr<rhi::Shader> m_prefilterShader;
	std::unique_ptr<rhi::Shader> m_downsampleShader;
	std::unique_ptr<rhi::Shader> m_upsampleShader;
	std::unique_ptr<rhi::Shader> m_compositeShader;
	std::unique_ptr<rhi::Pipeline> m_prefilter;
	std::unique_ptr<rhi::Pipeline> m_downsample;
	std::unique_ptr<rhi::Pipeline> m_upsample;
	std::unique_ptr<rhi::Pipeline> m_composite;
	std::unique_ptr<rhi::Sampler> m_linearClamp;
	std::unique_ptr<rhi::Buffer> m_constants;

	// The glow chain: level 0 is half the picture's size, each next level half the one
	// before, down to a few texels.
	std::vector<std::unique_ptr<rhi::Texture>> m_glow;
	uint32_t m_glowWidth = 0;  // the picture size the chain was made for
	uint32_t m_glowHeight = 0;
};

} // namespace render
