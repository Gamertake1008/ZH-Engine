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

// Layer8Cases.cpp
// The resource sequences of the engine written once against the Direct3D 8 interfaces
// and run twice: on the real Direct3D 8 device with D3DX 8, and on D3D8on11 (Direct3D 8
// interfaces on Direct3D 11). Every level, every description and the buffer contents
// must be the same.

#include "D3D8on11/D3D8on11.h"
#include "RHI/RHI.h"
#include "Render/TextureFormat.h"

#include <windows.h>
#include <d3d8.h>
#include <d3dx8.h>

#include <algorithm>
#include <cstdio>
#include <cstring>
#include <functional>
#include <memory>
#include <random>
#include <string>
#include <vector>

using namespace render;

namespace
{

const char* g_filt = nullptr;
int* g_casesL = nullptr;
int* g_failedL = nullptr;

/// One implementation of the API: the device and the four D3DX functions.
struct Api
{
	IDirect3DDevice8* dev;
	std::function<HRESULT(UINT, UINT, UINT, DWORD, D3DFORMAT, D3DPOOL, IDirect3DTexture8**)> createTexture;
	std::function<HRESULT(IDirect3DSurface8*, const RECT*, IDirect3DSurface8*, const RECT*, DWORD)> loadSurface;
	std::function<HRESULT(IDirect3DBaseTexture8*, DWORD)> filterTexture;
};

/// What a sequence leaves behind: bytes and descriptions, in order.
struct Trace
{
	std::vector<uint8_t> bytes;
	std::vector<std::string> notes;

