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

// FixedFunctionRenderer.h
// Draws with a Direct3D 8 device state on Direct3D 11.
//
// The DX8Wrapper keeps the state the game sets (render states, texture stages,
// transforms, material, lights, shaders) and hands it over per draw. This class
// turns it into a pipeline (cached), constant buffers, textures and samplers
// (cached) through the translators in FixedFunction.h and LegacyShader.h. The
// caller binds the vertex/index buffers and issues the draw.
//
// materialtest --scene drawstates / shaders draws through this class and compares
// the picture with real Direct3D 8.

#pragma once

#include "RHI/RHI.h"
#include "RenderCheck/FixedFunction.h"
#include "RenderCheck/LegacyShader.h"
#include "RenderCheck/Lighting.h"
#include "RenderCheck/ShaderBits.h"
#include "Render/VertexFormat.h"

#include <memory>
#include <span>
#include <string>
#include <unordered_map>
#include <vector>

namespace render
{

/// A Direct3D 8 shader (Create_Pixel_Shader / Create_Vertex_Shader) translated and
/// compiled for Direct3D 11. Pixel shaders get their D3DSHADE_FLAT variant on first use.
class LegacyShaderObject
{
public:
	const LegacyShader& info() const { return m_info[0]; }
	bool isPixelShader() const { return m_info[0].pixel; }

private:
	friend class FixedFunctionRenderer;
	std::vector<uint32_t> m_code;
	std::vector<uint32_t> m_declaration;
	LegacyShader m_info[2];                   ///< [flat]
	std::unique_ptr<rhi::Shader> m_shader[2]; ///< [flat]
};

/// Everything one draw needs besides its vertex and index buffers.
struct FixedFunctionDraw
{
	const FixedFunctionState* state = nullptr; ///< textureBound must match `textures`
	float world[4][4] = { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 }, { 0, 0, 0, 1 } };
	float view[4][4] = { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 }, { 0, 0, 0, 1 } };
	float projection[4][4] = { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 }, { 0, 0, 0, 1 } };
	VertexMaterial material; ///< D3DMATERIAL8 (colour sources come from the render states)
	LightingState lighting;  ///< D3DLIGHT8 / LightEnable
	const VertexFormat* format = nullptr;        ///< vertex format of the vertices; not used with a vertex shader
	LegacyShaderObject* vertexShader = nullptr;  ///< nullptr = fixed-function vertex processing
	LegacyShaderObject* pixelShader = nullptr;   ///< nullptr = texture stage cascade
	const rhi::Texture* textures[LegacyPixelTextures] = {};
	rhi::Topology topology = rhi::Topology::TriangleList;
};

class FixedFunctionRenderer
{
public:
	bool init(rhi::Device& device, std::string* error);

	/// Translates and compiles Direct3D 8 shader bytecode. Vertex shaders need their
	/// D3DVSD declaration. nullptr with a message in `error` if it cannot be translated.
	std::unique_ptr<LegacyShaderObject> createShader(std::span<const uint32_t> code, const uint32_t* declaration, std::string* error);

	/// Viewport in pixels; Direct3D 8 pixel centres are emulated (see FixedFunction.hlsl).
	void setViewport(rhi::CommandContext& ctx, float x, float y, float width, float height, float minZ = 0.0f, float maxZ = 1.0f);

	/// Binds pipeline, constant buffers, textures and samplers of the draw.
	bool apply(rhi::CommandContext& ctx, const FixedFunctionDraw& draw);

	const std::string& lastError() const { return m_error; }
	size_t pipelineCount() const { return m_pipelines.size(); }
	size_t samplerCount() const { return m_samplers.size(); }

private:
	const rhi::Shader* shaderVariant(LegacyShaderObject& shader, bool flat);
	const rhi::Pipeline* pipelineFor(const MaterialPipelineState& state, const rhi::Shader* vs, const rhi::Shader* ps,
		std::span<const rhi::VertexElement> layout, uint64_t layoutKey, rhi::Topology topology);
	const rhi::Sampler* samplerFor(const rhi::SamplerDesc& desc);
	template <class T>
	void upload(rhi::CommandContext& ctx, rhi::Buffer* buffer, const T& data);
	bool fail(std::string message);

	rhi::Device* m_device = nullptr;
	bool m_zbiasAsOnAmd = false;       ///< render::zbiasAsOnAmd of the device
	float m_missingTextureAlpha = 1.0f; ///< render::missingTextureAlpha of the device
	MaterialShaders m_shaders;
	std::unique_ptr<rhi::Buffer> m_defaults;
	std::unique_ptr<rhi::Buffer> m_transformCB, m_materialCB, m_lightingCB, m_texCoordCB, m_legacyVertexCB, m_legacyPixelCB;
	std::unordered_map<std::string, std::unique_ptr<rhi::Pipeline>> m_pipelines;
	std::unordered_map<std::string, std::unique_ptr<rhi::Sampler>> m_samplers;
	float m_viewport[4] = {};
	std::string m_error;
};

} // namespace render
