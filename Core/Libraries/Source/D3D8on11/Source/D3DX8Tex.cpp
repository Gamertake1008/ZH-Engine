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

// D3DX8Tex.cpp
// The D3DX 8 texture functions the engine uses, on the objects of this library.

#include "Device8.h"

#include <d3dx8tex.h>

namespace d3d8on11
{

namespace
{

bool surfaceFilter(DWORD filter, bool loading, render::SurfaceFilter& out)
{
	if (filter == D3DX_DEFAULT)
		filter = loading ? D3DX_FILTER_TRIANGLE : D3DX_FILTER_BOX;
	switch (filter & 0xFF)
	{
	case D3DX_FILTER_NONE:     out = render::SurfaceFilter::None; return true;
	case D3DX_FILTER_TRIANGLE: out = render::SurfaceFilter::Triangle; return true;
	case D3DX_FILTER_BOX:      out = render::SurfaceFilter::Box; return true;
	default:                   return false;
	}
}

} // namespace

HRESULT createTexture(IDirect3DDevice8* device, UINT width, UINT height, UINT mipLevels, DWORD usage, D3DFORMAT format,
	D3DPOOL pool, IDirect3DTexture8** texture)
{
	if (!device)
		return D3DERR_INVALIDCALL;
	return device->CreateTexture(width, height, mipLevels, usage, format, pool, texture);
}

HRESULT loadSurfaceFromSurface(IDirect3DSurface8* dst, const RECT* dstRect, IDirect3DSurface8* src, const RECT* srcRect,
	DWORD filter)
{
	render::SurfaceFilter f;
	if (!dst || !src || !surfaceFilter(filter, true, f))
		return D3DERR_INVALIDCALL;
	render::Surface& d = *static_cast<Surface8*>(dst)->surface();
	render::Surface& s = *static_cast<Surface8*>(src)->surface();
	const render::SurfaceRect dr = dstRect ? surfaceRect(*dstRect) : render::SurfaceRect{ 0, 0, d.width(), d.height() };
	const render::SurfaceRect sr = srcRect ? surfaceRect(*srcRect) : render::SurfaceRect{ 0, 0, s.width(), s.height() };
	return render::loadSurfaceFromSurface(d, dr, s, sr, f) ? D3D_OK : D3DERR_INVALIDCALL;
}

HRESULT filterTexture(IDirect3DBaseTexture8* texture, UINT srcLevel, DWORD filter)
{
	render::SurfaceFilter f;
	render::Texture* t = textureOf(texture);
	if (!t || srcLevel != 0 || !surfaceFilter(filter, false, f) || f != render::SurfaceFilter::Box)
		return D3DERR_INVALIDCALL;
	return render::generateMipLevels(*t) ? D3D_OK : D3DERR_INVALIDCALL;
}

} // namespace d3d8on11
