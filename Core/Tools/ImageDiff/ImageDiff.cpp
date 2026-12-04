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

// ImageDiff.cpp
// Compares two images (e.g. old D3D8 renderer vs new D3D11 renderer) and writes
// a difference image. Used to prove that every ported render feature matches.
//
// Usage: imagediff <expected.bmp> <actual.bmp> [--out diff.bmp] [--tolerance T] [--max-bad-percent P]
//   tolerance        per-channel difference (0-255) still counted as equal, default 8
//   max-bad-percent  allowed share of differing pixels before the test fails, default 0.5
// Exit code: 0 = match, 1 = images differ too much, 2 = error.
//
// Diff image: grey = equal (darkened copy of expected), red intensity = size of difference.

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

namespace
{

struct Image
{
	uint32_t width = 0;
	uint32_t height = 0;
	std::vector<uint8_t> rgb; // top-down, 3 bytes per pixel
};

#pragma pack(push, 1)
struct BmpFileHeader
{
	uint16_t type;
	uint32_t size;
	uint16_t reserved1;
	uint16_t reserved2;
	uint32_t offBits;
};
struct BmpInfoHeader
{
	uint32_t size;
	int32_t width;
	int32_t height;
	uint16_t planes;
	uint16_t bitCount;
	uint32_t compression;
	uint32_t sizeImage;
	int32_t xPelsPerMeter;
	int32_t yPelsPerMeter;
	uint32_t clrUsed;
	uint32_t clrImportant;
};
#pragma pack(pop)

bool readBmp(const char* path, Image& out, std::string& error)
{
	FILE* f = std::fopen(path, "rb");
	if (!f)
	{
		error = std::string("cannot open ") + path;
		return false;
	}
	BmpFileHeader fh = {};
	BmpInfoHeader ih = {};
	bool ok = std::fread(&fh, sizeof(fh), 1, f) == 1 && std::fread(&ih, sizeof(ih), 1, f) == 1;
	if (!ok || fh.type != 0x4D42 || (ih.bitCount != 24 && ih.bitCount != 32) || (ih.compression != 0 && ih.compression != 3))
	{
		std::fclose(f);
		error = std::string(path) + ": only uncompressed 24/32-bit BMP files are supported";
		return false;
	}
	const bool bottomUp = ih.height > 0;
	out.width = static_cast<uint32_t>(ih.width);
	out.height = static_cast<uint32_t>(bottomUp ? ih.height : -ih.height);
	const uint32_t bpp = ih.bitCount / 8;
	const uint32_t rowSize = (out.width * bpp + 3) & ~3u;
	std::vector<uint8_t> row(rowSize);
	out.rgb.assign(static_cast<size_t>(out.width) * out.height * 3, 0);
	std::fseek(f, static_cast<long>(fh.offBits), SEEK_SET);
	for (uint32_t i = 0; i < out.height; ++i)
	{
		if (std::fread(row.data(), 1, rowSize, f) != rowSize)
		{
			std::fclose(f);
			error = std::string(path) + ": truncated file";
			return false;
		}
		const uint32_t y = bottomUp ? out.height - 1 - i : i;
		uint8_t* dst = &out.rgb[static_cast<size_t>(y) * out.width * 3];
		for (uint32_t x = 0; x < out.width; ++x)
		{
			dst[x * 3 + 0] = row[x * bpp + 2];
			dst[x * 3 + 1] = row[x * bpp + 1];
			dst[x * 3 + 2] = row[x * bpp + 0];
		}
	}
	std::fclose(f);
	return true;
}

bool writeBmp(const char* path, const Image& image)
{
	FILE* f = std::fopen(path, "wb");
	if (!f)
		return false;
	const uint32_t rowSize = (image.width * 3 + 3) & ~3u;
	BmpFileHeader fh = { 0x4D42, 0, 0, 0, sizeof(BmpFileHeader) + sizeof(BmpInfoHeader) };
	BmpInfoHeader ih = {};
	ih.size = sizeof(ih);
	ih.width = static_cast<int32_t>(image.width);
	ih.height = -static_cast<int32_t>(image.height); // top-down
	ih.planes = 1;
	ih.bitCount = 24;
	ih.sizeImage = rowSize * image.height;
	fh.size = fh.offBits + ih.sizeImage;
	std::fwrite(&fh, sizeof(fh), 1, f);
	std::fwrite(&ih, sizeof(ih), 1, f);
	std::vector<uint8_t> row(rowSize, 0);
	for (uint32_t y = 0; y < image.height; ++y)
	{
		const uint8_t* src = &image.rgb[static_cast<size_t>(y) * image.width * 3];
		for (uint32_t x = 0; x < image.width; ++x)
		{
			row[x * 3 + 0] = src[x * 3 + 2];
			row[x * 3 + 1] = src[x * 3 + 1];
			row[x * 3 + 2] = src[x * 3 + 0];
		}
		std::fwrite(row.data(), 1, rowSize, f);
	}
	std::fclose(f);
	return true;
}

} // namespace

