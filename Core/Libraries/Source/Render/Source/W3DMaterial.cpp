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

// W3DMaterial.cpp
// Fills the constants of W3DMaterial.hlsl from the W3D description of a draw and
// builds the pipeline state of ShaderClass bits (DX8Wrapper::Apply_Shader in WW3D2/dx8wrapper.cpp).

#include "Render/W3DMaterial.h"

#include <cmath>
#include <cstring>

// fxc output declares the bytecode as `const BYTE[]`.
using BYTE = unsigned char;
#include "g_W3DMaterial_VS.h"
#include "g_W3DMaterial_PS.h"
#include "g_W3DMaterial_PS_AlphaTest.h"
#include "g_W3DMaterial_PS_GlowEmit.h"
#include "g_W3DMaterial_PS_GlowEmit_AlphaTest.h"
#include "g_W3DMaterial_PS_GlowBlock.h"
#include "g_W3DMaterial_PS_GlowBlock_AlphaTest.h"
#include "g_W3DMaterial_PS_GlowPremultiplied.h"
#include "g_W3DMaterial_PS_GlowPremultiplied_AlphaTest.h"
#include "g_W3DMaterial_PS_GlowEmissiveMap.h"
#include "g_W3DMaterial_PS_GlowEmissiveMap_AlphaTest.h"
#include "g_W3DMaterial_VS_Lit.h"
#include "g_W3DMaterial_PS_Lit.h"
#include "g_W3DMaterial_PS_AlphaTest_Lit.h"
#include "g_W3DMaterial_PS_Detail.h"
#include "g_W3DMaterial_PS_NightLamps.h"
#include "g_W3DMaterial_PS_NightLamps_AlphaTest.h"
#include "g_W3DMaterial_PS_NightLamps_Lit.h"
#include "g_W3DMaterial_PS_NightLamps_AlphaTest_Lit.h"
#include "g_W3DMaterial_PS_Windows.h"
#include "g_W3DMaterial_PS_AlphaTest_Windows.h"
#include "g_W3DMaterial_PS_AlphaTest_Detail.h"
#include "g_W3DMaterial_PS_GlowBlock_Lit.h"
#include "g_W3DMaterial_PS_GlowBlock_AlphaTest_Lit.h"
#include "g_W3DMaterial_PS_GlowEmissiveMap_Lit.h"
#include "g_W3DMaterial_PS_GlowEmissiveMap_AlphaTest_Lit.h"

