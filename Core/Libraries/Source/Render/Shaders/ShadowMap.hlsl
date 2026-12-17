// ShadowMap.hlsl
// Soft shadows from shadow maps of the sun (Grafik C2, Render/ShadowMap.h).
//
// vsCaster: the shadow casters (the meshes that cast the volume shadows) into the depth of a map,
// seen from the sun (orthographic; no pixel shader). One map for each sun direction the casters
// take (the game raises the sun for some of them, ShadowSizeX).
// vsScreen + psResolve / psResolveMS: over the 3D view, where the volume shadows' rectangle
// darkens the picture: the world position of each pixel from a copy of the depth buffer, looked
// up in every map with a soft filter; the strongest shadow counts (the rectangle darkens once,
// however many volumes overlap). The shadow colour is multiplied into the picture as the
// rectangle multiplies it (the pipeline blends DESTCOLOR / ZERO), 1 where there is no shadow.

#define MAX_LAYERS 4

cbuffer ShadowConstants : register(b7)
{
	// vsCaster: object to map (x, y in -1..1, z the depth 0 at the sun .. 1).
	// psResolve: render target pixel (x, y), depth buffer value, 1 to world (homogeneous).
	row_major float4x4 matrixA;
	// psResolve: world to each map (u, v in 0..1, z the depth).
	row_major float4x4 worldToMap[MAX_LAYERS];
	float4 layerInfo[MAX_LAYERS]; // filter radius in map units (u, v), depth bias, normal offset in world units, unused
	float4 shadowColour;          // the colour multiplied in where the shadow is full
	float4 cameraPos;             // world position of the camera; w: the number of maps
	float4 viewInfo;              // view x, y, width, height in pixels: the depth neighbours stay inside
};

//-----------------------------------------------------------------------------
// Casters
//-----------------------------------------------------------------------------

float4 vsCaster(float3 position : POSITION) : SV_Position
{
	return mul(matrixA, float4(position, 1.0f));
}

//-----------------------------------------------------------------------------
// Resolve
//-----------------------------------------------------------------------------

Texture2D<float> receiverDepth : register(t7);
Texture2DMS<float> receiverDepthMS : register(t8);
Texture2D<float> shadowMaps[MAX_LAYERS] : register(t9);
SamplerComparisonState shadowSampler : register(s7);

float4 vsScreen(uint id : SV_VertexID) : SV_Position
{
	const float2 corner = float2((id << 1) & 2, id & 2);
	return float4(corner * float2(2.0f, -2.0f) + float2(-1.0f, 1.0f), 0.0f, 1.0f);
}

float3 worldAt(float2 pixel, float depth)
{
	const float4 w = mul(matrixA, float4(pixel, depth, 1.0f));
	return w.xyz / w.w;
}

// 16 points in the unit disc (Poisson disc), each a bilinear comparison: the edge of the
// shadow fades over the filter radius without noise.
static const float2 Disc[16] =
{
	float2(-0.94201624f, -0.39906216f), float2( 0.94558609f, -0.76890725f),
	float2(-0.09418410f, -0.92938870f), float2( 0.34495938f,  0.29387760f),
	float2(-0.91588581f,  0.45771432f), float2(-0.81544232f, -0.87912464f),
	float2(-0.38277543f,  0.27676845f), float2( 0.97484398f,  0.75648379f),
	float2( 0.44323325f, -0.97511554f), float2( 0.53742981f, -0.47373420f),
	float2(-0.26496911f, -0.41893023f), float2( 0.79197514f,  0.19090188f),
	float2(-0.24188840f,  0.99706507f), float2(-0.81409955f,  0.91437590f),
	float2( 0.19984126f,  0.78641367f), float2( 0.14383161f, -0.14100790f),
};

