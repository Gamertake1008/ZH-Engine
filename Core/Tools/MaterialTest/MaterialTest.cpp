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

// MaterialTest.cpp
// Proves that the Direct3D 8 reproduction of the check library (RenderCheck/ShaderBits +
// FixedFunction.hlsl) produces the same picture as the original Direct3D 8 renderer.
//
// The same grid of test tiles - one W3D material setting per tile - is drawn
//  --api d3d8   with real Direct3D 8 and the texture stage logic of the original
//               DX8Wrapper::Apply_Shader (copied below), and
//  --api d3d11  with the new renderer.
// Both write a screenshot; imagediff compares them.
//
//  --api w3d    with the material shader of the Direct3D 11 renderer in W3D terms
//               (Render/W3DMaterial.h). Compared with `--api d3d8 --w3d`: --w3d keeps
//               only draws that exist in W3D terms (see w3dExpressible) on both sides.
//
// Usage: materialtest --api d3d8|d3d11|w3d [--w3d] [--scene material|lighting|texcoord|w3d|vertexformat|textureformat|resources|mipfilter|mipaniso|mippoint|mipround|nanuv|nanuvpoint|nanuvlinear|sixteenbit|drawstates|zbias|shaders] --screenshot file.bmp [--list]

#include <limits>
#include "RenderCheck/Lighting.h"
#include "RenderCheck/ShaderBits.h"
#include "Render/BufferResource.h"
#include "RenderCheck/FixedFunction.h"
#include "RenderCheck/FixedFunctionRenderer.h"
#include "RenderCheck/LegacyShader.h"
#include "RenderCheck/ShaderCompiler.h"
#include "GameShaders.h"
#include "RenderCheck/TexCoords.h"
#include "Render/TextureFormat.h"
#include "Render/TextureResource.h"
#include "Render/VertexFormat.h"
#include "Render/W3DMaterial.h"

#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <d3d8.h>

#include <algorithm>
#include <bit>
#include <cmath>
#include <cstddef>
#include <cstdio>
#include <cstring>
#include <initializer_list>
#include <map>
#include <memory>
#include <string>
#include <vector>

namespace
{

using namespace render::sb;

constexpr uint32_t Width = 1280;
constexpr uint32_t Height = 720;
constexpr int Columns = 10;
constexpr int Rows = 7;
constexpr float FogStart = 20.0f;
constexpr float FogEnd = 80.0f;
constexpr uint32_t FogColor = 0x4080C0;

struct Vertex
{
	float position[3];
	float normal[3];
	uint32_t diffuse;  // D3DCOLOR (0xAARRGGBB)
	uint32_t specular;
	float uv0[2];
	float uv1[2];
};

struct Tile
{
	const char* name;
	uint32_t bits;
	bool fog = false;        // global fog switch (DX8Wrapper::Get_Fog_Enable)
	bool depthBlock = false; // draw a block at mid depth first (depth compare tests)
	bool reversed = false;   // clockwise winding (culling tests)
};

uint32_t bitsWith(uint32_t srcBlend, uint32_t dstBlend, uint32_t gradient, uint32_t texturing, uint32_t detailColor = DETAILCOLOR_DISABLE,
	uint32_t detailAlpha = DETAILALPHA_DISABLE, uint32_t fog = FOG_DISABLE, uint32_t alphaTest = 0, uint32_t secondary = 0,
	uint32_t depthCompare = PASS_LEQUAL, uint32_t depthWrite = 1, uint32_t colorWrite = 1, uint32_t cull = 0)
{
	return make(depthCompare, depthWrite, colorWrite, srcBlend, dstBlend, fog, gradient, secondary, texturing, alphaTest, cull, detailColor, detailAlpha);
}

std::vector<Tile> buildTiles()
{
	std::vector<Tile> t;
	// Primary gradient, with and without texture
	t.push_back({ "pri tex DISABLE", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1) });
	t.push_back({ "pri tex MODULATE", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1) });
	t.push_back({ "pri tex ADD", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_ADD, 1) });
	t.push_back({ "pri tex MODULATE2X", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE2X, 1) });
	t.push_back({ "pri notex DISABLE", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 0) });
	t.push_back({ "pri notex MODULATE", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 0) });
	t.push_back({ "pri notex ADD", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_ADD, 0) });
	// Detail colour functions
	static const char* detailNames[] = { "", "DETAIL", "SCALE", "INVSCALE", "ADD", "SUB", "SUBR", "BLEND", "DETAILBLEND", "ADDSIGNED", "ADDSIGNED2X", "SCALE2X", "MODALPHAADDCOLOR" };
	static std::string names[13];
	for (uint32_t d = DETAILCOLOR_DETAIL; d <= DETAILCOLOR_MODALPHAADDCOLOR; ++d)
	{
		names[d] = std::string("detail color ") + detailNames[d];
		t.push_back({ names[d].c_str(), bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, d) });
	}
	// Detail alpha functions, made visible with alpha blending
	t.push_back({ "detail alpha DETAIL", bitsWith(SRCBLEND_SRC_ALPHA, DSTBLEND_ONE_MINUS_SRC_ALPHA, GRADIENT_MODULATE, 1, DETAILCOLOR_DISABLE, DETAILALPHA_DETAIL) });
	t.push_back({ "detail alpha SCALE", bitsWith(SRCBLEND_SRC_ALPHA, DSTBLEND_ONE_MINUS_SRC_ALPHA, GRADIENT_MODULATE, 1, DETAILCOLOR_DISABLE, DETAILALPHA_SCALE) });
	t.push_back({ "detail alpha INVSCALE", bitsWith(SRCBLEND_SRC_ALPHA, DSTBLEND_ONE_MINUS_SRC_ALPHA, GRADIENT_MODULATE, 1, DETAILCOLOR_DISABLE, DETAILALPHA_INVSCALE) });
	t.push_back({ "detail color only, alpha passthrough", bitsWith(SRCBLEND_SRC_ALPHA, DSTBLEND_ONE_MINUS_SRC_ALPHA, GRADIENT_MODULATE, 1, DETAILCOLOR_SCALE) });
	// All blend factor combinations
	static std::string blendNames[SRCBLEND_MAX][DSTBLEND_MAX];
	for (uint32_t s = 0; s < SRCBLEND_MAX; ++s)
		for (uint32_t d = 0; d < DSTBLEND_MAX; ++d)
		{
			blendNames[s][d] = "blend src " + std::to_string(s) + " dst " + std::to_string(d);
			t.push_back({ blendNames[s][d].c_str(), bitsWith(s, d, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE, 0, 0, PASS_LEQUAL, 0) });
		}
	// Alpha test
	t.push_back({ "alphatest opaque", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE, 1) });
	t.push_back({ "alphatest alphablend", bitsWith(SRCBLEND_SRC_ALPHA, DSTBLEND_ONE_MINUS_SRC_ALPHA, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE, 1) });
	t.push_back({ "alphatest src 3", bitsWith(SRCBLEND_ONE_MINUS_SRC_ALPHA, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE, 1) });
	// Fog
	t.push_back({ "fog DISABLE (global on)", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE), true });
	t.push_back({ "fog ENABLE", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_ENABLE), true });
	t.push_back({ "fog SCALE_FRAGMENT", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_SCALE_FRAGMENT), true });
	t.push_back({ "fog WHITE", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_WHITE), true });
	t.push_back({ "fog additive", bitsWith(SRCBLEND_ONE, DSTBLEND_ONE, GRADIENT_MODULATE, 1, 0, 0, FOG_SCALE_FRAGMENT, 0, 0, PASS_LEQUAL, 0), true });
	// Specular (secondary gradient)
	t.push_back({ "specular tex", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE, 0, 1) });
	t.push_back({ "specular notex", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 0, 0, 0, FOG_DISABLE, 0, 1) });
	// Depth compare against a block at mid depth
	static const char* depthNames[] = { "NEVER", "LESS", "EQUAL", "LEQUAL", "GREATER", "NOTEQUAL", "GEQUAL", "ALWAYS" };
	static std::string dn[8];
	for (uint32_t d = 0; d < 8; ++d)
	{
		dn[d] = std::string("depth ") + depthNames[d];
		Tile tile = { dn[d].c_str(), bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE, 0, 0, d) };
		tile.depthBlock = true;
		t.push_back(tile);
	}
	// Culling
	Tile cullFront = { "cull on, front facing", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE, 0, 0, PASS_LEQUAL, 1, 1, 1) };
	Tile cullBack = { "cull on, back facing", cullFront.bits };
	cullBack.reversed = true;
	Tile noCullBack = { "cull off, back facing", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1) };
	noCullBack.reversed = true;
	t.push_back(cullFront);
	t.push_back(cullBack);
	t.push_back(noCullBack);
	// Colour writes off
	t.push_back({ "color mask off", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE, 0, 0, PASS_LEQUAL, 1, 0) });
	return t;
}

// Background and depth block materials
const uint32_t BackgroundBits = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1);
const uint32_t BlockBits = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 0);

constexpr uint32_t TexSize = 64;

/// Texture data as BGRA (D3DFMT_A8R8G8B8 memory order).
constexpr int TextureCount = 4;
constexpr int BumpTexture = 3;

/// V8U8 bump map: signed du (low byte) / dv (high byte), two crossing waves.
std::vector<uint8_t> makeBumpTexture()
{
	std::vector<uint8_t> p(TexSize * TexSize * 2);
	for (uint32_t y = 0; y < TexSize; ++y)
		for (uint32_t x = 0; x < TexSize; ++x)
		{
			const int du = int(std::lround(127.0 * std::sin(x * 6.2831853 / 16.0)));
			const int dv = int(std::lround(127.0 * std::cos(y * 6.2831853 / 21.0)));
			p[(y * TexSize + x) * 2 + 0] = uint8_t(int8_t(du));
			p[(y * TexSize + x) * 2 + 1] = uint8_t(int8_t(dv));
		}
	return p;
}

std::vector<uint8_t> makeTexture(int which)
{
	std::vector<uint8_t> p(TexSize * TexSize * 4);
	for (uint32_t y = 0; y < TexSize; ++y)
		for (uint32_t x = 0; x < TexSize; ++x)
		{
			uint8_t* px = &p[(y * TexSize + x) * 4];
			uint8_t r, g, b, a;
			if (which == 0) // base: colour ramps, checker in blue, diagonal alpha ramp
			{
				r = uint8_t(x * 4);
				g = uint8_t(y * 4);
				b = (((x / 8) + (y / 8)) & 1) ? 200 : 60;
				a = uint8_t(std::min(255u, (x + y) * 2));
			}
			else if (which == 1) // detail: stripes, vertical alpha ramp
			{
				r = ((x / 4) & 1) ? 230 : 40;
				g = 128;
				b = uint8_t(255 - y * 4);
				a = uint8_t(y * 4);
			}
			else // background checker
			{
				const bool dark = ((x / 16) + (y / 16)) & 1;
				r = g = b = dark ? 70 : 110;
				a = 255;
			}
			px[0] = b;
			px[1] = g;
			px[2] = r;
			px[3] = a;
		}
	return p;
}

/// Geometry of one draw: a quad in pixel coordinates, z from zLeft to zRight.
void makeQuad(Vertex out[6], float x0, float y0, float x1, float y1, float zLeft, float zRight, bool reversed, bool background)
{
	Vertex tl = { { x0, y0, zLeft }, { 0, 0, -1 }, 0xFFFFFFFF, 0x00000000, { 0, 0 }, { 0, 0 } };
	Vertex tr = { { x1, y0, zRight }, { 0, 0, -1 }, 0xC8FF4040, 0x00502800, { 1, 0 }, { 2, 0 } };
	Vertex bl = { { x0, y1, zLeft }, { 0, 0, -1 }, 0x8040FF40, 0x00003C5A, { 0, 1 }, { 0, 2 } };
	Vertex br = { { x1, y1, zRight }, { 0, 0, -1 }, 0x284040FF, 0x005A5A5A, { 1, 1 }, { 2, 2 } };
	if (background)
	{
		tr.diffuse = bl.diffuse = br.diffuse = 0xFFFFFFFF;
		tr.uv0[0] = br.uv0[0] = (x1 - x0) / TexSize;
		bl.uv0[1] = br.uv0[1] = (y1 - y0) / TexSize;
	}
	// Counter-clockwise on screen = front facing for the engine (it culls clockwise)
	if (!reversed)
	{
		out[0] = tl; out[1] = bl; out[2] = br;
		out[3] = tl; out[4] = br; out[5] = tr;
	}
	else
	{
		out[0] = tl; out[1] = br; out[2] = bl;
		out[3] = tl; out[4] = tr; out[5] = br;
	}
}

void makeBlock(Vertex out[6], float x0, float y0, float x1, float y1)
{
	makeQuad(out, x0, y0, x1, y1, 45.0f, 45.0f, false, false);
	for (int i = 0; i < 6; ++i)
		out[i].diffuse = 0xFFE0C020;
}

struct DrawItem
{
	uint32_t bits = 0;
	bool fog = false;
	uint32_t alphaRef = AlphaTestReference; // with alpha test: lower while a mesh fades (dx8renderer.cpp)
	std::vector<Vertex> vertices;
	int texture0 = -1, texture1 = -1; // index into the three test textures, -1 = none
	float world[4][4] = { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 }, { 0, 0, 0, 1 } };
	render::VertexMaterial material;  // lighting off by default
	render::LightingState lighting;
	render::TextureStageCoords coords[2] = { {}, { render::TexCoordSource::VertexUV, 1 } };
	render::BumpEnvironment bump;
	bool rangeFog = false;           // D3DRS_RANGEFOGENABLE
	uint32_t format = 0;             // vertex format of `raw` (render::vertex bits); 0 = `vertices` in the standard format
	std::vector<uint8_t> raw;        // vertex data in format `format`
	std::shared_ptr<render::FixedFunctionState> ff; // raw D3D8 state instead of `bits` (drawstates scene)
	// shaders scene (needs `ff`): Direct3D 8 bytecode; vertex data of a vertex shader is
	// `raw`, packed in the vertex format `format` that has the declaration's layout
	const uint32_t* pixelShader = nullptr;
	const uint32_t* vertexShader = nullptr;
	const uint32_t* declaration = nullptr;
	int texture2 = -1, texture3 = -1;
};

constexpr uint32_t StandardFormat = render::vertex::XYZ | render::vertex::Normal | render::vertex::Diffuse | render::vertex::Specular | render::vertex::uv(2);

/// Direct3D 8 FVF code of a vertex format (as To_D3D_FVF in WW3D2/dx8wrapper.h).
DWORD toD3DFvf(uint32_t format)
{
	DWORD fvf = (format & render::vertex::XYZRHW) ? D3DFVF_XYZRHW : D3DFVF_XYZ;
	if (format & render::vertex::Normal)
		fvf |= D3DFVF_NORMAL;
	if (format & render::vertex::Diffuse)
		fvf |= D3DFVF_DIFFUSE;
	if (format & render::vertex::Specular)
		fvf |= D3DFVF_SPECULAR;
	return fvf | (((format & render::vertex::UVMask) >> render::vertex::UVShift) << D3DFVF_TEXCOUNT_SHIFT);
}

/// Packs test vertices into any vertex format. Texture coordinate set k takes uv0 (even k)
/// or uv1 (odd k).
/// rhw: per-vertex 1/w for XYZRHW formats (default 1).
std::vector<uint8_t> pack(uint32_t code, const std::vector<Vertex>& src, const std::vector<float>& rhw = {})
{
	render::VertexFormat f;
	if (!render::decodeVertexFormat(code, f))
		return {};
	std::vector<uint8_t> out(size_t(f.stride) * src.size());
	for (size_t i = 0; i < src.size(); ++i)
	{
		uint8_t* d = &out[i * f.stride];
		const Vertex& v = src[i];
		const float pos[4] = { v.position[0], v.position[1], v.position[2], rhw.empty() ? 1.0f : rhw[i] };
		std::memcpy(d, pos, f.pretransformed ? 16 : 12);
		if (f.normalOffset >= 0)
			std::memcpy(d + f.normalOffset, v.normal, 12);
		if (f.diffuseOffset >= 0)
			std::memcpy(d + f.diffuseOffset, &v.diffuse, 4);
		if (f.specularOffset >= 0)
			std::memcpy(d + f.specularOffset, &v.specular, 4);
		for (uint32_t set = 0; set < f.texCoordSets; ++set)
		{
			const float* uv = (set & 1) ? v.uv1 : v.uv0;
			std::memcpy(d + f.texCoordOffset[set], uv, 8);
		}
	}
	return out;
}

/// Converts every item to raw vertex data, so both renderers take the same path.
void packScene(std::vector<DrawItem>& items)
{
	for (DrawItem& item : items)
		if (item.format == 0)
		{
			item.format = StandardFormat;
			item.raw = pack(StandardFormat, item.vertices);
		}
}

/// One test texture in a Direct3D 8 format, single mip level, rows tightly packed.
struct TestTexture
{
	uint32_t format = render::d3dfmt::A8R8G8B8;
	uint32_t width = TexSize, height = TexSize;
	std::vector<uint8_t> data;                     // level 0
	std::vector<std::vector<uint8_t>> moreLevels; // levels 1..n (mip chain)
	struct Patch
	{
		uint32_t level;
		RECT rect;                     // locked rectangle
		std::vector<uint8_t> bytes;    // its texels, rows tightly packed
	};
	std::vector<Patch> patches;        // written through partial locks after the full upload
	std::vector<uint32_t> palette;      // P8 / A8P8: 256 D3DCOLOR entries
	bool forceExpand = false;           // D3D11: decode to B8G8R8A8 even if a native format exists
	std::vector<uint8_t> d3d8Reference; // D3D8 cannot create this format: draw this data instead
	uint32_t d3d8ReferenceFormat = render::d3dfmt::A8R8G8B8;
};

/// The textures of the material, lighting, texcoord and vertex format scenes.
std::vector<TestTexture> standardTextures()
{
	std::vector<TestTexture> t(TextureCount);
	for (int i = 0; i < TextureCount; ++i)
	{
		t[i].format = i == BumpTexture ? render::d3dfmt::V8U8 : render::d3dfmt::A8R8G8B8;
		t[i].data = i == BumpTexture ? makeBumpTexture() : makeTexture(i);
	}
	return t;
}

struct Scene
{
	std::vector<TestTexture> textures = standardTextures();
	std::vector<DrawItem> items;
	enum class Mip { None, Point, Linear };
	Mip mipFilter = Mip::None;   // MIPFILTER of every stage
	uint32_t maxAnisotropy = 1;  // MAXANISOTROPY of every stage (the game sets it with MINFILTER LINEAR too)
	bool staticBuffers = false;  // one static vertex + index buffer filled through range locks
	float view[4][4] = { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 }, { 0, 0, 0, 1 } };
	bool centered = false; // projection origin in the middle of the screen
	float zRange = 100.0f;
	bool destAlpha = false; // D3D8 back buffer A8R8G8B8 (like the game) instead of X8R8G8B8
};

DrawItem quadItem(uint32_t bits, bool fog, const Vertex quad[6], int t0, int t1)
{
	DrawItem item;
	item.bits = bits;
	item.fog = fog;
	item.vertices.assign(quad, quad + 6);
	item.texture0 = t0;
	item.texture1 = t1;
	return item;
}

Scene buildMaterialScene(bool list)
{
	Scene scene;
	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
	scene.items.push_back(quadItem(BackgroundBits, false, quad, 2, -1));

	const std::vector<Tile> tiles = buildTiles();
	const float cellW = float(Width) / Columns;
	const float cellH = float(Height) / Rows;
	for (size_t i = 0; i < tiles.size(); ++i)
	{
		const float x0 = float(int(i % Columns) * cellW) + 6.0f;
		const float y0 = float(int(i / Columns) * cellH) + 6.0f;
		const float x1 = x0 + cellW - 12.0f;
		const float y1 = y0 + cellH - 12.0f;
		if (list)
			std::printf("%2zu  %-40s 0x%08X\n", i, tiles[i].name, tiles[i].bits);
		if (tiles[i].depthBlock)
		{
			makeBlock(quad, x0 - 3.0f, y0 + (y1 - y0) * 0.33f, x1 + 3.0f, y0 + (y1 - y0) * 0.66f);
			scene.items.push_back(quadItem(BlockBits, false, quad, -1, -1));
		}
		makeQuad(quad, x0, y0, x1, y1, 10.0f, 80.0f, tiles[i].reversed, false);
		scene.items.push_back(quadItem(tiles[i].bits, tiles[i].fog, quad, 0, 1));
	}
	return scene;
}

//-----------------------------------------------------------------------------
// W3D scene: cases the material scene does not cover, for W3DMaterial against
// Direct3D 8 (missing textures, bump luminance as the engine sets it, invalid values)
//-----------------------------------------------------------------------------

Scene buildW3DScene(bool list)
{
	Scene scene;
	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
	scene.items.push_back(quadItem(BackgroundBits, false, quad, 2, -1));

	const uint32_t AlphaBlend[2] = { SRCBLEND_SRC_ALPHA, DSTBLEND_ONE_MINUS_SRC_ALPHA };
	struct W3DTile
	{
		const char* name;
		uint32_t bits;
		int t0, t1;
		float bumpMatrix[4];
		float luminance[2]; // scale, offset of texture stage 0
		uint32_t alphaRef;  // alpha test reference (0x60, lower while a mesh fades)
	};
	const float noBump[4] = { 0, 0, 0, 0 };
	const float bump[4] = { 0.06f, 0.03f, -0.03f, 0.06f };
	auto tile = [&](const char* name, uint32_t bits, int t0, int t1, const float m[4] = nullptr, float lscale = 0.0f, float loffset = 0.0f) {
		W3DTile t = { name, bits, t0, t1, {}, { lscale, loffset }, AlphaTestReference };
		std::memcpy(t.bumpMatrix, m ? m : noBump, sizeof(t.bumpMatrix));
		return t;
	};
	// A fading mesh (dx8renderer.cpp, alpha override) draws with reference int(0x60 * override).
	auto fading = [](W3DTile t, float alphaOverride) {
		t.alphaRef = uint32_t(int(float(AlphaTestReference) * alphaOverride));
		return t;
	};
	const W3DTile tiles[] = {
		// Missing textures
		tile("ohne Textur 0: MODULATE + Detail", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, DETAILCOLOR_SCALE), -1, 1),
		tile("ohne Textur 0: DISABLE", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1), -1, 1),
		tile("ohne Textur 0: ADD, Alphablend", bitsWith(AlphaBlend[0], AlphaBlend[1], GRADIENT_ADD, 1), -1, -1),
		tile("ohne Textur 1: Detailfarbe SCALE", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, DETAILCOLOR_SCALE), 0, -1),
		tile("ohne Textur 1: Detailfarbe ADD + Alpha SCALE", bitsWith(AlphaBlend[0], AlphaBlend[1], GRADIENT_MODULATE, 1, DETAILCOLOR_ADD, DETAILALPHA_SCALE), 0, -1),
		tile("ohne Textur 1: nur Detail-Alpha DETAIL", bitsWith(AlphaBlend[0], AlphaBlend[1], GRADIENT_MODULATE, 1, DETAILCOLOR_DISABLE, DETAILALPHA_DETAIL), 0, -1),
		tile("ohne Textur 1: nur Detail-Alpha SCALE", bitsWith(AlphaBlend[0], AlphaBlend[1], GRADIENT_MODULATE, 1, DETAILCOLOR_DISABLE, DETAILALPHA_SCALE), 0, -1),
		tile("ohne Textur 1: nur Detail-Alpha INVSCALE", bitsWith(AlphaBlend[0], AlphaBlend[1], GRADIENT_MODULATE, 1, DETAILCOLOR_DISABLE, DETAILALPHA_INVSCALE), 0, -1),
		tile("ohne Texturen: Alpha-Test", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE, 1), -1, -1),
		// Bump
		// (Bump without texture 1 is not here: the AMD Direct3D 8 driver gives patternless
		// values there, undefined behaviour no game draw reaches. W3DMaterial skips the
		// detail as with every other missing detail texture. Wissen/D3D8-Verhalten.)
		tile("Bump ohne Textur 0", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_BUMPENVMAP, 1, DETAILCOLOR_DETAIL), -1, 1, bump),
		tile("Bump-Luminanz ohne Textur 0", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_BUMPENVMAPLUMINANCE, 1, DETAILCOLOR_DETAIL), -1, 1, bump),
		tile("Bump + Detail-Alpha, Alphablend", bitsWith(AlphaBlend[0], AlphaBlend[1], GRADIENT_BUMPENVMAP, 1, DETAILCOLOR_SCALE, DETAILALPHA_DETAIL), BumpTexture, 1, bump),
		tile("Bump-Luminanz, Startwerte der Engine", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_BUMPENVMAPLUMINANCE, 1, DETAILCOLOR_DETAIL), BumpTexture, 1, bump),
		tile("Bump-Luminanz, Stufe 0 Skala 1", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_BUMPENVMAPLUMINANCE, 1, DETAILCOLOR_DETAIL), BumpTexture, 1, bump, 1.0f, 0.0f),
		tile("Bump-Luminanz, Stufe 0 Skala 0.5 Versatz 0.3", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_BUMPENVMAPLUMINANCE, 1, DETAILCOLOR_SCALE2X), BumpTexture, 1, bump, 0.5f, 0.3f),
		tile("Bump ohne Texturierung", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_BUMPENVMAP, 0), BumpTexture, 1, bump),
		// Invalid values: primary gradient 6/7 = MODULATE, detail colour 13..15 and detail alpha 4..7 = off
		tile("Primaerverlauf 6", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, 6, 1), 0, 1),
		tile("Primaerverlauf 7, ohne Texturierung", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, 7, 0), 0, 1),
		tile("Detailfarbe 13", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 13), 0, 1),
		tile("Detailfarbe 15 + Detail-Alpha SCALE", bitsWith(AlphaBlend[0], AlphaBlend[1], GRADIENT_MODULATE, 1, 15, DETAILALPHA_SCALE), 0, 1),
		tile("Detail-Alpha 5", bitsWith(AlphaBlend[0], AlphaBlend[1], GRADIENT_MODULATE, 1, DETAILCOLOR_DISABLE, 5), 0, 1),
		tile("Detail-Alpha 7 + Detailfarbe ADDSIGNED", bitsWith(AlphaBlend[0], AlphaBlend[1], GRADIENT_MODULATE, 1, DETAILCOLOR_ADDSIGNED, 7), 0, 1),
		// Alpha test after the detail stage, together with specular and fog
		tile("Alpha-Test nach Detail-Alpha", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, DETAILCOLOR_DISABLE, DETAILALPHA_SCALE, FOG_DISABLE, 1), 0, 1),
		tile("Alpha-Test + Glanz", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, DETAILCOLOR_DETAIL, 0, FOG_DISABLE, 1, 1), 0, 1),
		// Alpha test while fading out: lower reference
		fading(tile("Ausblenden 0.5: Alpha-Test Schwelle 48", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, DETAILCOLOR_DISABLE, DETAILALPHA_SCALE, FOG_DISABLE, 1), 0, 1), 0.5f),
		fading(tile("Ausblenden 0.3: Alphablend + Alpha-Test", bitsWith(AlphaBlend[0], AlphaBlend[1], GRADIENT_MODULATE, 1, DETAILCOLOR_DISABLE, DETAILALPHA_SCALE, FOG_DISABLE, 1), 0, 1), 0.3f),
		fading(tile("Ausblenden 0: Alpha-Test Schwelle 0", bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, DETAILCOLOR_DISABLE, DETAILALPHA_SCALE, FOG_DISABLE, 1), 0, 1), 0.0f),
	};

	const float cellW = float(Width) / Columns;
	const float cellH = float(Height) / Rows;
	int index = 0;
	for (const W3DTile& t : tiles)
	{
		const float x0 = float(int(index % Columns) * cellW) + 6.0f;
		const float y0 = float(int(index / Columns) * cellH) + 6.0f;
		if (list)
			std::printf("%2d  %-48s 0x%08X\n", index, t.name, t.bits);
		makeQuad(quad, x0, y0, x0 + cellW - 12.0f, y0 + cellH - 12.0f, 10.0f, 80.0f, false, false);
		DrawItem item = quadItem(t.bits, false, quad, t.t0, t.t1);
		std::memcpy(item.bump.matrix, t.bumpMatrix, sizeof(item.bump.matrix));
		item.bump.luminanceScale = t.luminance[0];
		item.bump.luminanceOffset = t.luminance[1];
		item.alphaRef = t.alphaRef;
		scene.items.push_back(item);
		++index;
	}
	// The same with fog on (the global switch), so fog also sees the missing-texture results.
	const uint32_t fogBits[] = {
		bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, DETAILCOLOR_SCALE, 0, FOG_ENABLE),
		bitsWith(SRCBLEND_ONE, DSTBLEND_ONE, GRADIENT_ADD, 1, 0, 0, FOG_SCALE_FRAGMENT, 0, 1, PASS_LEQUAL, 0),
		bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1, 0, 0, FOG_WHITE),
	};
	for (uint32_t bits : fogBits)
	{
		const float x0 = float(int(index % Columns) * cellW) + 6.0f;
		const float y0 = float(int(index / Columns) * cellH) + 6.0f;
		if (list)
			std::printf("%2d  %-48s 0x%08X\n", index, "Nebel, ohne Textur 0", bits);
		makeQuad(quad, x0, y0, x0 + cellW - 12.0f, y0 + cellH - 12.0f, 10.0f, 80.0f, false, false);
		scene.items.push_back(quadItem(bits, true, quad, -1, 1));
		++index;
	}
	return scene;
}

