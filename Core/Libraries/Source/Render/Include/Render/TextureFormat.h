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

// TextureFormat.h
// The texture formats of the engine are Direct3D 8 formats (WW3DFormat maps 1:1 to
// D3DFORMAT, see WW3D2/formconv.cpp). This module describes their memory layout
// and decides how a texture of such a format is stored in Direct3D 11:
//
//  - formats with an exact DXGI equivalent are uploaded unchanged
//    (A8R8G8B8, X8R8G8B8, R5G6B5, A1R5G5B5, A4R4G4B4, A8, DXT1..5);
//  - X formats keep their layout, the unused bits are set so DXGI reads alpha = 1
//    (X1R5G5B5, X4R4G4B4);
//  - formats DXGI does not have are expanded on upload into one that samples to the
//    same values Direct3D 8 delivers (L8 -> (L,L,L,1), A8L8, A4L4, R8G8B8, R3G3B2,
//    A8R3G3B2, P8, A8P8 -> B8G8R8A8; V8U8, L6V5U5, X8L8V8U8 -> RGBA16F with signed
//    du/dv, because Direct3D 8 samples V8U8 with blue = 1 where R8G8_SNORM gives 0);
//  - 16-bit formats fall back to B8G8R8A8 on drivers without DXGI 1.2 support for them,
//    DXT textures whose top level is not a multiple of 4 (Direct3D 11 requires that)
//    are decoded to B8G8R8A8.
//
// Every texture therefore samples like it did on Direct3D 8 without format-specific
// shader code.

#pragma once

#include "RHI/RHI.h"

#include <cstdint>

namespace render
{

/// D3DFORMAT values (d3d8types.h), so callers need no Direct3D headers.
namespace d3dfmt
{
constexpr uint32_t fourCC(char a, char b, char c, char d)
{
	return uint32_t(uint8_t(a)) | (uint32_t(uint8_t(b)) << 8) | (uint32_t(uint8_t(c)) << 16) | (uint32_t(uint8_t(d)) << 24);
}
constexpr uint32_t R8G8B8 = 20;
constexpr uint32_t A8R8G8B8 = 21;
constexpr uint32_t X8R8G8B8 = 22;
constexpr uint32_t R5G6B5 = 23;
constexpr uint32_t X1R5G5B5 = 24;
constexpr uint32_t A1R5G5B5 = 25;
constexpr uint32_t A4R4G4B4 = 26;
constexpr uint32_t R3G3B2 = 27;
constexpr uint32_t A8 = 28;
constexpr uint32_t A8R3G3B2 = 29;
constexpr uint32_t X4R4G4B4 = 30;
constexpr uint32_t A8P8 = 40;
constexpr uint32_t P8 = 41;
constexpr uint32_t L8 = 50;
constexpr uint32_t A8L8 = 51;
constexpr uint32_t A4L4 = 52;
constexpr uint32_t V8U8 = 60;
constexpr uint32_t L6V5U5 = 61;
constexpr uint32_t X8L8V8U8 = 62;
constexpr uint32_t DXT1 = fourCC('D', 'X', 'T', '1');
constexpr uint32_t DXT2 = fourCC('D', 'X', 'T', '2');
constexpr uint32_t DXT3 = fourCC('D', 'X', 'T', '3');
constexpr uint32_t DXT4 = fourCC('D', 'X', 'T', '4');
constexpr uint32_t DXT5 = fourCC('D', 'X', 'T', '5');
} // namespace d3dfmt

/// Memory layout of a Direct3D 8 texture format.
struct TextureFormatInfo
{
	uint32_t code = 0;
	const char* name = "";
	uint32_t bytes = 0;       ///< per texel, or per 4x4 block for compressed formats
	bool compressed = false;  ///< DXT1..5
	bool paletted = false;    ///< P8, A8P8
	bool hasAlpha = false;
	bool bumpMap = false;     ///< signed du/dv formats
};

/// Returns nullptr for formats the engine does not use as textures.
const TextureFormatInfo* textureFormatInfo(uint32_t code);

/// All formats textureFormatInfo knows, in WW3DFormat order.
const TextureFormatInfo* textureFormats(uint32_t& count);

/// Bytes of one tightly packed row (block row for DXT) of the source format.
uint32_t sourceRowPitch(uint32_t code, uint32_t width);
/// Rows (block rows for DXT) of a mip level.
uint32_t sourceRowCount(uint32_t code, uint32_t height);

enum class TextureConversion : uint8_t
{
	None,        ///< rows are copied unchanged
	SetAlpha,    ///< X formats: same layout, unused bits set to one
	ToBGRA8,     ///< decoded per texel into B8G8R8A8
	ToRGBA16F,   ///< bump formats: (du, dv, L, 1) as half floats, L = 1 for V8U8
};

/// How a texture of a Direct3D 8 format lives in Direct3D 11.
struct TextureStorage
{
	rhi::Format format = rhi::Format::Unknown;
	TextureConversion conversion = TextureConversion::None;
};

/// Which optional DXGI formats the device supports (DXGI 1.2 16-bit formats; block
/// compression is part of every Direct3D 11 device, the flag exists for the fallback test).
struct TextureFormatSupport
{
	bool blockCompression = false;
	bool b5g6r5 = false;
	bool b5g5r5a1 = false;
	bool b4g4r4a4 = false;
};
TextureFormatSupport queryTextureFormatSupport(const rhi::Device& device);

/// Storage for a texture whose top mip level is width x height. Unknown codes return Format::Unknown.
TextureStorage chooseTextureStorage(uint32_t code, uint32_t width, uint32_t height, const TextureFormatSupport& support);

/// Converts one mip level from the source format into the storage format.
/// palette: 256 D3DCOLOR (A8R8G8B8) entries for P8 / A8P8, ignored otherwise.
/// For DXT sources decoded to BGRA8, width and height are the texel size of the level.
void convertTextureLevel(uint32_t code, const TextureStorage& storage, const void* src, uint32_t srcPitch,
	void* dst, uint32_t dstPitch, uint32_t width, uint32_t height, const uint32_t* palette = nullptr);

/// Decodes one texel of a non-compressed source format to B8G8R8A8: the colour Direct3D 8
/// samples from it (bump formats: du, dv clamped to [0, 1], used only as a reference).
uint32_t decodeTexelBGRA8(uint32_t code, const uint8_t* texel, const uint32_t* palette);

} // namespace render
