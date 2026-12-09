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

// W3DEffects.cpp
// The effect shaders of the Direct3D 11 renderer and their constants (Render/W3DEffects.h).

#include "Render/W3DEffects.h"

// fxc output declares the bytecode as `const BYTE[]`.
using BYTE = unsigned char;
#include "g_Terrain_VS.h"
#include "g_Terrain_PS_0.h"
#include "g_Terrain_PS_0_AlphaTest.h"
#include "g_Terrain_PS_1.h"
#include "g_Terrain_PS_1_AlphaTest.h"
#include "g_Terrain_PS_2.h"
#include "g_Terrain_PS_2_AlphaTest.h"

namespace render
{

namespace
{

std::unique_ptr<rhi::Shader> pixelShader(rhi::Device& device, const BYTE* code, size_t size, const char* name)
{
	return device.createShader({ rhi::ShaderStage::Pixel, { code, size }, name });
}

} // namespace

bool createW3DEffectShaders(rhi::Device& device, W3DEffectShaders& out)
{
	out.terrainVertexShader = device.createShader({ rhi::ShaderStage::Vertex, { g_Terrain_VS, sizeof(g_Terrain_VS) }, "Terrain_VS" });
	out.terrainPixelShader[0][0] = pixelShader(device, g_Terrain_PS_0, sizeof(g_Terrain_PS_0), "Terrain_PS_0");
	out.terrainPixelShader[0][1] = pixelShader(device, g_Terrain_PS_0_AlphaTest, sizeof(g_Terrain_PS_0_AlphaTest), "Terrain_PS_0_AlphaTest");
	out.terrainPixelShader[1][0] = pixelShader(device, g_Terrain_PS_1, sizeof(g_Terrain_PS_1), "Terrain_PS_1");
	out.terrainPixelShader[1][1] = pixelShader(device, g_Terrain_PS_1_AlphaTest, sizeof(g_Terrain_PS_1_AlphaTest), "Terrain_PS_1_AlphaTest");
	out.terrainPixelShader[2][0] = pixelShader(device, g_Terrain_PS_2, sizeof(g_Terrain_PS_2), "Terrain_PS_2");
	out.terrainPixelShader[2][1] = pixelShader(device, g_Terrain_PS_2_AlphaTest, sizeof(g_Terrain_PS_2_AlphaTest), "Terrain_PS_2_AlphaTest");

	if (!out.terrainVertexShader)
		return false;
	for (const auto& variants : out.terrainPixelShader)
		for (const auto& shader : variants)
			if (!shader)
				return false;
	return true;
}

} // namespace render