//-----------------------------------------------------------------------------
// Lighting scene: one lit sphere per tile
//-----------------------------------------------------------------------------

constexpr float SphereRadius = 40.0f;
constexpr float SphereDepth = 300.0f;

/// Sphere around the origin, counter-clockwise on screen; colours vary over the surface
/// so the COLOR1/COLOR2 material sources are visible.
std::vector<Vertex> makeSphere(float radius)
{
	const int rings = 16, segments = 24;
	auto vertex = [&](int ring, int seg) {
		const float theta = 3.14159265f * ring / rings;        // 0 = top (screen y down: -y)
		const float phi = 2.0f * 3.14159265f * seg / segments;
		const float nx = std::sin(theta) * std::cos(phi);
		const float ny = -std::cos(theta);
		const float nz = std::sin(theta) * std::sin(phi);
		Vertex v = {};
		v.position[0] = nx * radius;
		v.position[1] = ny * radius;
		v.position[2] = nz * radius;
		v.normal[0] = nx;
		v.normal[1] = ny;
		v.normal[2] = nz;
		const uint32_t r = uint32_t(127.5f + 127.5f * nx), g = uint32_t(127.5f + 127.5f * ny), b = uint32_t(127.5f - 127.5f * nz);
		v.diffuse = 0xC0000000u | r << 16 | g << 8 | b;
		v.specular = 0xFF000000u | (255 - r) << 16 | b << 8 | g;
		v.uv0[0] = float(seg) / segments * 2.0f;
		v.uv0[1] = float(ring) / rings;
		v.uv1[0] = v.uv0[0];
		v.uv1[1] = v.uv0[1];
		return v;
	};
	std::vector<Vertex> out;
	for (int ring = 0; ring < rings; ++ring)
		for (int seg = 0; seg < segments; ++seg)
		{
			const Vertex a = vertex(ring, seg), b = vertex(ring, seg + 1), c = vertex(ring + 1, seg), d = vertex(ring + 1, seg + 1);
			out.insert(out.end(), { a, c, d, a, d, b });
		}
	return out;
}

render::Light directional(float dx, float dy, float dz, float r, float g, float b)
{
	render::Light l;
	l.type = render::LightType::Directional;
	l.direction[0] = dx;
	l.direction[1] = dy;
	l.direction[2] = dz;
	l.diffuse[0] = r;
	l.diffuse[1] = g;
	l.diffuse[2] = b;
	l.diffuse[3] = 1.0f;
	return l;
}

render::Light pointLight(float x, float y, float z, float r, float g, float b, float range, float a0, float a1, float a2)
{
	render::Light l;
	l.type = render::LightType::Point;
	l.position[0] = x;
	l.position[1] = y;
	l.position[2] = z;
	l.diffuse[0] = r;
	l.diffuse[1] = g;
	l.diffuse[2] = b;
	l.diffuse[3] = 1.0f;
	l.range = range;
	l.attenuation0 = a0;
	l.attenuation1 = a1;
	l.attenuation2 = a2;
	return l;
}

void setColor(float c[4], float r, float g, float b, float a = 1.0f)
{
	c[0] = r;
	c[1] = g;
	c[2] = b;
	c[3] = a;
}

const uint32_t LitBits = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 0);
const uint32_t LitSpecularBits = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 0, 0, 0, FOG_DISABLE, 0, 1);

Scene buildLightingScene(bool list)
{
	Scene scene;
	scene.centered = true;
	scene.zRange = 1000.0f;
	// Camera in the middle of the screen, looking along +z (pixel coordinates, y down).
	scene.view[3][0] = -float(Width) / 2;
	scene.view[3][1] = -float(Height) / 2;

	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 900.0f, 900.0f, false, true);
	DrawItem bg = quadItem(BackgroundBits, false, quad, 2, -1);
	scene.items.push_back(bg);

	const std::vector<Vertex> sphere = makeSphere(SphereRadius);
	const int columns = 8, rows = 4;
	const float cellW = float(Width) / columns, cellH = float(Height) / rows;
	int index = 0;
	auto add = [&](const char* name, auto setup) {
		DrawItem item;
		item.bits = LitBits;
		item.vertices = sphere;
		const float cx = (index % columns + 0.5f) * cellW, cy = (index / columns + 0.5f) * cellH;
		item.world[3][0] = cx;
		item.world[3][1] = cy;
		item.world[3][2] = SphereDepth;
		item.material.lighting = true;
		setColor(item.material.diffuse, 1, 1, 1);
		setColor(item.material.ambient, 1, 1, 1);
		item.lighting.lightCount = 1;
		item.lighting.lights[0] = directional(0.5f, 0.6f, 0.6f, 1, 1, 1);
		setup(item, cx, cy);
		if (list)
			std::printf("%2d  %s\n", index, name);
		scene.items.push_back(item);
		++index;
	};

	add("directional white", [](DrawItem&, float, float) {});
	add("directional coloured + global ambient", [](DrawItem& it, float, float) {
		it.lighting.lights[0] = directional(-0.6f, 0.3f, 0.7f, 1.0f, 0.6f, 0.2f);
		it.lighting.globalAmbient = 0xFF203050;
	});
	add("two directional, ambient material colour", [](DrawItem& it, float, float) {
		it.lighting.lightCount = 2;
		it.lighting.lights[1] = directional(-0.7f, -0.2f, 0.5f, 0.2f, 0.4f, 1.0f);
		it.lighting.globalAmbient = 0xFF404040;
		setColor(it.material.ambient, 0.2f, 1.0f, 0.3f);
	});
	add("point light near", [](DrawItem& it, float cx, float cy) {
		it.lighting.lights[0] = pointLight(cx - 50, cy - 40, SphereDepth - 60, 1, 0.9f, 0.6f, 1000, 1, 0, 0);
	});
	add("point light range cut-off", [](DrawItem& it, float cx, float cy) {
		it.lighting.lights[0] = pointLight(cx + 50, cy, SphereDepth - 30, 1, 1, 1, 75, 1, 0, 0);
	});
	add("point light engine attenuation", [](DrawItem& it, float cx, float cy) {
		// LightEnvironment point light: a0 = 1, a1 = 0.1 / inner, a2 = 8 / outer^2
		const float inner = 30.0f, outer = 120.0f;
		it.lighting.lights[0] = pointLight(cx - 30, cy + 30, SphereDepth - 50, 1, 1, 1, outer, 1, 0.1f / inner, 8.0f / (outer * outer));
		setColor(it.lighting.lights[0].ambient, 0.3f, 0.1f, 0.1f);
	});
	// Spot lights only in the falloff band between the cones. Inside the inner cone the AMD
	// D3D8/9 driver does not clamp the spot factor to 1 (the Direct3D specification does);
	// the game never sends spot lights to Direct3D, so we follow the specification.
	// See Wissen/D3D8-Verhalten.md in the vault.
	add("spot light, falloff band", [](DrawItem& it, float cx, float cy) {
		render::Light l = pointLight(cx - 20, cy - 20, SphereDepth - 150, 0.3f, 1, 0.4f, 1000, 1, 0, 0);
		l.type = render::LightType::Spot;
		l.direction[0] = 0.1f;
		l.direction[1] = 0.1f;
		l.direction[2] = 1.0f;
		l.theta = 0.02f;
		l.phi = 0.6f;
		l.falloff = 2.0f;
		it.lighting.lights[0] = l;
	});
	add("spot light, falloff 1, wide", [](DrawItem& it, float cx, float cy) {
		render::Light l = pointLight(cx + 10, cy, SphereDepth - 120, 1, 0.8f, 0.6f, 1000, 1, 0, 0);
		l.type = render::LightType::Spot;
		l.theta = 0.01f;
		l.phi = 0.9f;
		l.falloff = 1.0f;
		it.lighting.lights[0] = l;
		it.lighting.globalAmbient = 0xFF202020;
	});
	add("specular power 10", [](DrawItem& it, float, float) {
		it.bits = LitSpecularBits;
		setColor(it.lighting.lights[0].specular, 1, 1, 1);
		setColor(it.material.specular, 1, 1, 1);
		it.material.power = 10.0f;
		setColor(it.material.diffuse, 0.5f, 0.1f, 0.1f);
	});
	add("specular power 50 coloured", [](DrawItem& it, float, float) {
		it.bits = LitSpecularBits;
		setColor(it.lighting.lights[0].specular, 1, 1, 1);
		setColor(it.material.specular, 0.4f, 0.8f, 1.0f);
		it.material.power = 50.0f;
		setColor(it.material.diffuse, 0.2f, 0.2f, 0.3f);
	});
	add("specular, local viewer off", [](DrawItem& it, float, float) {
		it.bits = LitSpecularBits;
		it.lighting.localViewer = false;
		setColor(it.lighting.lights[0].specular, 1, 1, 1);
		setColor(it.material.specular, 1, 1, 1);
		it.material.power = 10.0f;
		setColor(it.material.diffuse, 0.1f, 0.3f, 0.1f);
	});
	add("specular from point light", [](DrawItem& it, float cx, float cy) {
		it.bits = LitSpecularBits;
		it.lighting.lights[0] = pointLight(cx + 40, cy - 40, SphereDepth - 80, 0.6f, 0.6f, 0.6f, 1000, 1, 0, 0);
		setColor(it.lighting.lights[0].specular, 1, 0.8f, 0.5f);
		setColor(it.material.specular, 1, 1, 1);
		it.material.power = 20.0f;
	});
	add("diffuse source COLOR1", [](DrawItem& it, float, float) {
		it.material.diffuseSource = render::ColorSource::Color1;
	});
	add("ambient source COLOR1", [](DrawItem& it, float, float) {
		it.material.ambientSource = render::ColorSource::Color1;
		it.lighting.globalAmbient = 0xFF808080;
		setColor(it.material.diffuse, 0.2f, 0.2f, 0.2f);
	});
	add("emissive source COLOR1", [](DrawItem& it, float, float) {
		it.material.emissiveSource = render::ColorSource::Color1;
		setColor(it.material.diffuse, 0.3f, 0.3f, 0.3f);
	});
	add("emissive source COLOR2", [](DrawItem& it, float, float) {
		it.material.emissiveSource = render::ColorSource::Color2;
		setColor(it.material.diffuse, 0.3f, 0.3f, 0.3f);
	});
	add("specular source COLOR2", [](DrawItem& it, float, float) {
		it.bits = LitSpecularBits;
		it.material.specularSource = render::ColorSource::Color2;
		setColor(it.lighting.lights[0].specular, 1, 1, 1);
		it.material.power = 8.0f;
		setColor(it.material.diffuse, 0.2f, 0.2f, 0.2f);
	});
	add("emissive material", [](DrawItem& it, float, float) {
		setColor(it.material.emissive, 0.3f, 0.0f, 0.4f);
		setColor(it.material.diffuse, 0.5f, 0.5f, 0.5f);
	});
	add("non-uniform scale, normals not normalised", [](DrawItem& it, float, float) {
		it.world[0][0] = 1.4f;
		it.world[1][1] = 0.7f;
	});
	add("non-uniform scale, NORMALIZENORMALS", [](DrawItem& it, float, float) {
		it.world[0][0] = 1.4f;
		it.world[1][1] = 0.7f;
		it.lighting.normalizeNormals = true;
	});
	add("uniform scale 0.6, not normalised", [](DrawItem& it, float, float) {
		it.world[0][0] = it.world[1][1] = it.world[2][2] = 0.6f;
	});
	add("lighting off", [](DrawItem& it, float, float) {
		it.material.lighting = false;
	});
	add("lit + texture", [](DrawItem& it, float, float) {
		it.bits = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1);
		it.texture0 = 0;
		it.lighting.globalAmbient = 0xFF303030;
	});
	add("lit + texture + detail + specular", [](DrawItem& it, float, float) {
		it.bits = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, DETAILCOLOR_SCALE2X, 0, FOG_DISABLE, 0, 1);
		it.texture0 = 0;
		it.texture1 = 1;
		setColor(it.lighting.lights[0].specular, 1, 1, 1);
		setColor(it.material.specular, 0.5f, 0.5f, 0.5f);
		it.material.power = 15.0f;
	});
	add("material alpha 0.5, alpha blend", [](DrawItem& it, float, float) {
		it.bits = bitsWith(SRCBLEND_SRC_ALPHA, DSTBLEND_ONE_MINUS_SRC_ALPHA, GRADIENT_MODULATE, 0, 0, 0, FOG_DISABLE, 0, 0, PASS_LEQUAL, 0);
		setColor(it.material.diffuse, 1.0f, 0.8f, 0.2f, 0.5f);
	});
	add("vertex alpha via COLOR1, alpha blend", [](DrawItem& it, float, float) {
		it.bits = bitsWith(SRCBLEND_SRC_ALPHA, DSTBLEND_ONE_MINUS_SRC_ALPHA, GRADIENT_MODULATE, 0, 0, 0, FOG_DISABLE, 0, 0, PASS_LEQUAL, 0);
		it.material.diffuseSource = render::ColorSource::Color1;
	});
	add("global ambient only, no lights", [](DrawItem& it, float, float) {
		it.lighting.lightCount = 0;
		it.lighting.globalAmbient = 0xFF6080A0;
	});
	add("engine light environment (4 lights)", [](DrawItem& it, float cx, float cy) {
		it.bits = LitSpecularBits;
		it.lighting.lightCount = 4;
		it.lighting.lights[0] = directional(0.4f, 0.5f, 0.75f, 0.9f, 0.85f, 0.7f);
		setColor(it.lighting.lights[0].specular, 1, 1, 1); // Set_Light_Environment: light 0 gets white specular
		it.lighting.lights[1] = directional(-0.8f, 0.2f, 0.5f, 0.2f, 0.25f, 0.4f);
		it.lighting.lights[2] = directional(0.0f, -0.9f, 0.3f, 0.15f, 0.1f, 0.1f);
		it.lighting.lights[3] = pointLight(cx + 30, cy + 40, SphereDepth - 60, 1.0f, 0.4f, 0.1f, 150, 1, 0.1f / 20, 8.0f / (150 * 150));
		it.lighting.globalAmbient = 0xFF303438;
		setColor(it.material.specular, 0.3f, 0.3f, 0.3f);
		it.material.power = 12.0f;
	});
	add("fog on lit sphere", [](DrawItem& it, float, float) {
		it.bits = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 0, 0, 0, FOG_ENABLE);
		it.fog = true;
	});
	return scene;
}

//-----------------------------------------------------------------------------
// Texture coordinate scene: the states the texture mappers set
//-----------------------------------------------------------------------------

void setMatrix(float m[4][4], std::initializer_list<float> values)
{
	auto it = values.begin();
	for (int r = 0; r < 4; ++r)
		for (int c = 0; c < 4; ++c)
			m[r][c] = *it++;
}

Scene buildTexCoordScene(bool list)
{
	Scene scene;
	scene.centered = true;
	scene.zRange = 1000.0f;
	scene.view[3][0] = -float(Width) / 2;
	scene.view[3][1] = -float(Height) / 2;

	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 900.0f, 900.0f, false, true);
	scene.items.push_back(quadItem(BackgroundBits, false, quad, 2, -1));

	const uint32_t TexOnly = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1);
	const uint32_t DetailOnly = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, DETAILCOLOR_DETAIL);
	const uint32_t Bump = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_BUMPENVMAP, 1, DETAILCOLOR_DETAIL);

	const std::vector<Vertex> sphere = makeSphere(SphereRadius);
	const int columns = 6, rows = 4;
	const float cellW = float(Width) / columns, cellH = float(Height) / rows;
	int index = 0;
	// shape: false = quad, true = sphere
	auto add = [&](const char* name, bool useSphere, uint32_t bits, auto setup) {
		DrawItem item;
		item.bits = bits;
		item.texture0 = 0;
		item.texture1 = 1;
		const float cx = (index % columns + 0.5f) * cellW, cy = (index / columns + 0.5f) * cellH;
		if (useSphere)
		{
			item.vertices = sphere;
			item.world[3][0] = cx;
			item.world[3][1] = cy;
			item.world[3][2] = SphereDepth;
		}
		else
		{
			Vertex q[6];
			makeQuad(q, cx - cellW * 0.42f, cy - cellH * 0.42f, cx + cellW * 0.42f, cy + cellH * 0.42f, SphereDepth, SphereDepth, false, false);
			for (Vertex& v : q)
				v.diffuse = v.specular = 0xFFFFFFFF;
			item.vertices.assign(q, q + 6);
		}
		setup(item);
		if (list)
			std::printf("%2d  %s\n", index, name);
		scene.items.push_back(item);
		++index;
	};
	using render::TexCoordSource;

	add("no transform", false, TexOnly, [](DrawItem&) {});
	add("scale 2x3 (ScaleTextureMapper)", false, TexOnly, [](DrawItem& it) {
		it.coords[0].transform.count = 2;
		setMatrix(it.coords[0].matrix, { 2, 0, 0, 0, 0, 3, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1 });
	});
	add("scale + offset in row 3 (LinearOffset)", false, TexOnly, [](DrawItem& it) {
		it.coords[0].transform.count = 2;
		setMatrix(it.coords[0].matrix, { 1.5f, 0, 0, 0, 0, 1.5f, 0, 0, 0.25f, 0.4f, 1, 0, 0, 0, 0, 1 });
	});
	add("offset in row 4 (padding check)", false, TexOnly, [](DrawItem& it) {
		it.coords[0].transform.count = 2;
		setMatrix(it.coords[0].matrix, { 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0.3f, 0.3f, 0, 1 });
	});
	add("rotation about centre (RotateTextureMapper)", false, TexOnly, [](DrawItem& it) {
		const float a = 0.6f, c = std::cos(a), s = std::sin(a);
		it.coords[0].transform.count = 2;
		setMatrix(it.coords[0].matrix, { c, s, 0, 0, -s, c, 0, 0, 0.5f - 0.5f * c + 0.5f * s, 0.5f - 0.5f * s - 0.5f * c, 1, 0, 0, 0, 0, 1 });
	});
	add("stage 0 uses UV set 1", false, TexOnly, [](DrawItem& it) {
		it.coords[0].uvIndex = 1;
	});
	add("stage 1 scaled + rotated", false, DetailOnly, [](DrawItem& it) {
		const float a = -0.4f, c = std::cos(a), s = std::sin(a);
		it.coords[1].transform.count = 2;
		setMatrix(it.coords[1].matrix, { 1.7f * c, 1.7f * s, 0, 0, -1.7f * s, 1.7f * c, 0, 0, 0.1f, 0.2f, 1, 0, 0, 0, 0, 1 });
	});
	add("stage 1 uses UV set 0", false, DetailOnly, [](DrawItem& it) {
		it.coords[1].uvIndex = 0;
	});
	add("camera-space normal (ClassicEnvironment)", true, TexOnly, [](DrawItem& it) {
		it.coords[0].source = TexCoordSource::CameraSpaceNormal;
		it.coords[0].transform.count = 2;
		setMatrix(it.coords[0].matrix, { 0.5f, 0, 0, 0, 0, 0.5f, 0, 0, 0, 0, 1, 0, 0.5f, 0.5f, 0, 1 });
	});
	add("reflection vector (Environment)", true, TexOnly, [](DrawItem& it) {
		it.coords[0].source = TexCoordSource::CameraSpaceReflection;
		it.coords[0].transform.count = 2;
		setMatrix(it.coords[0].matrix, { 0.5f, 0, 0, 0, 0, 0.5f, 0, 0, 0, 0, 1, 0, 0.5f, 0.5f, 0, 1 });
	});
	add("reflection vector, local viewer off", true, TexOnly, [](DrawItem& it) {
		it.coords[0].source = TexCoordSource::CameraSpaceReflection;
		it.lighting.localViewer = false;
		it.coords[0].transform.count = 2;
		setMatrix(it.coords[0].matrix, { 0.5f, 0, 0, 0, 0, 0.5f, 0, 0, 0, 0, 1, 0, 0.5f, 0.5f, 0, 1 });
	});
	add("camera-space normal, no transform", true, TexOnly, [](DrawItem& it) {
		it.coords[0].source = TexCoordSource::CameraSpaceNormal;
	});
	add("camera-space normal, scaled sphere, NORMALIZENORMALS", true, TexOnly, [](DrawItem& it) {
		it.coords[0].source = TexCoordSource::CameraSpaceNormal;
		it.world[0][0] = 1.3f;
		it.world[1][1] = 0.8f;
		it.lighting.normalizeNormals = true;
	});
	add("camera-space position / 64", false, TexOnly, [](DrawItem& it) {
		it.coords[0].source = TexCoordSource::CameraSpacePosition;
		it.coords[0].transform.count = 2;
		setMatrix(it.coords[0].matrix, { 1.0f / 64, 0, 0, 0, 0, 1.0f / 64, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1 });
	});
	add("projected count 3 (ScreenMapper)", true, TexOnly, [](DrawItem& it) {
		it.coords[0].source = TexCoordSource::CameraSpacePosition;
		it.coords[0].transform.count = 3;
		it.coords[0].transform.projected = true;
		// (x, y, z) -> (x / 64, y / 64, z / 300): divided by depth
		setMatrix(it.coords[0].matrix, { 1.0f / 64, 0, 0, 0, 0, 1.0f / 64, 0, 0, 0, 0, 1.0f / 300, 0, 0, 0, 0, 1 });
	});
	add("projected count 4", true, TexOnly, [](DrawItem& it) {
		it.coords[0].source = TexCoordSource::CameraSpacePosition;
		it.coords[0].transform.count = 4;
		it.coords[0].transform.projected = true;
		setMatrix(it.coords[0].matrix, { 1.0f / 50, 0, 0, 0, 0, 1.0f / 50, 0, 0, 0, 0, 0, 1.0f / 280, 0.2f, 0.1f, 0, 0 });
	});
	add("count 3, not projected", true, TexOnly, [](DrawItem& it) {
		it.coords[0].source = TexCoordSource::CameraSpaceNormal;
		it.coords[0].transform.count = 3;
		setMatrix(it.coords[0].matrix, { 0.7f, 0.1f, 0, 0, -0.1f, 0.7f, 0, 0, 0.3f, 0.2f, 1, 0, 0.5f, 0.5f, 0, 1 });
	});
	add("bump env, rotation 0.08 (BumpEnvTextureMapper)", false, Bump, [](DrawItem& it) {
		it.texture0 = BumpTexture;
		const float a = 0.7f, s = 0.08f;
		it.bump.matrix[0] = s * std::cos(a);
		it.bump.matrix[1] = -s * std::sin(a);
		it.bump.matrix[2] = s * std::sin(a);
		it.bump.matrix[3] = s * std::cos(a);
	});
	add("bump env, strong", false, Bump, [](DrawItem& it) {
		it.texture0 = BumpTexture;
		it.bump.matrix[0] = 0.25f;
		it.bump.matrix[3] = 0.15f;
	});
	add("bump env + stage 1 transform", false, Bump, [](DrawItem& it) {
		it.texture0 = BumpTexture;
		it.bump.matrix[0] = 0.06f;
		it.bump.matrix[1] = 0.03f;
		it.bump.matrix[2] = -0.03f;
		it.bump.matrix[3] = 0.06f;
		it.coords[1].transform.count = 2;
		setMatrix(it.coords[1].matrix, { 0.8f, 0, 0, 0, 0, 0.8f, 0, 0, 0.3f, 0.1f, 1, 0, 0, 0, 0, 1 });
	});
	add("bump env, zero matrix", false, Bump, [](DrawItem& it) {
		it.texture0 = BumpTexture;
	});
	add("env map on lit sphere", true, bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1), [](DrawItem& it) {
		it.material.lighting = true;
		it.lighting.lightCount = 1;
		it.lighting.lights[0] = directional(0.5f, 0.6f, 0.6f, 1, 1, 1);
		it.lighting.globalAmbient = 0xFF404040;
		it.coords[0].source = TexCoordSource::CameraSpaceReflection;
		it.coords[0].transform.count = 2;
		setMatrix(it.coords[0].matrix, { 0.5f, 0, 0, 0, 0, 0.5f, 0, 0, 0, 0, 1, 0, 0.5f, 0.5f, 0, 1 });
	});
	return scene;
}

//-----------------------------------------------------------------------------
// Vertex format scene: the vertex formats of the engine (WW3D2/vertexformat.h)
//-----------------------------------------------------------------------------

