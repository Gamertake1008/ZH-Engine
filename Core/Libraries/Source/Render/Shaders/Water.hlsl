// Water.hlsl
// The water of the Direct3D 11 renderer (WW3D2/rendereffect.h, RenderWaterDesc): rivers,
// water areas and the water grid, with the two ps.1.1 pixel shaders the game wrote for them
// (riverWaterShader and trapezoidWaterShader in Backend/DX8Effects.cpp), one statement per
// instruction. Direct3D 8 does not clamp the values in between (Wissen/D3D8-Verhalten.md),
// the colour is clamped as it is written.
//
//   stage 0: the water texture, uv set 0
//   stage 1: the sparkles, uv set 0
//   stage 2: the noise, a projected layer (layer 0)
//   stage 3: RIVER: the alpha edge, uv set 1
//            area:  the shroud, a projected layer (layer 1), or a white texture
//
// The vertex colour, the coordinates of stages 0 and 1 and the fog come from the material
// (W3DVertex.hlsli, the prelit material the water sets).
// RIVER: the river shader, else the area shader (the grid too).
// WATER_SURFACE: the water of Grafik C4 instead (psSurface): waves, the ground seen through it by
// depth and bent by the waves, mirrored banks and sky, sun, foam where it is shallow.
// ALPHA_TEST: the alpha test of the applied shader (alpha >= reference, W3DPixel.hlsli alphaTestDrops).

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"

// The layer constants of the effects (Render/W3DEffects.h, ProjectedLayerConstants).
cbuffer LayerConstants : register(b2)
{
	float4x4 layerMatrix[2];
	int4 layerTrilinear; // stage 2, stage 3: mip levels mixed in sampleStage
};

struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;
	float3 uv0      : TEXCOORD0; // u, v, q
	float3 uv1      : TEXCOORD1;
	float4 uv23     : TEXCOORD2; // stage 2 in xy, stage 3 in zw
	float  fog      : FOG;
#ifdef WATER_SURFACE
	float3 viewPos  : TEXCOORD3;
#endif
};

float2 layerUV(float3 viewPos, int i)
{
	return mul(float4(viewPos, 1.0f), layerMatrix[i]).xy;
}

VSOut vsMain(VSIn vin)
{
	const W3DVertex v = w3dVertex(vin);
	VSOut o;
	o.position = v.position;
	o.diffuse = saturate(v.diffuse); // v0: the colour registers are clamped
	o.uv0 = v.uv0;
	o.uv1 = v.uv1;
	o.fog = v.fog;
#ifdef WATER_SURFACE
	o.viewPos = v.viewPos;
#endif
#ifdef RIVER
	o.uv23 = float4(layerUV(v.viewPos, 0), vin.uv[1].xy);
#else
	o.uv23 = float4(layerUV(v.viewPos, 0), layerUV(v.viewPos, 1));
#endif
	return o;
}

Texture2D texture0 : register(t0);
Texture2D texture1 : register(t1);
Texture2D texture2 : register(t2);
Texture2D texture3 : register(t3);
SamplerState sampler0 : register(s0);
SamplerState sampler1 : register(s1);
SamplerState sampler2 : register(s2);
SamplerState sampler3 : register(s3);

