// Rail.hlsl
// The shot of a railgun (General Mercer, W3DRailFx.cpp): a white hot beam that is gone at once, a spiral
// around it that opens and fades, and where it went through something a flash and a ring. No texture.
//
//   uv 1   = x: age 0..1 (1.13 s), y: kind (0 beam, 1 flash, 2 ring) + 8 * the colour of the player
//            (EnergyColour.hlsli)
//   beam:    uv 0 = x: way from the muzzle, y: away from its middle, both in world units
//            normal = x: width of the beam, y: turn of the spiral 0..1, z: length (negative: ends in the open air)
//   others:  uv 0 = the place on the quad, -1..1; normal.y as above; alpha = strength of the hit
//
// Premultiplied (ONE / INV_SRC_ALPHA) and covering, like the shields (Shield.hlsl): added alone, a colour on
// bright sand would turn into another one. GLOW: a part of the colour goes into the glow target too.

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"
#include "EnergyColour.hlsli"

static const float Seconds = 34.0f / 30.0f;

struct VSOut
{
	float4 position : SV_Position;
	float4 colour   : COLOR0;
	float2 place    : TEXCOORD0;
	nointerpolation float3 beam : TEXCOORD1;
	nointerpolation float2 state : TEXCOORD2; // age, kind
	nointerpolation float3 neon : TEXCOORD3; // the colour of the player
	float  fog      : FOG;
};

VSOut vsMain(VSIn vin)
{
	const W3DVertex v = w3dVertex(vin);
	VSOut o;
	o.position = v.position;
	o.colour = vin.color1;
	o.place = vin.uv[0].xy;
	o.beam = vin.normal;
	const float colour = floor(vin.uv[1].y / 8.0f);
	o.state = float2(vin.uv[1].x, vin.uv[1].y - colour * 8.0f);
	o.neon = unpackEnergyColour(colour);
	o.fog = v.fog;
	return o;
}

float hash(float p)
{
	p = frac(p * 0.1031f);
	p *= p + 33.33f;
	return frac(p * (p + p));
}

/// Smooth noise along a line, 0..1.
float noise(float x)
{
	const float i = floor(x);
	const float f = x - i;
	return lerp(hash(i), hash(i + 1.0f), f * f * (3.0f - 2.0f * f));
}

/// A soft line, never thinner than a pixel: a thinner one gets weaker instead.
float softLine(float away, float width, float pixel)
{
	const float drawn = max(width, pixel * 0.8f);
	return exp(-away * away / (drawn * drawn)) * (width / drawn);
}

/// x: how much light, y: how white
float2 beamLight(VSOut pin)
{
	const float t = pin.state.x * Seconds;
	const float way = pin.place.x;
	const float away = pin.place.y;
	const float width = pin.beam.x;
	const float turn = pin.beam.y * 6.2831853f;
	const float total = abs(pin.beam.z);
	const float pixel = fwidth(away);

	// The beam itself: full for a tenth of a second, then it gets thin and goes out.
	const float hot = saturate(1.35f - t * 4.2f);
	const float core = softLine(away, width * (0.20f + 0.42f * hot * hot), pixel) * hot;
	const float shine = exp(-abs(away) / (width * 1.15f)) * hot * hot * 0.75f;

	// Two strands around it, half a turn apart. They open and turn on; what is in front is brighter.
	const float open = width * (0.60f + 2.30f * (1.0f - exp(-t * 3.2f)));
	const float turns = 6.2831853f / (width * 9.0f);
	const float fade = saturate(1.0f - pin.state.x);
	float strands = 0.0f;
	[unroll] for (int i = 0; i < 2; ++i)
	{
		const float angle = way * turns + turn + i * 3.1415927f - t * 5.0f;
		const float bend = open * turns * cos(angle);
		const float off = (away - open * sin(angle)) / sqrt(1.0f + bend * bend);
		// It does not fade evenly: it breaks up into pieces.
		const float piece = noise(way / (width * 3.2f) + i * 57.0f + pin.beam.y * 91.0f);
		const float there = smoothstep(pin.state.x * 1.25f - 0.45f, pin.state.x * 1.25f - 0.15f, piece);
		const float thread = softLine(off, width * (0.25f + 0.12f * pin.state.x), pixel)
			+ 0.38f * exp(-abs(off) / (width * 0.60f));
		strands += thread * (0.62f + 0.38f * cos(angle)) * there;
	}
	strands *= fade;

	// A thin haze where the beam was.
	const float haze = exp(-away * away / (open * open * 0.55f)) * 0.22f * fade
		* (0.35f + 0.65f * noise(way / (width * 5.0f) - t * 1.5f + pin.beam.y * 37.0f));

	// It begins and ends softly.
	const float begin = saturate(way / (width * 1.5f));
	const float rest = total - way;
	const float end = pin.beam.z < 0.0f ? smoothstep(0.0f, min(total * 0.4f, 45.0f), rest) : saturate(rest / (width * 0.6f));
	const float light = (core * 1.6f + shine + strands * 1.25f + haze) * begin * end;
	return float2(light, saturate(core * 1.5f + shine * hot * 0.35f));
}