Scene buildVertexFormatScene(bool list)
{
	using namespace render::vertex;
	Scene scene;
	scene.centered = true;
	scene.zRange = 1000.0f;
	scene.view[3][0] = -float(Width) / 2;
	scene.view[3][1] = -float(Height) / 2;

	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 900.0f, 900.0f, false, true);
	scene.items.push_back(quadItem(BackgroundBits, false, quad, 2, -1));

	const uint32_t TexOnly = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1);
	const uint32_t TexModulate = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1);
	const uint32_t Detail = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, DETAILCOLOR_SCALE2X);
	const uint32_t Untextured = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 0);
	const uint32_t AlphaBlend = bitsWith(SRCBLEND_SRC_ALPHA, DSTBLEND_ONE_MINUS_SRC_ALPHA, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE, 0, 0, PASS_LEQUAL, 0);

	const std::vector<Vertex> sphere = makeSphere(SphereRadius);
	const int columns = 6, rows = 5;
	const float cellW = float(Width) / columns, cellH = float(Height) / rows;
	int index = 0;
	enum Shape { QuadShape, SphereShape, ScreenQuad };
	auto add = [&](const char* name, Shape shape, uint32_t code, uint32_t bits, auto setup) {
		DrawItem item;
		item.bits = bits;
		item.texture0 = 0;
		item.texture1 = 1;
		item.format = code;
		const float cx = (index % columns + 0.5f) * cellW, cy = (index / columns + 0.5f) * cellH;
		std::vector<Vertex> vertices;
		std::vector<float> rhw;
		if (shape == SphereShape)
		{
			vertices = sphere;
			item.world[3][0] = cx;
			item.world[3][1] = cy;
			item.world[3][2] = SphereDepth;
			item.material.lighting = true;
			item.lighting.lightCount = 1;
			item.lighting.lights[0] = directional(0.5f, 0.6f, 0.6f, 1.0f, 0.95f, 0.85f);
			item.lighting.globalAmbient = 0xFF404040;
		}
		else
		{
			// Screen quads use integer pixel edges: they hit pixel centres exactly in
			// Direct3D 8, so the fill rule decides and must match.
			const float x0 = std::floor(cx - cellW * 0.42f), x1 = std::floor(cx + cellW * 0.42f);
			const float y0 = std::floor(cy - cellH * 0.42f), y1 = std::floor(cy + cellH * 0.42f);
			const float z = shape == ScreenQuad ? 0.5f : SphereDepth;
			makeQuad(quad, x0, y0, x1, y1, z, z, false, false);
			vertices.assign(quad, quad + 6);
		}
		setup(item, vertices, rhw);
		item.raw = pack(code, vertices, rhw);
		if (list)
			std::printf("%2d  %s\n", index, name);
		scene.items.push_back(std::move(item));
		++index;
	};
	auto none = [](DrawItem&, std::vector<Vertex>&, std::vector<float>&) {};
	auto spheresWithTexture = [](DrawItem& it, std::vector<Vertex>&, std::vector<float>&) { it.bits = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1); };

	add("XYZ (white default diffuse)", QuadShape, XYZ, Untextured, none);
	add("XYZ | DIFFUSE", QuadShape, XYZ | Diffuse, Untextured, none);
	add("XYZ | UV1", QuadShape, XYZ | uv(1), TexModulate, none);
	add("XYZDUV1", QuadShape, XYZ | Diffuse | uv(1), TexModulate, none);
	add("XYZDUV2 detail", QuadShape, XYZ | Diffuse | uv(2), Detail, none);
	add("XYZ | DIFFUSE | SPECULAR | UV1", QuadShape, XYZ | Diffuse | Specular | uv(1), bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_DISABLE, 0, 1), none);
	add("XYZN lit (material colour)", SphereShape, XYZ | Normal, Untextured, none);
	add("XYZN lit, source COLOR1 missing -> material", SphereShape, XYZ | Normal, Untextured, [](DrawItem& it, std::vector<Vertex>&, std::vector<float>&) {
		it.material.diffuseSource = render::ColorSource::Color1;
		it.material.ambientSource = render::ColorSource::Color1;
		setColor(it.material.diffuse, 0.3f, 0.9f, 0.4f);
		setColor(it.material.ambient, 0.3f, 0.9f, 0.4f);
	});
	add("XYZNUV1 lit", SphereShape, XYZ | Normal | uv(1), Untextured, spheresWithTexture);
	add("XYZNDUV1 lit, COLOR1", SphereShape, XYZ | Normal | Diffuse | uv(1), Untextured, [](DrawItem& it, std::vector<Vertex>&, std::vector<float>&) {
		it.bits = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1);
		it.material.diffuseSource = render::ColorSource::Color1;
	});
	add("XYZ | NORMAL | DIFFUSE | SPECULAR | UV8 (most a model can have), stage 1 = set 7", QuadShape,
		XYZ | Normal | Diffuse | Specular | uv(8), Detail, [](DrawItem& it, std::vector<Vertex>&, std::vector<float>&) { it.coords[1].uvIndex = 7; });
	add("range fog on lit sphere", SphereShape, XYZ | Normal | Diffuse, Untextured, [](DrawItem& it, std::vector<Vertex>&, std::vector<float>&) {
		it.bits = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 0, 0, 0, FOG_ENABLE);
		it.fog = true;
		it.rangeFog = true;
	});
	add("XYZRHW | DIFFUSE (2D)", ScreenQuad, XYZRHW | Diffuse, Untextured, none);
	add("XYZRHW | DIFFUSE | UV1 alpha blended (2D UI)", ScreenQuad, XYZRHW | Diffuse | uv(1), AlphaBlend, none);
	add("XYZRHW | DIFFUSE | SPECULAR | UV1, fog from specular alpha", ScreenQuad, XYZRHW | Diffuse | Specular | uv(1),
		bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1, 0, 0, FOG_ENABLE, 0, 1), [](DrawItem& it, std::vector<Vertex>& v, std::vector<float>&) {
			it.fog = true;
			const uint32_t fogAlpha[4] = { 0xFF000000, 0x80000000, 0x20000000, 0x00000000 };
			for (size_t i = 0; i < v.size(); ++i)
				v[i].specular = (v[i].specular & 0x00FFFFFF) | fogAlpha[(v[i].uv0[0] > 0.5f ? 1 : 0) + (v[i].uv0[1] > 0.5f ? 2 : 0)];
		});
	add("XYZRHW | UV1 with texture matrix", ScreenQuad, XYZRHW | uv(1), TexOnly, [](DrawItem& it, std::vector<Vertex>&, std::vector<float>&) {
		it.coords[0].transform.count = 2;
		setMatrix(it.coords[0].matrix, { 2, 0, 0, 0, 0, 2, 0, 0, 0.25f, 0.25f, 1, 0, 0, 0, 0, 1 });
	});
	add("XYZRHW perspective (rhw 1 / 0.25)", ScreenQuad, XYZRHW | Diffuse | uv(1), TexModulate, [](DrawItem&, std::vector<Vertex>& v, std::vector<float>& rhw) {
		for (Vertex& x : v)
		{
			rhw.push_back(x.uv0[0] > 0.5f ? 0.25f : 1.0f);
			x.uv0[0] *= 3.0f;
			x.uv0[1] *= 3.0f;
		}
	});
	add("XYZRHW | DIFFUSE | UV2 detail", ScreenQuad, XYZRHW | Diffuse | uv(2), Detail, none);
	add("XYZRHW | UV1 count 2 projected", ScreenQuad, XYZRHW | uv(1), TexOnly, [](DrawItem& it, std::vector<Vertex>&, std::vector<float>&) {
		it.coords[0].transform.count = 2;
		it.coords[0].transform.projected = true;
	});
	add("XYZ UV1 count 2 projected, identity", QuadShape, XYZ | uv(1), TexOnly, [](DrawItem& it, std::vector<Vertex>&, std::vector<float>&) {
		it.coords[0].transform.count = 2;
		it.coords[0].transform.projected = true;
	});
	return scene;
}

//-----------------------------------------------------------------------------
// Texture format scene: every Direct3D 8 texture format the engine knows
//-----------------------------------------------------------------------------

/// Whether this machine's Direct3D 8 driver can create a texture of the format.
bool d3d8TextureSupported(uint32_t format)
{
	static IDirect3D8* d3d = Direct3DCreate8(D3D_SDK_VERSION);
	return d3d && SUCCEEDED(d3d->CheckDeviceFormat(D3DADAPTER_DEFAULT, D3DDEVTYPE_HAL, D3DFMT_X8R8G8B8, 0, D3DRTYPE_TEXTURE, D3DFORMAT(format)));
}

struct Lcg
{
	uint32_t state = 12345;
	uint32_t next() { state = state * 1664525u + 1013904223u; return state >> 8; }
};

uint32_t quantize(float v, uint32_t bits)
{
	return uint32_t(std::lround(std::clamp(v, 0.0f, 1.0f) * float((1u << bits) - 1)));
}

/// Signed n-bit two's complement value of v in [-1, 1].
uint32_t quantizeSigned(float v, uint32_t bits)
{
	const float maxValue = float((1u << (bits - 1)) - 1);
	return uint32_t(int32_t(std::lround(std::clamp(v, -1.0f, 1.0f) * maxValue))) & ((1u << bits) - 1);
}

uint16_t encode565(float r, float g, float b)
{
	return uint16_t((quantize(r, 5) << 11) | (quantize(g, 6) << 5) | quantize(b, 5));
}

/// A test pattern in the given format: colour ramps, a blue checker, a diagonal alpha
/// ramp; unused (X) bits carry garbage so a renderer that reads them shows it.
TestTexture makeFormatTexture(uint32_t format)
{
	using namespace render::d3dfmt;
	TestTexture t;
	t.format = format;
	t.width = t.height = 32;
	const render::TextureFormatInfo* info = render::textureFormatInfo(format);
	const uint32_t pitch = render::sourceRowPitch(format, t.width);
	t.data.assign(size_t(pitch) * render::sourceRowCount(format, t.height), 0);
	Lcg rng;

	if (info->paletted)
	{
		t.palette.resize(256);
		for (uint32_t i = 0; i < 256; ++i)
		{
			const float h = float(i) / 256.0f;
			const uint32_t r = quantize(0.5f + 0.5f * std::sin(h * 6.2831853f), 8);
			const uint32_t g = quantize(0.5f + 0.5f * std::sin(h * 6.2831853f + 2.1f), 8);
			const uint32_t b = quantize(0.5f + 0.5f * std::sin(h * 6.2831853f + 4.2f), 8);
			t.palette[i] = ((255 - i) << 24) | (r << 16) | (g << 8) | b;
		}
	}

	if (info->compressed)
	{
		const uint32_t blocks = t.width / 4;
		for (uint32_t by = 0; by < blocks; ++by)
			for (uint32_t bx = 0; bx < blocks; ++bx)
			{
				uint8_t* block = &t.data[size_t(by) * pitch + size_t(bx) * info->bytes];
				const float u = float(bx) / (blocks - 1), v = float(by) / (blocks - 1);
				uint16_t c0 = encode565(u, v, 0.8f), c1 = encode565(1.0f - u, 0.3f, v);
				uint8_t* color = block;
				if (format == DXT1)
				{
					// Half of the blocks use the three-colour mode (c0 <= c1) with transparent texels.
					if (((bx + by) & 1) == (c0 > c1 ? 1u : 0u))
						std::swap(c0, c1);
				}
				else
				{
					color = block + 8;
					if (c0 < c1)
						std::swap(c0, c1); // DXT2..5 always decode four colours
					if (format == DXT2 || format == DXT3)
						for (int i = 0; i < 8; ++i)
							block[i] = uint8_t(rng.next());
					else
					{
						uint8_t a0 = uint8_t(40 + 200 * u), a1 = uint8_t(230 - 180 * v);
						if (((bx + by) & 1) == (a0 > a1 ? 1u : 0u))
							std::swap(a0, a1); // both alpha modes (8 and 6 interpolated values)
						block[0] = a0;
						block[1] = a1;
						for (int i = 2; i < 8; ++i)
							block[i] = uint8_t(rng.next());
					}
				}
				std::memcpy(color, &c0, 2);
				std::memcpy(color + 2, &c1, 2);
				const uint32_t indices = rng.next() ^ (rng.next() << 16);
				std::memcpy(color + 4, &indices, 4);
			}
		return t;
	}

	for (uint32_t y = 0; y < t.height; ++y)
		for (uint32_t x = 0; x < t.width; ++x)
		{
			uint8_t* p = &t.data[size_t(y) * pitch + size_t(x) * info->bytes];
			const float r = float(x) / (t.width - 1), g = float(y) / (t.height - 1);
			const float b = (((x / 8) + (y / 8)) & 1) ? 0.85f : 0.2f;
			const float a = float(x + y) / float(t.width + t.height - 2);
			const float l = 0.5f * (r + g);
			const float du = std::sin(float(x) * 6.2831853f / 16.0f), dv = std::cos(float(y) * 6.2831853f / 21.0f);
			const uint32_t garbage = rng.next();
			uint32_t v32 = 0;
			switch (format)
			{
			case R8G8B8: p[0] = uint8_t(quantize(b, 8)); p[1] = uint8_t(quantize(g, 8)); p[2] = uint8_t(quantize(r, 8)); break;
			case A8R8G8B8: v32 = (quantize(a, 8) << 24) | (quantize(r, 8) << 16) | (quantize(g, 8) << 8) | quantize(b, 8); break;
			case X8R8G8B8: v32 = (garbage << 24) | (quantize(r, 8) << 16) | (quantize(g, 8) << 8) | quantize(b, 8); break;
			case R5G6B5: v32 = encode565(r, g, b); break;
			case X1R5G5B5: v32 = ((garbage & 1) << 15) | (quantize(r, 5) << 10) | (quantize(g, 5) << 5) | quantize(b, 5); break;
			case A1R5G5B5: v32 = ((a >= 0.5f ? 1u : 0u) << 15) | (quantize(r, 5) << 10) | (quantize(g, 5) << 5) | quantize(b, 5); break;
			case A4R4G4B4: v32 = (quantize(a, 4) << 12) | (quantize(r, 4) << 8) | (quantize(g, 4) << 4) | quantize(b, 4); break;
			case X4R4G4B4: v32 = ((garbage & 15) << 12) | (quantize(r, 4) << 8) | (quantize(g, 4) << 4) | quantize(b, 4); break;
			case R3G3B2: v32 = (quantize(r, 3) << 5) | (quantize(g, 3) << 2) | quantize(b, 2); break;
			case A8R3G3B2: v32 = (quantize(a, 8) << 8) | (quantize(r, 3) << 5) | (quantize(g, 3) << 2) | quantize(b, 2); break;
			case A8: v32 = quantize(a, 8); break;
			case P8: v32 = (x / 2 + (y / 2) * 16) & 255; break;
			case A8P8: v32 = (quantize(a, 8) << 8) | ((x / 2 + (y / 2) * 16) & 255); break;
			case L8: v32 = quantize(l, 8); break;
			case A8L8: v32 = (quantize(a, 8) << 8) | quantize(l, 8); break;
			case A4L4: v32 = (quantize(a, 4) << 4) | quantize(l, 4); break;
			case V8U8: v32 = (quantizeSigned(dv, 8) << 8) | quantizeSigned(du, 8); break;
			case L6V5U5: v32 = (quantize(l, 6) << 10) | (quantizeSigned(dv, 5) << 5) | quantizeSigned(du, 5); break;
			case X8L8V8U8: v32 = (garbage << 24) | (quantize(l, 8) << 16) | (quantizeSigned(dv, 8) << 8) | quantizeSigned(du, 8); break;
			}
			if (format != R8G8B8)
				std::memcpy(p, &v32, info->bytes);
		}
	return t;
}

Scene buildTextureFormatScene(bool list)
{
	Scene scene;
	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
	scene.items.push_back(quadItem(BackgroundBits, false, quad, 2, -1));

	struct Entry { uint32_t format; bool forceExpand; };
	std::vector<Entry> entries;
	uint32_t count = 0;
	const render::TextureFormatInfo* formats = render::textureFormats(count);
	for (uint32_t i = 0; i < count; ++i)
		entries.push_back({ formats[i].code, false });
	// The fallbacks: 16-bit formats on drivers without DXGI 1.2 support, DXT levels
	// that are not a multiple of 4 (decoded on the CPU).
	using namespace render::d3dfmt;
	for (uint32_t f : { R5G6B5, X1R5G5B5, A1R5G5B5, A4R4G4B4, X4R4G4B4, DXT1, DXT3, DXT5 })
		entries.push_back({ f, true });

	// Left square: colour only (opaque). Right square: blended with the texture's alpha.
	const uint32_t Opaque = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1);
	const uint32_t Blended = bitsWith(SRCBLEND_SRC_ALPHA, DSTBLEND_ONE_MINUS_SRC_ALPHA, GRADIENT_DISABLE, 1, 0, 0, FOG_DISABLE, 0, 0, PASS_LEQUAL, 0);
	const int columns = 8;
	const float cellW = float(Width) / columns, cellH = float(Height) / 4;
	for (size_t i = 0; i < entries.size(); ++i)
	{
		TestTexture t = makeFormatTexture(entries[i].format);
		t.forceExpand = entries[i].forceExpand;
		const bool supported = d3d8TextureSupported(t.format);
		if (!supported && t.format == L6V5U5 && d3d8TextureSupported(X8L8V8U8))
		{
			// Signed data must be filtered before it is clamped: the reference is the same
			// bump map widened to X8L8V8U8 (du, dv from 5 to 8 bits, error below 1/255).
			t.d3d8ReferenceFormat = X8L8V8U8;
			t.d3d8Reference.resize(size_t(t.width) * t.height * 4);
			for (size_t p = 0; p < size_t(t.width) * t.height; ++p)
			{
				const uint32_t c = uint32_t(t.data[p * 2]) | (uint32_t(t.data[p * 2 + 1]) << 8);
				auto widen = [](uint32_t v5) { return uint8_t(int8_t(std::lround(float(int32_t(v5 << 27) >> 27) * 127.0f / 15.0f))); };
				t.d3d8Reference[p * 4 + 0] = widen(c & 31);
				t.d3d8Reference[p * 4 + 1] = widen((c >> 5) & 31);
				t.d3d8Reference[p * 4 + 2] = uint8_t(quantize(float(c >> 10) / 63.0f, 8));
				t.d3d8Reference[p * 4 + 3] = 0;
			}
		}
		else if (!supported)
		{
			// No Direct3D 8 texture to compare with: Direct3D 8 draws the decoded colours.
			render::TextureStorage expand = { rhi::Format::B8G8R8A8_UNorm, render::TextureConversion::ToBGRA8 };
			t.d3d8Reference.resize(size_t(t.width) * t.height * 4);
			render::convertTextureLevel(t.format, expand, t.data.data(), render::sourceRowPitch(t.format, t.width),
				t.d3d8Reference.data(), t.width * 4, t.width, t.height, t.palette.empty() ? nullptr : t.palette.data());
		}
		const int texture = int(scene.textures.size());
		scene.textures.push_back(std::move(t));

		const float x = std::floor((i % columns) * cellW), y = std::floor((i / columns) * cellH);
		const float size = std::floor(cellW * 0.45f);
		const float top = y + std::floor((cellH - size) / 2);
		makeQuad(quad, x + 6, top, x + 6 + size, top + size, 50.0f, 50.0f, false, false);
		scene.items.push_back(quadItem(Opaque, false, quad, texture, -1));
		makeQuad(quad, x + 10 + size, top, x + 10 + 2 * size, top + size, 50.0f, 50.0f, false, false);
		scene.items.push_back(quadItem(Blended, false, quad, texture, -1));
		if (list)
			std::printf("%2zu  %s%s%s\n", i, render::textureFormatInfo(entries[i].format)->name,
				entries[i].forceExpand ? " (Ersatzweg B8G8R8A8)" : "", supported ? "" : "  [D3D8: nicht unterstuetzt, Referenz]");
	}
	return scene;
}

//-----------------------------------------------------------------------------
// Resource scene: mip chains, partial locks, static vertex / index buffers
//-----------------------------------------------------------------------------

/// Texels of one level of a resource-test texture; every level has its own tint so
/// the picture shows which level the GPU sampled.
std::vector<uint8_t> makeResourceLevel(uint32_t format, uint32_t width, uint32_t height, uint32_t level, Lcg& rng)
{
	using namespace render::d3dfmt;
	const uint32_t pitch = render::sourceRowPitch(format, width);
	std::vector<uint8_t> out(size_t(pitch) * render::sourceRowCount(format, height));
	static const float tints[8][3] = { { 1.0f, 0.9f, 0.8f }, { 0.3f, 0.9f, 0.4f }, { 0.3f, 0.5f, 1.0f }, { 1.0f, 0.4f, 0.3f },
		{ 1.0f, 0.9f, 0.2f }, { 0.8f, 0.3f, 1.0f }, { 0.2f, 1.0f, 1.0f }, { 1.0f, 1.0f, 1.0f } };
	const float* tint = tints[level & 7];
	if (format == DXT1)
	{
		for (size_t b = 0; b < out.size(); b += 8)
		{
			const uint16_t c0 = encode565(tint[0], tint[1], tint[2]);
			const uint16_t c1 = encode565(tint[0] * 0.3f, tint[1] * 0.3f, tint[2] * 0.3f);
			const uint32_t indices = rng.next() ^ (rng.next() << 16);
			std::memcpy(&out[b], &c0, 2);
			std::memcpy(&out[b + 2], &c1, 2);
			std::memcpy(&out[b + 4], &indices, 4);
		}
		return out;
	}
	for (uint32_t y = 0; y < height; ++y)
		for (uint32_t x = 0; x < width; ++x)
		{
			const float shade = ((x / 4 + y / 4) & 1) ? 1.0f : 0.55f;
			const float edge = (x == 0 || y == 0) ? 0.2f : 1.0f;
			const float r = tint[0] * shade * edge, g = tint[1] * shade * edge, b = tint[2] * shade * edge;
			uint8_t* p = &out[size_t(y) * pitch + size_t(x) * render::textureFormatInfo(format)->bytes];
			uint32_t v = 0;
			switch (format)
			{
			case A8R8G8B8: v = 0xFF000000u | (quantize(r, 8) << 16) | (quantize(g, 8) << 8) | quantize(b, 8); std::memcpy(p, &v, 4); break;
			case R5G6B5: v = encode565(r, g, b); std::memcpy(p, &v, 2); break;
			case A1R5G5B5: v = 0x8000u | (quantize(r, 5) << 10) | (quantize(g, 5) << 5) | quantize(b, 5); std::memcpy(p, &v, 2); break;
			case L8: p[0] = uint8_t(quantize((r + g + b) / 3.0f, 8)); break;
			}
		}
	return out;
}

TestTexture makeResourceTexture(uint32_t format, uint32_t size, Lcg& rng)
{
	TestTexture t;
	t.format = format;
	t.width = t.height = size;
	t.data = makeResourceLevel(format, size, size, 0, rng);
	for (uint32_t level = 1; (size >> level) >= 1; ++level)
		t.moreLevels.push_back(makeResourceLevel(format, size >> level, size >> level, level, rng));
	// Partial locks: on the top level and on two smaller levels (DXT on block boundaries).
	auto patch = [&](uint32_t level, LONG l, LONG tp, LONG r, LONG b) {
		TestTexture::Patch p;
		p.level = level;
		p.rect = { l, tp, r, b };
		p.bytes = makeResourceLevel(format, uint32_t(r - l), uint32_t(b - tp), 7 - level, rng);
		t.patches.push_back(std::move(p));
	};
	patch(0, 8, 8, 24, 20);
	patch(1, 4, 12, 16, 16);
	patch(2, 4, 0, 8, 4);
	return t;
}

Scene buildResourceScene(bool list)
{
	using namespace render::d3dfmt;
	Scene scene;
	scene.mipFilter = Scene::Mip::Point;
	scene.staticBuffers = true;
	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
	scene.items.push_back(quadItem(BackgroundBits, false, quad, 2, -1));

	Lcg rng;
	const uint32_t formats[] = { A8R8G8B8, DXT1, R5G6B5, L8 };
	const uint32_t Opaque = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1);
	float y = 20.0f;
	for (uint32_t f : formats)
	{
		const int texture = int(scene.textures.size());
		scene.textures.push_back(makeResourceTexture(f, 64, rng));
		// Drawn at 128, 64, 32, 16, 8, 4 pixels: magnified, then mip levels 0..4.
		float x = 20.0f;
		for (float size = 128.0f; size >= 4.0f; size /= 2)
		{
			makeQuad(quad, x, y, x + size, y + size, 50.0f, 50.0f, false, false);
			scene.items.push_back(quadItem(Opaque, false, quad, texture, -1));
			x += size + 24.0f;
		}
		if (list)
			std::printf("Zeile %d: %s, 7 Mip-Stufen, 3 Teil-Locks\n", texture - TextureCount, render::textureFormatInfo(f)->name);
		y += 160.0f;
	}
	return scene;
}

/// Trilinear filtering (MIPFILTER LINEAR, as the terrain and the trees with the trilinear
/// option): mip chains drawn smaller than the texture at sizes between two levels, so the
/// GPU blends two levels with a fraction. Square and stretched quads (the larger side
/// decides the level). A1R5G5B5 is the terrain's tile format.
Scene buildMipFilterScene(bool list)
{
	using namespace render::d3dfmt;
	Scene scene;
	scene.mipFilter = Scene::Mip::Linear;
	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
	scene.items.push_back(quadItem(BackgroundBits, false, quad, 2, -1));

	Lcg rng;
	const uint32_t formats[] = { A8R8G8B8, R5G6B5, A1R5G5B5, L8 };
	const uint32_t Opaque = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1);
	const float sizes[] = { 61.0f, 53.0f, 45.0f, 37.0f, 29.0f, 23.0f, 19.0f, 13.0f, 9.0f, 6.0f };
	float y = 16.0f;
	for (uint32_t f : formats)
	{
		const int texture = int(scene.textures.size());
		scene.textures.push_back(makeResourceTexture(f, 64, rng));
		float x = 16.0f;
		for (float size : sizes)
		{
			makeQuad(quad, x, y, x + size, y + size, 50.0f, 50.0f, false, false);
			scene.items.push_back(quadItem(Opaque, false, quad, texture, -1));
			x += size + 12.0f;
		}
		for (float size : sizes)
		{
			makeQuad(quad, x, y, x + size * 1.7f, y + size * 0.6f, 50.0f, 50.0f, false, false);
			scene.items.push_back(quadItem(Opaque, false, quad, texture, -1));
			x += size * 1.7f + 12.0f;
		}
		if (list)
			std::printf("Zeile %d: %s, 7 Mip-Stufen, trilinear\n", texture - TextureCount, render::textureFormatInfo(f)->name);
		y += 90.0f;
	}

	// The blend weight itself: every level one flat grey, black and white in turn (level 0
	// black), so a pixel is weight * 255 between levels 0 and 1, (1 - weight) * 255 between
	// 1 and 2. One quad per size from 64 down to 17 pixels: level 0 to almost 2.
	{
		TestTexture t;
		t.format = A8R8G8B8;
		t.width = t.height = 64;
		auto level = [](uint32_t size, uint32_t k) {
			const uint32_t v = (k & 1) ? 0xFFFFFFFFu : 0xFF000000u;
			std::vector<uint8_t> out(size_t(size) * size * 4);
			for (size_t i = 0; i < size_t(size) * size; ++i)
				std::memcpy(&out[i * 4], &v, 4);
			return out;
		};
		t.data = level(64, 0);
		for (uint32_t k = 1; (64u >> k) >= 1; ++k)
			t.moreLevels.push_back(level(64u >> k, k));
		const int texture = int(scene.textures.size());
		scene.textures.push_back(std::move(t));
		float x = 16.0f;
		for (int size = 64; size >= 17; --size)
		{
			if (x + size > float(Width) - 16.0f)
			{
				x = 16.0f;
				y += 72.0f;
			}
			makeQuad(quad, x, y, x + float(size), y + float(size), 50.0f, 50.0f, false, false);
			scene.items.push_back(quadItem(Opaque, false, quad, texture, -1));
			x += float(size) + 6.0f;
		}
		if (list)
			std::printf("Mess-Zeilen: Stufen einfarbig schwarz/weiss, Groessen 64..17\n");
	}
	return scene;
}

