// Smudge.hlsl
// Stage 0 with its alpha from the vertex colour alone, the colour as the W3D preset modulates
// it (texture times vertex colour):
//
//   colour = texture.rgb * vertex.rgb,  alpha = vertex.a
//
// - The smudges (WW3D2/rendereffect.h, Begin_Smudges): the copy of the back buffer drawn over
//   the scene with the alpha preset; Begin_Smudges sets stage 0's alpha to the vertex alpha
//   (ALPHAOP SELECTARG2 DIFFUSE): the copy's alpha is undefined. The vertex part is that of
//   the scorch marks (Scorch.hlsl).
// - SCREEN: the zoom blur filter (Draw_Motion_Blur) with the opaque preset and ALPHAOP
//   SELECTARG1 CURRENT, which on stage 0 is the vertex colour. Its quads are pretransformed:
//   the vertex part of Screen.hlsl.
//
// ALPHA_TEST: the alpha test the device holds (alpha >= reference, W3DPixel.hlsli alphaTestDrops).

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"

Texture2D copy : register(t0);
SamplerState copySampler : register(s0);

#ifdef SCREEN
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
#else
// As in Scorch.hlsl.
struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;
	float3 uv0      : TEXCOORD0; // u, v, q
	float  fog      : FOG;
};
#endif

float4 psMain(VSOut pin) : SV_Target
{
	const float4 t = sampleStage(copy, copySampler, pin.uv0.xy / pin.uv0.z, trilinear.x);
	float4 c = float4(t.rgb * pin.diffuse.rgb, pin.diffuse.a);
	c = saturate(c);

#ifdef ALPHA_TEST
	if (alphaTestDrops(c.a))
		discard;
#endif
	c.rgb = applyFog(c.rgb, pin.fog);
	return c;
}
