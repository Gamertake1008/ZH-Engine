// Dome.hlsl
// Domes of energy (General Mercer, W3DDomeFx.cpp): a ball of honeycombs, every comb six triangles of its own.
// No texture. What happens comb after comb (closing, going out, a wave running over the hull) comes from the
// phase, which the CPU makes for each comb.
//
//   uv 0   = x: 1 in the middle of the comb, 0 on its border, + 2 * the colour of the player (EnergyColour.hlsli);
//            y: phase of the comb 0..1
//   uv 1   = x: kind + age 0..1, y: how far from the hit, 1 = as far as it reaches
//   normal = x: 1 = the hull faces the eye, 0 = seen from the side, below 0 = the far side, seen from inside;
//            y: 0 at the horizon, 1 at the top; z: height above the ground in world units
//   colour = r: random number of the comb, g: half its width in world units / 25.5, b: 0 in the fog of war,
//            alpha: strength
//
// Kinds: 0 it appears, 1 it stands (age * 600 s), 2 it holds a superweapon (age * 30 s), 3 it breaks,
// 4 its time is over, 5 a hit.
//
// Premultiplied (ONE / INV_SRC_ALPHA) and covering, like the shields (Shield.hlsl). GLOW: a part of the
// colour goes into the glow target too.

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"
#include "EnergyColour.hlsli"

static const float TwoPi = 6.2831853f;

struct VSOut
{
	float4 position : SV_Position;
	float4 colour   : COLOR0;
	float2 place    : TEXCOORD0;
	float3 hull     : TEXCOORD1; // facing, up, height above the ground
	float2 state    : TEXCOORD2; // kind + age, away from the hit
	nointerpolation float3 neon : TEXCOORD3; // the colour of the player
	float  fog      : FOG;
};

