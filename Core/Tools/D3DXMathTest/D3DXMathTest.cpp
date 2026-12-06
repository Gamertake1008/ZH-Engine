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

// D3DXMathTest.cpp
// The graphics code computed matrices with D3DX 8. Our own math (WWMath) has to give the same
// bits, so that every picture stays identical. This program compares both on millions of
// matrices: random ones, camera and projection matrices as the game makes them, rotations with
// scale and translation, singular ones and arbitrary bit patterns (NaN, infinity, denormals).
//
//   d3dxmathtest          all cases, exit code 1 if anything differs
//   d3dxmathtest -n N     N matrices per function (default 2000000)
//
// D3DX 8 picks its code per processor at the first call (C, x87, SSE, SSE2 or AMD 3DNow!). Every
// current processor gets SSE2. The test compares with that path directly (sse2_..., internal
// D3DX symbols) and also with what D3DX picked here, so it means the same on every machine.
//
// Direct3D layout (row vectors) and Matrix4x4 (column vectors) are transposes of each other:
//   D3DXMatrixInverse(D)        <->  Matrix4x4::Inverse_SSE(M)       with D = transpose(M)
//   D3DXMatrixMultiply(A, B)    <->  Mb * Ma                         (product order turns round)
// The product is bit identical except for the pattern of a NaN result (see sameOrBothNaN).

#include "WWMath/matrix4.h"

#include <windows.h>
#include <d3dx8math.h>

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>

// Internal D3DX 8 symbols: the SSE2 path and the path D3DX chose (see cpudetect in d3dx8.lib).
enum _D3DX_CPU_OPTIMIZATION : int {};
extern _D3DX_CPU_OPTIMIZATION g_CpuOptimization;
D3DXMATRIX* WINAPI sse2_D3DXMatrixInverse(D3DXMATRIX*, float*, const D3DXMATRIX*);
D3DXMATRIX* WINAPI sse2_D3DXMatrixMultiply(D3DXMATRIX*, const D3DXMATRIX*, const D3DXMATRIX*);

namespace
{
std::mt19937 g_rng(20261206);

float rnd(float lo, float hi) { return std::uniform_real_distribution<float>(lo, hi)(g_rng); }

D3DXMATRIX makeCase(int kind)
{
	D3DXMATRIX m;
	switch (kind % 6) {
	case 0:
		for (int i = 0; i < 16; ++i) ((float*)m)[i] = rnd(-10.0f, 10.0f);
		break;
	case 1: {
		D3DXVECTOR3 eye(rnd(-5000, 5000), rnd(-5000, 5000), rnd(10, 1500));
		D3DXVECTOR3 at(rnd(-5000, 5000), rnd(-5000, 5000), rnd(-10, 100));
		D3DXVECTOR3 up(0, 0, 1);
		D3DXMatrixLookAtRH(&m, &eye, &at, &up);
		break;
	}
	case 2:
		D3DXMatrixPerspectiveFovRH(&m, rnd(0.3f, 1.5f), rnd(0.5f, 2.5f), rnd(0.1f, 10.0f), rnd(100.0f, 10000.0f));
		break;
	case 3: {
		D3DXMatrixRotationYawPitchRoll(&m, rnd(-7, 7), rnd(-7, 7), rnd(-7, 7));
		const float s = rnd(0.01f, 100.0f);
		for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) m.m[i][j] *= s;
		m._41 = rnd(-1e4f, 1e4f); m._42 = rnd(-1e4f, 1e4f); m._43 = rnd(-1e3f, 1e3f);
		break;
	}
	case 4:
		for (int i = 0; i < 16; ++i) {
			const uint32_t bits = g_rng();
			std::memcpy(&((float*)m)[i], &bits, 4);
		}
		break;
	case 5:
		for (int i = 0; i < 16; ++i) ((float*)m)[i] = (float)(int)rnd(-3.0f, 3.0f);
		break;
	}
	return m;
}

Matrix4x4 fromD3D(const D3DXMATRIX& d)
{
	Matrix4x4 m;
	for (int i = 0; i < 4; ++i) for (int j = 0; j < 4; ++j) m[i][j] = d.m[j][i];
	return m;
}

D3DXMATRIX toD3D(const Matrix4x4& m)
{
	D3DXMATRIX d;
	for (int i = 0; i < 4; ++i) for (int j = 0; j < 4; ++j) d.m[i][j] = m[j][i];
	return d;
}

bool sameBits(const void* a, const void* b, size_t n) { return std::memcmp(a, b, n) == 0; }

// Same bits, or both NaN with a different payload: which NaN pattern comes out of a*b when both
// are NaN depends on the operand order, which the compiler may swap. Every NaN draws the same.
bool sameOrBothNaN(const D3DXMATRIX& a, const D3DXMATRIX& b, bool& payloadOnly)
{
	payloadOnly = false;
	for (int i = 0; i < 16; ++i) {
		const float x = ((const float*)a)[i];
		const float y = ((const float*)b)[i];
		if (sameBits(&x, &y, 4))
			continue;
		if (std::isnan(x) && std::isnan(y)) {
			payloadOnly = true;
			continue;
		}
		return false;
	}
	return true;
}

