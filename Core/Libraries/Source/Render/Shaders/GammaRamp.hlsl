// GammaRamp.hlsl
// The display's gamma ramp (Render/GammaRamp.h): each pixel of the picture through the ramp,
// as the display hardware did with Direct3D 8. One triangle over the whole target.

Texture2D<float4> picture : register(t0);
Texture2D<float4> ramp : register(t1); // 256 x 1: the output of each 8-bit value

float4 vsMain(uint id : SV_VertexID) : SV_Position
{
	const float2 corner = float2((id << 1) & 2, id & 2);
	return float4(corner * float2(2.0f, -2.0f) + float2(-1.0f, 1.0f), 0.0f, 1.0f);
}

float4 psMain(float4 position : SV_Position) : SV_Target
{
	const float4 c = picture.Load(int3(int2(position.xy), 0));
	// The stored 8-bit values (UNORM reads them back exactly as k / 255).
	const int3 i = int3(round(saturate(c.rgb) * 255.0f));
	return float4(ramp.Load(int3(i.r, 0, 0)).r, ramp.Load(int3(i.g, 0, 0)).g, ramp.Load(int3(i.b, 0, 0)).b, c.a);
}
