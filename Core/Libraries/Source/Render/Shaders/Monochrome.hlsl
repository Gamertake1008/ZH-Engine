// Monochrome.hlsl
// The black and white screen filter (WW3D2/rendereffect.h, Draw_Monochrome; ScreenBWFilter):
// monochrome.nvp (ps.1.1) instruction for instruction, on the screen copy with the opaque
// preset. Its quad is pretransformed: the vertex part of Screen.hlsl.
//
//   tex t0
//   dp3 r1, t0, c0        black and white (c0: 0.3, 0.59, 0.11), to all four channels
//   mul r1, r1, c1        tinted (c1: the tint, alpha 1)
//   lrp r0, c2, r1, t0    faded in by c2 (alpha 1)
//
// ps.1.1 keeps its values in [-1, 1]; with a copy and constants in [0, 1] nothing is clipped.
// Direct3D 8 fogs the result after the pixel shader as after the stages.

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"

Texture2D copy : register(t0);
SamplerState copySampler : register(s0);

cbuffer MonochromeConstants : register(b2)
{
	float4 weights; // c0
	float4 tint;    // c1
	float4 fade;    // c2
};

// As in Screen.hlsl (W3DMaterial.hlsl).
struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;
	float4 specular : COLOR1;
	float3 uv0      : TEXCOORD0;
	float3 uv1      : TEXCOORD1;
	float  fog      : FOG;
};

float4 psMain(VSOut pin) : SV_Target
{
	const float4 t0 = sampleStage(copy, copySampler, pin.uv0.xy / pin.uv0.z, trilinear.x);
	float4 r1 = dot(t0.rgb, weights.rgb).xxxx;
	r1 = r1 * tint;
	float4 c = lerp(t0, r1, fade);
	c = saturate(c);
	c.rgb = applyFog(c.rgb, pin.fog);
	return c;
}