struct Result
{
	long long checked = 0;
	long long differ = 0;
	long long differFromPicked = 0;
	long long nanPayload = 0;
};

// One inverse case: result, determinant and "gives up" must all agree. A matrix D3DX gives up on
// stays as it was, so both outputs start with the same garbage.
bool inverseSame(D3DXMATRIX* (WINAPI* ref)(D3DXMATRIX*, float*, const D3DXMATRIX*), const D3DXMATRIX& d)
{
	D3DXMATRIX r;
	float rDet = -123.0f;
	std::memset(&r, 0xCD, sizeof(r));
	const bool rOk = ref(&r, &rDet, &d) != nullptr;

	Matrix4x4 o;
	std::memset(&o, 0xCD, sizeof(o));
	float oDet = -123.0f;
	const bool oOk = Matrix4x4::Inverse_SSE(&o, &oDet, fromD3D(d)) != nullptr;

	if (rOk != oOk || !sameBits(&rDet, &oDet, 4))
		return false;
	if (!rOk)
		return true;
	const D3DXMATRIX od = toD3D(o);
	return sameBits(&r, &od, sizeof(r));
}

D3DXMATRIX* WINAPI pickedInverse(D3DXMATRIX* o, float* det, const D3DXMATRIX* m) { return D3DXMatrixInverse(o, det, m); }

bool multiplySame(D3DXMATRIX* (WINAPI* ref)(D3DXMATRIX*, const D3DXMATRIX*, const D3DXMATRIX*), const D3DXMATRIX& a, const D3DXMATRIX& b, bool& payloadOnly)
{
	D3DXMATRIX r;
	ref(&r, &a, &b);
	const D3DXMATRIX o = toD3D(fromD3D(b) * fromD3D(a));
	return sameOrBothNaN(r, o, payloadOnly);
}

D3DXMATRIX* WINAPI pickedMultiply(D3DXMATRIX* o, const D3DXMATRIX* a, const D3DXMATRIX* b) { return D3DXMatrixMultiply(o, a, b); }

} // namespace

int main(int argc, char** argv)
{
	long long n = 2000000;
	for (int i = 1; i < argc; ++i) {
		if (std::strcmp(argv[i], "-n") == 0 && i + 1 < argc)
			n = std::atoll(argv[++i]);
	}

	// The first call makes D3DX pick its path.
	D3DXMATRIX warm;
	D3DXMatrixIdentity(&warm);
	D3DXMatrixMultiply(&warm, &warm, &warm);
	const char* const pathNames[] = { "x87", "AMD 3DNow!", "SSE2", "SSE" };
	const int picked = (int)g_CpuOptimization;
	std::printf("D3DX 8 rechnet hier mit: %s (%d)\n", picked >= 0 && picked < 4 ? pathNames[picked] : "C", picked);

	Result inv, mul;
	for (long long t = 0; t < n; ++t) {
		const D3DXMATRIX a = makeCase((int)(t % 6));
		const D3DXMATRIX b = makeCase((int)((t / 6 + 1) % 6));

		++inv.checked;
		if (!inverseSame(sse2_D3DXMatrixInverse, a)) ++inv.differ;
		if (!inverseSame(pickedInverse, a)) ++inv.differFromPicked;

		++mul.checked;
		bool payloadOnly = false;
		if (!multiplySame(sse2_D3DXMatrixMultiply, a, b, payloadOnly)) ++mul.differ;
		else if (payloadOnly) ++mul.nanPayload;
		if (!multiplySame(pickedMultiply, a, b, payloadOnly)) ++mul.differFromPicked;
	}

	std::printf("Inverse_SSE  gegen D3DXMatrixInverse : %lld Matrizen, %lld anders (gewaehlter Weg: %lld anders)\n",
		inv.checked, inv.differ, inv.differFromPicked);
	std::printf("Matrix4x4 *  gegen D3DXMatrixMultiply: %lld Paare,    %lld anders (gewaehlter Weg: %lld anders), %lld nur anderes NaN-Muster\n",
		mul.checked, mul.differ, mul.differFromPicked, mul.nanPayload);
	if ((inv.differFromPicked || mul.differFromPicked) && !inv.differ && !mul.differ)
		std::printf("Hinweis: D3DX nimmt auf diesem Prozessor einen alten Weg (kein SSE2). Massgeblich ist SSE2.\n");

	const bool ok = inv.differ == 0 && mul.differ == 0;
	std::printf(ok ? "OK: bitgleich\n" : "FEHLER: nicht bitgleich\n");
	return ok ? 0 : 1;
}
