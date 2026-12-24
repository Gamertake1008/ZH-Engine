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

// packedw3d.cpp
// See packedw3d.h.

#include "packedw3d.h"

#include <cmath>
#include <cstdint>
#include <cstring>
// WWLib has a type Byte of its own.
#define Byte zlibByte
#include <zlib.h>
#undef Byte

namespace
{

const char Magic[4] = { 'J', 'G', 'W', '1' };
const unsigned HeaderSize = 12;
const unsigned MaxSize = 512u << 20;	// no model comes near this

struct Reader
{
	const unsigned char * at;
	const unsigned char * end;

	bool Has(size_t bytes) const { return size_t(end - at) >= bytes; }

	bool Get(void * to, size_t bytes)
	{
		if (!Has(bytes)) {
			return false;
		}
		memcpy(to,at,bytes);
		at += bytes;
		return true;
	}

	bool Column(std::vector<uint16_t> & to, unsigned count)
	{
		if (!Has(size_t(count) * 2)) {
			return false;
		}
		to.resize(count);
		const unsigned char * low = at;
		const unsigned char * high = at + count;
		uint16_t value = 0;
		for (unsigned i = 0; i < count; ++i) {
			const unsigned code = low[i] | high[i] << 8;
			value = uint16_t(value + ((code >> 1) ^ (0u - (code & 1))));
			to[i] = value;
		}
		at += size_t(count) * 2;
		return true;
	}
};

struct Writer
{
	std::vector<unsigned char> & out;
	size_t at;

	unsigned char * Take(size_t bytes)
	{
		if (out.size() - at < bytes) {
			return nullptr;
		}
		unsigned char * to = out.data() + at;
		at += bytes;
		return to;
	}
};

// count points of N floats between low and high
template <int N>
bool Unpack_Points(Reader & in, Writer & out, unsigned count, std::vector<uint16_t> (&columns)[3], std::vector<float> & points)
{
	float low[N];
	float high[N];
	if (!in.Get(low,sizeof(low)) || !in.Get(high,sizeof(high))) {
		return false;
	}
	points.resize(size_t(count) * N);
	for (int c = 0; c < N; ++c) {
		if (!in.Column(columns[c],count)) {
			return false;
		}
		const float step = (high[c] - low[c]) / 65535.0f;
		for (unsigned i = 0; i < count; ++i) {
			points[size_t(i) * N + c] = low[c] + step * columns[c][i];
		}
	}
	unsigned char * to = out.Take(points.size() * sizeof(float));
	if (to == nullptr) {
		return false;
	}
	memcpy(to,points.data(),points.size() * sizeof(float));
	return true;
}

bool Unpack_Normals(Reader & in, Writer & out, unsigned count, std::vector<uint16_t> (&columns)[3])
{
	if (!in.Column(columns[0],count) || !in.Column(columns[1],count)) {
		return false;
	}
	unsigned char * to = out.Take(size_t(count) * 12);
	if (to == nullptr) {
		return false;
	}
	for (unsigned i = 0; i < count; ++i, to += 12) {
		const float x = columns[0][i] / 32767.0f - 1.0f;
		const float y = columns[1][i] / 32767.0f - 1.0f;
		float n[3] = { x, y, 1.0f - fabsf(x) - fabsf(y) };
		if (n[2] < 0.0f) {
			n[0] = (1.0f - fabsf(y)) * (x >= 0.0f ? 1.0f : -1.0f);
			n[1] = (1.0f - fabsf(x)) * (y >= 0.0f ? 1.0f : -1.0f);
		}
		const float scale = 1.0f / sqrtf(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
		for (float & c : n) {
			c *= scale;
		}
		memcpy(to,n,sizeof(n));
	}
	return true;
}

bool Unpack_Triangles(Reader & in, Writer & out, unsigned count, std::vector<uint16_t> (&columns)[3], const std::vector<float> & points)
{
	for (auto & column : columns) {
		if (!in.Column(column,count)) {
			return false;
		}
	}
	unsigned char * to = out.Take(size_t(count) * 32);
	if (to == nullptr) {
		return false;
	}
	struct Triangle
	{
		uint32_t	corners[3];
		uint32_t	attributes;
		float		normal[3];
		float		distance;
	};
	static_assert(sizeof(Triangle) == 32, "W3dTriStruct");
	const size_t point_count = points.size() / 3;
	for (unsigned i = 0; i < count; ++i, to += sizeof(Triangle)) {
		Triangle t = {};
		for (int c = 0; c < 3; ++c) {
			t.corners[c] = columns[c][i];
			if (t.corners[c] >= point_count) {
				return false;
			}
		}
		const float * a = &points[size_t(t.corners[0]) * 3];
		const float * b = &points[size_t(t.corners[1]) * 3];
		const float * c = &points[size_t(t.corners[2]) * 3];
		const float u[3] = { b[0] - a[0], b[1] - a[1], b[2] - a[2] };
		const float v[3] = { c[0] - a[0], c[1] - a[1], c[2] - a[2] };
		const float n[3] = { u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0] };
		const float length = sqrtf(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
		for (int k = 0; k < 3; ++k) {
			t.normal[k] = length > 0.0f ? n[k] / length : 0.0f;
			t.distance += t.normal[k] * a[k];
		}
		memcpy(to,&t,sizeof(t));
	}
	return true;
}

} // namespace

bool Is_Packed_W3D(const void * data, unsigned size)
{
	return size >= HeaderSize && memcmp(data,Magic,sizeof(Magic)) == 0;
}

bool Unpack_W3D(const void * data, unsigned size, std::vector<unsigned char> & out)
{
	if (!Is_Packed_W3D(data,size)) {
		return false;
	}
	const unsigned char * file = static_cast<const unsigned char *>(data);
	uint32_t sizes[2];
	memcpy(sizes,file + 4,sizeof(sizes));
	if (sizes[0] > MaxSize || sizes[1] > MaxSize) {
		return false;
	}
	std::vector<unsigned char> records(sizes[1]);
	uLongf length = sizes[1];
	if (uncompress(records.data(),&length,file + HeaderSize,size - HeaderSize) != Z_OK || length != sizes[1]) {
		return false;
	}

	out.resize(sizes[0]);
	Reader in = { records.data(), records.data() + records.size() };
	Writer to = { out, 0 };
	std::vector<uint16_t> columns[3];
	std::vector<float> points;
	std::vector<float> uvs;
	while (in.at != in.end) {
		unsigned char kind;
		uint32_t count;
		if (!in.Get(&kind,1) || !in.Get(&count,4)) {
			return false;
		}
		bool good = false;
		switch (kind) {
			case 0: {
				unsigned char * raw = in.Has(count) ? to.Take(count) : nullptr;
				good = raw != nullptr && in.Get(raw,count);
				break;
			}
			case 1:
				good = Unpack_Points<3>(in,to,count,columns,points);
				break;
			case 2:
				good = Unpack_Normals(in,to,count,columns);
				break;
			case 3:
				good = Unpack_Triangles(in,to,count,columns,points);
				break;
			case 4:
				good = Unpack_Points<2>(in,to,count,columns,uvs);
				break;
			case 5: {
				unsigned char * numbers = to.Take(size_t(count) * 4);
				good = numbers != nullptr;
				for (uint32_t i = 0; good && i < count; ++i) {
					memcpy(numbers + size_t(i) * 4,&i,4);
				}
				break;
			}
		}
		if (!good) {
			return false;
		}
	}
	return to.at == out.size();
}