/// Trilinear filtering of stretched and turned surfaces (a railing or a fence seen from the
/// side: Weg Schritt 7, thefrontline). The level of detail follows the longer side of the
/// footprint; mipfilter has only axis-aligned quads up to about 3:1. Here rectangles with
/// the sides 1:1 to 1:16, axis-aligned and turned by 30, 45 and 60 degrees, each with a
/// mip chain whose levels are flat black and white in turn: every pixel shows the level
/// and the blend weight, so any other level of detail changes the picture. mippoint: the
/// same with MIPFILTER POINT (the railing of thefrontline), where the level is rounded.
Scene buildMipAnisoScene(bool list, Scene::Mip mip)
{
	using namespace render::d3dfmt;
	Scene scene;
	scene.mipFilter = mip;
	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
	scene.items.push_back(quadItem(BackgroundBits, false, quad, 2, -1));

	TestTexture t;
	t.format = A8R8G8B8;
	t.width = t.height = 64;
	auto level = [](uint32_t size, uint32_t k) {
		const uint32_t v = (k & 1) ? 0xFFFFFFFFu : 0xFF000000u;
		std::vector<uint8_t> out(size_t(size) * size * 4);
		for (size_t i = 0; i < size_t(size) * size; ++i)
			std::memcpy(&out[i * 4], &v, 4);
		return out;
	};
	t.data = level(64, 0);
	for (uint32_t k = 1; (64u >> k) >= 1; ++k)
		t.moreLevels.push_back(level(64u >> k, k));
	const int texture = int(scene.textures.size());
	scene.textures.push_back(std::move(t));

	const uint32_t Opaque = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1);
	// One rectangle: centre, length along the turned axis, width across it.
	auto rect = [&](float cx, float cy, float length, float width, float degrees) {
		const float r = degrees * 3.14159265f / 180.0f;
		const float ax = std::cos(r) * length * 0.5f, ay = std::sin(r) * length * 0.5f;
		const float bx = -std::sin(r) * width * 0.5f, by = std::cos(r) * width * 0.5f;
		Vertex v[4];
		const float pos[4][2] = { { cx - ax - bx, cy - ay - by }, { cx + ax - bx, cy + ay - by }, { cx - ax + bx, cy - ay + by }, { cx + ax + bx, cy + ay + by } };
		const float uv[4][2] = { { 0, 0 }, { 1, 0 }, { 0, 1 }, { 1, 1 } };
		for (int i = 0; i < 4; ++i)
			v[i] = { { pos[i][0], pos[i][1], 50.0f }, { 0, 0, -1 }, 0xFFFFFFFF, 0, { uv[i][0], uv[i][1] }, { 0, 0 } };
		// tl, bl, br, tl, br, tr as makeQuad (counter-clockwise on screen)
		const Vertex q[6] = { v[0], v[2], v[3], v[0], v[3], v[1] };
		scene.items.push_back(quadItem(Opaque, false, q, texture, -1));
	};
	const float ratios[] = { 1.0f, 2.0f, 4.0f, 8.0f, 16.0f };
	const float angles[] = { 0.0f, 30.0f, 45.0f, 60.0f };
	const float lengths[] = { 120.0f, 90.0f, 64.0f, 45.0f };
	float y = 20.0f;
	for (float angle : angles)
	{
		float x = 20.0f;
		for (float ratio : ratios)
			for (float length : lengths)
			{
				const float width = std::max(2.0f, length / ratio);
				rect(x + 30.0f, y + 70.0f, length, width, angle);
				x += 61.0f;
			}
		y += 170.0f;
	}
	if (list)
		std::printf("Zeilen: 0, 30, 45, 60 Grad; je Seitenverhaeltnis 1, 2, 4, 8, 16 vier Laengen; Stufen schwarz/weiss, %s\n",
			mip == Scene::Mip::Linear ? "trilinear" : "Mip-Filter Punkt");
	return scene;
}

/// Rounding of the mip level with MIPFILTER POINT (Weg Schritt 7, glitter on water: single
/// pixels of Water_PS_Area change their level where the level of detail is a tie). Square
/// quads with the mip chain of mipaniso (levels flat black and white in turn), the level of
/// detail log2(64 / size) running across k + 0.5 in steps of 0.002 (k = 0..3, 41 quads per
/// k, two rows each), so the quad where the picture turns gives the point where the GPU
/// rounds up, to a five-hundredth of a level.
Scene buildMipRoundScene(bool list)
{
	using namespace render::d3dfmt;
	Scene scene;
	scene.mipFilter = Scene::Mip::Point;
	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
	scene.items.push_back(quadItem(BackgroundBits, false, quad, 2, -1));

	TestTexture t;
	t.format = A8R8G8B8;
	t.width = t.height = 64;
	auto level = [](uint32_t size, uint32_t k) {
		const uint32_t v = (k & 1) ? 0xFFFFFFFFu : 0xFF000000u;
		std::vector<uint8_t> out(size_t(size) * size * 4);
		for (size_t i = 0; i < size_t(size) * size; ++i)
			std::memcpy(&out[i * 4], &v, 4);
		return out;
	};
	t.data = level(64, 0);
	for (uint32_t k = 1; (64u >> k) >= 1; ++k)
		t.moreLevels.push_back(level(64u >> k, k));
	const int texture = int(scene.textures.size());
	scene.textures.push_back(std::move(t));

	const uint32_t Opaque = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1);
	float y = 8.0f;
	for (int k = 0; k < 4; ++k)
	{
		float rowHeight = 0.0f, x = 8.0f;
		for (int i = 0; i < 41; ++i)
		{
			const double lod = k + 0.5 + (i - 20) * 0.002;
			const float size = float(64.0 / std::pow(2.0, lod));
			if (i == 21)
			{
				x = 8.0f;
				y += rowHeight + 6.0f;
			}
			makeQuad(quad, x, y, x + size, y + size, 50.0f, 50.0f, false, false);
			scene.items.push_back(quadItem(Opaque, false, quad, texture, -1));
			if (list)
				std::printf("k %d  %2d  LOD %.3f  Groesse %.3f  x %.1f y %.1f\n", k, i, lod, size, x, y);
			x += size + 6.0f;
			rowHeight = std::max(rowHeight, size);
		}
		y += rowHeight + 10.0f;
	}
	return scene;
}

/// Texture coordinates that are not numbers: the railing of ZBValvStat.W3D (thefrontline)
/// stores NaN in some texture coordinates, and what a sampler reads there is left open by
/// both APIs. Level 0 shows the position it was read at (red = u, green = v), the smaller
/// levels flat colours, so each pixel tells the texel and the level. Rows: mip filter none,
/// point, linear; columns: u NaN at all corners, u NaN at one corner, v NaN, both NaN,
/// u +infinity, u -infinity.
Scene buildNanUvScene(bool list)
{
	using namespace render::d3dfmt;
	Scene scene;
	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
	scene.items.push_back(quadItem(BackgroundBits, false, quad, 2, -1));

	TestTexture t;
	t.format = A8R8G8B8;
	t.width = t.height = 64;
	auto level = [](uint32_t size, uint32_t k) {
		std::vector<uint8_t> out(size_t(size) * size * 4);
		for (uint32_t y = 0; y < size; ++y)
			for (uint32_t x = 0; x < size; ++x)
			{
				const uint32_t v = k == 0 ? 0xFF000080u | (x * 4u) << 16 | (y * 4u) << 8 : 0xFF000000u | (k * 40u);
				std::memcpy(&out[(size_t(y) * size + x) * 4], &v, 4);
			}
		return out;
	};
	t.data = level(64, 0);
	for (uint32_t k = 1; (64u >> k) >= 1; ++k)
		t.moreLevels.push_back(level(64u >> k, k));
	const int texture = int(scene.textures.size());
	scene.textures.push_back(std::move(t));

	const uint32_t Opaque = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1);
	const float nan = std::numeric_limits<float>::quiet_NaN(), inf = std::numeric_limits<float>::infinity();
	for (int column = 0; column < 6; ++column)
	{
		Vertex v[4];
		const float x0 = 20.0f + column * 120.0f, y0 = 20.0f, s = 90.0f;
		const float pos[4][2] = { { x0, y0 }, { x0 + s, y0 }, { x0, y0 + s }, { x0 + s, y0 + s } };
		float uv[4][2] = { { 0.2f, 0.3f }, { 0.7f, 0.3f }, { 0.2f, 0.8f }, { 0.7f, 0.8f } };
		for (int i = 0; i < 4; ++i)
		{
			if (column == 0 || column == 3 || (column == 1 && i == 2))
				uv[i][0] = nan;
			if (column == 2 || column == 3)
				uv[i][1] = nan;
			if (column == 4)
				uv[i][0] = inf;
			if (column == 5)
				uv[i][0] = -inf;
			v[i] = { { pos[i][0], pos[i][1], 50.0f }, { 0, 0, -1 }, 0xFFFFFFFF, 0, { uv[i][0], uv[i][1] }, { 0, 0 } };
		}
		const Vertex q[6] = { v[0], v[2], v[3], v[0], v[3], v[1] };
		scene.items.push_back(quadItem(Opaque, false, q, texture, -1));
	}
	if (list)
		std::printf("Spalten: u NaN, u NaN an einer Ecke, v NaN, beide NaN, u +inf, u -inf; rot = u, gruen = v, blau = Stufe\n");
	return scene;
}

/// 16-bit textures read between two texels (bilinear, magnified 16 times) and then
/// multiplied: every level of each channel, drawn directly and modulated with a flat grey
/// vertex colour. The A8R8G8B8 rows hold the bit-replicated values of the R5G6B5 row.
/// With the native formats each Direct3D 11 matches its own Direct3D 8 (AMD widens the
/// texels exactly, NVIDIA by bit replication), so the scene has no rows for the
/// B8G8R8A8 conversion path (forceExpand): that one can match only one of the two.
Scene buildSixteenBitScene(bool list)
{
	using namespace render::d3dfmt;
	Scene scene;
	Vertex quad[6];
	makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
	scene.items.push_back(quadItem(BackgroundBits, false, quad, 2, -1));

	auto rep = [](uint32_t v, uint32_t bits) { return bits == 5 ? (v << 3) | (v >> 2) : bits == 6 ? (v << 2) | (v >> 4) : (v << 4) | v; };
	auto texture = [&](uint32_t format) {
		TestTexture t;
		t.format = format;
		t.width = 64;
		t.height = 4;
		const uint32_t bpp = format == A8R8G8B8 ? 4 : 2;
		t.data.assign(size_t(t.width) * t.height * bpp, 0);
		for (uint32_t y = 0; y < t.height; ++y)
			for (uint32_t x = 0; x < t.width; ++x)
			{
				const uint32_t h = x >> 1, q = x >> 2;   // 5-bit and 4-bit level of this texel
				uint32_t v = 0;
				if (format == R5G6B5)
					v = h << 11 | x << 5 | (31 - h);
				else if (format == A1R5G5B5)
					v = 0x8000u | h << 10 | (31 - h) << 5 | (h ^ 0x15);
				else if (format == A4R4G4B4)
					v = 0xF000u | q << 8 | (15 - q) << 4 | (q ^ 5);
				else
					v = 0xFF000000u | rep(h, 5) << 16 | rep(x, 6) << 8 | rep(31 - h, 5);
				std::memcpy(&t.data[(size_t(y) * t.width + x) * bpp], &v, bpp);
			}
		const int index = int(scene.textures.size());
		scene.textures.push_back(std::move(t));
		return index;
	};

	const uint32_t Direct = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_DISABLE, 1);
	const uint32_t Modulate = bitsWith(SRCBLEND_ONE, DSTBLEND_ZERO, GRADIENT_MODULATE, 1);
	struct Mode { const char* name; uint32_t bits; uint32_t diffuse; };
	const Mode modes[] = { { "direct", Direct, 0xFFFFFFFFu }, { "times 0x80", Modulate, 0xFF808080u }, { "times 0xB4", Modulate, 0xFFB4B4B4u } };
	const uint32_t formats[] = { R5G6B5, A1R5G5B5, A4R4G4B4, A8R8G8B8 };
	float y = 8.0f;
	for (uint32_t f : formats)
	{
		const int tex = texture(f);
		for (const Mode& m : modes)
		{
			makeQuad(quad, 16.0f, y, 16.0f + 64.0f * 16.0f, y + 20.0f, 50.0f, 50.0f, false, false);
			for (Vertex& v : quad)
				v.diffuse = m.diffuse;
			scene.items.push_back(quadItem(m.bits, false, quad, tex, -1));
			if (list)
				std::printf("y %3d: %s %s\n", int(y), render::textureFormatInfo(f)->name, m.name);
			y += 24.0f;
		}
	}
	return scene;
}

/// Direct3D 11 only: what the picture cannot show (reading locked texels, render
/// target read-back, GPU content after partial locks). Returns the number of failures.
//-----------------------------------------------------------------------------
// Draw state scene: raw Direct3D 8 fixed-function state (the combinations the game
// uses, vault Plan/Zeichenzustaende). Direct3D 8 gets the states as they are,
// Direct3D 11 goes through the translator (RenderCheck/FixedFunction.h).
//-----------------------------------------------------------------------------

namespace d8 = render::d3d8;
using FFState = render::FixedFunctionState;

/// Defaults of the engine (DX8Wrapper): lighting off, clockwise culling, linear filters.
std::shared_ptr<FFState> baseState()
{
	auto s = std::make_shared<FFState>();
	s->setRs(d8::RS_LIGHTING, 0);
	s->setRs(d8::RS_CULLMODE, d8::CULL_CW);
	for (uint32_t st = 0; st < 2; ++st)
	{
		s->setTss(st, d8::TSS_MINFILTER, d8::TEXF_LINEAR);
		s->setTss(st, d8::TSS_MAGFILTER, d8::TEXF_LINEAR);
	}
	return s;
}

void setStage(FFState& s, uint32_t stage, uint32_t colorOp, uint32_t colorArg1, uint32_t colorArg2, uint32_t alphaOp, uint32_t alphaArg1,
	uint32_t alphaArg2)
{
	s.setTss(stage, d8::TSS_COLOROP, colorOp);
	s.setTss(stage, d8::TSS_COLORARG1, colorArg1);
	s.setTss(stage, d8::TSS_COLORARG2, colorArg2);
	s.setTss(stage, d8::TSS_ALPHAOP, alphaOp);
	s.setTss(stage, d8::TSS_ALPHAARG1, alphaArg1);
	s.setTss(stage, d8::TSS_ALPHAARG2, alphaArg2);
}

void setBlend(FFState& s, uint32_t src, uint32_t dst)
{
	s.setRs(d8::RS_ALPHABLENDENABLE, 1);
	s.setRs(d8::RS_SRCBLEND, src);
	s.setRs(d8::RS_DESTBLEND, dst);
}

void setStencil(FFState& s, uint32_t func, uint32_t ref, uint32_t pass, uint32_t fail = d8::STENCILOP_KEEP, uint32_t zfail = d8::STENCILOP_KEEP)
{
	s.setRs(d8::RS_STENCILENABLE, 1);
	s.setRs(d8::RS_STENCILFUNC, func);
	s.setRs(d8::RS_STENCILREF, ref);
	s.setRs(d8::RS_STENCILPASS, pass);
	s.setRs(d8::RS_STENCILFAIL, fail);
	s.setRs(d8::RS_STENCILZFAIL, zfail);
}

DrawItem ffItem(std::shared_ptr<FFState> state, float x0, float y0, float x1, float y1, float z, int t0, int t1, bool reversed = false)
{
	Vertex quad[6];
	makeQuad(quad, x0, y0, x1, y1, z, z, reversed, false);
	DrawItem item = quadItem(0, false, quad, t0, t1);
	item.ff = std::move(state);
	return item;
}

