// PixelLights.hlsli
// TheSuperHackers @feature Judgement 17/12/2026 Dynamic lights per pixel (Grafik C1, vault
// Plan/Licht-pro-Pixel.md): the point lights of the frame (explosions, fires: W3DDynamicLight,
// LightPulse) light the terrain per pixel instead of per vertex of the 10-unit terrain grid.
// The formula is the game's (HeightMapRenderObjClass::doTheDynamicLight), only evaluated per pixel:
//
//   factor = saturate(1 - (d - inner) / (outer - inner)), no light beyond outer or with inner < 0.1
//   shade  = saturate(dot(N, toLight) * factor)
//   colour += shade * diffuse + factor * ambient
//
// N is the terrain's normal, made as the game makes it for a vertex (central differences of the
// height map) and interpolated between the vertices: the same smooth shading as the vertex colours.

#define MAX_PIXEL_LIGHTS 64

cbuffer PixelLightConstants : register(b5)
{
	// x the number of lights; y, z: map index = world xy * y + z (1 / MAP_XY_FACTOR, the border);
	// w unused
	float4 pixelLightInfo;
	float4 pixelLightNormalSize;            // the normal map's width, height (texels = height samples)
	float4 pixelLightPosition[MAX_PIXEL_LIGHTS]; // world xyz, w the outer radius
	float4 pixelLightDiffuse[MAX_PIXEL_LIGHTS];  // rgb diffuse, w the inner radius
	float4 pixelLightAmbient[MAX_PIXEL_LIGHTS];  // rgb ambient
};

// One texel per height sample: the vertex normal (xyz), as the game computes it.
Texture2D<float4> terrainNormals : register(t6);

/// The terrain's normal at a world position, interpolated between the four height samples around it.
float3 terrainNormal(float2 worldXY)
{
	const float2 t = worldXY * pixelLightInfo.y + pixelLightInfo.z;
	const int2 size = int2(pixelLightNormalSize.xy);
	const float2 cell = clamp(floor(t), 0.0f, float2(size - 2));
	const float2 f = saturate(t - cell);
	const int2 i = int2(cell);
	const float3 n00 = terrainNormals.Load(int3(i, 0)).xyz;
	const float3 n10 = terrainNormals.Load(int3(i + int2(1, 0), 0)).xyz;
	const float3 n01 = terrainNormals.Load(int3(i + int2(0, 1), 0)).xyz;
	const float3 n11 = terrainNormals.Load(int3(i + int2(1, 1), 0)).xyz;
	const float3 n = lerp(lerp(n00, n10, f.x), lerp(n01, n11, f.x), f.y);
	const float len = length(n);
	return len > 1e-6f ? n / len : float3(0.0f, 0.0f, 1.0f);
}

/// What the frame's lights add to the vertex colour at world position P with normal N.
float3 pixelLightTerrain(float3 P, float3 N)
{
	float3 sum = 0.0f;
	const int count = (int)pixelLightInfo.x;
	[loop] for (int i = 0; i < count; ++i)
	{
		const float3 toLight = pixelLightPosition[i].xyz - P;
		const float outer = pixelLightPosition[i].w;
		const float inner = pixelLightDiffuse[i].w;
		const float d = length(toLight);
		[branch] if (d >= outer || inner < 0.1f)
			continue;
		const float factor = saturate(1.0f - (d - inner) / (outer - inner));
		const float3 L = d > 1e-6f ? toLight / d : float3(0.0f, 0.0f, 1.0f);
		const float shade = saturate(dot(L, N) * factor);
		sum += shade * pixelLightDiffuse[i].rgb + factor * pixelLightAmbient[i].rgb;
	}
	return sum;
}
