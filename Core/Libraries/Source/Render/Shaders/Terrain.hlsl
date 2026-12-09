// Terrain.hlsl
// The terrain effect of the Direct3D 11 renderer (WW3D2/rendereffect.h, RenderTerrainDesc):
// the tiles of the map, drawn over the W3D material and shader the caller set. The vertex
// colour, the texture coordinates of the two tiles and the fog come from the material
// (W3DVertex.hlsli); the colour is the terrain's own:
//
//   colour = lerp(tile0, tile1, vertex.a) * vertex.rgba * clouds * light map
//
// LAYERS is the number of projected layers in use (0, 1 or 2): one layer is the clouds or
// the light map, two are the clouds and then the light map, on stages 2 and 3. The vertex
// part, with the layers' coordinates, is Layers.hlsli.
// ALPHA_TEST: the alpha test of the applied shader (alpha >= reference).

#ifndef LAYERS
#define LAYERS 0
#endif

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"
#include "Layers.hlsli"

Texture2D tile0 : register(t0);
Texture2D tile1 : register(t1);
Texture2D layer0 : register(t2);
Texture2D layer1 : register(t3);
SamplerState tileSampler0 : register(s0);
SamplerState tileSampler1 : register(s1);
SamplerState layerSampler0 : register(s2);
SamplerState layerSampler1 : register(s3);

float4 psMain(VSOut pin) : SV_Target
{
	const float4 D = pin.diffuse;
	// With MIPFILTER LINEAR on their stage the mip levels are mixed in the shader (sampleStage).
	const float4 t0 = sampleStage(tile0, tileSampler0, pin.uv0.xy / pin.uv0.z, trilinear.x);
	const float4 t1 = sampleStage(tile1, tileSampler1, pin.uv1.xy / pin.uv1.z, trilinear.y);

	// The weight of the second tile is the vertex alpha. Written as lerp (t0 + a * (t1 - t0)):
	// Direct3D 8's lrp rounds as this form does (materialtest --scene shaders, terrain*.pso).
	float4 c = lerp(t0, t1, D.a);
	c *= D;
#if LAYERS >= 1
	c *= sampleStage(layer0, layerSampler0, pin.layerUV.xy, layerTrilinear.x);
#endif
#if LAYERS >= 2
	c *= sampleStage(layer1, layerSampler1, pin.layerUV.zw, layerTrilinear.y);
#endif
	c = saturate(c);

#ifdef ALPHA_TEST
	if (c.a < alphaReference.x)
		discard;
#endif
	c.rgb = applyFog(c.rgb, pin.fog);
	return c;
}
