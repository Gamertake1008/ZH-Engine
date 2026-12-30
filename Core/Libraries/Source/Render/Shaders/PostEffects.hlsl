// PostEffects.hlsl
// Post effects on the finished picture of the 3D world (Render/PostEffects.h), drawn after the
// world and before the user interface. Each pass is one triangle over the whole target.
//
// Bloom: what the renderer collected as glowing (the additive draws, Render/PostEffects.h),
// taken in linear light, is filtered down a chain of
// ever smaller textures (each half the size of the one before) and added up again on the way
// back; the sum is added to the picture in linear light. The filters are the 13-tap
// downsample and the 3x3 tent upsample of the usual "dual filter" chain; the first downsample
// weighs its four groups by 1 / (1 + brightness), so that a single bright pixel cannot flicker.

cbuffer PostConstants : register(b0)
{
	float2 g_sourceTexel;     // 1 / size of the texture read
	float  g_threshold;       // brightness (linear) where the glow starts
	float  g_knee;            // softness of the start, in brightness
	float  g_strength;        // how much of the glow is added to the picture
	float  g_upsampleRadius;  // tent radius of the upsample, in texels of the texture read
	float  g_time;            // composite: seconds, moves the heat shimmer
	float  g_heatShimmer;     // composite: heat shimmer strength in pixels, 0 = off
	float4 g_waveInfo;        // composite: shockwave count, 1 / picture size (yz), glow limit (w)
	float4 g_waves[8];        // composite: screen x, y, radius, strength (pixels)
	float4 g_glowInfo;        // x: most a pixel of what glows counts (picture encoding), 0 = no limit;
	                          // y: composite: lens flare count
	float4 g_flares[4];       // composite: lens flares: screen x, y (pixels), strength, light size (pixels)
	float4 g_flareColors[4];  // composite: their light's colour (rgb, 0..1)
	float4 g_finishInfo;      // composite: sharpness, colour grading (both 0..1, 0 = off), 1 / picture size
};

Texture2D<float4> g_source : register(t0); // the texture this pass reads
Texture2D<float4> g_glow   : register(t1); // composite: the glow, half the picture's size
SamplerState g_linearClamp : register(s0);

struct Interpolants
{
	float4 position : SV_Position;
	float2 uv : TEXCOORD0;
};

Interpolants vsMain(uint id : SV_VertexID)
{
	const float2 corner = float2((id << 1) & 2, id & 2);
	Interpolants o;
	o.uv = corner;
	o.position = float4(corner * float2(2.0f, -2.0f) + float2(-1.0f, 1.0f), 0.0f, 1.0f);
	return o;
}

// The picture's 8-bit values are sRGB; the effects work in linear light.
float3 toLinear(float3 c)
{
	c = saturate(c);
	return c <= 0.04045f ? c / 12.92f : pow((c + 0.055f) / 1.055f, 2.4f);
}

float3 toSrgb(float3 c)
{
	c = saturate(c);
	return c <= 0.0031308f ? c * 12.92f : 1.055f * pow(c, 1.0f / 2.4f) - 0.055f;
}

float brightness(float3 c)
{
	return max(c.r, max(c.g, c.b));
}

// The part of a colour above the threshold, with a soft start (quadratic over 2 * knee).
float3 brightPart(float3 c)
{
	const float b = brightness(c);
	float soft = clamp(b - g_threshold + g_knee, 0.0f, 2.0f * g_knee);
	soft = soft * soft / (4.0f * g_knee + 1e-5f);
	const float contribution = max(soft, b - g_threshold) / max(b, 1e-5f);
	return c * contribution;
}

// The 13 taps around uv: a centre box, four inner boxes and four outer boxes (weights 0.5 for
// the inner box, 0.125 for each of the four overlapping outer ones).
void taps13(float2 uv, out float4 inner[4], out float4 outer[9])
{
	const float2 t = g_sourceTexel;
	outer[0] = g_source.SampleLevel(g_linearClamp, uv + t * float2(-2, -2), 0);
	outer[1] = g_source.SampleLevel(g_linearClamp, uv + t * float2( 0, -2), 0);
	outer[2] = g_source.SampleLevel(g_linearClamp, uv + t * float2( 2, -2), 0);
	outer[3] = g_source.SampleLevel(g_linearClamp, uv + t * float2(-2,  0), 0);
	outer[4] = g_source.SampleLevel(g_linearClamp, uv,                         0);
	outer[5] = g_source.SampleLevel(g_linearClamp, uv + t * float2( 2,  0), 0);
	outer[6] = g_source.SampleLevel(g_linearClamp, uv + t * float2(-2,  2), 0);
	outer[7] = g_source.SampleLevel(g_linearClamp, uv + t * float2( 0,  2), 0);
	outer[8] = g_source.SampleLevel(g_linearClamp, uv + t * float2( 2,  2), 0);
	inner[0] = g_source.SampleLevel(g_linearClamp, uv + t * float2(-1, -1), 0);
	inner[1] = g_source.SampleLevel(g_linearClamp, uv + t * float2( 1, -1), 0);
	inner[2] = g_source.SampleLevel(g_linearClamp, uv + t * float2(-1,  1), 0);
	inner[3] = g_source.SampleLevel(g_linearClamp, uv + t * float2( 1,  1), 0);
}

