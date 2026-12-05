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

// LegacyShader.cpp
// Direct3D 8 shader bytecode -> HLSL. Token layout and instruction behaviour follow
// d3d8types.h and the Direct3D 8 shader reference; every shader of the game is
// compared with real Direct3D 8 in materialtest (scene "shaders").

#include "RenderCheck/LegacyShader.h"
#include "RenderCheck/FixedFunction.h"

#include <bit>
#include <cstdio>
#include <cstring>
#include <map>

namespace render
{

namespace
{

// Opcodes (D3DSHADER_INSTRUCTION_OPCODE_TYPE)
enum Opcode : uint32_t
{
	OP_NOP = 0, OP_MOV, OP_ADD, OP_SUB, OP_MAD, OP_MUL, OP_RCP, OP_RSQ, OP_DP3, OP_DP4, OP_MIN, OP_MAX, OP_SLT, OP_SGE,
	OP_EXP, OP_LOG, OP_LIT, OP_DST, OP_LRP, OP_FRC, OP_M4x4, OP_M4x3, OP_M3x4, OP_M3x3, OP_M3x2,
	OP_TEXCOORD = 64, OP_TEXKILL, OP_TEX, OP_TEXBEM, OP_TEXBEML, OP_TEXREG2AR, OP_TEXREG2GB, OP_TEXM3x2PAD, OP_TEXM3x2TEX,
	OP_TEXM3x3PAD, OP_TEXM3x3TEX, OP_TEXM3x3DIFF, OP_TEXM3x3SPEC, OP_TEXM3x3VSPEC, OP_EXPP, OP_LOGP, OP_CND, OP_DEF,
	OP_TEXREG2RGB, OP_TEXDP3TEX, OP_TEXM3x2DEPTH, OP_TEXDP3, OP_TEXM3x3, OP_TEXDEPTH, OP_CMP, OP_BEM,
	OP_PHASE = 0xFFFD, OP_COMMENT = 0xFFFE, OP_END = 0xFFFF,
};

// Register types (D3DSHADER_PARAM_REGISTER_TYPE)
enum RegType : uint32_t { REG_TEMP = 0, REG_INPUT, REG_CONST, REG_TEXTURE_OR_ADDR, REG_RASTOUT, REG_ATTROUT, REG_TEXCRDOUT };

constexpr uint32_t CoIssue = 0x40000000;
constexpr uint32_t RelativeAddress = 1u << 13;

// D3DVSD declaration
constexpr uint32_t VSD_STREAM = 1, VSD_STREAMDATA = 2, VSD_TESSELLATOR = 3, VSD_CONSTMEM = 4, VSD_EXT = 5, VSD_END = 7;
enum VsdType : uint32_t { VSDT_FLOAT1 = 0, VSDT_FLOAT2, VSDT_FLOAT3, VSDT_FLOAT4, VSDT_D3DCOLOR, VSDT_UBYTE4, VSDT_SHORT2, VSDT_SHORT4 };

struct Param
{
	uint32_t token = 0;
	uint32_t number() const { return token & 0x7ff; }
	uint32_t type() const { return (token >> 28) & 7; }
	bool relative() const { return (token & RelativeAddress) != 0; }
	uint32_t writeMask() const { return (token >> 16) & 0xf; }
	bool saturate() const { return ((token >> 20) & 0xf) & 1; }
	int32_t shift() const { const int32_t s = int32_t((token >> 24) & 0xf); return s >= 8 ? s - 16 : s; }
	uint32_t swizzle() const { return (token >> 16) & 0xff; }
	uint32_t sourceModifier() const { return (token >> 24) & 0xf; }
};

struct Instruction
{
	uint32_t opcode = 0;
	bool coIssue = false;
	std::vector<Param> params;
	float defValue[4] = {};
};

bool parse(std::span<const uint32_t> code, uint32_t& version, std::vector<Instruction>& out, std::string& error)
{
	if (code.empty())
	{
		error = "leerer Shader";
		return false;
	}
	version = code[0];
	size_t i = 1;
	while (i < code.size())
	{
		const uint32_t token = code[i];
		const uint32_t opcode = token & 0xffff;
		if (opcode == OP_END)
			return true;
		if (opcode == OP_COMMENT)
		{
			i += 1 + ((token >> 16) & 0x7fff);
			continue;
		}
		Instruction ins;
		ins.opcode = opcode;
		ins.coIssue = (token & CoIssue) != 0;
		++i;
		if (opcode == OP_DEF)
		{
			if (i + 5 > code.size())
				break;
			ins.params.push_back({ code[i] });
			for (int k = 0; k < 4; ++k)
				ins.defValue[k] = std::bit_cast<float>(code[i + 1 + k]);
			i += 5;
		}
		else
		{
			while (i < code.size() && (code[i] & 0x80000000))
				ins.params.push_back({ code[i++] });
		}
		out.push_back(std::move(ins));
	}
	error = "Shader ohne Ende-Token";
	return false;
}

const char* const Components = "xyzw";

std::string swizzleText(uint32_t swizzle)
{
	if (swizzle == 0xe4)
		return {};
	std::string s = ".";
	for (int i = 0; i < 4; ++i)
		s += Components[(swizzle >> (2 * i)) & 3];
	return s;
}

std::string maskText(uint32_t mask)
{
	std::string s;
	for (int i = 0; i < 4; ++i)
		if (mask & (1u << i))
			s += Components[i];
	return s;
}

std::string number(float v)
{
	char buffer[48];
	std::snprintf(buffer, sizeof(buffer), "asfloat(0x%08Xu)", std::bit_cast<uint32_t>(v));
	return buffer;
}

class Translator
{
public:
	Translator(bool pixel, uint32_t version) : m_pixel(pixel), m_version(version) {}

