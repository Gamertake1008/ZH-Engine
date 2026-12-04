// RHITest.hlsl - test shaders for the RHI bring-up program.

cbuffer Frame : register(b0)
{
	float4x4 worldViewProj;
	float4 tint;
};

struct VSIn
{
	float3 position : POSITION;
	float4 color    : COLOR0;
	float2 uv       : TEXCOORD0;
};

struct VSOut
{
	float4 position : SV_Position;
	float4 color    : COLOR0;
	float2 uv       : TEXCOORD0;
};

Texture2D baseTexture : register(t0);
SamplerState baseSampler : register(s0);

VSOut vsMain(VSIn input)
{
	VSOut output;
	output.position = mul(float4(input.position, 1.0f), worldViewProj);
	output.color = input.color * tint;
	output.uv = input.uv;
	return output;
}

float4 psMain(VSOut input) : SV_Target
{
	return baseTexture.Sample(baseSampler, input.uv) * input.color;
}
