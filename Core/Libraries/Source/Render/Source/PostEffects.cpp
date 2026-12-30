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

// PostEffects.cpp

#include "Render/PostEffects.h"

#include <cstring>

// fxc output declares the bytecode as `const BYTE[]`.
using BYTE = unsigned char;
#include "g_PostEffects_VS.h"
#include "g_PostEffects_Prefilter_PS.h"
#include "g_PostEffects_Downsample_PS.h"
#include "g_PostEffects_Upsample_PS.h"
#include "g_PostEffects_Composite_PS.h"

namespace render
{

namespace
{

// The constants of Shaders/PostEffects.hlsl (cbuffer PostConstants).
struct PostConstants
{
	float sourceTexel[2];
	float threshold;
	float knee;
	float strength;
	float upsampleRadius;
	float time;          // composite: seconds, for the heat shimmer
	float heatShimmer;   // composite: heat shimmer strength in pixels, 0 = off
	float waveInfo[4];   // count, 1 / picture width, 1 / picture height, glow limit
	float waves[PostEffectSettings::MaxShockwaves][4];
	float glowInfo[4];   // most a pixel of what glows counts, 0 = no limit; lens flare count; unused
	float flares[PostEffectSettings::MaxLensFlares][4];
	float flareColors[PostEffectSettings::MaxLensFlares][4];
	float finishInfo[4]; // sharpness, colour grading, 1 / picture width, 1 / picture height
};
static_assert(sizeof(PostConstants) == 80 + 16 * PostEffectSettings::MaxShockwaves + 32 * PostEffectSettings::MaxLensFlares,
	"PostConstants must match the cbuffer");

// The smallest glow level is at least this many texels on its shorter side.
constexpr uint32_t MinGlowSize = 4;
// At most this many levels: the glow of the last one spreads over about 1/8 of the picture.
constexpr size_t MaxGlowLevels = 7;

} // namespace

std::unique_ptr<PostEffects> PostEffects::create(rhi::Device& device, std::string* error)
{
	std::unique_ptr<PostEffects> out(new PostEffects());
	out->m_vertexShader = device.createShader({ rhi::ShaderStage::Vertex, { g_PostEffects_VS, sizeof(g_PostEffects_VS) }, "PostEffects_VS" });
	out->m_prefilterShader = device.createShader({ rhi::ShaderStage::Pixel, { g_PostEffects_Prefilter_PS, sizeof(g_PostEffects_Prefilter_PS) }, "PostEffects_Prefilter_PS" });
	out->m_downsampleShader = device.createShader({ rhi::ShaderStage::Pixel, { g_PostEffects_Downsample_PS, sizeof(g_PostEffects_Downsample_PS) }, "PostEffects_Downsample_PS" });
	out->m_upsampleShader = device.createShader({ rhi::ShaderStage::Pixel, { g_PostEffects_Upsample_PS, sizeof(g_PostEffects_Upsample_PS) }, "PostEffects_Upsample_PS" });
	out->m_compositeShader = device.createShader({ rhi::ShaderStage::Pixel, { g_PostEffects_Composite_PS, sizeof(g_PostEffects_Composite_PS) }, "PostEffects_Composite_PS" });
	if (!out->m_vertexShader || !out->m_prefilterShader || !out->m_downsampleShader || !out->m_upsampleShader || !out->m_compositeShader)
	{
		if (error) *error = device.lastError();
		return nullptr;
	}

	rhi::PipelineDesc desc;
	desc.vertexShader = out->m_vertexShader.get();
	desc.depthStencil.depthTest = false;
	desc.depthStencil.depthWrite = false;
	desc.raster.cull = rhi::CullMode::None;

	desc.pixelShader = out->m_prefilterShader.get();
	desc.debugName = "PostEffects_Prefilter";
	out->m_prefilter = device.createPipeline(desc);

	desc.pixelShader = out->m_downsampleShader.get();
	desc.debugName = "PostEffects_Downsample";
	out->m_downsample = device.createPipeline(desc);

	desc.pixelShader = out->m_compositeShader.get();
	desc.debugName = "PostEffects_Composite";
	out->m_composite = device.createPipeline(desc);

	// Up: added onto the larger level.
	desc.pixelShader = out->m_upsampleShader.get();
	desc.blend.enable = true;
	desc.blend.srcColor = rhi::BlendFactor::One;
	desc.blend.dstColor = rhi::BlendFactor::One;
	desc.blend.srcAlpha = rhi::BlendFactor::One;
	desc.blend.dstAlpha = rhi::BlendFactor::One;
	desc.debugName = "PostEffects_Upsample";
	out->m_upsample = device.createPipeline(desc);

	if (!out->m_prefilter || !out->m_downsample || !out->m_composite || !out->m_upsample)
	{
		if (error) *error = device.lastError();
		return nullptr;
	}

	rhi::SamplerDesc sampler;
	sampler.filter = rhi::Filter::Linear;
	sampler.mipFilter = rhi::MipFilter::None;
	sampler.addressU = rhi::AddressMode::Clamp;
	sampler.addressV = rhi::AddressMode::Clamp;
	sampler.addressW = rhi::AddressMode::Clamp;
	out->m_linearClamp = device.createSampler(sampler);
	out->m_constants = device.createBuffer({ sizeof(PostConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "PostEffects" });
	if (!out->m_linearClamp || !out->m_constants)
	{
		if (error) *error = device.lastError();
		return nullptr;
	}
	return out;
}

bool PostEffects::makeGlowChain(rhi::Device& device, uint32_t width, uint32_t height)
{
	if (m_glowWidth == width && m_glowHeight == height && !m_glow.empty())
	{
		return true;
	}
	m_glow.clear();
	m_glowWidth = 0;
	m_glowHeight = 0;
	uint32_t w = (width + 1) / 2;
	uint32_t h = (height + 1) / 2;
	while (m_glow.size() < MaxGlowLevels && w >= MinGlowSize && h >= MinGlowSize)
	{
		rhi::TextureDesc desc;
		desc.width = w;
		desc.height = h;
		desc.format = rhi::Format::R16G16B16A16_Float; // linear light, above 1 where bright parts add up
		desc.bind = rhi::BindFlags::RenderTarget | rhi::BindFlags::ShaderResource;
		desc.debugName = "PostEffects_Glow";
		std::unique_ptr<rhi::Texture> level = device.createTexture(desc);
		if (!level)
		{
			m_glow.clear();
			return false;
		}
		m_glow.push_back(std::move(level));
		w = (w + 1) / 2;
		h = (h + 1) / 2;
	}
	if (m_glow.empty())
	{
		return false;
	}
	m_glowWidth = width;
	m_glowHeight = height;
	return true;
}

void PostEffects::setConstants(rhi::CommandContext& context, uint32_t sourceWidth, uint32_t sourceHeight,
	float upsampleRadius, const PostEffectSettings& settings, uint32_t pictureWidth, uint32_t pictureHeight)
{
	PostConstants c = {};
	c.sourceTexel[0] = 1.0f / float(sourceWidth);
	c.sourceTexel[1] = 1.0f / float(sourceHeight);
	c.threshold = settings.bloomThreshold;
	c.knee = settings.bloomKnee;
	c.strength = settings.bloomStrength;
	c.upsampleRadius = upsampleRadius;
	c.waveInfo[3] = settings.bloomLimit;
	c.glowInfo[0] = settings.bloomSourceLimit;
	// The shockwaves: only for the composite (pictureWidth given).
	if (pictureWidth != 0 && pictureHeight != 0)
	{
		c.waveInfo[0] = float(settings.shockwaveCount);
		c.waveInfo[1] = 1.0f / float(pictureWidth);
		c.waveInfo[2] = 1.0f / float(pictureHeight);
		c.time = settings.time;
		c.heatShimmer = settings.heatShimmer;
		c.finishInfo[0] = settings.sharpness;
		c.finishInfo[1] = settings.grading;
		c.finishInfo[2] = c.waveInfo[1];
		c.finishInfo[3] = c.waveInfo[2];
		for (int i = 0; i < settings.shockwaveCount && i < PostEffectSettings::MaxShockwaves; ++i)
		{
			std::memcpy(c.waves[i], settings.shockwaves[i], sizeof(c.waves[i]));
		}
		for (int i = 0; i < settings.lensFlareCount && i < PostEffectSettings::MaxLensFlares; ++i)
		{
			std::memcpy(c.flares[i], settings.lensFlares[i], sizeof(c.flares[i]));
			std::memcpy(c.flareColors[i], settings.lensFlareColors[i], sizeof(c.flareColors[i]));
			c.glowInfo[1] = float(i + 1);
		}
	}
	std::memcpy(context.map(m_constants.get(), rhi::MapMode::WriteDiscard), &c, sizeof(c));
	context.unmap(m_constants.get());
}

void PostEffects::pass(rhi::CommandContext& context, const rhi::Pipeline* pipeline, rhi::Texture* target,
	uint32_t width, uint32_t height, const rhi::Texture* source, const rhi::Texture* second)
{
	// A texture is never read and written in one pass: unbind the inputs before the target.
	context.setTexture(rhi::ShaderStage::Pixel, 0, nullptr);
	context.setTexture(rhi::ShaderStage::Pixel, 1, nullptr);
	context.setRenderTargets(target, nullptr);
	rhi::Viewport viewport;
	viewport.width = float(width);
	viewport.height = float(height);
	context.setViewport(viewport);
	context.setPipeline(pipeline);
	context.setConstantBuffer(rhi::ShaderStage::Pixel, 0, m_constants.get());
	context.setSampler(rhi::ShaderStage::Pixel, 0, m_linearClamp.get());
	context.setTexture(rhi::ShaderStage::Pixel, 0, source);
	context.setTexture(rhi::ShaderStage::Pixel, 1, second);
	context.draw(3, 0);
}

bool PostEffects::apply(rhi::Device& device, const rhi::Texture& picture, const rhi::Texture* glow, rhi::Texture* target,
	uint32_t width, uint32_t height, const PostEffectSettings& settings)
{
	if (!settings.anyActive())
	{
		return true;
	}
	// Without the glow only the finish (sharpness, colours) is drawn: no shockwaves, shimmer or
	// flares, which belong to the glow.
	if (!settings.glowActive() || !glow)
	{
		PostEffectSettings finish = settings;
		finish.bloomStrength = 0.0f;
		finish.shockwaveCount = 0;
		finish.heatShimmer = 0.0f;
		finish.lensFlareCount = 0;
		rhi::CommandContext& context = device.context();
		setConstants(context, width, height, 1.0f, finish, width, height);
		pass(context, m_composite.get(), target, width, height, &picture, nullptr);
		context.setTexture(rhi::ShaderStage::Pixel, 0, nullptr);
		return true;
	}
	if (!makeGlowChain(device, width, height))
	{
		return false;
	}
	rhi::CommandContext& context = device.context();

	// Down: what glows into level 0, then each level into the next.
	const rhi::TextureDesc& first = m_glow[0]->desc();
	setConstants(context, width, height, 1.0f, settings);
	pass(context, m_prefilter.get(), m_glow[0].get(), first.width, first.height, glow, nullptr);
	for (size_t i = 1; i < m_glow.size(); ++i)
	{
		const rhi::TextureDesc& src = m_glow[i - 1]->desc();
		const rhi::TextureDesc& dst = m_glow[i]->desc();
		setConstants(context, src.width, src.height, 1.0f, settings);
		pass(context, m_downsample.get(), m_glow[i].get(), dst.width, dst.height, m_glow[i - 1].get(), nullptr);
	}

	// Up: each level, tent-filtered, added onto the next larger one; level 0 then holds the
	// sum of all of them.
	for (size_t i = m_glow.size() - 1; i > 0; --i)
	{
		const rhi::TextureDesc& src = m_glow[i]->desc();
		const rhi::TextureDesc& dst = m_glow[i - 1]->desc();
		setConstants(context, src.width, src.height, 1.0f, settings);
		pass(context, m_upsample.get(), m_glow[i - 1].get(), dst.width, dst.height, m_glow[i].get(), nullptr);
	}

	// The picture with the glow into the target. Diagnosis: what glows, unblurred, alone.
	if (settings.debugGlow)
	{
		PostEffectSettings none = settings;
		none.bloomStrength = 0.0f;
		setConstants(context, first.width, first.height, 1.0f, none);
		pass(context, m_composite.get(), target, width, height, glow, m_glow[0].get());
	}
	else
	{
		setConstants(context, first.width, first.height, 1.0f, settings, width, height);
		pass(context, m_composite.get(), target, width, height, &picture, m_glow[0].get());
	}

	context.setTexture(rhi::ShaderStage::Pixel, 0, nullptr);
	context.setTexture(rhi::ShaderStage::Pixel, 1, nullptr);
	return true;
}

} // namespace render