	void note(const std::string& s) { notes.push_back(s); }
	void add(const void* data, size_t size)
	{
		bytes.insert(bytes.end(), static_cast<const uint8_t*>(data), static_cast<const uint8_t*>(data) + size);
	}
};

void fillRandom(std::mt19937& rng, void* bits, int pitch, uint32_t rowBytes, uint32_t rows)
{
	for (uint32_t y = 0; y < rows; ++y)
		for (uint32_t x = 0; x < rowBytes; ++x)
			static_cast<uint8_t*>(bits)[size_t(y) * pitch + x] = uint8_t(rng());
}

void traceTexture(IDirect3DTexture8* t, Trace& out)
{
	out.note("levels " + std::to_string(t->GetLevelCount()) + " lod " + std::to_string(t->GetLOD()));
	for (DWORD i = 0; i < t->GetLevelCount(); ++i)
	{
		D3DSURFACE_DESC d = {};
		t->GetLevelDesc(i, &d);
		out.note("level " + std::to_string(i) + " fmt " + std::to_string(d.Format) + " " + std::to_string(d.Width) + "x"
			+ std::to_string(d.Height) + " size " + std::to_string(d.Size) + " usage " + std::to_string(d.Usage) + " pool "
			+ std::to_string(d.Pool) + " type " + std::to_string(d.Type));
		D3DLOCKED_RECT lr;
		if (FAILED(t->LockRect(i, &lr, nullptr, D3DLOCK_READONLY)))
		{
			out.note("level " + std::to_string(i) + " not lockable");
			continue;
		}
		const uint32_t rowBytes = sourceRowPitch(d.Format, d.Width), rows = sourceRowCount(d.Format, d.Height);
		for (uint32_t y = 0; y < rows; ++y)
			out.add(static_cast<const uint8_t*>(lr.pBits) + size_t(y) * lr.Pitch, rowBytes);
		t->UnlockRect(i);
	}
}

void traceSurface(IDirect3DSurface8* s, Trace& out)
{
	D3DSURFACE_DESC d = {};
	s->GetDesc(&d);
	out.note("surface fmt " + std::to_string(d.Format) + " " + std::to_string(d.Width) + "x" + std::to_string(d.Height)
		+ " size " + std::to_string(d.Size) + " pool " + std::to_string(d.Pool));
	D3DLOCKED_RECT lr;
	if (FAILED(s->LockRect(&lr, nullptr, D3DLOCK_READONLY)))
	{
		out.note("surface not lockable");
		return;
	}
	const uint32_t rowBytes = sourceRowPitch(d.Format, d.Width), rows = sourceRowCount(d.Format, d.Height);
	for (uint32_t y = 0; y < rows; ++y)
		out.add(static_cast<const uint8_t*>(lr.pBits) + size_t(y) * lr.Pitch, rowBytes);
	s->UnlockRect();
}

using Sequence = std::function<void(Api&, Trace&)>;

void compareTraces(const std::string& name, const Trace& a, const Trace& b)
{
	++*g_casesL;
	std::string why;
	if (a.notes.size() != b.notes.size())
	{
		why = "Anzahl Angaben " + std::to_string(a.notes.size()) + " / " + std::to_string(b.notes.size());
		int shown = 0;
		for (const std::string& n : b.notes)
			if (std::find(a.notes.begin(), a.notes.end(), n) == a.notes.end() && shown++ < 12)
				why += "\n         nur eigen: " + n;
		for (const std::string& n : a.notes)
			if (std::find(b.notes.begin(), b.notes.end(), n) == b.notes.end() && shown++ < 24)
				why += "\n         nur d3d8: " + n;
	}
	for (size_t i = 0; why.empty() && i < a.notes.size(); ++i)
		if (a.notes[i] != b.notes[i])
			why = "d3d8 \"" + a.notes[i] + "\" eigen \"" + b.notes[i] + "\"";
	if (why.empty() && a.bytes != b.bytes)
	{
		size_t diff = 0, first = 0;
		for (size_t k = 0; k < (std::min)(a.bytes.size(), b.bytes.size()); ++k)
			if (a.bytes[k] != b.bytes[k] && diff++ == 0)
				first = k;
		why = std::to_string(diff) + " Bytes anders (ab " + std::to_string(first) + "), Groesse " + std::to_string(a.bytes.size())
			+ " / " + std::to_string(b.bytes.size());
	}
	if (why.empty())
	{
		std::printf("ok     d3d8on11 %s\n", name.c_str());
		return;
	}
	++*g_failedL;
	std::printf("FEHLER d3d8on11 %-40s %s\n", name.c_str(), why.c_str());
}

void compare(const std::string& name, const Sequence& seq, Api& real, Api& ours)
{
	if (g_filt && name.find(g_filt) == std::string::npos)
		return;
	Trace a, b;
	seq(real, a);
	seq(ours, b);
	compareTraces(name, a, b);
}

const char* fmt(uint32_t f)
{
	const TextureFormatInfo* info = textureFormatInfo(f);
	return info ? info->name : "?";
}

} // namespace

