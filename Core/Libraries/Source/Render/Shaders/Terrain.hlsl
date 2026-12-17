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
// PIXEL_LIGHTS: the frame's dynamic lights per pixel (PixelLights.hlsli); without it the shader is
// the one before them, so with the lights off the picture is the same to the bit.

#ifndef LAYERS
#define LAYERS 0
#endif

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"
#include "Layers.hlsli"
#ifdef PIXEL_LIGHTS
#include "PixelLights.hlsli"
#endif

Texture2D tile0 : register(t0);
Texture2D tile1 : register(t1);
Texture2D layer0 : register(t2);
Texture2D layer1 : register(t3);
SamplerState tileSampler0 : register(s0);
SamplerState tileSampler1 : register(s1);
SamplerState layerSampler0 : register(s2);
SamplerState layerSampler1 : register(s3);

// Ground detail (Etappe 3b): a large-scale variation of the brightness breaks up the repeating
// tiles. Value noise in world space, the same on every map and every frame. A fine grain finer
// than a texel was tried (2026-12-16) and dropped: the tiles have enough fine structure of
// their own, it could not be seen.
float hashNoise(float2 cell)
{
	// A hash without sin: stays exact for the large coordinates of a map.
	float3 p = frac(cell.xyx * 0.1031f);
	p += dot(p, p.yzx + 33.33f);
	return frac((p.x + p.y) * p.z);
}

float valueNoise(float2 p)
{
	const float2 i = floor(p);
	const float2 f = p - i;
	const float2 u = f * f * (3.0f - 2.0f * f);
	return lerp(lerp(hashNoise(i), hashNoise(i + float2(1, 0)), u.x),
	            lerp(hashNoise(i + float2(0, 1)), hashNoise(i + float2(1, 1)), u.x), u.y);
}

float groundDetailFactor(float2 p)
{
	// Two octaves around 1.
	const float2 wide = p * groundDetail.w;
	const float variation = valueNoise(wide + 41.0f) * 0.7f + valueNoise(wide * 2.31f + 73.0f) * 0.3f - 0.5f;
	return 1.0f + 2.0f * groundDetail.y * variation;
}

float4 psMain(VSOut pin) : SV_Target
{
#ifdef PIXEL_LIGHTS
	// The vertex colour is the static light; the game added the dynamic lights to it and limited
	// the sum to 1 (doTheDynamicLight). Here they are added per pixel instead.
	const float4 D = float4(saturate(pin.diffuse.rgb + pixelLightTerrain(pin.worldPos, terrainNormal(pin.worldPos.xy))), pin.diffuse.a);
#else
	const float4 D = pin.diffuse;
#endif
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
	[branch] if (groundDetail.y != 0.0f)
		c.rgb *= groundDetailFactor(pin.worldPos.xy);
	c = saturate(c);

#ifdef ALPHA_TEST
	if (alphaTestDrops(c.a))
		discard;
#endif
	c.rgb = applyFog(c.rgb, pin.fog);
	return c;
}