int main(int argc, char** argv)
{
	if (argc < 3)
	{
		std::fprintf(stderr, "usage: imagediff <expected.bmp> <actual.bmp> [--out diff.bmp] [--tolerance T] [--max-bad-percent P]\n");
		return 2;
	}
	const char* outPath = nullptr;
	int tolerance = 8;
	double maxBadPercent = 0.5;
	for (int i = 3; i < argc; ++i)
	{
		if (!std::strcmp(argv[i], "--out") && i + 1 < argc) outPath = argv[++i];
		else if (!std::strcmp(argv[i], "--tolerance") && i + 1 < argc) tolerance = std::atoi(argv[++i]);
		else if (!std::strcmp(argv[i], "--max-bad-percent") && i + 1 < argc) maxBadPercent = std::atof(argv[++i]);
	}

	Image expected, actual;
	std::string error;
	if (!readBmp(argv[1], expected, error) || !readBmp(argv[2], actual, error))
	{
		std::fprintf(stderr, "error: %s\n", error.c_str());
		return 2;
	}
	if (expected.width != actual.width || expected.height != actual.height)
	{
		std::fprintf(stderr, "error: size differs (%ux%u vs %ux%u)\n", expected.width, expected.height, actual.width, actual.height);
		return 2;
	}

	Image diff = expected;
	uint64_t badPixels = 0;
	int maxDelta = 0;
	double squaredError = 0.0;
	const size_t pixelCount = static_cast<size_t>(expected.width) * expected.height;
	for (size_t i = 0; i < pixelCount; ++i)
	{
		int delta = 0;
		for (int c = 0; c < 3; ++c)
		{
			const int d = std::abs(int(expected.rgb[i * 3 + c]) - int(actual.rgb[i * 3 + c]));
			delta = std::max(delta, d);
			squaredError += double(d) * d;
		}
		maxDelta = std::max(maxDelta, delta);
		uint8_t* p = &diff.rgb[i * 3];
		if (delta > tolerance)
		{
			++badPixels;
			p[0] = static_cast<uint8_t>(std::min(255, 96 + delta));
			p[1] = 0;
			p[2] = 0;
		}
		else
		{
			const uint8_t grey = static_cast<uint8_t>((p[0] + p[1] + p[2]) / 9);
			p[0] = p[1] = p[2] = grey;
		}
	}

	const double mse = squaredError / (pixelCount * 3.0);
	const double psnr = mse > 0.0 ? 10.0 * std::log10(255.0 * 255.0 / mse) : 99.0;
	const double badPercent = 100.0 * double(badPixels) / double(pixelCount);
	std::printf("pixels=%zu bad=%llu (%.3f%%) maxDelta=%d psnr=%.2fdB tolerance=%d\n",
		pixelCount, static_cast<unsigned long long>(badPixels), badPercent, maxDelta, psnr, tolerance);

	if (outPath && !writeBmp(outPath, diff))
	{
		std::fprintf(stderr, "error: cannot write %s\n", outPath);
		return 2;
	}

	if (badPercent > maxBadPercent)
	{
		std::printf("RESULT: DIFFERENT (allowed %.3f%%)\n", maxBadPercent);
		return 1;
	}
	std::printf("RESULT: MATCH\n");
	return 0;
}