// How much of the sun of map i a pixel at world position P with the surface normal N does not
// see (0..1).
float shadowIn(Texture2D<float> map, int i, float3 P, float3 N)
{
	// Along the normal by a little more than a texel, so a surface does not shadow itself.
	const float3 offsetP = P + N * layerInfo[i].z;
	const float3 m = mul(worldToMap[i], float4(offsetP, 1.0f)).xyz;
	if (any(m.xy <= 0.0f) || any(m.xy >= 1.0f) || m.z >= 1.0f)
	{
		return 0.0f;
	}
	const float reference = m.z - layerInfo[i].y;
	float lit = 0.0f;
	[unroll]
	for (int k = 0; k < 16; ++k)
	{
		lit += map.SampleCmpLevelZero(shadowSampler, m.xy + Disc[k] * layerInfo[i].x, reference);
	}
	return 1.0f - lit / 16.0f;
}

float shadowAt(float3 P, float3 N)
{
	float s = 0.0f;
	[unroll]
	for (int i = 0; i < MAX_LAYERS; ++i)
	{
		if (i < int(cameraPos.w))
		{
			s = max(s, shadowIn(shadowMaps[i], i, P, N));
		}
	}
	return s;
}

// The surface normal from the depth of the neighbours: of the two neighbours in a direction the
// one nearer in depth, so that edges of units do not bend the normal into the ground behind them.
float3 normalAt(float2 pixel, float3 P, float dl, float dr, float du, float dd)
{
	const float3 l = worldAt(pixel - float2(1.0f, 0.0f), dl);
	const float3 r = worldAt(pixel + float2(1.0f, 0.0f), dr);
	const float3 u = worldAt(pixel - float2(0.0f, 1.0f), du);
	const float3 d = worldAt(pixel + float2(0.0f, 1.0f), dd);
	const float3 dx = dot(r - P, r - P) < dot(P - l, P - l) ? r - P : P - l;
	const float3 dy = dot(d - P, d - P) < dot(P - u, P - u) ? d - P : P - u;
	float3 N = normalize(cross(dx, dy));
	// Towards the camera: the visible side.
	if (dot(N, cameraPos.xyz - P) < 0.0f)
	{
		N = -N;
	}
	return N;
}

int2 clampPixel(int2 p)
{
	return clamp(p, int2(viewInfo.xy), int2(viewInfo.xy + viewInfo.zw) - 1);
}

float4 shade(float s)
{
	if (s <= 0.0f)
	{
		discard;
	}
	return lerp(float4(1.0f, 1.0f, 1.0f, 1.0f), shadowColour, s);
}

float4 psResolve(float4 position : SV_Position) : SV_Target
{
	const int2 p = int2(position.xy);
	const float depth = receiverDepth.Load(int3(p, 0));
	if (depth >= 1.0f)
	{
		discard;
	}
	const float3 P = worldAt(position.xy, depth);
	const float dl = receiverDepth.Load(int3(clampPixel(p - int2(1, 0)), 0));
	const float dr = receiverDepth.Load(int3(clampPixel(p + int2(1, 0)), 0));
	const float du = receiverDepth.Load(int3(clampPixel(p - int2(0, 1)), 0));
	const float dd = receiverDepth.Load(int3(clampPixel(p + int2(0, 1)), 0));
	return shade(shadowAt(P, normalAt(position.xy, P, dl, dr, du, dd)));
}

// Multisampled: once per sample (SV_SampleIndex), the depth of that sample.
float4 psResolveMS(float4 position : SV_Position, uint sample : SV_SampleIndex) : SV_Target
{
	const int2 p = int2(position.xy);
	const float depth = receiverDepthMS.Load(p, sample);
	if (depth >= 1.0f)
	{
		discard;
	}
	const float3 P = worldAt(position.xy, depth);
	const float dl = receiverDepthMS.Load(clampPixel(p - int2(1, 0)), sample);
	const float dr = receiverDepthMS.Load(clampPixel(p + int2(1, 0)), sample);
	const float du = receiverDepthMS.Load(clampPixel(p - int2(0, 1)), sample);
	const float dd = receiverDepthMS.Load(clampPixel(p + int2(0, 1)), sample);
	return shade(shadowAt(P, normalAt(position.xy, P, dl, dr, du, dd)));
}