	std::string error;
	std::map<uint32_t, std::string> defined; // def cN (pixel shaders)

	/// Register name of a source or destination parameter.
	bool registerName(const Param& p, bool destination, std::string& out)
	{
		const uint32_t n = p.number();
		switch (p.type())
		{
		case REG_TEMP:
			out = "r" + std::to_string(n);
			return n < (m_pixel ? 2u : 12u) || fail("Temp-Register r" + std::to_string(n));
		case REG_INPUT:
			out = "v" + std::to_string(n);
			if (m_pixel && n > 1)
				return fail("Farbregister v" + std::to_string(n));
			m_inputsRead |= 1u << n;
			return n < 16 || fail("Eingaberegister v" + std::to_string(n));
		case REG_CONST:
			if (destination)
				return fail("Konstante als Ziel");
			if (p.relative())
			{
				out = "constant(a0 + " + std::to_string(n) + ")";
				return true;
			}
			if (auto it = defined.find(n); it != defined.end())
			{
				out = it->second;
				return true;
			}
			out = "c[" + std::to_string(n) + "]";
			return n < (m_pixel ? LegacyPixelConstantCount : LegacyVertexConstantCount) || fail("Konstante c" + std::to_string(n));
		case REG_TEXTURE_OR_ADDR:
			if (m_pixel)
			{
				out = "t" + std::to_string(n);
				return n < LegacyPixelTextures || fail("Texturregister t" + std::to_string(n));
			}
			out = "a0f";
			return true;
		case REG_RASTOUT:
			if (n == 0) out = "oPos";
			else if (n == 1) out = "oFog";
			else out = "oPts";
			return true;
		case REG_ATTROUT:
			out = "oD" + std::to_string(n);
			return n < 2 || fail("Farbausgabe oD" + std::to_string(n));
		case REG_TEXCRDOUT:
			out = "oT" + std::to_string(n);
			return n < 8 || fail("Texturausgabe oT" + std::to_string(n));
		}
		return fail("Registertyp " + std::to_string(p.type()));
	}

	/// Source operand with swizzle and modifier, as float4.
	bool source(const Param& p, std::string& out)
	{
		std::string reg;
		if (!registerName(p, false, reg))
			return false;
		uint32_t swizzle = p.swizzle();
		std::string v = reg + swizzleText(swizzle);
		if (p.type() == REG_TEXTURE_OR_ADDR && !m_pixel)
			v = "float4(a0f, a0f, a0f, a0f)";
		switch (p.sourceModifier())
		{
		case 0: out = v; break;
		case 1: out = "(-" + v + ")"; break;
		case 2: out = "(" + v + " - 0.5f)"; break;
		case 3: out = "(-(" + v + " - 0.5f))"; break;
		case 4: out = "(2.0f * " + v + " - 1.0f)"; break;
		case 5: out = "(-(2.0f * " + v + " - 1.0f))"; break;
		case 6: out = "(1.0f - " + v + ")"; break;
		case 7: out = "(2.0f * " + v + ")"; break;
		case 8: out = "(-2.0f * " + v + ")"; break;
		default: return fail("Quellmodifikator " + std::to_string(p.sourceModifier()));
		}
		return true;
	}