float karisWeight(float3 c)
{
	return 1.0f / (1.0f + brightness(c));
}

// What glows is in the picture's encoding (sRGB-like), but may sum up above 1 where several
// additive draws overlap. With a source limit a pixel counts at most that much (hue kept), so that
// a stack of overlapping particles (superweapons) glows like the light the picture shows there,
// not like the sum of every particle; without one, decoded without clamping.
float3 glowToLinear(float3 c)
{
	c = max(c, 0.0f);
	const float limit = g_glowInfo.x;
	if (limit > 0.0f)
	{
		const float b = max(c.r, max(c.g, c.b));
		c *= min(1.0f, limit / max(b, 1e-5f));
	}
	return pow(max(c, 0.0f), 2.2f);
}

// What glows, and in alpha the brightness of its part without heat: the lit windows (W3DMaterial.hlsl
// GLOW_WINDOWS) mark their pixels with a large alpha, far above what additive draws add up to. The
// heat shimmer leaves it out; without lit windows alpha is exactly 0.
float4 glowPart(float4 source)
{
	const float3 c = brightPart(glowToLinear(source.rgb));
	// Also where a window covers only a part of the pixel or of the filter: the rest there is dark.
	return float4(c, brightness(c) * saturate((source.a - 512.0f) / 128.0f));
}

// First pass: what glows (full size) into the first glow texture (half size), in linear
// light, above the threshold, each group weighed by its brightness.
float4 psPrefilter(Interpolants i) : SV_Target
{
	const float2 uv = i.uv;
	const float4 position = i.position;
	float4 inner[4];
	float4 outer[9];
	taps13(uv, inner, outer);
	[unroll] for (int k = 0; k < 4; ++k) inner[k] = glowPart(inner[k]);
	[unroll] for (int j = 0; j < 9; ++j) outer[j] = glowPart(outer[j]);

	const float4 g0 = (inner[0] + inner[1] + inner[2] + inner[3]) * 0.25f;
	const float4 g1 = (outer[0] + outer[1] + outer[3] + outer[4]) * 0.25f;
	const float4 g2 = (outer[1] + outer[2] + outer[4] + outer[5]) * 0.25f;
	const float4 g3 = (outer[3] + outer[4] + outer[6] + outer[7]) * 0.25f;
	const float4 g4 = (outer[4] + outer[5] + outer[7] + outer[8]) * 0.25f;
	const float w0 = karisWeight(g0.rgb) * 0.5f;
	const float w1 = karisWeight(g1.rgb) * 0.125f;
	const float w2 = karisWeight(g2.rgb) * 0.125f;
	const float w3 = karisWeight(g3.rgb) * 0.125f;
	const float w4 = karisWeight(g4.rgb) * 0.125f;
	return (g0 * w0 + g1 * w1 + g2 * w2 + g3 * w3 + g4 * w4) / (w0 + w1 + w2 + w3 + w4);
}

// Further passes down: a glow texture into the next one, half its size.
float4 psDownsample(Interpolants i) : SV_Target
{
	const float2 uv = i.uv;
	const float4 position = i.position;
	float4 inner[4];
	float4 outer[9];
	taps13(uv, inner, outer);
	float4 c = (inner[0] + inner[1] + inner[2] + inner[3]) * (0.5f / 4.0f);
	c += (outer[0] + outer[1] + outer[3] + outer[4]) * (0.125f / 4.0f);
	c += (outer[1] + outer[2] + outer[4] + outer[5]) * (0.125f / 4.0f);
	c += (outer[3] + outer[4] + outer[6] + outer[7]) * (0.125f / 4.0f);
	c += (outer[4] + outer[5] + outer[7] + outer[8]) * (0.125f / 4.0f);
	return c;
}

