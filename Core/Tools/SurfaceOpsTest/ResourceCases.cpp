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

// ResourceCases.cpp
// Runs the resource sequences of the engine (texture creation, level locks, surfaces of
// levels, D3DXLoadSurfaceFromSurface onto levels, CopyRects, D3DXFilterTexture, texture
// from a surface) once with Direct3D 8 / D3DX 8 and once with Render/DeviceResources on
// a Direct3D 11 device, and compares every level byte for byte. For the Direct3D 11 side
// the GPU texture is read back as well and compared with the memory copy converted to
// the storage format, so the upload is checked too.

#include "Render/DeviceResources.h"
#include "Render/TextureFormat.h"

#include <windows.h>
#include <d3d8.h>
#include <d3dx8.h>

#include <cstdio>
#include <cstring>
#include <functional>
#include <random>
#include <string>
#include <vector>

using namespace render;

namespace
{

std::mt19937 g_rand(777);
const char* g_f = nullptr;
int* g_casesOut = nullptr;
int* g_failedOut = nullptr;

const char* fmtName(uint32_t code)
{
	const TextureFormatInfo* info = textureFormatInfo(code);
	return info ? info->name : "?";
}

void fill(void* bits, uint32_t pitch, uint32_t rowBytes, uint32_t rows, std::vector<uint8_t>& record)
{
	for (uint32_t y = 0; y < rows; ++y)
		for (uint32_t x = 0; x < rowBytes; ++x)
		{
			const uint8_t v = uint8_t(g_rand());
			static_cast<uint8_t*>(bits)[size_t(y) * pitch + x] = v;
			record.push_back(v);
		}
}

void replay(void* bits, uint32_t pitch, uint32_t rowBytes, uint32_t rows, const std::vector<uint8_t>& record, size_t& pos)
{
	for (uint32_t y = 0; y < rows; ++y)
		for (uint32_t x = 0; x < rowBytes; ++x)
			static_cast<uint8_t*>(bits)[size_t(y) * pitch + x] = record[pos++];
}

/// Bytes of one level, tightly packed.
using Level = std::vector<uint8_t>;

Level packed(const void* bits, uint32_t pitch, uint32_t format, uint32_t width, uint32_t height)
{
	const uint32_t rowBytes = sourceRowPitch(format, width), rows = sourceRowCount(format, height);
	Level out(size_t(rowBytes) * rows);
	for (uint32_t y = 0; y < rows; ++y)
		std::memcpy(out.data() + size_t(y) * rowBytes, static_cast<const uint8_t*>(bits) + size_t(y) * pitch, rowBytes);
	return out;
}

std::vector<Level> d3d8Levels(IDirect3DTexture8* t)
{
	std::vector<Level> out;
	for (DWORD i = 0; i < t->GetLevelCount(); ++i)
	{
		D3DSURFACE_DESC d;
		t->GetLevelDesc(i, &d);
		D3DLOCKED_RECT lr;
		if (FAILED(t->LockRect(i, &lr, nullptr, D3DLOCK_READONLY)))
		{
			out.emplace_back();
			continue;
		}
		out.push_back(packed(lr.pBits, lr.Pitch, d.Format, d.Width, d.Height));
		t->UnlockRect(i);
	}
	return out;
}

std::vector<Level> d3d11Levels(Texture& t)
{
	std::vector<Level> out;
	for (uint32_t i = 0; i < t.levelCount(); ++i)
	{
		const LevelLock l = t.lock(0, i, nullptr, 0x10);
		if (!l.bits)
		{
			out.emplace_back();
			continue;
		}
		out.push_back(packed(l.bits, l.pitch, t.format(), t.levelWidth(i), t.levelHeight(i)));
		t.unlock(0, i);
	}
	return out;
}

/// The GPU texture must hold the memory copy converted to the storage format.
bool gpuMatchesCopy(rhi::Device& device, Texture& t, std::string& why)
{
	TextureResource* r = t.resource();
	if (!r || !r->gpuTexture())
		return true;
	for (uint32_t i = 0; i < t.levelCount(); ++i)
	{
		std::vector<uint8_t> gpu;
		if (!device.readTexture(r->gpuTexture(), i, gpu))
		{
			why = "readTexture";
			return false;
		}
		const LevelLock l = t.lock(0, i, nullptr, 0x10);
		const uint32_t w = t.levelWidth(i), h = t.levelHeight(i);
		const uint32_t pitch = rhi::rowPitch(r->storage().format, w);
		std::vector<uint8_t> expect(size_t(pitch) * rhi::rowCount(r->storage().format, h));
		convertTextureLevel(t.format(), r->storage(), l.bits, l.pitch, expect.data(), pitch, w, h);
		t.unlock(0, i);
		if (gpu.size() < expect.size() || std::memcmp(gpu.data(), expect.data(), expect.size()) != 0)
		{
			why = "GPU-Stufe " + std::to_string(i) + " weicht von der Kopie ab";
			return false;
		}
	}
	return true;
}

void report(const std::string& name, const std::vector<Level>& a, const std::vector<Level>& b, const std::string& extra = {})
{
	if (g_f && name.find(g_f) == std::string::npos)
		return;
	++*g_casesOut;
	std::string why = extra;
	if (why.empty() && a.size() != b.size())
		why = "Stufenzahl " + std::to_string(a.size()) + " / " + std::to_string(b.size());
	for (size_t i = 0; why.empty() && i < a.size(); ++i)
	{
		if (a[i].size() != b[i].size())
			why = "Stufe " + std::to_string(i) + " Groesse";
		else
		{
			size_t diff = 0, first = 0;
			for (size_t k = 0; k < a[i].size(); ++k)
				if (a[i][k] != b[i][k] && diff++ == 0)
					first = k;
			if (diff)
				why = "Stufe " + std::to_string(i) + ": " + std::to_string(diff) + " Bytes anders (ab " + std::to_string(first) + ")";
		}
	}
	if (why.empty())
	{
		std::printf("ok     %s\n", name.c_str());
		return;
	}
	++*g_failedOut;
	std::printf("FEHLER %-50s %s\n", name.c_str(), why.c_str());
}

/// One scenario on both APIs.
struct Pair
{
	IDirect3DDevice8* dev;
	rhi::Device& device;
	TextureFormatSupport support;
};

IDirect3DTexture8* d3d8Texture(IDirect3DDevice8* dev, uint32_t w, uint32_t h, uint32_t mips, uint32_t format, D3DPOOL pool)
{
	IDirect3DTexture8* t = nullptr;
	D3DXCreateTexture(dev, w, h, mips, 0, D3DFORMAT(format), pool, &t);
	return t;
}

// Level locks: whole level, then a rectangle, on every level; then D3DXFilterTexture.
void lockAndFilter(Pair& p, uint32_t format, uint32_t w, uint32_t h, uint32_t mips, bool filter)
{
	const std::string name = std::string("textur ") + fmtName(format) + " " + std::to_string(w) + "x" + std::to_string(h)
		+ " mips " + std::to_string(mips) + (filter ? " + FilterTexture" : "");
	std::vector<uint8_t> record;
	const uint32_t block = textureFormatInfo(format)->compressed ? 4 : 1;
	const uint32_t bytes = textureFormatInfo(format)->bytes;

	IDirect3DTexture8* a = d3d8Texture(p.dev, w, h, mips, format, D3DPOOL_MANAGED);
	if (!a)
	{
		std::printf("FEHLER %s: D3DXCreateTexture\n", name.c_str());
		++*g_failedOut;
		return;
	}
	for (DWORD i = 0; i < a->GetLevelCount(); ++i)
	{
		D3DSURFACE_DESC d;
		a->GetLevelDesc(i, &d);
		D3DLOCKED_RECT lr;
		a->LockRect(i, &lr, nullptr, 0);
		fill(lr.pBits, lr.Pitch, sourceRowPitch(format, d.Width), sourceRowCount(format, d.Height), record);
		a->UnlockRect(i);
		if (d.Width >= 8 * block && d.Height >= 8 * block)
		{
			const RECT r = { LONG(2 * block), LONG(block), LONG(6 * block), LONG(7 * block) };
			a->LockRect(i, &lr, &r, 0);
			fill(lr.pBits, lr.Pitch, 4 * bytes, 6, record);
			a->UnlockRect(i);
		}
	}
	if (filter)
		D3DXFilterTexture(a, nullptr, 0, D3DX_FILTER_BOX);

	std::string error;
	Texture* b = Texture::create2D(p.device, p.support, w, h, format, mips, TexturePool::Managed, false, &error);
	if (!b)
	{
		std::printf("FEHLER %s: %s\n", name.c_str(), error.c_str());
		++*g_failedOut;
		a->Release();
		return;
	}
	size_t pos = 0;
	for (uint32_t i = 0; i < b->levelCount() && pos < record.size(); ++i)
	{
		const uint32_t lw = b->levelWidth(i), lh = b->levelHeight(i);
		LevelLock l = b->lock(0, i, nullptr, 0);
		replay(l.bits, l.pitch, sourceRowPitch(format, lw), sourceRowCount(format, lh), record, pos);
		b->unlock(0, i);
		if (lw >= 8 * block && lh >= 8 * block)
		{
			const SurfaceRect r = { 2 * block, block, 6 * block, 7 * block };
			l = b->lock(0, i, &r, 0);
			replay(l.bits, l.pitch, 4 * bytes, 6, record, pos);
			b->unlock(0, i);
		}
	}
	if (filter)
		generateMipLevels(*b);

	std::string why;
	gpuMatchesCopy(p.device, *b, why);
	report(name, d3d8Levels(a), d3d11Levels(*b), why);
	a->Release();
	b->release();
}

// _Create_DX8_Texture(surface): D3DXLoadSurfaceFromSurface box into level 0, D3DXFilterTexture.
// DXT only with one level: D3DXFilterTexture compresses the lower levels again with the
// D3DX encoder, which SurfaceOps does not have. The engine makes textures from surfaces
// only for recoloured / hue shifted copies, which are 16 or 32 bit (W3DAssetManager).
void textureFromSurface(Pair& p, uint32_t surfaceFormat, uint32_t w, uint32_t h)
{
	const uint32_t mips = textureFormatInfo(surfaceFormat)->compressed ? 1 : 0;
	const std::string name = std::string("textur aus surface ") + fmtName(surfaceFormat) + " " + std::to_string(w) + "x" + std::to_string(h)
		+ (mips ? " (1 Stufe)" : "");
	std::vector<uint8_t> record;
	IDirect3DSurface8* sa = nullptr;
	p.dev->CreateImageSurface(w, h, D3DFORMAT(surfaceFormat), &sa);
	D3DLOCKED_RECT lr;
	sa->LockRect(&lr, nullptr, 0);
	fill(lr.pBits, lr.Pitch, sourceRowPitch(surfaceFormat, w), sourceRowCount(surfaceFormat, h), record);
	sa->UnlockRect();
	IDirect3DTexture8* a = d3d8Texture(p.dev, w, h, mips, surfaceFormat, D3DPOOL_MANAGED);
	IDirect3DSurface8* a0 = nullptr;
	a->GetSurfaceLevel(0, &a0);
	D3DXLoadSurfaceFromSurface(a0, nullptr, nullptr, sa, nullptr, nullptr, D3DX_FILTER_BOX, 0);
	a0->Release();
	if (mips != 1)
		D3DXFilterTexture(a, nullptr, 0, D3DX_FILTER_BOX);

	Surface* sb = Surface::createImage(w, h, surfaceFormat);
	LevelLock l = sb->lock(nullptr, 0);
	size_t pos = 0;
	replay(l.bits, l.pitch, sourceRowPitch(surfaceFormat, w), sourceRowCount(surfaceFormat, h), record, pos);
	sb->unlock();
	Texture* b = Texture::create2D(p.device, p.support, w, h, surfaceFormat, mips, TexturePool::Managed, false);
	Surface* b0 = Surface::createLevel(*b, 0);
	const SurfaceRect whole = { 0, 0, w, h };
	loadSurfaceFromSurface(*b0, whole, *sb, whole, SurfaceFilter::Box);
	b0->release();
	if (mips != 1)
		generateMipLevels(*b);

	std::string why;
	gpuMatchesCopy(p.device, *b, why);
	report(name, d3d8Levels(a), d3d11Levels(*b), why);
	sa->Release();
	a->Release();
	sb->release();
	b->release();
}

// SurfaceClass::Copy / Stretch_Copy onto a texture level: image surface into a rectangle of level `level`.
void loadOntoLevel(Pair& p, uint32_t srcFormat, uint32_t dstFormat, uint32_t level, const SurfaceRect& sr, const SurfaceRect& dr,
	SurfaceFilter filter)
{
	const std::string name = std::string("laden auf stufe ") + std::to_string(level) + " " + fmtName(srcFormat) + " -> "
		+ fmtName(dstFormat) + (filter == SurfaceFilter::Triangle ? " dreieck" : " none");
	std::vector<uint8_t> record;
	const uint32_t sw = 64, sh = 64, tw = 128, th = 128;
	IDirect3DSurface8* sa = nullptr;
	p.dev->CreateImageSurface(sw, sh, D3DFORMAT(srcFormat), &sa);
	D3DLOCKED_RECT lr;
	sa->LockRect(&lr, nullptr, 0);
	fill(lr.pBits, lr.Pitch, sourceRowPitch(srcFormat, sw), sourceRowCount(srcFormat, sh), record);
	sa->UnlockRect();
	IDirect3DTexture8* a = d3d8Texture(p.dev, tw, th, 0, dstFormat, D3DPOOL_MANAGED);
	for (DWORD i = 0; i < a->GetLevelCount(); ++i)
	{
		D3DSURFACE_DESC d;
		a->GetLevelDesc(i, &d);
		a->LockRect(i, &lr, nullptr, 0);
		fill(lr.pBits, lr.Pitch, sourceRowPitch(dstFormat, d.Width), sourceRowCount(dstFormat, d.Height), record);
		a->UnlockRect(i);
	}
	IDirect3DSurface8* al = nullptr;
	a->GetSurfaceLevel(level, &al);
	const RECT asr = { LONG(sr.left), LONG(sr.top), LONG(sr.right), LONG(sr.bottom) };
	const RECT adr = { LONG(dr.left), LONG(dr.top), LONG(dr.right), LONG(dr.bottom) };
	D3DXLoadSurfaceFromSurface(al, nullptr, &adr, sa, nullptr, &asr,
		filter == SurfaceFilter::Triangle ? D3DX_FILTER_TRIANGLE : D3DX_FILTER_NONE, 0);
	al->Release();

	size_t pos = 0;
	Surface* sb = Surface::createImage(sw, sh, srcFormat);
	LevelLock l = sb->lock(nullptr, 0);
	replay(l.bits, l.pitch, sourceRowPitch(srcFormat, sw), sourceRowCount(srcFormat, sh), record, pos);
	sb->unlock();
	Texture* b = Texture::create2D(p.device, p.support, tw, th, dstFormat, 0, TexturePool::Managed, false);
	for (uint32_t i = 0; i < b->levelCount(); ++i)
	{
		l = b->lock(0, i, nullptr, 0);
		replay(l.bits, l.pitch, sourceRowPitch(dstFormat, b->levelWidth(i)), sourceRowCount(dstFormat, b->levelHeight(i)), record, pos);
		b->unlock(0, i);
	}
	Surface* bl = Surface::createLevel(*b, level);
	loadSurfaceFromSurface(*bl, dr, *sb, sr, filter);
	bl->release();

	std::string why;
	gpuMatchesCopy(p.device, *b, why);
	report(name, d3d8Levels(a), d3d11Levels(*b), why);
	sa->Release();
	a->Release();
	sb->release();
	b->release();
}

// CopyRects from an image surface onto level 0 (same format).
void copyRects(Pair& p, uint32_t format)
{
	const std::string name = std::string("copyrects ") + fmtName(format);
	std::vector<uint8_t> record;
	const uint32_t w = 64, h = 64;
	IDirect3DSurface8* sa = nullptr;
	p.dev->CreateImageSurface(w, h, D3DFORMAT(format), &sa);
	D3DLOCKED_RECT lr;
	sa->LockRect(&lr, nullptr, 0);
	fill(lr.pBits, lr.Pitch, sourceRowPitch(format, w), sourceRowCount(format, h), record);
	sa->UnlockRect();
	IDirect3DTexture8* a = d3d8Texture(p.dev, w, h, 1, format, D3DPOOL_SYSTEMMEM);
	a->LockRect(0, &lr, nullptr, 0);
	fill(lr.pBits, lr.Pitch, sourceRowPitch(format, w), sourceRowCount(format, h), record);
	a->UnlockRect(0);
	IDirect3DSurface8* a0 = nullptr;
	a->GetSurfaceLevel(0, &a0);
	const RECT rects[2] = { { 0, 0, 16, 8 }, { 20, 24, 64, 64 } };
	const POINT points[2] = { { 32, 4 }, { 0, 16 } };
	p.dev->CopyRects(sa, rects, 2, a0, points);
	a0->Release();

	size_t pos = 0;
	Surface* sb = Surface::createImage(w, h, format);
	LevelLock l = sb->lock(nullptr, 0);
	replay(l.bits, l.pitch, sourceRowPitch(format, w), sourceRowCount(format, h), record, pos);
	sb->unlock();
	Texture* b = Texture::create2D(p.device, p.support, w, h, format, 1, TexturePool::SystemMemory, false);
	l = b->lock(0, 0, nullptr, 0);
	replay(l.bits, l.pitch, sourceRowPitch(format, w), sourceRowCount(format, h), record, pos);
	b->unlock(0, 0);
	Surface* b0 = Surface::createLevel(*b, 0);
	const SurfaceRect brects[2] = { { 0, 0, 16, 8 }, { 20, 24, 64, 64 } };
	const SurfacePoint bpoints[2] = { { 32, 4 }, { 0, 16 } };
	const bool ok = copySurfaceRects(*sb, brects, 2, *b0, bpoints);
	b0->release();

	report(name, d3d8Levels(a), d3d11Levels(*b), ok ? "" : "copySurfaceRects schlug fehl");
	sa->Release();
	a->Release();
	sb->release();
	b->release();
}

// Level count and sizes as D3DXCreateTexture chooses them.
void levelSizes(Pair& p, uint32_t w, uint32_t h, uint32_t mips)
{
	const std::string name = "stufen " + std::to_string(w) + "x" + std::to_string(h) + " mips " + std::to_string(mips);
	if (g_f && name.find(g_f) == std::string::npos)
		return;
	++*g_casesOut;
	IDirect3DTexture8* a = d3d8Texture(p.dev, w, h, mips, d3dfmt::A8R8G8B8, D3DPOOL_MANAGED);
	Texture* b = Texture::create2D(p.device, p.support, w, h, d3dfmt::A8R8G8B8, mips, TexturePool::Managed, false);
	std::string why;
	if (!a || !b)
		why = "anlegen";
	else if (a->GetLevelCount() != b->levelCount())
		why = "Stufenzahl " + std::to_string(a->GetLevelCount()) + " / " + std::to_string(b->levelCount());
	for (uint32_t i = 0; why.empty() && i < b->levelCount(); ++i)
	{
		D3DSURFACE_DESC d;
		a->GetLevelDesc(i, &d);
		if (d.Width != b->levelWidth(i) || d.Height != b->levelHeight(i) || d.Size != b->levelSizeBytes(i))
			why = "Stufe " + std::to_string(i) + ": d3d8 " + std::to_string(d.Width) + "x" + std::to_string(d.Height) + " ("
				+ std::to_string(d.Size) + ") eigen " + std::to_string(b->levelWidth(i)) + "x" + std::to_string(b->levelHeight(i))
				+ " (" + std::to_string(b->levelSizeBytes(i)) + ")";
	}
	if (why.empty())
		std::printf("ok     %s\n", name.c_str());
	else
	{
		++*g_failedOut;
		std::printf("FEHLER %-50s %s\n", name.c_str(), why.c_str());
	}
	if (a)
		a->Release();
	if (b)
		b->release();
}

} // namespace

