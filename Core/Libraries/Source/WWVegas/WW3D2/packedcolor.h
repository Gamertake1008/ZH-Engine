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

// packedcolor.h
// Colours packed into 32 bits: 0xAARRGGBB, in memory the bytes B, G, R, A.
//
// This is the colour of vertex data (diffuse/DCG arrays, dynamic vertices), of the
// clear colour and of the fog and ambient settings. Every backend reads this layout
// (Direct3D 8 calls it D3DCOLOR, Direct3D 11 reads it as B8G8R8A8_UNORM). The packing
// runs on the CPU and is the same for every backend.
//
// The rounding is exactly that of the original game (DX8Wrapper::Convert_Color with
// a current compiler, i.e. Vector3::Convert_To_ARGB): every channel is multiplied by
// 255 and truncated, not rounded. Channels must lie in [0, 1]: a larger value spills
// into the next channel, a negative one is undefined. Pack_Color_Clamp clamps first.
// Do not "fix" the rounding: it would change the picture of every vertex colour.

#pragma once

#include "WWLib/always.h"
#include "WWMath/vector3.h"
#include "WWMath/vector4.h"

#include <cstdint>

// Packs r, g, b (each 0..1) and alpha (0..1).
WWINLINE uint32_t Pack_Color(const Vector3 & rgb, float alpha)
{
	return (unsigned(alpha * 255.0f) << 24) |
		(unsigned(rgb.X * 255.0f) << 16) |
		(unsigned(rgb.Y * 255.0f) << 8) |
		(unsigned(rgb.Z * 255.0f));
}

// Packs r, g, b, a (each 0..1).
WWINLINE uint32_t Pack_Color(const Vector4 & rgba)
{
	return Pack_Color(Vector3(rgba.X, rgba.Y, rgba.Z), rgba.W);
}

// Clamps every channel to [0, 1], then packs. A NaN channel stays NaN (as in the original).
WWINLINE uint32_t Pack_Color_Clamp(const Vector4 & rgba)
{
	Vector4 clamped = rgba;
	for (int i = 0; i < 4; ++i) {
		float f = (clamped[i] < 0.0f) ? 0.0f : clamped[i];
		clamped[i] = (f > 1.0f) ? 1.0f : f;
	}
	return Pack_Color(clamped);
}

// The channels of a packed colour as 0..1 (x = red, y = green, z = blue, w = alpha).
WWINLINE Vector4 Unpack_Color(uint32_t color)
{
	Vector4 rgba;
	rgba[3] = ((color & 0xff000000) >> 24) / 255.0f;
	rgba[0] = ((color & 0xff0000) >> 16) / 255.0f;
	rgba[1] = ((color & 0xff00) >> 8) / 255.0f;
	rgba[2] = ((color & 0xff) >> 0) / 255.0f;
	return rgba;
}