VSOut vsMain(VSIn vin)
{
	const W3DVertex v = w3dVertex(vin);
	VSOut o;
	o.position = v.position;
	o.colour = vin.color1;
	const float colour = floor(vin.uv[0].x / 2.0f);
	o.place = float2(vin.uv[0].x - colour * 2.0f, vin.uv[0].y);
	o.neon = unpackEnergyColour(colour);
	o.hull = vin.normal;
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

float bell(float x, float width)
{
	return exp(-x * x / (width * width));
}

float4 dome(VSOut pin)
{
	const float kind = floor(pin.state.x + 0.0001f);
	const float age = saturate(pin.state.x - kind);
	const float phase = pin.place.y;
	const float random = pin.colour.r;
	const float halfWidth = pin.colour.g * 25.5f;
	const float strength = pin.colour.a;
	const float up = pin.hull.y;
	const float height = max(pin.hull.z, 0.0f);

	const float border = pin.place.x * halfWidth; // world units to the border of the comb
	const float pixel = max(fwidth(border), 0.0001f);

	// The lines between the combs, never thinner than a pixel: farther away they get weaker instead.
	const float wanted = kind > 4.5f ? 0.55f : 0.38f;
	const float width = max(wanted, pixel * 0.75f);
	const float hexLine = (1.0f - smoothstep(width - pixel * 0.75f, width + pixel * 0.75f, border)) * min(wanted / width + 0.25f, 1.0f);
	const float soft = exp(-border / 1.3f); // a glow beside the lines

	// From the side one looks along the hull, there it is dense.
	const float rim = pow(saturate(1.0f - abs(pin.hull.x)), 2.2f);
	const float farSide = pin.hull.x < 0.0f ? 0.45f : 1.0f;

	// The standing hull: thin enough in front that one sees all that is in it.
	const float foot = exp(-height / 2.2f) * 1.1f + exp(-height / 15.0f) * 0.30f;
	const float lines = 0.20f + 0.80f * rim + foot * 0.8f;
	const float area = 0.050f + 0.36f * rim * rim + foot * 0.30f;

	float light = 0.0f;
	float white = 0.0f;

	if (kind < 0.5f)
	{
		// The combs close one after the other from the ground to the top, each from its middle outwards.
		const float grown = saturate((age * 1.40f - phase) / 0.32f);
		const float isThere = step(1.0f - grown, pin.place.x + 0.001f) * step(0.001f, grown);
		const float fresh = 1.0f - saturate((age * 1.40f - phase - 0.18f) / 0.34f);
		const float tip = bell(pin.place.x - (1.0f - grown), 0.16f) * step(grown, 0.999f);
		light = isThere * (hexLine * lines + area + fresh * (0.42f + 0.6f * hexLine)) + tip * isThere * 0.7f;
		white = isThere * fresh * 0.35f + tip * 0.5f;
	}
	else if (kind < 1.5f)
	{
		const float time = age * 600.0f;
		// A band of light runs up the hull every five seconds, here and there a comb lights up.
		const float band = bell(up - (frac(time / 5.0f) * 1.7f - 0.3f), 0.055f);
		const float blink = pow(saturate(sin((time / 7.5f + random) * TwoPi)), 24.0f) * step(0.55f, frac(random * 7.0f));
		const float breath = 0.94f + 0.06f * sin(time / 2.5f * TwoPi);
		light = (hexLine * lines + soft * 0.10f * lines + area) * breath + band * (hexLine * 0.55f + 0.07f) + blink * (0.13f + 0.35f * hexLine);
		white = band * hexLine * 0.25f + exp(-height / 1.0f) * 0.45f;
	}
	else if (kind < 2.5f)
	{
		// It holds against the superweapon and bursts at the seams: all lines glow, combs flicker, some drop out.
		const float time = age * 30.0f;
		const float flicker = hash(float2(floor(time * 18.0f), random * 91.0f));
		const float lost = step(random, saturate(time * 0.10f) * 0.35f) * step(0.35f, flicker);
		const float surge = 0.5f + 0.5f * sin(time * 11.0f);
		light = (hexLine * (lines * 1.5f + 0.40f + 0.25f * surge) + soft * 0.30f + area * 1.4f + 0.05f + step(0.86f, flicker) * 0.22f) * (1.0f - lost * 0.92f);
		white = hexLine * (0.25f + 0.25f * surge) + step(0.93f, flicker) * 0.4f;
	}
	else if (kind < 3.5f)
	{
		// A flash over all of it, then the combs fly off (that is done with their places) and burn out.
		const float gone = saturate((age - phase * 0.30f) / 0.70f);
		const float flash = exp(-age * 16.0f);
		const float glint = pow(saturate(sin((age * 5.0f + random) * TwoPi)), 6.0f); // the light catches it as it turns
		light = ((hexLine + soft * 0.55f) * 1.25f + 0.13f + glint * 0.30f + flash * 0.22f) * smoothstep(0.0f, 0.55f, 1.0f - gone);
		white = flash * 0.55f + glint * 0.35f + (1.0f - gone) * hexLine * 0.30f;
	}
	else if (kind < 4.5f)
	{
		// Its time is over: from the top to the ground the combs shrink and go out.
		const float gone = saturate((age * 1.40f - phase) / 0.32f);
		const float isThere = step(gone, pin.place.x + 0.001f) * step(gone, 0.999f);
		const float tip = bell(pin.place.x - gone, 0.14f) * step(0.001f, gone);
		light = isThere * ((hexLine * lines + area) + tip * 0.8f);
		white = tip * 0.4f;
	}
	else
	{
		// A hit: a flash where it lands and a wave from comb to comb.
		const float away = pin.state.y;
		const float fade = 1.0f - age;
		const float wave = bell(phase - age * 1.10f, 0.17f) * sqrt(fade);
		const float near = exp(-phase * phase / 0.05f) * fade * fade;
		const float core = exp(-away * away / 0.012f) * fade * fade * fade;
		const float edge = saturate((1.0f - away) * 5.0f);
		light = ((hexLine * 1.7f + soft * 0.55f + 0.24f) * (wave + near) + near * 0.25f + core * 0.9f) * edge * strength;
		white = core + near * 0.35f + wave * hexLine * 0.45f;
	}

	light *= farSide * pin.colour.b;
	if (kind < 4.5f)
		light *= strength;

	const float3 colour = heatEnergyColour(pin.neon, white, 0.65f);
	const float cover = saturate(light * 0.80f);
	// Not brighter than the colour itself: with more, its weaker parts would catch up and it would turn into another one.
	const float3 rgb = colour * min(light, 1.0f);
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
	o.colour = dome(pin);
	o.glow = float4(o.colour.rgb * 0.36f, o.colour.a);
	return o;
}
#else
float4 psMain(VSOut pin) : SV_Target
{
	return dome(pin);
}
#endif
