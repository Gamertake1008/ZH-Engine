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

#include "drawstatelog.h"
#include "dx8wrapper.h"
#include "WWLib/wwstring.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>
#include <vector>

namespace
{
bool Enabled = false;
std::string Path;
unsigned FrameCounter = 0;
unsigned long long TotalDraws = 0;
// key: readable description of the state; value: draw calls
std::map<std::string, unsigned long long> Counts;
std::map<unsigned long, std::string> ShaderNames[2]; // [0] vertex, [1] pixel shaders

IDirect3DDevice8 * Device() { return DX8Wrapper::_Get_D3D_Device8(); }

unsigned RS(D3DRENDERSTATETYPE state)
{
	DWORD value = 0;
	Device()->GetRenderState(state, &value);
	return value;
}

unsigned TSS(unsigned stage, D3DTEXTURESTAGESTATETYPE state)
{
	DWORD value = 0;
	Device()->GetTextureStageState(stage, state, &value);
	return value;
}

std::string Strip_Prefix(const char * name, const char * prefix);

void Add_RS(std::string & out, D3DRENDERSTATETYPE state)
{
	StringClass name;
	DX8Wrapper::Get_DX8_Render_State_Value_Name(name, state, RS(state));
	out += ' ';
	out += Strip_Prefix(DX8Wrapper::Get_DX8_Render_State_Name(state), "D3DRS_");
	out += '=';
	out += name.str();
}

std::string Strip_Prefix(const char * name, const char * prefix)
{
	std::string s = name;
	const size_t n = strlen(prefix);
	if (s.compare(0, n, prefix) == 0)
		s = s.substr(n);
	return s;
}

std::string Arg_Name(unsigned value)
{
	std::string s = Strip_Prefix(DX8Wrapper::Get_DX8_Texture_Arg_Name(value & D3DTA_SELECTMASK), "D3DTA_");
	if (value & D3DTA_COMPLEMENT) s = "1-" + s;
	if (value & D3DTA_ALPHAREPLICATE) s += ".a";
	return s;
}

bool Uses_Arg0(unsigned op) { return op == D3DTOP_MULTIPLYADD || op == D3DTOP_LERP; }

bool Uses_TFactor(unsigned arg) { return (arg & D3DTA_SELECTMASK) == D3DTA_TFACTOR; }

std::string Op(unsigned stage, D3DTEXTURESTAGESTATETYPE op_state, D3DTEXTURESTAGESTATETYPE arg1,
	D3DTEXTURESTAGESTATETYPE arg2, D3DTEXTURESTAGESTATETYPE arg0, bool & tfactor)
{
	const unsigned op = TSS(stage, op_state);
	std::string s = Strip_Prefix(DX8Wrapper::Get_DX8_Texture_Op_Name(op), "D3DTOP_");
	if (op == D3DTOP_DISABLE) return s;
	const unsigned a1 = TSS(stage, arg1), a2 = TSS(stage, arg2);
	s += '(';
	if (Uses_Arg0(op))
	{
		const unsigned a0 = TSS(stage, arg0);
		s += Arg_Name(a0) + ',';
		tfactor |= Uses_TFactor(a0);
	}
	// SELECTARG1 reads only arg1, SELECTARG2 only arg2
	if (op != D3DTOP_SELECTARG2) { s += Arg_Name(a1); tfactor |= Uses_TFactor(a1); }
	if (op != D3DTOP_SELECTARG1 && op != D3DTOP_SELECTARG2) s += ',';
	if (op != D3DTOP_SELECTARG1) { s += Arg_Name(a2); tfactor |= Uses_TFactor(a2); }
	s += ')';
	return s;
}

const char * Format_Name(D3DFORMAT format)
{
	switch (format)
	{
	case D3DFMT_R8G8B8: return "R8G8B8";
	case D3DFMT_A8R8G8B8: return "A8R8G8B8";
	case D3DFMT_X8R8G8B8: return "X8R8G8B8";
	case D3DFMT_R5G6B5: return "R5G6B5";
	case D3DFMT_X1R5G5B5: return "X1R5G5B5";
	case D3DFMT_A1R5G5B5: return "A1R5G5B5";
	case D3DFMT_A4R4G4B4: return "A4R4G4B4";
	case D3DFMT_A8: return "A8";
	case D3DFMT_L8: return "L8";
	case D3DFMT_A8L8: return "A8L8";
	case D3DFMT_A4L4: return "A4L4";
	case D3DFMT_V8U8: return "V8U8";
	case D3DFMT_L6V5U5: return "L6V5U5";
	case D3DFMT_X8L8V8U8: return "X8L8V8U8";
	case D3DFMT_DXT1: return "DXT1";
	case D3DFMT_DXT2: return "DXT2";
	case D3DFMT_DXT3: return "DXT3";
	case D3DFMT_DXT4: return "DXT4";
	case D3DFMT_DXT5: return "DXT5";
	case D3DFMT_P8: return "P8";
	default: return "other";
	}
}

std::string Texture_Desc(unsigned stage)
{
	IDirect3DBaseTexture8 * base = nullptr;
	Device()->GetTexture(stage, &base);
	if (base == nullptr) return "none";
	std::string s;
	switch (base->GetType())
	{
	case D3DRTYPE_TEXTURE:
	{
		D3DSURFACE_DESC desc;
		static_cast<IDirect3DTexture8 *>(base)->GetLevelDesc(0, &desc);
		s = Format_Name(desc.Format);
		if (desc.Usage & D3DUSAGE_RENDERTARGET) s += "/RT";
		break;
	}
	case D3DRTYPE_CUBETEXTURE: s = "cube"; break;
	case D3DRTYPE_VOLUMETEXTURE: s = "volume"; break;
	default: s = "?"; break;
	}
	base->Release();
	return s;
}

std::string Filter(unsigned value) { return Strip_Prefix(DX8Wrapper::Get_DX8_Texture_Filter_Name(value), "D3DTEXF_"); }
std::string Address(unsigned value) { return Strip_Prefix(DX8Wrapper::Get_DX8_Texture_Address_Name(value), "D3DTADDRESS_"); }

std::string Shader_Name(bool pixel_shader, unsigned long handle)
{
	auto it = ShaderNames[pixel_shader].find(handle);
	if (it != ShaderNames[pixel_shader].end()) return it->second;
	char buf[32];
	snprintf(buf, sizeof(buf), "#%lx", handle);
	return buf;
}

void Write()
{
	if (!Enabled) return;
	FILE * f = fopen(Path.c_str(), "w");
	if (f == nullptr) return;
	std::vector<std::pair<unsigned long long, const std::string *>> sorted;
	sorted.reserve(Counts.size());
	for (const auto & entry : Counts)
		sorted.emplace_back(entry.second, &entry.first);
	std::sort(sorted.begin(), sorted.end(), [](const auto & a, const auto & b) { return a.first > b.first; });
	fprintf(f, "# Draw state log: %llu draw calls, %u combinations\n", TotalDraws, (unsigned)sorted.size());
	for (const auto & entry : sorted)
		fprintf(f, "%llu\t%s\n", entry.first, entry.second->c_str());
	fclose(f);
}
} // namespace