void runLayer8Cases(IDirect3DDevice8* realDevice, HWND hwnd, const char* filter, int& cases, int& failed)
{
	g_filt = filter;
	g_casesL = &cases;
	g_failedL = &failed;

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
	IDirect3DDevice8* layer = d3d8on11::createResourceDevice(*device);

	Api real{ realDevice,
		[realDevice](UINT w, UINT h, UINT m, DWORD u, D3DFORMAT f, D3DPOOL p, IDirect3DTexture8** t)
		{ return D3DXCreateTexture(realDevice, w, h, m, u, f, p, t); },
		[](IDirect3DSurface8* d, const RECT* dr, IDirect3DSurface8* s, const RECT* sr, DWORD f)
		{ return D3DXLoadSurfaceFromSurface(d, nullptr, dr, s, nullptr, sr, f, 0); },
		[](IDirect3DBaseTexture8* t, DWORD f) { return D3DXFilterTexture(t, nullptr, 0, f); } };
	Api ours{ layer,
		[layer](UINT w, UINT h, UINT m, DWORD u, D3DFORMAT f, D3DPOOL p, IDirect3DTexture8** t)
		{ return d3d8on11::createTexture(layer, w, h, m, u, f, p, t); },
		[](IDirect3DSurface8* d, const RECT* dr, IDirect3DSurface8* s, const RECT* sr, DWORD f)
		{ return d3d8on11::loadSurfaceFromSurface(d, dr, s, sr, f); },
		[](IDirect3DBaseTexture8* t, DWORD f) { return d3d8on11::filterTexture(t, 0, f); } };

	// TextureClass: D3DXCreateTexture, fill every level (whole and a rectangle), filter, read back.
	for (D3DFORMAT f : { D3DFMT_A8R8G8B8, D3DFMT_X8R8G8B8, D3DFMT_R5G6B5, D3DFMT_A1R5G5B5, D3DFMT_A4R4G4B4, D3DFMT_L8, D3DFMT_A8L8,
			 D3DFMT_DXT1, D3DFMT_DXT3, D3DFMT_DXT5 })
	{
		for (bool filterAfter : { false, true })
		{
			const bool compressed = textureFormatInfo(f)->compressed;
			if (filterAfter && (compressed || f == D3DFMT_L8 || f == D3DFMT_A8L8))
				continue;
			compare(std::string("textur ") + fmt(f) + (filterAfter ? " + filter" : ""),
				[f, filterAfter, compressed](Api& api, Trace& out)
				{
					std::mt19937 rng(1);
					IDirect3DTexture8* t = nullptr;
					if (FAILED(api.createTexture(128, 64, 0, 0, f, D3DPOOL_MANAGED, &t)))
					{
						out.note("create failed");
						return;
					}
					const uint32_t block = compressed ? 4 : 1;
					for (DWORD i = 0; i < t->GetLevelCount(); ++i)
					{
						D3DSURFACE_DESC d;
						t->GetLevelDesc(i, &d);
						D3DLOCKED_RECT lr;
						t->LockRect(i, &lr, nullptr, 0);
						fillRandom(rng, lr.pBits, lr.Pitch, sourceRowPitch(f, d.Width), sourceRowCount(f, d.Height));
						t->UnlockRect(i);
						if (d.Width >= 8 * block && d.Height >= 8 * block)
						{
							const RECT r = { LONG(2 * block), LONG(block), LONG(6 * block), LONG(7 * block) };
							out.note(std::string("rect lock ") + (SUCCEEDED(t->LockRect(i, &lr, &r, 0)) ? "ok" : "failed"));
							fillRandom(rng, lr.pBits, lr.Pitch, 4 * textureFormatInfo(f)->bytes, 6);
							t->UnlockRect(i);
						}
					}
					if (filterAfter)
						out.note(std::string("filter ") + (SUCCEEDED(api.filterTexture(t, D3DX_FILTER_BOX)) ? "ok" : "failed"));
					traceTexture(t, out);
					out.note("release " + std::to_string(t->Release()));
				},
				real, ours);
		}
	}

	// Level surfaces: the same object each time, sharing the texture's reference count.
	compare("surface-stufen und referenzen",
		[](Api& api, Trace& out)
		{
			IDirect3DTexture8* t = nullptr;
			api.createTexture(64, 64, 0, 0, D3DFMT_A8R8G8B8, D3DPOOL_MANAGED, &t);
			IDirect3DSurface8 *a = nullptr, *b = nullptr;
			t->GetSurfaceLevel(2, &a);
			t->GetSurfaceLevel(2, &b);
			out.note(std::string("same object ") + (a == b ? "yes" : "no"));
			out.note("refs after two levels " + std::to_string(t->AddRef() - 1));
			t->Release();
			traceSurface(a, out);
			a->Release();
			b->Release();
			out.note("last release " + std::to_string(t->Release()));
		},
		real, ours);

	// SurfaceClass + TextureClass(surface): image surface into level 0 with box, filter.
	for (D3DFORMAT f : { D3DFMT_A8R8G8B8, D3DFMT_R5G6B5, D3DFMT_A4R4G4B4, D3DFMT_DXT1 })
	{
		compare(std::string("textur aus surface ") + fmt(f),
			[f](Api& api, Trace& out)
			{
				std::mt19937 rng(2);
				const UINT levels = textureFormatInfo(f)->compressed ? 1 : 0;
				IDirect3DSurface8* s = nullptr;
				api.dev->CreateImageSurface(64, 64, f, &s);
				D3DLOCKED_RECT lr;
				s->LockRect(&lr, nullptr, 0);
				fillRandom(rng, lr.pBits, lr.Pitch, sourceRowPitch(f, 64), sourceRowCount(f, 64));
				s->UnlockRect();
				traceSurface(s, out);
				IDirect3DTexture8* t = nullptr;
				api.createTexture(64, 64, levels, 0, f, D3DPOOL_MANAGED, &t);
				IDirect3DSurface8* t0 = nullptr;
				t->GetSurfaceLevel(0, &t0);
				out.note(std::string("load ") + (SUCCEEDED(api.loadSurface(t0, nullptr, s, nullptr, D3DX_FILTER_BOX)) ? "ok" : "failed"));
				t0->Release();
				if (levels != 1)
					out.note(std::string("filter ") + (SUCCEEDED(api.filterTexture(t, D3DX_FILTER_BOX)) ? "ok" : "failed"));
				traceTexture(t, out);
				t->Release();
				s->Release();
			},
			real, ours);
	}

	// Stretch_Copy / Copy onto a level with rectangles; CopyRects between image surfaces.
	for (D3DFORMAT sf : { D3DFMT_A8R8G8B8, D3DFMT_R5G6B5, D3DFMT_DXT5 })
	{
		for (DWORD filter : { DWORD(D3DX_FILTER_NONE), DWORD(D3DX_FILTER_TRIANGLE) })
		{
			compare(std::string("laden auf stufe ") + fmt(sf) + (filter == D3DX_FILTER_NONE ? " none" : " dreieck"),
				[sf, filter](Api& api, Trace& out)
				{
					std::mt19937 rng(3);
					IDirect3DSurface8* s = nullptr;
					api.dev->CreateImageSurface(64, 64, sf, &s);
					D3DLOCKED_RECT lr;
					s->LockRect(&lr, nullptr, 0);
					fillRandom(rng, lr.pBits, lr.Pitch, sourceRowPitch(sf, 64), sourceRowCount(sf, 64));
					s->UnlockRect();
					IDirect3DTexture8* t = nullptr;
					api.createTexture(128, 128, 0, 0, D3DFMT_A8R8G8B8, D3DPOOL_MANAGED, &t);
					IDirect3DSurface8* l1 = nullptr;
					t->GetSurfaceLevel(1, &l1);
					const RECT sr = filter == D3DX_FILTER_NONE ? RECT{ 4, 8, 36, 40 } : RECT{ 0, 0, 64, 64 };
					const RECT dr = filter == D3DX_FILTER_NONE ? RECT{ 16, 0, 48, 32 } : RECT{ 8, 8, 40, 40 };
					out.note(std::string("load ") + (SUCCEEDED(api.loadSurface(l1, &dr, s, &sr, filter)) ? "ok" : "failed"));
					l1->Release();
					traceTexture(t, out);
					t->Release();
					s->Release();
				},
				real, ours);
		}
		compare(std::string("copyrects ") + fmt(sf),
			[sf](Api& api, Trace& out)
			{
				std::mt19937 rng(4);
				IDirect3DSurface8 *s = nullptr, *d = nullptr;
				api.dev->CreateImageSurface(64, 64, sf, &s);
				api.dev->CreateImageSurface(64, 64, sf, &d);
				D3DLOCKED_RECT lr;
				for (IDirect3DSurface8* x : { s, d })
				{
					x->LockRect(&lr, nullptr, 0);
					fillRandom(rng, lr.pBits, lr.Pitch, sourceRowPitch(sf, 64), sourceRowCount(sf, 64));
					x->UnlockRect();
				}
				const RECT rects[2] = { { 0, 0, 16, 8 }, { 20, 24, 64, 64 } };
				const POINT points[2] = { { 32, 4 }, { 0, 16 } };
				out.note(std::string("copy ") + (SUCCEEDED(api.dev->CopyRects(s, rects, 2, d, points)) ? "ok" : "failed"));
				out.note(std::string("copy all ") + (SUCCEEDED(api.dev->CopyRects(s, nullptr, 0, d, nullptr)) ? "ok" : "failed"));
				traceSurface(d, out);
				s->Release();
				d->Release();
			},
			real, ours);
	}

	// Buffers: managed static buffer written in ranges and read back; descriptions.
	compare("vertex- und indexpuffer",
		[](Api& api, Trace& out)
		{
			std::mt19937 rng(5);
			IDirect3DVertexBuffer8* vb = nullptr;
			api.dev->CreateVertexBuffer(1024, 0, D3DFVF_XYZ | D3DFVF_DIFFUSE, D3DPOOL_MANAGED, &vb);
			BYTE* data = nullptr;
			vb->Lock(0, 0, &data, 0);
			fillRandom(rng, data, 1024, 1024, 1);
			vb->Unlock();
			vb->Lock(256, 128, &data, 0);
			fillRandom(rng, data, 128, 128, 1);
			vb->Unlock();
			D3DVERTEXBUFFER_DESC vd;
			vb->GetDesc(&vd);
			out.note("vb size " + std::to_string(vd.Size) + " fvf " + std::to_string(vd.FVF) + " pool " + std::to_string(vd.Pool)
				+ " usage " + std::to_string(vd.Usage) + " type " + std::to_string(vb->GetType()));
			vb->Lock(0, 0, &data, D3DLOCK_READONLY);
			out.add(data, 1024);
			vb->Unlock();
			out.note("vb release " + std::to_string(vb->Release()));

			IDirect3DIndexBuffer8* ib = nullptr;
			api.dev->CreateIndexBuffer(600, 0, D3DFMT_INDEX16, D3DPOOL_MANAGED, &ib);
			ib->Lock(100, 200, &data, 0);
			fillRandom(rng, data, 200, 200, 1);
			ib->Unlock();
			D3DINDEXBUFFER_DESC id;
			ib->GetDesc(&id);
			out.note("ib size " + std::to_string(id.Size) + " fmt " + std::to_string(id.Format) + " type " + std::to_string(ib->GetType()));
			ib->Lock(100, 200, &data, D3DLOCK_READONLY);
			out.add(data, 200);
			ib->Unlock();
			out.note("ib release " + std::to_string(ib->Release()));
		},
		real, ours);

	// The state the device starts with, as DX8Wrapper reads it back.
	compare("grundzustand des geraets",
		[](Api& api, Trace& out)
		{
			// The documented render states (the Windows 10 runtime answers other numbers with
			// 0xBAADCAFE and rejects a few rare ones), without those that depend on how the
			// device was created (ZENABLE, SOFTWAREVERTEXPROCESSING) or on the caps (POINTSIZE_MAX).
			static const DWORD states[] = { 8, 9, 10, 14, 15, 16, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 34, 35, 36, 37, 38,
				40, 47, 48, 52, 53, 54, 55, 56, 57, 58, 59, 60, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 139, 140, 141,
				142, 143, 145, 146, 147, 148, 151, 152, 154, 156, 157, 158, 159, 160, 161, 162, 163, 164, 167, 168, 170, 171 };
			for (DWORD rs : states)
			{
				DWORD v = 0xDEADBEEF;
				const HRESULT hr = api.dev->GetRenderState(D3DRENDERSTATETYPE(rs), &v);
				out.note("rs " + std::to_string(rs) + (SUCCEEDED(hr) ? " = " + std::to_string(v) : " abgelehnt"));
			}
			for (DWORD s = 0; s < 8; ++s)
				for (DWORD ts = 1; ts <= 28; ++ts) // 12 does not exist (the runtime answers 0xBAADCAFE)
				{
					DWORD v = 0xDEADBEEF;
					if (ts != 12 && SUCCEEDED(api.dev->GetTextureStageState(s, D3DTEXTURESTAGESTATETYPE(ts), &v)))
						out.note("ts " + std::to_string(s) + "." + std::to_string(ts) + " = " + std::to_string(v));
				}
			D3DMATRIX m;
			api.dev->GetTransform(D3DTS_WORLD, &m);
			out.add(&m, sizeof(m));
			api.dev->GetTransform(D3DTS_TEXTURE3, &m);
			out.add(&m, sizeof(m));
		},
		real, ours);

	layer->Release();
}

