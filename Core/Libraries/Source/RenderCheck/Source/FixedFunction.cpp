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

// FixedFunction.cpp
// Raw Direct3D 8 fixed-function state -> Direct3D 11 pipeline state and
// FixedFunction.hlsl constants. The behaviour follows the Direct3D 8 documentation;
// every case the game uses is compared with real Direct3D 8 in materialtest
// (scene "drawstates").

#include "RenderCheck/FixedFunction.h"

#include <bit>
#include <cstring>

namespace render
{

using namespace d3d8;

FixedFunctionState::FixedFunctionState()
{
	std::memset(renderStates, 0, sizeof(renderStates));
	std::memset(stageStates, 0, sizeof(stageStates));
	std::memset(textureMatrix, 0, sizeof(textureMatrix));

	// Render state defaults of a new Direct3D 8 device (with an automatic depth buffer)
	setRs(RS_ZENABLE, ZB_TRUE);
	setRs(RS_FILLMODE, FILL_SOLID);
	setRs(RS_SHADEMODE, SHADE_GOURAUD);
	setRs(RS_ZWRITEENABLE, 1);
	setRs(RS_SRCBLEND, BLEND_ONE);
	setRs(RS_DESTBLEND, BLEND_ZERO);
	setRs(RS_CULLMODE, CULL_CCW);
	setRs(RS_ZFUNC, CMP_LESSEQUAL);
	setRs(RS_ALPHAFUNC, CMP_ALWAYS);
	setRs(RS_FOGEND, std::bit_cast<uint32_t>(1.0f));
	setRs(RS_FOGDENSITY, std::bit_cast<uint32_t>(1.0f));
	setRs(RS_STENCILFAIL, STENCILOP_KEEP);
	setRs(RS_STENCILZFAIL, STENCILOP_KEEP);
	setRs(RS_STENCILPASS, STENCILOP_KEEP);
	setRs(RS_STENCILFUNC, CMP_ALWAYS);
	setRs(RS_STENCILMASK, 0xffffffff);
	setRs(RS_STENCILWRITEMASK, 0xffffffff);
	setRs(RS_TEXTUREFACTOR, 0xffffffff);
	setRs(RS_CLIPPING, 1);
	setRs(RS_LIGHTING, 1);
	setRs(RS_COLORVERTEX, 1);
	setRs(RS_LOCALVIEWER, 1);
	setRs(RS_DIFFUSEMATERIALSOURCE, MCS_COLOR1);
	setRs(RS_SPECULARMATERIALSOURCE, MCS_COLOR2);
	setRs(RS_AMBIENTMATERIALSOURCE, MCS_MATERIAL);
	setRs(RS_EMISSIVEMATERIALSOURCE, MCS_MATERIAL);
	setRs(RS_POINTSIZE, std::bit_cast<uint32_t>(1.0f));
	setRs(RS_COLORWRITEENABLE, COLORWRITE_ALL);
	setRs(RS_BLENDOP, BLENDOP_ADD);

	// Texture stage defaults: stage 0 modulates, all others are off
	for (uint32_t s = 0; s < FixedFunctionStages; ++s)
	{
		setTss(s, TSS_COLOROP, s == 0 ? uint32_t(StageOp::Modulate) : TOP_DISABLE);
		setTss(s, TSS_COLORARG1, TA_TEXTURE);
		setTss(s, TSS_COLORARG2, TA_CURRENT);
		setTss(s, TSS_ALPHAOP, s == 0 ? TOP_SELECTARG1 : TOP_DISABLE);
		setTss(s, TSS_ALPHAARG1, TA_TEXTURE);
		setTss(s, TSS_ALPHAARG2, TA_CURRENT);
		setTss(s, TSS_COLORARG0, TA_CURRENT);
		setTss(s, TSS_ALPHAARG0, TA_CURRENT);
		setTss(s, TSS_TEXCOORDINDEX, s);
		setTss(s, TSS_ADDRESSU, TADDRESS_WRAP);
		setTss(s, TSS_ADDRESSV, TADDRESS_WRAP);
		setTss(s, TSS_ADDRESSW, TADDRESS_WRAP);
		setTss(s, TSS_MAGFILTER, TEXF_POINT);
		setTss(s, TSS_MINFILTER, TEXF_POINT);
		setTss(s, TSS_MIPFILTER, TEXF_NONE);
		setTss(s, TSS_MAXANISOTROPY, 1);
		setTss(s, TSS_TEXTURETRANSFORMFLAGS, TTFF_DISABLE);
		for (int i = 0; i < 4; ++i)
			textureMatrix[s][i][i] = 1.0f;
	}
}

void FixedFunctionState::setTssFloat(uint32_t stage, d3d8::StageState state, float value)
{
	stageStates[stage][state] = std::bit_cast<uint32_t>(value);
}

float FixedFunctionState::tssFloat(uint32_t stage, d3d8::StageState state) const
{
	return std::bit_cast<float>(stageStates[stage][state]);
}

float FixedFunctionState::rsFloat(d3d8::RenderState state) const
{
	return std::bit_cast<float>(renderStates[state]);
}

namespace
{

rhi::BlendFactor blendFactor(uint32_t blend)
{
	switch (blend)
	{
	case BLEND_ZERO: return rhi::BlendFactor::Zero;
	case BLEND_ONE: return rhi::BlendFactor::One;
	case BLEND_SRCCOLOR: return rhi::BlendFactor::SrcColor;
	case BLEND_INVSRCCOLOR: return rhi::BlendFactor::InvSrcColor;
	case BLEND_SRCALPHA: return rhi::BlendFactor::SrcAlpha;
	case BLEND_INVSRCALPHA: return rhi::BlendFactor::InvSrcAlpha;
	case BLEND_DESTALPHA: return rhi::BlendFactor::DestAlpha;
	case BLEND_INVDESTALPHA: return rhi::BlendFactor::InvDestAlpha;
	case BLEND_DESTCOLOR: return rhi::BlendFactor::DestColor;
	case BLEND_INVDESTCOLOR: return rhi::BlendFactor::InvDestColor;
	case BLEND_SRCALPHASAT: return rhi::BlendFactor::SrcAlphaSaturate;
	default: return rhi::BlendFactor::One;
	}
}

/// D3D8 blends alpha with the colour factors; D3D11 needs the alpha form of them.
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

rhi::CompareFunc compareFunc(uint32_t cmp)
{
	// D3DCMPFUNC is 1-based, in the same order as rhi::CompareFunc
	return cmp >= 1 && cmp <= 8 ? static_cast<rhi::CompareFunc>(cmp - 1) : rhi::CompareFunc::Always;
}

rhi::StencilOp stencilOp(uint32_t op)
{
	// D3DSTENCILOP is 1-based, in the same order as rhi::StencilOp
	return op >= 1 && op <= 8 ? static_cast<rhi::StencilOp>(op - 1) : rhi::StencilOp::Keep;
}

void unpackColor(uint32_t argb, float out[4])
{
	out[0] = ((argb >> 16) & 0xff) / 255.0f;
	out[1] = ((argb >> 8) & 0xff) / 255.0f;
	out[2] = (argb & 0xff) / 255.0f;
	out[3] = ((argb >> 24) & 0xff) / 255.0f;
}

void storeStage(const FixedFunctionState& state, uint32_t stage, int32_t out[8])
{
	out[0] = int32_t(state.tss(stage, TSS_COLOROP));
	out[1] = int32_t(state.tss(stage, TSS_COLORARG1));
	out[2] = int32_t(state.tss(stage, TSS_COLORARG2));
	out[3] = int32_t(state.tss(stage, TSS_COLORARG0));
	out[4] = int32_t(state.tss(stage, TSS_ALPHAOP));
	out[5] = int32_t(state.tss(stage, TSS_ALPHAARG1));
	out[6] = int32_t(state.tss(stage, TSS_ALPHAARG2));
	out[7] = int32_t(state.tss(stage, TSS_ALPHAARG0));
}

/// Whether a texture operation reads the stage's texture: through the arguments it uses,
/// or implicitly (texture alpha blends, bump mapping).
bool readsTexture(uint32_t op, uint32_t arg1, uint32_t arg2, uint32_t arg0)
{
	auto isTexture = [](uint32_t arg) { return (arg & 0xf) == TA_TEXTURE; };
	switch (op)
	{
	case TOP_DISABLE: return false;
	case TOP_SELECTARG1: return isTexture(arg1);
	case TOP_SELECTARG2: return isTexture(arg2);
	case TOP_BLENDTEXTUREALPHA:
	case 15: // BLENDTEXTUREALPHAPM
	case 22: // BUMPENVMAP
	case 23: // BUMPENVMAPLUMINANCE
		return true;
	case TOP_MULTIPLYADD:
	case TOP_LERP: return isTexture(arg0) || isTexture(arg1) || isTexture(arg2);
	default: return isTexture(arg1) || isTexture(arg2);
	}
}

/// A stage without texture, as Direct3D 8 runs it (measured, materialtest --scene drawstates):
/// - the colour operation reads the texture: the stage is off, like COLOROP DISABLE
///   (stage 0: no texturing, the diffuse colour; the cascade ends there);
/// - only the alpha operation reads it: the texture reads colour 0 and alpha 0 on AMD, 1 on NVIDIA
///   (MaterialConstants::unboundTexture, render::missingTextureAlpha).
/// Arguments the operation does not use do not count.
void disableUntexturedStage(const FixedFunctionState& state, uint32_t stage, int32_t out[8])
{
	if (state.textureBound[stage])
		return;
	if (readsTexture(uint32_t(out[0]), uint32_t(out[1]), uint32_t(out[2]), uint32_t(out[3])))
		out[0] = TOP_DISABLE;
}

TextureStageCoords stageCoords(const FixedFunctionState& state, uint32_t stage)
{
	TextureStageCoords c;
	const uint32_t tci = state.tss(stage, TSS_TEXCOORDINDEX);
	c.uvIndex = tci & 0xffff;
	c.source = static_cast<TexCoordSource>((tci >> 16) & 0xff);
	const uint32_t ttf = state.tss(stage, TSS_TEXTURETRANSFORMFLAGS);
	c.transform.count = ttf & 0xff;
	c.transform.projected = (ttf & TTFF_PROJECTED) != 0;
	std::memcpy(c.matrix, state.textureMatrix[stage], sizeof(c.matrix));
	return c;
}

rhi::AddressMode addressMode(uint32_t mode)
{
	switch (mode)
	{
	case TADDRESS_MIRROR: return rhi::AddressMode::Mirror;
	case TADDRESS_CLAMP: return rhi::AddressMode::Clamp;
	case TADDRESS_BORDER: return rhi::AddressMode::Border;
	default: return rhi::AddressMode::Wrap;
	}
}

rhi::Filter filter(uint32_t f)
{
	if (f == TEXF_ANISOTROPIC) return rhi::Filter::Anisotropic;
	return f >= TEXF_LINEAR ? rhi::Filter::Linear : rhi::Filter::Point;
}

} // namespace

FixedFunctionPipeline pipelineFromFixedFunction(const FixedFunctionState& state, bool zbiasAsOnAmd)
{
	FixedFunctionPipeline out;
	MaterialPipelineState& p = out.state;

	// Blending. D3D8 has no separate alpha blend: the colour factors apply to alpha too.
	p.blend.enable = state.rs(RS_ALPHABLENDENABLE) != 0;
	rhi::BlendFactor sf = blendFactor(state.rs(RS_SRCBLEND));
	rhi::BlendFactor df = blendFactor(state.rs(RS_DESTBLEND));
	if (state.rs(RS_SRCBLEND) == BLEND_BOTHSRCALPHA)
	{
		sf = rhi::BlendFactor::SrcAlpha;
		df = rhi::BlendFactor::InvSrcAlpha;
	}
	else if (state.rs(RS_SRCBLEND) == BLEND_BOTHINVSRCALPHA)
	{
		sf = rhi::BlendFactor::InvSrcAlpha;
		df = rhi::BlendFactor::SrcAlpha;
	}
	p.blend.srcColor = sf;
	p.blend.dstColor = df;
	p.blend.srcAlpha = alphaFactor(sf);
	p.blend.dstAlpha = alphaFactor(df);
	const uint32_t blendOp = state.rs(RS_BLENDOP);
	p.blend.colorOp = blendOp >= 1 && blendOp <= 5 ? static_cast<rhi::BlendOp>(blendOp - 1) : rhi::BlendOp::Add;
	p.blend.alphaOp = p.blend.colorOp;
	p.blend.writeMask = static_cast<rhi::ColorWrite>(state.rs(RS_COLORWRITEENABLE) & COLORWRITE_ALL);

	// Depth
	p.depthStencil.depthTest = state.rs(RS_ZENABLE) != 0;
	p.depthStencil.depthWrite = state.rs(RS_ZWRITEENABLE) != 0;
	p.depthStencil.depthFunc = compareFunc(state.rs(RS_ZFUNC));

	// Stencil. D3D8 has one-sided stencil only: both faces get the same.
	p.depthStencil.stencilEnable = state.rs(RS_STENCILENABLE) != 0;
	p.depthStencil.stencilReadMask = uint8_t(state.rs(RS_STENCILMASK));
	p.depthStencil.stencilWriteMask = uint8_t(state.rs(RS_STENCILWRITEMASK));
	rhi::StencilFace face;
	face.fail = stencilOp(state.rs(RS_STENCILFAIL));
	face.depthFail = stencilOp(state.rs(RS_STENCILZFAIL));
	face.pass = stencilOp(state.rs(RS_STENCILPASS));
	face.func = compareFunc(state.rs(RS_STENCILFUNC));
	p.depthStencil.front = face;
	p.depthStencil.back = face;
	out.stencilRef = uint8_t(state.rs(RS_STENCILREF));

	// Culling. The vertex winding is that of Direct3D: counter-clockwise is the front
	// for D3DCULL_CW (cull clockwise), the other way round for D3DCULL_CCW.
	p.raster.frontCounterClockwise = true;
	switch (state.rs(RS_CULLMODE))
	{
	case CULL_NONE: p.raster.cull = rhi::CullMode::None; break;
	case CULL_CW: p.raster.cull = rhi::CullMode::Back; break;
	default: p.raster.cull = rhi::CullMode::Front; break;
	}
	p.raster.fill = state.rs(RS_FILLMODE) == FILL_WIREFRAME ? rhi::FillMode::Wireframe : rhi::FillMode::Solid;
	// D3DRS_ZBIAS (0..16, pulls towards the viewer), as measured on Direct3D 8 on this card (Render/W3DMaterial.h).
	p.raster.depthBias = render::zbiasDepthBias(state.rs(RS_ZBIAS), zbiasAsOnAmd);
	p.raster.slopeScaledDepthBias = render::zbiasSlopeScale(state.rs(RS_ZBIAS), zbiasAsOnAmd);
	out.flatShading = state.rs(RS_SHADEMODE) == SHADE_FLAT;
	return out;
}

uint32_t activeStageCount(const FixedFunctionState& state)
{
	uint32_t n = 0;
	while (n < FixedFunctionStages && state.tss(n, TSS_COLOROP) != TOP_DISABLE)
		++n;
	return n;
}

MaterialConstants materialConstantsFromFixedFunction(const FixedFunctionState& state, float missingTextureAlpha)
{
	MaterialConstants c = {};
	storeStage(state, 0, c.stage0);
	storeStage(state, 1, c.stage1);
	disableUntexturedStage(state, 0, c.stage0);
	disableUntexturedStage(state, 1, c.stage1);
	c.textureBound[0] = state.textureBound[0];
	c.textureBound[1] = state.textureBound[1];
	c.texturing = state.textureBound[0] || state.textureBound[1];

	if (state.rs(RS_ALPHATESTENABLE))
	{
		c.alphaFunc = int32_t(state.rs(RS_ALPHAFUNC));
		c.alphaRef = (state.rs(RS_ALPHAREF) & 0xff) / 255.0f;
	}

	// Vertex fog (the engine uses linear vertex fog; table fog is not used)
	c.fog = state.rs(RS_FOGENABLE) != 0 && (state.rs(RS_FOGVERTEXMODE) != FOG_NONE || state.rs(RS_FOGTABLEMODE) != FOG_NONE);
	unpackColor(state.rs(RS_FOGCOLOR), c.fogColor);
	c.fogColor[3] = 1.0f;
	c.specular = state.rs(RS_SPECULARENABLE) != 0;

	c.bumpMatrix[0] = state.tssFloat(0, TSS_BUMPENVMAT00);
	c.bumpMatrix[1] = state.tssFloat(0, TSS_BUMPENVMAT01);
	c.bumpMatrix[2] = state.tssFloat(0, TSS_BUMPENVMAT10);
	c.bumpMatrix[3] = state.tssFloat(0, TSS_BUMPENVMAT11);
	c.bumpLuminance[0] = state.tssFloat(0, TSS_BUMPENVLSCALE);
	c.bumpLuminance[1] = state.tssFloat(0, TSS_BUMPENVLOFFSET);

	unpackColor(state.rs(RS_TEXTUREFACTOR), c.textureFactor);
	// D3DTA_TEXTURE on a stage without texture, read by an alpha operation only (see
	// disableUntexturedStage): colour 0, alpha per card, measured on Direct3D 8 (materialtest, drawstates)
	c.unboundTexture[0] = c.unboundTexture[1] = c.unboundTexture[2] = 0.0f;
	c.unboundTexture[3] = missingTextureAlpha;
	return c;
}

TexCoordConstants texCoordConstantsFromFixedFunction(const FixedFunctionState& state, bool pretransformed)
{
	const TextureStageCoords stages[4] = { stageCoords(state, 0), stageCoords(state, 1), stageCoords(state, 2), stageCoords(state, 3) };
	return texCoordConstants(stages, pretransformed);
}

void applyLightingStates(const FixedFunctionState& state, VertexMaterial& material, LightingState& lighting)
{
	material.lighting = state.rs(RS_LIGHTING) != 0;
	// D3DRS_COLORVERTEX off: all colours come from the material
	const bool colorVertex = state.rs(RS_COLORVERTEX) != 0;
	auto source = [colorVertex](uint32_t v) {
		return colorVertex && v <= MCS_COLOR2 ? static_cast<ColorSource>(v) : ColorSource::Material;
	};
	material.diffuseSource = source(state.rs(RS_DIFFUSEMATERIALSOURCE));
	material.ambientSource = source(state.rs(RS_AMBIENTMATERIALSOURCE));
	material.emissiveSource = source(state.rs(RS_EMISSIVEMATERIALSOURCE));
	material.specularSource = source(state.rs(RS_SPECULARMATERIALSOURCE));
	lighting.globalAmbient = state.rs(RS_AMBIENT);
	lighting.normalizeNormals = state.rs(RS_NORMALIZENORMALS) != 0;
	lighting.localViewer = state.rs(RS_LOCALVIEWER) != 0;
}

rhi::SamplerDesc samplerFromFixedFunction(const FixedFunctionState& state, uint32_t stage)
{
	rhi::SamplerDesc sd;
	sd.filter = filter(state.tss(stage, TSS_MINFILTER));
	sd.separateMag = true;
	sd.magFilter = filter(state.tss(stage, TSS_MAGFILTER));
	const uint32_t mip = state.tss(stage, TSS_MIPFILTER);
	sd.mipFilter = mip == TEXF_NONE ? rhi::MipFilter::None : mip == TEXF_POINT ? rhi::MipFilter::Point : rhi::MipFilter::Linear;
	sd.addressU = addressMode(state.tss(stage, TSS_ADDRESSU));
	sd.addressV = addressMode(state.tss(stage, TSS_ADDRESSV));
	sd.addressW = addressMode(state.tss(stage, TSS_ADDRESSW));
	sd.maxAnisotropy = state.tss(stage, TSS_MAXANISOTROPY);
	sd.mipLodBias = state.tssFloat(stage, TSS_MIPMAPLODBIAS);
	unpackColor(state.tss(stage, TSS_BORDERCOLOR), sd.borderColor);
	return sd;
}

} // namespace render
