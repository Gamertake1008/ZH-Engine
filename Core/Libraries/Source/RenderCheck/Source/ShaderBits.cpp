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

// ShaderBits.cpp
// Follows ShaderClass::Apply() (WW3D2/shader.cpp) step by step. All texture op
// capabilities are assumed present (true for every Direct3D 11 GPU), which is
// the branch the original code takes on such hardware. The 3dfx Voodoo3 path
// and N-patches are not reproduced: no current hardware has them.

#include "RenderCheck/ShaderBits.h"
#include "Render/VertexFormat.h"

// fxc output declares the bytecode as `const BYTE[]`.
using BYTE = unsigned char;
#include "g_FixedFunction_VS.h"
#include "g_FixedFunction_PS.h"
#include "g_FixedFunction_PS_Flat.h"

namespace render
{
namespace
{

using namespace sb;

// srcBlendLUT / dstBlendLUT of shader.cpp. Note entry 3 of the source table:
// SRCBLEND_ONE_MINUS_SRC_ALPHA really is DESTCOLOR in the original.
constexpr rhi::BlendFactor SrcBlendTable[SRCBLEND_MAX] = {
	rhi::BlendFactor::Zero, rhi::BlendFactor::One, rhi::BlendFactor::SrcAlpha, rhi::BlendFactor::DestColor,
};
constexpr rhi::BlendFactor DstBlendTable[DSTBLEND_MAX] = {
	rhi::BlendFactor::Zero, rhi::BlendFactor::One, rhi::BlendFactor::SrcColor,
	rhi::BlendFactor::InvSrcColor, rhi::BlendFactor::SrcAlpha, rhi::BlendFactor::InvSrcAlpha,
};

/// D3D8 has no separate alpha blend: the colour factors also apply to the alpha
/// channel. D3D11 does not accept *Color factors for alpha, so use the alpha equivalent.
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

struct Stage
{
	StageOp colorOp;
	StageArg colorArg1, colorArg2;
	StageOp alphaOp;
	StageArg alphaArg1, alphaArg2;