void runResourceCases(IDirect3DDevice8* dev, HWND hwnd, const char* filter, int& cases, int& failed)
{
	g_f = filter;
	g_casesOut = &cases;
	g_failedOut = &failed;

	rhi::DeviceDesc dd;
	dd.windowHandle = hwnd;
	dd.width = 64;
	dd.height = 64;
	std::string error;
	std::unique_ptr<rhi::Device> device = rhi::createD3D11Device(dd, &error);
	if (!device)
	{
		std::printf("FEHLER Geraet (D3D11): %s\n", error.c_str());
		++failed;
		return;
	}
	Pair p{ dev, *device, queryTextureFormatSupport(*device) };
	using namespace d3dfmt;

	for (uint32_t w : { 64u, 100u, 256u, 1u })
		for (uint32_t h : { 64u, 60u, 8u })
			for (uint32_t m : { 0u, 1u, 3u })
				levelSizes(p, w, h, m);

	for (uint32_t f : { A8R8G8B8, X8R8G8B8, R5G6B5, A1R5G5B5, A4R4G4B4, L8, A8L8, DXT1, DXT3, DXT5 })
		lockAndFilter(p, f, 64, 64, 0, false);
	for (uint32_t f : { A8R8G8B8, X8R8G8B8, R5G6B5, A1R5G5B5, A4R4G4B4 })
	{
		lockAndFilter(p, f, 64, 64, 0, true);
		lockAndFilter(p, f, 128, 32, 0, true);
	}
	for (uint32_t f : { A8R8G8B8, X8R8G8B8, R5G6B5, A4R4G4B4, DXT1, DXT5 })
		textureFromSurface(p, f, 64, 64);

	const SurfaceRect sameS = { 4, 8, 36, 40 }, sameD = { 16, 0, 48, 32 };
	const SurfaceRect bigS = { 0, 0, 64, 64 }, halfD = { 0, 0, 32, 32 };
	for (uint32_t s : { A8R8G8B8, R5G6B5, DXT1, DXT5 })
		for (uint32_t d : { A8R8G8B8, A4R4G4B4, R5G6B5 })
		{
			loadOntoLevel(p, s, d, 1, sameS, sameD, SurfaceFilter::None);
			loadOntoLevel(p, s, d, 0, bigS, halfD, SurfaceFilter::Triangle);
		}

	for (uint32_t f : { A8R8G8B8, R5G6B5, DXT1, DXT5 })
		copyRects(p, f);
}