// The 3x3 tent around uv in the texture read.
float4 tent9(float2 uv)
{
	const float2 t = g_sourceTexel * g_upsampleRadius;
	float4 c = g_source.SampleLevel(g_linearClamp, uv, 0) * 4.0f;
	c += (g_source.SampleLevel(g_linearClamp, uv + float2(-t.x, 0), 0)
		+ g_source.SampleLevel(g_linearClamp, uv + float2( t.x, 0), 0)
		+ g_source.SampleLevel(g_linearClamp, uv + float2(0, -t.y), 0)
		+ g_source.SampleLevel(g_linearClamp, uv + float2(0,  t.y), 0)) * 2.0f;
	c += g_source.SampleLevel(g_linearClamp, uv + float2(-t.x, -t.y), 0)
		+ g_source.SampleLevel(g_linearClamp, uv + float2( t.x, -t.y), 0)
		+ g_source.SampleLevel(g_linearClamp, uv + float2(-t.x,  t.y), 0)
		+ g_source.SampleLevel(g_linearClamp, uv + float2( t.x,  t.y), 0);
	return c * (1.0f / 16.0f);
}

// Passes up: the smaller glow texture, tent-filtered, added onto the next larger one
// (the pipeline blends ONE + ONE).
float4 psUpsample(Interpolants i) : SV_Target
{
	const float2 uv = i.uv;
	const float4 position = i.position;
	return tent9(uv);
}

// Last pass: picture + glow in linear light, back to sRGB. Reads the picture exactly (one
// texel per pixel), the glow tent-filtered from half size. The picture's alpha is kept.
// Shockwaves: each a ring around its centre, as wide as 0.35 of its radius, through which the
// picture is shifted along the radius (out on the outer half, in on the inner, a lens). The
// shift in pixels: strength * x * (1 - x^2)^2, x the place across the ring (-1..1).
float2 shockwaveShift(float2 p)
{
	float2 shift = 0.0f;
	const int count = (int)g_waveInfo.x;
	[loop] for (int k = 0; k < count; ++k)
	{
		const float4 w = g_waves[k];
		const float2 d = p - w.xy;
		const float dist = length(d);
		const float width = max(w.z * 0.35f, 4.0f);
		const float x = (dist - w.z) / width;
		if (abs(x) < 1.0f)
		{
			const float s = 1.0f - x * x;
			shift += (d / max(dist, 1.0f)) * (w.w * x * s * s);
		}
	}
	return shift;
}

// Heat shimmer: above what glows (fire, explosions, exhaust flames) the picture wavers, as
// seen through hot air. Where: the glow a little below the pixel (hot air rises), so the
// shimmer stands over the flames and reaches above them. How: smooth noise that rises with
// time, in pixels at 1080 lines so it looks the same in every resolution. Only the client's
// clock moves it.
float hash12(float2 p)
{
	float3 p3 = frac(float3(p.x, p.y, p.x) * 0.1031f);
	p3 += dot(p3, p3.yzx + 33.33f);
	return frac((p3.x + p3.y) * p3.z);
}

float valueNoise(float2 p)
{
	const float2 i = floor(p);
	const float2 f = frac(p);
	const float2 u = f * f * (3.0f - 2.0f * f);
	return lerp(lerp(hash12(i), hash12(i + float2(1, 0)), u.x),
		lerp(hash12(i + float2(0, 1)), hash12(i + float2(1, 1)), u.x), u.y);
}

// How hot the air at uv is (0..1): the strongest glow a little below it. The faint far
// halo of the glow (and of small lamps at night) stays still: heat starts at a clear glow.
float hotPart(float4 glow)
{
	return max(brightness(glow.rgb) - glow.a, 0.0f); // alpha: lit windows, glowPart
}

float heatAt(float2 uv)
{
	const float a = hotPart(g_glow.SampleLevel(g_linearClamp, uv + float2(0.0f, 0.010f), 0));
	const float b = hotPart(g_glow.SampleLevel(g_linearClamp, uv + float2(0.0f, 0.028f), 0));
	return smoothstep(0.03f, 0.2f, max(a, b * 0.8f));
}

float2 heatShimmerShift(float2 p, float2 uv)
{
	const float heat = heatAt(uv);
	float2 shift = 0.0f;
	[branch] if (heat > 0.001f)
	{
		const float2 q = p * (1080.0f * g_waveInfo.z); // pixels at 1080 lines
		const float t = g_time;
		const float2 coarse = float2(valueNoise(q / 11.0f + float2(0.0f, t * 2.2f)),
			valueNoise(q / 11.0f + float2(19.7f, t * 2.2f + 7.3f)));
		const float2 fine = float2(valueNoise(q / 5.0f + float2(41.3f, t * 4.1f)),
			valueNoise(q / 5.0f + float2(3.1f, t * 4.1f + 23.9f)));
		const float2 n = (coarse * 2.0f - 1.0f) + (fine * 2.0f - 1.0f) * 0.5f;
		shift = n * (g_heatShimmer * heat);
	}
	return shift;
}

