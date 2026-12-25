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

// SurfaceOps.cpp
// Texels are read into float RGBA, filtered and written back, as D3DX 8 does.

#include "Render/SurfaceOps.h"
#include "Render/TextureFormat.h"

#include <algorithm>
#include <cmath>
#include <cstring>
#include <vector>

namespace render
{

namespace
{

struct Color
{
	float r = 0, g = 0, b = 0, a = 1;
};

/// Bits of a channel: position and width.
struct Channel
{
	uint32_t shift = 0, bits = 0;
};

struct PackedLayout
{
	uint32_t bytes = 0;
	Channel r, g, b, a; ///< bits 0 = not stored (alpha reads 1, colour reads 0)
	bool luminance = false; ///< r holds L, g and b copy it
};

bool packedLayout(uint32_t format, PackedLayout& l)
{
	using namespace d3dfmt;
	switch (format)
	{
	case A8R8G8B8: l = { 4, { 16, 8 }, { 8, 8 }, { 0, 8 }, { 24, 8 } }; return true;
	case X8R8G8B8: l = { 4, { 16, 8 }, { 8, 8 }, { 0, 8 }, {} }; return true;
	case R8G8B8: l = { 3, { 16, 8 }, { 8, 8 }, { 0, 8 }, {} }; return true;
	case R5G6B5: l = { 2, { 11, 5 }, { 5, 6 }, { 0, 5 }, {} }; return true;
	case X1R5G5B5: l = { 2, { 10, 5 }, { 5, 5 }, { 0, 5 }, {} }; return true;
	case A1R5G5B5: l = { 2, { 10, 5 }, { 5, 5 }, { 0, 5 }, { 15, 1 } }; return true;
	case A4R4G4B4: l = { 2, { 8, 4 }, { 4, 4 }, { 0, 4 }, { 12, 4 } }; return true;
	case X4R4G4B4: l = { 2, { 8, 4 }, { 4, 4 }, { 0, 4 }, {} }; return true;
	case R3G3B2: l = { 1, { 5, 3 }, { 2, 3 }, { 0, 2 }, {} }; return true;
	case A8R3G3B2: l = { 2, { 5, 3 }, { 2, 3 }, { 0, 2 }, { 8, 8 } }; return true;
	case A8: l = { 1, {}, {}, {}, { 0, 8 } }; return true;
	case L8: l = { 1, { 0, 8 }, {}, {}, {} }; l.luminance = true; return true;
	case A8L8: l = { 2, { 0, 8 }, {}, {}, { 8, 8 } }; l.luminance = true; return true;
	case A4L4: l = { 1, { 0, 4 }, {}, {}, { 4, 4 } }; l.luminance = true; return true;
	default: return false;
	}
}

bool isDxt(uint32_t format)
{
	using namespace d3dfmt;
	return format == DXT1 || format == DXT2 || format == DXT3 || format == DXT4 || format == DXT5;
}

uint32_t readBits(const uint8_t* p, uint32_t bytes)
{
	uint32_t v = 0;
	std::memcpy(&v, p, bytes);
	return v;
}

// D3DX reads a channel as v * (1 / max) in float and writes floor(f * max + 0.5)
// without rounding the product to float (x87). Measured with surfaceopstest -probe.
float toFloat(uint32_t v, uint32_t max)
{
	return float(v) * (1.0f / float(max));
}

uint32_t fromFloat(float f, uint32_t max)
{
	f = std::clamp(f, 0.0f, 1.0f);
	return uint32_t(std::floor(double(f) * double(max) + 0.5));
}

float unpack(uint32_t value, Channel c)
{
	const uint32_t max = (1u << c.bits) - 1;
	return toFloat((value >> c.shift) & max, max);
}

uint32_t pack(float f, Channel c)
{
	if (c.bits == 0)
		return 0;
	return fromFloat(f, (1u << c.bits) - 1) << c.shift;
}

Color readPacked(const PackedLayout& l, const uint8_t* p)
{
	const uint32_t v = readBits(p, l.bytes);
	Color c;
	if (l.luminance)
	{
		c.r = c.g = c.b = unpack(v, l.r);
	}
	else
	{
		c.r = l.r.bits ? unpack(v, l.r) : 0.0f;
		c.g = l.g.bits ? unpack(v, l.g) : 0.0f;
		c.b = l.b.bits ? unpack(v, l.b) : 0.0f;
	}
	c.a = l.a.bits ? unpack(v, l.a) : 1.0f;
	return c;
}

void writePacked(const PackedLayout& l, uint8_t* p, const Color& c)
{
	uint32_t v = 0;
	if (l.luminance)
	{
		// D3DX: luminance from RGB with the Rec. 601 weights.
		v |= pack(c.r * 0.2125f + c.g * 0.7154f + c.b * 0.0721f, l.r);
	}
	else
	{
		v |= pack(c.r, l.r) | pack(c.g, l.g) | pack(c.b, l.b);
	}
	if (l.a.bits)
		v |= pack(c.a, l.a); // X formats: D3DX leaves the unused bits zero
	std::memcpy(p, &v, l.bytes);
}

Color color565(uint16_t v)
{
	Color c;
	c.r = toFloat((v >> 11) & 31, 31);
	c.g = toFloat((v >> 5) & 63, 63);
	c.b = toFloat(v & 31, 31);
	c.a = 1.0f;
	return c;
}

/// x + (y - x) * t in float, as D3DX interpolates the DXT palette.
Color lerp(const Color& x, const Color& y, float t)
{
	return { x.r + (y.r - x.r) * t, x.g + (y.g - x.g) * t, x.b + (y.b - x.b) * t, 1.0f };
}

/// Decodes a 4x4 block into out[16].
void decodeBlock(uint32_t format, const uint8_t* block, Color out[16])
{
	using namespace d3dfmt;
	const uint8_t* colorBlock = format == DXT1 ? block : block + 8;
	const uint16_t c0 = uint16_t(colorBlock[0] | (colorBlock[1] << 8));
	const uint16_t c1 = uint16_t(colorBlock[2] | (colorBlock[3] << 8));
	Color palette[4];
	palette[0] = color565(c0);
	palette[1] = color565(c1);
	// D3DX decodes the colour block of every DXT format like DXT1 (three colours and
	// black when c0 <= c1).
	if (c0 > c1)
	{
		palette[2] = lerp(palette[0], palette[1], 1.0f / 3.0f);
		palette[3] = lerp(palette[0], palette[1], 2.0f / 3.0f);
	}
	else
	{
		palette[2] = lerp(palette[0], palette[1], 0.5f);
		palette[3] = { 0, 0, 0, 0 };
	}
	const uint32_t indices = readBits(colorBlock + 4, 4);
	for (int i = 0; i < 16; ++i)
		out[i] = palette[(indices >> (2 * i)) & 3];

	if (format == DXT2 || format == DXT3)
	{
		for (int i = 0; i < 16; ++i)
			out[i].a = toFloat((block[i / 2] >> (4 * (i & 1))) & 15, 15);
	}
	else if (format == DXT4 || format == DXT5)
	{
		const float a0 = toFloat(block[0], 255), a1 = toFloat(block[1], 255);
		float alpha[8] = { a0, a1 };
		if (block[0] > block[1])
		{
			for (int i = 1; i < 7; ++i)
				alpha[i + 1] = a0 + (a1 - a0) * (float(i) / 7.0f);
		}
		else
		{
			for (int i = 1; i < 5; ++i)
				alpha[i + 1] = a0 + (a1 - a0) * (float(i) / 5.0f);
			alpha[6] = 0.0f;
			alpha[7] = 1.0f;
		}
		uint64_t bits = 0;
		std::memcpy(&bits, block + 2, 6);
		for (int i = 0; i < 16; ++i)
			out[i].a = alpha[(bits >> (3 * i)) & 7];
	}
	if (format == DXT2 || format == DXT4)
	{
		// premultiplied: D3DX returns the colour divided by alpha
		for (int i = 0; i < 16; ++i)
		{
			if (out[i].a > 0.0f)
			{
				out[i].r = std::min(out[i].r / out[i].a, 1.0f);
				out[i].g = std::min(out[i].g / out[i].a, 1.0f);
				out[i].b = std::min(out[i].b / out[i].a, 1.0f);
			}
		}
	}
}

/// A surface decoded to float RGBA (only the rectangle that is used).
struct Image
{
	uint32_t width = 0, height = 0;
	std::vector<Color> texels;
	Color& at(uint32_t x, uint32_t y) { return texels[size_t(y) * width + x]; }
	const Color& at(uint32_t x, uint32_t y) const { return texels[size_t(y) * width + x]; }
};

bool decode(const SurfaceView& src, const SurfaceRect& rect, Image& image)
{
	image.width = rect.right - rect.left;
	image.height = rect.bottom - rect.top;
	image.texels.assign(size_t(image.width) * image.height, Color());
	const uint8_t* base = static_cast<const uint8_t*>(src.bits);
	if (isDxt(src.format))
	{
		const uint32_t blockBytes = src.format == d3dfmt::DXT1 ? 8 : 16;
		// each block once, and of it the texels inside the rectangle
		for (uint32_t by = uint32_t(rect.top) / 4; by * 4 < uint32_t(rect.bottom); ++by)
		{
			const uint32_t top = std::max(by * 4, uint32_t(rect.top)), bottom = std::min(by * 4 + 4, uint32_t(rect.bottom));
			for (uint32_t bx = uint32_t(rect.left) / 4; bx * 4 < uint32_t(rect.right); ++bx)
			{
				const uint32_t left = std::max(bx * 4, uint32_t(rect.left)), right = std::min(bx * 4 + 4, uint32_t(rect.right));
				Color block[16];
				decodeBlock(src.format, base + size_t(by) * src.pitch + size_t(bx) * blockBytes, block);
				for (uint32_t sy = top; sy < bottom; ++sy)
				{
					for (uint32_t sx = left; sx < right; ++sx)
						image.at(sx - rect.left, sy - rect.top) = block[(sy & 3) * 4 + (sx & 3)];
				}
			}
		}
		return true;
	}
	PackedLayout l;
	if (!packedLayout(src.format, l))
		return false;
	for (uint32_t y = 0; y < image.height; ++y)
	{
		const uint8_t* row = base + size_t(rect.top + y) * src.pitch + size_t(rect.left) * l.bytes;
		for (uint32_t x = 0; x < image.width; ++x)
			image.at(x, y) = readPacked(l, row + size_t(x) * l.bytes);
	}
	return true;
}

bool encode(const SurfaceView& dst, const SurfaceRect& rect, const Image& image)
{
	PackedLayout l;
	if (!packedLayout(dst.format, l))
		return false;
	uint8_t* base = static_cast<uint8_t*>(dst.bits);
	for (uint32_t y = 0; y < image.height; ++y)
	{
		uint8_t* row = base + size_t(rect.top + y) * dst.pitch + size_t(rect.left) * l.bytes;
		for (uint32_t x = 0; x < image.width; ++x)
			writePacked(l, row + size_t(x) * l.bytes, image.at(x, y));
	}
	return true;
}

/// Scales src to width x height.
Image resample(const Image& src, uint32_t width, uint32_t height, SurfaceFilter filter)
{
	if (src.width == width && src.height == height)
		return src;
	Image out;
	out.width = width;
	out.height = height;
	out.texels.resize(size_t(width) * height);
	if (filter == SurfaceFilter::Triangle && src.width == width * 2 && src.height == height * 2)
	{
		// D3DX: tent 1 7 7 1 / 16 per axis around the two source texels, wrapping at the
		// edges; the 16 products are added in the order of the source texels in memory.
		static const float w[4] = { 1.0f / 16.0f, 7.0f / 16.0f, 7.0f / 16.0f, 1.0f / 16.0f };
		struct Tap
		{
			uint32_t sx, sy;
			float k;
		};
		for (uint32_t y = 0; y < height; ++y)
		{
			for (uint32_t x = 0; x < width; ++x)
			{
				Tap taps[16];
				int n = 0;
				for (int j = 0; j < 4; ++j)
				{
					const uint32_t sy = uint32_t((int(y * 2) - 1 + j + int(src.height)) % int(src.height));
					for (int i = 0; i < 4; ++i)
					{
						const uint32_t sx = uint32_t((int(x * 2) - 1 + i + int(src.width)) % int(src.width));
						taps[n++] = { sx, sy, w[i] * w[j] };
					}
				}
				std::sort(taps, taps + 16, [](const Tap& a, const Tap& b) { return a.sy != b.sy ? a.sy < b.sy : a.sx < b.sx; });
				Color sum{ 0, 0, 0, 0 };
				for (const Tap& t : taps)
				{
					const Color& c = src.at(t.sx, t.sy);
					sum.r += t.k * c.r;
					sum.g += t.k * c.g;
					sum.b += t.k * c.b;
					sum.a += t.k * c.a;
				}
				out.at(x, y) = sum;
			}
		}
		return out;
	}
	const bool halve = (src.width == width * 2 || (src.width == 1 && width == 1)) && (src.height == height * 2 || (src.height == 1 && height == 1));
	if (filter != SurfaceFilter::None && halve)
	{
		const uint32_t fx = src.width / width, fy = src.height / height;
		const float scale = 1.0f / float(fx * fy);
		for (uint32_t y = 0; y < height; ++y)
		{
			for (uint32_t x = 0; x < width; ++x)
			{
				Color sum{ 0, 0, 0, 0 };
				for (uint32_t j = 0; j < fy; ++j)
				{
					for (uint32_t i = 0; i < fx; ++i)
					{
						const Color& c = src.at(x * fx + i, y * fy + j);
						sum.r += c.r;
						sum.g += c.g;
						sum.b += c.b;
						sum.a += c.a;
					}
				}
				out.at(x, y) = { sum.r * scale, sum.g * scale, sum.b * scale, sum.a * scale };
			}
		}
		return out;
	}
	// nearest texel (also the fallback for ratios the engine does not use)
	for (uint32_t y = 0; y < height; ++y)
	{
		const uint32_t sy = std::min(src.height - 1, uint32_t((uint64_t(y) * src.height) / height));
		for (uint32_t x = 0; x < width; ++x)
		{
			const uint32_t sx = std::min(src.width - 1, uint32_t((uint64_t(x) * src.width) / width));
			out.at(x, y) = src.at(sx, sy);
		}
	}
	return out;
}

/// The destination rectangle is half the source in both directions. Levels of one texel
/// height or width take the float path in D3DX as well (X bits come out 0 there).
bool halves(const SurfaceRect& s, const SurfaceRect& d)
{
	const uint32_t sw = s.right - s.left, sh = s.bottom - s.top, dw = d.right - d.left, dh = d.bottom - d.top;
	return sw == dw * 2 && sh == dh * 2;
}

/// D3DX box filter between surfaces of one format: every channel is averaged as an
/// integer in its own bit depth, (a + b + c + d + 2) >> 2.
/// The unused byte of X8R8G8B8 is averaged like a channel (X1 / X4 bits come out 0).
void boxHalve(const SurfaceView& dst, const SurfaceRect& d, const SurfaceView& src, const SurfaceRect& s)
{
	PackedLayout l;
	using namespace d3dfmt;
	packedLayout(src.format == X8R8G8B8 ? A8R8G8B8 : src.format, l);
	const uint32_t fx = (s.right - s.left) / (d.right - d.left), fy = (s.bottom - s.top) / (d.bottom - d.top);
	const uint32_t taps = fx * fy;
	const Channel channels[4] = { l.r, l.g, l.b, l.a };
	for (uint32_t y = d.top; y < d.bottom; ++y)
	{
		for (uint32_t x = d.left; x < d.right; ++x)
		{
			uint32_t texels[4];
			uint32_t t = 0;
			for (uint32_t j = 0; j < fy; ++j)
			{
				for (uint32_t i = 0; i < fx; ++i)
				{
					const uint32_t sx = s.left + (x - d.left) * fx + i, sy = s.top + (y - d.top) * fy + j;
					texels[t++] = readBits(static_cast<const uint8_t*>(src.bits) + size_t(sy) * src.pitch + size_t(sx) * l.bytes, l.bytes);
				}
			}
			uint32_t out = 0;
			for (const Channel& c : channels)
			{
				if (c.bits == 0)
					continue;
				const uint32_t max = (1u << c.bits) - 1;
				uint32_t sum = 0;
				for (uint32_t k = 0; k < taps; ++k)
					sum += (texels[k] >> c.shift) & max;
				out |= ((sum + 2) >> 2) << c.shift;
			}
			std::memcpy(static_cast<uint8_t*>(dst.bits) + size_t(y) * dst.pitch + size_t(x) * l.bytes, &out, l.bytes);
		}
	}
}

SurfaceRect wholeOrRect(const SurfaceView& view, const SurfaceRect* rect)
{
	return rect ? *rect : SurfaceRect{ 0, 0, view.width, view.height };
}

} // namespace

bool surfaceOpsCanRead(uint32_t format)
{
	PackedLayout l;
	return isDxt(format) || packedLayout(format, l);
}

bool surfaceOpsCanWrite(uint32_t format)
{
	PackedLayout l;
	return packedLayout(format, l);
}

bool loadSurface(const SurfaceView& dst, const SurfaceRect* dstRect, const SurfaceView& src, const SurfaceRect* srcRect,
	SurfaceFilter filter)
{
	const SurfaceRect d = wholeOrRect(dst, dstRect);
	const SurfaceRect s = wholeOrRect(src, srcRect);
	if (d.right <= d.left || d.bottom <= d.top || s.right <= s.left || s.bottom <= s.top)
		return false;
	if (src.format == dst.format && !isDxt(src.format) && d.right - d.left == s.right - s.left && d.bottom - d.top == s.bottom - s.top)
	{
		// same format and size: D3DX copies the bytes (unused X bits included)
		PackedLayout l;
		if (!packedLayout(src.format, l))
			return false;
		const uint32_t rowBytes = (s.right - s.left) * l.bytes;
		for (uint32_t y = 0; y < s.bottom - s.top; ++y)
		{
			std::memcpy(static_cast<uint8_t*>(dst.bits) + size_t(d.top + y) * dst.pitch + size_t(d.left) * l.bytes,
				static_cast<const uint8_t*>(src.bits) + size_t(s.top + y) * src.pitch + size_t(s.left) * l.bytes, rowBytes);
		}
		return true;
	}
	if (src.format == dst.format && isDxt(src.format) && d.right - d.left == s.right - s.left && d.bottom - d.top == s.bottom - s.top
		&& s.left % 4 == 0 && s.top % 4 == 0 && d.left % 4 == 0 && d.top % 4 == 0
		&& (s.right - s.left) % 4 == 0 && (s.bottom - s.top) % 4 == 0)
	{
		// same DXT format, size and block grid: D3DX copies the blocks
		const uint32_t blockBytes = src.format == d3dfmt::DXT1 ? 8 : 16;
		const uint32_t rowBytes = (s.right - s.left) / 4 * blockBytes;
		for (uint32_t y = 0; y < (s.bottom - s.top) / 4; ++y)
		{
			std::memcpy(static_cast<uint8_t*>(dst.bits) + size_t(d.top / 4 + y) * dst.pitch + size_t(d.left / 4) * blockBytes,
				static_cast<const uint8_t*>(src.bits) + size_t(s.top / 4 + y) * src.pitch + size_t(s.left / 4) * blockBytes, rowBytes);
		}
		return true;
	}
	if (filter == SurfaceFilter::Box && src.format == dst.format && !isDxt(src.format) && halves(s, d))
	{
		boxHalve(dst, d, src, s);
		return true;
	}
	Image image;
	if (!decode(src, s, image))
		return false;
	const uint32_t width = d.right - d.left, height = d.bottom - d.top;
	if (image.width == width && image.height == height)
		return encode(dst, d, image);
	return encode(dst, d, resample(image, width, height, filter));
}

bool filterMipChain(std::span<const SurfaceView> levels, SurfaceFilter filter)
{
	for (size_t i = 1; i < levels.size(); ++i)
	{
		if (!loadSurface(levels[i], nullptr, levels[i - 1], nullptr, filter))
			return false;
	}
	return true;
}

} // namespace render
