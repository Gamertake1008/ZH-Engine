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
//
// Units and buildings (stage 2) take their own formula, the LightEnvironmentClass's, per pixel on
// their normals and for every light of the frame: before, each light gave the whole mesh its
// ambient part at the mesh's centre, and only the strongest one or two lights (MAX_LIGHTS 4, most
// taken by the map's three global lights) lit its vertices as a Direct3D point light.

#define MAX_PIXEL_LIGHTS 64

cbuffer PixelLightConstants : register(b5)
{
	// x the number of lights; y, z: map index = world xy * y + z (1 / MAP_XY_FACTOR, the border);
	// w unused
	float4 pixelLightInfo;
	float4 pixelLightNormalSize;            // the normal map's width, height (texels = height samples)
	float4 pixelLightPosition[MAX_PIXEL_LIGHTS]; // world xyz, w the outer radius
	float4 pixelLightDiffuse[MAX_PIXEL_LIGHTS];  // rgb diffuse, w the inner radius
	float4 pixelLightAmbient[MAX_PIXEL_LIGHTS];  // rgb ambient, w 1 with far attenuation (meshes only)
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

/// The ambient and diffuse parts of the frame's lights at world position P with normal N
/// (doTheDynamicLight's formula).
void pixelLightParts(float3 P, float3 N, out float3 ambient, out float3 diffuse)
{
	ambient = 0.0f;
	diffuse = 0.0f;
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
		diffuse += shade * pixelLightDiffuse[i].rgb;
		ambient += factor * pixelLightAmbient[i].rgb;
	}
}

/// What the frame's lights add to the terrain's vertex colour at world position P with normal N.
float3 pixelLightTerrain(float3 P, float3 N)
{
	float3 ambient, diffuse;
	pixelLightParts(P, N, ambient, diffuse);
	return diffuse + ambient;
}

// Units and buildings (W3DMaterial.hlsl with PIXEL_LIGHTS): their positions and normals come in
// camera space; these rows take them to world space with the view of the draw.
cbuffer PixelLightView : register(b6)
{
	float4 pixelLightViewToWorld[3]; // rows: world = row . (camera xyz, 1)
};

/// What the frame's lights add to a lit material's colour at camera position V with camera
/// normal N; Ca and Cd are the material's ambient and diffuse colours (as lightVertex takes them).
float3 pixelLightObject(float3 V, float3 N, float3 Ca, float3 Cd)
{
	const float4 v = float4(V, 1.0f);
	const float3 P = float3(dot(pixelLightViewToWorld[0], v), dot(pixelLightViewToWorld[1], v), dot(pixelLightViewToWorld[2], v));
	float3 Nw = float3(dot(pixelLightViewToWorld[0].xyz, N), dot(pixelLightViewToWorld[1].xyz, N), dot(pixelLightViewToWorld[2].xyz, N));
	const float len = length(Nw);
	Nw = len > 1e-6f ? Nw / len : float3(0.0f, 0.0f, 1.0f);
	float3 ambient = 0.0f;
	float3 diffuse = 0.0f;
	const int count = (int)pixelLightInfo.x;
	[loop] for (int i = 0; i < count; ++i)
	{
		const float3 toLight = pixelLightPosition[i].xyz - P;
		const float outer = pixelLightPosition[i].w;
		const float inner = pixelLightDiffuse[i].w;
		const float d = length(toLight);
		// Add_Light leaves almost black lights out (the police car's search light, fading pulses).
		[branch] if (d > outer || all(pixelLightDiffuse[i].rgb < 0.05f))
			continue;
		// The part the light gave the whole mesh at its centre (Init_From_Point_Or_Spot_Light, into
		// the environment's ambient), here at the pixel; without far attenuation in full.
		const float range = outer - inner;
		float centre = 1.0f;
		if (pixelLightAmbient[i].w != 0.0f)
			centre = abs(range) < 1e-5f ? (d > inner ? 0.0f : 1.0f) : saturate(1.0f - (d - inner) / range);
		// The vertex light (Get_Render_Light): attenuation 1 / (1 + a1 d + a2 d^2), a1 = 0.1 / inner
		// (0 if inner and outer are equal), a2 = 8 / outer^2; nothing beyond outer.
		const float a1 = abs(range) < 1e-5f ? 0.0f : 0.1f / max(inner, 1e-6f);
		const float atten = 1.0f / (1.0f + a1 * d + 8.0f / (outer * outer) * d * d);
		const float3 L = d > 1e-6f ? toLight / d : float3(0.0f, 0.0f, 1.0f);
		ambient += pixelLightAmbient[i].rgb * (centre + atten);
		diffuse += pixelLightDiffuse[i].rgb * (max(dot(Nw, L), 0.0f) * atten);
	}
	return Ca * ambient + Cd * diffuse;
}
