// FlatTerrain.hlsl
// The flat terrain effect of the Direct3D 11 renderer (WW3D2/rendereffect.h,
// RenderFlatTerrainDesc): the tiles of FlatHeightMapRenderObjClass (W3DTerrainBackground),
// drawn over the W3D material and shader the caller set. The game's four ps.1.1 shaders
// (fterrain0.nvp, fterrain.nvp, fterrainnoise.nvp, fterrainnoise2.nvp, in DX8Effects.cpp)
// instruction for instruction:
//
//   LAYERS 0:  r0 = t1 * v0
//   LAYERS 1:  r0 = (t1 * t0) * v0
//   LAYERS 2:  r0 = ((t1 * t0) * v0) * t2
//   LAYERS 3:  r0 = (((t1 * t0) * v0) * t2) * t3
//
// t1 is the tile (stage 1, uv set 0). The projected layers (shroud, clouds, light map, in
// that order, those in use) are on stage 0, 2 and 3: stage 0 through the material's
// mapping (uv0), stages 2 and 3 through the layer matrices (Layers.hlsli). The products
// stay within 0..1, so ps.1.1's range does not clamp in between.
// ALPHA_TEST: the alpha test of the applied shader (alpha >= reference).

#ifndef LAYERS
#define LAYERS 0
#endif

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"
#include "Layers.hlsli"

Texture2D stage0 : register(t0);
Texture2D tile : register(t1);
Texture2D stage2 : register(t2);
Texture2D stage3 : register(t3);
SamplerState stageSampler0 : register(s0);
SamplerState tileSampler : register(s1);
SamplerState stageSampler2 : register(s2);
SamplerState stageSampler3 : register(s3);

float4 psMain(VSOut pin) : SV_Target
{
	// With MIPFILTER LINEAR on their stage the mip levels are mixed in the shader (sampleStage).
	float4 c = sampleStage(tile, tileSampler, pin.uv1.xy / pin.uv1.z, trilinear.y);
#if LAYERS >= 1
	c *= sampleStage(stage0, stageSampler0, pin.uv0.xy / pin.uv0.z, trilinear.x);
#endif
	c *= pin.diffuse;
#if LAYERS >= 2
	c *= sampleStage(stage2, stageSampler2, pin.layerUV.xy, layerTrilinear.x);
#endif
#if LAYERS >= 3
	c *= sampleStage(stage3, stageSampler3, pin.layerUV.zw, layerTrilinear.y);
#endif
	c = saturate(c);

#ifdef ALPHA_TEST
	if (alphaTestDrops(c.a))
		discard;
#endif
	c.rgb = applyFog(c.rgb, pin.fog);
	return c;
}
