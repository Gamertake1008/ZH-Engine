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
// Proves that the Direct3D 11 material system (Render/ShaderBits + Material.hlsl)
// produces the same picture as the original Direct3D 8 fixed-function renderer.
//
// The same grid of test tiles - one W3D material setting per tile - is drawn
//  --api d3d8   with real Direct3D 8 and the texture stage logic of the original
//               ShaderClass::Apply() (copied below), and
//  --api d3d11  with the new renderer.
// Both write a screenshot; imagediff compares them.
//
// Usage: materialtest --api d3d8|d3d11 --screenshot file.bmp [--list]

#include "Render/ShaderBits.h"

#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <d3d8.h>

#include <algorithm>
#include <bit>
#include <cstddef>
#include <cstdio>
#include <cstring>
#include <map>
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
	Vertex tl = { { x0, y0, zLeft }, 0xFFFFFFFF, 0x00000000, { 0, 0 }, { 0, 0 } };
	Vertex tr = { { x1, y0, zRight }, 0xC8FF4040, 0x00502800, { 1, 0 }, { 2, 0 } };
	Vertex bl = { { x0, y1, zLeft }, 0x8040FF40, 0x00003C5A, { 0, 1 }, { 0, 2 } };
	Vertex br = { { x1, y1, zRight }, 0x284040FF, 0x005A5A5A, { 1, 1 }, { 2, 2 } };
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
	uint32_t bits;
	bool fog;
	Vertex vertices[6];
	int texture0, texture1; // index into the three test textures, -1 = none
};

std::vector<DrawItem> buildScene(bool list)
{
	std::vector<DrawItem> items;
	DrawItem bg = { BackgroundBits, false, {}, 2, -1 };
	makeQuad(bg.vertices, 0, 0, float(Width), float(Height), 90.0f, 90.0f, false, true);
	items.push_back(bg);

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
			DrawItem block = { BlockBits, false, {}, -1, -1 };
			makeBlock(block.vertices, x0 - 3.0f, y0 + (y1 - y0) * 0.33f, x1 + 3.0f, y0 + (y1 - y0) * 0.66f);
			items.push_back(block);
		}
		DrawItem item = { tiles[i].bits, tiles[i].fog, {}, 0, 1 };
		makeQuad(item.vertices, x0, y0, x1, y1, 10.0f, 80.0f, tiles[i].reversed, false);
		items.push_back(item);
	}
	return items;
}

