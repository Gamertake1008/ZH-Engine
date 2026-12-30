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

// AmbientOcclusion.cpp

#include "Render/AmbientOcclusion.h"

#include <cmath>
#include <cstring>

// fxc output declares the bytecode as `const BYTE[]`.
using BYTE = unsigned char;
#include "g_AmbientOcclusion_Screen_VS.h"
#include "g_AmbientOcclusion_Distance_PS.h"
#include "g_AmbientOcclusion_DistanceMS_PS.h"
#include "g_AmbientOcclusion_Occlusion_PS.h"
#include "g_AmbientOcclusion_Blur_PS.h"
#include "g_AmbientOcclusion_Apply_PS.h"
#include "g_AmbientOcclusion_ApplyMS_PS.h"

namespace render
{

std::unique_ptr<AmbientOcclusion> AmbientOcclusion::create(rhi::Device& device, std::string* error)
{
	std::unique_ptr<AmbientOcclusion> out(new AmbientOcclusion());
	out->m_screenShader = device.createShader({ rhi::ShaderStage::Vertex, { g_AmbientOcclusion_Screen_VS, sizeof(g_AmbientOcclusion_Screen_VS) }, "AmbientOcclusion_Screen_VS" });
	out->m_distanceShader = device.createShader({ rhi::ShaderStage::Pixel, { g_AmbientOcclusion_Distance_PS, sizeof(g_AmbientOcclusion_Distance_PS) }, "AmbientOcclusion_Distance_PS" });
	out->m_distanceShaderMS = device.createShader({ rhi::ShaderStage::Pixel, { g_AmbientOcclusion_DistanceMS_PS, sizeof(g_AmbientOcclusion_DistanceMS_PS) }, "AmbientOcclusion_DistanceMS_PS" });
	out->m_occlusionShader = device.createShader({ rhi::ShaderStage::Pixel, { g_AmbientOcclusion_Occlusion_PS, sizeof(g_AmbientOcclusion_Occlusion_PS) }, "AmbientOcclusion_Occlusion_PS" });
	out->m_blurShader = device.createShader({ rhi::ShaderStage::Pixel, { g_AmbientOcclusion_Blur_PS, sizeof(g_AmbientOcclusion_Blur_PS) }, "AmbientOcclusion_Blur_PS" });
	out->m_applyShader = device.createShader({ rhi::ShaderStage::Pixel, { g_AmbientOcclusion_Apply_PS, sizeof(g_AmbientOcclusion_Apply_PS) }, "AmbientOcclusion_Apply_PS" });
	out->m_applyShaderMS = device.createShader({ rhi::ShaderStage::Pixel, { g_AmbientOcclusion_ApplyMS_PS, sizeof(g_AmbientOcclusion_ApplyMS_PS) }, "AmbientOcclusion_ApplyMS_PS" });
	if (!out->m_screenShader || !out->m_distanceShader || !out->m_distanceShaderMS || !out->m_occlusionShader || !out->m_blurShader
		|| !out->m_applyShader || !out->m_applyShaderMS)
	{
		if (error) *error = device.lastError();
		return nullptr;
	}

	rhi::PipelineDesc desc;
	desc.vertexShader = out->m_screenShader.get();
	desc.depthStencil.depthTest = false;
	desc.depthStencil.depthWrite = false;
	desc.raster.cull = rhi::CullMode::None;
	desc.pixelShader = out->m_distanceShader.get();
	desc.debugName = "AmbientOcclusion_Distance";
	out->m_distance = device.createPipeline(desc);
	desc.pixelShader = out->m_distanceShaderMS.get();
	desc.debugName = "AmbientOcclusion_DistanceMS";
	out->m_distanceMS = device.createPipeline(desc);
	desc.pixelShader = out->m_occlusionShader.get();
	desc.debugName = "AmbientOcclusion_Occlusion";
	out->m_occlusion = device.createPipeline(desc);
	desc.pixelShader = out->m_blurShader.get();
	desc.debugName = "AmbientOcclusion_Blur";
	out->m_blur = device.createPipeline(desc);
	out->m_constants = device.createBuffer({ sizeof(OcclusionConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "AmbientOcclusion" });
	if (!out->m_distance || !out->m_distanceMS || !out->m_occlusion || !out->m_blur || !out->m_constants)
	{
		if (error) *error = device.lastError();
		return nullptr;
	}
	return out;
}

void AmbientOcclusion::setConstants(rhi::CommandContext& context, const OcclusionConstants& constants)
{
	std::memcpy(context.map(m_constants.get(), rhi::MapMode::WriteDiscard), &constants, sizeof(constants));
	context.unmap(m_constants.get());
	context.setConstantBuffer(rhi::ShaderStage::Pixel, 7, m_constants.get());
}

bool AmbientOcclusion::compute(rhi::Device& device, const rhi::Texture& depth, uint32_t width, uint32_t height,
	const OcclusionConstants& constants)
{
	const uint32_t scale = constants.passInfo[0] > 1.5f ? 2 : 1;
	const uint32_t w = (width + scale - 1) / scale;
	const uint32_t h = (height + scale - 1) / scale;
	if (!m_distances || m_distances->desc().width != w || m_distances->desc().height != h)
	{
		m_distances.reset();
		m_occlusions[0].reset();
		m_occlusions[1].reset();
		rhi::TextureDesc desc;
		desc.width = w;
		desc.height = h;
		desc.bind = rhi::BindFlags::RenderTarget | rhi::BindFlags::ShaderResource;
		desc.format = rhi::Format::R32_Float;
		desc.debugName = "AmbientOcclusion_Distance";
		std::unique_ptr<rhi::Texture> distances = device.createTexture(desc);
		desc.format = rhi::Format::R8_UNorm;
		desc.debugName = "AmbientOcclusion";
		m_occlusions[0] = device.createTexture(desc);
		m_occlusions[1] = device.createTexture(desc);
		if (!distances || !m_occlusions[0] || !m_occlusions[1])
		{
			return false;
		}
		m_distances = std::move(distances);
	}

	rhi::CommandContext& context = device.context();
	OcclusionConstants c = constants;
	m_last = constants;
	for (uint32_t slot = 7; slot <= 10; ++slot)
	{
		context.setTexture(rhi::ShaderStage::Pixel, slot, nullptr);
	}
	// The pixels of the 3D view only.
	rhi::Viewport viewport;
	viewport.x = std::floor(c.viewInfo[0] / float(scale));
	viewport.y = std::floor(c.viewInfo[1] / float(scale));
	viewport.width = std::ceil((c.viewInfo[0] + c.viewInfo[2]) / float(scale)) - viewport.x;
	viewport.height = std::ceil((c.viewInfo[1] + c.viewInfo[3]) / float(scale)) - viewport.y;

	const bool multisampled = depth.desc().sampleCount > 1;
	setConstants(context, c);
	context.setRenderTargets(m_distances.get(), nullptr);
	context.setViewport(viewport);
	context.setPipeline(multisampled ? m_distanceMS.get() : m_distance.get());
	context.setTexture(rhi::ShaderStage::Pixel, multisampled ? 8 : 7, &depth);
	context.draw(3, 0);

	context.setRenderTargets(m_occlusions[0].get(), nullptr);
	context.setViewport(viewport);
	context.setPipeline(m_occlusion.get());
	context.setTexture(rhi::ShaderStage::Pixel, 9, m_distances.get());
	context.draw(3, 0);

	// Across, then down.
	for (int i = 0; i < 2; ++i)
	{
		c.blurInfo[0] = i == 0 ? 1.0f : 0.0f;
		c.blurInfo[1] = i == 0 ? 0.0f : 1.0f;
		setConstants(context, c);
		context.setTexture(rhi::ShaderStage::Pixel, 10, nullptr);
		context.setRenderTargets(m_occlusions[1 - i].get(), nullptr);
		context.setViewport(viewport);
		context.setPipeline(m_blur.get());
		context.setTexture(rhi::ShaderStage::Pixel, 10, m_occlusions[i].get());
		context.draw(3, 0);
	}
	context.setTexture(rhi::ShaderStage::Pixel, 10, nullptr);
	return true;
}

const rhi::Pipeline* AmbientOcclusion::applyPipeline(rhi::Device& device, const OcclusionState& state)
{
	const uint32_t key = uint32_t(state.stencilFunc) | uint32_t(state.stencilReadMask) << 8 | uint32_t(state.multisampled) << 16
		| uint32_t(state.debug) << 17 | uint32_t(state.colourWrite) << 18;
	auto it = m_apply.find(key);
	if (it != m_apply.end())
	{
		return it->second.get();
	}
	rhi::PipelineDesc desc;
	desc.vertexShader = m_screenShader.get();
	desc.pixelShader = state.multisampled ? m_applyShaderMS.get() : m_applyShader.get();
	// The occlusion multiplied into the picture; the picture's alpha is kept.
	desc.blend.enable = !state.debug;
	desc.blend.srcColor = rhi::BlendFactor::DestColor;
	desc.blend.dstColor = rhi::BlendFactor::Zero;
	desc.blend.srcAlpha = rhi::BlendFactor::Zero;
	desc.blend.dstAlpha = rhi::BlendFactor::One;
	desc.blend.writeMask = state.colourWrite;
	desc.depthStencil.depthTest = false;
	desc.depthStencil.depthWrite = false;
	desc.depthStencil.stencilEnable = true;
	desc.depthStencil.stencilReadMask = state.stencilReadMask;
	desc.depthStencil.stencilWriteMask = 0;
	desc.depthStencil.front.func = state.stencilFunc;
	desc.depthStencil.back = desc.depthStencil.front;
	desc.raster.cull = rhi::CullMode::None;
	desc.raster.multisample = state.multisampled;
	desc.debugName = "AmbientOcclusion_Apply";
	std::unique_ptr<rhi::Pipeline> pipeline = device.createPipeline(desc);
	const rhi::Pipeline* raw = pipeline.get();
	if (raw)
	{
		m_apply.emplace(key, std::move(pipeline));
	}
	return raw;
}

void AmbientOcclusion::apply(rhi::Device& device, const rhi::Texture& depth, const OcclusionState& state)
{
	const rhi::Pipeline* pipeline = applyPipeline(device, state);
	if (!pipeline || !m_occlusions[0])
	{
		return;
	}
	rhi::CommandContext& context = device.context();
	setConstants(context, m_last);
	rhi::Viewport viewport;
	viewport.x = m_last.viewInfo[0];
	viewport.y = m_last.viewInfo[1];
	viewport.width = m_last.viewInfo[2];
	viewport.height = m_last.viewInfo[3];
	context.setViewport(viewport);
	context.setPipeline(pipeline);
	context.setStencilRef(state.stencilRef);
	context.setTexture(rhi::ShaderStage::Pixel, state.multisampled ? 8 : 7, &depth);
	context.setTexture(rhi::ShaderStage::Pixel, 9, m_distances.get());
	context.setTexture(rhi::ShaderStage::Pixel, 10, m_occlusions[0].get());
	context.draw(3, 0);
	for (uint32_t slot = 7; slot <= 10; ++slot)
	{
		context.setTexture(rhi::ShaderStage::Pixel, slot, nullptr);
	}
}

} // namespace render