//-----------------------------------------------------------------------------
// Full devices: back and depth buffer, render targets, Clear, Present, Reset
//-----------------------------------------------------------------------------

namespace
{

LRESULT CALLBACK deviceWindowProc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp)
{
	return DefWindowProcA(hwnd, msg, wp, lp);
}

HWND makeWindow(const char* title)
{
	WNDCLASSA wc = {};
	wc.lpfnWndProc = deviceWindowProc;
	wc.hInstance = GetModuleHandleA(nullptr);
	wc.lpszClassName = "Layer8Device";
	RegisterClassA(&wc);
	return CreateWindowA("Layer8Device", title, WS_OVERLAPPEDWINDOW, 0, 0, 200, 200, nullptr, nullptr, wc.hInstance, nullptr);
}

D3DPRESENT_PARAMETERS presentParameters(HWND hwnd, UINT width, UINT height)
{
	D3DPRESENT_PARAMETERS pp = {};
	pp.BackBufferWidth = width;
	pp.BackBufferHeight = height;
	pp.BackBufferFormat = D3DFMT_A8R8G8B8;
	pp.BackBufferCount = 1;
	pp.SwapEffect = D3DSWAPEFFECT_DISCARD;
	pp.hDeviceWindow = hwnd;
	pp.Windowed = TRUE;
	pp.EnableAutoDepthStencil = TRUE;
	pp.AutoDepthStencilFormat = D3DFMT_D24S8;
	pp.Flags = D3DPRESENTFLAG_LOCKABLE_BACKBUFFER;
	return pp;
}

