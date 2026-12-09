// Smudge.hlsl
// The smudges of the Direct3D 11 renderer (WW3D2/rendereffect.h, Begin_Smudges): the copy of
// the back buffer drawn over the scene with the W3D material and shader the game set (the
// alpha preset: texture times vertex colour, blended by alpha). Begin_Smudges sets stage 0's
// alpha to the vertex alpha alone (ALPHAOP SELECTARG2 DIFFUSE): the copy's alpha is undefined.
// The vertex part is that of the scorch marks (Scorch.hlsl):
//
//   colour = texture.rgb * vertex.rgb,  alpha = vertex.a
//
// ALPHA_TEST: the alpha test the device holds (alpha >= reference, in 8 bits).

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"

Texture2D copy : register(t0);
SamplerState copySampler : register(s0);

// As in Scorch.hlsl.
struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;
	float3 uv0      : TEXCOORD0; // u, v, q
	float  fog      : FOG;
};

float4 psMain(VSOut pin) : SV_Target
{
	const float4 t = sampleStage(copy, copySampler, pin.uv0.xy / pin.uv0.z, trilinear.x);
	float4 c = float4(t.rgb * pin.diffuse.rgb, pin.diffuse.a);
	c = saturate(c);

#ifdef ALPHA_TEST
	// Direct3D 8 compares the 8 bits (as W3DMaterial.hlsl).
	if (round(c.a * 255.0f) < round(alphaReference.x * 255.0f))
		discard;
#endif
	c.rgb = applyFog(c.rgb, pin.fog);
	return c;
}