	/// Scalar source of rcp/rsq/exp/log: the replicated component, .w without swizzle.
	bool scalar(const Param& p, std::string& out)
	{
		Param q = p;
		if (q.swizzle() == 0xe4)
			q.token = (q.token & ~(0xffu << 16)) | (0xffu << 16); // .wwww
		std::string v;
		if (!source(q, v))
			return false;
		out = v + ".x";
		return true;
	}

	/// Assignment of `value` (float4) to the destination with mask, shift and saturate.
	bool assign(const Param& d, const std::string& value, std::string& out)
	{
		std::string reg;
		if (!registerName(d, true, reg))
			return false;
		std::string v = value;
		if (const int32_t shift = d.shift())
		{
			const float scale = shift > 0 ? float(1 << shift) : 1.0f / float(1 << -shift);
			v = "(" + v + ") * " + number(scale);
		}
		if (d.saturate())
			v = "saturate(" + v + ")";
		uint32_t mask = d.writeMask();
		if (d.type() == REG_TEXTURE_OR_ADDR && !m_pixel)
		{
			out = "a0f = (" + v + ").x; a0 = int(floor(a0f));";
			return true;
		}
		if (d.type() == REG_RASTOUT && d.number() != 0)
		{
			out = reg + " = (" + v + ").x;";
			return true;
		}
		if (mask == 0xf)
			out = reg + " = " + v + ";";
		else
			out = reg + "." + maskText(mask) + " = (" + v + ")." + maskText(mask) + ";";
		return true;
	}

	/// One instruction: `compute` evaluates it into _value (reading the registers as
	/// they are), `store` writes it. Co-issued pairs compute both before storing.
	bool instruction(const Instruction& ins, size_t index, std::string& compute, std::string& store)
	{
		const std::string value = "_i" + std::to_string(index);
		auto src = [&](size_t k, std::string& s) { return k < ins.params.size() && source(ins.params[k], s); };
		auto need = [&](size_t n) { return ins.params.size() >= n || fail("zu wenige Parameter"); };
		std::string s0, s1, s2, e;
		const uint32_t op = ins.opcode;

		if (m_pixel && op >= OP_TEXCOORD && op != OP_CND && op != OP_DEF && op != OP_CMP && op != OP_PHASE)
			return textureInstruction(ins, compute);

		switch (op)
		{
		case OP_NOP: return true;
		case OP_DEF: return true; // collected before
		case OP_MOV: if (!need(2) || !src(1, s0)) return false; e = s0; break;
		case OP_ADD: if (!need(3) || !src(1, s0) || !src(2, s1)) return false; e = s0 + " + " + s1; break;
		case OP_SUB: if (!need(3) || !src(1, s0) || !src(2, s1)) return false; e = s0 + " - " + s1; break;
		case OP_MUL: if (!need(3) || !src(1, s0) || !src(2, s1)) return false; e = s0 + " * " + s1; break;
		case OP_MAD: if (!need(4) || !src(1, s0) || !src(2, s1) || !src(3, s2)) return false; e = s0 + " * " + s1 + " + " + s2; break;
		case OP_LRP: if (!need(4) || !src(1, s0) || !src(2, s1) || !src(3, s2)) return false; e = "lerp(" + s2 + ", " + s1 + ", " + s0 + ")"; break;
		case OP_DP3: if (!need(3) || !src(1, s0) || !src(2, s1)) return false; e = "dot((" + s0 + ").xyz, (" + s1 + ").xyz).xxxx"; break;
		case OP_DP4: if (!need(3) || !src(1, s0) || !src(2, s1)) return false; e = "dot(" + s0 + ", " + s1 + ").xxxx"; break;
		case OP_MIN: if (!need(3) || !src(1, s0) || !src(2, s1)) return false; e = "min(" + s0 + ", " + s1 + ")"; break;
		case OP_MAX: if (!need(3) || !src(1, s0) || !src(2, s1)) return false; e = "max(" + s0 + ", " + s1 + ")"; break;
		case OP_SLT: if (!need(3) || !src(1, s0) || !src(2, s1)) return false; e = "float4((" + s0 + ") < (" + s1 + "))"; break;
		case OP_SGE: if (!need(3) || !src(1, s0) || !src(2, s1)) return false; e = "float4((" + s0 + ") >= (" + s1 + "))"; break;
		case OP_FRC: if (!need(2) || !src(1, s0)) return false; e = "frac(" + s0 + ")"; break;
		case OP_RCP:
			if (!need(2) || !scalar(ins.params[1], s0)) return false;
			e = "rcpD3D(" + s0 + ").xxxx";
			break;
		case OP_RSQ:
			if (!need(2) || !scalar(ins.params[1], s0)) return false;
			e = "rsqD3D(" + s0 + ").xxxx";
			break;
		case OP_EXP:
			if (!need(2) || !scalar(ins.params[1], s0)) return false;
			e = "exp2(" + s0 + ").xxxx";
			break;
		case OP_LOG:
			if (!need(2) || !scalar(ins.params[1], s0)) return false;
			e = "logD3D(" + s0 + ").xxxx";
			break;
		case OP_EXPP:
			if (!need(2) || !scalar(ins.params[1], s0)) return false;
			e = "float4(exp2(floor(" + s0 + ")), frac(" + s0 + "), exp2(" + s0 + "), 1.0f)";
			break;
		case OP_LOGP:
			if (!need(2) || !scalar(ins.params[1], s0)) return false;
			e = "logD3D(" + s0 + ").xxxx";
			break;
		case OP_LIT: if (!need(2) || !src(1, s0)) return false; e = "litD3D(" + s0 + ")"; break;
		case OP_DST: if (!need(3) || !src(1, s0) || !src(2, s1)) return false; e = "float4(1.0f, (" + s0 + ").y * (" + s1 + ").y, (" + s0 + ").z, (" + s1 + ").w)"; break;
		case OP_CND:
			if (!need(4) || !src(1, s0) || !src(2, s1) || !src(3, s2)) return false;
			// ps.1.1-1.3: the condition is r0.a (replicated)
			e = "((" + s0 + ") > 0.5f ? (" + s1 + ") : (" + s2 + "))";
			break;
		case OP_CMP:
			if (!need(4) || !src(1, s0) || !src(2, s1) || !src(3, s2)) return false;
			e = "((" + s0 + ") >= 0.0f ? (" + s1 + ") : (" + s2 + "))";
			break;
		case OP_M4x4: case OP_M4x3: case OP_M3x4: case OP_M3x3: case OP_M3x2:
			return matrix(ins, value, compute, store);
		default:
			return fail("Befehl " + std::to_string(op));
		}
		compute = "const float4 " + value + " = " + e + ";";
		return assign(ins.params[0], value, store);
	}

