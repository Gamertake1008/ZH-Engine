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
#include "g_Layers_VS.h"
#include "g_Terrain_PS_0_Lit.h"
#include "g_Road_PS_0_Lit.h"
#include "g_Terrain_PS_0_AlphaTest_Lit.h"
#include "g_Road_PS_0_AlphaTest_Lit.h"
#include "g_Terrain_PS_1_Lit.h"
#include "g_Road_PS_1_Lit.h"
#include "g_Terrain_PS_1_AlphaTest_Lit.h"
#include "g_Road_PS_1_AlphaTest_Lit.h"
#include "g_Terrain_PS_2_Lit.h"
#include "g_Road_PS_2_Lit.h"
#include "g_Terrain_PS_2_AlphaTest_Lit.h"
#include "g_Road_PS_2_AlphaTest_Lit.h"
#include "g_Terrain_PS_0.h"
#include "g_Terrain_PS_0_AlphaTest.h"
#include "g_Terrain_PS_1.h"
#include "g_Terrain_PS_1_AlphaTest.h"
#include "g_Terrain_PS_2.h"
#include "g_Terrain_PS_2_AlphaTest.h"
#include "g_FlatTerrain_PS_0.h"
#include "g_FlatTerrain_PS_0_AlphaTest.h"
#include "g_FlatTerrain_PS_1.h"
#include "g_FlatTerrain_PS_1_AlphaTest.h"
#include "g_FlatTerrain_PS_2.h"
#include "g_FlatTerrain_PS_2_AlphaTest.h"
#include "g_FlatTerrain_PS_3.h"
#include "g_FlatTerrain_PS_3_AlphaTest.h"
#include "g_Road_PS_0.h"
#include "g_Road_PS_0_AlphaTest.h"
#include "g_Road_PS_1.h"
#include "g_Road_PS_1_AlphaTest.h"
#include "g_Road_PS_2.h"
#include "g_Road_PS_2_AlphaTest.h"
#include "g_Scorch_VS.h"
#include "g_Scorch_PS.h"
#include "g_Scorch_PS_AlphaTest.h"
#include "g_Screen_VS.h"
#include "g_Grayscale_PS.h"
#include "g_PointSprite_VS.h"
#include "g_Smudge_PS.h"
#include "g_Smudge_PS_AlphaTest.h"
#include "g_Smudge_PS_Screen.h"
#include "g_Smudge_PS_Screen_AlphaTest.h"
#include "g_Monochrome_PS.h"
#include "g_Shield_VS.h"
#include "g_Shield_PS.h"
#include "g_Shield_PS_Glow.h"
#include "g_Rail_VS.h"
#include "g_Rail_PS.h"
#include "g_Rail_PS_Glow.h"
#include "g_Dome_VS.h"
#include "g_Dome_PS.h"
#include "g_Dome_PS_Glow.h"
#include "g_Ground_VS.h"
#include "g_Ground_PS.h"
#include "g_Ground_PS_Glow.h"
#include "g_Lightning_VS.h"
#include "g_Lightning_PS.h"
#include "g_Lightning_PS_Glow.h"
#include "g_Trees_VS.h"
#include "g_Trees_PS.h"
#include "g_Trees_PS_AlphaTest.h"
#include "g_Water_VS_River.h"
#include "g_Water_VS_Area.h"
#include "g_Water_PS_River.h"
#include "g_Water_PS_River_AlphaTest.h"
#include "g_Water_PS_Area.h"
#include "g_Water_PS_Area_AlphaTest.h"
#include "g_Water_VS_River_Surface.h"
#include "g_Water_VS_Area_Surface.h"
#include "g_Water_PS_River_Surface.h"
#include "g_Water_PS_Area_Surface.h"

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
	out.layerVertexShader = device.createShader({ rhi::ShaderStage::Vertex, { g_Layers_VS, sizeof(g_Layers_VS) }, "Layers_VS" });
	out.terrainPixelShader[0][0][0] = pixelShader(device, g_Terrain_PS_0, sizeof(g_Terrain_PS_0), "Terrain_PS_0");
	out.terrainPixelShader[0][0][1] = pixelShader(device, g_Terrain_PS_0_Lit, sizeof(g_Terrain_PS_0_Lit), "Terrain_PS_0_Lit");
	out.terrainPixelShader[0][1][0] = pixelShader(device, g_Terrain_PS_0_AlphaTest, sizeof(g_Terrain_PS_0_AlphaTest), "Terrain_PS_0_AlphaTest");
	out.terrainPixelShader[0][1][1] = pixelShader(device, g_Terrain_PS_0_AlphaTest_Lit, sizeof(g_Terrain_PS_0_AlphaTest_Lit), "Terrain_PS_0_AlphaTest_Lit");
	out.terrainPixelShader[1][0][0] = pixelShader(device, g_Terrain_PS_1, sizeof(g_Terrain_PS_1), "Terrain_PS_1");
	out.terrainPixelShader[1][0][1] = pixelShader(device, g_Terrain_PS_1_Lit, sizeof(g_Terrain_PS_1_Lit), "Terrain_PS_1_Lit");
	out.terrainPixelShader[1][1][0] = pixelShader(device, g_Terrain_PS_1_AlphaTest, sizeof(g_Terrain_PS_1_AlphaTest), "Terrain_PS_1_AlphaTest");
	out.terrainPixelShader[1][1][1] = pixelShader(device, g_Terrain_PS_1_AlphaTest_Lit, sizeof(g_Terrain_PS_1_AlphaTest_Lit), "Terrain_PS_1_AlphaTest_Lit");
	out.terrainPixelShader[2][0][0] = pixelShader(device, g_Terrain_PS_2, sizeof(g_Terrain_PS_2), "Terrain_PS_2");
	out.terrainPixelShader[2][0][1] = pixelShader(device, g_Terrain_PS_2_Lit, sizeof(g_Terrain_PS_2_Lit), "Terrain_PS_2_Lit");
	out.terrainPixelShader[2][1][0] = pixelShader(device, g_Terrain_PS_2_AlphaTest, sizeof(g_Terrain_PS_2_AlphaTest), "Terrain_PS_2_AlphaTest");
	out.terrainPixelShader[2][1][1] = pixelShader(device, g_Terrain_PS_2_AlphaTest_Lit, sizeof(g_Terrain_PS_2_AlphaTest_Lit), "Terrain_PS_2_AlphaTest_Lit");
	out.flatTerrainPixelShader[0][0] = pixelShader(device, g_FlatTerrain_PS_0, sizeof(g_FlatTerrain_PS_0), "FlatTerrain_PS_0");
	out.flatTerrainPixelShader[0][1] = pixelShader(device, g_FlatTerrain_PS_0_AlphaTest, sizeof(g_FlatTerrain_PS_0_AlphaTest), "FlatTerrain_PS_0_AlphaTest");
	out.flatTerrainPixelShader[1][0] = pixelShader(device, g_FlatTerrain_PS_1, sizeof(g_FlatTerrain_PS_1), "FlatTerrain_PS_1");
	out.flatTerrainPixelShader[1][1] = pixelShader(device, g_FlatTerrain_PS_1_AlphaTest, sizeof(g_FlatTerrain_PS_1_AlphaTest), "FlatTerrain_PS_1_AlphaTest");
	out.flatTerrainPixelShader[2][0] = pixelShader(device, g_FlatTerrain_PS_2, sizeof(g_FlatTerrain_PS_2), "FlatTerrain_PS_2");
	out.flatTerrainPixelShader[2][1] = pixelShader(device, g_FlatTerrain_PS_2_AlphaTest, sizeof(g_FlatTerrain_PS_2_AlphaTest), "FlatTerrain_PS_2_AlphaTest");
	out.flatTerrainPixelShader[3][0] = pixelShader(device, g_FlatTerrain_PS_3, sizeof(g_FlatTerrain_PS_3), "FlatTerrain_PS_3");
	out.flatTerrainPixelShader[3][1] = pixelShader(device, g_FlatTerrain_PS_3_AlphaTest, sizeof(g_FlatTerrain_PS_3_AlphaTest), "FlatTerrain_PS_3_AlphaTest");
	out.roadPixelShader[0][0][0] = pixelShader(device, g_Road_PS_0, sizeof(g_Road_PS_0), "Road_PS_0");
	out.roadPixelShader[0][0][1] = pixelShader(device, g_Road_PS_0_Lit, sizeof(g_Road_PS_0_Lit), "Road_PS_0_Lit");
	out.roadPixelShader[0][1][0] = pixelShader(device, g_Road_PS_0_AlphaTest, sizeof(g_Road_PS_0_AlphaTest), "Road_PS_0_AlphaTest");
	out.roadPixelShader[0][1][1] = pixelShader(device, g_Road_PS_0_AlphaTest_Lit, sizeof(g_Road_PS_0_AlphaTest_Lit), "Road_PS_0_AlphaTest_Lit");
	out.roadPixelShader[1][0][0] = pixelShader(device, g_Road_PS_1, sizeof(g_Road_PS_1), "Road_PS_1");
	out.roadPixelShader[1][0][1] = pixelShader(device, g_Road_PS_1_Lit, sizeof(g_Road_PS_1_Lit), "Road_PS_1_Lit");
	out.roadPixelShader[1][1][0] = pixelShader(device, g_Road_PS_1_AlphaTest, sizeof(g_Road_PS_1_AlphaTest), "Road_PS_1_AlphaTest");
	out.roadPixelShader[1][1][1] = pixelShader(device, g_Road_PS_1_AlphaTest_Lit, sizeof(g_Road_PS_1_AlphaTest_Lit), "Road_PS_1_AlphaTest_Lit");
	out.roadPixelShader[2][0][0] = pixelShader(device, g_Road_PS_2, sizeof(g_Road_PS_2), "Road_PS_2");
	out.roadPixelShader[2][0][1] = pixelShader(device, g_Road_PS_2_Lit, sizeof(g_Road_PS_2_Lit), "Road_PS_2_Lit");
	out.roadPixelShader[2][1][0] = pixelShader(device, g_Road_PS_2_AlphaTest, sizeof(g_Road_PS_2_AlphaTest), "Road_PS_2_AlphaTest");
	out.roadPixelShader[2][1][1] = pixelShader(device, g_Road_PS_2_AlphaTest_Lit, sizeof(g_Road_PS_2_AlphaTest_Lit), "Road_PS_2_AlphaTest_Lit");
	out.scorchVertexShader = device.createShader({ rhi::ShaderStage::Vertex, { g_Scorch_VS, sizeof(g_Scorch_VS) }, "Scorch_VS" });
	out.scorchPixelShader[0] = pixelShader(device, g_Scorch_PS, sizeof(g_Scorch_PS), "Scorch_PS");
	out.scorchPixelShader[1] = pixelShader(device, g_Scorch_PS_AlphaTest, sizeof(g_Scorch_PS_AlphaTest), "Scorch_PS_AlphaTest");
	out.smudgePixelShader[0] = pixelShader(device, g_Smudge_PS, sizeof(g_Smudge_PS), "Smudge_PS");
	out.smudgePixelShader[1] = pixelShader(device, g_Smudge_PS_AlphaTest, sizeof(g_Smudge_PS_AlphaTest), "Smudge_PS_AlphaTest");
	out.smudgeScreenPixelShader[0] = pixelShader(device, g_Smudge_PS_Screen, sizeof(g_Smudge_PS_Screen), "Smudge_PS_Screen");
	out.smudgeScreenPixelShader[1] = pixelShader(device, g_Smudge_PS_Screen_AlphaTest, sizeof(g_Smudge_PS_Screen_AlphaTest), "Smudge_PS_Screen_AlphaTest");
