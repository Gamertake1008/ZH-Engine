// Road.hlsl
// The road effect of the Direct3D 11 renderer (WW3D2/rendereffect.h, RenderRoadDesc): roads,
// and the terrain tiles that blend three textures, drawn over the W3D material and shader
// the caller set. The vertex colour, the texture coordinates of stage 0 and the fog come from
// the material (W3DVertex.hlsli), the layers' coordinates from Layers.hlsli:
//
//   colour = texture * clouds * light map * vertex.rgba
//
// LAYERS is the number of projected layers in use (0, 1 or 2): one layer is the clouds or
// the light map on stage 1, two are the clouds on stage 1 and the light map on stage 2. The
// products are in the order the game had them: with one layer or none on the texture
// stages, (texture * vertex) * layer; with both in its pixel shader (roadnoise2.nvp),
// ((texture * clouds) * light map) * vertex.
// ALPHA_TEST: the alpha test of the applied shader (alpha >= reference).
// PIXEL_LIGHTS: the frame's dynamic lights per pixel on the terrain's normal (PixelLights.hlsli).
// The game never lit roads and the three-texture tiles with them (W3DRoadBuffer: under #if 0).

#ifndef LAYERS
#define LAYERS 0
#endif

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"
#include "Layers.hlsli"
#ifdef PIXEL_LIGHTS
#include "PixelLights.hlsli"
#endif

Texture2D road : register(t0);
Texture2D layer0 : register(t1);
Texture2D layer1 : register(t2);
SamplerState roadSampler : register(s0);
SamplerState layerSampler0 : register(s1);
SamplerState layerSampler1 : register(s2);

float4 psMain(VSOut pin) : SV_Target
{
#ifdef PIXEL_LIGHTS
	const float4 D = float4(saturate(pin.diffuse.rgb + pixelLightTerrain(pin.worldPos, terrainNormal(pin.worldPos.xy))), pin.diffuse.a);
#else
	const float4 D = pin.diffuse;
#endif
	// With MIPFILTER LINEAR on their stage the mip levels are mixed in the shader (sampleStage).
	const float4 t = sampleStage(road, roadSampler, pin.uv0.xy / pin.uv0.z, trilinear.x);

#if LAYERS == 0
	float4 c = t * D;
#elif LAYERS == 1
	float4 c = (t * D) * sampleStage(layer0, layerSampler0, pin.layerUV.xy, layerTrilinear.x);
#else
	float4 c = t * sampleStage(layer0, layerSampler0, pin.layerUV.xy, layerTrilinear.x);
	c *= sampleStage(layer1, layerSampler1, pin.layerUV.zw, layerTrilinear.y);
	c *= D;
#endif
	c = saturate(c);

#ifdef ALPHA_TEST
	if (alphaTestDrops(c.a))
		discard;
#endif
	c.rgb = applyFog(c.rgb, pin.fog);
	return c;
}