float2 flashLight(VSOut pin)
{
	const float t = pin.state.x * Seconds;
	const float strength = pin.colour.a;
	const float2 p = pin.place;
	const float r = length(p);
	if (r >= 1.0f)
		return 0.0f;

	const float hot = exp(-t * 11.0f);
	const float ball = exp(-r * r / (0.055f + 0.05f * hot)) * hot * 1.5f;
	// Rays of different lengths, they run outward.
	const float angle = atan2(p.y, p.x) / 6.2831853f + 0.5f;
	const float ray = angle * 17.0f + pin.beam.y * 40.0f;
	const float id = floor(ray);
	const float reach = 0.30f + 0.65f * hash(id + pin.beam.y * 311.0f);
	const float thin = abs(frac(ray) - 0.5f) * 2.0f;
	const float front = reach * (1.0f - exp(-t * 14.0f));
	const float rays = saturate(1.0f - thin * (0.7f + r * 2.2f)) * smoothstep(front - 0.35f, front, r) * (1.0f - smoothstep(front, front + 0.05f, r)) * exp(-t * 6.0f);
	const float edge = 1.0f - smoothstep(0.75f, 1.0f, r);
	return float2((ball + rays * 0.9f) * (0.45f + 0.55f * strength) * edge, saturate(ball * 0.9f + rays * 0.35f));
}

float2 ringLight(VSOut pin)
{
	const float t = pin.state.x * Seconds;
	const float strength = pin.colour.a;
	const float2 p = pin.place;
	const float r = length(p);
	if (r >= 1.0f)
		return 0.0f;

	const float radius = 0.12f + 0.80f * (1.0f - exp(-t * 4.5f));
	const float fade = pow(saturate(1.0f - pin.state.x * 1.25f), 1.8f);
	const float pixel = fwidth(r);
	const float front = softLine(r - radius, 0.045f * (1.0f - 0.5f * pin.state.x), pixel);
	// Behind the front it is a thin film.
	const float film = r < radius ? pow(r / radius, 5.0f) * 0.30f : 0.0f;
	const float angle = atan2(p.y, p.x) / 6.2831853f + 0.5f;
	const float uneven = 0.55f + 0.45f * noise(angle * 12.0f + pin.beam.y * 70.0f);
	const float edge = 1.0f - smoothstep(0.93f, 1.0f, r);
	return float2((front + film) * fade * uneven * (0.35f + 0.65f * strength) * edge, front * exp(-t * 9.0f) * 0.8f);
}

float4 rail(VSOut pin)
{
	const float2 light = pin.state.y < 0.5f ? beamLight(pin) : (pin.state.y < 1.5f ? flashLight(pin) : ringLight(pin));
	const float3 colour = heatEnergyColour(pin.neon, light.y, 0.86f);
	// Not brighter than the colour itself, or its weaker parts would catch up: another colour.
	const float bright = min(light.x, 1.0f);
	const float fogged = flags.w != 0 ? pin.fog : 1.0f;
	return float4(colour * bright, saturate(light.x * 0.85f)) * fogged;
}

#ifdef GLOW
struct PSOut
{
	float4 colour : SV_Target0;
	float4 glow   : SV_Target1;
};

PSOut psMain(VSOut pin)
{
	PSOut o;
	o.colour = rail(pin);
	o.glow = float4(o.colour.rgb * 0.50f, o.colour.a);
	return o;
}
#else
float4 psMain(VSOut pin) : SV_Target
{
	return rail(pin);
}
#endif