std::string describe(IDirect3DSurface8* s)
{
	if (!s)
		return "keine";
	D3DSURFACE_DESC d = {};
	s->GetDesc(&d);
	return "fmt " + std::to_string(d.Format) + " " + std::to_string(d.Width) + "x" + std::to_string(d.Height) + " usage "
		+ std::to_string(d.Usage) + " pool " + std::to_string(d.Pool) + " ms " + std::to_string(d.MultiSampleType) + " type "
		+ std::to_string(d.Type) + " size " + std::to_string(d.Size);
}

std::string viewportOf(IDirect3DDevice8* dev)
{
	D3DVIEWPORT8 vp = {};
	dev->GetViewport(&vp);
	return "viewport " + std::to_string(vp.X) + "," + std::to_string(vp.Y) + " " + std::to_string(vp.Width) + "x"
		+ std::to_string(vp.Height) + " z " + std::to_string(vp.MinZ) + ".." + std::to_string(vp.MaxZ);
}

/// The engine's Read_Render_Target_Rect: CopyRects of the render target into an image surface.
void readTarget(IDirect3DDevice8* dev, const RECT& r, Trace& out)
{
	IDirect3DSurface8* target = nullptr;
	dev->GetRenderTarget(&target);
	D3DSURFACE_DESC d = {};
	target->GetDesc(&d);
	IDirect3DSurface8* image = nullptr;
	dev->CreateImageSurface(r.right - r.left, r.bottom - r.top, d.Format, &image);
	const POINT origin = { 0, 0 };
	out.note(std::string("copyrects ") + (SUCCEEDED(dev->CopyRects(target, &r, 1, image, &origin)) ? "ok" : "failed"));
	traceSurface(image, out);
	image->Release();
	target->Release();
}