	bool matrix(const Instruction& ins, const std::string& value, std::string& compute, std::string& store)
	{
		const uint32_t op = ins.opcode;
		const int rows = op == OP_M4x4 || op == OP_M3x4 ? 4 : op == OP_M3x2 ? 2 : 3;
		const bool four = op == OP_M4x4 || op == OP_M4x3;
		if (ins.params.size() < 3)
			return fail("zu wenige Parameter");
		std::string s0;
		if (!source(ins.params[1], s0))
			return false;
		compute = "float4 " + value + " = float4(0, 0, 0, 0);";
		for (int r = 0; r < rows; ++r)
		{
			Param row = ins.params[2];
			row.token = (row.token & ~0x7ffu) | ((row.number() + r) & 0x7ffu);
			std::string m;
			if (!source(row, m))
				return false;
			compute += std::string(" ") + value + "." + Components[r] + " = "
				+ (four ? "dot(" + s0 + ", " + m + ");" : "dot((" + s0 + ").xyz, (" + m + ").xyz);");
		}
		Param d = ins.params[0];
		const uint32_t mask = d.writeMask() & ((1u << rows) - 1);
		d.token = (d.token & ~(0xfu << 16)) | (mask << 16);
		return assign(d, value, store);
	}

	/// ps.1.x texture addressing instructions (tN is the destination and the stage).
	bool textureInstruction(const Instruction& ins, std::string& compute)
	{
		if (ins.params.empty() || ins.params[0].type() != REG_TEXTURE_OR_ADDR)
			return fail("Texturbefehl ohne Texturregister");
		const uint32_t n = ins.params[0].number();
		if (n >= LegacyPixelTextures)
			return fail("Texturregister t" + std::to_string(n));
		const std::string t = "t" + std::to_string(n), N = std::to_string(n);
		auto sourceTexture = [&](std::string& m) {
			if (ins.params.size() < 2 || ins.params[1].type() != REG_TEXTURE_OR_ADDR)
				return fail("Texturbefehl ohne Quellregister");
			m = "t" + std::to_string(ins.params[1].number());
			return true;
		};
		const std::string sample = "tex" + N + ".Sample(smp" + N + ", ";
		std::string m;
		switch (ins.opcode)
		{
		case OP_TEX:
			compute = t + " = " + sample + "project(" + N + ", uv" + N + "));";
			return true;
		case OP_TEXCOORD:
			compute = t + " = float4(saturate(uv" + N + ".xyz), 1.0f);";
			return true;
		case OP_TEXKILL:
			compute = "if (any(uv" + N + ".xyz < 0.0f)) discard;";
			return true;
		case OP_TEXBEM:
		case OP_TEXBEML:
			if (!sourceTexture(m))
				return false;
			// Measured on Direct3D 8: in pixel shaders u' = u + M00 du + M01 dv, v' = v + M10 du + M11 dv,
			// transposed compared to the fixed-function BUMPENVMAP (materialtest --scene shaders).
			compute = t + " = " + sample + "project(" + N + ", uv" + N + ") + float2(dot(" + m + ".xy, bumpMatrix[" + N + "].xy), dot(" + m
				+ ".xy, bumpMatrix[" + N + "].zw)));";
			if (ins.opcode == OP_TEXBEML)
				compute += " " + t + ".rgb *= saturate(" + m + ".b * bumpLuminance[" + N + "].x + bumpLuminance[" + N + "].y);";
			return true;
		case OP_TEXREG2AR:
			if (!sourceTexture(m))
				return false;
			compute = t + " = " + sample + m + ".wx);";
			return true;
		case OP_TEXREG2GB:
			if (!sourceTexture(m))
				return false;
			compute = t + " = " + sample + m + ".yz);";
			return true;
		default:
			return fail("Texturbefehl " + std::to_string(ins.opcode));
		}
	}

