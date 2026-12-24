// Scorch.hlsl
// The scorch marks of the Direct3D 11 renderer (WW3D2/rendereffect.h, RenderScorchDesc): the
// scorch texture over the terrain, drawn with the W3D material and shader the caller set.
// The vertex colour, the texture coordinates of stage 0 and the fog come from the material
// (W3DVertex.hlsli):
//
//   colour = texture.rgb * vertex.rgb,  alpha = texture.a
//
// ALPHA_TEST: the alpha test of the applied shader (alpha >= reference).

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"

Texture2D scorch : register(t0);
SamplerState scorchSampler : register(s0);

struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;
	float3 uv0      : TEXCOORD0; // u, v, q
	float  fog      : FOG;
};

VSOut vsMain(VSIn vin)
{
	vin = skinVertex(vin);
	const W3DVertex v = w3dVertex(vin);
	VSOut o;
	o.position = v.position;
	o.diffuse = v.diffuse;
	o.uv0 = v.uv0;
	o.fog = v.fog;
	return o;
}

float4 psMain(VSOut pin) : SV_Target
{
	// With MIPFILTER LINEAR on stage 0 the mip levels are mixed in the shader (sampleStage).
	const float4 t = sampleStage(scorch, scorchSampler, pin.uv0.xy / pin.uv0.z, trilinear.x);
	float4 c = float4(t.rgb * pin.diffuse.rgb, t.a);
	c = saturate(c);

#ifdef ALPHA_TEST
	if (alphaTestDrops(c.a))
		discard;
#endif
	c.rgb = applyFog(c.rgb, pin.fog);
	return c;
}
