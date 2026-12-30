// W3DMaterial.hlsl
// The material shader of the Direct3D 11 renderer, in W3D terms (Render/W3DMaterial.h):
// ShaderClass colour equation, VertexMaterialClass lighting, texture mappers, fog.
// No Direct3D 8 texture stages: every formula is written out as the original looks.
// Description and quirks: Plan/Material-Shader.md in the vault.
//
// The modes are the same for every pixel of a draw, so the branches are uniform.
// Only the alpha test is a compiled variant (ALPHA_TEST): a shader containing
// `discard` loses early depth writes even if it never discards.
// DEPTH_OUT (the trees, W3DEffects.h): the shader writes the depth the rasterizer gave it.
// NIGHT_LAMPS (with GLOW_EMISSIVE_MAP): the windows and lamps of the night passes shine more.
// GLOW_WINDOWS (with SURFACE_DETAIL): the panes of buildings are lit at night and glow.
// SURFACE_DETAIL (with PIXEL_LIGHTS): opaque models get relief and gloss from their texture.
// PIXEL_LIGHTS (vertex and pixel shader together, PixelLights.hlsli): the frame's dynamic point
// lights (explosions, fires) light the pixel; the vertex part hands over what that needs.

// ShaderClass::PriGradientType
#define GRADIENT_DISABLE             0
#define GRADIENT_MODULATE            1
#define GRADIENT_ADD                 2
#define GRADIENT_BUMPENVMAP          3
#define GRADIENT_BUMPENVMAPLUMINANCE 4
#define GRADIENT_MODULATE2X          5

// ShaderClass::DetailColorFuncType
#define DETAILCOLOR_DISABLE          0
#define DETAILCOLOR_DETAIL           1
#define DETAILCOLOR_SCALE            2
#define DETAILCOLOR_INVSCALE         3
#define DETAILCOLOR_ADD              4
#define DETAILCOLOR_SUB              5
#define DETAILCOLOR_SUBR             6
#define DETAILCOLOR_BLEND            7
#define DETAILCOLOR_DETAILBLEND      8
#define DETAILCOLOR_ADDSIGNED        9
#define DETAILCOLOR_ADDSIGNED2X      10
#define DETAILCOLOR_SCALE2X          11
#define DETAILCOLOR_MODALPHAADDCOLOR 12

// ShaderClass::DetailAlphaFuncType
#define DETAILALPHA_DISABLE  0
#define DETAILALPHA_DETAIL   1
#define DETAILALPHA_SCALE    2
#define DETAILALPHA_INVSCALE 3

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"
#ifdef PIXEL_LIGHTS
#include "PixelLights.hlsli"
#endif

Texture2D texture0 : register(t0);
Texture2D texture1 : register(t1);
SamplerState sampler0 : register(s0);
SamplerState sampler1 : register(s1);

struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;   // lit diffuse colour (or vertex colour 1)
	float4 specular : COLOR1;   // lit specular colour (or vertex colour 2)
	float3 uv0      : TEXCOORD0; // u, v, q (q = 1 unless the mapping is projected)
	float3 uv1      : TEXCOORD1;
	float  fog      : FOG;      // 1 = no fog, 0 = fog colour
	float3 viewPos  : TEXCOORD2; // camera space (damage marks)
#ifdef PIXEL_LIGHTS
	// Last, so the other members sit where they sit without them.
	float3 litNormal  : TEXCOORD3; // camera space, not normalised
	float3 litAmbient : TEXCOORD4; // the material's ambient colour (lightVertex's Ca)
	float3 litDiffuse : TEXCOORD5; // the material's diffuse colour (Cd)
#endif
	// Soft particles: 1 / the fade distance of the particle group (pointgr.cpp puts it in normal x).
	nointerpolation float softInverse : TEXCOORD6;
};

//-----------------------------------------------------------------------------
// Vertex shader: VertexMaterialClass lighting, texture mappers, fog (W3DVertex.hlsli)
//-----------------------------------------------------------------------------