	uint32_t inputsRead() const { return m_inputsRead; }

private:
	bool fail(std::string message)
	{
		if (error.empty())
			error = std::move(message);
		return false;
	}

	bool m_pixel;
	uint32_t m_version;
	uint32_t m_inputsRead = 0;
};

const char* const VertexOutput = R"(struct VSOut
{
	float4 position : SV_Position;
	%INTERP%float4 diffuse  : COLOR0;
	%INTERP%float4 specular : COLOR1;
	float4 uv0      : TEXCOORD0;
	float4 uv1      : TEXCOORD1;
	float  fog      : FOG;
	float4 uv2      : TEXCOORD2;
	float4 uv3      : TEXCOORD3;
};
)";

const char* const PixelHeader = R"(cbuffer Legacy : register(b4)
{
	float4 c[8];
	float4 bumpMatrix[4];
	float4 bumpLuminance[4];
	int4 texStage[4];   // count, projected
	int alphaFunc;
	int fogEnable;
	float alphaRef;
	float legacyPad;
	float4 fogColor;
};
Texture2D tex0 : register(t0);
Texture2D tex1 : register(t1);
Texture2D tex2 : register(t2);
Texture2D tex3 : register(t3);
SamplerState smp0 : register(s0);
SamplerState smp1 : register(s1);
SamplerState smp2 : register(s2);
SamplerState smp3 : register(s3);

/// D3DTTFF_PROJECTED: divide by the last used component.
float2 project(int stage, float4 tc)
{
	const int4 s = texStage[stage];
	if (s.y == 0)
		return tc.xy;
	const float q = s.x == 4 ? tc.w : s.x == 3 ? tc.z : tc.y;
	return tc.xy / q;
}

bool alphaTestPasses(float alpha)
{
	if (alphaFunc == 1) return false;
	if (alphaFunc == 2) return alpha < alphaRef;
	if (alphaFunc == 3) return alpha == alphaRef;
	if (alphaFunc == 4) return alpha <= alphaRef;
	if (alphaFunc == 5) return alpha > alphaRef;
	if (alphaFunc == 6) return alpha != alphaRef;
	if (alphaFunc == 7) return alpha >= alphaRef;
	return true;
}
)";

