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

// SurfaceOps.h
// The D3DX 8 image operations the engine relies on, on the CPU, with the same results:
//
//  - D3DXLoadSurfaceFromSurface: copy a rectangle into another surface, converting the
//    format (DXT sources are decoded) and scaling with a box / triangle filter
//    (SurfaceClass::Copy across formats, Stretch_Copy, TextureClass from a surface);
//  - D3DXFilterTexture with D3DX_FILTER_BOX: rebuild the mip levels from the top one
//    (terrain and tree texture atlases).
//
// Surfaces are system memory images in a Direct3D 8 format (Render/TextureFormat.h).
// The tool surfaceopstest compares every operation with real D3DX 8 byte for byte.

#pragma once

#include <cstdint>
#include <span>

namespace render
{

enum class SurfaceFilter : uint8_t
{
	None,     ///< D3DX_FILTER_NONE: nearest texel
	Box,      ///< D3DX_FILTER_BOX
	Triangle, ///< D3DX_FILTER_TRIANGLE
};

/// A whole surface (or mip level) in memory.
struct SurfaceView
{
	uint32_t format = 0; ///< D3DFORMAT
	void* bits = nullptr;
	uint32_t pitch = 0;  ///< bytes per row (per block row for DXT)
	uint32_t width = 0;
	uint32_t height = 0;
};

struct SurfaceRect
{
	uint32_t left = 0, top = 0, right = 0, bottom = 0;
};

/// True if loadSurface can read / write the format.
bool surfaceOpsCanRead(uint32_t format);
bool surfaceOpsCanWrite(uint32_t format);

/// D3DXLoadSurfaceFromSurface(dst, nullptr, dstRect, src, nullptr, srcRect, filter, 0).
/// nullptr rectangles mean the whole surface. Returns false for formats it cannot handle.
bool loadSurface(const SurfaceView& dst, const SurfaceRect* dstRect, const SurfaceView& src, const SurfaceRect* srcRect,
	SurfaceFilter filter);

/// D3DXFilterTexture(texture, nullptr, 0, filter): levels[1..] are rebuilt from levels[0]
/// (each from the one above it).
bool filterMipChain(std::span<const SurfaceView> levels, SurfaceFilter filter);

} // namespace render
