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

// SurfaceOpsTest.cpp
// Runs every D3DX 8 image operation the engine uses on random images with real D3DX 8
// and with Render/SurfaceOps and compares the results byte for byte.
//
//   surfaceopstest            all cases, exit code 1 if any differs
//   surfaceopstest -v         also print the first differing texels of each case
//   surfaceopstest -f NAME    only cases whose name contains NAME
//
// ResourceCases.cpp adds the resource layer (Render/DeviceResources) on Direct3D 11,
// Layer8Cases.cpp the Direct3D 8 interfaces of D3D8on11.

#include "Render/SurfaceOps.h"
#include "Render/TextureFormat.h"

#include <windows.h>
#include <d3d8.h>
#include <d3dx8.h>

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>

using namespace render;

void runResourceCases(IDirect3DDevice8* dev, HWND hwnd, const char* filter, int& cases, int& failed);
void runLayer8Cases(IDirect3DDevice8* dev, HWND hwnd, const char* filter, int& cases, int& failed);
void runDeviceCases(const char* filter, int& cases, int& failed);

namespace
{

bool g_verbose = false;
const char* g_filter = nullptr;
std::mt19937 g_random(12345);
int g_cases = 0, g_failed = 0, g_open = 0;
uint32_t g_probeFormat = 0; // -probe <1|5> <channel 0=r 1=g 2=b>
int g_probeChannel = 0;
uint32_t g_probeFilterFormat = 0; // -probefilter <D3DFORMAT> <dir>
const char* g_probeDir = nullptr;

struct FormatName
{
	uint32_t code;
	const char* name;
};

const char* formatName(uint32_t code)
{
	const TextureFormatInfo* info = textureFormatInfo(code);
	return info ? info->name : "?";
}

/// A system memory image as Render sees it, with its bytes.
struct Buffer
{
	uint32_t format = 0, width = 0, height = 0, pitch = 0, rows = 0;
	std::vector<uint8_t> bytes;
	SurfaceView view() { return { format, bytes.data(), pitch, width, height }; }
};

Buffer makeBuffer(uint32_t format, uint32_t width, uint32_t height)
{
	Buffer b;
	b.format = format;
	b.width = width;
	b.height = height;
	b.pitch = sourceRowPitch(format, width);
	b.rows = sourceRowCount(format, height);
	b.bytes.resize(size_t(b.pitch) * b.rows);
	return b;
}

void randomFill(Buffer& b)
{
	for (uint8_t& v : b.bytes)
		v = uint8_t(g_random());
}

/// Copies between a locked D3D8 rectangle and a Buffer.
void toD3D(const Buffer& b, const D3DLOCKED_RECT& lr)
{
	for (uint32_t y = 0; y < b.rows; ++y)
		std::memcpy(static_cast<uint8_t*>(lr.pBits) + size_t(y) * lr.Pitch, b.bytes.data() + size_t(y) * b.pitch, b.pitch);
}

void fromD3D(Buffer& b, const D3DLOCKED_RECT& lr)
{
	for (uint32_t y = 0; y < b.rows; ++y)
		std::memcpy(b.bytes.data() + size_t(y) * b.pitch, static_cast<const uint8_t*>(lr.pBits) + size_t(y) * lr.Pitch, b.pitch);
}

IDirect3DSurface8* makeSurface(IDirect3DDevice8* dev, const Buffer& b)
{
	IDirect3DSurface8* s = nullptr;
	if (FAILED(dev->CreateImageSurface(b.width, b.height, D3DFORMAT(b.format), &s)))
		return nullptr;
	D3DLOCKED_RECT lr;
	s->LockRect(&lr, nullptr, 0);
	toD3D(b, lr);
	s->UnlockRect();
	return s;
}

void readSurface(IDirect3DSurface8* s, Buffer& b)
{
	D3DLOCKED_RECT lr;
	s->LockRect(&lr, nullptr, D3DLOCK_READONLY);
	fromD3D(b, lr);
	s->UnlockRect();
}

bool wanted(const std::string& name)
{
	return !g_filter || name.find(g_filter) != std::string::npos;
}

/// Compares texel by texel; returns false and reports if they differ.
bool compare(const std::string& name, const Buffer& expected, const Buffer& actual)
{
	const TextureFormatInfo* info = textureFormatInfo(expected.format);
	const uint32_t bytes = info ? info->bytes : 1;
	int differing = 0, shown = 0;
	for (uint32_t y = 0; y < expected.rows; ++y)
	{
		for (uint32_t x = 0; x + bytes <= expected.pitch; x += bytes)
		{
			const uint8_t* e = expected.bytes.data() + size_t(y) * expected.pitch + x;
			const uint8_t* a = actual.bytes.data() + size_t(y) * actual.pitch + x;
			if (std::memcmp(e, a, bytes) == 0)
				continue;
			++differing;
			if (g_verbose && shown < 8)
			{
				++shown;
				uint32_t ev = 0, av = 0;
				std::memcpy(&ev, e, std::min<uint32_t>(bytes, 4));
				std::memcpy(&av, a, std::min<uint32_t>(bytes, 4));
				std::printf("      (%u,%u) d3dx=%08X eigen=%08X\n", x / bytes, y, ev, av);
			}
		}
	}
	++g_cases;
	if (differing)
	{
		// DXT2 / DXT4 (premultiplied alpha) sources are not matched yet; the game has none.
		const bool known = name.find("DXT2") != std::string::npos || name.find("DXT4") != std::string::npos;
		if (known)
			++g_open;
		else
			++g_failed;
		std::printf("%s %-52s %d Texel anders\n", known ? "offen " : "FEHLER", name.c_str(), differing);
		return false;
	}
	std::printf("ok     %s\n", name.c_str());
	return true;
}

/// D3DXLoadSurfaceFromSurface vs loadSurface.
void loadCase(IDirect3DDevice8* dev, const char* what, uint32_t srcFormat, uint32_t srcW, uint32_t srcH, const SurfaceRect* srcRect,
	uint32_t dstFormat, uint32_t dstW, uint32_t dstH, const SurfaceRect* dstRect, SurfaceFilter filter)
{
	const std::string name = std::string(what) + " " + formatName(srcFormat) + " -> " + formatName(dstFormat);
	if (!wanted(name))
		return;
	Buffer src = makeBuffer(srcFormat, srcW, srcH);
	Buffer dst = makeBuffer(dstFormat, dstW, dstH);
	randomFill(src);
	randomFill(dst);
	IDirect3DSurface8* s = makeSurface(dev, src);
	IDirect3DSurface8* d = makeSurface(dev, dst);
	if (!s || !d)
	{
		std::printf("--     %s (Format vom Treiber nicht angelegt)\n", name.c_str());
		if (s) s->Release();
		if (d) d->Release();
		return;
	}
	const DWORD d3dFilter = filter == SurfaceFilter::None ? D3DX_FILTER_NONE : filter == SurfaceFilter::Box ? D3DX_FILTER_BOX : D3DX_FILTER_TRIANGLE;
	RECT sr, dr;
	if (srcRect) sr = { LONG(srcRect->left), LONG(srcRect->top), LONG(srcRect->right), LONG(srcRect->bottom) };
	if (dstRect) dr = { LONG(dstRect->left), LONG(dstRect->top), LONG(dstRect->right), LONG(dstRect->bottom) };
	const HRESULT hr = D3DXLoadSurfaceFromSurface(d, nullptr, dstRect ? &dr : nullptr, s, nullptr, srcRect ? &sr : nullptr, d3dFilter, 0);
	Buffer expected = dst;
	readSurface(d, expected);
	s->Release();
	d->Release();
	if (FAILED(hr))
	{
		std::printf("--     %s (D3DX: 0x%08lX)\n", name.c_str(), hr);
		return;
	}
	Buffer actual = dst;
	if (!loadSurface(actual.view(), dstRect, src.view(), srcRect, filter))
	{
		++g_cases;
		++g_failed;
		std::printf("FEHLER %s: loadSurface kann das nicht\n", name.c_str());
		return;
	}
	compare(name, expected, actual);
}

/// D3DXFilterTexture (box) vs filterMipChain.
void mipCase(IDirect3DDevice8* dev, uint32_t format, uint32_t width, uint32_t height)
{
	const std::string name = std::string("mip box ") + std::to_string(width) + "x" + std::to_string(height) + " " + formatName(format);
	if (!wanted(name))
		return;
	IDirect3DTexture8* tex = nullptr;
	if (FAILED(dev->CreateTexture(width, height, 0, 0, D3DFORMAT(format), D3DPOOL_SYSTEMMEM, &tex)))
	{
		std::printf("--     %s (Format vom Treiber nicht angelegt)\n", name.c_str());
		return;
	}
	const uint32_t levels = tex->GetLevelCount();
	std::vector<Buffer> ours;
	for (uint32_t i = 0; i < levels; ++i)
	{
		D3DSURFACE_DESC desc;
		tex->GetLevelDesc(i, &desc);
		ours.push_back(makeBuffer(format, desc.Width, desc.Height));
		randomFill(ours.back());
		D3DLOCKED_RECT lr;
		tex->LockRect(i, &lr, nullptr, 0);
		toD3D(ours.back(), lr);
		tex->UnlockRect(i);
	}
	const HRESULT hr = D3DXFilterTexture(tex, nullptr, 0, D3DX_FILTER_BOX);
	std::vector<SurfaceView> views;
	for (Buffer& b : ours)
		views.push_back(b.view());
	const bool ok = filterMipChain(views, SurfaceFilter::Box);
	for (uint32_t i = 0; i < levels; ++i)
	{
		Buffer expected = ours[i];
		D3DLOCKED_RECT lr;
		tex->LockRect(i, &lr, nullptr, D3DLOCK_READONLY);
		fromD3D(expected, lr);
		tex->UnlockRect(i);
		if (FAILED(hr) || !ok)
		{
			std::printf("--     %s (D3DX 0x%08lX, eigen %d)\n", name.c_str(), hr, int(ok));
			break;
		}
		compare(name + " Stufe " + std::to_string(i), expected, ours[i]);
	}
	tex->Release();
}

/// Writes what D3DX makes of DXT1 / DXT5 palette entries (one channel, all endpoint
/// pairs) as CSV, to derive its arithmetic.
void probeDxt(IDirect3DDevice8* dev, uint32_t format, int channel)
{
	const uint32_t blocks = 64; // 64 x 64 blocks
	Buffer src = makeBuffer(format, blocks * 4, blocks * 4);
	const uint32_t blockBytes = format == d3dfmt::DXT1 ? 8 : 16;
	const uint32_t bits = channel == 1 ? 6 : 5;
	const uint32_t shift = channel == 0 ? 11 : channel == 1 ? 5 : 0;
	const uint32_t count = 1u << bits;
	for (uint32_t a = 0; a < count; ++a)
	{
		for (uint32_t b = 0; b < count; ++b)
		{
			const uint32_t index = a * count + b;
			uint8_t* block = src.bytes.data() + size_t(index / blocks) * src.pitch + size_t(index % blocks) * blockBytes;
			std::memset(block, 0, blockBytes);
			uint8_t* color = format == d3dfmt::DXT1 ? block : block + 8;
			if (format != d3dfmt::DXT1)
			{
				block[0] = 255; // alpha: all 255
				block[1] = 255;
			}
			const uint16_t c0 = uint16_t(a << shift), c1 = uint16_t(b << shift);
			color[0] = uint8_t(c0);
			color[1] = uint8_t(c0 >> 8);
			color[2] = uint8_t(c1);
			color[3] = uint8_t(c1 >> 8);
			color[4] = uint8_t((2 << 2) | (3 << 4) | (1 << 6)); // texels 0,1,2,3 = index 0,2,3,1
		}
	}
	IDirect3DSurface8* s = makeSurface(dev, src);
	for (uint32_t target : { d3dfmt::A8R8G8B8, d3dfmt::R5G6B5 })
	{
		Buffer dst = makeBuffer(target, src.width, src.height);
		IDirect3DSurface8* d = makeSurface(dev, dst);
		D3DXLoadSurfaceFromSurface(d, nullptr, nullptr, s, nullptr, nullptr, D3DX_FILTER_NONE, 0);
		readSurface(d, dst);
		d->Release();
		for (uint32_t a = 0; a < count; ++a)
		{
			for (uint32_t b = 0; b < count; ++b)
			{
				const uint32_t index = a * count + b;
				const uint32_t x = (index % blocks) * 4, y = (index / blocks) * 4;
				std::printf("%s,%u,%u", target == d3dfmt::A8R8G8B8 ? "8" : "565", a, b);
				for (uint32_t t = 1; t < 3; ++t)
				{
					uint32_t v = 0;
					if (target == d3dfmt::A8R8G8B8)
					{
						std::memcpy(&v, dst.bytes.data() + size_t(y) * dst.pitch + size_t(x + t) * 4, 4);
						v = (v >> (channel == 0 ? 16 : channel == 1 ? 8 : 0)) & 255;
					}
					else
					{
						std::memcpy(&v, dst.bytes.data() + size_t(y) * dst.pitch + size_t(x + t) * 2, 2);
						v = (v >> shift) & (count - 1);
					}
					std::printf(",%u", v);
				}
				std::printf("\n");
			}
		}
	}
	s->Release();
}

/// Dumps a random source and what D3DX makes of it with the box and triangle filter
/// at 2:1 (and D3DXFilterTexture level 1) into dir, as raw bytes.
void probeFilter(IDirect3DDevice8* dev, uint32_t format, const char* dir)
{
	const uint32_t size = 128;
	Buffer src = makeBuffer(format, size, size);
	randomFill(src);
	auto save = [&](const char* name, const Buffer& b) {
		const std::string path = std::string(dir) + "\\" + name;
		if (FILE* f = std::fopen(path.c_str(), "wb"))
		{
			std::fwrite(b.bytes.data(), 1, b.bytes.size(), f);
			std::fclose(f);
		}
	};
	save("src.bin", src);
	IDirect3DSurface8* s = makeSurface(dev, src);
	for (DWORD filter : { DWORD(D3DX_FILTER_BOX), DWORD(D3DX_FILTER_TRIANGLE) })
	{
		Buffer dst = makeBuffer(format, size / 2, size / 2);
		IDirect3DSurface8* d = makeSurface(dev, dst);
		D3DXLoadSurfaceFromSurface(d, nullptr, nullptr, s, nullptr, nullptr, filter, 0);
		readSurface(d, dst);
		d->Release();
		save(filter == D3DX_FILTER_BOX ? "box.bin" : "tri.bin", dst);
	}
	s->Release();
	IDirect3DTexture8* tex = nullptr;
	dev->CreateTexture(size, size, 2, 0, D3DFORMAT(format), D3DPOOL_SYSTEMMEM, &tex);
	D3DLOCKED_RECT lr;
	tex->LockRect(0, &lr, nullptr, 0);
	toD3D(src, lr);
	tex->UnlockRect(0);
	D3DXFilterTexture(tex, nullptr, 0, D3DX_FILTER_BOX);
	Buffer mip = makeBuffer(format, size / 2, size / 2);
	tex->LockRect(1, &lr, nullptr, D3DLOCK_READONLY);
	fromD3D(mip, lr);
	tex->UnlockRect(1);
	tex->Release();
	save("mip.bin", mip);
}

LRESULT CALLBACK windowProc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp)
{
	return DefWindowProcA(hwnd, msg, wp, lp);
}

} // namespace