/// Orthographic projection from pixel coordinates; row-vector convention.
/// pixelOffset: Direct3D 8/9 put pixel centres on integer coordinates, Direct3D 10+
/// on half-integers. Shifting by half a pixel makes both rasterise identically.
void orthoProjection(float m[4][4], float pixelOffset)
{
	std::memset(m, 0, sizeof(float) * 16);
	m[0][0] = 2.0f / Width;
	m[1][1] = -2.0f / Height;
	m[2][2] = 1.0f / 100.0f;
	m[3][0] = -1.0f - 2.0f * pixelOffset / Width;
	m[3][1] = 1.0f + 2.0f * pixelOffset / Height;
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
// Direct3D 8 reference: the texture stage logic of ShaderClass::Apply()
// (WW3D2/shader.cpp), copied as it is for hardware that supports every texture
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

int renderD3D8(HWND hwnd, const std::vector<DrawItem>& items, std::vector<uint8_t>& pixels)
{
	IDirect3D8* d3d = Direct3DCreate8(D3D_SDK_VERSION);
	if (!d3d)
		return fail("Direct3DCreate8");
	D3DPRESENT_PARAMETERS pp = {};
	pp.BackBufferWidth = Width;
	pp.BackBufferHeight = Height;
	pp.BackBufferFormat = D3DFMT_X8R8G8B8;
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

	IDirect3DTexture8* textures[3] = {};
	for (int i = 0; i < 3; ++i)
	{
		if (FAILED(dev->CreateTexture(TexSize, TexSize, 1, 0, D3DFMT_A8R8G8B8, D3DPOOL_MANAGED, &textures[i])))
			return fail("CreateTexture (D3D8)");
		const std::vector<uint8_t> data = makeTexture(i);
		D3DLOCKED_RECT lr;
		textures[i]->LockRect(0, &lr, nullptr, 0);
		for (uint32_t y = 0; y < TexSize; ++y)
			std::memcpy(static_cast<uint8_t*>(lr.pBits) + y * lr.Pitch, &data[y * TexSize * 4], TexSize * 4);
		textures[i]->UnlockRect(0);
	}

	D3DMATRIX identity = {};
	identity._11 = identity._22 = identity._33 = identity._44 = 1.0f;
	D3DMATRIX proj;
	orthoProjection(reinterpret_cast<float(*)[4]>(&proj), 0.5f);
	dev->SetTransform(D3DTS_WORLD, &identity);
	dev->SetTransform(D3DTS_VIEW, &identity);
	dev->SetTransform(D3DTS_PROJECTION, &proj);
	dev->SetRenderState(D3DRS_LIGHTING, FALSE);
	dev->SetRenderState(D3DRS_ZENABLE, D3DZB_TRUE);
	dev->SetRenderState(D3DRS_DITHERENABLE, FALSE);
	dev->SetRenderState(D3DRS_FOGTABLEMODE, D3DFOG_NONE);
	dev->SetRenderState(D3DRS_FOGVERTEXMODE, D3DFOG_LINEAR);
	dev->SetRenderState(D3DRS_RANGEFOGENABLE, FALSE);
	dev->SetRenderState(D3DRS_FOGSTART, std::bit_cast<DWORD>(FogStart));
	dev->SetRenderState(D3DRS_FOGEND, std::bit_cast<DWORD>(FogEnd));
	for (DWORD stage = 0; stage < 2; ++stage)
	{
		dev->SetTextureStageState(stage, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
		dev->SetTextureStageState(stage, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);
		dev->SetTextureStageState(stage, D3DTSS_MIPFILTER, D3DTEXF_NONE);
		dev->SetTextureStageState(stage, D3DTSS_ADDRESSU, D3DTADDRESS_WRAP);
		dev->SetTextureStageState(stage, D3DTSS_ADDRESSV, D3DTADDRESS_WRAP);
		dev->SetTextureStageState(stage, D3DTSS_TEXCOORDINDEX, stage);
	}
	dev->SetTextureStageState(2, D3DTSS_COLOROP, D3DTOP_DISABLE);
	dev->SetTextureStageState(2, D3DTSS_ALPHAOP, D3DTOP_DISABLE);
	dev->SetVertexShader(D3DFVF_XYZ | D3DFVF_DIFFUSE | D3DFVF_SPECULAR | D3DFVF_TEX2);

	dev->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, 0xFF000000, 1.0f, 0);
	dev->BeginScene();
	for (const DrawItem& item : items)
	{
		applyShaderClassD3D8(dev, item.bits, item.fog, FogColor);
		dev->SetTexture(0, item.texture0 >= 0 ? textures[item.texture0] : nullptr);
		dev->SetTexture(1, item.texture1 >= 0 ? textures[item.texture1] : nullptr);
		dev->DrawPrimitiveUP(D3DPT_TRIANGLELIST, 2, item.vertices, sizeof(Vertex));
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

	for (IDirect3DTexture8* t : textures)
		t->Release();
	dev->Release();
	d3d->Release();
	return 0;
}

//-----------------------------------------------------------------------------
// Direct3D 11: the new material system
//-----------------------------------------------------------------------------

int renderD3D11(HWND hwnd, const std::vector<DrawItem>& items, std::vector<uint8_t>& pixels)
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

	const rhi::VertexElement layout[] = {
		{ "POSITION", 0, rhi::Format::R32G32B32_Float, 0, offsetof(Vertex, position) },
		{ "COLOR", 0, rhi::Format::B8G8R8A8_UNorm_Vertex, 0, offsetof(Vertex, diffuse) },
		{ "COLOR", 1, rhi::Format::B8G8R8A8_UNorm_Vertex, 0, offsetof(Vertex, specular) },
		{ "TEXCOORD", 0, rhi::Format::R32G32_Float, 0, offsetof(Vertex, uv0) },
		{ "TEXCOORD", 1, rhi::Format::R32G32_Float, 0, offsetof(Vertex, uv1) },
	};

	std::unique_ptr<rhi::Texture> textures[3];
	for (int i = 0; i < 3; ++i)
	{
		const std::vector<uint8_t> data = makeTexture(i);
		rhi::TextureDesc td;
		td.width = td.height = TexSize;
		td.format = rhi::Format::B8G8R8A8_UNorm;
		td.usage = rhi::ResourceUsage::Immutable;
		td.debugName = "MaterialTestTexture";
		const rhi::SubresourceData init = { data.data(), TexSize * 4 };
		textures[i] = device->createTexture(td, { &init, 1 });
		if (!textures[i])
			return fail("Textur", device->lastError());
	}
	rhi::SamplerDesc sd;
	sd.filter = rhi::Filter::Linear;
	sd.mipFilter = rhi::MipFilter::None;
	auto sampler = device->createSampler(sd);

	rhi::TextureDesc dsd;
	dsd.width = Width;
	dsd.height = Height;
	dsd.format = rhi::Format::D24_UNorm_S8_UInt;
	dsd.bind = rhi::BindFlags::DepthStencil;
	auto depth = device->createTexture(dsd);

	auto vb = device->createBuffer({ sizeof(Vertex) * 6, rhi::BindFlags::VertexBuffer, rhi::ResourceUsage::Dynamic, "TileVB" });
	auto transformCB = device->createBuffer({ sizeof(render::MaterialTransform), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "Transform" });
	auto materialCB = device->createBuffer({ sizeof(render::MaterialConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "Material" });
	if (!sampler || !depth || !vb || !transformCB || !materialCB)
		return fail("Ressourcen", device->lastError());

	std::map<uint32_t, std::unique_ptr<rhi::Pipeline>> pipelines;
	auto pipelineFor = [&](uint32_t bits) -> const rhi::Pipeline* {
		auto it = pipelines.find(bits);
		if (it != pipelines.end())
			return it->second.get();
		const render::MaterialPipelineState state = render::pipelineStateFromShaderBits(bits);
		rhi::PipelineDesc pd;
		pd.vertexShader = shaders.vertexShader.get();
		pd.pixelShader = shaders.pixelShader.get();
		pd.vertexLayout = layout;
		pd.blend = state.blend;
		pd.depthStencil = state.depthStencil;
		pd.raster = state.raster;
		pd.debugName = "Material";
		auto p = device->createPipeline(pd);
		const rhi::Pipeline* raw = p.get();
		pipelines.emplace(bits, std::move(p));
		return raw;
	};

	rhi::CommandContext& ctx = device->context();
	const float black[4] = { 0, 0, 0, 1 };
	ctx.setRenderTargets(nullptr, depth.get());
	ctx.clearColor(nullptr, black);
	ctx.clearDepthStencil(depth.get(), rhi::ClearFlags::DepthStencil, 1.0f, 0);
	ctx.setViewport({ 0, 0, float(Width), float(Height), 0, 1 });

	auto* transform = static_cast<render::MaterialTransform*>(ctx.map(transformCB.get(), rhi::MapMode::WriteDiscard));
	std::memset(transform, 0, sizeof(*transform));
	transform->worldView[0][0] = transform->worldView[1][1] = transform->worldView[2][2] = transform->worldView[3][3] = 1.0f;
	orthoProjection(transform->projection, 0.0f);
	transform->fogStart = FogStart;
	transform->fogEnd = FogEnd;
	ctx.unmap(transformCB.get());

	ctx.setVertexBuffer(0, vb.get(), sizeof(Vertex), 0);
	ctx.setConstantBuffer(rhi::ShaderStage::Vertex, 0, transformCB.get());
	ctx.setConstantBuffer(rhi::ShaderStage::Pixel, 1, materialCB.get());
	ctx.setSampler(rhi::ShaderStage::Pixel, 0, sampler.get());
	ctx.setSampler(rhi::ShaderStage::Pixel, 1, sampler.get());

	for (const DrawItem& item : items)
	{
		const rhi::Pipeline* pipeline = pipelineFor(item.bits);
		if (!pipeline)
			return fail("Pipeline", device->lastError());
		render::MaterialGlobals globals;
		globals.fogEnabled = item.fog;
		globals.fogColor = FogColor;
		const render::MaterialConstants constants = render::materialConstantsFromShaderBits(item.bits, globals);
		std::memcpy(ctx.map(materialCB.get(), rhi::MapMode::WriteDiscard), &constants, sizeof(constants));
		ctx.unmap(materialCB.get());
		std::memcpy(ctx.map(vb.get(), rhi::MapMode::WriteDiscard), item.vertices, sizeof(item.vertices));
		ctx.unmap(vb.get());
		ctx.setTexture(rhi::ShaderStage::Pixel, 0, item.texture0 >= 0 ? textures[item.texture0].get() : nullptr);
		ctx.setTexture(rhi::ShaderStage::Pixel, 1, item.texture1 >= 0 ? textures[item.texture1].get() : nullptr);
		ctx.setPipeline(pipeline);
		ctx.draw(6, 0);
	}

	rhi::Image image;
	if (!device->captureBackBuffer(image))
		return fail("Backbuffer lesen", device->lastError());
	pixels.resize(size_t(image.width) * image.height * 4);
	for (size_t i = 0; i < size_t(image.width) * image.height; ++i)
	{
		pixels[i * 4 + 0] = image.rgba[i * 4 + 2];
		pixels[i * 4 + 1] = image.rgba[i * 4 + 1];
		pixels[i * 4 + 2] = image.rgba[i * 4 + 0];
		pixels[i * 4 + 3] = 255;
	}
	device->present();
	return 0;
}

} // namespace

int main(int argc, char** argv)
{
	std::string api = "d3d11";
	const char* screenshot = nullptr;
	bool list = false;
	for (int i = 1; i < argc; ++i)
	{
		if (!std::strcmp(argv[i], "--api") && i + 1 < argc) api = argv[++i];
		else if (!std::strcmp(argv[i], "--screenshot") && i + 1 < argc) screenshot = argv[++i];
		else if (!std::strcmp(argv[i], "--list")) list = true;
	}

	const std::vector<DrawItem> items = buildScene(list);
	if (list)
		return 0;

	WNDCLASSA wc = {};
	wc.lpfnWndProc = windowProc;
	wc.hInstance = GetModuleHandleA(nullptr);
	wc.lpszClassName = "MaterialTest";
	RegisterClassA(&wc);
	RECT rect = { 0, 0, LONG(Width), LONG(Height) };
	AdjustWindowRect(&rect, WS_OVERLAPPEDWINDOW, FALSE);
	const std::string title = "Material Test (" + api + ")";
	HWND hwnd = CreateWindowA("MaterialTest", title.c_str(), WS_OVERLAPPEDWINDOW | WS_VISIBLE, CW_USEDEFAULT, CW_USEDEFAULT,
		rect.right - rect.left, rect.bottom - rect.top, nullptr, nullptr, wc.hInstance, nullptr);
	if (!hwnd)
		return fail("CreateWindow");

	std::vector<uint8_t> pixels;
	int result;
	if (api == "d3d8")
		result = renderD3D8(hwnd, items, pixels);
	else if (api == "d3d11")
		result = renderD3D11(hwnd, items, pixels);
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
	std::printf("OK: %zu Zeichenaufrufe (%s)\n", items.size(), api.c_str());
	DestroyWindow(hwnd);
	return 0;
}