/// A device sequence, run on both devices (each made fresh for it).
using DeviceSequence = std::function<void(IDirect3DDevice8*, HWND, Trace&)>;

void compareDevices(const std::string& name, IDirect3D8* real, IDirect3D8* ours, const DeviceSequence& seq)
{
	if (g_filt && name.find(g_filt) == std::string::npos)
		return;
	Trace traces[2];
	IDirect3D8* d3ds[2] = { real, ours };
	for (int i = 0; i < 2; ++i)
	{
		HWND hwnd = makeWindow(i == 0 ? "d3d8" : "d3d8on11");
		D3DPRESENT_PARAMETERS pp = presentParameters(hwnd, 64, 48);
		IDirect3DDevice8* dev = nullptr;
		const HRESULT hr = d3ds[i]->CreateDevice(D3DADAPTER_DEFAULT, D3DDEVTYPE_HAL, hwnd, D3DCREATE_SOFTWARE_VERTEXPROCESSING, &pp, &dev);
		traces[i].note(std::string("CreateDevice ") + (SUCCEEDED(hr) ? "ok" : "failed"));
		if (dev)
		{
			seq(dev, hwnd, traces[i]);
			dev->Release();
		}
		DestroyWindow(hwnd);
	}
	compareTraces(name, traces[0], traces[1]);
}

} // namespace