const char* const VertexHeader = R"(cbuffer Legacy : register(b4)
{
	float4 c[96];
	float4 viewport;      // x, y, width, height in pixels
	int d3d8PixelCenters;
	int3 legacyPad;
};

float4 constant(int index)
{
	return index >= 0 && index < 96 ? c[index] : float4(0, 0, 0, 0);
}
float rcpD3D(float x) { return x == 1.0f ? 1.0f : 1.0f / x; }
float rsqD3D(float x) { const float a = abs(x); return a == 1.0f ? 1.0f : rsqrt(a); }
float logD3D(float x) { const float a = abs(x); return a != 0.0f ? log2(a) : -3.402823466e+38f; }
float4 litD3D(float4 s)
{
	float4 r = float4(1.0f, 0.0f, 0.0f, 1.0f);
	if (s.x > 0.0f)
	{
		r.y = s.x;
		const float p = clamp(s.w, -127.9961f, 127.9961f);
		if (s.y > 0.0f)
			r.z = pow(s.y, p);
	}
	return r;
}
)";

bool translatePixel(const std::vector<Instruction>& code, uint32_t version, bool flat, LegacyShader& out, std::string& error)
{
	Translator tr(true, version);
	for (const Instruction& ins : code)
		if (ins.opcode == OP_DEF)
		{
			const uint32_t n = ins.params[0].number();
			tr.defined[n] = "float4(" + number(ins.defValue[0]) + ", " + number(ins.defValue[1]) + ", " + number(ins.defValue[2]) + ", "
				+ number(ins.defValue[3]) + ")";
		}

	std::string body;
	for (size_t i = 0; i < code.size(); ++i)
	{
		std::string compute, store;
		if (!tr.instruction(code[i], i, compute, store))
		{
			error = tr.error;
			return false;
		}
		// co-issue: the next instruction reads the registers before this one writes
		if (i + 1 < code.size() && code[i + 1].coIssue)
		{
			std::string compute2, store2;
			if (!tr.instruction(code[i + 1], i + 1, compute2, store2))
			{
				error = tr.error;
				return false;
			}
			body += "\t" + compute + "\n\t" + compute2 + "\n\t" + store + "\n\t" + store2 + "\n";
			++i;
			continue;
		}
		body += "\t" + compute + "\n";
		if (!store.empty())
			body += "\t" + store + "\n";
	}

	std::string output = VertexOutput;
	output.replace(output.find("%INTERP%"), 8, flat ? "nointerpolation " : "");
	output.replace(output.find("%INTERP%"), 8, flat ? "nointerpolation " : "");
	out.hlsl = std::string(PixelHeader) + output + R"(
float4 main(VSOut input) : SV_Target
{
	const float4 v0 = input.diffuse;
	const float4 v1 = input.specular;
	const float4 uv0 = input.uv0, uv1 = input.uv1, uv2 = input.uv2, uv3 = input.uv3;
	float4 t0 = 0, t1 = 0, t2 = 0, t3 = 0;
	float4 r0 = 0, r1 = 0;
)" + body + R"(
	float4 result = r0;
	if (alphaFunc != 0 && !alphaTestPasses(result.a))
		discard;
	if (fogEnable != 0)
		result.rgb = lerp(fogColor.rgb, result.rgb, input.fog);
	return result;
}
)";
	out.profile = "ps_5_0";
	return true;
}

