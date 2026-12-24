// Lightning.hlsl
// Bolts of lightning and power cables (W3DLightningFx.cpp). No texture.
//
//   uv 1   = x: age 0..1 (cables: seconds), y: kind (0 bolt, 1 flash, 2 cable with power, 3 cable without, 4 edge of an area)
//            + 8 * the colour (EnergyColour.hlsli)
//   ribbon:  uv 0 = x: way from its begin, y: away from its middle, both in world units
//            normal = x: its width, y: a random number 0..1, z: its length; alpha = strength
//   flash:   uv 0 = the place on the quad, -1..1
//
// Premultiplied (ONE / INV_SRC_ALPHA) like Rail.hlsl. GLOW: a part of it goes into the glow target too.

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"
#include "EnergyColour.hlsli"

struct VSOut
{
	float4 position : SV_Position;
	float4 colour   : COLOR0;
	float2 place    : TEXCOORD0;
	float3 ribbon   : TEXCOORD1;
	nointerpolation float2 state : TEXCOORD2; // age, kind
	nointerpolation float3 neon : TEXCOORD3;
	float  fog      : FOG;
};

VSOut vsMain(VSIn vin)
{
	const W3DVertex v = w3dVertex(vin);
	VSOut o;
	o.position = v.position;
	o.colour = vin.color1;
	o.place = vin.uv[0].xy;
	o.ribbon = vin.normal;
	const float colour = floor(vin.uv[1].y / 8.0f);
	o.state = float2(vin.uv[1].x, vin.uv[1].y - colour * 8.0f);
	o.neon = unpackEnergyColour(colour);
	o.fog = v.fog;
	return o;
}

/// A soft line, never thinner than a pixel: a thinner one gets weaker instead.
float softLine(float away, float width, float pixel)
{
	const float drawn = max(width, pixel * 0.8f);
	return exp(-away * away / (drawn * drawn)) * (width / drawn);
}

/// Bright at once, then it flickers out.
float flicker(float age, float seed)
{
	const float beat = 0.72f + 0.28f * sin(age * 41.0f + seed * 50.0f);
	return saturate((1.0f - age) * 1.8f) * beat;
}

/// Lightning must not blind the player: this is the most a bolt covers and how much of it goes into the glow.
static const float BoltLight = 0.50f;
static const float FlashLight = 0.22f;
static const float BoltGlow = 0.12f;

/// rgb and what it covers
float4 energy(VSOut pin)
{
	const float kind = pin.state.y;
	const float seed = pin.ribbon.y;

	if (kind > 0.5f && kind < 1.5f)
	{
		const float r = length(pin.place);
		const float edge = saturate(1.0f - r);
		const float hot = flicker(pin.state.x, seed) * pin.colour.a;
		const float ball = exp(-r * r / 0.05f) * hot;
		const float shine = edge * edge * 0.55f * hot;
		const float light = min(ball + shine, 1.0f) * FlashLight;
		return float4(heatEnergyColour(pin.neon, ball, 0.35f) * light, light * 0.5f);
	}

	const float width = pin.ribbon.x;
	const float away = pin.place.y;
	const float pixel = fwidth(away);
	if (kind < 0.5f)
	{
		const float hot = flicker(pin.state.x, seed) * pin.colour.a;
		const float core = softLine(away, width * 0.55f, pixel) * hot;
		// To zero at the edge of the ribbon.
		const float rim = saturate(1.0f - abs(away) / (width * 7.0f));
		const float shine = exp(-abs(away) / (width * 1.7f)) * rim * hot * 0.30f;
		const float light = min(core * 1.3f + shine, 1.0f) * BoltLight;
		return float4(heatEnergyColour(pin.neon, core * 1.2f, 0.55f) * light, light * 0.9f);
	}

	if (kind > 3.5f)
	{
		// Long dashes that creep along the edge. Calm: one looks at it for a long time.
		const float dash = smoothstep(0.0f, 0.12f, abs(frac(pin.place.x / 26.0f - pin.state.x * 0.25f) - 0.5f) - 0.06f);
		const float rim = saturate(1.0f - abs(away) / (width * 5.0f));
		const float light = min(softLine(away, width * 0.6f, pixel) * (0.35f + 0.65f * dash) + rim * rim * 0.22f, 1.0f) * pin.colour.a;
		return float4(pin.neon * light, light * 0.7f);
	}

	// The cable itself is black rubber, a little lighter on its upper side.
	const float solid = saturate((width - abs(away)) / max(pixel, 0.001f) + 0.5f) * saturate(width * 2.0f / max(pixel, 0.001f));
	float4 result = float4(float3(0.055f, 0.050f, 0.048f) * solid, solid);
	if (kind < 2.5f)
	{
		// Light that runs from the power plant outward.
		const float run = frac(pin.place.x / 95.0f - pin.state.x * 0.9f + seed);
		const float pulse = exp(-(1.0f - run) * 9.0f) * smoothstep(1.0f, 0.97f, run);
		const float rim = saturate(1.0f - abs(away) / (width * 5.0f));
		const float light = (softLine(away, width * 0.8f, pixel) + exp(-abs(away) / (width * 1.4f)) * rim * 0.55f) * (0.10f + 0.90f * pulse);
		result.rgb = result.rgb * (1.0f - light) + heatEnergyColour(pin.neon, pulse * 0.9f, 0.8f) * min(light, 1.0f);
		result.a = saturate(result.a + light * 0.5f);
	}
	return result;
}

float4 lightning(VSOut pin)
{
	return energy(pin) * (flags.w != 0 ? pin.fog : 1.0f);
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
	o.colour = lightning(pin);
	o.glow = float4(max(o.colour.rgb - 0.06f, 0.0f) * (pin.state.y < 1.5f || pin.state.y > 3.5f ? BoltGlow : 0.55f), o.colour.a);
	return o;
}
#else
float4 psMain(VSOut pin) : SV_Target
{
	return lightning(pin);
}
#endif