VSOut vsMain(VSIn vin)
{
	vin = skinVertex(vin);
	const W3DVertex v = w3dVertex(vin);
	VSOut o;
	o.position = v.position;
	o.diffuse = v.diffuse;
	o.specular = v.specular;
	o.uv0 = v.uv0;
	o.uv1 = v.uv1;
	o.fog = v.fog;
	o.viewPos = v.viewPos;
	o.softInverse = vin.normal.x;
#ifdef PIXEL_LIGHTS
	o.litNormal = mul(vin.normal, (float3x3)normalMatrix);
	o.litAmbient = materialColor(colorSources.x, materialAmbient, vin.color1, vin.color2).rgb;
	o.litDiffuse = materialColor(colorSources.y, materialDiffuse, vin.color1, vin.color2).rgb;
#endif
	return o;
}

//-----------------------------------------------------------------------------
// Pixel shader: ShaderClass colour equation
//-----------------------------------------------------------------------------

/// Primary gradient with texture 0 (T) and the vertex diffuse colour (D).
float4 primaryGradient(int gradient, float4 T, float4 D)
{
	if (gradient == GRADIENT_DISABLE)
		return T;
	if (gradient == GRADIENT_ADD)
		return float4(saturate(T.rgb + D.rgb), T.a * D.a);
	if (gradient == GRADIENT_MODULATE2X)
		return float4(saturate(2.0f * T.rgb * D.rgb), T.a * D.a);
	if (gradient == GRADIENT_BUMPENVMAP || gradient == GRADIENT_BUMPENVMAPLUMINANCE)
		return float4(D.rgb, 1.0f); // texture 0 only moves the detail coordinates
	return T * D; // MODULATE, also every invalid value
}

/// Detail colour: L = colour so far, O = detail texture. As DX8Wrapper::Apply_Shader computes
/// it (SUB, SUBR and BLEND differ from the comments in shader.h).
float3 detailColor(int func, float4 L, float4 O)
{
	float3 r;
	if (func == DETAILCOLOR_DETAIL)                r = O.rgb;
	else if (func == DETAILCOLOR_SCALE)            r = O.rgb * L.rgb;
	else if (func == DETAILCOLOR_INVSCALE)         r = O.rgb + L.rgb - O.rgb * L.rgb;
	else if (func == DETAILCOLOR_ADD)              r = O.rgb + L.rgb;
	else if (func == DETAILCOLOR_SUB)              r = O.rgb - L.rgb;
	else if (func == DETAILCOLOR_SUBR)             r = L.rgb - O.rgb;
	else if (func == DETAILCOLOR_BLEND)            r = lerp(L.rgb, O.rgb, O.a);
	else if (func == DETAILCOLOR_DETAILBLEND)      r = lerp(L.rgb, O.rgb, L.a);
	else if (func == DETAILCOLOR_ADDSIGNED)        r = O.rgb + L.rgb - 0.5f;
	else if (func == DETAILCOLOR_ADDSIGNED2X)      r = (O.rgb + L.rgb - 0.5f) * 2.0f;
	else if (func == DETAILCOLOR_SCALE2X)          r = O.rgb * L.rgb * 2.0f;
	else /* DETAILCOLOR_MODALPHAADDCOLOR */        r = L.rgb + L.a * O.rgb;
	return saturate(r);
}

float detailAlpha(int func, float4 L, float4 O)
{
	float r;
	if (func == DETAILALPHA_DETAIL)     r = O.a;
	else if (func == DETAILALPHA_SCALE) r = O.a * L.a;
	else /* DETAILALPHA_INVSCALE */     r = O.a + L.a - O.a * L.a;
	return saturate(r);
}