	void store(int32_t out[8]) const
	{
		out[0] = int32_t(colorOp);
		out[1] = int32_t(colorArg1);
		out[2] = int32_t(colorArg2);
		out[3] = int32_t(StageArg::Current); // D3DTSS_COLORARG0 default, unused by these ops
		out[4] = int32_t(alphaOp);
		out[5] = int32_t(alphaArg1);
		out[6] = int32_t(alphaArg2);
		out[7] = int32_t(StageArg::Current);
	}
};

void setColor(Stage& s, StageOp op, StageArg a1, StageArg a2)
{
	s.colorOp = op;
	s.colorArg1 = a1;
	s.colorArg2 = a2;
}

void setAlpha(Stage& s, StageOp op, StageArg a1, StageArg a2)
{
	s.alphaOp = op;
	s.alphaArg1 = a1;
	s.alphaArg2 = a2;
}

} // namespace

MaterialPipelineState pipelineStateFromShaderBits(uint32_t bits, bool invertCulling)
{
	MaterialPipelineState state;

	// Blending. A disabled colour mask is done with ZERO/ONE blending, as in the original.
	const bool colorWrite = field(bits, MASK_COLORMASK, SHIFT_COLORMASK) != 0;
	rhi::BlendFactor sf = rhi::BlendFactor::Zero;
	rhi::BlendFactor df = rhi::BlendFactor::One;
	if (colorWrite)
	{
		const uint32_t src = field(bits, MASK_SRCBLEND, SHIFT_SRCBLEND);
		const uint32_t dst = field(bits, MASK_DSTBLEND, SHIFT_DSTBLEND);
		sf = src < SRCBLEND_MAX ? SrcBlendTable[src] : rhi::BlendFactor::One;
		df = dst < DSTBLEND_MAX ? DstBlendTable[dst] : rhi::BlendFactor::Zero;
	}
	state.blend.enable = sf != rhi::BlendFactor::One || df != rhi::BlendFactor::Zero;
	state.blend.srcColor = sf;
	state.blend.dstColor = df;
	state.blend.srcAlpha = alphaFactor(sf);
	state.blend.dstAlpha = alphaFactor(df);

	// Depth: the ShaderClass enum is D3DCMPFUNC - 1, which is exactly rhi::CompareFunc.
	state.depthStencil.depthTest = true;
	state.depthStencil.depthWrite = field(bits, MASK_DEPTHMASK, SHIFT_DEPTHMASK) != 0;
	state.depthStencil.depthFunc = static_cast<rhi::CompareFunc>(field(bits, MASK_DEPTHCOMPARE, SHIFT_DEPTHCOMPARE));

	// Culling: the engine culls clockwise triangles (D3DCULL_CW), i.e. counter-clockwise is the front.
	// Invert_Backface_Culling switches to D3DCULL_CCW.
	const bool cull = field(bits, MASK_CULLMODE, SHIFT_CULLMODE) != 0;
	state.raster.cull = cull ? rhi::CullMode::Back : rhi::CullMode::None;
	state.raster.frontCounterClockwise = !invertCulling;
	return state;
}

MaterialConstants materialConstantsFromShaderBits(uint32_t bits, const MaterialGlobals& globals, const BumpEnvironment& bump)
{
	MaterialConstants c = {};

	// Alpha test
	if (field(bits, MASK_ALPHATEST, SHIFT_ALPHATEST))
	{
		c.alphaFunc = 7; // D3DCMP_GREATEREQUAL
		c.alphaRef = AlphaTestReference / 255.0f;
	}

	// Fog
	const uint32_t fog = field(bits, MASK_FOG, SHIFT_FOG);
	uint32_t fogColor = globals.fogColor;
	if (globals.fogEnabled && fog != FOG_DISABLE)
	{
		c.fog = 1;
		if (fog == FOG_SCALE_FRAGMENT)
			fogColor = 0;
		else if (fog == FOG_WHITE)
			fogColor = 0xffffff;
	}
	c.fogColor[0] = ((fogColor >> 16) & 0xff) / 255.0f;
	c.fogColor[1] = ((fogColor >> 8) & 0xff) / 255.0f;
	c.fogColor[2] = (fogColor & 0xff) / 255.0f;
	c.fogColor[3] = 1.0f;

	c.specular = field(bits, MASK_SECGRADIENT, SHIFT_SECGRADIENT) != 0;

	// Texture stages, defaults as in ShaderClass::Apply
	Stage pri = { StageOp::SelectArg1, StageArg::Diffuse, StageArg::Diffuse, StageOp::SelectArg1, StageArg::Diffuse, StageArg::Diffuse };
	Stage sec = { StageOp::Disable, StageArg::Texture, StageArg::Current, StageOp::Disable, StageArg::Texture, StageArg::Current };

	const bool texturing = field(bits, MASK_TEXTURING, SHIFT_TEXTURING) != 0;
	c.texturing = texturing;
	const uint32_t gradient = field(bits, MASK_PRIGRADIENT, SHIFT_PRIGRADIENT);
	if (texturing)
	{
		switch (gradient)
		{
		case GRADIENT_DISABLE:
			setColor(pri, StageOp::SelectArg1, StageArg::Texture, StageArg::Current);
			setAlpha(pri, StageOp::SelectArg1, StageArg::Texture, StageArg::Current);
			break;
		default:
		case GRADIENT_MODULATE:
			setColor(pri, StageOp::Modulate, StageArg::Texture, StageArg::Diffuse);
			setAlpha(pri, StageOp::Modulate, StageArg::Texture, StageArg::Diffuse);
			break;
		case GRADIENT_ADD:
			setColor(pri, StageOp::Add, StageArg::Texture, StageArg::Diffuse);
			setAlpha(pri, StageOp::Modulate, StageArg::Texture, StageArg::Diffuse);
			break;
		case GRADIENT_BUMPENVMAP:
			setColor(pri, StageOp::BumpEnvMap, StageArg::Texture, StageArg::Diffuse);
			setAlpha(pri, StageOp::Disable, StageArg::Texture, StageArg::Current);
			break;
		case GRADIENT_BUMPENVMAPLUMINANCE:
			setColor(pri, StageOp::BumpEnvMapLuminance, StageArg::Texture, StageArg::Diffuse);
			setAlpha(pri, StageOp::Disable, StageArg::Texture, StageArg::Current);
			break;
		case GRADIENT_MODULATE2X:
			setColor(pri, StageOp::Modulate2x, StageArg::Texture, StageArg::Diffuse);
			setAlpha(pri, StageOp::Modulate, StageArg::Texture, StageArg::Diffuse);
			break;
		}

		switch (field(bits, MASK_POSTDETAILCOLORFUNC, SHIFT_POSTDETAILCOLORFUNC))
		{
		default:
		case DETAILCOLOR_DISABLE: break;
		case DETAILCOLOR_DETAIL: setColor(sec, StageOp::SelectArg1, StageArg::Texture, StageArg::Current); break;
		case DETAILCOLOR_SCALE: setColor(sec, StageOp::Modulate, StageArg::Texture, StageArg::Current); break;
		case DETAILCOLOR_INVSCALE: setColor(sec, StageOp::AddSmooth, StageArg::Texture, StageArg::Current); break;
		case DETAILCOLOR_ADD: setColor(sec, StageOp::Add, StageArg::Texture, StageArg::Current); break;
		case DETAILCOLOR_SUB: setColor(sec, StageOp::Subtract, StageArg::Texture, StageArg::Current); break;
		case DETAILCOLOR_SUBR: setColor(sec, StageOp::Subtract, StageArg::Current, StageArg::Texture); break;
		case DETAILCOLOR_BLEND: setColor(sec, StageOp::BlendTextureAlpha, StageArg::Texture, StageArg::Current); break;
		case DETAILCOLOR_DETAILBLEND: setColor(sec, StageOp::BlendCurrentAlpha, StageArg::Texture, StageArg::Current); break;
		case DETAILCOLOR_ADDSIGNED: setColor(sec, StageOp::AddSigned, StageArg::Texture, StageArg::Current); break;
		case DETAILCOLOR_ADDSIGNED2X: setColor(sec, StageOp::AddSigned2x, StageArg::Texture, StageArg::Current); break;
		case DETAILCOLOR_SCALE2X: setColor(sec, StageOp::Modulate2x, StageArg::Texture, StageArg::Current); break;
		case DETAILCOLOR_MODALPHAADDCOLOR: setColor(sec, StageOp::ModulateAlphaAddColor, StageArg::Current, StageArg::Texture); break;
		}
		switch (field(bits, MASK_POSTDETAILALPHAFUNC, SHIFT_POSTDETAILALPHAFUNC))
		{
		default:
		case DETAILALPHA_DISABLE: break;
		case DETAILALPHA_DETAIL: setAlpha(sec, StageOp::SelectArg1, StageArg::Texture, StageArg::Current); break;
		case DETAILALPHA_SCALE: setAlpha(sec, StageOp::Modulate, StageArg::Texture, StageArg::Current); break;
		case DETAILALPHA_INVSCALE: setAlpha(sec, StageOp::AddSmooth, StageArg::Texture, StageArg::Current); break;
		}
		// Colour enabled and alpha disabled: pass alpha through, and the other way round.
		if (sec.colorOp != StageOp::Disable && sec.alphaOp == StageOp::Disable)
		{
			sec.alphaOp = StageOp::SelectArg2;
			sec.alphaArg2 = StageArg::Current;
		}
		else if (sec.colorOp == StageOp::Disable && sec.alphaOp != StageOp::Disable)
		{
			sec.colorOp = StageOp::SelectArg2;
			sec.colorArg2 = StageArg::Current;
		}
	}
	else
	{
		switch (gradient)
		{
		case GRADIENT_DISABLE:
			setColor(pri, StageOp::Disable, StageArg::Texture, StageArg::Current);
			setAlpha(pri, StageOp::Disable, StageArg::Texture, StageArg::Current);
			break;
		default:
		case GRADIENT_MODULATE:
		case GRADIENT_ADD:
			setColor(pri, StageOp::SelectArg2, StageArg::Texture, StageArg::Diffuse);
			setAlpha(pri, StageOp::SelectArg2, StageArg::Texture, StageArg::Diffuse);
			break;
		}
	}

	pri.store(c.stage0);
	sec.store(c.stage1);
	// The ShaderClass path binds a texture wherever it reads one.
	c.textureBound[0] = c.textureBound[1] = 1;

	for (int i = 0; i < 4; ++i)
		c.bumpMatrix[i] = bump.matrix[i];
	c.bumpLuminance[0] = bump.luminanceScale;
	c.bumpLuminance[1] = bump.luminanceOffset;
	return c;
}

bool createMaterialShaders(rhi::Device& device, MaterialShaders& out)
{
	out.vertexShader = device.createShader({ rhi::ShaderStage::Vertex, { g_FixedFunction_VS, sizeof(g_FixedFunction_VS) }, "FixedFunction_VS" });
	out.pixelShader = device.createShader({ rhi::ShaderStage::Pixel, { g_FixedFunction_PS, sizeof(g_FixedFunction_PS) }, "FixedFunction_PS" });
	out.pixelShaderFlat = device.createShader({ rhi::ShaderStage::Pixel, { g_FixedFunction_PS_Flat, sizeof(g_FixedFunction_PS_Flat) }, "FixedFunction_PS_Flat" });
	return out.vertexShader && out.pixelShader && out.pixelShaderFlat;
}

void setViewport(MaterialTransform& out, float x, float y, float width, float height, bool d3d8PixelCenters)
{
	out.viewport[0] = x;
	out.viewport[1] = y;
	out.viewport[2] = width;
	out.viewport[3] = height;
	out.d3d8PixelCenters = d3d8PixelCenters;
}

void setVertexFormat(MaterialTransform& out, const VertexFormat& format)
{
	out.pretransformed = format.pretransformed;
	for (uint32_t set = 0; set < MaxTexCoordSets; ++set)
		out.texCoordSize[set] = int32_t(set < format.texCoordSets ? format.texCoordSize[set] : 2);
}

} // namespace render
