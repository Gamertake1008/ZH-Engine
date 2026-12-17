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

// ShadowMap.cpp

#include "Render/ShadowMap.h"

#include <cstring>

// fxc output declares the bytecode as `const BYTE[]`.
using BYTE = unsigned char;
#include "g_ShadowMap_Caster_VS.h"
#include "g_ShadowMap_Screen_VS.h"
#include "g_ShadowMap_Resolve_PS.h"
#include "g_ShadowMap_ResolveMS_PS.h"

namespace render
{

namespace
{

// The caster constants: the first matrix of cbuffer ShadowConstants (the buffer as large as the
// whole cbuffer).
struct CasterConstants
{
	float objectToMap[4][4];
	float unused[sizeof(ShadowResolveConstants) / sizeof(float) - 16];
};
static_assert(sizeof(CasterConstants) == sizeof(ShadowResolveConstants), "the cbuffer's size");

} // namespace

std::unique_ptr<ShadowMap> ShadowMap::create(rhi::Device& device, std::string* error)
{
	std::unique_ptr<ShadowMap> out(new ShadowMap());
	out->m_casterShader = device.createShader({ rhi::ShaderStage::Vertex, { g_ShadowMap_Caster_VS, sizeof(g_ShadowMap_Caster_VS) }, "ShadowMap_Caster_VS" });
	out->m_screenShader = device.createShader({ rhi::ShaderStage::Vertex, { g_ShadowMap_Screen_VS, sizeof(g_ShadowMap_Screen_VS) }, "ShadowMap_Screen_VS" });
	out->m_resolveShader = device.createShader({ rhi::ShaderStage::Pixel, { g_ShadowMap_Resolve_PS, sizeof(g_ShadowMap_Resolve_PS) }, "ShadowMap_Resolve_PS" });
	out->m_resolveShaderMS = device.createShader({ rhi::ShaderStage::Pixel, { g_ShadowMap_ResolveMS_PS, sizeof(g_ShadowMap_ResolveMS_PS) }, "ShadowMap_ResolveMS_PS" });
	if (!out->m_casterShader || !out->m_screenShader || !out->m_resolveShader || !out->m_resolveShaderMS)
	{
		if (error) *error = device.lastError();
		return nullptr;
	}

	// Casters: depth only, both faces (many meshes of the game are not closed), not clipped at
	// the sun's side (a caster nearer to the sun than the map reaches lies flat on it).
	static const rhi::VertexElement layout[] = { { "POSITION", 0, rhi::Format::R32G32B32_Float, 0, 0, false } };
	rhi::PipelineDesc desc;
	desc.vertexShader = out->m_casterShader.get();
	desc.vertexLayout = layout;
	desc.depthStencil.depthTest = true;
	desc.depthStencil.depthWrite = true;
	desc.depthStencil.depthFunc = rhi::CompareFunc::LessEqual;
	desc.raster.cull = rhi::CullMode::None;
	// No depth bias here: a slope-scaled bias grows without bound for faces along the light and
	// took the shadow of small units off themselves. The resolve moves the receiver along its
	// normal and adds a small constant bias instead.
	desc.raster.depthClip = false;
	desc.debugName = "ShadowMap_Caster";
	out->m_caster = device.createPipeline(desc);
	if (!out->m_caster)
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
	sampler.comparison = true;
	sampler.compareFunc = rhi::CompareFunc::LessEqual;
	out->m_compare = device.createSampler(sampler);
	out->m_casterConstants = device.createBuffer({ sizeof(CasterConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "ShadowMap_Caster" });
	out->m_resolveConstants = device.createBuffer({ sizeof(ShadowResolveConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "ShadowMap_Resolve" });
	if (!out->m_compare || !out->m_casterConstants || !out->m_resolveConstants)
	{
		if (error) *error = device.lastError();
		return nullptr;
	}
	return out;
}

bool ShadowMap::beginCasters(rhi::Device& device, uint32_t size, int layer)
{
	if (layer < 0 || layer >= MaxShadowLayers)
	{
		return false;
	}
	std::unique_ptr<rhi::Texture>& map = m_maps[layer];
	if (!map || m_sizes[layer] != size)
	{
		map.reset();
		m_sizes[layer] = 0;
		rhi::TextureDesc desc;
		desc.width = size;
		desc.height = size;
		desc.format = rhi::Format::D24_UNorm_S8_UInt;
		desc.bind = rhi::BindFlags::DepthStencil | rhi::BindFlags::ShaderResource;
		desc.debugName = "ShadowMap";
		map = device.createTexture(desc);
		if (!map)
		{
			return false;
		}
		m_sizes[layer] = size;
	}
	rhi::CommandContext& context = device.context();
	// The map must not be bound for reading while it is drawn into.
	context.setTexture(rhi::ShaderStage::Pixel, 9 + layer, nullptr);
	context.setDepthTarget(map.get());
	context.clearDepthStencil(map.get(), rhi::ClearFlags::Depth, 1.0f, 0);
	rhi::Viewport viewport;
	viewport.width = float(size);
	viewport.height = float(size);
	context.setViewport(viewport);
	context.setPipeline(m_caster.get());
	context.setConstantBuffer(rhi::ShaderStage::Vertex, 7, m_casterConstants.get());
	return true;
}

void ShadowMap::drawCaster(rhi::CommandContext& context, const rhi::Buffer& vertices, const rhi::Buffer& indices,
	uint32_t indexCount, const float objectToMap[4][4])
{
	CasterConstants c = {};
	std::memcpy(c.objectToMap, objectToMap, sizeof(c.objectToMap));
	std::memcpy(context.map(m_casterConstants.get(), rhi::MapMode::WriteDiscard), &c, sizeof(c));
	context.unmap(m_casterConstants.get());
	context.setVertexBuffer(0, &vertices, 3 * sizeof(float), 0);
	context.setIndexBuffer(&indices, rhi::Format::R16_UInt, 0);
	context.drawIndexed(indexCount, 0, 0);
}

const rhi::Pipeline* ShadowMap::resolvePipeline(rhi::Device& device, const ShadowResolveState& state)
{
	const rhi::BlendState& b = state.blend;
	const uint64_t key = uint64_t(state.stencilFunc) | uint64_t(state.stencilReadMask) << 8 | uint64_t(state.multisampled) << 16
		| uint64_t(b.enable) << 17 | uint64_t(b.srcColor) << 18 | uint64_t(b.dstColor) << 23 | uint64_t(b.srcAlpha) << 28
		| uint64_t(b.dstAlpha) << 33 | uint64_t(b.colorOp) << 38 | uint64_t(b.alphaOp) << 41 | uint64_t(b.writeMask) << 44;
	auto it = m_resolve.find(key);
	if (it != m_resolve.end())
	{
		return it->second.get();
	}
	rhi::PipelineDesc desc;
	desc.vertexShader = m_screenShader.get();
	desc.pixelShader = state.multisampled ? m_resolveShaderMS.get() : m_resolveShader.get();
	desc.blend = state.blend;
	desc.depthStencil.depthTest = false;
	desc.depthStencil.depthWrite = false;
	desc.depthStencil.stencilEnable = true;
	desc.depthStencil.stencilReadMask = state.stencilReadMask;
	desc.depthStencil.stencilWriteMask = 0;
	desc.depthStencil.front.func = state.stencilFunc;
	desc.depthStencil.back = desc.depthStencil.front;
	desc.raster.cull = rhi::CullMode::None;
	desc.raster.multisample = state.multisampled;
	desc.debugName = "ShadowMap_Resolve";
	std::unique_ptr<rhi::Pipeline> pipeline = device.createPipeline(desc);
	if (!pipeline)
	{
		return nullptr;
	}
	const rhi::Pipeline* raw = pipeline.get();
	m_resolve.emplace(key, std::move(pipeline));
	return raw;
}

void ShadowMap::resolve(rhi::Device& device, const rhi::Texture& receiverDepth, int layers, const ShadowResolveConstants& constants,
	const rhi::Viewport& viewport, const ShadowResolveState& state)
{
	const rhi::Pipeline* pipeline = resolvePipeline(device, state);
	if (!pipeline || layers <= 0 || layers > MaxShadowLayers)
	{
		return;
	}
	for (int i = 0; i < layers; ++i)
	{
		if (!m_maps[i])
		{
			return;
		}
	}
	rhi::CommandContext& context = device.context();
	std::memcpy(context.map(m_resolveConstants.get(), rhi::MapMode::WriteDiscard), &constants, sizeof(constants));
	context.unmap(m_resolveConstants.get());
	context.setPipeline(pipeline);
	context.setStencilRef(state.stencilRef);
	context.setViewport(viewport);
	context.setConstantBuffer(rhi::ShaderStage::Pixel, 7, m_resolveConstants.get());
	context.setTexture(rhi::ShaderStage::Pixel, state.multisampled ? 8 : 7, &receiverDepth);
	for (int i = 0; i < layers; ++i)
	{
		context.setTexture(rhi::ShaderStage::Pixel, 9 + i, m_maps[i].get());
	}
	context.setSampler(rhi::ShaderStage::Pixel, 7, m_compare.get());
	context.draw(3, 0);
	for (uint32_t slot = 7; slot < 9 + MaxShadowLayers; ++slot)
	{
		context.setTexture(rhi::ShaderStage::Pixel, slot, nullptr);
	}
}

} // namespace render
