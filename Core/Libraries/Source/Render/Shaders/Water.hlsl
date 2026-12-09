// Water.hlsl
// The water of the Direct3D 11 renderer (WW3D2/rendereffect.h, RenderWaterDesc): rivers,
// water areas and the water grid, with the two ps.1.1 pixel shaders the game wrote for them
// (riverWaterShader and trapezoidWaterShader in Backend/DX8Effects.cpp), one statement per
// instruction. Direct3D 8 does not clamp the values in between (Wissen/D3D8-Verhalten.md),
// the colour is clamped as it is written.
//
//   stage 0: the water texture, uv set 0
//   stage 1: the sparkles, uv set 0
//   stage 2: the noise, a projected layer (layer 0)
//   stage 3: RIVER: the alpha edge, uv set 1
//            area:  the shroud, a projected layer (layer 1), or a white texture
//
// The vertex colour, the coordinates of stages 0 and 1 and the fog come from the material
// (W3DVertex.hlsli, the prelit material the water sets).
// RIVER: the river shader, else the area shader (the grid too).
// ALPHA_TEST: the alpha test of the applied shader (alpha >= reference, W3DPixel.hlsli alphaTestDrops).

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"

// The layer constants of the effects (Render/W3DEffects.h, ProjectedLayerConstants).
cbuffer LayerConstants : register(b2)
{
	float4x4 layerMatrix[2];
	int4 layerTrilinear; // stage 2, stage 3: mip levels mixed in sampleStage
};

struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;
	float3 uv0      : TEXCOORD0; // u, v, q
	float3 uv1      : TEXCOORD1;
	float4 uv23     : TEXCOORD2; // stage 2 in xy, stage 3 in zw
	float  fog      : FOG;
};

float2 layerUV(float3 viewPos, int i)
{
	return mul(float4(viewPos, 1.0f), layerMatrix[i]).xy;
}

VSOut vsMain(VSIn vin)
{
	const W3DVertex v = w3dVertex(vin);
	VSOut o;
	o.position = v.position;
	o.diffuse = saturate(v.diffuse); // v0: the colour registers are clamped
	o.uv0 = v.uv0;
	o.uv1 = v.uv1;
	o.fog = v.fog;
#ifdef RIVER
	o.uv23 = float4(layerUV(v.viewPos, 0), vin.uv[1].xy);
#else
	o.uv23 = float4(layerUV(v.viewPos, 0), layerUV(v.viewPos, 1));
#endif
	return o;
}

Texture2D texture0 : register(t0);
Texture2D texture1 : register(t1);
Texture2D texture2 : register(t2);
Texture2D texture3 : register(t3);
SamplerState sampler0 : register(s0);
SamplerState sampler1 : register(s1);
SamplerState sampler2 : register(s2);
SamplerState sampler3 : register(s3);

float4 psMain(VSOut pin) : SV_Target
{
	const float4 v0 = pin.diffuse;
	const float4 t0 = sampleStage(texture0, sampler0, pin.uv0.xy / pin.uv0.z, trilinear.x);
	const float4 t1 = sampleStage(texture1, sampler1, pin.uv1.xy / pin.uv1.z, trilinear.y);
	const float4 t2 = sampleStage(texture2, sampler2, pin.uv23.xy, layerTrilinear.x);
	const float4 t3 = sampleStage(texture3, sampler3, pin.uv23.zw, layerTrilinear.y);

	float4 r0;
#ifdef RIVER
	float4 r1;
	r0.rgb = v0.rgb * t0.rgb;      // mul r0.rgb, v0, t0
	r0.a = t0.a;                   // mov r0.a, t0
	r1 = t1 * t2;                  // mul r1, t1, t2
	r1.rgb = r1.rgb + t3.rgb;      // add r1.rgb, r1, t3
	r1.rgb = r1.rgb * v0.a;        // mul r1.rgb, r1, v0.a
	r0.a = r0.a * t3.a;            // +mul r0.a, r0, t3
	r0.rgb = r0.rgb + r1.rgb;      // add r0.rgb, r0, r1
#else
	r0 = v0 * t0;                  // mul r0, v0, t0
	r0.rgb = mad(t1.rgb, t2.rgb, r0.rgb); // mad r0.rgb, t1, t2, r0
	r0.rgb = r0.rgb * t3.rgb;      // mul r0.rgb, r0, t3
#endif
	float4 c = saturate(r0);

#ifdef ALPHA_TEST
	if (alphaTestDrops(c.a))
		discard;
#endif
	c.rgb = applyFog(c.rgb, pin.fog);
	return c;
}