Scene buildDrawStateScene(bool list)
{
	Scene scene;
	scene.destAlpha = true; // the game's back buffer is A8R8G8B8 (DX8Wrapper)
	{
		auto bg = baseState();
		setStage(*bg, 0, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		Vertex quad[6];
		makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
		DrawItem item = quadItem(0, false, quad, 2, -1);
		item.ff = bg;
		scene.items.push_back(item);
	}

	const int columns = 8, rows = 8;
	const float cellW = float(Width) / columns, cellH = float(Height) / rows;
	int index = 0;
	// setup(items, x0, y0, x1, y1) adds the draws of one tile
	auto add = [&](const char* name, auto setup) {
		const float x0 = (index % columns) * cellW + 6.0f, y0 = (index / columns) * cellH + 6.0f;
		if (list)
			std::printf("%2d  %s\n", index, name);
		setup(scene.items, x0, y0, x0 + cellW - 12.0f, y0 + cellH - 12.0f);
		++index;
	};
	auto modulate = [] {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		return s;
	};

	// Texture stages
	add("S0 SELECTARG1(TEXTURE)", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});
	add("S0 SELECTARG2(DIFFUSE)", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});
	add("S0 MODULATE(TEXTURE,DIFFUSE)", [&](auto& items, float x0, float y0, float x1, float y1) {
		items.push_back(ffItem(modulate(), x0, y0, x1, y1, 20.0f, 0, -1));
	});
	add("S0 MODULATE + S1 MODULATE(TEXTURE,CURRENT)", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		setStage(*s, 1, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_CURRENT, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_CURRENT);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, 1));
	});
	add("S1 MODULATE(TEXTURE,CURRENT) ohne Textur", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		setStage(*s, 1, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_CURRENT, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_CURRENT);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});
	add("S0 SELECTARG1(TEXTURE) ohne Textur", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, -1, -1));
	});
	add("S0 MODULATE a:SELECTARG1 + S1 SELECTARG2(CURRENT) a:SELECTARG1(TEXTURE)", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		setStage(*s, 1, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_CURRENT, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_CURRENT);
		setBlend(*s, d8::BLEND_SRCALPHA, d8::BLEND_INVSRCALPHA);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, 1));
	});
	add("Graustufen: MULTIPLYADD + DOTPRODUCT3, TFACTOR", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_MULTIPLYADD, d8::TA_TEXTURE, d8::TA_TFACTOR | d8::TA_ALPHAREPLICATE, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		s->setTss(0, d8::TSS_COLORARG0, d8::TA_TFACTOR | d8::TA_ALPHAREPLICATE);
		setStage(*s, 1, d8::TOP_DOTPRODUCT3, d8::TA_CURRENT, d8::TA_TFACTOR, d8::TOP_DISABLE, d8::TA_TEXTURE, d8::TA_CURRENT);
		s->setRs(d8::RS_TEXTUREFACTOR, 0x80A5CA8E);
		s->setRs(d8::RS_COLORWRITEENABLE, d8::COLORWRITE_RED | d8::COLORWRITE_GREEN | d8::COLORWRITE_BLUE);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});

	// Blending
	const struct { const char* name; uint32_t src, dst; } blends[] = {
		{ "Blend SRCALPHA/INVSRCALPHA", d8::BLEND_SRCALPHA, d8::BLEND_INVSRCALPHA },
		{ "Blend ONE/ONE", d8::BLEND_ONE, d8::BLEND_ONE },
		{ "Blend ZERO/SRCCOLOR", d8::BLEND_ZERO, d8::BLEND_SRCCOLOR },
		{ "Blend ONE/INVSRCALPHA", d8::BLEND_ONE, d8::BLEND_INVSRCALPHA },
		{ "Blend DESTCOLOR/ZERO", d8::BLEND_DESTCOLOR, d8::BLEND_ZERO },
	};
	for (const auto& b : blends)
		add(b.name, [&](auto& items, float x0, float y0, float x1, float y1) {
			auto s = modulate();
			setBlend(*s, b.src, b.dst);
			s->setRs(d8::RS_ZWRITEENABLE, 0);
			items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
		});
	add("Blend DESTALPHA/INVDESTALPHA (Alpha vorher geschrieben)", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto a = baseState(); // alpha only: the stripes texture's vertical alpha ramp
		setStage(*a, 0, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		a->setRs(d8::RS_COLORWRITEENABLE, d8::COLORWRITE_ALPHA);
		a->setRs(d8::RS_ZWRITEENABLE, 0);
		items.push_back(ffItem(a, x0, y0, x1, y1, 30.0f, 1, -1));
		auto s = modulate();
		setBlend(*s, d8::BLEND_DESTALPHA, d8::BLEND_INVDESTALPHA);
		s->setRs(d8::RS_COLORWRITEENABLE, d8::COLORWRITE_RED | d8::COLORWRITE_GREEN | d8::COLORWRITE_BLUE);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});

	// Alpha test
	for (uint32_t ref : { 0x60u, 0x20u, 0xC0u })
		add("Alphatest GREATEREQUAL", [&](auto& items, float x0, float y0, float x1, float y1) {
			auto s = modulate();
			s->setRs(d8::RS_ALPHATESTENABLE, 1);
			s->setRs(d8::RS_ALPHAFUNC, d8::CMP_GREATEREQUAL);
			s->setRs(d8::RS_ALPHAREF, ref);
			items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
		});

	// Depth: a block at z 45 first, then the tile
	auto block = [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		Vertex quad[6];
		makeBlock(quad, x0 - 3.0f, y0 + (y1 - y0) * 0.33f, x1 + 3.0f, y0 + (y1 - y0) * 0.66f);
		DrawItem item = quadItem(0, false, quad, -1, -1);
		item.ff = s;
		items.push_back(item);
	};
	const struct { const char* name; uint32_t func; float z; } depths[] = {
		{ "ZFUNC LESSEQUAL, hinter Block", d8::CMP_LESSEQUAL, 60.0f },
		{ "ZFUNC ALWAYS, hinter Block", d8::CMP_ALWAYS, 60.0f },
		{ "ZFUNC EQUAL, gleiche Tiefe", d8::CMP_EQUAL, 45.0f },
	};
	for (const auto& d : depths)
		add(d.name, [&](auto& items, float x0, float y0, float x1, float y1) {
			block(items, x0, y0, x1, y1);
			auto s = modulate();
			s->setRs(d8::RS_ZFUNC, d.func);
			items.push_back(ffItem(s, x0, y0, x1, y1, d.z, 0, -1));
		});
	add("ZWRITEENABLE FALSE, dann Block dahinter", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		s->setRs(d8::RS_ZWRITEENABLE, 0);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
		block(items, x0, y0, x1, y1);
	});

	// Culling (the tile quad is counter-clockwise on screen; "rev" = clockwise)
	const struct { const char* name; uint32_t cull; bool reversed; } culls[] = {
		{ "CULL_CW, gegen den Uhrzeigersinn", d8::CULL_CW, false },
		{ "CULL_CW, im Uhrzeigersinn (weg)", d8::CULL_CW, true },
		{ "CULL_CCW, im Uhrzeigersinn", d8::CULL_CCW, true },
		{ "CULL_NONE, im Uhrzeigersinn", d8::CULL_NONE, true },
	};
	for (const auto& c : culls)
		add(c.name, [&](auto& items, float x0, float y0, float x1, float y1) {
			auto s = modulate();
			s->setRs(d8::RS_CULLMODE, c.cull);
			items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1, c.reversed));
		});

	// Colour write
	add("COLORWRITEENABLE 0 (nur Tiefe), dann Block", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		s->setRs(d8::RS_COLORWRITEENABLE, 0);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
		block(items, x0, y0, x1, y1);
	});
	add("COLORWRITEENABLE RED|BLUE", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		s->setRs(d8::RS_COLORWRITEENABLE, d8::COLORWRITE_RED | d8::COLORWRITE_BLUE);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});

	// Stencil
	add("Stencil ALWAYS/REPLACE, dann EQUAL", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto w = modulate();
		setStencil(*w, d8::CMP_ALWAYS, 1, d8::STENCILOP_REPLACE);
		w->setRs(d8::RS_COLORWRITEENABLE, 0);
		w->setRs(d8::RS_ZWRITEENABLE, 0);
		items.push_back(ffItem(w, x0, y0, (x0 + x1) / 2, y1, 20.0f, 0, -1));
		auto s = modulate();
		setStencil(*s, d8::CMP_EQUAL, 1, d8::STENCILOP_KEEP);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});
	add("Schattenvolumen INCR/DECRSAT, Abdunkeln LESSEQUAL", [&](auto& items, float x0, float y0, float x1, float y1) {
		const float w = x1 - x0, h = y1 - y0;
		// back faces (clockwise, CULL_CCW) increment, front faces decrement, as the volume shadows do
		auto inc = baseState();
		setStage(*inc, 0, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_DISABLE, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		inc->setRs(d8::RS_SHADEMODE, d8::SHADE_FLAT);
		inc->setRs(d8::RS_COLORWRITEENABLE, 0);
		inc->setRs(d8::RS_ZWRITEENABLE, 0);
		inc->setRs(d8::RS_CULLMODE, d8::CULL_CCW);
		setStencil(*inc, d8::CMP_GREATEREQUAL, 1, d8::STENCILOP_INCR);
		items.push_back(ffItem(inc, x0, y0, x0 + w * 0.7f, y1, 20.0f, -1, -1, true));
		items.push_back(ffItem(inc, x0 + w * 0.3f, y0, x1, y0 + h * 0.7f, 20.0f, -1, -1, true));
		auto dec = std::make_shared<FFState>(*inc);
		dec->setRs(d8::RS_CULLMODE, d8::CULL_CW);
		dec->setRs(d8::RS_STENCILPASS, d8::STENCILOP_DECRSAT);
		items.push_back(ffItem(dec, x0, y0 + h * 0.5f, x1, y1, 20.0f, -1, -1));
		items.push_back(ffItem(dec, x0, y0 + h * 0.8f, x1, y1, 20.0f, -1, -1));
		auto dark = baseState();
		setStage(*dark, 0, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		setBlend(*dark, d8::BLEND_DESTCOLOR, d8::BLEND_ZERO);
		dark->setRs(d8::RS_ZENABLE, 0);
		setStencil(*dark, d8::CMP_LESSEQUAL, 1, d8::STENCILOP_KEEP);
		items.push_back(ffItem(dark, x0, y0, x1, y1, 10.0f, -1, -1));
	});

	// Generated texture coordinates (texture matrix COUNT2)
	add("S1 CAMERASPACEPOSITION COUNT2", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		setStage(*s, 1, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_CURRENT, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_CURRENT);
		s->setTss(1, d8::TSS_TEXCOORDINDEX, d8::TCI_CAMERASPACEPOSITION);
		s->setTss(1, d8::TSS_TEXTURETRANSFORMFLAGS, d8::TTFF_COUNT2);
		s->setTss(1, d8::TSS_ADDRESSU, d8::TADDRESS_CLAMP);
		s->setTss(1, d8::TSS_ADDRESSV, d8::TADDRESS_CLAMP);
		setMatrix(s->textureMatrix[1], { 1.0f / 160, 0, 0, 0, 0, 1.0f / 100, 0, 0, 0, 0, 1, 0, -x0 / 160, -y0 / 100, 0, 1 });
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, 1));
	});
	add("S0 CAMERASPACEREFLECTIONVECTOR COUNT2", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		s->setTss(0, d8::TSS_TEXCOORDINDEX, d8::TCI_CAMERASPACEREFLECTIONVECTOR);
		s->setTss(0, d8::TSS_TEXTURETRANSFORMFLAGS, d8::TTFF_COUNT2);
		setMatrix(s->textureMatrix[0], { 4, 0, 0, 0, 0, 4, 0, 0, 0, 0, 1, 0, 0.5f, 0.5f, 0, 1 });
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});

	// Lighting
	auto lit = [&](auto& items, float x0, float y0, float x1, float y1, bool colorSource) {
		auto s = modulate();
		s->setRs(d8::RS_LIGHTING, 1);
		s->setRs(d8::RS_AMBIENT, 0xFF303030);
		const uint32_t src = colorSource ? d8::MCS_COLOR1 : d8::MCS_MATERIAL;
		s->setRs(d8::RS_DIFFUSEMATERIALSOURCE, src);
		s->setRs(d8::RS_AMBIENTMATERIALSOURCE, src);
		s->setRs(d8::RS_EMISSIVEMATERIALSOURCE, d8::MCS_MATERIAL);
		s->setRs(d8::RS_SPECULARMATERIALSOURCE, d8::MCS_MATERIAL);
		DrawItem item = ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1);
		setColor(item.material.diffuse, 0.9f, 0.7f, 0.5f, 0.8f);
		setColor(item.material.ambient, 0.4f, 0.4f, 0.6f);
		item.lighting.lightCount = 1;
		item.lighting.lights[0] = directional(0.3f, -0.4f, 0.85f, 1.0f, 0.95f, 0.8f);
		items.push_back(item);
	};
	add("Licht, Materialfarben", [&](auto& items, float x0, float y0, float x1, float y1) { lit(items, x0, y0, x1, y1, false); });
	add("Licht, Diffus+Ambient COLOR1", [&](auto& items, float x0, float y0, float x1, float y1) { lit(items, x0, y0, x1, y1, true); });

	// Filters and address modes (texture magnified: the quad is larger than 64 texels)
	const struct { const char* name; uint32_t min, mag, address; } filters[] = {
		{ "MIN/MAG POINT, CLAMP", d8::TEXF_POINT, d8::TEXF_POINT, d8::TADDRESS_CLAMP },
		{ "MIN POINT, MAG LINEAR", d8::TEXF_POINT, d8::TEXF_LINEAR, d8::TADDRESS_WRAP },
		{ "MIN LINEAR, MAG POINT, MIRROR", d8::TEXF_LINEAR, d8::TEXF_POINT, d8::TADDRESS_MIRROR },
	};
	for (const auto& f : filters)
		add(f.name, [&](auto& items, float x0, float y0, float x1, float y1) {
			auto s = baseState();
			setStage(*s, 0, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE);
			s->setTss(0, d8::TSS_MINFILTER, f.min);
			s->setTss(0, d8::TSS_MAGFILTER, f.mag);
			s->setTss(0, d8::TSS_ADDRESSU, f.address);
			s->setTss(0, d8::TSS_ADDRESSV, f.address);
			DrawItem item = ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1);
			// 1.37 repeats, so wrap/mirror/clamp differ. Not a ratio that puts texel borders
			// exactly on pixel centres: there point sampling depends on the last bit of the
			// interpolated coordinate, and D3D8 and D3D11 round differently (vault, Technik-Fallen).
			for (Vertex& v : item.vertices)
				v.uv0[0] *= 1.37f, v.uv0[1] *= 1.37f;
			items.push_back(item);
		});

	// Flat shading (shadow volumes, darkening quad): colour of the first vertex
	add("SHADEMODE FLAT", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		s->setRs(d8::RS_SHADEMODE, d8::SHADE_FLAT);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, -1, -1));
	});
	// Depth bias (water tracks, dx8renderer: ZBIAS 8): coplanar decal slightly behind
	add("ZBIAS 8, Abziehbild knapp dahinter", [&](auto& items, float x0, float y0, float x1, float y1) {
		items.push_back(ffItem(modulate(), x0, y0, x1, y1, 50.0f, 0, -1));
		auto s = baseState();
		setStage(*s, 0, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		s->setRs(d8::RS_ZBIAS, 8);
		s->setRs(d8::RS_ZWRITEENABLE, 0);
		Vertex quad[6];
		makeQuad(quad, x0 + 10, y0 + 10, x1 - 10, y1 - 10, 50.02f, 50.3f, false, false);
		DrawItem item = quadItem(0, false, quad, 1, -1);
		item.ff = s;
		items.push_back(item);
	});
	// Stages without texture: which value D3DTA_TEXTURE reads (ADD shows 1 against pass-through)
	add("S0 ADD(TEXTURE,DIFFUSE) ohne Textur, Blend", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_ADD, d8::TA_TEXTURE, d8::TA_DIFFUSE | d8::TA_COMPLEMENT, d8::TOP_ADD, d8::TA_TEXTURE, d8::TA_DIFFUSE | d8::TA_COMPLEMENT);
		setBlend(*s, d8::BLEND_SRCALPHA, d8::BLEND_INVSRCALPHA);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, -1, -1));
	});
	add("S1 ADD(TEXTURE,CURRENT) ohne Textur", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		setStage(*s, 1, d8::TOP_ADD, d8::TA_TEXTURE, d8::TA_CURRENT | d8::TA_COMPLEMENT, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_CURRENT);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});
	// Colour and alpha separately: only one of them reads the missing texture
	add("S1 ohne Textur: Farbe TEXTURE, Alpha TFACTOR", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		setStage(*s, 1, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_CURRENT, d8::TOP_SELECTARG1, d8::TA_TFACTOR, d8::TA_CURRENT);
		s->setRs(d8::RS_TEXTUREFACTOR, 0x40FFFFFF);
		setBlend(*s, d8::BLEND_SRCALPHA, d8::BLEND_INVSRCALPHA);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});
	add("S1 ohne Textur: Farbe TFACTOR, Alpha TEXTURE", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		setStage(*s, 1, d8::TOP_SELECTARG1, d8::TA_TFACTOR, d8::TA_CURRENT, d8::TOP_ADD, d8::TA_TEXTURE, d8::TA_CURRENT);
		s->setRs(d8::RS_TEXTUREFACTOR, 0x4020E040);
		setBlend(*s, d8::BLEND_SRCALPHA, d8::BLEND_INVSRCALPHA);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});
	add("S0 ohne Textur: Farbe TFACTOR, Alpha TEXTURE", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_SELECTARG1, d8::TA_TFACTOR, d8::TA_DIFFUSE, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		s->setRs(d8::RS_TEXTUREFACTOR, 0x4020E040);
		setBlend(*s, d8::BLEND_SRCALPHA, d8::BLEND_INVSRCALPHA);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, -1, -1));
	});
	add("S0 ohne Textur, S1 mit Textur", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		setStage(*s, 1, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_CURRENT, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_CURRENT);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, -1, 1));
	});
	// ALPHAOP DISABLE with an active colour op (stage 0: shadow volumes; stage 1: grey filter)
	add("S0 ALPHAOP DISABLE, mit Textur", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_SELECTARG1, d8::TA_TFACTOR, d8::TA_DIFFUSE, d8::TOP_DISABLE, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		s->setRs(d8::RS_TEXTUREFACTOR, 0x4020E040);
		setBlend(*s, d8::BLEND_SRCALPHA, d8::BLEND_INVSRCALPHA);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});
	add("S1 ALPHAOP DISABLE, mit Textur", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		setStage(*s, 1, d8::TOP_SELECTARG1, d8::TA_TFACTOR, d8::TA_CURRENT, d8::TOP_DISABLE, d8::TA_TEXTURE, d8::TA_CURRENT);
		s->setRs(d8::RS_TEXTUREFACTOR, 0x4020E040);
		setBlend(*s, d8::BLEND_SRCALPHA, d8::BLEND_INVSRCALPHA);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, 1));
	});
	// Does an argument the op does not use count? SELECTARG2 with ARG1 = TEXTURE, no texture
	add("S1 SELECTARG2(TFACTOR), ARG1 TEXTURE, ohne Textur", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = modulate();
		setStage(*s, 1, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_TFACTOR, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_TFACTOR);
		s->setRs(d8::RS_TEXTUREFACTOR, 0x8020E040);
		setBlend(*s, d8::BLEND_SRCALPHA, d8::BLEND_INVSRCALPHA);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, 0, -1));
	});
	add("S0 SELECTARG2(DIFFUSE), ARG1 TEXTURE, ohne Textur + S1 TFACTOR", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = baseState();
		setStage(*s, 0, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		setStage(*s, 1, d8::TOP_MODULATE, d8::TA_TFACTOR, d8::TA_CURRENT, d8::TOP_SELECTARG2, d8::TA_TFACTOR, d8::TA_CURRENT);
		s->setRs(d8::RS_TEXTUREFACTOR, 0xFF20E040);
		items.push_back(ffItem(s, x0, y0, x1, y1, 20.0f, -1, -1));
	});
	// Depth bias, measured: a decal sloped through the plane of the base quad (left in
	// front, right behind), centred on the expected bias. Where it disappears gives the
	// bias in depth units (1 unit = 2^-24 of the depth range, D24). `unitsPerPixel` is
	// the slope; the steep tiles show the slope-scaled part.
	const struct { uint32_t zbias; float unitsPerPixel; } biases[] = {
		{ 0, 0.25f }, { 1, 0.25f }, { 2, 0.25f }, { 4, 0.25f }, { 8, 0.25f }, { 16, 0.25f },
		{ 4, 4.0f }, { 16, 4.0f }, { 4, 16.0f }, { 16, 16.0f },
	};
	for (const auto& [zbias, unitsPerPixel] : biases)
		add("ZBIAS, schraeges Abziehbild", [&](auto& items, float x0, float y0, float x1, float y1) {
			items.push_back(ffItem(modulate(), x0, y0, x1, y1, 50.0f, 0, -1));
			auto s = baseState();
			setStage(*s, 0, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_TFACTOR, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_TFACTOR);
			s->setRs(d8::RS_ZBIAS, zbias);
			s->setRs(d8::RS_ZWRITEENABLE, 0);
			const double unit = 100.0 / 16777215.0; // z per depth unit (zRange 100)
			const double guess = (2.2 * zbias + 0.15 * zbias * unitsPerPixel) * unit;
			const double half = 0.5 * (x1 - x0) * unitsPerPixel * unit;
			Vertex quad[6];
			makeQuad(quad, x0, y0 + (y1 - y0) * 0.4f, x1, y0 + (y1 - y0) * 0.6f, float(50.0 + guess - half), float(50.0 + guess + half), false, false);
			DrawItem item = quadItem(0, false, quad, -1, -1);
			item.ff = s;
			items.push_back(item);
		});
	return scene;
}

/// ZBIAS at sub-pixel resolution: per tile one decal sloped through the plane of the base
/// quad (left in front, right behind), a row of tiles per ZBIAS step (0, 1, 2, 4, 7, 8, 12, 16,
/// the game uses 7 and 8), a column per depth slope (0.25 to 4096 depth units per pixel).
/// Each row of pixels is a 1/height column further back, so the mean width of the visible
/// decal gives the bias to a fraction of a column. Found with it: the slope-scaled part is
/// (0.25 + step / 8), not proportional to the step (render::zbiasSlopeScale).
Scene buildZBiasScene(bool list)
{
	Scene scene;
	scene.destAlpha = true;
	{
		auto bg = baseState();
		setStage(*bg, 0, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		Vertex quad[6];
		makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
		DrawItem item = quadItem(0, false, quad, 2, -1);
		item.ff = bg;
		scene.items.push_back(item);
	}
	const uint32_t steps[] = { 0, 1, 2, 4, 7, 8, 12, 16 };
	const float slopes[] = { 0.25f, 1.0f, 4.0f, 16.0f, 64.0f, 256.0f, 1024.0f, 4096.0f };
	const float cellW = float(Width) / 8, cellH = float(Height) / 8;
	const double unit = 100.0 / 16777215.0; // z per depth unit (zRange 100, D24)
	for (int row = 0; row < 8; ++row)
		for (int col = 0; col < 8; ++col)
		{
			const uint32_t zbias = steps[row];
			const float unitsPerPixel = slopes[col];
			if (list)
				std::printf("%2d  ZBIAS %u, Steigung %g\n", row * 8 + col, zbias, unitsPerPixel);
			const float x0 = col * cellW + 6.0f, y0 = row * cellH + 6.0f, x1 = x0 + cellW - 12.0f, y1 = y0 + cellH - 12.0f;
			auto base = baseState();
			setStage(*base, 0, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_DIFFUSE);
			scene.items.push_back(ffItem(base, x0, y0, x1, y1, 50.0f, 0, -1));
			auto s = baseState();
			setStage(*s, 0, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_TFACTOR, d8::TOP_SELECTARG2, d8::TA_TEXTURE, d8::TA_TFACTOR);
			s->setRs(d8::RS_ZBIAS, zbias);
			s->setRs(d8::RS_ZWRITEENABLE, 0);
			// centred on the measured bias, so a wrong model shows as a shift of the cut
			const double expected = (2.0 * zbias - render::zbiasSlopeScale(zbias) * unitsPerPixel) * unit;
			const double half = 0.5 * (x1 - x0) * unitsPerPixel * unit;
			Vertex quad[6];
			makeQuad(quad, x0, y0, x1, y1, float(50.0 + expected - half), float(50.0 + expected + half), false, false);
			for (Vertex& v : quad)
				if (v.position[1] > y0 + 1.0f)
					v.position[2] += float(unitsPerPixel * unit); // one column further back at the bottom
			DrawItem item = quadItem(0, false, quad, -1, -1);
			item.ff = s;
			scene.items.push_back(item);
		}
	return scene;
}

/// Declarations of the game's vertex shaders (W3DTreeBuffer, W3DShaderManager).
const uint32_t TreesDeclaration[] = { 0x20000000, 0x40020000, 0x40020001, 0x40040002, 0x40010007, 0xFFFFFFFF };
const uint32_t MotionBlurDeclaration[] = { 0x20000000, 0x40020000, 0x40040001, 0x40010002, 0xFFFFFFFF };

/// Fixed-function state around a pixel shader: 4 stages with linear filters, stage 2 reads
/// set 0 scaled by a texture matrix, stage 3 the camera-space position (like the game's
/// cloud and noise layers), bump matrices on stages 1 and 2, the shader constants.
std::shared_ptr<FFState> shaderState()
{
	auto s = baseState();
	for (uint32_t st = 0; st < 4; ++st)
	{
		s->setTss(st, d8::TSS_MINFILTER, d8::TEXF_LINEAR);
		s->setTss(st, d8::TSS_MAGFILTER, d8::TEXF_LINEAR);
	}
	setStage(*s, 0, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_MODULATE, d8::TA_TEXTURE, d8::TA_DIFFUSE);
	s->setRs(d8::RS_FOGVERTEXMODE, d8::FOG_LINEAR);
	s->setRs(d8::RS_FOGCOLOR, FogColor);
	s->setTss(2, d8::TSS_TEXCOORDINDEX, 0);
	s->setTss(2, d8::TSS_TEXTURETRANSFORMFLAGS, d8::TTFF_COUNT2);
	s->textureMatrix[2][0][0] = 2.0f;
	s->textureMatrix[2][1][1] = 1.5f;
	s->setTss(3, d8::TSS_TEXCOORDINDEX, d8::TCI_CAMERASPACEPOSITION | 3);
	s->setTss(3, d8::TSS_TEXTURETRANSFORMFLAGS, d8::TTFF_COUNT2);
	s->textureMatrix[3][0][0] = 1.0f / 48.0f;
	s->textureMatrix[3][1][1] = 1.0f / 40.0f;
	s->textureMatrix[3][3][0] = 0.3f;
	// a different, asymmetric matrix per stage: shows which stage texbem reads and in which order
	for (uint32_t st = 0; st < 4; ++st)
	{
		s->setTssFloat(st, d8::TSS_BUMPENVMAT00, 0.03f * (st + 1));
		s->setTssFloat(st, d8::TSS_BUMPENVMAT01, 0.03f);
		s->setTssFloat(st, d8::TSS_BUMPENVMAT10, -0.02f * (st + 1));
		s->setTssFloat(st, d8::TSS_BUMPENVMAT11, 0.05f);
	}
	const float constants[8][4] = { { 0.5f, 0.5f, 0.5f, 0.5f }, { 0.5f, 0.5f, 0.5f, 0.5f }, { 0.6f, 0.3f, 0.9f, 0.4f },
		{ 0.25f, 0.75f, 0.5f, 1.0f }, { 0.1f, 0.2f, 0.3f, 0.4f }, { 0.9f, 0.8f, 0.7f, 0.6f }, { 1.0f, 0.0f, 0.5f, 0.25f },
		{ 0.33f, 0.66f, 0.99f, 0.5f } };
	std::memcpy(s->pixelShaderConstants, constants, sizeof(constants));
	return s;
}

void orthoProjection(float m[4][4], bool centered, float zRange);

/// The projection for a vertex shader: transposed, so m4x4 / dp4 with rows N..N+3 gives clip space.
void setProjectionConstants(FFState& s, uint32_t first)
{
	float proj[4][4];
	orthoProjection(proj, false, 100.0f);
	for (int r = 0; r < 4; ++r)
		for (int c = 0; c < 4; ++c)
			s.vertexShaderConstants[first + r][c] = proj[c][r];
}

Scene buildShaderScene(bool list)
{
	Scene scene;
	scene.destAlpha = true;
	{
		auto bg = baseState();
		setStage(*bg, 0, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE, d8::TOP_SELECTARG1, d8::TA_TEXTURE, d8::TA_DIFFUSE);
		Vertex quad[6];
		makeQuad(quad, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
		DrawItem item = quadItem(0, false, quad, 2, -1);
		item.ff = bg;
		scene.items.push_back(item);
	}

	const int columns = 6, rows = 6;
	const float cellW = float(Width) / columns, cellH = float(Height) / rows;
	int index = 0;
	auto add = [&](const std::string& name, auto setup) {
		const float x0 = (index % columns) * cellW + 6.0f, y0 = (index / columns) * cellH + 6.0f;
		if (list)
			std::printf("%2d  %s\n", index, name.c_str());
		setup(scene.items, x0, y0, x0 + cellW - 12.0f, y0 + cellH - 12.0f);
		++index;
	};
	auto psItem = [](std::shared_ptr<FFState> s, const uint32_t* ps, float x0, float y0, float x1, float y1, float zLeft, float zRight,
					  const int t[4]) {
		Vertex quad[6];
		makeQuad(quad, x0, y0, x1, y1, zLeft, zRight, false, false);
		DrawItem item = quadItem(0, false, quad, t[0], t[1]);
		item.texture2 = t[2];
		item.texture3 = t[3];
		item.ff = std::move(s);
		item.pixelShader = ps;
		return item;
	};

	// Every pixel shader after the fixed-function vertex pipeline. `bump`: stage whose
	// texture is the bump map (source of texbem), -1 = none.
	const struct { const char* name; const uint32_t* code; int bump; } pixelShaders[] = {
		{ "terrain.pso", gameshaders::terrain_pso, -1 }, { "terrainnoise.pso", gameshaders::terrainnoise_pso, -1 },
		{ "terrainnoise2.pso", gameshaders::terrainnoise2_pso, -1 }, { "roadnoise2.pso", gameshaders::roadnoise2_pso, -1 },
		{ "fterrain.pso", gameshaders::fterrain_pso, -1 }, { "fterrain0.pso", gameshaders::fterrain0_pso, -1 },
		{ "fterrainnoise.pso", gameshaders::fterrainnoise_pso, -1 }, { "fterrainnoise2.pso", gameshaders::fterrainnoise2_pso, -1 },
		{ "monochrome.pso", gameshaders::monochrome_pso, -1 }, { "invmonochrome.pso", gameshaders::invmonochrome_pso, -1 },
		{ "motionblur.pso", gameshaders::motionblur_pso, 1 }, { "Trees.pso", gameshaders::Trees_pso, -1 },
		{ "WaterRiver", gameshaders::WaterRiver_pso, -1 }, { "WaterTrapezoid", gameshaders::WaterTrapezoid_pso, -1 },
		{ "range.pso (Wertebereich)", gameshaders::range_pso, -1 }, { "range4.pso (Wertebereich x4)", gameshaders::range4_pso, -1 },
		{ "modifiers.pso", gameshaders::modifiers_pso, -1 }, { "cnd.pso", gameshaders::cnd_pso, -1 },
		{ "coissue.pso", gameshaders::coissue_pso, -1 }, { "texcoord.pso", gameshaders::texcoord_pso, -1 },
	};
	for (const auto& ps : pixelShaders)
		add(ps.name, [&](auto& items, float x0, float y0, float x1, float y1) {
			auto s = shaderState();
			if (ps.code == gameshaders::range4_pso)
				for (float& v : s->pixelShaderConstants[0])
					v = 0.125f;
			int t[4] = { 0, 1, 2, 0 };
			if (ps.bump >= 0)
			{
				t[ps.bump] = BumpTexture;
				t[ps.bump + 1] = 0;
			}
			items.push_back(psItem(s, ps.code, x0, y0, x1, y1, 20.0f, 20.0f, t));
		});

	const int standard[4] = { 0, 1, 2, 0 };
	add("Trees.pso + Alpha-Test GREATER 0x60", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = shaderState();
		s->setRs(d8::RS_ALPHATESTENABLE, 1);
		s->setRs(d8::RS_ALPHAFUNC, d8::CMP_GREATER);
		s->setRs(d8::RS_ALPHAREF, 0x60);
		items.push_back(psItem(s, gameshaders::Trees_pso, x0, y0, x1, y1, 20.0f, 20.0f, standard));
	});
	add("terrainnoise2.pso + Nebel", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = shaderState();
		s->setRs(d8::RS_FOGENABLE, 1);
		items.push_back(psItem(s, gameshaders::terrainnoise2_pso, x0, y0, x1, y1, 20.0f, 80.0f, standard));
	});
	add("terrain.pso FLAT", [&](auto& items, float x0, float y0, float x1, float y1) {
		auto s = shaderState();
		s->setRs(d8::RS_SHADEMODE, d8::SHADE_FLAT);
		items.push_back(psItem(s, gameshaders::terrain_pso, x0, y0, x1, y1, 20.0f, 20.0f, standard));
	});

	// Vertex shaders. The vertex data is packed in the vertex format with the declaration's layout.
	auto vsItem = [](std::shared_ptr<FFState> s, const uint32_t* vs, const uint32_t* declaration, const uint32_t* ps, uint32_t format,
					  const Vertex quad[6], const int t[4]) {
		DrawItem item = quadItem(0, false, quad, t[0], t[1]);
		item.texture2 = t[2];
		item.texture3 = t[3];
		item.ff = std::move(s);
		item.vertexShader = vs;
		item.declaration = declaration;
		item.pixelShader = ps;
		item.format = format;
		item.raw = pack(format, item.vertices);
		return item;
	};
	using namespace render::vertex;
	// Trees.vso: v1 = (wave index, colour scale, base z); c4-7 WVP, c8+ wave entries, c32/c33 shroud
	auto treeState = [] {
		auto s = shaderState();
		setProjectionConstants(*s, 4);
		const float waves[4][4] = { { 1.5f, 0.0f, 0.0f, 0.0f }, { -1.0f, 0.5f, 0.0f, 0.0f }, { 0.0f, -1.2f, 0.0f, 0.0f }, { 0.8f, 0.8f, 0.0f, 0.0f } };
		std::memcpy(s->vertexShaderConstants[8], waves, sizeof(waves));
		const float shroudOffset[4] = { -100.0f, -50.0f, 0.0f, 0.0f }, shroudScale[4] = { 1.0f / 64.0f, 1.0f / 64.0f, 1.0f, 1.0f };
		std::memcpy(s->vertexShaderConstants[32], shroudOffset, sizeof(shroudOffset));
		std::memcpy(s->vertexShaderConstants[33], shroudScale, sizeof(shroudScale));
		return s;
	};
	auto treeQuad = [](Vertex quad[6], float x0, float y0, float x1, float y1, const float index[4]) {
		makeQuad(quad, x0 + 15.0f, y0 + 15.0f, x1 - 15.0f, y1 - 15.0f, 20.0f, 20.0f, false, false);
		for (int i = 0; i < 6; ++i)
		{
			const int corner = (quad[i].uv0[0] > 0.5f ? 1 : 0) + (quad[i].uv0[1] > 0.5f ? 2 : 0);
			quad[i].normal[0] = index[corner];
			quad[i].normal[1] = 0.8f;
			quad[i].normal[2] = 10.0f;
		}
	};
	add("Trees.vso + Trees.pso", [&](auto& items, float x0, float y0, float x1, float y1) {
		Vertex quad[6];
		const float index[4] = { 0.0f, 1.0f, 2.0f, 3.0f };
		treeQuad(quad, x0, y0, x1, y1, index);
		items.push_back(vsItem(treeState(), gameshaders::Trees_vso, TreesDeclaration, gameshaders::Trees_pso, XYZ | Normal | Diffuse | uv(1), quad, standard));
	});
	add("Trees.vso a0-Rundung (0.4 / 0.6 / 1.5 / 2.5)", [&](auto& items, float x0, float y0, float x1, float y1) {
		Vertex quad[6];
		const float index[4] = { 0.4f, 0.6f, 1.5f, 2.5f };
		treeQuad(quad, x0, y0, x1, y1, index);
		items.push_back(vsItem(treeState(), gameshaders::Trees_vso, TreesDeclaration, gameshaders::Trees_pso, XYZ | Normal | Diffuse | uv(1), quad, standard));
	});
	add("Trees.vso ohne Pixel-Shader", [&](auto& items, float x0, float y0, float x1, float y1) {
		Vertex quad[6];
		const float index[4] = { 0.0f, 1.0f, 2.0f, 3.0f };
		treeQuad(quad, x0, y0, x1, y1, index);
		items.push_back(vsItem(treeState(), gameshaders::Trees_vso, TreesDeclaration, nullptr, XYZ | Normal | Diffuse | uv(1), quad, standard));
	});
	add("MotionBlur.vso (Clip-Raum) + motionblur.pso", [&](auto& items, float x0, float y0, float x1, float y1) {
		Vertex quad[6];
		makeQuad(quad, x0, y0, x1, y1, 0.3f, 0.3f, false, false);
		for (Vertex& v : quad)
		{
			v.position[0] = v.position[0] / Width * 2.0f - 1.0f;
			v.position[1] = 1.0f - v.position[1] / Height * 2.0f;
		}
		const int t[4] = { 0, BumpTexture, 0, 1 };
		items.push_back(vsItem(shaderState(), gameshaders::MotionBlur_vso, MotionBlurDeclaration, gameshaders::motionblur_pso, XYZ | Diffuse | uv(1), quad, t));
	});
	return scene;
}

