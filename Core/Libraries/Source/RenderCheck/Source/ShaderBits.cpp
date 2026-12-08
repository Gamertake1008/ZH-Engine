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
// Follows DX8Wrapper::Apply_Shader (WW3D2/dx8wrapper.cpp) step by step. All texture op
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

	// Texture stages, defaults as in DX8Wrapper::Apply_Shader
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
	// The engine's vertex formats have 2 components in every texture coordinate set.
	for (uint32_t set = 0; set < MaxTexCoordSets; ++set)
		out.texCoordSize[set] = 2;
}

} // namespace render
