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

// Lighting.h
// Per-vertex lighting of the D3D8 renderer (D3DRS_LIGHTING with up to four
// lights, material colours from VertexMaterialClass), evaluated in
// FixedFunction.hlsl. Lights are given in world space like D3DLIGHT8; they are
// moved to camera space here, where Direct3D does its lighting.

#pragma once

#include <cstdint>

namespace render
{

/// Values of D3DLIGHTTYPE.
enum class LightType : int32_t { Point = 1, Spot = 2, Directional = 3 };

/// Same meaning as D3DLIGHT8.
struct Light
{
	LightType type = LightType::Directional;
	float diffuse[4] = {};
	float specular[4] = {};
	float ambient[4] = {};
	float position[3] = {};
	float direction[3] = { 0, 0, 1 }; ///< direction the light travels (directional, spot)
	float range = 0.0f;
	float falloff = 0.0f;
	float attenuation0 = 1.0f;
	float attenuation1 = 0.0f;
	float attenuation2 = 0.0f;
	float theta = 0.0f; ///< spot inner cone angle (radians)
	float phi = 0.0f;   ///< spot outer cone angle (radians)
};

/// Values of D3DMATERIALCOLORSOURCE.
enum class ColorSource : int32_t { Material = 0, Color1 = 1, Color2 = 2 };

/// Same meaning as D3DMATERIAL8 plus the material render states of DX8Wrapper::Apply_Vertex_Material.
struct VertexMaterial
{
	bool lighting = false;               ///< D3DRS_LIGHTING
	float diffuse[4] = { 1, 1, 1, 1 };
	float ambient[4] = { 1, 1, 1, 1 };
	float specular[4] = {};
	float emissive[4] = {};
	float power = 1.0f;
	ColorSource ambientSource = ColorSource::Material;
	ColorSource diffuseSource = ColorSource::Material;
	ColorSource emissiveSource = ColorSource::Material;
	ColorSource specularSource = ColorSource::Material; ///< the engine sets MATERIAL at start-up
};

struct LightingState
{
	uint32_t globalAmbient = 0;     ///< D3DRS_AMBIENT, 0xAARRGGBB
	bool normalizeNormals = false;  ///< D3DRS_NORMALIZENORMALS (engine: on for scaled meshes)
	bool localViewer = true;        ///< D3DRS_LOCALVIEWER
	uint32_t lightCount = 0;        ///< enabled lights 0..lightCount-1
	Light lights[4];
	bool vertexHasDiffuse = true;   ///< vertex format contains COLOR0
	bool vertexHasSpecular = true;  ///< vertex format contains COLOR1
};

/// Light in camera space, as stored in the constant buffer.
struct LightConstants
{
	float typeSpot[4];    // type, cos(theta/2), cos(phi/2), falloff
	float diffuse[4];
	float specular[4];
	float ambient[4];
	float position[4];    // xyz, range
	float direction[4];   // xyz (normalised direction the light travels)
	float attenuation[4]; // a0, a1, a2
};

/// Constant buffer of FixedFunction.hlsl (register b2, vertex shader).
struct LightingConstants
{
	int32_t flags[4];        // lighting, lightCount, normalizeNormals, specularEnable
	int32_t sources[4];      // ambient, diffuse, emissive, specular
	int32_t vertexFlags[4];  // hasDiffuse, hasSpecular, localViewer
	float globalAmbient[4];
	float materialDiffuse[4];
	float materialAmbient[4];
	float materialSpecular[4];
	float materialEmissive[4];
	float materialPower[4];
	LightConstants lights[4];
};
static_assert(sizeof(LightingConstants) % 16 == 0, "constant buffer size must be a multiple of 16");

/// specularEnable: ShaderClass secondary gradient (D3DRS_SPECULARENABLE).
/// view: view matrix (row-vector convention) to bring the lights into camera space.
LightingConstants lightingConstants(const VertexMaterial& material, const LightingState& state, bool specularEnable, const float view[4][4]);

/// Fills the transform constants: worldView, projection and the normal matrix
/// (inverse transpose of worldView, as Direct3D uses for normals).
struct MaterialTransform;
void computeTransform(MaterialTransform& out, const float world[4][4], const float view[4][4], const float projection[4][4], float fogStart, float fogEnd);

} // namespace render
