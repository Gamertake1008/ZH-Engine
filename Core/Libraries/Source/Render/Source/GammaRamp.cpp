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

// GammaRamp.cpp

#include "Render/GammaRamp.h"

// fxc output declares the bytecode as `const BYTE[]`.
using BYTE = unsigned char;
#include "g_GammaRamp_VS.h"
#include "g_GammaRamp_PS.h"

namespace render
{

std::unique_ptr<GammaRamp> GammaRamp::create(rhi::Device& device, std::string* error)
{
	std::unique_ptr<GammaRamp> out(new GammaRamp());
	out->m_vertexShader = device.createShader({ rhi::ShaderStage::Vertex, { g_GammaRamp_VS, sizeof(g_GammaRamp_VS) }, "GammaRamp_VS" });
	out->m_pixelShader = device.createShader({ rhi::ShaderStage::Pixel, { g_GammaRamp_PS, sizeof(g_GammaRamp_PS) }, "GammaRamp_PS" });
	if (!out->m_vertexShader || !out->m_pixelShader)
	{
		if (error) *error = device.lastError();
		return nullptr;
	}
	rhi::PipelineDesc desc;
	desc.vertexShader = out->m_vertexShader.get();
	desc.pixelShader = out->m_pixelShader.get();
	desc.depthStencil.depthTest = false;
	desc.depthStencil.depthWrite = false;
	desc.raster.cull = rhi::CullMode::None;
	desc.debugName = "GammaRamp";
	out->m_pipeline = device.createPipeline(desc);
	if (!out->m_pipeline)
	{
		if (error) *error = device.lastError();
		return nullptr;
	}
	return out;
}

bool GammaRamp::setRamp(rhi::Device& device, const uint16_t red[256], const uint16_t green[256], const uint16_t blue[256])
{
	// The display took the upper 8 bits of each entry (an 8-bit output). Not measurable with
	// a screenshot (the ramp never was in the picture), so this is the documented meaning of
	// the ramp, not a measurement.
	float values[256][4];
	for (int i = 0; i < 256; ++i)
	{
		values[i][0] = float(red[i] >> 8) / 255.0f;
		values[i][1] = float(green[i] >> 8) / 255.0f;
		values[i][2] = float(blue[i] >> 8) / 255.0f;
		values[i][3] = 1.0f;
	}
	rhi::TextureDesc desc;
	desc.width = 256;
	desc.height = 1;
	desc.format = rhi::Format::R32G32B32A32_Float;
	desc.bind = rhi::BindFlags::ShaderResource;
	desc.usage = rhi::ResourceUsage::Immutable;
	desc.debugName = "GammaRamp";
	const rhi::SubresourceData data = { values, sizeof(values) };
	m_ramp = device.createTexture(desc, { &data, 1 });
	return m_ramp != nullptr;
}

void GammaRamp::apply(rhi::CommandContext& context, const rhi::Texture& source, uint32_t width, uint32_t height) const
{
	context.setRenderTargets(nullptr, nullptr);
	rhi::Viewport viewport;
	viewport.width = float(width);
	viewport.height = float(height);
	context.setViewport(viewport);
	context.setPipeline(m_pipeline.get());
	context.setTexture(rhi::ShaderStage::Pixel, 0, &source);
	context.setTexture(rhi::ShaderStage::Pixel, 1, m_ramp.get());
	context.draw(3, 0);
	context.setTexture(rhi::ShaderStage::Pixel, 0, nullptr);
	context.setTexture(rhi::ShaderStage::Pixel, 1, nullptr);
}

} // namespace render
