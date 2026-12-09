// Grayscale.hlsl
// The grayscale 2D draws (WW3D2/rendereffect.h, Draw_Grayscale_2D; Render2DClass with
// Enable_Grayscale): the stage operations the game set over the opaque preset, with the
// texture factor 0x80A5CA8E (TF). The vertex colour is not read. The vertex part is that
// of the scorch marks (Scorch.hlsl):
//
//   stage 0: MULTIPLYADD   c = TF.a + texture.rgb * TF.a
//   stage 1: DOTPRODUCT3   g = saturate(4 * dot(c - 0.5, TF.rgb - 0.5)), to all channels
//
// Direct3D 8 writes a DOTPRODUCT3 result into the alpha too, whatever ALPHAOP says.

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"

Texture2D image : register(t0);
SamplerState imageSampler : register(s0);

// As in Scorch.hlsl.
struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;
	float3 uv0      : TEXCOORD0; // u, v, q
	float  fog      : FOG;
};

static const float4 TextureFactor = float4(0xA5, 0xCA, 0x8E, 0x80) / 255.0;

float4 psMain(VSOut pin) : SV_Target
{
	const float4 t = sampleStage(image, imageSampler, pin.uv0.xy / pin.uv0.z, trilinear.x);
	const float3 c = saturate(TextureFactor.aaa + t.rgb * TextureFactor.aaa);
	const float g = saturate(4.0 * dot(c - 0.5, TextureFactor.rgb - 0.5));
	float4 o = float4(g, g, g, g);
	o.rgb = applyFog(o.rgb, pin.fog);
	return o;
}
