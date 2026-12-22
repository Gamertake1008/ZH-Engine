// Shield.hlsl
// Energy shields (General Mercer): what one sees of a unit's shield when it is hit: a bent wall of
// honeycombs in front of the unit (W3DShieldFx.cpp), for a moment. No texture, the combs are made here.
//
//   uv 0   = the place on the wall, in combs: x from its middle, y from its foot
//   normal = xy: where the hit landed, in combs too, z: half the width of the wall in combs
//   uv 1   = x: age 0..1, y: kind (0 hit, 1 break, 2 power failure, 3 hit with a newer one on the same wall)
//   colour = r: 0..1 across the wall, g: 0..1 from foot to top, b: height of the wall in combs / 25.5,
//            alpha: strength of the hit
//
// The result is premultiplied (ONE / INV_SRC_ALPHA). It covers a part of what is behind it: added
// alone, violet on bright sand would turn pink, the colour of a team.
//
// GLOW: a part of the colour goes into the glow target too, all of it would wash out the combs. Less of
// the red: glow on top of the colour must not turn it magenta (Render/PostEffects.h).

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"

// Neon violet 741AFF. The team colour magenta is FF00FF: this one has less than half its red.
static const float3 ShieldColour = float3(0.455f, 0.102f, 1.0f);

struct VSOut
{
	float4 position : SV_Position;
	float4 colour   : COLOR0;
	float2 place    : TEXCOORD0;
	nointerpolation float3 hit : TEXCOORD1; // xy the hit, z half the width
	nointerpolation float2 state : TEXCOORD2; // age, kind
	float  fog      : FOG;
};

VSOut vsMain(VSIn vin)
{
	const W3DVertex v = w3dVertex(vin);
	VSOut o;
	o.position = v.position;
	o.colour = vin.color1;
	o.place = vin.uv[0].xy;
	o.hit = vin.normal;
	o.state = vin.uv[1].xy;
	o.fog = v.fog;
	return o;
}

float hash(float2 p)
{
	const float3 q = frac(float3(p.xyx) * float3(0.1031f, 0.1030f, 0.0973f));
	const float3 r = q + dot(q, q.yzx + 33.33f);
	return frac((r.x + r.y) * r.z);
}

/// The honeycomb p lies in: xy its centre, z the distance to its border (0 on it, 0.5 in the centre).
float3 honeycomb(float2 p)
{
	const float2 s = float2(1.0f, 1.7320508f);
	const float2 a = (frac(p / s) - 0.5f) * s;
	const float2 b = (frac(p / s + 0.5f) - 0.5f) * s;
	const float2 g = dot(a, a) < dot(b, b) ? a : b;
	const float2 q = abs(g);
	return float3(p - g, 0.5f - max(q.x, dot(q, s * 0.5f)));
}

float4 shield(VSOut pin)
{
	const float2 p = pin.place;
	const float age = pin.state.x;
	const float kind = pin.state.y;
	const float strength = pin.colour.a;
	const float halfWidth = pin.hit.z;
	const float height = pin.colour.b * 25.5f;

	const float3 cell = honeycomb(p);
	const float random = hash(floor(cell.xy * 2.0f + 0.5f) + 17.0f);

	// The wall ends with whole combs, its upper corners are rounded.
	const float2 middle = float2(cell.x / halfWidth, cell.y / height);
	const float2 corner = max(float2(abs(middle.x), middle.y) - float2(0.55f, 0.50f), 0.0f) / float2(0.45f, 0.50f);
	const float inWall = step(length(corner), 0.93f) * step(0.0f, middle.y);

	const float cellAway = length(cell.xy - pin.hit.xy) / halfWidth; // 1 = half the wall
	const float away = length(p - pin.hit.xy) / halfWidth;

	const float width = max(max(fwidth(p.x), fwidth(p.y)) * 0.6f, 0.001f);
	float border = 0.0f; // the lines
	float inside = 0.0f; // the area of the combs
	float white = 0.0f;  // towards white: the hottest parts

	if (kind < 0.5f || kind > 2.5f)
	{
		// A hit: a flash where it lands, a wave running outward from comb to comb, the whole wall
		// shows faintly behind it, then all of it fades.
		const float fade = 1.0f - age * age;
		const float wall = kind < 0.5f ? 0.34f * fade * smoothstep(0.0f, 0.10f, age + 0.03f) : 0.0f;
		const float near = exp(-cellAway * cellAway / 0.16f);
		const float front = age * 1.9f;
		const float wave = exp(-pow((cellAway - front) / 0.18f, 2.0f)) * saturate(1.0f - age * 1.1f);
		const float lit = saturate((near * fade * (0.60f + 0.40f * random) + wave * 0.85f) * strength + wall);
		const float lineWidth = 0.050f + 0.05f * lit;
		const float hexLine = 1.0f - smoothstep(lineWidth - width, lineWidth + width, cell.z);
		border = hexLine * lit * 1.5f;
		inside = lit * lit * 0.34f + wall * 0.22f + exp(-away * away / 0.025f) * fade * fade * strength * 0.9f;
		white = saturate(exp(-away * away / 0.010f) * pow(1.0f - age, 4.0f) + wave * hexLine * 0.30f);
	}
	else
	{
		// It breaks: all combs flare up, then one after the other shrinks and goes out, first where
		// the hit was. Without power the combs flicker and go out from the top down.
		const bool failure = kind > 1.5f;
		const float start = failure ? 0.10f + 0.40f * saturate(1.0f - middle.y) + 0.25f * random
			: 0.06f + 0.40f * saturate(cellAway * 0.6f) + 0.30f * random;
		const float gone = saturate((age - start) / 0.24f);
		const float shrink = gone * 0.5f;
		const float alive = step(shrink, cell.z) * (1.0f - gone);
		const float lineWidth = shrink + 0.075f;
		const float hexLine = 1.0f - smoothstep(lineWidth - width, lineWidth + width, cell.z);
		const float flash = failure ? 0.75f * (hash(float2(floor(age * 22.0f), random * 91.0f)) > 0.35f ? 1.0f : 0.35f)
			: 1.0f + 0.8f * exp(-age * 14.0f);
		border = hexLine * alive * flash * 1.3f;
		inside = alive * flash * (0.16f + 0.16f * exp(-age * 9.0f));
		// A comb that starts to go flashes up once.
		const float spark = failure ? 0.0f : exp(-pow((gone - 0.18f) / 0.12f, 2.0f));
		inside += alive * spark * 0.40f;
		// White only where the hit was.
		white = saturate((failure ? 0.0f : exp(-age * 16.0f - away * away * 5.0f)) + spark * 0.35f);
	}

	const float light = (border + inside) * inWall;
	const float3 colour = lerp(ShieldColour, float3(0.86f, 0.74f, 1.0f), saturate(white) * 0.80f);
	const float cover = saturate(light * 0.85f);
	// Not brighter than the colour itself: with more, red would catch up with blue and it would turn magenta.
	const float3 rgb = colour * min(light, 1.0f);
	// Fog dims it, it does not add the fog's colour.
	const float fogged = flags.w != 0 ? pin.fog : 1.0f;
	return float4(rgb, cover) * fogged;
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
	o.colour = shield(pin);
	o.glow = float4(o.colour.rgb * float3(0.30f, 0.40f, 0.50f), o.colour.a);
	return o;
}
#else
float4 psMain(VSOut pin) : SV_Target
{
	return shield(pin);
}
#endif