namespace render
{
namespace
{

using namespace w3d;

// srcBlendLUT / dstBlendLUT of dx8wrapper.cpp. Entry 3 of the source table is called
// SRCBLEND_ONE_MINUS_SRC_ALPHA but blends with DESTCOLOR in the original.
constexpr rhi::BlendFactor SrcBlendTable[SRCBLEND_MAX] = {
	rhi::BlendFactor::Zero, rhi::BlendFactor::One, rhi::BlendFactor::SrcAlpha, rhi::BlendFactor::DestColor,
};
constexpr rhi::BlendFactor DstBlendTable[DSTBLEND_MAX] = {
	rhi::BlendFactor::Zero, rhi::BlendFactor::One, rhi::BlendFactor::SrcColor,
	rhi::BlendFactor::InvSrcColor, rhi::BlendFactor::SrcAlpha, rhi::BlendFactor::InvSrcAlpha,
};

/// The original blends the alpha channel with the colour factors. Direct3D 11 takes no
/// *Color factors for alpha: use the alpha equivalent.
rhi::BlendFactor alphaFactor(rhi::BlendFactor f)
{
	switch (f)
	{
	case rhi::BlendFactor::SrcColor: return rhi::BlendFactor::SrcAlpha;
	case rhi::BlendFactor::InvSrcColor: return rhi::BlendFactor::InvSrcAlpha;
	case rhi::BlendFactor::DestColor: return rhi::BlendFactor::DestAlpha;
	case rhi::BlendFactor::InvDestColor: return rhi::BlendFactor::InvDestAlpha;
	default: return f;
	}
}

void multiply(float out[4][4], const float a[4][4], const float b[4][4])
{
	float r[4][4] = {};
	for (int i = 0; i < 4; ++i)
		for (int j = 0; j < 4; ++j)
			for (int k = 0; k < 4; ++k)
				r[i][j] += a[i][k] * b[k][j];
	std::memcpy(out, r, sizeof(r));
}

/// Inverse transpose of the upper 3x3 (row-vector layout: n' = n * M).
void normalMatrix(float out[4][4], const float m[4][4])
{
	const float a = m[0][0], b = m[0][1], c = m[0][2];
	const float d = m[1][0], e = m[1][1], f = m[1][2];
	const float g = m[2][0], h = m[2][1], i = m[2][2];
	const float A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g;
	const float D = -(b * i - c * h), E = a * i - c * g, F = -(a * h - b * g);
	const float G = b * f - c * e, H = -(a * f - c * d), I = a * e - b * d;
	float det = a * A + b * B + c * C;
	det = det != 0.0f ? 1.0f / det : 0.0f;
	std::memset(out, 0, sizeof(float) * 16);
	out[0][0] = A * det; out[0][1] = B * det; out[0][2] = C * det;
	out[1][0] = D * det; out[1][1] = E * det; out[1][2] = F * det;
	out[2][0] = G * det; out[2][1] = H * det; out[2][2] = I * det;
	out[3][3] = 1.0f;
}

void transformPoint(float out[4], const float p[3], const float m[4][4])
{
	for (int j = 0; j < 3; ++j)
		out[j] = p[0] * m[0][j] + p[1] * m[1][j] + p[2] * m[2][j] + m[3][j];
}

/// Direction through the rotation part of `m`, normalised.
void transformDirection(float out[4], const float v[3], const float m[4][4])
{
	for (int j = 0; j < 3; ++j)
		out[j] = v[0] * m[0][j] + v[1] * m[1][j] + v[2] * m[2][j];
	const float len = std::sqrt(out[0] * out[0] + out[1] * out[1] + out[2] * out[2]);
	if (len > 0.0f)
		for (int j = 0; j < 3; ++j)
			out[j] /= len;
}

void copy3(float out[4], const float in[3], float w)
{
	out[0] = in[0];
	out[1] = in[1];
	out[2] = in[2];
	out[3] = w;
}

void unpackColor(float out[4], uint32_t rgb)
{
	out[0] = ((rgb >> 16) & 0xff) / 255.0f;
	out[1] = ((rgb >> 8) & 0xff) / 255.0f;
	out[2] = (rgb & 0xff) / 255.0f;
	out[3] = 1.0f;
}

} // namespace

void materialBlendFactors(uint32_t shaderBits, rhi::BlendFactor& src, rhi::BlendFactor& dst)
{
	// Colour writes off are done with ZERO/ONE blending, as in the original.
	src = rhi::BlendFactor::Zero;
	dst = rhi::BlendFactor::One;
	if (field(shaderBits, MASK_COLORMASK, SHIFT_COLORMASK) != 0)
	{
		const uint32_t s = field(shaderBits, MASK_SRCBLEND, SHIFT_SRCBLEND);
		const uint32_t d = field(shaderBits, MASK_DSTBLEND, SHIFT_DSTBLEND);
		src = s < SRCBLEND_MAX ? SrcBlendTable[s] : rhi::BlendFactor::One;
		dst = d < DSTBLEND_MAX ? DstBlendTable[d] : rhi::BlendFactor::Zero;
	}
}

rhi::BlendState materialBlendState(bool enable, rhi::BlendFactor src, rhi::BlendFactor dst)
{
	rhi::BlendState blend;
	blend.enable = enable;
	blend.srcColor = src;
	blend.dstColor = dst;
	blend.srcAlpha = alphaFactor(src);
	blend.dstAlpha = alphaFactor(dst);
	return blend;
}

MaterialPipelineState materialPipelineState(uint32_t shaderBits)
{
	MaterialPipelineState state;

	rhi::BlendFactor sf, df;
	materialBlendFactors(shaderBits, sf, df);
	state.blend = materialBlendState(sf != rhi::BlendFactor::One || df != rhi::BlendFactor::Zero, sf, df);

	// Depth: the ShaderClass value + 1 is the compare function, which is rhi::CompareFunc.
	state.depthStencil.depthTest = true;
	state.depthStencil.depthWrite = field(shaderBits, MASK_DEPTHMASK, SHIFT_DEPTHMASK) != 0;
	state.depthStencil.depthFunc = static_cast<rhi::CompareFunc>(field(shaderBits, MASK_DEPTHCOMPARE, SHIFT_DEPTHCOMPARE));

	// Culling: the engine removes clockwise triangles.
	const bool cull = field(shaderBits, MASK_CULLMODE, SHIFT_CULLMODE) != 0;
	state.raster.cull = cull ? rhi::CullMode::Back : rhi::CullMode::None;
	state.raster.frontCounterClockwise = true;
	return state;
}

void w3dMaterialConstants(const W3DMaterialDraw& draw, W3DVertexConstants& vs, W3DPixelConstants& ps)
{
	std::memset(&vs, 0, sizeof(vs));
	std::memset(&ps, 0, sizeof(ps));
	const uint32_t bits = draw.shaderBits;

	// Transforms
	multiply(vs.worldView, draw.world, draw.view);
	// The position goes through one matrix made here, (world * view) * projection, as Direct3D 8
	// transformed: measured in the game's replays against the Direct3D 8 renderer, the two steps
	// on the GPU (world-view, then projection) moved single edge pixels.
	multiply(vs.worldViewProjection, vs.worldView, draw.projection);
	normalMatrix(vs.normalMatrix, vs.worldView);

	// Texture mapping
	std::memcpy(vs.mapping0, draw.mapping[0].matrix, sizeof(vs.mapping0));
	std::memcpy(vs.mapping1, draw.mapping[1].matrix, sizeof(vs.mapping1));
	vs.mappingInput[0] = int32_t(draw.mapping[0].input);
	vs.mappingInput[1] = int32_t(draw.mapping[0].uvSet);
	vs.mappingInput[2] = int32_t(draw.mapping[1].input);
	vs.mappingInput[3] = int32_t(draw.mapping[1].uvSet);
	vs.projected[0] = draw.mapping[0].projected;
	vs.projected[1] = draw.mapping[1].projected;
	vs.projected[2] = draw.mapping[0].transformed;
	vs.projected[3] = draw.mapping[1].transformed;

	// Lighting. The secondary gradient also switches the specular part of the lighting on.
	const bool specular = field(bits, MASK_SECGRADIENT, SHIFT_SECGRADIENT) != 0;
	const MaterialColors& m = draw.material;
	vs.lighting[0] = m.lighting;
	vs.lighting[1] = int32_t(draw.lights.count < MaxMaterialLights ? draw.lights.count : MaxMaterialLights);
	vs.lighting[2] = draw.normalizeNormals;
	vs.lighting[3] = specular;
	vs.colorSources[0] = int32_t(m.ambientSource);
	vs.colorSources[1] = int32_t(m.diffuseSource);
	vs.colorSources[2] = int32_t(m.emissiveSource);
	vs.vertexColors[0] = draw.vertexHasColor1;
	vs.vertexColors[1] = draw.vertexHasColor2;
	vs.fog[0] = draw.fogStart;
	vs.fog[1] = draw.fogEnd;
	copy3(vs.sceneAmbient, draw.lights.sceneAmbient, 1.0f);
	copy3(vs.materialAmbient, m.ambient, 1.0f);
	copy3(vs.materialDiffuse, m.diffuse, m.opacity);
	copy3(vs.materialSpecular, m.specular, m.shininess);
	copy3(vs.materialEmissive, m.emissive, 1.0f);
	for (uint32_t i = 0; i < uint32_t(vs.lighting[1]); ++i)
	{
		const RenderLight& l = draw.lights.lights[i];
		W3DLightConstants& o = vs.lights[i];
		o.kindRange[0] = float(int32_t(l.kind));
		o.kindRange[1] = l.range;
		copy3(o.diffuse, l.diffuse, 1.0f);
		copy3(o.specular, l.specular, 1.0f);
		copy3(o.ambient, l.ambient, 1.0f);
		transformPoint(o.position, l.position, draw.view);
		// The shader wants the direction to the light, in camera space.
		transformDirection(o.direction, l.direction, draw.view);
		for (int j = 0; j < 3; ++j)
			o.direction[j] = -o.direction[j];
		copy3(o.attenuation, l.attenuation, 0.0f);
	}

	// Colour equation
	const bool texturing = field(bits, MASK_TEXTURING, SHIFT_TEXTURING) != 0;
	ps.shading[0] = int32_t(field(bits, MASK_PRIGRADIENT, SHIFT_PRIGRADIENT));
	ps.shading[1] = int32_t(field(bits, MASK_POSTDETAILCOLORFUNC, SHIFT_POSTDETAILCOLORFUNC));
	ps.shading[2] = int32_t(field(bits, MASK_POSTDETAILALPHAFUNC, SHIFT_POSTDETAILALPHAFUNC));
	ps.shading[3] = texturing;
	ps.flags[0] = draw.hasTexture[0];
	ps.flags[1] = draw.hasTexture[1];
	ps.trilinear[0] = draw.trilinear[0];
	ps.trilinear[1] = draw.trilinear[1];
	ps.flags[2] = specular;
	ps.coloring[0] = draw.coloring;
	ps.coloring[1] = ps.coloring[2] = ps.coloring[3] = 0;
	ps.textureFactor[0] = float((draw.textureFactor >> 16) & 0xff) / 255.0f;
	ps.textureFactor[1] = float((draw.textureFactor >> 8) & 0xff) / 255.0f;
	ps.textureFactor[2] = float(draw.textureFactor & 0xff) / 255.0f;
	ps.textureFactor[3] = float(draw.textureFactor >> 24) / 255.0f;
	ps.missingTexture[0] = ps.missingTexture[1] = ps.missingTexture[2] = 0.0f;
	ps.missingTexture[3] = draw.missingTextureAlpha;

	// Fog: only when the scene has fog and the material wants it. SCALE_FRAGMENT fogs
	// to black (for additive surfaces), WHITE to white.
	const uint32_t fogMode = field(bits, MASK_FOG, SHIFT_FOG);
	ps.flags[3] = draw.sceneFog && fogMode != FOG_DISABLE;
	uint32_t fogColor = draw.fogColor;
	if (fogMode == FOG_SCALE_FRAGMENT)
		fogColor = 0;
	else if (fogMode == FOG_WHITE)
		fogColor = 0xffffff;
	unpackColor(ps.fogColor, fogColor);

	for (int i = 0; i < 4; ++i)
		ps.bumpMatrix[i] = draw.bumpMatrix[i];
	ps.bumpLuminance[0] = draw.bumpLuminance[0];
	ps.bumpLuminance[1] = draw.bumpLuminance[1];
	ps.alphaReference[0] = float(draw.alphaReference) / 255.0f;
	ps.alphaReference[1] = draw.alphaTest8Bits ? 1.0f : 0.0f;
}

bool createW3DMaterialShaders(rhi::Device& device, W3DMaterialShaders& out)
{
	out.vertexShader = device.createShader({ rhi::ShaderStage::Vertex, { g_W3DMaterial_VS, sizeof(g_W3DMaterial_VS) }, "W3DMaterial_VS" });
	out.pixelShader = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS, sizeof(g_W3DMaterial_PS) }, "W3DMaterial_PS" });
	out.pixelShaderAlphaTest = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_AlphaTest, sizeof(g_W3DMaterial_PS_AlphaTest) }, "W3DMaterial_PS_AlphaTest" });
	out.pixelShaderGlowEmit[0] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowEmit, sizeof(g_W3DMaterial_PS_GlowEmit) }, "W3DMaterial_PS_GlowEmit" });
	out.pixelShaderGlowEmit[1] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowEmit_AlphaTest, sizeof(g_W3DMaterial_PS_GlowEmit_AlphaTest) }, "W3DMaterial_PS_GlowEmit_AlphaTest" });
	out.pixelShaderGlowBlock[0] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowBlock, sizeof(g_W3DMaterial_PS_GlowBlock) }, "W3DMaterial_PS_GlowBlock" });
	out.pixelShaderGlowBlock[1] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowBlock_AlphaTest, sizeof(g_W3DMaterial_PS_GlowBlock_AlphaTest) }, "W3DMaterial_PS_GlowBlock_AlphaTest" });
	out.pixelShaderGlowPremultiplied[0] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowPremultiplied, sizeof(g_W3DMaterial_PS_GlowPremultiplied) }, "W3DMaterial_PS_GlowPremultiplied" });
	out.pixelShaderGlowPremultiplied[1] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowPremultiplied_AlphaTest, sizeof(g_W3DMaterial_PS_GlowPremultiplied_AlphaTest) }, "W3DMaterial_PS_GlowPremultiplied_AlphaTest" });
	out.pixelShaderGlowEmissiveMap[0] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowEmissiveMap, sizeof(g_W3DMaterial_PS_GlowEmissiveMap) }, "W3DMaterial_PS_GlowEmissiveMap" });
	out.pixelShaderGlowEmissiveMap[1] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowEmissiveMap_AlphaTest, sizeof(g_W3DMaterial_PS_GlowEmissiveMap_AlphaTest) }, "W3DMaterial_PS_GlowEmissiveMap_AlphaTest" });
	out.vertexShaderLit = device.createShader({ rhi::ShaderStage::Vertex, { g_W3DMaterial_VS_Lit, sizeof(g_W3DMaterial_VS_Lit) }, "W3DMaterial_VS_Lit" });
	out.pixelShaderLit[0] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_Lit, sizeof(g_W3DMaterial_PS_Lit) }, "W3DMaterial_PS_Lit" });
	out.pixelShaderLit[1] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_AlphaTest_Lit, sizeof(g_W3DMaterial_PS_AlphaTest_Lit) }, "W3DMaterial_PS_AlphaTest_Lit" });
	out.pixelShaderNightLamps[0][0] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_NightLamps, sizeof(g_W3DMaterial_PS_NightLamps) }, "W3DMaterial_PS_NightLamps" });
	out.pixelShaderNightLamps[0][1] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_NightLamps_AlphaTest, sizeof(g_W3DMaterial_PS_NightLamps_AlphaTest) }, "W3DMaterial_PS_NightLamps_AlphaTest" });
	out.pixelShaderNightLamps[1][0] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_NightLamps_Lit, sizeof(g_W3DMaterial_PS_NightLamps_Lit) }, "W3DMaterial_PS_NightLamps_Lit" });
	out.pixelShaderNightLamps[1][1] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_NightLamps_AlphaTest_Lit, sizeof(g_W3DMaterial_PS_NightLamps_AlphaTest_Lit) }, "W3DMaterial_PS_NightLamps_AlphaTest_Lit" });
	out.pixelShaderWindows[0] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_Windows, sizeof(g_W3DMaterial_PS_Windows) }, "W3DMaterial_PS_Windows" });
	out.pixelShaderWindows[1] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_AlphaTest_Windows, sizeof(g_W3DMaterial_PS_AlphaTest_Windows) }, "W3DMaterial_PS_AlphaTest_Windows" });
	out.pixelShaderDetail[0] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_Detail, sizeof(g_W3DMaterial_PS_Detail) }, "W3DMaterial_PS_Detail" });
	out.pixelShaderDetail[1] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_AlphaTest_Detail, sizeof(g_W3DMaterial_PS_AlphaTest_Detail) }, "W3DMaterial_PS_AlphaTest_Detail" });
	out.pixelShaderGlowBlockLit[0] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowBlock_Lit, sizeof(g_W3DMaterial_PS_GlowBlock_Lit) }, "W3DMaterial_PS_GlowBlock_Lit" });
	out.pixelShaderGlowBlockLit[1] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowBlock_AlphaTest_Lit, sizeof(g_W3DMaterial_PS_GlowBlock_AlphaTest_Lit) }, "W3DMaterial_PS_GlowBlock_AlphaTest_Lit" });
	out.pixelShaderGlowEmissiveMapLit[0] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowEmissiveMap_Lit, sizeof(g_W3DMaterial_PS_GlowEmissiveMap_Lit) }, "W3DMaterial_PS_GlowEmissiveMap_Lit" });
	out.pixelShaderGlowEmissiveMapLit[1] = device.createShader({ rhi::ShaderStage::Pixel, { g_W3DMaterial_PS_GlowEmissiveMap_AlphaTest_Lit, sizeof(g_W3DMaterial_PS_GlowEmissiveMap_AlphaTest_Lit) }, "W3DMaterial_PS_GlowEmissiveMap_AlphaTest_Lit" });
	return out.vertexShader && out.pixelShader && out.pixelShaderAlphaTest
		&& out.vertexShaderLit && out.pixelShaderLit[0] && out.pixelShaderLit[1]
		&& out.pixelShaderNightLamps[0][0] && out.pixelShaderNightLamps[0][1] && out.pixelShaderNightLamps[1][0] && out.pixelShaderNightLamps[1][1]
		&& out.pixelShaderWindows[0] && out.pixelShaderWindows[1] && out.pixelShaderDetail[0] && out.pixelShaderDetail[1]
		&& out.pixelShaderGlowBlockLit[0] && out.pixelShaderGlowBlockLit[1]
		&& out.pixelShaderGlowEmissiveMapLit[0] && out.pixelShaderGlowEmissiveMapLit[1]
		&& out.pixelShaderGlowPremultiplied[0] && out.pixelShaderGlowPremultiplied[1]
		&& out.pixelShaderGlowEmissiveMap[0] && out.pixelShaderGlowEmissiveMap[1]
		&& out.pixelShaderGlowEmit[0] && out.pixelShaderGlowEmit[1] && out.pixelShaderGlowBlock[0] && out.pixelShaderGlowBlock[1];
}

} // namespace render