// Lens flares (Grafik-Gesamtplan E1): where a very bright light is reported (the particle cannon's
// beam on the ground), light scattered in a camera lens: a thin bright streak and a softer band,
// both long and sideways, a halo as large as the light, and faint coloured ghosts on the line
// from the light through the middle of the picture. Sizes in picture heights, so they look the
// same in every resolution. Linear light, added like the glow.
float3 lensFlares(float2 p)
{
	float3 c = 0.0f;
	const int count = (int)g_glowInfo.y;
	const float h = 1.0f / g_waveInfo.z;           // picture height in pixels
	const float2 middle = 0.5f / g_waveInfo.yz;    // middle of the picture in pixels
	[loop] for (int k = 0; k < count; ++k)
	{
		const float4 f = g_flares[k];
		const float s = f.z;
		// The light's colour (the beam's outer glow): the streaks take it mostly, the halo partly,
		// so a blue beam flares blue white and a magenta one pink.
		const float3 light = g_flareColors[k].rgb;
		const float3 streakTint = lerp(light, 1.0f, 0.35f);
		const float3 haloTint = lerp(light, 1.0f, 0.6f);
		const float2 d = (p - f.xy) / h;
		const float ax = abs(d.x);
		const float thin = exp(-ax / 0.6f) * exp(-(d.y * d.y) / (0.0022f * 0.0022f));
		const float band = exp(-ax / 0.22f) * exp(-(d.y * d.y) / (0.012f * 0.012f));
		c += streakTint * (thin * 1.6f + band * 0.35f) * s;
		const float r = length(d);
		const float size = max(f.w / h, 0.01f);
		c += haloTint * (exp(-r / (size * 0.6f)) * 1.2f + exp(-r / (size * 3.0f)) * 0.25f) * s;
		const float2 axis = (middle - f.xy) / h;
		[unroll] for (int g = 0; g < 3; ++g)
		{
			const float t = g == 0 ? 0.55f : (g == 1 ? 1.25f : 1.7f);
			const float radius = g == 0 ? 0.035f : (g == 1 ? 0.07f : 0.025f);
			const float3 tint = streakTint * (g == 0 ? float3(0.8f, 1.0f, 1.0f) : (g == 1 ? float3(1.0f, 0.8f, 1.0f) : float3(0.8f, 1.0f, 0.9f)));
			const float gd = length(p / h - (f.xy / h + axis * t));
			c += tint * ((1.0f - smoothstep(radius * 0.6f, radius, gd)) * 0.04f * s);
		}
	}
	return c;
}

// Sharpness (Grafik C3): the picture against the four pixels around it. How much depends on the
// contrast already there: fine structure on a wall gets the full share, a hard edge (a roof
// against the ground, a wire) almost none, so nothing gets bright or dark seams.
float3 sharpen(float3 c, float2 uv, float strength)
{
	const float2 t = g_finishInfo.zw;
	const float3 l = g_source.SampleLevel(g_linearClamp, uv - float2(t.x, 0.0f), 0).rgb;
	const float3 r = g_source.SampleLevel(g_linearClamp, uv + float2(t.x, 0.0f), 0).rgb;
	const float3 u = g_source.SampleLevel(g_linearClamp, uv - float2(0.0f, t.y), 0).rgb;
	const float3 d = g_source.SampleLevel(g_linearClamp, uv + float2(0.0f, t.y), 0).rgb;
	const float3 weights = float3(0.299f, 0.587f, 0.114f);
	const float3 low = min(c, min(min(l, r), min(u, d)));
	const float3 high = max(c, max(max(l, r), max(u, d)));
	const float contrast = dot(high - low, weights);
	const float share = strength * saturate(1.0f - contrast * 1.6f);
	// Only the brightness is sharpened: no coloured fringes. Never past the neighbours by more
	// than a quarter of their contrast.
	const float detail = dot(c - (l + r + u + d) * 0.25f, weights) * share;
	return saturate(c + clamp(detail, -0.25f * contrast - 0.004f, 0.25f * contrast + 0.004f));
}

