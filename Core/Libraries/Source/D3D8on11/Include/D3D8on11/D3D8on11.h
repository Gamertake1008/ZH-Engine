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

// D3D8on11.h
// The Direct3D 8 interfaces the engine calls, implemented on Direct3D 11.
//
// The WW3D2 renderer (DX8Wrapper, the DX8 backend of Renderer, DX8Caps) talks to
// Direct3D 8 through about 75 methods of IDirect3D8, IDirect3DDevice8 and the resource
// interfaces, plus four D3DX texture functions. This library implements exactly those:
//
//  - resources on Render/DeviceResources and Render/BufferResource, with the Direct3D 8
//    lock semantics byte for byte;
//  - the device keeps the Direct3D 8 state and draws through Render/FixedFunctionRenderer;
//  - adapter, modes and caps come from the real Direct3D 8 runtime (no device is created
//    there), so the engine takes the same code paths as with Direct3D 8.
//
// The game built with RTS_RENDERER=DX11 uses this instead of d3d8.dll; its renderer code
// is the same as in the Direct3D 8 build.

#pragma once

#include <d3d8.h>

namespace rhi
{
class Device;
}

namespace d3d8on11
{

/// Direct3DCreate8 of this library (same signature): the IDirect3D8 whose devices draw
/// with Direct3D 11. nullptr if the Direct3D 8 runtime (asked for adapters and caps) is missing.
IDirect3D8* WINAPI create(UINT sdkVersion);

/// A device that has the resource methods only (textures, surfaces, buffers, CopyRects,
/// UpdateTexture), on an existing Direct3D 11 device: for tests that compare the
/// resource behaviour with Direct3D 8. Released like any device.
IDirect3DDevice8* createResourceDevice(rhi::Device& device);

// The D3DX 8 texture functions the engine uses, for devices and resources of this library.
// D3DXCreateTexture creates with the given size, format and level count (0 = full chain).
// Filters: D3DX_FILTER_NONE, _TRIANGLE, _BOX (D3DX_DEFAULT: triangle for loading, box for
// filtering), nothing else.
HRESULT createTexture(IDirect3DDevice8* device, UINT width, UINT height, UINT mipLevels, DWORD usage, D3DFORMAT format,
	D3DPOOL pool, IDirect3DTexture8** texture);
HRESULT loadSurfaceFromSurface(IDirect3DSurface8* dst, const RECT* dstRect, IDirect3DSurface8* src, const RECT* srcRect,
	DWORD filter);
HRESULT filterTexture(IDirect3DBaseTexture8* texture, UINT srcLevel, DWORD filter);

} // namespace d3d8on11
