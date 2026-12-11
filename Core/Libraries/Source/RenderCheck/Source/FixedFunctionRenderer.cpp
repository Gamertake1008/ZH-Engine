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

// FixedFunctionRenderer.cpp

#include "RenderCheck/FixedFunctionRenderer.h"
#include "RenderCheck/TexCoords.h"
#include "RenderCheck/ShaderCompiler.h"

#include <cstring>

namespace render
{

namespace
{

/// Cache key: the fields appended one by one (no struct padding in it).
class Key
{
public:
	template <class T>
	Key& add(const T& value)
	{
		m_bytes.append(reinterpret_cast<const char*>(&value), sizeof(value));
		return *this;
	}
	const std::string& bytes() const { return m_bytes; }

private:
	std::string m_bytes;
};

void addStencilFace(Key& k, const rhi::StencilFace& f)
{
	k.add(f.fail).add(f.depthFail).add(f.pass).add(f.func);
}

} // namespace

bool FixedFunctionRenderer::init(rhi::Device& device, std::string* error)
{
	m_device = &device;
	m_zbiasAsOnAmd = zbiasAsOnAmd(device.adapter());
	m_missingTextureAlpha = missingTextureAlpha(device.adapter());
	auto buffer = [&](uint32_t size, const char* name) {
		return device.createBuffer({ size, rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, name });
	};
	const VertexDefaults defaults;
	m_defaults = device.createBuffer({ sizeof(defaults), rhi::BindFlags::VertexBuffer, rhi::ResourceUsage::Immutable, "VertexDefaults" }, &defaults);
	m_transformCB = buffer(sizeof(MaterialTransform), "Transform");
	m_materialCB = buffer(sizeof(MaterialConstants), "Material");
	m_lightingCB = buffer(sizeof(LightingConstants), "Lighting");
	m_texCoordCB = buffer(sizeof(TexCoordConstants), "TexCoords");
	m_legacyVertexCB = buffer(sizeof(LegacyVertexConstants), "LegacyVS");
	m_legacyPixelCB = buffer(sizeof(LegacyPixelConstants), "LegacyPS");
	if (!createMaterialShaders(device, m_shaders) || !m_defaults || !m_transformCB || !m_materialCB || !m_lightingCB || !m_texCoordCB
		|| !m_legacyVertexCB || !m_legacyPixelCB)
	{
		m_error = device.lastError();
		if (error)
			*error = m_error;
		return false;
	}
	return true;
}

bool FixedFunctionRenderer::fail(std::string message)
{
	m_error = std::move(message);
	return false;
}

std::unique_ptr<LegacyShaderObject> FixedFunctionRenderer::createShader(std::span<const uint32_t> code, const uint32_t* declaration,
	std::string* error)
{
	auto shader = std::make_unique<LegacyShaderObject>();
	const size_t length = legacyShaderLength(code.data(), code.size());
	if (length == 0)
	{
		if (error)
			*error = "Shader ohne Ende-Token";
		return nullptr;
	}
	shader->m_code.assign(code.data(), code.data() + length);
	if (declaration)
	{
		size_t n = 0;
		while (n < 256 && declaration[n] != 0xffffffffu)
			++n;
		shader->m_declaration.assign(declaration, declaration + n + 1);
	}
	if (!shaderVariant(*shader, false))
	{
		if (error)
			*error = m_error;
		return nullptr;
	}
	return shader;
}

const rhi::Shader* FixedFunctionRenderer::shaderVariant(LegacyShaderObject& shader, bool flat)
{
	if (!shader.m_shader[0] || !shader.m_info[0].pixel)
		flat = false; // vertex shaders have one variant
	std::unique_ptr<rhi::Shader>& slot = shader.m_shader[flat];
	if (slot)
		return slot.get();
	LegacyShader& info = shader.m_info[flat];
	std::string error;
	std::vector<uint8_t> bytecode;
	if (!translateLegacyShader(shader.m_code, shader.m_declaration.empty() ? nullptr : shader.m_declaration.data(), flat, info, &error)
		|| !render::compileHlsl(info.hlsl, "main", info.profile, "LegacyShader", bytecode, &error))
	{
		fail("Shader-Uebersetzung: " + error);
		return nullptr;
	}
	rhi::ShaderDesc desc;
	desc.stage = info.pixel ? rhi::ShaderStage::Pixel : rhi::ShaderStage::Vertex;
	desc.bytecode = bytecode;
	desc.debugName = "LegacyShader";
	slot = m_device->createShader(desc);
	if (!slot)
		fail(m_device->lastError());
	return slot.get();
}

const rhi::Pipeline* FixedFunctionRenderer::pipelineFor(const MaterialPipelineState& state, const rhi::Shader* vs, const rhi::Shader* ps,
	std::span<const rhi::VertexElement> layout, uint64_t layoutKey, rhi::Topology topology)
{
	Key k;
	k.add(vs).add(ps).add(layoutKey).add(topology);
	const rhi::BlendState& b = state.blend;
	k.add(b.enable).add(b.srcColor).add(b.dstColor).add(b.colorOp).add(b.srcAlpha).add(b.dstAlpha).add(b.alphaOp).add(b.writeMask);
	const rhi::DepthStencilState& d = state.depthStencil;
	k.add(d.depthTest).add(d.depthWrite).add(d.depthFunc).add(d.stencilEnable).add(d.stencilReadMask).add(d.stencilWriteMask);
	addStencilFace(k, d.front);
	addStencilFace(k, d.back);
	const rhi::RasterState& r = state.raster;
	k.add(r.cull).add(r.fill).add(r.frontCounterClockwise).add(r.depthBias).add(r.slopeScaledDepthBias).add(r.scissor).add(r.depthClip)
		.add(r.multisample);

	auto it = m_pipelines.find(k.bytes());
	if (it != m_pipelines.end())
		return it->second.get();
	rhi::PipelineDesc pd;
	pd.vertexShader = vs;
	pd.pixelShader = ps;
	pd.vertexLayout = layout;
	pd.blend = state.blend;
	pd.depthStencil = state.depthStencil;
	pd.raster = state.raster;
	pd.topology = topology;
	pd.debugName = "FixedFunction";
	auto pipeline = m_device->createPipeline(pd);
	if (!pipeline)
	{
		fail(m_device->lastError());
		return nullptr;
	}
	return m_pipelines.emplace(k.bytes(), std::move(pipeline)).first->second.get();
}

const rhi::Sampler* FixedFunctionRenderer::samplerFor(const rhi::SamplerDesc& s)
{
	Key k;
	k.add(s.filter).add(s.separateMag).add(s.magFilter).add(s.mipFilter).add(s.addressU).add(s.addressV).add(s.addressW).add(s.maxAnisotropy)
		.add(s.mipLodBias).add(s.borderColor);
	auto it = m_samplers.find(k.bytes());
	if (it != m_samplers.end())
		return it->second.get();
	auto sampler = m_device->createSampler(s);
	if (!sampler)
	{
		fail(m_device->lastError());
		return nullptr;
	}
	return m_samplers.emplace(k.bytes(), std::move(sampler)).first->second.get();
}

template <class T>
void FixedFunctionRenderer::upload(rhi::CommandContext& ctx, rhi::Buffer* buffer, const T& data)
{
	std::memcpy(ctx.map(buffer, rhi::MapMode::WriteDiscard), &data, sizeof(T));
	ctx.unmap(buffer);
}

void FixedFunctionRenderer::setViewport(rhi::CommandContext& ctx, float x, float y, float width, float height, float minZ, float maxZ)
{
	m_viewport[0] = x;
	m_viewport[1] = y;
	m_viewport[2] = width;
	m_viewport[3] = height;
	ctx.setViewport({ x, y, width, height, minZ, maxZ });
}

bool FixedFunctionRenderer::apply(rhi::CommandContext& ctx, const FixedFunctionDraw& draw)
{
	using namespace d3d8;
	const FixedFunctionState& state = *draw.state;
	const FixedFunctionPipeline ff = pipelineFromFixedFunction(state, m_zbiasAsOnAmd);

	// Shaders and the vertex layout
	const rhi::Shader* vs = m_shaders.vertexShader.get();
	std::span<const rhi::VertexElement> layout;
	uint64_t layoutKey = 0;
	VertexInputLayout formatLayout;
	if (draw.vertexShader)
	{
		vs = shaderVariant(*draw.vertexShader, false);
		layout = draw.vertexShader->m_info[0].inputLayout;
		layoutKey = reinterpret_cast<uintptr_t>(draw.vertexShader);
	}
	else
	{
		if (!draw.format)
			return fail("Zeichenaufruf ohne Vertex-Format");
		formatLayout = vertexInputLayout(*draw.format);
		layout = formatLayout.elements;
		layoutKey = uint64_t(draw.format->code) << 32;
	}
	const rhi::Shader* ps = draw.pixelShader ? shaderVariant(*draw.pixelShader, ff.flatShading)
		: ff.flatShading ? m_shaders.pixelShaderFlat.get() : m_shaders.pixelShader.get();
	if (!vs || !ps)
		return false;
	const rhi::Pipeline* pipeline = pipelineFor(ff.state, vs, ps, layout, layoutKey, draw.topology);
	if (!pipeline)
		return false;
	ctx.setPipeline(pipeline);
	ctx.setStencilRef(ff.stencilRef);

	// Vertex stage
	const bool pretransformed = draw.format && !draw.vertexShader && draw.format->pretransformed;
	if (draw.vertexShader)
	{
		upload(ctx, m_legacyVertexCB.get(), legacyVertexConstants(state, m_viewport[0], m_viewport[1], m_viewport[2], m_viewport[3], true));
		ctx.setConstantBuffer(rhi::ShaderStage::Vertex, LegacyConstantsSlot, m_legacyVertexCB.get());
	}
	else
	{
		MaterialTransform transform;
		computeTransform(transform, draw.world, draw.view, draw.projection, state.rsFloat(RS_FOGSTART), state.rsFloat(RS_FOGEND));
		render::setViewport(transform, m_viewport[0], m_viewport[1], m_viewport[2], m_viewport[3], true);
		setVertexFormat(transform, *draw.format);
		transform.rangeFog = state.rs(RS_RANGEFOGENABLE) != 0;
		upload(ctx, m_transformCB.get(), transform);

		VertexMaterial material = draw.material;
		LightingState lighting = draw.lighting;
		applyLightingStates(state, material, lighting);
		lighting.vertexHasDiffuse = draw.format->diffuseOffset >= 0;
		lighting.vertexHasSpecular = draw.format->specularOffset >= 0;
		upload(ctx, m_lightingCB.get(), lightingConstants(material, lighting, state.rs(RS_SPECULARENABLE) != 0, draw.view));

		ctx.setVertexBuffer(VertexDefaultsSlot, m_defaults.get(), 0, 0);
		ctx.setConstantBuffer(rhi::ShaderStage::Vertex, 0, m_transformCB.get());
		ctx.setConstantBuffer(rhi::ShaderStage::Vertex, 2, m_lightingCB.get());
	}
	// Texture coordinate constants: generation in the vertex shader, projection in the pixel shader
	upload(ctx, m_texCoordCB.get(), texCoordConstantsFromFixedFunction(state, pretransformed));
	ctx.setConstantBuffer(rhi::ShaderStage::Vertex, 3, m_texCoordCB.get());
	ctx.setConstantBuffer(rhi::ShaderStage::Pixel, 3, m_texCoordCB.get());

	// Pixel stage
	if (draw.pixelShader)
	{
		upload(ctx, m_legacyPixelCB.get(), legacyPixelConstants(state));
		ctx.setConstantBuffer(rhi::ShaderStage::Pixel, LegacyConstantsSlot, m_legacyPixelCB.get());
	}
	else
	{
		upload(ctx, m_materialCB.get(), materialConstantsFromFixedFunction(state, m_missingTextureAlpha));
		ctx.setConstantBuffer(rhi::ShaderStage::Pixel, 1, m_materialCB.get());
	}
	for (uint32_t stage = 0; stage < LegacyPixelTextures; ++stage)
	{
		ctx.setTexture(rhi::ShaderStage::Pixel, stage, draw.textures[stage]);
		const rhi::Sampler* sampler = samplerFor(samplerFromFixedFunction(state, stage));
		if (!sampler)
			return false;
		ctx.setSampler(rhi::ShaderStage::Pixel, stage, sampler);
	}
	return true;
}

} // namespace render