#define ENERGY_EFFECT(index, name) \
	out.energyVertexShader[index] = device.createShader({ rhi::ShaderStage::Vertex, { g_##name##_VS, sizeof(g_##name##_VS) }, #name "_VS" }); \
	out.energyPixelShader[index][0] = pixelShader(device, g_##name##_PS, sizeof(g_##name##_PS), #name "_PS"); \
	out.energyPixelShader[index][1] = pixelShader(device, g_##name##_PS_Glow, sizeof(g_##name##_PS_Glow), #name "_PS_Glow");
	ENERGY_EFFECT(0, Shield)
	ENERGY_EFFECT(1, Rail)
	ENERGY_EFFECT(2, Dome)
	ENERGY_EFFECT(3, Ground)
	ENERGY_EFFECT(4, Lightning)
#undef ENERGY_EFFECT
	out.monochromePixelShader = pixelShader(device, g_Monochrome_PS, sizeof(g_Monochrome_PS), "Monochrome_PS");
	out.pointSpriteVertexShader = device.createShader({ rhi::ShaderStage::Vertex, { g_PointSprite_VS, sizeof(g_PointSprite_VS) }, "PointSprite_VS" });
	out.grayscalePixelShader = pixelShader(device, g_Grayscale_PS, sizeof(g_Grayscale_PS), "Grayscale_PS");
	out.screenVertexShader = device.createShader({ rhi::ShaderStage::Vertex, { g_Screen_VS, sizeof(g_Screen_VS) }, "Screen_VS" });
	out.treeVertexShader = device.createShader({ rhi::ShaderStage::Vertex, { g_Trees_VS, sizeof(g_Trees_VS) }, "Trees_VS" });
	out.treePixelShader[0] = pixelShader(device, g_Trees_PS, sizeof(g_Trees_PS), "Trees_PS");
	out.treePixelShader[1] = pixelShader(device, g_Trees_PS_AlphaTest, sizeof(g_Trees_PS_AlphaTest), "Trees_PS_AlphaTest");
	out.waterVertexShader[0] = device.createShader({ rhi::ShaderStage::Vertex, { g_Water_VS_River, sizeof(g_Water_VS_River) }, "Water_VS_River" });
	out.waterVertexShader[1] = device.createShader({ rhi::ShaderStage::Vertex, { g_Water_VS_Area, sizeof(g_Water_VS_Area) }, "Water_VS_Area" });
	out.waterPixelShader[0][0] = pixelShader(device, g_Water_PS_River, sizeof(g_Water_PS_River), "Water_PS_River");
	out.waterPixelShader[0][1] = pixelShader(device, g_Water_PS_River_AlphaTest, sizeof(g_Water_PS_River_AlphaTest), "Water_PS_River_AlphaTest");
	out.waterPixelShader[1][0] = pixelShader(device, g_Water_PS_Area, sizeof(g_Water_PS_Area), "Water_PS_Area");
	out.waterPixelShader[1][1] = pixelShader(device, g_Water_PS_Area_AlphaTest, sizeof(g_Water_PS_Area_AlphaTest), "Water_PS_Area_AlphaTest");
	out.waterSurfaceVertexShader[0] = device.createShader({ rhi::ShaderStage::Vertex, { g_Water_VS_River_Surface, sizeof(g_Water_VS_River_Surface) }, "Water_VS_River_Surface" });
	out.waterSurfaceVertexShader[1] = device.createShader({ rhi::ShaderStage::Vertex, { g_Water_VS_Area_Surface, sizeof(g_Water_VS_Area_Surface) }, "Water_VS_Area_Surface" });
	out.waterSurfacePixelShader[0] = pixelShader(device, g_Water_PS_River_Surface, sizeof(g_Water_PS_River_Surface), "Water_PS_River_Surface");
	out.waterSurfacePixelShader[1] = pixelShader(device, g_Water_PS_Area_Surface, sizeof(g_Water_PS_Area_Surface), "Water_PS_Area_Surface");

	if (!out.layerVertexShader || !out.scorchVertexShader || !out.scorchPixelShader[0] || !out.scorchPixelShader[1]
		|| !out.screenVertexShader || !out.grayscalePixelShader || !out.pointSpriteVertexShader || !out.smudgePixelShader[0] || !out.smudgePixelShader[1]
		|| !out.treeVertexShader || !out.treePixelShader[0] || !out.treePixelShader[1] || !out.smudgeScreenPixelShader[0] || !out.smudgeScreenPixelShader[1] || !out.monochromePixelShader
		|| !out.waterVertexShader[0] || !out.waterVertexShader[1] || !out.waterPixelShader[0][0] || !out.waterPixelShader[0][1]
		|| !out.waterPixelShader[1][0] || !out.waterPixelShader[1][1]
		|| !out.waterSurfaceVertexShader[0] || !out.waterSurfaceVertexShader[1] || !out.waterSurfacePixelShader[0] || !out.waterSurfacePixelShader[1])
		return false;
	for (int effect = 0; effect < W3DEffectShaders::ENERGY_EFFECTS; ++effect)
		if (!out.energyVertexShader[effect] || !out.energyPixelShader[effect][0] || !out.energyPixelShader[effect][1])
			return false;
	for (const auto& layers : out.terrainPixelShader)
		for (const auto& variants : layers)
			for (const auto& shader : variants)
				if (!shader)
					return false;
	for (const auto& variants : out.flatTerrainPixelShader)
		for (const auto& shader : variants)
			if (!shader)
				return false;
	for (const auto& layers : out.roadPixelShader)
		for (const auto& variants : layers)
			for (const auto& shader : variants)
				if (!shader)
					return false;
	return true;
}

} // namespace render