float4 psMain(VSOut pin) : SV_Target
{
	const float4 v0 = pin.diffuse;
	const float4 t0 = sampleStage(texture0, sampler0, pin.uv0.xy / pin.uv0.z, trilinear.x);
	const float4 t1 = sampleStage(texture1, sampler1, pin.uv1.xy / pin.uv1.z, trilinear.y);
	const float4 t2 = sampleStage(texture2, sampler2, pin.uv23.xy, layerTrilinear.x);
	const float4 t3 = sampleStage(texture3, sampler3, pin.uv23.zw, layerTrilinear.y);

	float4 r0;
#ifdef RIVER
	float4 r1;
	r0.rgb = v0.rgb * t0.rgb;      // mul r0.rgb, v0, t0
	r0.a = t0.a;                   // mov r0.a, t0
	r1 = t1 * t2;                  // mul r1, t1, t2
	r1.rgb = r1.rgb + t3.rgb;      // add r1.rgb, r1, t3
	r1.rgb = r1.rgb * v0.a;        // mul r1.rgb, r1, v0.a
	r0.a = r0.a * t3.a;            // +mul r0.a, r0, t3
	r0.rgb = r0.rgb + r1.rgb;      // add r0.rgb, r0, r1
#else
	r0 = v0 * t0;                  // mul r0, v0, t0
	r0.rgb = mad(t1.rgb, t2.rgb, r0.rgb); // mad r0.rgb, t1, t2, r0
	r0.rgb = r0.rgb * t3.rgb;      // mul r0.rgb, r0, t3
#endif
	float4 c = saturate(r0);

#ifdef ALPHA_TEST
	if (alphaTestDrops(c.a))
		discard;
#endif
	c.rgb = applyFog(c.rgb, pin.fog);
	return c;
}

#ifdef WATER_SURFACE
// Render/W3DEffects.h, WaterSurfaceConstants.
cbuffer WaterSurface : register(b10)
{
	float4 pixelToView;    // pixel centre to view x / distance, y / distance: scale xy, offset zw
	float4 depthInfo;      // distance = x / (depth * z + w + y)
	float4 viewInfo;       // the 3D view: x, y, width, height in pixels
	float4 viewToWorld[3]; // rows
	float4 sun;            // direction to the sun (world), its strength
	float4 surfaceInfo;    // x: seconds, y: samples per pixel > 1, zw: 1 / size of the picture
};

Texture2D<float> waterDepth : register(t7);
Texture2DMS<float> waterDepthMS : register(t8);
Texture2D picture : register(t9); // the scene without water
SamplerState pictureSampler : register(s4);

float3 toWorld(float3 v)
{
	return float3(dot(viewToWorld[0], float4(v, 1.0f)), dot(viewToWorld[1], float4(v, 1.0f)), dot(viewToWorld[2], float4(v, 1.0f)));
}

float2 insideView(float2 p)
{
	return clamp(p, viewInfo.xy + 0.5f, viewInfo.xy + viewInfo.zw - 0.5f);
}

float sceneDistance(float2 p)
{
	const int2 i = int2(insideView(p));
	float depth;
	[branch] if (surfaceInfo.y != 0.0f)
		depth = waterDepthMS.Load(i, 0);
	else
		depth = waterDepth.Load(int3(i, 0));
	return depth >= 1.0f ? 1e6f : depthInfo.x / (depth * depthInfo.z + depthInfo.w + depthInfo.y);
}

float3 scenePicture(float2 p)
{
	return picture.SampleLevel(pictureSampler, insideView(p) * surfaceInfo.zw, 0.0f).rgb;
}

// Value noise 0..1 (x) and its slope (yz).
float corner(int2 p)
{
	uint h = asuint(p.x) * 374761393u + asuint(p.y) * 668265263u;
	h = (h ^ (h >> 13)) * 1274126177u;
	return float((h ^ (h >> 16)) & 0xffffu) / 65535.0f;
}

float3 waveNoise(float2 x)
{
	const float2 cell = floor(x);
	const float2 f = x - cell;
	const int2 i = int2(cell);
	const float2 u = f * f * f * (f * (f * 6.0f - 15.0f) + 10.0f);
	const float2 du = 30.0f * f * f * (f * (f - 2.0f) + 1.0f);
	const float a = corner(i);
	const float b = corner(i + int2(1, 0));
	const float c = corner(i + int2(0, 1));
	const float d = corner(i + int2(1, 1));
	const float k = a - b - c + d;
	return float3(a + (b - a) * u.x + (c - a) * u.y + k * u.x * u.y, du * (float2(b - a, c - a) + k * u.yx));
}

