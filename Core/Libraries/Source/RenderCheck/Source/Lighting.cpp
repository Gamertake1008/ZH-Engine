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

// Lighting.cpp

#include "RenderCheck/Lighting.h"
#include "RenderCheck/ShaderBits.h"

#include <cmath>
#include <cstring>

namespace render
{
namespace
{

void multiply(float out[4][4], const float a[4][4], const float b[4][4])
{
	float r[4][4] = {};
	for (int i = 0; i < 4; ++i)
		for (int j = 0; j < 4; ++j)
			for (int k = 0; k < 4; ++k)
				r[i][j] += a[i][k] * b[k][j];
	std::memcpy(out, r, sizeof(r));
}

/// Inverse transpose of the upper 3x3 (row-vector convention: n' = n * M).
void normalMatrix(float out[4][4], const float m[4][4])
{
	const float a = m[0][0], b = m[0][1], c = m[0][2];
	const float d = m[1][0], e = m[1][1], f = m[1][2];
	const float g = m[2][0], h = m[2][1], i = m[2][2];
	const float A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g;
	const float D = -(b * i - c * h), E = a * i - c * g, F = -(a * h - b * g);
	const float G = b * f - c * e, H = -(a * f - c * d), I = a * e - b * d;
	float det = a * A + b * B + c * C;
	det = det != 0.0f ? 1.0f / det : 0.0f;
	// inverse = adjugate / det, adjugate = cofactor^T; inverse transpose = cofactor / det
	std::memset(out, 0, sizeof(float) * 16);
	out[0][0] = A * det; out[0][1] = B * det; out[0][2] = C * det;
	out[1][0] = D * det; out[1][1] = E * det; out[1][2] = F * det;
	out[2][0] = G * det; out[2][1] = H * det; out[2][2] = I * det;
	out[3][3] = 1.0f;
}

void toColor(float out[4], uint32_t argb)
{
	out[0] = ((argb >> 16) & 0xff) / 255.0f;
	out[1] = ((argb >> 8) & 0xff) / 255.0f;
	out[2] = (argb & 0xff) / 255.0f;
	out[3] = ((argb >> 24) & 0xff) / 255.0f;
}

void transformPoint(float out[3], const float p[3], const float m[4][4])
{
	for (int j = 0; j < 3; ++j)
		out[j] = p[0] * m[0][j] + p[1] * m[1][j] + p[2] * m[2][j] + m[3][j];
}

void transformDirection(float out[3], const float v[3], const float m[4][4])
{
	for (int j = 0; j < 3; ++j)
		out[j] = v[0] * m[0][j] + v[1] * m[1][j] + v[2] * m[2][j];
	const float len = std::sqrt(out[0] * out[0] + out[1] * out[1] + out[2] * out[2]);
	if (len > 0.0f)
		for (int j = 0; j < 3; ++j)
			out[j] /= len;
}

} // namespace

LightingConstants lightingConstants(const VertexMaterial& material, const LightingState& state, bool specularEnable, const float view[4][4])
{
	LightingConstants c = {};
	c.flags[0] = material.lighting;
	c.flags[1] = int32_t(state.lightCount > 4 ? 4 : state.lightCount);
	c.flags[2] = state.normalizeNormals;
	c.flags[3] = specularEnable;
	c.sources[0] = int32_t(material.ambientSource);
	c.sources[1] = int32_t(material.diffuseSource);
	c.sources[2] = int32_t(material.emissiveSource);
	c.sources[3] = int32_t(material.specularSource);
	c.vertexFlags[0] = state.vertexHasDiffuse;
	c.vertexFlags[1] = state.vertexHasSpecular;
	c.vertexFlags[2] = state.localViewer;
	toColor(c.globalAmbient, state.globalAmbient);
	std::memcpy(c.materialDiffuse, material.diffuse, sizeof(c.materialDiffuse));
	std::memcpy(c.materialAmbient, material.ambient, sizeof(c.materialAmbient));
	std::memcpy(c.materialSpecular, material.specular, sizeof(c.materialSpecular));
	std::memcpy(c.materialEmissive, material.emissive, sizeof(c.materialEmissive));
	c.materialPower[0] = material.power;

	for (uint32_t i = 0; i < 4 && i < state.lightCount; ++i)
	{
		const Light& l = state.lights[i];
		LightConstants& o = c.lights[i];
		o.typeSpot[0] = float(int32_t(l.type));
		o.typeSpot[1] = std::cos(l.theta * 0.5f);
		o.typeSpot[2] = std::cos(l.phi * 0.5f);
		o.typeSpot[3] = l.falloff;
		std::memcpy(o.diffuse, l.diffuse, sizeof(o.diffuse));
		std::memcpy(o.specular, l.specular, sizeof(o.specular));
		std::memcpy(o.ambient, l.ambient, sizeof(o.ambient));
		transformPoint(o.position, l.position, view);
		o.position[3] = l.range;
		transformDirection(o.direction, l.direction, view);
		o.attenuation[0] = l.attenuation0;
		o.attenuation[1] = l.attenuation1;
		o.attenuation[2] = l.attenuation2;
	}
	return c;
}

void computeTransform(MaterialTransform& out, const float world[4][4], const float view[4][4], const float projection[4][4], float fogStart, float fogEnd)
{
	std::memset(&out, 0, sizeof(out));
	multiply(out.worldView, world, view);
	std::memcpy(out.projection, projection, sizeof(out.projection));
	normalMatrix(out.normalMatrix, out.worldView);
	out.fogStart = fogStart;
	out.fogEnd = fogEnd;
}

} // namespace render