bool declarationLayout(const uint32_t* declaration, LegacyShader& out, uint32_t& inputMask, std::vector<std::string>& inputType,
	std::string& error)
{
	if (!declaration)
	{
		error = "Vertex-Shader ohne Deklaration";
		return false;
	}
	uint32_t stream = 0, offset = 0;
	inputType.assign(16, {});
	for (size_t i = 0; i < 256; ++i)
	{
		const uint32_t token = declaration[i];
		const uint32_t type = token >> 29;
		if (token == 0xffffffff || type == VSD_END)
			return true;
		switch (type)
		{
		case 0: break; // NOP
		case VSD_STREAM:
			stream = token & 0xf;
			offset = 0;
			out.streamCount = std::max(out.streamCount, stream + 1);
			break;
		case VSD_STREAMDATA:
			if (token & (1u << 28)) // skip
			{
				offset += ((token >> 16) & 0xf) * 4;
				break;
			}
			else
			{
				const uint32_t reg = token & 0x1f, dataType = (token >> 16) & 0xf;
				if (reg >= 16)
				{
					error = "Eingaberegister " + std::to_string(reg);
					return false;
				}
				rhi::VertexElement e;
				e.semantic = "V";
				e.semanticIndex = reg;
				e.slot = stream;
				e.offset = offset;
				uint32_t size = 0;
				switch (dataType)
				{
				case VSDT_FLOAT1: e.format = rhi::Format::R32_Float; size = 4; inputType[reg] = "float4"; break;
				case VSDT_FLOAT2: e.format = rhi::Format::R32G32_Float; size = 8; inputType[reg] = "float4"; break;
				case VSDT_FLOAT3: e.format = rhi::Format::R32G32B32_Float; size = 12; inputType[reg] = "float4"; break;
				case VSDT_FLOAT4: e.format = rhi::Format::R32G32B32A32_Float; size = 16; inputType[reg] = "float4"; break;
				case VSDT_D3DCOLOR: e.format = rhi::Format::B8G8R8A8_UNorm_Vertex; size = 4; inputType[reg] = "float4"; break;
				case VSDT_UBYTE4: e.format = rhi::Format::R8G8B8A8_UInt; size = 4; inputType[reg] = "uint4"; break;
				default:
					error = "Vertex-Datentyp " + std::to_string(dataType);
					return false;
				}
				out.inputLayout.push_back(e);
				inputMask |= 1u << reg;
				offset += size;
			}
			break;
		case VSD_CONSTMEM:
			i += ((token >> 25) & 0xf) * 4; // constants are loaded with SetVertexShaderConstant instead
			break;
		default:
			error = "Deklarations-Token " + std::to_string(type);
			return false;
		}
	}
	error = "Deklaration ohne Ende";
	return false;
}

bool translateVertex(const std::vector<Instruction>& code, uint32_t version, const uint32_t* declaration, LegacyShader& out,
	std::string& error)
{
	uint32_t inputMask = 0;
	std::vector<std::string> inputType;
	if (!declarationLayout(declaration, out, inputMask, inputType, error))
		return false;

	Translator tr(false, version);
	std::string body;
	for (size_t i = 0; i < code.size(); ++i)
	{
		std::string compute, store;
		if (!tr.instruction(code[i], i, compute, store))
		{
			error = tr.error;
			return false;
		}
		body += "\t" + compute + "\n\t" + store + "\n";
	}

	std::string inputs = "struct VSIn\n{\n";
	std::string load;
	for (uint32_t r = 0; r < 16; ++r)
	{
		const std::string v = "v" + std::to_string(r);
		if (inputMask & (1u << r))
		{
			inputs += "\t" + inputType[r] + " " + v + " : V" + std::to_string(r) + ";\n";
			load += "\tconst float4 " + v + " = float4(input." + v + ");\n";
		}
		else if (tr.inputsRead() & (1u << r))
			load += "\tconst float4 " + v + " = float4(0, 0, 0, 0);\n";
	}
	inputs += "};\n";

	std::string output = VertexOutput;
	output.replace(output.find("%INTERP%"), 8, "");
	output.replace(output.find("%INTERP%"), 8, "");
	out.hlsl = std::string(VertexHeader) + inputs + output + R"(
VSOut main(VSIn input)
{
)" + load + R"(	float4 r0 = 0, r1 = 0, r2 = 0, r3 = 0, r4 = 0, r5 = 0, r6 = 0, r7 = 0, r8 = 0, r9 = 0, r10 = 0, r11 = 0;
	int a0 = 0;
	float a0f = 0;
	float4 oPos = 0, oD0 = 0, oD1 = 0;
	float4 oT0 = 0, oT1 = 0, oT2 = 0, oT3 = 0, oT4 = 0, oT5 = 0, oT6 = 0, oT7 = 0;
	float oFog = 0.0f, oPts = 1.0f; // not written: Direct3D 8 fogs completely (measured)
)" + body + R"(
	VSOut output;
	output.position = oPos;
	// Direct3D 8 samples pixels at integer coordinates (see FixedFunction.hlsl)
	if (d3d8PixelCenters != 0)
		output.position.xy += float2(1.0f / viewport.z, -1.0f / viewport.w) * output.position.w;
	output.diffuse = saturate(oD0);
	output.specular = saturate(oD1);
	output.uv0 = oT0;
	output.uv1 = oT1;
	output.uv2 = oT2;
	output.uv3 = oT3;
	output.fog = saturate(oFog);
	return output;
}
)";
	out.profile = "vs_5_0";
	return true;
}

} // namespace

