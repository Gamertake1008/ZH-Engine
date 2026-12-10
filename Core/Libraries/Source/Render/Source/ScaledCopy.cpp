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

// ScaledCopy.cpp

#include "Render/ScaledCopy.h"

#include <cstring>

// fxc output declares the bytecode as `const BYTE[]`.
using BYTE = unsigned char;
#include "g_ScaledCopy_VS.h"
#include "g_ScaledCopy_PS.h"

namespace render
{

std::unique_ptr<ScaledCopy> ScaledCopy::create(rhi::Device& device, std::string* error)
{
	std::unique_ptr<ScaledCopy> out(new ScaledCopy());
	out->m_vertexShader = device.createShader({ rhi::ShaderStage::Vertex, { g_ScaledCopy_VS, sizeof(g_ScaledCopy_VS) }, "ScaledCopy_VS" });
	out->m_pixelShader = device.createShader({ rhi::ShaderStage::Pixel, { g_ScaledCopy_PS, sizeof(g_ScaledCopy_PS) }, "ScaledCopy_PS" });
	if (!out->m_vertexShader || !out->m_pixelShader)
	{
		if (error) *error = device.lastError();
		return nullptr;
	}
	// The copy had one level: bilinear without mip levels, clamped at the edges.
	rhi::SamplerDesc sampler;
	sampler.filter = rhi::Filter::Linear;
	sampler.mipFilter = rhi::MipFilter::None;
	sampler.addressU = rhi::AddressMode::Clamp;
	sampler.addressV = rhi::AddressMode::Clamp;
	sampler.addressW = rhi::AddressMode::Clamp;
	out->m_sampler = device.createSampler(sampler);
	if (!out->m_sampler)
	{
		if (error) *error = device.lastError();
		return nullptr;
	}
	return out;
}

static bool sameBlend(const rhi::BlendState& a, const rhi::BlendState& b)
{
	return a.enable == b.enable && a.srcColor == b.srcColor && a.dstColor == b.dstColor && a.colorOp == b.colorOp
		&& a.srcAlpha == b.srcAlpha && a.dstAlpha == b.dstAlpha && a.alphaOp == b.alphaOp && a.writeMask == b.writeMask;
}

bool ScaledCopy::read(rhi::Device& device, const rhi::Texture& source, const rhi::BlendState& blend, uint32_t width, uint32_t height,
	std::vector<uint8_t>& pixels)
{
	if (width == 0 || height == 0)
	{
		return false;
	}
	const rhi::Pipeline* pipeline = nullptr;
	for (const auto& made : m_pipelines)
	{
		if (sameBlend(made.first, blend))
		{
			pipeline = made.second.get();
		}
	}
	if (pipeline == nullptr)
	{
		rhi::PipelineDesc desc;
		desc.vertexShader = m_vertexShader.get();
		desc.pixelShader = m_pixelShader.get();
		desc.blend = blend;
		desc.depthStencil.depthTest = false;
		desc.depthStencil.depthWrite = false;
		desc.raster.cull = rhi::CullMode::None;
		desc.debugName = "ScaledCopy";
		std::unique_ptr<rhi::Pipeline> made = device.createPipeline(desc);
		if (!made)
		{
			return false;
		}
		pipeline = made.get();
		m_pipelines.emplace_back(blend, std::move(made));
	}
	if (!m_target || m_target->desc().width != width || m_target->desc().height != height)
	{
		rhi::TextureDesc desc;
		desc.width = width;
		desc.height = height;
		desc.format = rhi::Format::R8G8B8A8_UNorm;
		desc.bind = rhi::BindFlags::RenderTarget;
		desc.debugName = "ScaledCopy";
		m_target = device.createTexture(desc);
		if (!m_target)
		{
			return false;
		}
	}

	rhi::CommandContext& context = device.context();
	context.setRenderTargets(m_target.get(), nullptr);
	// A new target each time in Direct3D 8: what the blending and the write mask leave is 0.
	const float zero[4] = { 0.0f, 0.0f, 0.0f, 0.0f };
	context.clearColor(m_target.get(), zero);
	rhi::Viewport viewport;
	viewport.width = float(width);
	viewport.height = float(height);
	context.setViewport(viewport);
	context.setPipeline(pipeline);
	context.setTexture(rhi::ShaderStage::Pixel, 0, &source);
	context.setSampler(rhi::ShaderStage::Pixel, 0, m_sampler.get());
	context.draw(3, 0);
	context.setTexture(rhi::ShaderStage::Pixel, 0, nullptr);

	std::vector<uint8_t> data;
	if (!device.readTexture(m_target.get(), 0, data))
	{
		return false;
	}
	const size_t row_bytes = size_t(width) * 4;
	const size_t pitch = rhi::rowPitch(rhi::Format::R8G8B8A8_UNorm, width);
	pixels.resize(row_bytes * height);
	for (uint32_t y = 0; y < height; ++y)
	{
		std::memcpy(pixels.data() + y * row_bytes, data.data() + y * pitch, row_bytes);
	}
	return true;
}

} // namespace render