namespace DrawStateLog
{
bool Init()
{
	const char * path = getenv("ZH_DRAWSTATE_LOG");
	Enabled = path != nullptr && path[0] != '\0';
	if (Enabled) Path = path;
	return Enabled;
}

bool Is_Enabled() { return Enabled; }

void Name_Shader(bool pixel_shader, unsigned long handle, const char * name)
{
	if (Enabled && handle != 0 && name != nullptr) ShaderNames[pixel_shader][handle] = name;
}

void Record(const char * kind, unsigned primitive)
{
	if (!Enabled || Device() == nullptr) return;
	++TotalDraws;

	std::string key = kind;
	static const char * const PrimitiveNames[] = { "?", "points", "lines", "linestrip", "tris", "tristrip", "trifan" };
	key += ' ';
	key += primitive < 7 ? PrimitiveNames[primitive] : "?";

	DWORD vs = 0, ps = 0;
	Device()->GetVertexShader(&vs);
	Device()->GetPixelShader(&ps);
	char buf[64];
	if (vs & 1) // a vertex shader handle (FVF codes have bit 0 clear)
		key += " vs=" + Shader_Name(false, vs);
	else
	{
		snprintf(buf, sizeof(buf), " fvf=0x%lx", (unsigned long)vs);
		key += buf;
	}
	if (ps != 0) key += " ps=" + Shader_Name(true, ps);

	key += " |";
	Add_RS(key, D3DRS_ZENABLE);
	if (RS(D3DRS_ZENABLE))
	{
		Add_RS(key, D3DRS_ZFUNC);
		Add_RS(key, D3DRS_ZWRITEENABLE);
		if (RS(D3DRS_ZBIAS)) Add_RS(key, D3DRS_ZBIAS);
	}
	Add_RS(key, D3DRS_CULLMODE);
	if (RS(D3DRS_FILLMODE) != D3DFILL_SOLID) Add_RS(key, D3DRS_FILLMODE);
	if (RS(D3DRS_SHADEMODE) != D3DSHADE_GOURAUD) Add_RS(key, D3DRS_SHADEMODE);
	if (RS(D3DRS_COLORWRITEENABLE) != 0xf) Add_RS(key, D3DRS_COLORWRITEENABLE);
	Add_RS(key, D3DRS_ALPHABLENDENABLE);
	if (RS(D3DRS_ALPHABLENDENABLE))
	{
		Add_RS(key, D3DRS_SRCBLEND);
		Add_RS(key, D3DRS_DESTBLEND);
		if (RS(D3DRS_BLENDOP) != D3DBLENDOP_ADD) Add_RS(key, D3DRS_BLENDOP);
	}
	Add_RS(key, D3DRS_ALPHATESTENABLE);
	if (RS(D3DRS_ALPHATESTENABLE))
	{
		Add_RS(key, D3DRS_ALPHAFUNC);
		// D3DRS_ALPHAREF is a value (fading objects step it), not a different state:
		// for Direct3D 11 it is a shader constant.
	}
	Add_RS(key, D3DRS_STENCILENABLE);
	if (RS(D3DRS_STENCILENABLE))
	{
		Add_RS(key, D3DRS_STENCILFUNC);
		Add_RS(key, D3DRS_STENCILPASS);
		Add_RS(key, D3DRS_STENCILFAIL);
		Add_RS(key, D3DRS_STENCILZFAIL);
	}
	Add_RS(key, D3DRS_FOGENABLE);
	if (RS(D3DRS_FOGENABLE))
	{
		Add_RS(key, D3DRS_FOGTABLEMODE);
		Add_RS(key, D3DRS_FOGVERTEXMODE);
		Add_RS(key, D3DRS_RANGEFOGENABLE);
	}
	if (!(vs & 1))
	{
		Add_RS(key, D3DRS_LIGHTING);
		if (RS(D3DRS_LIGHTING))
		{
			Add_RS(key, D3DRS_COLORVERTEX);
			Add_RS(key, D3DRS_DIFFUSEMATERIALSOURCE);
			Add_RS(key, D3DRS_AMBIENTMATERIALSOURCE);
			Add_RS(key, D3DRS_EMISSIVEMATERIALSOURCE);
			Add_RS(key, D3DRS_SPECULARMATERIALSOURCE);
			Add_RS(key, D3DRS_NORMALIZENORMALS);
			Add_RS(key, D3DRS_LOCALVIEWER);
		}
	}
	if (ps == 0) Add_RS(key, D3DRS_SPECULARENABLE);
	if (primitive == D3DPT_POINTLIST)
	{
		Add_RS(key, D3DRS_POINTSPRITEENABLE);
		Add_RS(key, D3DRS_POINTSCALEENABLE);
	}
	for (int w = 0; w < 4; ++w)
		if (RS((D3DRENDERSTATETYPE)(D3DRS_WRAP0 + w))) Add_RS(key, (D3DRENDERSTATETYPE)(D3DRS_WRAP0 + w));

	bool tfactor = false;
	for (unsigned stage = 0; stage < MAX_TEXTURE_STAGES; ++stage)
	{
		// Without a pixel shader the stages stop at the first disabled colour op;
		// with one, the shader reads the textures that are bound.
		std::string tex = Texture_Desc(stage);
		if (ps == 0 && TSS(stage, D3DTSS_COLOROP) == D3DTOP_DISABLE) break;
		if (ps != 0 && tex == "none") continue;
		snprintf(buf, sizeof(buf), " | S%u", stage);
		key += buf;
		if (ps == 0)
		{
			key += ' ' + Op(stage, D3DTSS_COLOROP, D3DTSS_COLORARG1, D3DTSS_COLORARG2, D3DTSS_COLORARG0, tfactor);
			key += " a:" + Op(stage, D3DTSS_ALPHAOP, D3DTSS_ALPHAARG1, D3DTSS_ALPHAARG2, D3DTSS_ALPHAARG0, tfactor);
			const unsigned op = TSS(stage, D3DTSS_COLOROP);
			if (op == D3DTOP_BUMPENVMAP || op == D3DTOP_BUMPENVMAPLUMINANCE) key += " bumpmat";
		}
		key += " tex=" + tex;
		if (tex != "none")
		{
			const unsigned tci = TSS(stage, D3DTSS_TEXCOORDINDEX);
			snprintf(buf, sizeof(buf), " tci=%u", tci & 0xffff);
			key += buf;
			if (tci & 0xffff0000)
			{
				StringClass name;
				DX8Wrapper::Get_DX8_Texture_Stage_State_Value_Name(name, D3DTSS_TEXCOORDINDEX, tci & 0xffff0000);
				key += '+';
				key += name.str();
			}
			const unsigned ttf = TSS(stage, D3DTSS_TEXTURETRANSFORMFLAGS);
			if (ttf != D3DTTFF_DISABLE)
				key += " ttf=" + Strip_Prefix(DX8Wrapper::Get_DX8_Texture_Transform_Flag_Name(ttf), "D3DTTFF_");
			key += " addr=" + Address(TSS(stage, D3DTSS_ADDRESSU)) + '/' + Address(TSS(stage, D3DTSS_ADDRESSV));
			if (TSS(stage, D3DTSS_ADDRESSU) == D3DTADDRESS_BORDER || TSS(stage, D3DTSS_ADDRESSV) == D3DTADDRESS_BORDER)
				key += "+border";
			key += " filt=" + Filter(TSS(stage, D3DTSS_MINFILTER)) + '/' + Filter(TSS(stage, D3DTSS_MAGFILTER)) + '/'
				+ Filter(TSS(stage, D3DTSS_MIPFILTER));
		}
	}
	if (tfactor) key += " | tfactor";

	++Counts[key];
}

void End_Frame()
{
	if (!Enabled) return;
	if (++FrameCounter % 300 == 0) Write();
}

void Shutdown()
{
	Write();
	Enabled = false;
}
} // namespace DrawStateLog