int checkResourcesD3D11(rhi::Device& device)
{
	using namespace render::d3dfmt;
	int failures = 0;
	auto check = [&](bool ok, const char* what) {
		std::printf("  %s %s\n", ok ? "OK    " : "FEHLER", what);
		if (!ok)
			++failures;
	};
	const render::TextureFormatSupport support = render::queryTextureFormatSupport(device);

	// 1. Read-after-write through the lock, and the GPU holds the same texels.
	{
		render::TextureCreateInfo info;
		info.format = A8R8G8B8;
		info.width = info.height = 32;
		info.mipLevels = 0;
		auto t = render::TextureResource::create(device, info, support);
		std::vector<uint32_t> pattern(16 * 16);
		for (size_t i = 0; i < pattern.size(); ++i)
			pattern[i] = 0x80000000u | uint32_t(i * 2654435761u >> 8);
		render::LockedRect lr = t->lock(1);
		for (uint32_t row = 0; row < 16; ++row)
			std::memcpy(static_cast<uint8_t*>(lr.bits) + row * lr.pitch, &pattern[row * 16], 64);
		t->unlock(1);
		lr = t->lock(1, nullptr, render::lock::ReadOnly);
		bool same = true;
		for (uint32_t row = 0; row < 16; ++row)
			same = same && !std::memcmp(static_cast<uint8_t*>(lr.bits) + row * lr.pitch, &pattern[row * 16], 64);
		t->unlock(1);
		check(t->levelCount() == 6, "volle Mip-Kette 32x32 = 6 Stufen");
		check(same, "Lock zum Lesen liefert das Geschriebene (A8R8G8B8, Stufe 1)");
		std::vector<uint8_t> gpu;
		check(device.readTexture(t->gpuTexture(), 1, gpu) && !std::memcmp(gpu.data(), pattern.data(), 16 * 16 * 4), "GPU-Inhalt Stufe 1 = Geschriebenes");
		check(t->lock(1).bits && !t->lock(1).bits, "zweiter Lock derselben Stufe wird abgelehnt");
		t->unlock(1);
	}
	// 2. Partial lock of a DXT1 texture: only the locked blocks change on the GPU.
	{
		render::TextureCreateInfo info;
		info.format = DXT1;
		info.width = info.height = 16;
		auto t = render::TextureResource::create(device, info, support);
		const rhi::Rect bad = { 2, 0, 8, 4 };
		check(!t->lock(0, &bad).bits, "DXT-Lock ausserhalb der 4er-Bloecke wird abgelehnt");
		const rhi::Rect r = { 4, 8, 12, 12 };
		render::LockedRect lr = t->lock(0, &r);
		std::memset(lr.bits, 0xAB, 16); // two blocks
		t->unlock(0);
		std::vector<uint8_t> gpu;
		device.readTexture(t->gpuTexture(), 0, gpu);
		bool ok = gpu.size() == 4 * 32;
		for (uint32_t block = 0; ok && block < 16; ++block)
		{
			const bool inRect = block / 4 == 2 && (block % 4 == 1 || block % 4 == 2);
			for (int k = 0; k < 8; ++k)
				ok = ok && gpu[block * 8 + k] == (inRect ? 0xAB : 0);
		}
		check(ok, "DXT1 Teil-Lock: genau die gesperrten Bloecke auf der GPU geaendert");
	}
	// 3. Converted format: L8 arrives as (L, L, L, 1).
	{
		render::TextureCreateInfo info;
		info.format = L8;
		info.width = info.height = 8;
		auto t = render::TextureResource::create(device, info, support);
		const rhi::Rect r = { 2, 3, 5, 4 };
		render::LockedRect lr = t->lock(0, &r);
		static_cast<uint8_t*>(lr.bits)[0] = 10;
		static_cast<uint8_t*>(lr.bits)[1] = 128;
		static_cast<uint8_t*>(lr.bits)[2] = 250;
		t->unlock(0);
		std::vector<uint8_t> gpu;
		device.readTexture(t->gpuTexture(), 0, gpu);
		uint32_t texels[3];
		std::memcpy(texels, &gpu[(3 * 8 + 2) * 4], 12);
		check(texels[0] == 0xFF0A0A0Au && texels[1] == 0xFF808080u && texels[2] == 0xFFFAFAFAu, "L8 Teil-Lock kommt als (L,L,L,1) an");
	}
	// 4. Render target: lock reads what the GPU drew, writes go back.
	{
		render::TextureCreateInfo info;
		info.format = X8R8G8B8;
		info.width = info.height = 64;
		info.renderTarget = true;
		std::string error;
		auto t = render::TextureResource::create(device, info, support, &error);
		check(t != nullptr, "Render-Target X8R8G8B8 anlegen");
		if (t)
		{
			const float color[4] = { 0.2f, 0.6f, 1.0f, 1.0f };
			device.context().clearColor(t->gpuTexture(), color);
			render::LockedRect lr = t->lock(0, nullptr, render::lock::ReadOnly);
			bool ok = lr.bits != nullptr;
			for (uint32_t y = 0; ok && y < 64; ++y)
				for (uint32_t x = 0; ok && x < 64; ++x)
				{
					uint32_t v;
					std::memcpy(&v, static_cast<uint8_t*>(lr.bits) + y * lr.pitch + x * 4, 4);
					ok = (v & 0xFFFFFF) == 0x3399FF;
				}
			t->unlock(0);
			check(ok, "Lock eines Render-Targets liest das Gezeichnete");
			const rhi::Rect r = { 8, 8, 16, 16 };
			lr = t->lock(0, &r);
			for (uint32_t y = 0; y < 8; ++y)
				for (uint32_t x = 0; x < 8; ++x)
				{
					const uint32_t v = 0xFF102030u;
					std::memcpy(static_cast<uint8_t*>(lr.bits) + y * lr.pitch + x * 4, &v, 4);
				}
			t->unlock(0);
			std::vector<uint8_t> gpu;
			device.readTexture(t->gpuTexture(), 0, gpu);
			uint32_t inside, outside;
			std::memcpy(&inside, &gpu[(10 * 64 + 10) * 4], 4);
			std::memcpy(&outside, &gpu[(20 * 64 + 20) * 4], 4);
			check((inside & 0xFFFFFF) == 0x102030 && (outside & 0xFFFFFF) == 0x3399FF, "Schreib-Lock eines Render-Targets aendert nur das Rechteck");
		}
	}
	return failures;
}

/// Orthographic projection from pixel coordinates; row-vector convention.
/// (The half-pixel difference between D3D8 and D3D11 is handled by the renderer:
/// MaterialTransform::d3d8PixelCenters.)
void orthoProjection(float m[4][4], bool centered, float zRange)
{
	std::memset(m, 0, sizeof(float) * 16);
	m[0][0] = 2.0f / Width;
	m[1][1] = -2.0f / Height;
	m[2][2] = 1.0f / zRange;
	m[3][0] = centered ? 0.0f : -1.0f;
	m[3][1] = centered ? 0.0f : 1.0f;
	m[3][3] = 1.0f;
}

bool writeBmp(const char* path, uint32_t width, uint32_t height, const std::vector<uint8_t>& bgrx)
{
	FILE* f = std::fopen(path, "wb");
	if (!f)
		return false;
	const uint32_t rowSize = (width * 3 + 3) & ~3u;
	BITMAPFILEHEADER fh = {};
	BITMAPINFOHEADER ih = {};
	fh.bfType = 0x4D42;
	fh.bfOffBits = sizeof(fh) + sizeof(ih);
	fh.bfSize = fh.bfOffBits + rowSize * height;
	ih.biSize = sizeof(ih);
	ih.biWidth = LONG(width);
	ih.biHeight = LONG(height);
	ih.biPlanes = 1;
	ih.biBitCount = 24;
	ih.biSizeImage = rowSize * height;
	std::fwrite(&fh, sizeof(fh), 1, f);
	std::fwrite(&ih, sizeof(ih), 1, f);
	std::vector<uint8_t> row(rowSize, 0);
	for (int32_t y = int32_t(height) - 1; y >= 0; --y)
	{
		for (uint32_t x = 0; x < width; ++x)
			std::memcpy(&row[x * 3], &bgrx[(size_t(y) * width + x) * 4], 3);
		std::fwrite(row.data(), 1, rowSize, f);
	}
	std::fclose(f);
	return true;
}

LRESULT CALLBACK windowProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam)
{
	if (msg == WM_DESTROY)
	{
		PostQuitMessage(0);
		return 0;
	}
	return DefWindowProcA(hwnd, msg, wParam, lParam);
}

int fail(const char* what, const std::string& detail = {})
{
	std::fprintf(stderr, "FEHLER: %s %s\n", what, detail.c_str());
	return 1;
}

//-----------------------------------------------------------------------------
// Direct3D 8 reference: the texture stage logic of DX8Wrapper::Apply_Shader
// (WW3D2/dx8wrapper.cpp), copied as it is for hardware that supports every texture
// op (the Voodoo3 branch and caps fallbacks are not taken on such hardware).
//-----------------------------------------------------------------------------

void applyShaderClassD3D8(IDirect3DDevice8* dev, uint32_t bits, bool fogEnabled, uint32_t fogColorGlobal)
{
	auto get = [bits](uint32_t mask, uint32_t shift) { return (bits & mask) >> shift; };
	static const D3DBLEND srcLUT[] = { D3DBLEND_ZERO, D3DBLEND_ONE, D3DBLEND_SRCALPHA, D3DBLEND_DESTCOLOR };
	static const D3DBLEND dstLUT[] = { D3DBLEND_ZERO, D3DBLEND_ONE, D3DBLEND_SRCCOLOR, D3DBLEND_INVSRCCOLOR, D3DBLEND_SRCALPHA, D3DBLEND_INVSRCALPHA };

	D3DBLEND sf, df;
	if (!get(MASK_COLORMASK, SHIFT_COLORMASK))
	{
		sf = D3DBLEND_ZERO;
		df = D3DBLEND_ONE;
	}
	else
	{
		sf = srcLUT[get(MASK_SRCBLEND, SHIFT_SRCBLEND)];
		df = dstLUT[get(MASK_DSTBLEND, SHIFT_DSTBLEND)];
	}
	BOOL blendOn = FALSE;
	if (sf != D3DBLEND_ONE || df != D3DBLEND_ZERO)
	{
		dev->SetRenderState(D3DRS_SRCBLEND, sf);
		dev->SetRenderState(D3DRS_DESTBLEND, df);
		blendOn = TRUE;
	}
	dev->SetRenderState(D3DRS_ALPHABLENDENABLE, blendOn);
	BOOL alphaTest = FALSE;
	if (get(MASK_ALPHATEST, SHIFT_ALPHATEST))
	{
		const unsigned char alphareference = 0x60;
		if (sf == D3DBLEND_INVSRCALPHA)
		{
			dev->SetRenderState(D3DRS_ALPHAREF, 0xff - alphareference);
			dev->SetRenderState(D3DRS_ALPHAFUNC, D3DCMP_LESSEQUAL);
		}
		else
		{
			dev->SetRenderState(D3DRS_ALPHAREF, alphareference);
			dev->SetRenderState(D3DRS_ALPHAFUNC, D3DCMP_GREATEREQUAL);
		}
		alphaTest = TRUE;
	}
	dev->SetRenderState(D3DRS_ALPHATESTENABLE, alphaTest);

	if (fogEnabled)
	{
		BOOL fm = FALSE;
		D3DCOLOR fogColor = fogColorGlobal;
		switch (get(MASK_FOG, SHIFT_FOG))
		{
		case FOG_ENABLE: fm = TRUE; break;
		case FOG_SCALE_FRAGMENT: fogColor = 0; fm = TRUE; break;
		case FOG_WHITE: fogColor = 0xffffff; fm = TRUE; break;
		case FOG_DISABLE: fm = FALSE; break;
		}
		dev->SetRenderState(D3DRS_FOGENABLE, fm);
		if (fm)
			dev->SetRenderState(D3DRS_FOGCOLOR, fogColor);
	}
	else
		dev->SetRenderState(D3DRS_FOGENABLE, FALSE);

	D3DTEXTUREOP PricOp = D3DTOP_SELECTARG1;
	DWORD PricArg1 = D3DTA_DIFFUSE, PricArg2 = D3DTA_DIFFUSE;
	D3DTEXTUREOP PriaOp = D3DTOP_SELECTARG1;
	DWORD PriaArg1 = D3DTA_DIFFUSE, PriaArg2 = D3DTA_DIFFUSE;
	D3DTEXTUREOP SeccOp = D3DTOP_DISABLE;
	DWORD SeccArg1 = D3DTA_TEXTURE, SeccArg2 = D3DTA_CURRENT;
	D3DTEXTUREOP SecaOp = D3DTOP_DISABLE;
	DWORD SecaArg1 = D3DTA_TEXTURE, SecaArg2 = D3DTA_CURRENT;

	const bool texturing = get(MASK_TEXTURING, SHIFT_TEXTURING) != 0;
	if (texturing)
	{
		switch (get(MASK_PRIGRADIENT, SHIFT_PRIGRADIENT))
		{
		case GRADIENT_DISABLE:
			PricOp = D3DTOP_SELECTARG1; PricArg1 = D3DTA_TEXTURE; PricArg2 = D3DTA_CURRENT;
			PriaOp = D3DTOP_SELECTARG1; PriaArg1 = D3DTA_TEXTURE; PriaArg2 = D3DTA_CURRENT;
			break;
		default:
		case GRADIENT_MODULATE:
			PricOp = D3DTOP_MODULATE; PricArg1 = D3DTA_TEXTURE; PricArg2 = D3DTA_DIFFUSE;
			PriaOp = D3DTOP_MODULATE; PriaArg1 = D3DTA_TEXTURE; PriaArg2 = D3DTA_DIFFUSE;
			break;
		case GRADIENT_ADD:
			PricOp = D3DTOP_ADD; PricArg1 = D3DTA_TEXTURE; PricArg2 = D3DTA_DIFFUSE;
			PriaOp = D3DTOP_MODULATE; PriaArg1 = D3DTA_TEXTURE; PriaArg2 = D3DTA_DIFFUSE;
			break;
		case GRADIENT_BUMPENVMAP:
			PricOp = D3DTOP_BUMPENVMAP; PricArg1 = D3DTA_TEXTURE; PricArg2 = D3DTA_DIFFUSE;
			PriaOp = D3DTOP_DISABLE; PriaArg1 = D3DTA_TEXTURE; PriaArg2 = D3DTA_CURRENT;
			break;
		case GRADIENT_BUMPENVMAPLUMINANCE:
			PricOp = D3DTOP_BUMPENVMAPLUMINANCE; PricArg1 = D3DTA_TEXTURE; PricArg2 = D3DTA_DIFFUSE;
			PriaOp = D3DTOP_DISABLE; PriaArg1 = D3DTA_TEXTURE; PriaArg2 = D3DTA_CURRENT;
			break;
		case GRADIENT_MODULATE2X:
			PricOp = D3DTOP_MODULATE2X; PricArg1 = D3DTA_TEXTURE; PricArg2 = D3DTA_DIFFUSE;
			PriaOp = D3DTOP_MODULATE; PriaArg1 = D3DTA_TEXTURE; PriaArg2 = D3DTA_DIFFUSE;
			break;
		}
		switch (get(MASK_POSTDETAILCOLORFUNC, SHIFT_POSTDETAILCOLORFUNC))
		{
		default:
		case DETAILCOLOR_DISABLE: break;
		case DETAILCOLOR_DETAIL: SeccOp = D3DTOP_SELECTARG1; SeccArg1 = D3DTA_TEXTURE; SeccArg2 = D3DTA_CURRENT; break;
		case DETAILCOLOR_SCALE: SeccOp = D3DTOP_MODULATE; SeccArg1 = D3DTA_TEXTURE; SeccArg2 = D3DTA_CURRENT; break;
		case DETAILCOLOR_INVSCALE: SeccOp = D3DTOP_ADDSMOOTH; SeccArg1 = D3DTA_TEXTURE; SeccArg2 = D3DTA_CURRENT; break;
		case DETAILCOLOR_ADD: SeccOp = D3DTOP_ADD; SeccArg1 = D3DTA_TEXTURE; SeccArg2 = D3DTA_CURRENT; break;
		case DETAILCOLOR_SUB: SeccOp = D3DTOP_SUBTRACT; SeccArg1 = D3DTA_TEXTURE; SeccArg2 = D3DTA_CURRENT; break;
		case DETAILCOLOR_SUBR: SeccOp = D3DTOP_SUBTRACT; SeccArg1 = D3DTA_CURRENT; SeccArg2 = D3DTA_TEXTURE; break;
		case DETAILCOLOR_BLEND: SeccOp = D3DTOP_BLENDTEXTUREALPHA; SeccArg1 = D3DTA_TEXTURE; SeccArg2 = D3DTA_CURRENT; break;
		case DETAILCOLOR_DETAILBLEND: SeccOp = D3DTOP_BLENDCURRENTALPHA; SeccArg1 = D3DTA_TEXTURE; SeccArg2 = D3DTA_CURRENT; break;
		case DETAILCOLOR_ADDSIGNED: SeccOp = D3DTOP_ADDSIGNED; SeccArg1 = D3DTA_TEXTURE; SeccArg2 = D3DTA_CURRENT; break;
		case DETAILCOLOR_ADDSIGNED2X: SeccOp = D3DTOP_ADDSIGNED2X; SeccArg1 = D3DTA_TEXTURE; SeccArg2 = D3DTA_CURRENT; break;
		case DETAILCOLOR_SCALE2X: SeccOp = D3DTOP_MODULATE2X; SeccArg1 = D3DTA_TEXTURE; SeccArg2 = D3DTA_CURRENT; break;
		case DETAILCOLOR_MODALPHAADDCOLOR: SeccOp = D3DTOP_MODULATEALPHA_ADDCOLOR; SeccArg1 = D3DTA_CURRENT; SeccArg2 = D3DTA_TEXTURE; break;
		}
		switch (get(MASK_POSTDETAILALPHAFUNC, SHIFT_POSTDETAILALPHAFUNC))
		{
		default:
		case DETAILALPHA_DISABLE: break;
		case DETAILALPHA_DETAIL: SecaOp = D3DTOP_SELECTARG1; SecaArg1 = D3DTA_TEXTURE; SecaArg2 = D3DTA_CURRENT; break;
		case DETAILALPHA_SCALE: SecaOp = D3DTOP_MODULATE; SecaArg1 = D3DTA_TEXTURE; SecaArg2 = D3DTA_CURRENT; break;
		case DETAILALPHA_INVSCALE: SecaOp = D3DTOP_ADDSMOOTH; SecaArg1 = D3DTA_TEXTURE; SecaArg2 = D3DTA_CURRENT; break;
		}
		if ((SeccOp != D3DTOP_DISABLE) && (SecaOp == D3DTOP_DISABLE))
		{
			SecaOp = D3DTOP_SELECTARG2;
			SecaArg2 = D3DTA_CURRENT;
		}
		else if ((SeccOp == D3DTOP_DISABLE) && (SecaOp != D3DTOP_DISABLE))
		{
			SeccOp = D3DTOP_SELECTARG2;
			SeccArg2 = D3DTA_CURRENT;
		}
	}
	else
	{
		switch (get(MASK_PRIGRADIENT, SHIFT_PRIGRADIENT))
		{
		case GRADIENT_DISABLE:
			PricOp = D3DTOP_DISABLE; PricArg1 = D3DTA_TEXTURE; PricArg2 = D3DTA_CURRENT;
			PriaOp = D3DTOP_DISABLE; PriaArg1 = D3DTA_TEXTURE; PriaArg2 = D3DTA_CURRENT;
			break;
		default:
		case GRADIENT_MODULATE:
		case GRADIENT_ADD:
			PricOp = D3DTOP_SELECTARG2; PricArg1 = D3DTA_TEXTURE; PricArg2 = D3DTA_DIFFUSE;
			PriaOp = D3DTOP_SELECTARG2; PriaArg1 = D3DTA_TEXTURE; PriaArg2 = D3DTA_DIFFUSE;
			break;
		}
	}

	dev->SetTextureStageState(0, D3DTSS_COLOROP, PricOp);
	dev->SetTextureStageState(0, D3DTSS_COLORARG1, PricArg1);
	dev->SetTextureStageState(0, D3DTSS_COLORARG2, PricArg2);
	dev->SetTextureStageState(0, D3DTSS_ALPHAOP, PriaOp);
	dev->SetTextureStageState(0, D3DTSS_ALPHAARG1, PriaArg1);
	dev->SetTextureStageState(0, D3DTSS_ALPHAARG2, PriaArg2);
	dev->SetTextureStageState(1, D3DTSS_COLOROP, SeccOp);
	dev->SetTextureStageState(1, D3DTSS_COLORARG1, SeccArg1);
	dev->SetTextureStageState(1, D3DTSS_COLORARG2, SeccArg2);
	dev->SetTextureStageState(1, D3DTSS_ALPHAOP, SecaOp);
	dev->SetTextureStageState(1, D3DTSS_ALPHAARG1, SecaArg1);
	dev->SetTextureStageState(1, D3DTSS_ALPHAARG2, SecaArg2);

	dev->SetRenderState(D3DRS_SPECULARENABLE, BOOL(get(MASK_SECGRADIENT, SHIFT_SECGRADIENT)));
	dev->SetRenderState(D3DRS_ZFUNC, D3DCMPFUNC(get(MASK_DEPTHCOMPARE, SHIFT_DEPTHCOMPARE) + 1));
	dev->SetRenderState(D3DRS_ZWRITEENABLE, BOOL(get(MASK_DEPTHMASK, SHIFT_DEPTHMASK)));
	dev->SetRenderState(D3DRS_CULLMODE, get(MASK_CULLMODE, SHIFT_CULLMODE) ? D3DCULL_CW : D3DCULL_NONE);
	dev->SetRenderState(D3DRS_ALPHATESTENABLE, BOOL(get(MASK_ALPHATEST, SHIFT_ALPHATEST)));
}
D3DCOLORVALUE colorValue(const float c[4])
{
	return { c[0], c[1], c[2], c[3] };
}

D3DLIGHT8 toD3D8(const render::Light& l)
{
	D3DLIGHT8 d = {};
	d.Type = D3DLIGHTTYPE(int32_t(l.type));
	d.Diffuse = colorValue(l.diffuse);
	d.Specular = colorValue(l.specular);
	d.Ambient = colorValue(l.ambient);
	d.Position = { l.position[0], l.position[1], l.position[2] };
	d.Direction = { l.direction[0], l.direction[1], l.direction[2] };
	d.Range = l.range;
	d.Falloff = l.falloff;
	d.Attenuation0 = l.attenuation0;
	d.Attenuation1 = l.attenuation1;
	d.Attenuation2 = l.attenuation2;
	d.Theta = l.theta;
	d.Phi = l.phi;
	return d;
}

/// What DX8Wrapper::Apply_Vertex_Material and DX8Wrapper::Set_Light_Environment set on the device.
void applyLightingD3D8(IDirect3DDevice8* dev, const render::VertexMaterial& m, const render::LightingState& s)
{
	D3DMATERIAL8 mat = {};
	mat.Diffuse = colorValue(m.diffuse);
	mat.Ambient = colorValue(m.ambient);
	mat.Specular = colorValue(m.specular);
	mat.Emissive = colorValue(m.emissive);
	mat.Power = m.power;
	dev->SetMaterial(&mat);
	dev->SetRenderState(D3DRS_LIGHTING, m.lighting);
	dev->SetRenderState(D3DRS_AMBIENTMATERIALSOURCE, DWORD(m.ambientSource));
	dev->SetRenderState(D3DRS_DIFFUSEMATERIALSOURCE, DWORD(m.diffuseSource));
	dev->SetRenderState(D3DRS_EMISSIVEMATERIALSOURCE, DWORD(m.emissiveSource));
	dev->SetRenderState(D3DRS_SPECULARMATERIALSOURCE, DWORD(m.specularSource));
	dev->SetRenderState(D3DRS_AMBIENT, s.globalAmbient);
	dev->SetRenderState(D3DRS_NORMALIZENORMALS, s.normalizeNormals);
	dev->SetRenderState(D3DRS_LOCALVIEWER, s.localViewer);
	for (DWORD i = 0; i < 4; ++i)
	{
		if (i < s.lightCount)
		{
			const D3DLIGHT8 light = toD3D8(s.lights[i]);
			dev->SetLight(i, &light);
			dev->LightEnable(i, TRUE);
		}
		else
			dev->LightEnable(i, FALSE);
	}
}

/// What the texture mappers (mapper.cpp) set: coordinate source, transform flags, texture matrix, bump matrix.
void applyTexCoordsD3D8(IDirect3DDevice8* dev, const render::TextureStageCoords coords[2], const render::BumpEnvironment& bump)
{
	for (DWORD stage = 0; stage < 2; ++stage)
	{
		const render::TextureStageCoords& c = coords[stage];
		dev->SetTextureStageState(stage, D3DTSS_TEXCOORDINDEX, (DWORD(c.source) << 16) | c.uvIndex);
		dev->SetTextureStageState(stage, D3DTSS_TEXTURETRANSFORMFLAGS, c.transform.count | (c.transform.projected ? D3DTTFF_PROJECTED : 0));
		dev->SetTransform(D3DTRANSFORMSTATETYPE(D3DTS_TEXTURE0 + stage), reinterpret_cast<const D3DMATRIX*>(c.matrix));
	}
	dev->SetTextureStageState(0, D3DTSS_BUMPENVMAT00, std::bit_cast<DWORD>(bump.matrix[0]));
	dev->SetTextureStageState(0, D3DTSS_BUMPENVMAT01, std::bit_cast<DWORD>(bump.matrix[1]));
	dev->SetTextureStageState(0, D3DTSS_BUMPENVMAT10, std::bit_cast<DWORD>(bump.matrix[2]));
	dev->SetTextureStageState(0, D3DTSS_BUMPENVMAT11, std::bit_cast<DWORD>(bump.matrix[3]));
	dev->SetTextureStageState(0, D3DTSS_BUMPENVLSCALE, std::bit_cast<DWORD>(bump.luminanceScale));
	dev->SetTextureStageState(0, D3DTSS_BUMPENVLOFFSET, std::bit_cast<DWORD>(bump.luminanceOffset));
}

