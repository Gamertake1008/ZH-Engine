// ScaledCopy.hlsl
// The profiler's frame images (Render/ScaledCopy.h): the picture scaled down, bilinear. One
// triangle over the whole target; the texture coordinates put each target pixel's centre on
// the source where Direct3D 8's quad did (corners half a pixel up and left, uv 0 to 1).

Texture2D<float4> picture : register(t0);
SamplerState pictureSampler : register(s0);

struct VSOut
{
	float4 position : SV_Position;
	float2 uv       : TEXCOORD0;
};

VSOut vsMain(uint id : SV_VertexID)
{
	const float2 corner = float2((id << 1) & 2, id & 2);
	VSOut o;
	o.position = float4(corner * float2(2.0f, -2.0f) + float2(-1.0f, 1.0f), 0.0f, 1.0f);
	o.uv = corner;
	return o;
}

float4 psMain(VSOut pin) : SV_Target
{
	return picture.Sample(pictureSampler, pin.uv);
}
