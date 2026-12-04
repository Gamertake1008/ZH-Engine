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

// TextureFormat.cpp

#include "Render/TextureFormat.h"

#include <algorithm>
#include <bit>
#include <cmath>
#include <cstring>

namespace render
{

namespace
{

const TextureFormatInfo Formats[] = {
	// code               name         bytes compressed paletted alpha  bump
	{ d3dfmt::R8G8B8,   "R8G8B8",    3, false, false, false, false },
	{ d3dfmt::A8R8G8B8, "A8R8G8B8",  4, false, false, true,  false },
	{ d3dfmt::X8R8G8B8, "X8R8G8B8",  4, false, false, false, false },
	{ d3dfmt::R5G6B5,   "R5G6B5",    2, false, false, false, false },
	{ d3dfmt::X1R5G5B5, "X1R5G5B5",  2, false, false, false, false },
	{ d3dfmt::A1R5G5B5, "A1R5G5B5",  2, false, false, true,  false },
	{ d3dfmt::A4R4G4B4, "A4R4G4B4",  2, false, false, true,  false },
	{ d3dfmt::R3G3B2,   "R3G3B2",    1, false, false, false, false },
	{ d3dfmt::A8,       "A8",        1, false, false, true,  false },
	{ d3dfmt::A8R3G3B2, "A8R3G3B2",  2, false, false, true,  false },
	{ d3dfmt::X4R4G4B4, "X4R4G4B4",  2, false, false, false, false },
	{ d3dfmt::A8P8,     "A8P8",      2, false, true,  true,  false },
	{ d3dfmt::P8,       "P8",        1, false, true,  true,  false },
	{ d3dfmt::L8,       "L8",        1, false, false, false, false },
	{ d3dfmt::A8L8,     "A8L8",      2, false, false, true,  false },
	{ d3dfmt::A4L4,     "A4L4",      1, false, false, true,  false },
	{ d3dfmt::V8U8,     "V8U8",      2, false, false, false, true  },
	{ d3dfmt::L6V5U5,   "L6V5U5",    2, false, false, false, true  },
	{ d3dfmt::X8L8V8U8, "X8L8V8U8",  4, false, false, false, true  },
	{ d3dfmt::DXT1,     "DXT1",      8, true,  false, true,  false },
	{ d3dfmt::DXT2,     "DXT2",     16, true,  false, true,  false },
	{ d3dfmt::DXT3,     "DXT3",     16, true,  false, true,  false },
	{ d3dfmt::DXT4,     "DXT4",     16, true,  false, true,  false },
	{ d3dfmt::DXT5,     "DXT5",     16, true,  false, true,  false },
};

/// Bit replication: the exact 8-bit value of an n-bit unsigned normalized channel.
uint32_t expand(uint32_t value, uint32_t bits)
{
	return uint32_t(std::lround(double(value) * 255.0 / double((1u << bits) - 1)));
}

uint32_t bgra(uint32_t r, uint32_t g, uint32_t b, uint32_t a)
{
	return b | (g << 8) | (r << 16) | (a << 24);
}

uint16_t read16(const uint8_t* p)
{
	return uint16_t(p[0] | (p[1] << 8));
}

uint32_t read32(const uint8_t* p)
{
	return uint32_t(p[0]) | (uint32_t(p[1]) << 8) | (uint32_t(p[2]) << 16) | (uint32_t(p[3]) << 24);
}

void write32(uint8_t* p, uint32_t v)
{
	std::memcpy(p, &v, 4);
}

/// IEEE 754 binary16, round to nearest even. Inputs are in [-1, 1].
uint16_t toHalf(float f)
{
	const uint32_t x = std::bit_cast<uint32_t>(f);
	const uint32_t sign = (x >> 16) & 0x8000u;
	const uint32_t absBits = x & 0x7FFFFFFFu;
	if (absBits < 0x33000001u) // below half the smallest subnormal: zero
		return uint16_t(sign);
	int exponent = int(absBits >> 23) - 127;
	uint32_t mantissa = (absBits & 0x7FFFFFu) | 0x800000u;
	uint32_t shift;
	uint32_t halfExponent;
	if (exponent < -14) // subnormal half
	{
		shift = uint32_t(13 + (-14 - exponent));
		halfExponent = 0;
	}
	else
	{
		shift = 13;
		halfExponent = uint32_t(exponent + 15);
		mantissa &= 0x7FFFFFu;
	}
	uint32_t result = mantissa >> shift;
	const uint32_t remainder = mantissa & ((1u << shift) - 1);
	const uint32_t halfway = 1u << (shift - 1);
	if (remainder > halfway || (remainder == halfway && (result & 1)))
		++result;
	return uint16_t(sign | ((halfExponent << 10) + result));
}

/// Signed normalized value of an n-bit two's complement channel (Direct3D 10 rule: -2^(n-1) maps to -1).
float signedNorm(uint32_t raw, uint32_t bits)
{
	const int32_t shift = 32 - int32_t(bits);
	const int32_t value = int32_t(raw << shift) >> shift;
	const float maxValue = float((1u << (bits - 1)) - 1);
	return std::max(float(value) / maxValue, -1.0f);
}

uint32_t quantizeUnit(float v)
{
	return uint32_t(std::lround(std::clamp(v, 0.0f, 1.0f) * 255.0f));
}

uint32_t color565(uint16_t c)
{
	return bgra(expand((c >> 11) & 31, 5), expand((c >> 5) & 63, 6), expand(c & 31, 5), 255);
}

/// Decodes the colour part of a DXT block (8 bytes) into 16 BGRA texels.
/// threeColor: DXT1 rule (c0 <= c1 selects three colours plus transparent black).
void decodeColorBlock(const uint8_t* block, bool threeColor, uint32_t out[16])
{
	const uint16_t c0 = read16(block);
	const uint16_t c1 = read16(block + 2);
	const uint32_t e0 = color565(c0);
	const uint32_t e1 = color565(c1);
	auto channel = [](uint32_t c, int shift) { return (c >> shift) & 0xFF; };
	uint32_t palette[4] = { e0, e1, 0, 0 };
	if (!threeColor || c0 > c1)
	{
		uint32_t p2 = 0, p3 = 0;
		for (int s = 0; s < 24; s += 8)
		{
			p2 |= ((2 * channel(e0, s) + channel(e1, s) + 1) / 3) << s;
			p3 |= ((channel(e0, s) + 2 * channel(e1, s) + 1) / 3) << s;
		}
		palette[2] = p2 | 0xFF000000u;
		palette[3] = p3 | 0xFF000000u;
	}
	else
	{
		uint32_t p2 = 0;
		for (int s = 0; s < 24; s += 8)
			p2 |= ((channel(e0, s) + channel(e1, s) + 1) / 2) << s;
		palette[2] = p2 | 0xFF000000u;
		palette[3] = 0; // transparent black
	}
	const uint32_t indices = read32(block + 4);
	for (int i = 0; i < 16; ++i)
		out[i] = palette[(indices >> (2 * i)) & 3];
}

void decodeDxtBlock(uint32_t code, const uint8_t* block, uint32_t out[16])
{
	if (code == d3dfmt::DXT1)
	{
		decodeColorBlock(block, true, out);
		return;
	}
	decodeColorBlock(block + 8, false, out);
	if (code == d3dfmt::DXT2 || code == d3dfmt::DXT3)
	{
		for (int i = 0; i < 16; ++i)
		{
			const uint32_t a = (block[i / 2] >> ((i & 1) * 4)) & 15;
			out[i] = (out[i] & 0x00FFFFFFu) | ((a * 17) << 24);
		}
		return;
	}
	// DXT4 / DXT5: two 8-bit endpoints, 3-bit indices
	const uint32_t a0 = block[0];
	const uint32_t a1 = block[1];
	uint32_t alpha[8] = { a0, a1 };
	if (a0 > a1)
		for (uint32_t i = 1; i < 7; ++i)
			alpha[i + 1] = ((7 - i) * a0 + i * a1 + 3) / 7;
	else
	{
		for (uint32_t i = 1; i < 5; ++i)
			alpha[i + 1] = ((5 - i) * a0 + i * a1 + 2) / 5;
		alpha[6] = 0;
		alpha[7] = 255;
	}
	uint64_t bits = 0;
	for (int i = 0; i < 6; ++i)
		bits |= uint64_t(block[2 + i]) << (8 * i);
	for (int i = 0; i < 16; ++i)
		out[i] = (out[i] & 0x00FFFFFFu) | (alpha[(bits >> (3 * i)) & 7] << 24);
}

} // namespace

const TextureFormatInfo* textureFormatInfo(uint32_t code)
{
	for (const TextureFormatInfo& f : Formats)
		if (f.code == code)
			return &f;
	return nullptr;
}

const TextureFormatInfo* textureFormats(uint32_t& count)
{
	count = uint32_t(std::size(Formats));
	return Formats;
}

uint32_t sourceRowPitch(uint32_t code, uint32_t width)
{
	const TextureFormatInfo* f = textureFormatInfo(code);
	if (!f)
		return 0;
	return f->compressed ? std::max(1u, (width + 3) / 4) * f->bytes : width * f->bytes;
}

uint32_t sourceRowCount(uint32_t code, uint32_t height)
{
	const TextureFormatInfo* f = textureFormatInfo(code);
	if (!f)
		return 0;
	return f->compressed ? std::max(1u, (height + 3) / 4) : height;
}

TextureFormatSupport queryTextureFormatSupport(const rhi::Device& device)
{
	TextureFormatSupport s;
	s.blockCompression = device.isFormatSupported(rhi::Format::BC1_UNorm, rhi::BindFlags::ShaderResource)
		&& device.isFormatSupported(rhi::Format::BC2_UNorm, rhi::BindFlags::ShaderResource)
		&& device.isFormatSupported(rhi::Format::BC3_UNorm, rhi::BindFlags::ShaderResource);
	s.b5g6r5 = device.isFormatSupported(rhi::Format::B5G6R5_UNorm, rhi::BindFlags::ShaderResource);
	s.b5g5r5a1 = device.isFormatSupported(rhi::Format::B5G5R5A1_UNorm, rhi::BindFlags::ShaderResource);
	s.b4g4r4a4 = device.isFormatSupported(rhi::Format::B4G4R4A4_UNorm, rhi::BindFlags::ShaderResource);
	return s;
}

TextureStorage chooseTextureStorage(uint32_t code, uint32_t width, uint32_t height, const TextureFormatSupport& support)
{
	using rhi::Format;
	const TextureStorage expanded = { Format::B8G8R8A8_UNorm, TextureConversion::ToBGRA8 };
	const bool blockAligned = support.blockCompression && width % 4 == 0 && height % 4 == 0;
	switch (code)
	{
	case d3dfmt::A8R8G8B8: return { Format::B8G8R8A8_UNorm, TextureConversion::None };
	case d3dfmt::X8R8G8B8: return { Format::B8G8R8X8_UNorm, TextureConversion::None };
	case d3dfmt::R5G6B5:   return support.b5g6r5 ? TextureStorage{ Format::B5G6R5_UNorm, TextureConversion::None } : expanded;
	case d3dfmt::A1R5G5B5: return support.b5g5r5a1 ? TextureStorage{ Format::B5G5R5A1_UNorm, TextureConversion::None } : expanded;
	case d3dfmt::X1R5G5B5: return support.b5g5r5a1 ? TextureStorage{ Format::B5G5R5A1_UNorm, TextureConversion::SetAlpha } : expanded;
	case d3dfmt::A4R4G4B4: return support.b4g4r4a4 ? TextureStorage{ Format::B4G4R4A4_UNorm, TextureConversion::None } : expanded;
	case d3dfmt::X4R4G4B4: return support.b4g4r4a4 ? TextureStorage{ Format::B4G4R4A4_UNorm, TextureConversion::SetAlpha } : expanded;
	case d3dfmt::A8:       return { Format::A8_UNorm, TextureConversion::None };
	case d3dfmt::V8U8:
	case d3dfmt::L6V5U5:
	case d3dfmt::X8L8V8U8: return { Format::R16G16B16A16_Float, TextureConversion::ToRGBA16F };
	case d3dfmt::DXT1:     return blockAligned ? TextureStorage{ Format::BC1_UNorm, TextureConversion::None } : expanded;
	case d3dfmt::DXT2:
	case d3dfmt::DXT3:     return blockAligned ? TextureStorage{ Format::BC2_UNorm, TextureConversion::None } : expanded;
	case d3dfmt::DXT4:
	case d3dfmt::DXT5:     return blockAligned ? TextureStorage{ Format::BC3_UNorm, TextureConversion::None } : expanded;
	case d3dfmt::R8G8B8:
	case d3dfmt::R3G3B2:
	case d3dfmt::A8R3G3B2:
	case d3dfmt::A8P8:
	case d3dfmt::P8:
	case d3dfmt::L8:
	case d3dfmt::A8L8:
	case d3dfmt::A4L4:     return expanded;
	default:               return {};
	}
}

uint32_t decodeTexelBGRA8(uint32_t code, const uint8_t* t, const uint32_t* palette)
{
	switch (code)
	{
	case d3dfmt::R8G8B8:   return bgra(t[2], t[1], t[0], 255);
	case d3dfmt::A8R8G8B8: return read32(t);
	case d3dfmt::X8R8G8B8: return read32(t) | 0xFF000000u;
	case d3dfmt::R5G6B5:   return color565(read16(t));
	case d3dfmt::X1R5G5B5:
	case d3dfmt::A1R5G5B5:
	{
		const uint16_t c = read16(t);
		const uint32_t a = code == d3dfmt::X1R5G5B5 || (c & 0x8000) ? 255 : 0;
		return bgra(expand((c >> 10) & 31, 5), expand((c >> 5) & 31, 5), expand(c & 31, 5), a);
	}
	case d3dfmt::A4R4G4B4:
	case d3dfmt::X4R4G4B4:
	{
		const uint16_t c = read16(t);
		const uint32_t a = code == d3dfmt::X4R4G4B4 ? 255 : expand(c >> 12, 4);
		return bgra(expand((c >> 8) & 15, 4), expand((c >> 4) & 15, 4), expand(c & 15, 4), a);
	}
	case d3dfmt::R3G3B2:
	case d3dfmt::A8R3G3B2:
	{
		const uint32_t c = t[0];
		const uint32_t a = code == d3dfmt::A8R3G3B2 ? t[1] : 255;
		return bgra(expand(c >> 5, 3), expand((c >> 2) & 7, 3), expand(c & 3, 2), a);
	}
	case d3dfmt::A8:       return uint32_t(t[0]) << 24;
	case d3dfmt::P8:       return palette ? palette[t[0]] : 0xFF000000u;
	case d3dfmt::A8P8:     return ((palette ? palette[t[0]] : 0) & 0x00FFFFFFu) | (uint32_t(t[1]) << 24);
	case d3dfmt::L8:       return bgra(t[0], t[0], t[0], 255);
	case d3dfmt::A8L8:     return bgra(t[0], t[0], t[0], t[1]);
	case d3dfmt::A4L4:
	{
		const uint32_t l = expand(t[0] & 15, 4);
		return bgra(l, l, l, expand(t[0] >> 4, 4));
	}
	case d3dfmt::V8U8:
	case d3dfmt::L6V5U5:
	case d3dfmt::X8L8V8U8:
	{
		// As a colour Direct3D 8 delivers (du, dv, L) clamped to [0, 1]; V8U8 has blue = 1.
		uint32_t du, dv, l;
		if (code == d3dfmt::L6V5U5)
		{
			const uint16_t c = read16(t);
			du = quantizeUnit(signedNorm(c & 31, 5));
			dv = quantizeUnit(signedNorm((c >> 5) & 31, 5));
			l = expand(c >> 10, 6);
		}
		else
		{
			du = quantizeUnit(signedNorm(t[0], 8));
			dv = quantizeUnit(signedNorm(t[1], 8));
			l = code == d3dfmt::V8U8 ? 255 : t[2];
		}
		return bgra(du, dv, l, 255);
	}
	default:               return 0;
	}
}

void convertTextureLevel(uint32_t code, const TextureStorage& storage, const void* srcData, uint32_t srcPitch,
	void* dstData, uint32_t dstPitch, uint32_t width, uint32_t height, const uint32_t* palette)
{
	const TextureFormatInfo* info = textureFormatInfo(code);
	if (!info)
		return;
	const uint8_t* src = static_cast<const uint8_t*>(srcData);
	uint8_t* dst = static_cast<uint8_t*>(dstData);

	switch (storage.conversion)
	{
	case TextureConversion::None:
	{
		const uint32_t rowBytes = sourceRowPitch(code, width);
		const uint32_t rows = sourceRowCount(code, height);
		for (uint32_t y = 0; y < rows; ++y)
			std::memcpy(dst + size_t(y) * dstPitch, src + size_t(y) * srcPitch, rowBytes);
		return;
	}
	case TextureConversion::SetAlpha:
	{
		const uint16_t alphaBits = code == d3dfmt::X1R5G5B5 ? 0x8000 : 0xF000;
		for (uint32_t y = 0; y < height; ++y)
			for (uint32_t x = 0; x < width; ++x)
			{
				const uint16_t v = uint16_t(read16(src + size_t(y) * srcPitch + x * 2) | alphaBits);
				std::memcpy(dst + size_t(y) * dstPitch + x * 2, &v, 2);
			}
		return;
	}
	case TextureConversion::ToRGBA16F:
	{
		for (uint32_t y = 0; y < height; ++y)
			for (uint32_t x = 0; x < width; ++x)
			{
				float du, dv, l;
				if (code == d3dfmt::V8U8) // byte 0 = U, 1 = V; Direct3D 8 samples blue = 1
				{
					const uint8_t* t = src + size_t(y) * srcPitch + x * 2;
					du = signedNorm(t[0], 8);
					dv = signedNorm(t[1], 8);
					l = 1.0f;
				}
				else if (code == d3dfmt::L6V5U5)
				{
					const uint16_t c = read16(src + size_t(y) * srcPitch + x * 2);
					du = signedNorm(c & 31, 5);
					dv = signedNorm((c >> 5) & 31, 5);
					l = float(c >> 10) / 63.0f;
				}
				else // X8L8V8U8: byte 0 = U, 1 = V, 2 = L
				{
					const uint8_t* t = src + size_t(y) * srcPitch + x * 4;
					du = signedNorm(t[0], 8);
					dv = signedNorm(t[1], 8);
					l = float(t[2]) / 255.0f;
				}
				const uint16_t h[4] = { toHalf(du), toHalf(dv), toHalf(l), toHalf(1.0f) };
				std::memcpy(dst + size_t(y) * dstPitch + x * 8, h, 8);
			}
		return;
	}
	case TextureConversion::ToBGRA8:
	{
		if (info->compressed)
		{
			const uint32_t blocksX = std::max(1u, (width + 3) / 4);
			const uint32_t blocksY = std::max(1u, (height + 3) / 4);
			for (uint32_t by = 0; by < blocksY; ++by)
				for (uint32_t bx = 0; bx < blocksX; ++bx)
				{
					uint32_t texels[16];
					decodeDxtBlock(code, src + size_t(by) * srcPitch + size_t(bx) * info->bytes, texels);
					for (uint32_t i = 0; i < 16; ++i)
					{
						const uint32_t x = bx * 4 + (i & 3);
						const uint32_t y = by * 4 + (i >> 2);
						if (x < width && y < height)
							write32(dst + size_t(y) * dstPitch + x * 4, texels[i]);
					}
				}
			return;
		}
		for (uint32_t y = 0; y < height; ++y)
			for (uint32_t x = 0; x < width; ++x)
				write32(dst + size_t(y) * dstPitch + x * 4, decodeTexelBGRA8(code, src + size_t(y) * srcPitch + size_t(x) * info->bytes, palette));
		return;
	}
	}
}

} // namespace render