/// Stage 1: the detail colour and alpha over L, the colour of stage 0.
float4 detailStage(float4 L, float2 uv1, float luminance)
{
	const int colorFunc = shading.y;
	const int alphaFunc = shading.z;
	const bool colorOn = colorFunc >= DETAILCOLOR_DETAIL && colorFunc <= DETAILCOLOR_MODALPHAADDCOLOR;
	const bool alphaOn = alphaFunc >= DETAILALPHA_DETAIL && alphaFunc <= DETAILALPHA_INVSCALE;
	float4 result = L;
	if ((colorOn && flags.y != 0) || (!colorOn && alphaOn))
	{
		float4 O = missingTexture;
		if (flags.y != 0)
		{
			O = sampleStage(texture1, sampler1, uv1, trilinear.y);
			O.rgb *= luminance;
		}
		result = float4(colorOn ? detailColor(colorFunc, L, O) : L.rgb, alphaOn ? detailAlpha(alphaFunc, L, O) : L.a);
	}
	return result;
}

/// Missing textures (measured on Direct3D 8, see Wissen/D3D8-Verhalten in the vault):
///  - no texture 0: the result is the diffuse colour, the detail is skipped;
///    except with bump: the bump part stays on and moves the detail by 0;
///  - no texture 1 with a detail colour: the detail is skipped;
///  - no texture 1 with only a detail alpha: the detail texture's alpha reads as 0 on AMD,
///    as 1 on NVIDIA (missingTexture, render::missingTextureAlpha).
/// Coloring (WW3D::Enable_Coloring, the wireframe view): stage 0 selects the texture factor
/// for colour and alpha whatever the gradient and texture; stage 1 as the bits set it (off
/// without texturing), over the factor with its coordinates unmoved.
// Soft particles (W3DMaterial.h SoftParticleConstants): billboard particles fade out where
// they come near what is behind them, so they do not cut hard into the ground and models.
// Off (all zero, or nothing bound): the colour stays as it is.
cbuffer SoftParticles : register(b3)
{
	float4 softMode;       // x: mode (0 off, 1 alpha, 2 colour, 3 both), y: 1 / distance (times the vertex softInverse), z: multisampled
	float4 softProjection; // P22, P32, P23, P33
	float4 softDepthRange; // min z, range
};
Texture2D<float> softDepth : register(t4);
Texture2DMS<float> softDepthMS : register(t5);

float softViewDepth(float d)
{
	const float ndc = (d - softDepthRange.x) / softDepthRange.y;
	return abs((softProjection.y - ndc * softProjection.w) / (ndc * softProjection.z - softProjection.x));
}

float4 applySoft(float4 result, float4 position, float softInverse)
{
	if (softMode.x == 0.0f)
		return result;
	const int2 pixel = int2(position.xy);
	const float scene = softMode.z != 0.0f ? softDepthMS.Load(pixel, 0) : softDepth.Load(int3(pixel, 0));
	const float fade = saturate((softViewDepth(scene) - softViewDepth(position.z)) * softMode.y * softInverse);
	if (softMode.x != 2.0f)
		result.a *= fade;
	if (softMode.x != 1.0f)
		result.rgb *= fade;
	return result;
}

// Damage marks (W3DMaterial.h DamageMarkConstants, Plan/Grafik-Gesamtplan D1): soot, cracks
// and chipped plaster where a building was hit. The marks come in camera space; their noise
// runs in world space around each mark, so it stays put when the camera moves and when the
// building changes to its damaged model. Off (none bound, or no marks): the colour stays.
cbuffer DamageMarks : register(b4)
{
	float4 damageInfo;           // x: number of marks (0 = none)
	float4 damageViewToWorld[3]; // rows: camera space offsets to world space offsets
	float4 damageMarks[16];      // xyz: centre in camera space, w: radius in world units
	float4 damageParams[16];     // x: strength 0..1, y: seed 0..1
};