size_t legacyShaderLength(const uint32_t* code, size_t maxTokens)
{
	if (!code)
		return 0;
	for (size_t i = 1; i < maxTokens; ++i)
	{
		const uint32_t opcode = code[i] & 0xffff;
		if (code[i] == 0x0000ffff)
			return i + 1;
		if (opcode == OP_COMMENT && !(code[i] & 0x80000000))
			i += (code[i] >> 16) & 0x7fff;
	}
	return 0;
}

bool translateLegacyShader(std::span<const uint32_t> code, const uint32_t* declaration, bool flatShading, LegacyShader& out,
	std::string* error)
{
	std::string message;
	std::vector<Instruction> instructions;
	uint32_t version = 0;
	out = {};
	bool ok = parse(code, version, instructions, message);
	if (ok)
	{
		out.version = version & 0xffff;
		const uint32_t kind = version >> 16;
		if (kind == 0xffff)
		{
			out.pixel = true;
			if (out.version > 0x0103)
			{
				message = "Pixel-Shader-Version " + std::to_string(out.version >> 8) + "." + std::to_string(out.version & 0xff);
				ok = false;
			}
			else
				ok = translatePixel(instructions, version, flatShading, out, message);
		}
		else if (kind == 0xfffe)
		{
			if (out.version > 0x0101)
			{
				message = "Vertex-Shader-Version " + std::to_string(out.version >> 8) + "." + std::to_string(out.version & 0xff);
				ok = false;
			}
			else
				ok = translateVertex(instructions, version, declaration, out, message);
		}
		else
		{
			message = "kein Shader-Bytecode";
			ok = false;
		}
	}
	if (!ok && error)
		*error = message;
	return ok;
}

LegacyVertexConstants legacyVertexConstants(const FixedFunctionState& state, float x, float y, float width, float height,
	bool d3d8PixelCenters)
{
	LegacyVertexConstants c = {};
	std::memcpy(c.c, state.vertexShaderConstants, sizeof(c.c));
	c.viewport[0] = x;
	c.viewport[1] = y;
	c.viewport[2] = width;
	c.viewport[3] = height;
	c.d3d8PixelCenters = d3d8PixelCenters;
	return c;
}

LegacyPixelConstants legacyPixelConstants(const FixedFunctionState& state)
{
	using namespace d3d8;
	LegacyPixelConstants c = {};
	std::memcpy(c.c, state.pixelShaderConstants, sizeof(c.c));
	for (uint32_t s = 0; s < LegacyPixelTextures; ++s)
	{
		c.bumpMatrix[s][0] = state.tssFloat(s, TSS_BUMPENVMAT00);
		c.bumpMatrix[s][1] = state.tssFloat(s, TSS_BUMPENVMAT01);
		c.bumpMatrix[s][2] = state.tssFloat(s, TSS_BUMPENVMAT10);
		c.bumpMatrix[s][3] = state.tssFloat(s, TSS_BUMPENVMAT11);
		c.bumpLuminance[s][0] = state.tssFloat(s, TSS_BUMPENVLSCALE);
		c.bumpLuminance[s][1] = state.tssFloat(s, TSS_BUMPENVLOFFSET);
		const uint32_t ttf = state.tss(s, TSS_TEXTURETRANSFORMFLAGS);
		c.texStage[s][0] = int32_t(ttf & 0xff);
		c.texStage[s][1] = (ttf & TTFF_PROJECTED) != 0;
	}
	if (state.rs(RS_ALPHATESTENABLE))
	{
		c.alphaFunc = int32_t(state.rs(RS_ALPHAFUNC));
		c.alphaRef = (state.rs(RS_ALPHAREF) & 0xff) / 255.0f;
	}
	c.fog = state.rs(RS_FOGENABLE) != 0 && (state.rs(RS_FOGVERTEXMODE) != FOG_NONE || state.rs(RS_FOGTABLEMODE) != FOG_NONE);
	const uint32_t fog = state.rs(RS_FOGCOLOR);
	c.fogColor[0] = ((fog >> 16) & 0xff) / 255.0f;
	c.fogColor[1] = ((fog >> 8) & 0xff) / 255.0f;
	c.fogColor[2] = (fog & 0xff) / 255.0f;
	c.fogColor[3] = 1.0f;
	return c;
}

} // namespace render