// The slope of the waves: four sizes, each of two fields that drift across each other. Waves
// smaller than a pixel are left out (they would only flicker).
float2 waveSlope(float2 p, float t, float pixel)
{
	float2 slope = 0.0f;
	static const float lengths[4] = { 26.0f, 11.0f, 4.7f, 1.9f };
	static const float heights[4] = { 0.10f, 0.12f, 0.12f, 0.10f };
	for (int i = 0; i < 4; ++i)
	{
		const float2x2 turn = float2x2(cos(i * 1.1f), -sin(i * 1.1f), sin(i * 1.1f), cos(i * 1.1f));
		const float2 q = mul(turn, p) / lengths[i];
		const float drift = t * (0.16f + 0.11f * i);
		const float2 s = waveNoise(q + float2(drift, 0.37f * drift)).yz + waveNoise(q * 1.13f + float2(-0.6f * drift, drift) + 17.3f).yz;
		slope += mul(s, turn) * heights[i] * saturate(1.5f - 3.0f * pixel / lengths[i]);
	}
	return slope;
}

float4 psSurface(VSOut pin) : SV_Target
{
	const float2 pixel = pin.position.xy;
	const float distance = -pin.viewPos.z;
	const float3 P = toWorld(pin.viewPos);
	const float3 camera = float3(viewToWorld[0].w, viewToWorld[1].w, viewToWorld[2].w);
	const float3 V = normalize(camera - P);
	const float time = surfaceInfo.x;
	const float footprint = max(length(ddx(P.xy)), length(ddy(P.xy)));

	const float4 v0 = pin.diffuse;
	const float2 uv = pin.uv0.xy / pin.uv0.z;
	const float4 t0 = sampleStage(texture0, sampler0, uv, trilinear.x);
	const float3 flat0 = texture0.SampleLevel(sampler0, uv, 7.0f).rgb;
	const float3 t1 = sampleStage(texture1, sampler1, pin.uv1.xy / pin.uv1.z, trilinear.y).rgb;
	const float3 t2 = sampleStage(texture2, sampler2, pin.uv23.xy, layerTrilinear.x).rgb;
	const float4 t3 = sampleStage(texture3, sampler3, pin.uv23.zw, layerTrilinear.y);
#ifdef RIVER
	const float3 shroud = 1.0f; // in the vertex colour already
	// The banks fade out as before, but ragged and moving.
	const float bank = smoothstep(0.05f, 0.75f, t3.a + 0.35f * (waveNoise(P.xy * 0.16f + 0.05f * time).x - 0.5f) * (1.0f - t3.a));
#else
	const float3 shroud = t3.rgb;
	const float bank = 1.0f;
#endif
	const float3 light = max(v0.r, max(v0.g, v0.b)) * shroud;

	const float2 slope = waveSlope(P.xy, time, footprint);
	const float2 slopeView = float2(viewToWorld[0].x * slope.x + viewToWorld[1].x * slope.y,
		viewToWorld[0].y * slope.x + viewToWorld[1].y * slope.y);

	// The ground below, bent by the waves; not where the bent ray meets something before the water.
	const float3 ray = P - camera;
	const float straightDepth = max(0.0f, P.z - (camera.z + ray.z * sceneDistance(pixel) / distance));
	const float2 bend = slopeView * float2(1.0f, -1.0f) * (1.6f * min(straightDepth, 6.0f) / (abs(pixelToView.x) * distance));
	float2 seen = pixel + bend;
	float seenDistance = sceneDistance(seen);
	if (seenDistance <= distance)
	{
		seen = pixel;
		seenDistance = sceneDistance(pixel);
	}
	const float depth = max(0.0f, P.z - (camera.z + ray.z * seenDistance / distance));
	const float3 ground = scenePicture(seen);

	// The colour the map gave its water, thicker with the depth.
	// Water the map lets the ground through (low alpha) is darker when deep, not milky.
#ifdef RIVER
	const float dense = 1.0f;
#else
	const float dense = saturate(v0.a * t0.a);
#endif
	const float3 body = v0.rgb * lerp(flat0, t0.rgb, 0.85f) * shroud * lerp(0.5f, 1.0f, dense);
	const float murk = 1.0f - exp(-0.34f * depth);
	float3 colour = lerp(ground, body, murk * 0.97f);

	// Mirror: the banks and what stands on them as far as they are on the screen, else the sky.
	const float3 calm = normalize(float3(-0.9f * slope, 1.0f));
	const float3 R = reflect(-V, calm);
	// Flatter waves for what stands on the banks: with the full ones single rays find a far beach.
	const float3 S = reflect(-V, normalize(float3(-0.22f * slope, 1.0f)));
	const float3 sky = lerp(float3(0.62f, 0.74f, 0.86f), float3(0.34f, 0.52f, 0.80f), saturate(R.z)) * light;
	const float3 rayView = float3(dot(float3(viewToWorld[0].x, viewToWorld[1].x, viewToWorld[2].x), S),
		dot(float3(viewToWorld[0].y, viewToWorld[1].y, viewToWorld[2].y), S),
		dot(float3(viewToWorld[0].z, viewToWorld[1].z, viewToWorld[2].z), S));
	float3 mirrored = sky;
	float before = 0.0f;
	float found = 0.0f;
	[loop] for (int i = 1; i <= 20; ++i)
	{
		const float along = 1.2f * i + 0.33f * i * i;
		const float3 q = pin.viewPos + rayView * along;
		if (q.z > -1.0f)
			break;
		const float2 at = (q.xy / -q.z - pixelToView.zw) / pixelToView.xy;
		const float2 inner = min(at - viewInfo.xy, viewInfo.xy + viewInfo.zw - at);
		if (min(inner.x, inner.y) < 0.0f)
			break;
		const float behind = -q.z - sceneDistance(at);
		const float thick = 2.0f + 1.5f * (along - before);
		if (behind > 0.0f && behind < thick)
		{
			const float fade = saturate(min(inner.x, inner.y) / 60.0f) * saturate(2.0f - i / 10.0f);
			mirrored = lerp(sky, scenePicture(at), fade);
			found = fade;
			break;
		}
		before = along;
	}
	const float facing = saturate(dot(V, calm));
	const float fresnel = 0.07f + 0.85f * pow(1.0f - facing, 2.5f);
	colour = lerp(colour, mirrored, (fresnel + 0.20f * found) * smoothstep(0.0f, 1.5f, depth));

	// The sun on the waves, and the old sparkles, which fade slower than the light: they stay at night.
	const float3 steep = normalize(float3(-1.3f * slope, 1.0f));
	const float glint = pow(saturate(dot(reflect(-V, steep), sun.xyz)), 220.0f);
	colour += (glint * sun.w * float3(1.0f, 0.95f, 0.85f)) * light + t1 * t2 * sqrt(light) * 0.65f;

	// Foam: a moving, ragged seam where it is shallow.
	const float ragged = 0.6f * waveNoise(P.xy * 0.32f + float2(0.21f, -0.13f) * time).x
		+ 0.4f * waveNoise(P.xy * 0.95f - float2(0.17f, 0.24f) * time).x;
	const float shallow = saturate(1.0f - depth / 2.0f);
	const float bubbles = waveNoise(P.xy * 2.3f + float2(0.35f, 0.2f) * time).x * 0.6f + waveNoise(P.xy * 5.1f - 0.3f * time).x * 0.4f;
	const float foam = smoothstep(0.50f, 1.0f, shallow * 0.70f + ragged * 0.55f + 0.07f * sin(1.3f * time + 2.5f * depth))
		* smoothstep(0.02f, 0.25f, shallow);
	colour = lerp(colour, float3(0.95f, 0.98f, 1.0f) * light, foam * 0.85f * (0.2f + 0.8f * smoothstep(0.30f, 0.62f, bubbles)));

	// Out at the edge, over what is there: where two waters overlap, the other one.
	return float4(applyFog(saturate(colour), pin.fog), smoothstep(0.0f, 0.45f, straightDepth) * bank);
}
#endif