/// The raw fixed-function state of a drawstates item, set as it is.
void applyFixedFunctionD3D8(IDirect3DDevice8* dev, const render::FixedFunctionState& s)
{
	static const D3DRENDERSTATETYPE renderStates[] = { D3DRS_ZENABLE, D3DRS_FILLMODE, D3DRS_SHADEMODE, D3DRS_ZWRITEENABLE,
		D3DRS_ALPHATESTENABLE, D3DRS_SRCBLEND, D3DRS_DESTBLEND, D3DRS_CULLMODE, D3DRS_ZFUNC, D3DRS_ALPHAREF, D3DRS_ALPHAFUNC,
		D3DRS_ALPHABLENDENABLE, D3DRS_FOGENABLE, D3DRS_SPECULARENABLE, D3DRS_FOGCOLOR, D3DRS_ZBIAS, D3DRS_STENCILENABLE,
		D3DRS_STENCILFAIL, D3DRS_STENCILZFAIL, D3DRS_STENCILPASS, D3DRS_STENCILFUNC, D3DRS_STENCILREF, D3DRS_STENCILMASK,
		D3DRS_STENCILWRITEMASK, D3DRS_TEXTUREFACTOR, D3DRS_LIGHTING, D3DRS_AMBIENT, D3DRS_COLORVERTEX, D3DRS_LOCALVIEWER,
		D3DRS_NORMALIZENORMALS, D3DRS_DIFFUSEMATERIALSOURCE, D3DRS_SPECULARMATERIALSOURCE, D3DRS_AMBIENTMATERIALSOURCE,
		D3DRS_EMISSIVEMATERIALSOURCE, D3DRS_COLORWRITEENABLE, D3DRS_BLENDOP };
	for (D3DRENDERSTATETYPE rs : renderStates)
		dev->SetRenderState(rs, s.renderStates[rs]);
	static const D3DTEXTURESTAGESTATETYPE stageStates[] = { D3DTSS_COLOROP, D3DTSS_COLORARG1, D3DTSS_COLORARG2, D3DTSS_ALPHAOP,
		D3DTSS_ALPHAARG1, D3DTSS_ALPHAARG2, D3DTSS_BUMPENVMAT00, D3DTSS_BUMPENVMAT01, D3DTSS_BUMPENVMAT10, D3DTSS_BUMPENVMAT11,
		D3DTSS_TEXCOORDINDEX, D3DTSS_ADDRESSU, D3DTSS_ADDRESSV, D3DTSS_BORDERCOLOR, D3DTSS_MAGFILTER, D3DTSS_MINFILTER,
		D3DTSS_MIPFILTER, D3DTSS_MIPMAPLODBIAS, D3DTSS_MAXMIPLEVEL, D3DTSS_MAXANISOTROPY, D3DTSS_BUMPENVLSCALE,
		D3DTSS_BUMPENVLOFFSET, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTSS_ADDRESSW, D3DTSS_COLORARG0, D3DTSS_ALPHAARG0,
		D3DTSS_RESULTARG };
	for (DWORD stage = 0; stage < 4; ++stage)
	{
		for (D3DTEXTURESTAGESTATETYPE tss : stageStates)
			dev->SetTextureStageState(stage, tss, s.stageStates[stage][tss]);
		dev->SetTransform(D3DTRANSFORMSTATETYPE(D3DTS_TEXTURE0 + stage), reinterpret_cast<const D3DMATRIX*>(s.textureMatrix[stage]));
	}
}

int renderD3D8(HWND hwnd, const Scene& scene, std::vector<uint8_t>& pixels)
{
	IDirect3D8* d3d = Direct3DCreate8(D3D_SDK_VERSION);
	if (!d3d)
		return fail("Direct3DCreate8");
	D3DPRESENT_PARAMETERS pp = {};
	pp.BackBufferWidth = Width;
	pp.BackBufferHeight = Height;
	pp.BackBufferFormat = scene.destAlpha ? D3DFMT_A8R8G8B8 : D3DFMT_X8R8G8B8;
	pp.BackBufferCount = 1;
	pp.SwapEffect = D3DSWAPEFFECT_DISCARD;
	pp.hDeviceWindow = hwnd;
	pp.Windowed = TRUE;
	pp.EnableAutoDepthStencil = TRUE;
	pp.AutoDepthStencilFormat = D3DFMT_D24S8;
	pp.Flags = D3DPRESENTFLAG_LOCKABLE_BACKBUFFER;
	IDirect3DDevice8* dev = nullptr;
	HRESULT hr = d3d->CreateDevice(D3DADAPTER_DEFAULT, D3DDEVTYPE_HAL, hwnd, D3DCREATE_HARDWARE_VERTEXPROCESSING, &pp, &dev);
	if (FAILED(hr))
		return fail("CreateDevice (D3D8)", std::to_string(hr));

	std::vector<IDirect3DTexture8*> textures(scene.textures.size(), nullptr);
	bool usesPalette = false;
	for (size_t i = 0; i < scene.textures.size(); ++i)
	{
		const TestTexture& t = scene.textures[i];
		const bool reference = !t.d3d8Reference.empty();
		const uint32_t format = reference ? t.d3d8ReferenceFormat : t.format;
		const std::vector<uint8_t>& data = reference ? t.d3d8Reference : t.data;
		const UINT levels = reference ? 1 : UINT(1 + t.moreLevels.size());
		if (FAILED(dev->CreateTexture(t.width, t.height, levels, 0, D3DFORMAT(format), D3DPOOL_MANAGED, &textures[i])))
			return fail("CreateTexture (D3D8)", std::to_string(format));
		for (UINT level = 0; level < levels; ++level)
		{
			const uint32_t w = std::max(1u, t.width >> level), h = std::max(1u, t.height >> level);
			const std::vector<uint8_t>& bytes = level == 0 ? data : t.moreLevels[level - 1];
			const uint32_t rowBytes = render::sourceRowPitch(format, w);
			D3DLOCKED_RECT lr;
			if (FAILED(textures[i]->LockRect(level, &lr, nullptr, 0)))
				return fail("LockRect (D3D8)", std::to_string(format));
			for (uint32_t y = 0; y < render::sourceRowCount(format, h); ++y)
				std::memcpy(static_cast<uint8_t*>(lr.pBits) + y * lr.Pitch, &bytes[size_t(y) * rowBytes], rowBytes);
			textures[i]->UnlockRect(level);
		}
		for (const TestTexture::Patch& patch : t.patches)
		{
			D3DLOCKED_RECT lr;
			if (FAILED(textures[i]->LockRect(patch.level, &lr, &patch.rect, 0)))
				return fail("LockRect Teilbereich (D3D8)", std::to_string(format));
			const uint32_t rowBytes = render::sourceRowPitch(format, uint32_t(patch.rect.right - patch.rect.left));
			for (uint32_t y = 0; y < render::sourceRowCount(format, uint32_t(patch.rect.bottom - patch.rect.top)); ++y)
				std::memcpy(static_cast<uint8_t*>(lr.pBits) + y * lr.Pitch, &patch.bytes[size_t(y) * rowBytes], rowBytes);
			textures[i]->UnlockRect(patch.level);
		}
		if (!reference && !t.palette.empty())
		{
			// One palette serves all paletted test textures (D3D8 has a current palette, not one per texture).
			PALETTEENTRY entries[256];
			for (int e = 0; e < 256; ++e)
				entries[e] = { BYTE(t.palette[e] >> 16), BYTE(t.palette[e] >> 8), BYTE(t.palette[e]), BYTE(t.palette[e] >> 24) };
			dev->SetPaletteEntries(0, entries);
			dev->SetCurrentTexturePalette(0);
			usesPalette = true;
		}
	}
	(void)usesPalette;

	D3DMATRIX proj;
	orthoProjection(reinterpret_cast<float(*)[4]>(&proj), scene.centered, scene.zRange);
	dev->SetTransform(D3DTS_VIEW, reinterpret_cast<const D3DMATRIX*>(scene.view));
	dev->SetTransform(D3DTS_PROJECTION, &proj);
	dev->SetRenderState(D3DRS_ZENABLE, D3DZB_TRUE);
	dev->SetRenderState(D3DRS_DITHERENABLE, FALSE);
	dev->SetRenderState(D3DRS_COLORVERTEX, TRUE);
	dev->SetRenderState(D3DRS_FOGTABLEMODE, D3DFOG_NONE);
	dev->SetRenderState(D3DRS_FOGVERTEXMODE, D3DFOG_LINEAR);
	dev->SetRenderState(D3DRS_RANGEFOGENABLE, FALSE);
	dev->SetRenderState(D3DRS_FOGSTART, std::bit_cast<DWORD>(FogStart));
	dev->SetRenderState(D3DRS_FOGEND, std::bit_cast<DWORD>(scene.centered ? scene.zRange * 0.4f : FogEnd));
	for (DWORD stage = 0; stage < 2; ++stage)
	{
		dev->SetTextureStageState(stage, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
		dev->SetTextureStageState(stage, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);
		dev->SetTextureStageState(stage, D3DTSS_MIPFILTER, scene.mipFilter == Scene::Mip::Linear ? D3DTEXF_LINEAR
			: scene.mipFilter == Scene::Mip::Point ? D3DTEXF_POINT : D3DTEXF_NONE);
		dev->SetTextureStageState(stage, D3DTSS_ADDRESSU, D3DTADDRESS_WRAP);
		dev->SetTextureStageState(stage, D3DTSS_ADDRESSV, D3DTADDRESS_WRAP);
		dev->SetTextureStageState(stage, D3DTSS_MAXANISOTROPY, scene.maxAnisotropy);
	}
	dev->SetTextureStageState(2, D3DTSS_COLOROP, D3DTOP_DISABLE);
	dev->SetTextureStageState(2, D3DTSS_ALPHAOP, D3DTOP_DISABLE);
	// Start state of the engine (DX8Wrapper::Set_Default_Global_Render_States): bump
	// luminance 1 / 0 on texture stage 1. The test items set stage 0 (applyTexCoordsD3D8).
	dev->SetTextureStageState(1, D3DTSS_BUMPENVLSCALE, std::bit_cast<DWORD>(1.0f));
	dev->SetTextureStageState(1, D3DTSS_BUMPENVLOFFSET, std::bit_cast<DWORD>(0.0f));
	D3DCAPS8 caps = {};
	dev->GetDeviceCaps(&caps);
	if (!(caps.RasterCaps & D3DPRASTERCAPS_FOGRANGE))
		std::fprintf(stderr, "Hinweis: Treiber meldet kein D3DPRASTERCAPS_FOGRANGE\n");
	std::map<const uint32_t*, DWORD> pixelShaders, vertexShaders;
	for (const DrawItem& item : scene.items)
	{
		if (item.pixelShader && !pixelShaders.count(item.pixelShader))
		{
			if (pixelShaders.empty())
				std::printf("D3D8: PixelShaderVersion %lx, MaxPixelShaderValue %g\n", caps.PixelShaderVersion & 0xffff,
					caps.MaxPixelShaderValue);
			DWORD handle = 0;
			if (const HRESULT phr = dev->CreatePixelShader(reinterpret_cast<const DWORD*>(item.pixelShader), &handle); FAILED(phr))
			{
				std::fprintf(stderr, "CreatePixelShader (D3D8) %08lx fuer Zeichenaufruf %zu\n", phr, size_t(&item - scene.items.data()));
				continue;
			}
			pixelShaders[item.pixelShader] = handle;
		}
		if (item.vertexShader && !vertexShaders.count(item.vertexShader))
		{
			DWORD handle = 0;
			if (FAILED(dev->CreateVertexShader(reinterpret_cast<const DWORD*>(item.declaration), reinterpret_cast<const DWORD*>(item.vertexShader),
					&handle, 0)))
			{
				std::fprintf(stderr, "CreateVertexShader (D3D8) fuer Zeichenaufruf %zu\n", size_t(&item - scene.items.data()));
				continue;
			}
			vertexShaders[item.vertexShader] = handle;
		}
	}

	// Static buffers: every item's vertices and (identity) indices at its own range,
	// written through one range lock per item like VertexBufferClass::AppendLockClass.
	IDirect3DVertexBuffer8* staticVB = nullptr;
	IDirect3DIndexBuffer8* staticIB = nullptr;
	std::vector<uint32_t> firstVertex, firstIndex;
	if (scene.staticBuffers)
	{
		uint32_t vertexBytes = 0, indexCount = 0;
		for (const DrawItem& item : scene.items)
		{
			render::VertexFormat f;
			render::decodeVertexFormat(item.format, f);
			vertexBytes += uint32_t(item.raw.size());
			indexCount += uint32_t(item.raw.size() / f.stride);
		}
		if (FAILED(dev->CreateVertexBuffer(vertexBytes, D3DUSAGE_WRITEONLY, 0, D3DPOOL_MANAGED, &staticVB))
			|| FAILED(dev->CreateIndexBuffer(indexCount * 2, D3DUSAGE_WRITEONLY, D3DFMT_INDEX16, D3DPOOL_MANAGED, &staticIB)))
			return fail("Puffer (D3D8)");
		uint32_t vbOffset = 0, ibFirst = 0;
		for (const DrawItem& item : scene.items)
		{
			render::VertexFormat f;
			render::decodeVertexFormat(item.format, f);
			const uint32_t count = uint32_t(item.raw.size() / f.stride);
			BYTE* p = nullptr;
			staticVB->Lock(vbOffset, UINT(item.raw.size()), &p, 0);
			std::memcpy(p, item.raw.data(), item.raw.size());
			staticVB->Unlock();
			staticIB->Lock(ibFirst * 2, count * 2, &p, 0);
			for (uint32_t k = 0; k < count; ++k)
				reinterpret_cast<uint16_t*>(p)[k] = uint16_t(k);
			staticIB->Unlock();
			firstVertex.push_back(vbOffset / f.stride);
			firstIndex.push_back(ibFirst);
			vbOffset += uint32_t(item.raw.size());
			ibFirst += count;
		}
	}

	dev->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER | D3DCLEAR_STENCIL, 0xFF000000, 1.0f, 0);
	dev->BeginScene();
	size_t itemIndex = 0;
	for (const DrawItem& item : scene.items)
	{
		dev->SetTransform(D3DTS_WORLD, reinterpret_cast<const D3DMATRIX*>(item.world));
		applyLightingD3D8(dev, item.material, item.lighting);
		applyTexCoordsD3D8(dev, item.coords, item.bump);
		if (item.ff)
			applyFixedFunctionD3D8(dev, *item.ff);
		else
		{
			applyShaderClassD3D8(dev, item.bits, item.fog, FogColor);
			if (item.bits & MASK_ALPHATEST)
				dev->SetRenderState(D3DRS_ALPHAREF, item.alphaRef);
		}
		dev->SetTexture(0, item.texture0 >= 0 ? textures[item.texture0] : nullptr);
		dev->SetTexture(1, item.texture1 >= 0 ? textures[item.texture1] : nullptr);
		dev->SetTexture(2, item.texture2 >= 0 ? textures[item.texture2] : nullptr);
		dev->SetTexture(3, item.texture3 >= 0 ? textures[item.texture3] : nullptr);
		dev->SetRenderState(D3DRS_RANGEFOGENABLE, item.rangeFog);
		render::VertexFormat format;
		render::decodeVertexFormat(item.format, format);
		if ((item.pixelShader && !pixelShaders.count(item.pixelShader)) || (item.vertexShader && !vertexShaders.count(item.vertexShader)))
		{
			++itemIndex;
			continue; // rejected by Direct3D 8 (reported above)
		}
		dev->SetPixelShader(item.pixelShader ? pixelShaders[item.pixelShader] : 0);
		if (item.pixelShader)
			dev->SetPixelShaderConstant(0, item.ff->pixelShaderConstants, 8);
		if (item.vertexShader)
		{
			dev->SetVertexShader(vertexShaders[item.vertexShader]);
			dev->SetVertexShaderConstant(0, item.ff->vertexShaderConstants, 96);
		}
		else
			dev->SetVertexShader(toD3DFvf(item.format));
		const UINT vertexCount = UINT(item.raw.size() / format.stride);
		if (scene.staticBuffers)
		{
			dev->SetStreamSource(0, staticVB, format.stride);
			dev->SetIndices(staticIB, firstVertex[itemIndex]);
			dev->DrawIndexedPrimitive(D3DPT_TRIANGLELIST, 0, vertexCount, firstIndex[itemIndex], vertexCount / 3);
		}
		else
			dev->DrawPrimitiveUP(D3DPT_TRIANGLELIST, vertexCount / 3, item.raw.data(), format.stride);
		++itemIndex;
	}
	dev->EndScene();

	IDirect3DSurface8* backBuffer = nullptr;
	dev->GetBackBuffer(0, D3DBACKBUFFER_TYPE_MONO, &backBuffer);
	D3DLOCKED_RECT lr;
	if (!backBuffer || FAILED(backBuffer->LockRect(&lr, nullptr, D3DLOCK_READONLY)))
		return fail("Backbuffer lesen (D3D8)");
	pixels.resize(size_t(Width) * Height * 4);
	for (uint32_t y = 0; y < Height; ++y)
		std::memcpy(&pixels[size_t(y) * Width * 4], static_cast<uint8_t*>(lr.pBits) + y * lr.Pitch, Width * 4);
	backBuffer->UnlockRect();
	backBuffer->Release();
	dev->Present(nullptr, nullptr, nullptr, nullptr);

	for (const auto& [code, handle] : pixelShaders)
		dev->DeletePixelShader(handle);
	for (const auto& [code, handle] : vertexShaders)
		dev->DeleteVertexShader(handle);
	for (IDirect3DTexture8* t : textures)
		t->Release();
	if (staticVB)
		staticVB->Release();
	if (staticIB)
		staticIB->Release();
	dev->Release();
	d3d->Release();
	return 0;
}

//-----------------------------------------------------------------------------
// Direct3D 11: the check library (reproduction of Direct3D 8)
//-----------------------------------------------------------------------------

/// Textures are created and filled like the engine does it: TextureResource with
/// lock / write / unlock per level, then partial locks (format translation inside).
int createTexturesD3D11(rhi::Device& device, const Scene& scene, std::vector<std::unique_ptr<render::TextureResource>>& textures)
{
	const render::TextureFormatSupport formatSupport = render::queryTextureFormatSupport(device);
	textures.clear();
	textures.resize(scene.textures.size());
	for (size_t i = 0; i < scene.textures.size(); ++i)
	{
		const TestTexture& t = scene.textures[i];
		render::TextureFormatSupport support = formatSupport;
		if (t.forceExpand)
			support = {};
		render::TextureCreateInfo info;
		info.format = t.format;
		info.width = t.width;
		info.height = t.height;
		info.mipLevels = uint32_t(1 + t.moreLevels.size());
		info.palette = t.palette.empty() ? nullptr : t.palette.data();
		info.debugName = "MaterialTestTexture";
		std::string error;
		textures[i] = render::TextureResource::create(device, info, support, &error);
		if (!textures[i])
			return fail("Textur", error);
		for (uint32_t level = 0; level < info.mipLevels; ++level)
		{
			const std::vector<uint8_t>& bytes = level == 0 ? t.data : t.moreLevels[level - 1];
			const render::LockedRect lr = textures[i]->lock(level);
			const uint32_t rowBytes = render::sourceRowPitch(t.format, textures[i]->width(level));
			for (uint32_t y = 0; y < render::sourceRowCount(t.format, textures[i]->height(level)); ++y)
				std::memcpy(static_cast<uint8_t*>(lr.bits) + size_t(y) * lr.pitch, &bytes[size_t(y) * rowBytes], rowBytes);
			textures[i]->unlock(level);
		}
		for (const TestTexture::Patch& patch : t.patches)
		{
			const rhi::Rect rect = { patch.rect.left, patch.rect.top, patch.rect.right, patch.rect.bottom };
			const render::LockedRect lr = textures[i]->lock(patch.level, &rect);
			if (!lr.bits)
				return fail("Teil-Lock (D3D11)");
			const uint32_t rowBytes = render::sourceRowPitch(t.format, uint32_t(rect.right - rect.left));
			for (uint32_t y = 0; y < render::sourceRowCount(t.format, uint32_t(rect.bottom - rect.top)); ++y)
				std::memcpy(static_cast<uint8_t*>(lr.bits) + size_t(y) * lr.pitch, &patch.bytes[size_t(y) * rowBytes], rowBytes);
			textures[i]->unlock(patch.level);
		}
	}
	return 0;
}

/// Copies the back buffer into `pixels` as BGRX (the layout writeBmp takes).
int readBackBufferD3D11(rhi::Device& device, std::vector<uint8_t>& pixels)
{
	rhi::Image image;
	if (!device.captureBackBuffer(image))
		return fail("Backbuffer lesen", device.lastError());
	pixels.resize(size_t(image.width) * image.height * 4);
	for (size_t i = 0; i < size_t(image.width) * image.height; ++i)
	{
		pixels[i * 4 + 0] = image.rgba[i * 4 + 2];
		pixels[i * 4 + 1] = image.rgba[i * 4 + 1];
		pixels[i * 4 + 2] = image.rgba[i * 4 + 0];
		pixels[i * 4 + 3] = 255;
	}
	return 0;
}