void runDeviceCases(const char* filter, int& cases, int& failed)
{
	g_filt = filter;
	g_casesL = &cases;
	g_failedL = &failed;
	IDirect3D8* real = Direct3DCreate8(D3D_SDK_VERSION);
	IDirect3D8* ours = d3d8on11::create(D3D_SDK_VERSION);
	if (!real || !ours)
	{
		std::printf("FEHLER Direct3D8 (%s)\n", real ? "d3d8on11" : "d3d8");
		++failed;
		return;
	}

	compareDevices("geraet: puffer und viewport", real, ours,
		[](IDirect3DDevice8* dev, HWND, Trace& out)
		{
			IDirect3DSurface8 *back = nullptr, *target = nullptr, *depth = nullptr;
			dev->GetBackBuffer(0, D3DBACKBUFFER_TYPE_MONO, &back);
			dev->GetRenderTarget(&target);
			dev->GetDepthStencilSurface(&depth);
			out.note("back " + describe(back));
			out.note("depth " + describe(depth));
			out.note(std::string("render target ist back buffer: ") + (back == target ? "ja" : "nein"));
			out.note(viewportOf(dev));
			D3DDISPLAYMODE mode = {};
			dev->GetDisplayMode(&mode);
			out.note("mode " + std::to_string(mode.Width) + "x" + std::to_string(mode.Height) + " fmt " + std::to_string(mode.Format));
			D3DCAPS8 caps = {};
			dev->GetDeviceCaps(&caps);
			out.note("caps stages " + std::to_string(caps.MaxTextureBlendStages) + " ps " + std::to_string(caps.PixelShaderVersion)
				+ " tex " + std::to_string(caps.MaxTextureWidth));
			back->Release();
			target->Release();
			depth->Release();
		});

	compareDevices("geraet: clear und lesen", real, ours,
		[](IDirect3DDevice8* dev, HWND, Trace& out)
		{
			out.note(std::string("clear ")
				+ (SUCCEEDED(dev->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER | D3DCLEAR_STENCIL, 0x80FF4020, 0.25f, 7))
						  ? "ok" : "failed"));
			readTarget(dev, { 0, 0, 64, 48 }, out);
			readTarget(dev, { 3, 5, 40, 30 }, out);
			IDirect3DSurface8* back = nullptr;
			dev->GetBackBuffer(0, D3DBACKBUFFER_TYPE_MONO, &back);
			traceSurface(back, out);
			back->Release();
			out.note(std::string("present ") + (SUCCEEDED(dev->Present(nullptr, nullptr, nullptr, nullptr)) ? "ok" : "failed"));
		});

	compareDevices("geraet: render-target-textur", real, ours,
		[](IDirect3DDevice8* dev, HWND, Trace& out)
		{
			IDirect3DSurface8 *back = nullptr, *depth = nullptr;
			dev->GetRenderTarget(&back);
			dev->GetDepthStencilSurface(&depth);
			IDirect3DTexture8* tex = nullptr;
			out.note(std::string("rt textur ")
				+ (SUCCEEDED(dev->CreateTexture(64, 48, 1, D3DUSAGE_RENDERTARGET, D3DFMT_A8R8G8B8, D3DPOOL_DEFAULT, &tex)) ? "ok" : "failed"));
			IDirect3DSurface8* level = nullptr;
			tex->GetSurfaceLevel(0, &level);
			out.note("level " + describe(level));
			D3DVIEWPORT8 part = { 4, 4, 20, 10, 0.0f, 1.0f };
			dev->SetViewport(&part);
			out.note(std::string("set target ") + (SUCCEEDED(dev->SetRenderTarget(level, depth)) ? "ok" : "failed"));
			out.note(viewportOf(dev));
			dev->Clear(0, nullptr, D3DCLEAR_TARGET, 0xFF102030, 1.0f, 0);
			readTarget(dev, { 0, 0, 64, 48 }, out);
			out.note(std::string("back ") + (SUCCEEDED(dev->SetRenderTarget(back, depth)) ? "ok" : "failed"));
			out.note(viewportOf(dev));
			dev->Clear(0, nullptr, D3DCLEAR_TARGET, 0x00FFFFFF, 1.0f, 0);
			readTarget(dev, { 10, 10, 12, 12 }, out);
			IDirect3DSurface8* none = nullptr;
			out.note(std::string("ohne tiefe ") + (SUCCEEDED(dev->SetRenderTarget(level, nullptr)) ? "ok" : "failed"));
			out.note(std::string("tiefe nach ohne: ") + (SUCCEEDED(dev->GetDepthStencilSurface(&none)) && none ? "da" : "keine"));
			if (none)
				none->Release();
			dev->SetRenderTarget(back, depth);
			level->Release();
			tex->Release();
			back->Release();
			depth->Release();
		});

	compareDevices("geraet: reset", real, ours,
		[](IDirect3DDevice8* dev, HWND hwnd, Trace& out)
		{
			dev->SetRenderState(D3DRS_LIGHTING, FALSE);
			dev->SetTextureStageState(0, D3DTSS_COLOROP, D3DTOP_ADD);
			D3DPRESENT_PARAMETERS pp = presentParameters(hwnd, 80, 60);
			out.note(std::string("reset ") + (SUCCEEDED(dev->Reset(&pp)) ? "ok" : "failed"));
			out.note("pp " + std::to_string(pp.BackBufferWidth) + "x" + std::to_string(pp.BackBufferHeight));
			IDirect3DSurface8* back = nullptr;
			dev->GetBackBuffer(0, D3DBACKBUFFER_TYPE_MONO, &back);
			out.note("back " + describe(back));
			back->Release();
			out.note(viewportOf(dev));
			DWORD v = 0;
			dev->GetRenderState(D3DRS_LIGHTING, &v);
			out.note("lighting " + std::to_string(v));
			dev->GetTextureStageState(0, D3DTSS_COLOROP, &v);
			out.note("colorop " + std::to_string(v));
			out.note(std::string("cooperative ") + (dev->TestCooperativeLevel() == D3D_OK ? "ok" : "lost"));
			dev->Clear(0, nullptr, D3DCLEAR_TARGET, 0xFF00FF00, 1.0f, 0);
			readTarget(dev, { 70, 50, 80, 60 }, out);
		});

	real->Release();
	ours->Release();
}