float damageHash(float3 p)
{
	p = frac(p * 0.3183099f + 0.1f);
	p *= 17.0f;
	return frac(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float damageNoise(float3 p)
{
	const float3 i = floor(p);
	const float3 f = frac(p);
	const float3 u = f * f * (3.0f - 2.0f * f);
	return lerp(lerp(lerp(damageHash(i + float3(0, 0, 0)), damageHash(i + float3(1, 0, 0)), u.x),
	                 lerp(damageHash(i + float3(0, 1, 0)), damageHash(i + float3(1, 1, 0)), u.x), u.y),
	            lerp(lerp(damageHash(i + float3(0, 0, 1)), damageHash(i + float3(1, 0, 1)), u.x),
	                 lerp(damageHash(i + float3(0, 1, 1)), damageHash(i + float3(1, 1, 1)), u.x), u.y), u.z);
}

// Cracks: the borders between cells around random points (Voronoi). Returns the distance to the
// nearest point minus the distance to the second nearest one: about zero on a border, so cracks
// are straight, angular and branching lines like broken plaster.
float damageCellEdge(float3 p)
{
	const float3 cell = floor(p);
	float f1 = 8.0f;
	float f2 = 8.0f;
	[unroll] for (int z = -1; z <= 1; ++z)
	{
		[unroll] for (int y = -1; y <= 1; ++y)
		{
			[unroll] for (int x = -1; x <= 1; ++x)
			{
				const float3 c = cell + float3(x, y, z);
				const float3 jitter = float3(damageHash(c), damageHash(c + 31.7f), damageHash(c + 63.1f));
				const float3 off = c + jitter - p;
				const float dd = dot(off, off);
				f2 = dd < f1 ? f1 : min(f2, dd);
				f1 = min(f1, dd);
			}
		}
	}
	return sqrt(f2) - sqrt(f1);
}

float3 applyDamage(float3 color, float3 viewPos)
{
	float soot = 0.0f;
	float crack = 0.0f;
	float crackRim = 0.0f;
	float chip = 0.0f;
	const int count = (int)damageInfo.x;
	[loop] for (int i = 0; i < count; ++i)
	{
		const float3 offView = viewPos - damageMarks[i].xyz;
		const float radius = damageMarks[i].w;
		const float distSqr = dot(offView, offView);
		if (distSqr >= radius * radius)
			continue;
		const float3 w = float3(dot(damageViewToWorld[0].xyz, offView), dot(damageViewToWorld[1].xyz, offView),
		                        dot(damageViewToWorld[2].xyz, offView));
		const float strength = damageParams[i].x;
		const float3 seed = damageParams[i].y * float3(57.0f, 113.0f, 31.0f);
		const float d = sqrt(distSqr) / radius;
		// Soot: dark in the middle, fading out with a ragged edge that scales with the mark.
		const float3 q = w * (3.0f / radius) + seed;
		const float edge = damageNoise(q) * 0.6f + damageNoise(q * 2.3f) * 0.4f;
		const float blotch = 0.55f + 0.45f * smoothstep(0.3f, 0.7f, damageNoise(w * 0.9f + seed * 2.3f));
		soot = max(soot, strength * blotch * (1.0f - smoothstep(0.05f, 0.85f, d + (edge - 0.5f) * 0.7f)));
		// Chipped plaster: a few small blotches near the middle.
		const float n2 = damageNoise(w * 0.5f + seed);
		chip = max(chip, strength * smoothstep(0.64f, 0.7f, n2) * (1.0f - smoothstep(0.2f, 0.7f, d)));
		// Cracks: thin lines where the noise crosses one half, only in some parts of the mark.
		const float n3 = damageNoise(w * 0.22f + seed * 1.7f) * 0.7f + damageNoise(w * 0.6f + seed) * 0.3f;
		// Cracks: cell borders about 4.5 world units apart, only in some parts of the mark, with a
		// thin light rim (the broken plaster). Dark line about two pixels wide at the normal height.
		const float crackArea = smoothstep(0.48f, 0.6f, damageNoise(w * 0.25f + seed * 3.1f));
		const float crackFade = saturate(strength * 1.6f) * crackArea * (1.0f - smoothstep(0.3f, 0.8f, d));
		[branch] if (crackFade > 0.01f)
		{
			const float edge = damageCellEdge(w * 0.22f + seed * 5.3f) + (n3 - 0.5f) * 0.04f;
			crack = max(crack, (1.0f - smoothstep(0.03f, 0.09f, edge)) * crackFade);
			crackRim = max(crackRim, smoothstep(0.06f, 0.1f, edge) * (1.0f - smoothstep(0.1f, 0.16f, edge)) * crackFade);
		}
	}
	// Chipped plaster shows grey concrete; the colour fades only there, so team colours stay.
	const float luma = dot(color, float3(0.299f, 0.587f, 0.114f));
	color = lerp(color, luma * 0.55f + 0.22f, saturate(chip) * 0.7f);
	color *= 1.0f - saturate(soot) * 0.8f;
	color = lerp(color, saturate(color * 1.3f + 0.05f), saturate(crackRim) * 0.4f);
	color *= 1.0f - saturate(crack) * 0.92f;
	return color;
}

#if defined(SURFACE_DETAIL) || defined(NIGHT_LAMPS)
cbuffer SurfaceDetail : register(b9)
{
	float4 surfaceInfo; // x: height of white over black in world units, y: gloss of the sun, z: of the sky, w: lit windows and lamps at night (0 = off, below 0 = only those painted lit)
};
#endif

#ifdef SURFACE_DETAIL
// Relief and gloss of opaque models (Grafik A3, vault Plan/Grafik-3b.md), without extra textures:
// the brightness of the model's own texture is its height (panel gaps, bolts, joints of bricks are
// painted dark), which bends the normal of the pixel; the scene's lights then light the bent
// normal. Only the ratio to the light on the flat surface is taken, so the model keeps the colours
// and the light the game gave it.
float surfaceHeight(float3 c)
{
	return dot(c, float3(0.299f, 0.587f, 0.114f));
}

// Only edges are relief (panel gaps, bolts): the soft blotches of camouflage and dirt are paint on
// a smooth plate, and as relief they looked like crumpled foil (superwaffen-nah 900).
float surfaceStep(float d)
{
	return d * smoothstep(0.03f, 0.16f, abs(d));
}

// The normal bent by a height given on the screen (Mikkelsen 2010, "Bump Mapping Unparametrized
// Surfaces on the GPU"): no tangents needed, mirrored texture coordinates come out right.
float3 bentNormal(float3 N, float3 P, float2 uv, float h, float2 duvdx, float2 duvdy)
{
	const float hx = surfaceStep(surfaceHeight(texture0.SampleGrad(sampler0, uv + duvdx, duvdx, duvdy).rgb) - h);
	const float hy = surfaceStep(surfaceHeight(texture0.SampleGrad(sampler0, uv + duvdy, duvdx, duvdy).rgb) - h);
	const float3 px = ddx(P);
	const float3 py = ddy(P);
	const float3 r1 = cross(py, N);
	const float3 r2 = cross(N, px);
	const float det = dot(px, r1);
	const float3 slope = (det < 0.0f ? -1.0f : 1.0f) * (hx * r1 + hy * r2) * surfaceInfo.x;
	const float3 bent = abs(det) * N - slope;
	const float len = length(bent);
	return len > 1e-8f ? bent / len : N;
}

// Dark blue panes in the texture: 1 = glass.
float glassPane(float3 T, float h)
{
	return saturate((T.b - T.r * 1.1f) * 5.0f) * (1.0f - smoothstep(0.25f, 0.5f, h));
}

// The light behind the panes of a building at night (Grafik A3, night windows): warm, some rooms
// brighter than others (soft patches in the world, so no pane is cut).
float3 windowLight(float3 T, float3 viewPos)
{
	const float4 v = float4(viewPos, 1.0f);
	const float3 P = float3(dot(pixelLightViewToWorld[0], v), dot(pixelLightViewToWorld[1], v), dot(pixelLightViewToWorld[2], v));
	const float room = 0.5f + 0.5f * sin(P.x * 0.23f + 1.7f * sin(P.y * 0.17f)) * sin(P.y * 0.21f + P.z * 0.35f);
	const float h = surfaceHeight(T);
	// Panes are nearly black, so their hue counts (blue against red), not the difference. Wide
	// enough for the painted reflections on them: only textures with glass get here (Night_Light_Of_Draw).
	const float hue = (T.b - T.r) / (T.b + 0.04f);
	const float pane = smoothstep(0.14f, 0.30f, hue) * smoothstep(0.03f, 0.08f, T.b) * (1.0f - smoothstep(0.45f, 0.65f, h));
	return float3(1.0f, 0.74f, 0.40f) * (pane * lerp(0.35f, 1.0f, room) * (0.55f + 0.7f * h) * surfaceInfo.w);
}

static float3 windowGlow = 0.0f; // what the panes of this pixel give to the glow

float3 surfaceDetail(float3 colour, float3 T, float3 P, float3 flatNormal, float2 uv, float3 Ca, float3 Cd)
{
	const float2 duvdx = ddx(uv);
	const float2 duvdy = ddy(uv);
	const float len = length(flatNormal);
	if (len < 1e-4f)
		return colour;
	const float3 V = normalize(-P);
	const float3 N0 = flatNormal / len;
	const float h = surfaceHeight(texture0.SampleGrad(sampler0, uv, duvdx, duvdy).rgb);
	const float3 N = bentNormal(N0, P, uv, h, duvdx, duvdy);

	// How smooth: bright worn metal more than dark dirt, and dark blue panes of glass most.
	const float glass = glassPane(T, h);
	const float smoothness = saturate(0.25f + 0.6f * smoothstep(0.15f, 0.7f, h) + 0.6f * glass);
	const float power = lerp(12.0f, 60.0f, smoothness);

	float3 sky = sceneAmbient.rgb;
	float3 before = 0.0f;
	float3 after = 0.0f;
	float3 shine = 0.0f;
	for (int i = 0; i < lighting.y; ++i)
	{
		const Light light = lights[i];
		sky += light.ambient.rgb;
		if ((int)light.kindRange.x != LIGHT_DIRECTIONAL)
			continue;
		const float3 L = light.direction.xyz;
		const float lit = saturate(dot(N, L));
		before += light.diffuse.rgb * saturate(dot(N0, L));
		after += light.diffuse.rgb * lit;
		const float3 half3 = normalize(V + L);
		shine += light.diffuse.rgb * (lit * pow(max(saturate(dot(N, half3)), 1e-4f), power) * (power + 8.0f) / 40.0f);
	}
	const float3 low = Ca * sky + materialEmissive.rgb + 0.04f;
	colour *= clamp((low + Cd * after) / (low + Cd * before), 0.45f, 1.9f);

	// The sky in the surface: what the mirrored view ray sees, above more than below, stronger at
	// a flat angle. Metal takes on its own colour, so half of the texture's.
	const float3 mirrored = reflect(-V, N);
	const float up = dot(pixelLightViewToWorld[2].xyz, mirrored) * 0.5f + 0.5f;
	const float edge = pow(1.0f - saturate(dot(N, V)), 4.0f);
	const float3 tint = lerp(T, 1.0f, 0.35f + 0.5f * glass);
	const float3 reflected = sky * (up * up) * (0.10f + 0.6f * edge) * surfaceInfo.z + shine * surfaceInfo.y;
	return saturate(colour + reflected * tint * smoothness);
}
#endif

float4 shade(VSOut pin)
{
#ifdef PIXEL_LIGHTS
	// Added after the vertex lighting's saturate: the same as before it, as the parts are not negative.
	const float4 D = float4(saturate(pin.diffuse.rgb + pixelLightObject(pin.viewPos, pin.litNormal, pin.litAmbient, pin.litDiffuse)), pin.diffuse.a);
#else
	const float4 D = pin.diffuse;
#endif
	const int gradient = shading.x;
	const bool bump = gradient == GRADIENT_BUMPENVMAP || gradient == GRADIENT_BUMPENVMAPLUMINANCE;

	float4 result = D;
	[branch] if (coloring.x != 0)
	{
		result = textureFactor;
		if (shading.w != 0)
			result = detailStage(result, pin.uv1.xy / pin.uv1.z, 1.0f);
	}
	else if (shading.w != 0 && (flags.x != 0 || bump))
	{
		const float4 T0 = flags.x != 0 ? sampleStage(texture0, sampler0, pin.uv0.xy / pin.uv0.z, trilinear.x) : 0.0f;
		float2 uv1 = pin.uv1.xy / pin.uv1.z;
		float luminance = 1.0f;
		if (bump)
		{
			// Texture 0 holds signed du/dv: they move the detail coordinates.
			uv1 += float2(T0.r * bumpMatrix.x + T0.g * bumpMatrix.z, T0.r * bumpMatrix.y + T0.g * bumpMatrix.w);
			if (gradient == GRADIENT_BUMPENVMAPLUMINANCE)
				luminance = saturate(T0.b * bumpLuminance.x + bumpLuminance.y);
		}
		result = detailStage(primaryGradient(gradient, T0, D), uv1, luminance);
	}

#ifdef ALPHA_TEST
	if (alphaTestDrops(result.a))
		discard;
#endif

#ifdef SURFACE_DETAIL
	// Only where texture times light makes the colour (not self-lit, flat coloured or bumped draws).
	[branch] if (coloring.x == 0 && shading.w != 0 && flags.x != 0 && (gradient == GRADIENT_MODULATE || gradient == GRADIENT_MODULATE2X))
	{
		const float2 uv = pin.uv0.xy / pin.uv0.z;
		const float3 T = sampleStage(texture0, sampler0, uv, trilinear.x).rgb;
		result.rgb = surfaceDetail(result.rgb, T, pin.viewPos, pin.litNormal, uv, pin.litAmbient, pin.litDiffuse);
	}
#endif

#ifdef GLOW_WINDOWS
	[branch] if (surfaceInfo.w != 0.0f && coloring.x == 0 && shading.w != 0 && flags.x != 0)
	{
		// Windows painted lit are bright and warm or white already, they only glow: civil buildings,
		// whose night textures are drawn without light (GRADIENT_DISABLE), and some lit ones.
		const float2 uv = pin.uv0.xy / pin.uv0.z;
		const float painted = smoothstep(0.5f, 0.75f, result.r) * 0.55f;
		// Dark panes to light: only where the game lights the texture. Below 0: no panes.
		const float3 light = surfaceInfo.w > 0.0f && gradient != GRADIENT_DISABLE
			? windowLight(sampleStage(texture0, sampler0, uv, trilinear.x).rgb, pin.viewPos) : 0.0f;
		result.rgb = saturate(result.rgb + light);
		windowGlow = light + result.rgb * (painted * abs(surfaceInfo.w));
	}
#endif

	// Secondary gradient: the specular colour is added after the texture work, before fog.
	if (flags.z != 0)
		result.rgb = saturate(result.rgb + pin.specular.rgb);

	[branch] if (damageInfo.x > 0.0f)
		result.rgb = applyDamage(result.rgb, pin.viewPos);

	result.rgb = applyFog(result.rgb, pin.fog);

	return applySoft(result, pin.position, pin.softInverse);
}

#if defined(GLOW_WINDOWS) || defined(GLOW_EMIT) || defined(GLOW_BLOCK) || defined(GLOW_PREMULTIPLIED) || defined(GLOW_EMISSIVE_MAP)
// Selective glow (Render/PostEffects.h): while the post effects collect what glows, the
// draws into the back buffer write a second target too, with the same blend state.
//   GLOW_EMIT  (additive draws: fire, flashes, lasers): the colour as it goes to the picture,
//              so the glow target sums up what these draws add.
//   GLOW_BLOCK (alpha-blended draws: smoke, dust): black with the draw's alpha, so the glow
//              behind them is covered as the picture is (glow * (1 - alpha)).
//   GLOW_PREMULTIPLIED (ONE / INV_SRC_ALPHA: the particles of the texture atlas, W3DParticleSys.cpp):
//              additive particles come with alpha 0 and glow with their colour; alpha particles
//              (colour already times alpha: smoke) cover the glow behind them and do not glow.
//   GLOW_EMISSIVE_MAP (lit additive draws: the night passes of buildings laid over the whole
//              model, meshmdlio.cpp, and their lamps): only their bright parts glow (the
//              lamps), not the dimmer rest over the walls.
struct PSOutGlow
{
	float4 color : SV_Target0;
	float4 glow  : SV_Target1;
};

PSOutGlow psMain(VSOut pin)
{
	PSOutGlow o;
	o.color = shade(pin);
#if defined(GLOW_WINDOWS)
	// Opaque: what glowed behind the building is covered, only its lit panes glow.
	// The large alpha marks light without heat (PostEffects.hlsl glowPart).
	o.glow = float4(windowGlow, any(windowGlow > 0.0f) ? 8192.0f : 0.0f);
#elif defined(GLOW_EMIT)
	o.glow = o.color;
#elif defined(GLOW_EMISSIVE_MAP)
	{
		// Measured (blitze, tournament-city 2026-12-16): the walls of these passes reach about
		// half brightness and their colour follows the night light (blue on some maps), so only
		// what is brighter than that glows: the lamps. Windows are in the base texture, not here.
		const float3 added = o.color.rgb * o.color.a;
		const float bright = max(added.r, max(added.g, added.b));
		o.glow = float4(o.color.rgb * smoothstep(0.5f, 0.85f, bright), o.color.a);
#ifdef NIGHT_LAMPS
		// The lit windows and lamps of these passes shine more. Told by their red: the night light is
		// blue, so bright roofs (tournament-city 9900) have little of it, warm and white windows much.
		const float window = smoothstep(0.55f, 0.8f, added.r);
		o.color.rgb *= 1.0f + 0.25f * window * surfaceInfo.w;
#endif
	}
#elif defined(GLOW_PREMULTIPLIED)
	// Only the additive particles of the atlas (alpha exactly 0, W3DParticleSys.cpp) glow;
	// alpha particles (smoke) only cover what glows behind them.
	o.glow = float4(o.color.a < 0.002f ? o.color.rgb : 0.0f, o.color.a);
#else
	o.glow = float4(0.0f, 0.0f, 0.0f, o.color.a);
#endif
	return o;
}
#elif defined(DEPTH_OUT)
// The depth unchanged, but from the shader: the driver must then put the pixels of a draw
// into the depth buffer in the order of their triangles. Without it the AMD driver (RX 9060 XT,
// measured 2026-12-11) let the trees' pixels of equal depth (leaves of a tree on top of each
// other, LESSEQUAL with depth writes, no blending) pass in an order that depends on what the
// GPU was doing before: the same frame came out three ways. Direct3D 8 let the later triangle
// win, as Direct3D 11 promises too.
struct PSOutDepth
{
	float4 color : SV_Target;
	float  depth : SV_Depth;
};

PSOutDepth psMain(VSOut pin)
{
	PSOutDepth o;
	o.color = shade(pin);
	o.depth = pin.position.z;
	return o;
}
#else
float4 psMain(VSOut pin) : SV_Target
{
	return shade(pin);
}
#endif