int renderD3D11(HWND hwnd, const Scene& scene, std::vector<uint8_t>& pixels)
{
	rhi::DeviceDesc dd;
	dd.windowHandle = hwnd;
	dd.width = Width;
	dd.height = Height;
	std::string error;
	std::unique_ptr<rhi::Device> device = rhi::createD3D11Device(dd, &error);
	if (!device)
		return fail("Geraet (D3D11)", error);

	render::MaterialShaders shaders;
	if (!render::createMaterialShaders(*device, shaders))
		return fail("Material-Shader", device->lastError());

	// Attributes a vertex format lacks are read from this buffer with stride 0.
	const render::VertexDefaults defaults;
	auto defaultsVB = device->createBuffer({ sizeof(defaults), rhi::BindFlags::VertexBuffer, rhi::ResourceUsage::Immutable, "VertexDefaults" }, &defaults);

	std::vector<std::unique_ptr<render::TextureResource>> textures;
	if (const int result = createTexturesD3D11(*device, scene, textures))
		return result;
	rhi::SamplerDesc sd;
	sd.filter = rhi::Filter::Linear;
	sd.mipFilter = scene.mipFilter == Scene::Mip::Linear ? rhi::MipFilter::Linear
		: scene.mipFilter == Scene::Mip::Point ? rhi::MipFilter::Point : rhi::MipFilter::None;
	auto sampler = device->createSampler(sd);

	rhi::TextureDesc dsd;
	dsd.width = Width;
	dsd.height = Height;
	dsd.format = rhi::Format::D24_UNorm_S8_UInt;
	dsd.bind = rhi::BindFlags::DepthStencil;
	auto depth = device->createTexture(dsd);

	// Vertices: either one static vertex + index buffer filled through range locks (like
	// VertexBufferClass::AppendLockClass), or a dynamic ring used like DynamicVBAccessClass:
	// DISCARD when it starts over, NOOVERWRITE for every following range. The ring is
	// kept small so the test wraps around many times.
	size_t maxBytes = 0, totalBytes = 0, totalVertices = 0;
	for (const DrawItem& item : scene.items)
	{
		render::VertexFormat f;
		render::decodeVertexFormat(item.format, f);
		maxBytes = std::max(maxBytes, item.raw.size());
		totalBytes += item.raw.size();
		totalVertices += item.raw.size() / f.stride;
	}
	std::string bufferError;
	std::unique_ptr<render::BufferResource> vb, ib;
	std::vector<uint32_t> firstVertex, firstIndex;
	if (scene.staticBuffers)
	{
		vb = render::BufferResource::create(*device, { render::BufferKind::Vertex, uint32_t(totalBytes), false, "StaticVB" }, &bufferError);
		ib = render::BufferResource::create(*device, { render::BufferKind::Index16, uint32_t(totalVertices * 2), false, "StaticIB" }, &bufferError);
		if (!vb || !ib)
			return fail("Puffer (D3D11)", bufferError);
		uint32_t vbOffset = 0, ibFirst = 0;
		for (const DrawItem& item : scene.items)
		{
			render::VertexFormat f;
			render::decodeVertexFormat(item.format, f);
			const uint32_t count = uint32_t(item.raw.size() / f.stride);
			std::memcpy(vb->lock(vbOffset, uint32_t(item.raw.size())), item.raw.data(), item.raw.size());
			vb->unlock();
			uint16_t* indices = static_cast<uint16_t*>(ib->lock(ibFirst * 2, count * 2));
			for (uint32_t k = 0; k < count; ++k)
				indices[k] = uint16_t(k);
			ib->unlock();
			firstVertex.push_back(vbOffset / f.stride);
			firstIndex.push_back(ibFirst);
			vbOffset += uint32_t(item.raw.size());
			ibFirst += count;
		}
	}
	else
	{
		vb = render::BufferResource::create(*device, { render::BufferKind::Vertex, uint32_t(std::max<size_t>(maxBytes, 4096) * 3 / 2), true, "RingVB" }, &bufferError);
		if (!vb)
			return fail("Puffer (D3D11)", bufferError);
	}
	uint32_t ringOffset = 0;
	uint32_t ringWraps = 0;
	auto transformCB = device->createBuffer({ sizeof(render::MaterialTransform), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "Transform" });
	auto materialCB = device->createBuffer({ sizeof(render::MaterialConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "Material" });
	auto lightingCB = device->createBuffer({ sizeof(render::LightingConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "Lighting" });
	auto texCoordCB = device->createBuffer({ sizeof(render::TexCoordConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "TexCoords" });
	if (!defaultsVB || !sampler || !depth || !transformCB || !materialCB || !lightingCB || !texCoordCB)
		return fail("Ressourcen", device->lastError());

	std::map<std::pair<uint32_t, uint32_t>, std::unique_ptr<rhi::Pipeline>> pipelines;
	auto pipelineFor = [&](uint32_t bits, const render::VertexFormat& format) -> const rhi::Pipeline* {
		auto it = pipelines.find({ bits, format.code });
		if (it != pipelines.end())
			return it->second.get();
		const render::MaterialPipelineState state = render::materialPipelineState(bits);
		const render::VertexInputLayout layout = render::vertexInputLayout(format);
		rhi::PipelineDesc pd;
		pd.vertexShader = shaders.vertexShader.get();
		pd.pixelShader = shaders.pixelShader.get();
		pd.vertexLayout = layout.elements;
		pd.blend = state.blend;
		pd.depthStencil = state.depthStencil;
		pd.raster = state.raster;
		pd.debugName = "Material";
		auto p = device->createPipeline(pd);
		const rhi::Pipeline* raw = p.get();
		pipelines.emplace(std::make_pair(bits, format.code), std::move(p));
		return raw;
	};

	// drawstates / shaders items: the raw D3D8 state through render::FixedFunctionRenderer
	render::FixedFunctionRenderer ffRenderer;
	if (!ffRenderer.init(*device, &error))
		return fail("FixedFunctionRenderer", error);
	std::map<const uint32_t*, std::unique_ptr<render::LegacyShaderObject>> legacyShaders;
	auto legacyShader = [&](const uint32_t* code, const uint32_t* declaration) -> render::LegacyShaderObject* {
		auto& slot = legacyShaders[code];
		if (!slot)
		{
			std::string shaderError;
			slot = ffRenderer.createShader({ code, render::legacyShaderLength(code) }, declaration, &shaderError);
			if (!slot)
				std::fprintf(stderr, "%s\n", shaderError.c_str());
		}
		return slot.get();
	};

	rhi::CommandContext& ctx = device->context();
	const float black[4] = { 0, 0, 0, 1 };
	ctx.setRenderTargets(nullptr, depth.get());
	ctx.clearColor(nullptr, black);
	ctx.clearDepthStencil(depth.get(), rhi::ClearFlags::DepthStencil, 1.0f, 0);
	ffRenderer.setViewport(ctx, 0, 0, float(Width), float(Height));

	float proj[4][4];
	orthoProjection(proj, scene.centered, scene.zRange);
	const float fogEnd = scene.centered ? scene.zRange * 0.4f : FogEnd;

	size_t itemIndex = 0;
	for (const DrawItem& item : scene.items)
	{
		render::VertexFormat format;
		render::decodeVertexFormat(item.format, format);
		const rhi::Texture* itemTextures[4] = {};
		const int textureIndex[4] = { item.texture0, item.texture1, item.texture2, item.texture3 };
		for (int stage = 0; stage < 4; ++stage)
			itemTextures[stage] = textureIndex[stage] >= 0 ? textures[textureIndex[stage]]->gpuTexture() : nullptr;

		if (item.ff)
		{
			render::FixedFunctionState ffState = *item.ff;
			for (int stage = 0; stage < 4; ++stage)
				ffState.textureBound[stage] = textureIndex[stage] >= 0;
			// What the D3D8 side sets once for the whole scene
			ffState.setRs(render::d3d8::RS_FOGSTART, std::bit_cast<uint32_t>(FogStart));
			ffState.setRs(render::d3d8::RS_FOGEND, std::bit_cast<uint32_t>(fogEnd));
			ffState.setRs(render::d3d8::RS_RANGEFOGENABLE, item.rangeFog);
			render::FixedFunctionDraw draw;
			draw.state = &ffState;
			std::memcpy(draw.world, item.world, sizeof(draw.world));
			std::memcpy(draw.view, scene.view, sizeof(draw.view));
			std::memcpy(draw.projection, proj, sizeof(draw.projection));
			draw.material = item.material;
			draw.lighting = item.lighting;
			draw.format = &format;
			draw.vertexShader = item.vertexShader ? legacyShader(item.vertexShader, item.declaration) : nullptr;
			draw.pixelShader = item.pixelShader ? legacyShader(item.pixelShader, nullptr) : nullptr;
			if ((item.vertexShader && !draw.vertexShader) || (item.pixelShader && !draw.pixelShader))
				return fail("Legacy-Shader");
			std::copy(std::begin(itemTextures), std::end(itemTextures), draw.textures);
			if (!ffRenderer.apply(ctx, draw))
				return fail("FixedFunctionRenderer", ffRenderer.lastError());
		}
		else
		{
			const rhi::Pipeline* pipeline = pipelineFor(item.bits, format);
			if (!pipeline)
				return fail("Pipeline", device->lastError());

			render::MaterialTransform transform;
			render::computeTransform(transform, item.world, scene.view, proj, FogStart, fogEnd);
			render::setViewport(transform, 0, 0, float(Width), float(Height), true);
			render::setVertexFormat(transform, format);
			transform.rangeFog = item.rangeFog;
			std::memcpy(ctx.map(transformCB.get(), rhi::MapMode::WriteDiscard), &transform, sizeof(transform));
			ctx.unmap(transformCB.get());

			render::LightingState lightingState = item.lighting;
			lightingState.vertexHasDiffuse = format.diffuseOffset >= 0;
			lightingState.vertexHasSpecular = format.specularOffset >= 0;
			const render::LightingConstants lighting = render::lightingConstants(item.material, lightingState, (item.bits & MASK_SECGRADIENT) != 0, scene.view);
			std::memcpy(ctx.map(lightingCB.get(), rhi::MapMode::WriteDiscard), &lighting, sizeof(lighting));
			ctx.unmap(lightingCB.get());

			render::MaterialGlobals globals;
			globals.fogEnabled = item.fog;
			globals.fogColor = FogColor;
			render::MaterialConstants constants = render::materialConstantsFromShaderBits(item.bits, globals, item.bump);
			if (constants.alphaFunc != 0)
				constants.alphaRef = float(item.alphaRef) / 255.0f;
			std::memcpy(ctx.map(materialCB.get(), rhi::MapMode::WriteDiscard), &constants, sizeof(constants));
			ctx.unmap(materialCB.get());

			const render::TexCoordConstants texCoords = render::texCoordConstants(item.coords[0], item.coords[1], format.pretransformed);
			std::memcpy(ctx.map(texCoordCB.get(), rhi::MapMode::WriteDiscard), &texCoords, sizeof(texCoords));
			ctx.unmap(texCoordCB.get());

			ctx.setVertexBuffer(render::VertexDefaultsSlot, defaultsVB.get(), 0, 0);
			ctx.setConstantBuffer(rhi::ShaderStage::Vertex, 0, transformCB.get());
			ctx.setConstantBuffer(rhi::ShaderStage::Vertex, 2, lightingCB.get());
			ctx.setConstantBuffer(rhi::ShaderStage::Pixel, 1, materialCB.get());
			ctx.setConstantBuffer(rhi::ShaderStage::Vertex, 3, texCoordCB.get());
			ctx.setConstantBuffer(rhi::ShaderStage::Pixel, 3, texCoordCB.get());
			for (uint32_t stage = 0; stage < 4; ++stage)
				ctx.setTexture(rhi::ShaderStage::Pixel, stage, itemTextures[stage]);
			ctx.setSampler(rhi::ShaderStage::Pixel, 0, sampler.get());
			ctx.setSampler(rhi::ShaderStage::Pixel, 1, sampler.get());
			ctx.setPipeline(pipeline);
		}
		const uint32_t vertexCount = uint32_t(item.raw.size() / format.stride);
		if (scene.staticBuffers)
		{
			ctx.setVertexBuffer(0, vb->gpuBuffer(), format.stride, 0);
			ctx.setIndexBuffer(ib->gpuBuffer(), ib->indexFormat(), 0);
			ctx.drawIndexed(vertexCount, firstIndex[itemIndex], int32_t(firstVertex[itemIndex]));
		}
		else
		{
			// Ring offsets are whole vertices of this format, as DynamicVBAccessClass keeps them.
			uint32_t offset = (ringOffset + format.stride - 1) / format.stride * format.stride;
			uint32_t flags = render::bufferLock::NoOverwrite;
			if (offset + item.raw.size() > vb->sizeBytes())
			{
				offset = 0;
				++ringWraps;
			}
			if (offset == 0)
				flags = render::bufferLock::Discard;
			std::memcpy(vb->lock(offset, uint32_t(item.raw.size()), flags), item.raw.data(), item.raw.size());
			vb->unlock();
			ringOffset = offset + uint32_t(item.raw.size());
			ctx.setVertexBuffer(0, vb->gpuBuffer(), format.stride, 0);
			ctx.draw(vertexCount, offset / format.stride);
		}
		++itemIndex;
	}
	if (ffRenderer.pipelineCount())
		std::printf("FixedFunctionRenderer: %zu Pipelines, %zu Sampler\n", ffRenderer.pipelineCount(), ffRenderer.samplerCount());
	if (!scene.staticBuffers)
		std::printf("Ringpuffer: %u Neuanfaenge\n", ringWraps);

	if (scene.staticBuffers) // the resource scene: also check what the picture cannot show
	{
		std::printf("Selbstpruefung Texturen/Render-Targets:\n");
		if (const int failures = checkResourcesD3D11(*device))
			return fail("Selbstpruefung", std::to_string(failures) + " Fehler");
	}

	if (const int result = readBackBufferD3D11(*device, pixels))
		return result;
	device->present();
	return 0;
}

//-----------------------------------------------------------------------------
// Direct3D 11: the material shader in W3D terms (Render/W3DMaterial.h)
//-----------------------------------------------------------------------------

/// Whether a draw can be described in W3D terms at all. Settings the engine never
/// makes have no counterpart in W3DMaterial (unreachable cases are not rebuilt):
/// spot lights, local viewer off, specular colour from the vertex, texture transforms
/// other than the mappers' COUNT2 and PROJECTED|COUNT3, pre-transformed vertices,
/// raw Direct3D 8 state or shaders.
bool w3dExpressible(const DrawItem& item)
{
	if (item.ff || item.pixelShader || item.vertexShader)
		return false;
	render::VertexFormat format;
	if (!render::decodeVertexFormat(item.format != 0 ? item.format : StandardFormat, format) || format.pretransformed)
		return false;
	if (!item.lighting.localViewer || item.material.specularSource != render::ColorSource::Material)
		return false;
	for (uint32_t i = 0; i < item.lighting.lightCount && i < 4; ++i)
		if (item.lighting.lights[i].type == render::LightType::Spot)
			return false;
	for (const render::TextureStageCoords& c : item.coords)
	{
		const uint32_t count = c.transform.count;
		if (count == 1 || count == 4 || (c.transform.projected && count != 3))
			return false;
	}
	return true;
}

/// For the comparison with W3DMaterial (both sides): only draws in W3D terms, and
/// fog by the distance to the camera as the engine sets it (D3DRS_RANGEFOGENABLE
/// is on wherever the card supports it, which every current card does).
void prepareW3DComparison(Scene& scene)
{
	std::vector<DrawItem> kept;
	for (DrawItem& item : scene.items)
		if (w3dExpressible(item))
		{
			item.rangeFog = true;
			kept.push_back(std::move(item));
		}
	scene.items = std::move(kept);
}

float channel(uint32_t argb, int shift)
{
	return ((argb >> shift) & 0xff) / 255.0f;
}

/// The W3D description of a test draw (what the engine's DX11 backend will fill
/// from ShaderClass, VertexMaterialClass, the light environment and the mappers).
/// Trilinear mixed in the shader on this device (render::mixLevelsInShader), as the game does.
bool MixLevelsInShader = true;
/// The alpha test in 8 bits or as float on this device (render::alphaTestIn8Bits), as the game does.
bool AlphaTestIn8Bits = true;

render::W3DMaterialDraw w3dDraw(const DrawItem& item, const render::VertexFormat& format, const Scene& scene, const float projection[4][4],
	float fogEnd)
{
	render::W3DMaterialDraw d;
	d.shaderBits = item.bits;
	d.alphaReference = item.alphaRef;
	std::memcpy(d.world, item.world, sizeof(d.world));
	std::memcpy(d.view, scene.view, sizeof(d.view));
	std::memcpy(d.projection, projection, sizeof(d.projection));
	d.normalizeNormals = item.lighting.normalizeNormals;
	d.vertexHasColor1 = format.diffuseOffset >= 0;
	d.vertexHasColor2 = format.specularOffset >= 0;

	const render::VertexMaterial& m = item.material;
	d.material.lighting = m.lighting;
	std::memcpy(d.material.ambient, m.ambient, sizeof(d.material.ambient));
	std::memcpy(d.material.diffuse, m.diffuse, sizeof(d.material.diffuse));
	d.material.opacity = m.diffuse[3];
	std::memcpy(d.material.specular, m.specular, sizeof(d.material.specular));
	std::memcpy(d.material.emissive, m.emissive, sizeof(d.material.emissive));
	d.material.shininess = m.power;
	d.material.ambientSource = render::MaterialColorSource(int32_t(m.ambientSource));
	d.material.diffuseSource = render::MaterialColorSource(int32_t(m.diffuseSource));
	d.material.emissiveSource = render::MaterialColorSource(int32_t(m.emissiveSource));

	const render::LightingState& s = item.lighting;
	d.lights.sceneAmbient[0] = channel(s.globalAmbient, 16);
	d.lights.sceneAmbient[1] = channel(s.globalAmbient, 8);
	d.lights.sceneAmbient[2] = channel(s.globalAmbient, 0);
	d.lights.count = std::min(s.lightCount, render::MaxMaterialLights);
	for (uint32_t i = 0; i < d.lights.count; ++i)
	{
		const render::Light& l = s.lights[i];
		render::RenderLight& o = d.lights.lights[i];
		o.kind = l.type == render::LightType::Point ? render::RenderLightKind::Point : render::RenderLightKind::Directional;
		std::memcpy(o.diffuse, l.diffuse, sizeof(o.diffuse));
		std::memcpy(o.specular, l.specular, sizeof(o.specular));
		std::memcpy(o.ambient, l.ambient, sizeof(o.ambient));
		std::memcpy(o.position, l.position, sizeof(o.position));
		std::memcpy(o.direction, l.direction, sizeof(o.direction));
		o.range = l.range;
		o.attenuation[0] = l.attenuation0;
		o.attenuation[1] = l.attenuation1;
		o.attenuation[2] = l.attenuation2;
	}

	for (int stage = 0; stage < 2; ++stage)
	{
		const render::TextureStageCoords& c = item.coords[stage];
		render::TextureMapping& t = d.mapping[stage];
		t.input = render::MappingInput(int32_t(c.source));
		t.uvSet = c.uvIndex;
		t.projected = c.transform.projected;
		t.transformed = c.transform.count != 0;
		if (t.transformed)
			std::memcpy(t.matrix, c.matrix, sizeof(t.matrix));
	}
	d.hasTexture[0] = item.texture0 >= 0;
	d.hasTexture[1] = item.texture1 >= 0;
	// MIPFILTER of the scene's stages: LINEAR is mixed in the shader
	d.trilinear[0] = d.trilinear[1] = MixLevelsInShader && scene.mipFilter == Scene::Mip::Linear;
	d.alphaTest8Bits = AlphaTestIn8Bits;

	d.sceneFog = item.fog;
	d.fogColor = FogColor;
	d.fogStart = FogStart;
	d.fogEnd = fogEnd;

	std::memcpy(d.bumpMatrix, item.bump.matrix, sizeof(d.bumpMatrix));
	d.bumpLuminance[0] = item.bump.luminanceScale;
	d.bumpLuminance[1] = item.bump.luminanceOffset;
	return d;
}

int renderW3D(HWND hwnd, const Scene& scene, std::vector<uint8_t>& pixels)
{
	rhi::DeviceDesc dd;
	dd.windowHandle = hwnd;
	dd.width = Width;
	dd.height = Height;
	std::string error;
	std::unique_ptr<rhi::Device> device = rhi::createD3D11Device(dd, &error);
	if (!device)
		return fail("Geraet (D3D11)", error);
	MixLevelsInShader = render::mixLevelsInShader(device->adapter());
	AlphaTestIn8Bits = render::alphaTestIn8Bits(device->adapter());

	render::W3DMaterialShaders shaders;
	if (!render::createW3DMaterialShaders(*device, shaders))
		return fail("W3DMaterial-Shader", device->lastError());

	const render::VertexDefaults defaults;
	auto defaultsVB = device->createBuffer({ sizeof(defaults), rhi::BindFlags::VertexBuffer, rhi::ResourceUsage::Immutable, "VertexDefaults" }, &defaults);
	std::vector<std::unique_ptr<render::TextureResource>> textures;
	if (const int result = createTexturesD3D11(*device, scene, textures))
		return result;
	rhi::SamplerDesc sd;
	sd.filter = rhi::Filter::Linear;
	sd.mipFilter = scene.mipFilter == Scene::Mip::Linear ? rhi::MipFilter::Linear
		: scene.mipFilter == Scene::Mip::Point ? rhi::MipFilter::Point : rhi::MipFilter::None;
	auto sampler = device->createSampler(sd);
	rhi::TextureDesc dsd;
	dsd.width = Width;
	dsd.height = Height;
	dsd.format = rhi::Format::D24_UNorm_S8_UInt;
	dsd.bind = rhi::BindFlags::DepthStencil;
	auto depth = device->createTexture(dsd);
	auto vertexCB = device->createBuffer({ sizeof(render::W3DVertexConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "W3DVertex" });
	auto pixelCB = device->createBuffer({ sizeof(render::W3DPixelConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "W3DPixel" });
	if (!defaultsVB || !sampler || !depth || !vertexCB || !pixelCB)
		return fail("Ressourcen", device->lastError());

	std::map<std::pair<uint32_t, uint32_t>, std::unique_ptr<rhi::Pipeline>> pipelines;
	auto pipelineFor = [&](uint32_t bits, const render::VertexFormat& format) -> const rhi::Pipeline* {
		auto it = pipelines.find({ bits, format.code });
		if (it != pipelines.end())
			return it->second.get();
		const render::MaterialPipelineState state = render::materialPipelineState(bits);
		const render::VertexInputLayout layout = render::vertexInputLayout(format);
		rhi::PipelineDesc pd;
		pd.vertexShader = shaders.vertexShader.get();
		pd.pixelShader = shaders.pixelShaderFor(bits);
		pd.vertexLayout = layout.elements;
		pd.blend = state.blend;
		pd.depthStencil = state.depthStencil;
		pd.raster = state.raster;
		pd.debugName = "W3DMaterial";
		auto p = device->createPipeline(pd);
		const rhi::Pipeline* raw = p.get();
		pipelines.emplace(std::make_pair(bits, format.code), std::move(p));
		return raw;
	};

	rhi::CommandContext& ctx = device->context();
	const float black[4] = { 0, 0, 0, 1 };
	ctx.setRenderTargets(nullptr, depth.get());
	ctx.clearColor(nullptr, black);
	ctx.clearDepthStencil(depth.get(), rhi::ClearFlags::DepthStencil, 1.0f, 0);
	// Pixel centres as in the original (on whole coordinates): the whole image moves by
	// half a pixel, at this one place (Entscheidungen in the vault).
	rhi::Viewport viewport;
	viewport.x = 0.5f;
	viewport.y = 0.5f;
	viewport.width = float(Width);
	viewport.height = float(Height);
	ctx.setViewport(viewport);

	float proj[4][4];
	orthoProjection(proj, scene.centered, scene.zRange);
	const float fogEnd = scene.centered ? scene.zRange * 0.4f : FogEnd;

	for (const DrawItem& item : scene.items)
	{
		render::VertexFormat format;
		render::decodeVertexFormat(item.format, format);
		const rhi::Pipeline* pipeline = pipelineFor(item.bits, format);
		if (!pipeline)
			return fail("Pipeline", device->lastError());

		render::W3DVertexConstants vc;
		render::W3DPixelConstants pc;
		render::w3dMaterialConstants(w3dDraw(item, format, scene, proj, fogEnd), vc, pc);
		std::memcpy(ctx.map(vertexCB.get(), rhi::MapMode::WriteDiscard), &vc, sizeof(vc));
		ctx.unmap(vertexCB.get());
		std::memcpy(ctx.map(pixelCB.get(), rhi::MapMode::WriteDiscard), &pc, sizeof(pc));
		ctx.unmap(pixelCB.get());

		auto vb = device->createBuffer({ uint32_t(item.raw.size()), rhi::BindFlags::VertexBuffer, rhi::ResourceUsage::Immutable, "Vertices" }, item.raw.data());
		if (!vb)
			return fail("Vertexpuffer", device->lastError());
		ctx.setVertexBuffer(0, vb.get(), format.stride, 0);
		ctx.setVertexBuffer(render::VertexDefaultsSlot, defaultsVB.get(), 0, 0);
		ctx.setConstantBuffer(rhi::ShaderStage::Vertex, render::w3dslot::VertexConstants, vertexCB.get());
		ctx.setConstantBuffer(rhi::ShaderStage::Pixel, render::w3dslot::PixelConstants, pixelCB.get());
		ctx.setTexture(rhi::ShaderStage::Pixel, render::w3dslot::Texture0, item.texture0 >= 0 ? textures[item.texture0]->gpuTexture() : nullptr);
		ctx.setTexture(rhi::ShaderStage::Pixel, render::w3dslot::Texture1, item.texture1 >= 0 ? textures[item.texture1]->gpuTexture() : nullptr);
		ctx.setSampler(rhi::ShaderStage::Pixel, render::w3dslot::Texture0, sampler.get());
		ctx.setSampler(rhi::ShaderStage::Pixel, render::w3dslot::Texture1, sampler.get());
		ctx.setPipeline(pipeline);
		ctx.draw(uint32_t(item.raw.size() / format.stride), 0);
	}
	std::printf("W3DMaterial: %zu Pipelines\n", pipelines.size());

	if (const int result = readBackBufferD3D11(*device, pixels))
		return result;
	device->present();
	return 0;
}

} // namespace

struct NamedShader
{
	const char* name;
	const uint32_t* code;
	const uint32_t* declaration;
};

const NamedShader AllShaders[] = {
	{ "terrain.pso", gameshaders::terrain_pso, nullptr }, { "terrainnoise.pso", gameshaders::terrainnoise_pso, nullptr },
	{ "terrainnoise2.pso", gameshaders::terrainnoise2_pso, nullptr }, { "roadnoise2.pso", gameshaders::roadnoise2_pso, nullptr },
	{ "fterrain.pso", gameshaders::fterrain_pso, nullptr }, { "fterrain0.pso", gameshaders::fterrain0_pso, nullptr },
	{ "fterrainnoise.pso", gameshaders::fterrainnoise_pso, nullptr }, { "fterrainnoise2.pso", gameshaders::fterrainnoise2_pso, nullptr },
	{ "monochrome.pso", gameshaders::monochrome_pso, nullptr }, { "invmonochrome.pso", gameshaders::invmonochrome_pso, nullptr },
	{ "motionblur.pso", gameshaders::motionblur_pso, nullptr }, { "Trees.pso", gameshaders::Trees_pso, nullptr },
	{ "Trees.vso", gameshaders::Trees_vso, TreesDeclaration }, { "MotionBlur.vso", gameshaders::MotionBlur_vso, MotionBlurDeclaration },
	{ "range.pso", gameshaders::range_pso, nullptr }, { "range4.pso", gameshaders::range4_pso, nullptr },
	{ "modifiers.pso", gameshaders::modifiers_pso, nullptr }, { "cnd.pso", gameshaders::cnd_pso, nullptr },
	{ "coissue.pso", gameshaders::coissue_pso, nullptr }, { "texcoord.pso", gameshaders::texcoord_pso, nullptr },
	{ "WaterRiver", gameshaders::WaterRiver_pso, nullptr }, { "WaterTrapezoid", gameshaders::WaterTrapezoid_pso, nullptr },
};

/// --translate-shaders [name]: translates and compiles every shader, prints the HLSL of `name`.
int translateShaders(const char* show)
{
	int failures = 0;
	for (const NamedShader& s : AllShaders)
	{
		render::LegacyShader shader;
		std::string error;
		const size_t length = render::legacyShaderLength(s.code);
		std::vector<uint8_t> bytecode;
		bool ok = render::translateLegacyShader({ s.code, length }, s.declaration, false, shader, &error)
			&& render::compileHlsl(shader.hlsl, "main", shader.profile, s.name, bytecode, &error);
		std::printf("%-20s %s %s\n", s.name, ok ? "OK" : "FEHLER", error.c_str());
		failures += !ok;
		if (show && !std::strcmp(show, s.name))
			std::printf("%s\n", shader.hlsl.c_str());
	}
	return failures;
}

int main(int argc, char** argv)
{
	for (int i = 1; i < argc; ++i)
		if (!std::strcmp(argv[i], "--translate-shaders"))
			return translateShaders(i + 1 < argc ? argv[i + 1] : nullptr);
	std::string api = "d3d11";
	std::string sceneName = "material";
	const char* screenshot = nullptr;
	bool list = false;
	bool w3dComparison = false;
	for (int i = 1; i < argc; ++i)
	{
		if (!std::strcmp(argv[i], "--api") && i + 1 < argc) api = argv[++i];
		else if (!std::strcmp(argv[i], "--scene") && i + 1 < argc) sceneName = argv[++i];
		else if (!std::strcmp(argv[i], "--screenshot") && i + 1 < argc) screenshot = argv[++i];
		else if (!std::strcmp(argv[i], "--list")) list = true;
		else if (!std::strcmp(argv[i], "--w3d")) w3dComparison = true;
	}
	if (api == "w3d")
		w3dComparison = true;

	Scene scene;
	if (sceneName == "material")
		scene = buildMaterialScene(list);
	else if (sceneName == "lighting")
		scene = buildLightingScene(list);
	else if (sceneName == "texcoord")
		scene = buildTexCoordScene(list);
	else if (sceneName == "w3d")
		scene = buildW3DScene(list);
	else if (sceneName == "vertexformat")
		scene = buildVertexFormatScene(list);
	else if (sceneName == "textureformat")
		scene = buildTextureFormatScene(list);
	else if (sceneName == "resources")
		scene = buildResourceScene(list);
	else if (sceneName == "mipfilter")
		scene = buildMipFilterScene(list);
	else if (sceneName == "mipaniso")
		scene = buildMipAnisoScene(list, Scene::Mip::Linear);
	else if (sceneName == "mipround")
		scene = buildMipRoundScene(list);
	else if (sceneName == "mippoint")
		scene = buildMipAnisoScene(list, Scene::Mip::Point);
	else if (sceneName == "nanuv" || sceneName == "nanuvpoint" || sceneName == "nanuvlinear")
	{
		scene = buildNanUvScene(list);
		scene.mipFilter = sceneName == "nanuv" ? Scene::Mip::None : sceneName == "nanuvpoint" ? Scene::Mip::Point : Scene::Mip::Linear;
	}
	else if (sceneName == "mipaniso2" || sceneName == "mippoint2")
	{
		scene = buildMipAnisoScene(list, sceneName == "mipaniso2" ? Scene::Mip::Linear : Scene::Mip::Point);
		scene.maxAnisotropy = 2;
	}
	else if (sceneName == "sixteenbit")
		scene = buildSixteenBitScene(list);
	else if (sceneName == "drawstates")
		scene = buildDrawStateScene(list);
	else if (sceneName == "zbias")
		scene = buildZBiasScene(list);
	else if (sceneName == "shaders")
		scene = buildShaderScene(list);
	else
		return fail("unbekannte Szene", sceneName);
	if (list)
		return 0;
	packScene(scene.items);
	if (w3dComparison)
	{
		const size_t before = scene.items.size();
		prepareW3DComparison(scene);
		std::printf("W3D-Vergleich: %zu von %zu Zeichenaufrufen in W3D-Begriffen\n", scene.items.size(), before);
	}

	WNDCLASSA wc = {};
	wc.lpfnWndProc = windowProc;
	wc.hInstance = GetModuleHandleA(nullptr);
	wc.lpszClassName = "MaterialTest";
	RegisterClassA(&wc);
	RECT rect = { 0, 0, LONG(Width), LONG(Height) };
	AdjustWindowRect(&rect, WS_OVERLAPPEDWINDOW, FALSE);
	const std::string title = "Material Test (" + api + ", " + sceneName + ")";
	HWND hwnd = CreateWindowA("MaterialTest", title.c_str(), WS_OVERLAPPEDWINDOW | WS_VISIBLE, CW_USEDEFAULT, CW_USEDEFAULT,
		rect.right - rect.left, rect.bottom - rect.top, nullptr, nullptr, wc.hInstance, nullptr);
	if (!hwnd)
		return fail("CreateWindow");

	std::vector<uint8_t> pixels;
	int result;
	if (api == "d3d8")
		result = renderD3D8(hwnd, scene, pixels);
	else if (api == "d3d11")
		result = renderD3D11(hwnd, scene, pixels);
	else if (api == "w3d")
		result = renderW3D(hwnd, scene, pixels);
	else
		return fail("unbekannte API", api);
	if (result != 0)
		return result;

	if (screenshot)
	{
		if (!writeBmp(screenshot, Width, Height, pixels))
			return fail("Screenshot", screenshot);
		std::printf("Screenshot: %s\n", screenshot);
	}
	std::printf("OK: %zu Zeichenaufrufe (%s, %s)\n", scene.items.size(), api.c_str(), sceneName.c_str());
	DestroyWindow(hwnd);
	return 0;
}