// Colour grading (Grafik C3), on the picture's encoding: a soft contrast around the middle
// that leaves the deep shadows alone (night stays readable), highlights that ease off instead of
// clipping, shadows a trace cooler and lights a trace warmer, pale colours a little fuller while
// strong ones (house colours, fire) stay as they are.
float3 grade(float3 c, float strength)
{
	const float3 weights = float3(0.299f, 0.587f, 0.114f);
	const float b = dot(c, weights);
	// First the middle a little up, so that dark maps do not get darker by the contrast (and the
	// ambient occlusion, which only takes light away) as a whole.
	const float lifted = pow(max(b, 1e-4f), 0.90f);
	const float curve = lifted * (1.0f - lifted) * (2.0f * lifted - 1.0f) * 0.85f;
	const float bent = lifted + curve * (lifted < 0.5f ? smoothstep(0.02f, 0.30f, lifted) : 0.8f);
	float3 g = c * (bent / max(b, 1e-4f));
	const float grey = dot(g, weights);
	const float most = max(g.r, max(g.g, g.b));
	const float fullness = (most - min(g.r, min(g.g, g.b))) / max(most, 1e-3f);
	g = lerp(grey, g, 1.0f + 0.14f * (1.0f - fullness) * saturate(fullness * 6.0f));
	const float light = smoothstep(0.25f, 0.85f, grey);
	g *= lerp(float3(0.975f, 1.0f, 1.03f), float3(1.02f, 1.0f, 0.965f), light);
	return saturate(lerp(c, g, strength));
}

float4 psComposite(Interpolants i) : SV_Target
{
	float2 uv = i.uv;
	const float4 position = i.position;
	float4 picture;
	[branch] if (g_waveInfo.x > 0.0f || g_heatShimmer > 0.0f)
	{
		float2 shift = 0.0f;
		[branch] if (g_waveInfo.x > 0.0f)
		{
			shift += shockwaveShift(position.xy);
		}
		[branch] if (g_heatShimmer > 0.0f)
		{
			shift += heatShimmerShift(position.xy, uv);
		}
		uv = (position.xy - shift) * g_waveInfo.yz;
		picture = g_source.SampleLevel(g_linearClamp, uv, 0);
	}
	else
	{
		picture = g_source.Load(int3(int2(position.xy), 0));
	}
	[branch] if (g_finishInfo.x > 0.0f)
	{
		picture.rgb = sharpen(picture.rgb, uv, g_finishInfo.x);
	}
	// Without the glow: only the finish, on the picture's encoding (nothing to decode).
	[branch] if (g_strength <= 0.0f)
	{
		if (g_finishInfo.y > 0.0f)
		{
			picture.rgb = grade(picture.rgb, g_finishInfo.y);
		}
		return picture;
	}
	const float2 t = g_sourceTexel * g_upsampleRadius; // here: the glow's texel
	float3 glow = g_glow.SampleLevel(g_linearClamp, uv, 0).rgb * 4.0f;
	glow += (g_glow.SampleLevel(g_linearClamp, uv + float2(-t.x, 0), 0).rgb
		+ g_glow.SampleLevel(g_linearClamp, uv + float2( t.x, 0), 0).rgb
		+ g_glow.SampleLevel(g_linearClamp, uv + float2(0, -t.y), 0).rgb
		+ g_glow.SampleLevel(g_linearClamp, uv + float2(0,  t.y), 0).rgb) * 2.0f;
	glow += g_glow.SampleLevel(g_linearClamp, uv + float2(-t.x, -t.y), 0).rgb
		+ g_glow.SampleLevel(g_linearClamp, uv + float2( t.x, -t.y), 0).rgb
		+ g_glow.SampleLevel(g_linearClamp, uv + float2(-t.x,  t.y), 0).rgb
		+ g_glow.SampleLevel(g_linearClamp, uv + float2( t.x,  t.y), 0).rgb;
	glow *= 1.0f / 16.0f;
	glow *= g_strength;
	// The levels add up, so a large bright area glows several times its brightness. Above half
	// the limit the glow eases towards the limit (hue kept); small lights stay as they are.
	const float limit = g_waveInfo.w;
	[branch] if (limit > 0.0f)
	{
		const float knee = 0.5f * limit;
		const float b = brightness(glow);
		if (b > knee)
		{
			const float over = b - knee;
			glow *= (knee + over / (1.0f + over / (limit - knee))) / b;
		}
	}
	[branch] if (g_glowInfo.y > 0.0f)
	{
		glow += lensFlares(position.xy);
	}
	const float3 c = toLinear(picture.rgb) + glow;
	float3 result = toSrgb(c);
	[branch] if (g_finishInfo.y > 0.0f)
	{
		result = grade(result, g_finishInfo.y);
	}
	return float4(result, picture.a);
}