int main(int argc, char** argv)
{
	for (int i = 1; i < argc; ++i)
	{
		if (!std::strcmp(argv[i], "-v"))
			g_verbose = true;
		else if (!std::strcmp(argv[i], "-f") && i + 1 < argc)
			g_filter = argv[++i];
		else if (!std::strcmp(argv[i], "-probefilter") && i + 2 < argc)
		{
			g_probeFilterFormat = std::strtoul(argv[++i], nullptr, 10);
			g_probeDir = argv[++i];
		}
		else if (!std::strcmp(argv[i], "-probe") && i + 2 < argc)
		{
			g_probeFormat = std::strtoul(argv[++i], nullptr, 10);
			g_probeChannel = std::atoi(argv[++i]);
		}
	}

	WNDCLASSA wc = {};
	wc.lpfnWndProc = windowProc;
	wc.hInstance = GetModuleHandleA(nullptr);
	wc.lpszClassName = "SurfaceOpsTest";
	RegisterClassA(&wc);
	HWND hwnd = CreateWindowA("SurfaceOpsTest", "SurfaceOpsTest", WS_OVERLAPPEDWINDOW, 0, 0, 64, 64, nullptr, nullptr, wc.hInstance, nullptr);
	IDirect3D8* d3d = Direct3DCreate8(D3D_SDK_VERSION);
	if (!hwnd || !d3d)
	{
		std::printf("kein Direct3D 8\n");
		return 2;
	}
	D3DPRESENT_PARAMETERS pp = {};
	pp.BackBufferWidth = 64;
	pp.BackBufferHeight = 64;
	pp.BackBufferFormat = D3DFMT_X8R8G8B8;
	pp.BackBufferCount = 1;
	pp.SwapEffect = D3DSWAPEFFECT_DISCARD;
	pp.hDeviceWindow = hwnd;
	pp.Windowed = TRUE;
	IDirect3DDevice8* dev = nullptr;
	if (FAILED(d3d->CreateDevice(D3DADAPTER_DEFAULT, D3DDEVTYPE_HAL, hwnd, D3DCREATE_SOFTWARE_VERTEXPROCESSING, &pp, &dev)))
	{
		std::printf("CreateDevice (D3D8) fehlgeschlagen\n");
		return 2;
	}

	using namespace d3dfmt;
	if (g_probeFilterFormat)
	{
		probeFilter(dev, g_probeFilterFormat, g_probeDir);
		dev->Release();
		d3d->Release();
		return 0;
	}
	if (g_probeFormat)
	{
		probeDxt(dev, g_probeFormat == 1 ? DXT1 : DXT5, g_probeChannel);
		dev->Release();
		d3d->Release();
		return 0;
	}
	const uint32_t sources[] = { A8R8G8B8, X8R8G8B8, R8G8B8, R5G6B5, X1R5G5B5, A1R5G5B5, A4R4G4B4, X4R4G4B4, R3G3B2, A8, A8R3G3B2,
		L8, A8L8, A4L4, DXT1, DXT2, DXT3, DXT4, DXT5 };
	const uint32_t targets[] = { A8R8G8B8, X8R8G8B8, R8G8B8, R5G6B5, X1R5G5B5, A1R5G5B5, A4R4G4B4, X4R4G4B4, A8, L8, A8L8 };

	// Format conversion, whole surface (SurfaceClass::Copy across formats, TextureClass from a surface).
	for (uint32_t s : sources)
		for (uint32_t t : targets)
			loadCase(dev, "wandeln", s, 32, 32, nullptr, t, 32, 32, nullptr, SurfaceFilter::None);

	// Rectangle into rectangle, same size (texture atlas: cell of a page).
	const SurfaceRect srcRect = { 4, 8, 20, 24 }, dstRect = { 8, 12, 24, 28 };
	for (uint32_t s : sources)
		loadCase(dev, "rechteck", s, 32, 32, &srcRect, A8R8G8B8, 32, 32, &dstRect, SurfaceFilter::None);

	// TextureClass from a surface: D3DX_FILTER_BOX at the same size.
	for (uint32_t s : sources)
		loadCase(dev, "box 1:1", s, 32, 32, nullptr, A8R8G8B8, 32, 32, nullptr, SurfaceFilter::Box);

	// Stretch_Copy 2:1 with the triangle filter (texture atlas mips), and box for comparison.
	const SurfaceRect bigRect = { 8, 8, 40, 40 }, smallRect = { 4, 4, 20, 20 };
	for (uint32_t s : { A8R8G8B8, X8R8G8B8, R5G6B5, A4R4G4B4, A1R5G5B5 })
	{
		loadCase(dev, "dreieck 2:1", s, 64, 64, &bigRect, s, 32, 32, &smallRect, SurfaceFilter::Triangle);
		loadCase(dev, "box 2:1", s, 64, 64, &bigRect, s, 32, 32, &smallRect, SurfaceFilter::Box);
	}

	// D3DXFilterTexture box (terrain and tree atlases).
	for (uint32_t f : { A8R8G8B8, X8R8G8B8, R5G6B5, X1R5G5B5, A1R5G5B5, A4R4G4B4 })
	{
		mipCase(dev, f, 64, 64);
		mipCase(dev, f, 64, 16);
	}

	// Render/DeviceResources on Direct3D 11 against the same sequences on Direct3D 8.
	runResourceCases(dev, hwnd, g_filter, g_cases, g_failed);
	// D3D8on11: the same sequences through the Direct3D 8 interfaces.
	runLayer8Cases(dev, hwnd, g_filter, g_cases, g_failed);
	runDeviceCases(g_filter, g_cases, g_failed);

	dev->Release();
	d3d->Release();
	std::printf("\n%d Faelle, %d anders, %d offen (DXT2/DXT4)\n", g_cases, g_failed, g_open);
	return g_failed ? 1 : 0;
}
