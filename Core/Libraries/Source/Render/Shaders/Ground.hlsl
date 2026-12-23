// Ground.hlsl
// Neon pictures on the ground (General Mercer, W3DGroundFx.cpp): the field of the Overlord virus, the ring
// around what is taken over and the system scan. No texture.
//
//   uv 0   = the place, in world units from the middle
//   uv 1   = x: kind + age 0..1, y: seconds since it began
//   normal = x: radius, y: seconds that are left, z: seconds it has in all
//   colour = r: random number of the picture, g and b: the colour of the player (EnergyColour.hlsli), its upper and its
//            lower 8 bits, alpha: 0 in the fog of war
//
// Kinds: 0 the field before it strikes, 1 it strikes, 2 the ring around an object (age: the part of its time
// that has passed), 3 the ring goes out, 4 the scan, 5 the scan ends.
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
	nointerpolation float3 size : TEXCOORD1;  // radius, seconds left, seconds in all
	nointerpolation float2 state : TEXCOORD2; // kind + age, seconds since the start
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
	o.size = vin.normal;
	o.state = vin.uv[1].xy;
	o.neon = unpackEnergyColour(floor(vin.color1.g * 255.0f + 0.5f) * 256.0f + floor(vin.color1.b * 255.0f + 0.5f));
	o.fog = v.fog;
	return o;
}

float hash(float2 p)
{
	const float3 q = frac(float3(p.xyx) * float3(0.1031f, 0.1030f, 0.0973f));
	const float3 r = q + dot(q, q.yzx + 33.33f);
	return frac((r.x + r.y) * r.z);
}

/// A line of this half width, never thinner than a pixel: a thinner one gets weaker instead.
float softLine(float away, float halfWidth, float pixel)
{
	const float width = max(halfWidth, pixel * 0.75f);
	return (1.0f - smoothstep(width - pixel * 0.75f, width + pixel * 0.75f, abs(away))) * min(halfWidth / width + 0.2f, 1.0f);
}

/// Distance to the closest line of a grid.
float2 gridAway(float2 p, float step)
{
	return (0.5f - abs(frac(p / step) - 0.5f)) * step;
}

float2 field(VSOut pin, float age, float pixel)
{
	const float radius = pin.size.x;
	const float time = pin.state.y;
	const float r = length(pin.place);
	const float t = r / radius;

	// It spreads from the middle, square after square.
	const float2 cell = floor(pin.place / 10.0f);
	const float random = hash(cell + pin.colour.r * 211.0f);
	const float cellAway = length((cell + 0.5f) * 10.0f) / radius;
	const float there = step(cellAway + 0.15f * random, time / 0.45f) * smoothstep(0.0f, 0.02f, 1.0f - t);

	// The lines, every square a little box of its own.
	const float2 away = gridAway(pin.place, 10.0f);
	const float lines = max(softLine(away.x, 0.32f, pixel), softLine(away.y, 0.32f, pixel));
	const float glow = exp(-min(away.x, away.y) / 1.1f);

	// The time that is left: a circle closes in on the middle, behind it the field is loaded.
	const float front = 1.0f - age;
	const float circle = softLine(r - front * radius, 0.9f, pixel) + 0.45f * exp(-abs(r - front * radius) / 3.0f);
	const float loaded = smoothstep(front - 0.01f, front + 0.01f, t);

	// Code runs through the squares, more and more of them.
	const float tick = floor(time * (5.0f + 9.0f * age) + random * 7.0f);
	const float2 bit = floor(pin.place / 2.0f);
	const float writes = step(1.0f - (0.16f + 0.34f * loaded), hash(cell * 1.7f + floor(time * 3.0f + random * 3.0f)));
	const float2 inBit = abs(frac(pin.place / 2.0f) - 0.5f);
	const float code = writes * step(0.52f, hash(bit + tick * 3.1f)) * step(max(inBit.x, inBit.y), 0.36f);

	// It beats faster and faster.
	const float beat = pow(0.5f + 0.5f * cos(TwoPi * (1.2f * time + 2.2f * time * age)), 3.0f);
	const float edge = softLine(r - radius + 1.2f, 1.1f, pixel) + 0.35f * exp(-abs(r - radius + 1.2f) / 2.5f);

	float light = there * (lines * (0.42f + 0.40f * loaded + 0.25f * beat) + glow * (0.05f + 0.13f * loaded) + code * (0.30f + 0.30f * loaded)
		+ loaded * (0.10f + 0.10f * beat)) + circle * there;
	light += edge * saturate(time / 0.3f) * (0.75f + 0.25f * beat);
	const float white = saturate(circle * 0.45f + code * 0.20f + lines * loaded * beat * 0.35f);
	return float2(light, white);
}

float2 strike(VSOut pin, float age, float pixel)
{
	const float radius = pin.size.x;
	const float r = length(pin.place);
	const float t = r / radius;
	const float2 cell = floor(pin.place / 10.0f);
	const float random = hash(cell + pin.colour.r * 211.0f);
	const float2 away = gridAway(pin.place, 10.0f);
	const float lines = max(softLine(away.x, 0.45f, pixel), softLine(away.y, 0.45f, pixel));

	// A flash from the middle, then square after square goes out.
	const float gone = saturate((age - 0.12f - 0.55f * random) / 0.25f);
	const float flash = exp(-age * 9.0f);
	const float wave = exp(-pow((t - age * 2.6f) / 0.13f, 2.0f)) * (1.0f - age);
	const float inside = smoothstep(0.0f, 0.02f, 1.0f - t);
	const float light = inside * (lines * (1.0f - gone) * 0.95f + (1.0f - gone) * 0.10f + flash * 0.60f + wave * 0.55f);
	return float2(light, saturate(flash * 0.8f + wave * 0.35f));
}

float2 ring(VSOut pin, float passed, float pixel, bool goesOut)
{
	const float radius = pin.size.x;
	const float left = pin.size.y;
	const float time = pin.state.y;
	const float r = length(pin.place);
	// It falls onto the object from outside and grips.
	const float born = goesOut ? 1.0f : saturate(time / 0.45f);
	const float size = radius * (goesOut ? 1.0f + 0.5f * passed : 1.0f + 1.6f * pow(1.0f - born, 3.0f));
	const float strength = goesOut ? 1.0f - passed : smoothstep(0.0f, 0.4f, born);

	// The time that is left, clockwise from the top like a clock.
	const float turn = frac(atan2(pin.place.x, pin.place.y) / TwoPi + 1.0f);
	const float share = goesOut ? 0.0f : 1.0f - passed;
	const float lit = step(turn, share);
	const float width = max(radius * 0.055f, 0.7f);
	const float around = turn * 36.0f;
	const float gap = smoothstep(0.04f, 0.10f, 0.5f - abs(frac(around) - 0.5f));
	const float band = softLine(r - size, width, pixel);
	const float tip = lit * exp(-pow((turn - share) * TwoPi * r / 1.6f, 2.0f)) * softLine(r - size, width * 1.5f, pixel) * step(0.002f, share);

	// Inside of it four hooks turn around the object.
	const float hookTurn = frac(turn * 4.0f + time * 0.55f);
	const float hooks = softLine(r - size * 0.84f, width * 0.45f, pixel) * step(hookTurn, 0.42f);

	// In its last three seconds it blinks.
	const float blink = left < 3.0f && !goesOut ? 0.55f + 0.45f * cos(TwoPi * 2.5f * left) : 1.0f;
	const float near = exp(-abs(r - size) / (width * 2.2f));
	const float light = strength * ((band * gap * (0.22f + 0.88f * lit * blink) + near * (0.10f + 0.20f * lit * blink)) + hooks * 0.65f + tip
		+ (1.0f - born) * band * 0.8f);
	return float2(light, saturate(tip + (1.0f - born) * 0.6f + band * lit * gap * 0.12f));
}

float2 scan(VSOut pin, float passed, float pixel, bool ends)
{
	const float radius = pin.size.x;
	const float time = pin.state.y;
	const float r = length(pin.place);
	const float t = r / radius;
	const float turn = frac(atan2(pin.place.x, pin.place.y) / TwoPi + 1.0f);

	// It opens from the middle in a second, like the view of it. At its end it fades and leaves only its edge last.
	const float open = ends ? 1.0f : 1.0f - pow(1.0f - saturate(time), 3.0f);
	const float strength = ends ? pow(1.0f - passed, 2.0f) : 1.0f;
	const float inside = smoothstep(-0.004f, 0.004f, open - t);
	const float wave = ends ? 0.0f : exp(-pow((t - open) / 0.035f, 2.0f)) * (1.0f - saturate(time));

	// The beam goes round once in four seconds and what it has passed fades. Only there one sees the grid:
	// the ground has to stay readable.
	const float beam = frac(time / 4.0f);
	const float behind = frac(beam - turn + 1.0f);
	const float trail = ends ? 0.0f : exp(-behind * 7.0f) * smoothstep(0.0f, 0.10f, t);
	const float beamAway = min(behind, 1.0f - behind) * TwoPi * r;
	const float beamLine = ends ? 0.0f : softLine(beamAway, 0.9f, pixel) + 0.30f * exp(-beamAway / 4.0f);
	const float2 away = gridAway(pin.place, 20.0f);
	const float lines = max(softLine(away.x, 0.30f, pixel), softLine(away.y, 0.30f, pixel));
	const float2 cell = floor(pin.place / 20.0f);
	const float found = step(0.90f, hash(cell + floor(time / 4.0f - turn) * 7.0f)) * step(max(away.x, away.y) * -1.0f, -6.5f);

	// Circles of the distance, and the edge with the time that is left, clockwise like the rings.
	const float circles = max(softLine(r - radius / 3.0f, 0.35f, pixel), softLine(r - radius * 2.0f / 3.0f, 0.35f, pixel));
	const float lit = ends ? 0.0f : step(turn, 1.0f - passed);
	const float edge = softLine(r - radius * 0.99f, 1.3f, pixel);
	const float ticks = softLine(r - radius * 0.965f, 3.4f, pixel) * step(abs(frac(turn * 72.0f) - 0.5f), 0.07f);
	const float near = exp(-abs(r - radius * 0.99f) / 4.0f);

	const float light = strength * inside * (edge * (0.30f + 0.65f * lit) + near * 0.18f + ticks * 0.55f + circles * 0.16f
		+ trail * (0.13f + 0.42f * lines + 0.30f * found) + beamLine * 0.75f) + wave * 0.7f * step(t, 1.0f);
	return float2(light, saturate(beamLine * 0.35f + wave * 0.5f));
}

float4 ground(VSOut pin)
{
	const float kind = floor(pin.state.x + 0.0001f);
	const float age = saturate(pin.state.x - kind);
	const float2 step2 = max(fwidth(pin.place.x), fwidth(pin.place.y));
	const float pixel = max(step2.x, 0.0001f);

	float2 lightWhite;
	if (kind < 0.5f)
		lightWhite = field(pin, age, pixel);
	else if (kind < 1.5f)
		lightWhite = strike(pin, age, pixel);
	else if (kind < 3.5f)
		lightWhite = ring(pin, age, pixel, kind > 2.5f);
	else
		lightWhite = scan(pin, age, pixel, kind > 4.5f);

	const float light = lightWhite.x * pin.colour.a;
	const float3 colour = heatEnergyColour(pin.neon, lightWhite.y, 0.65f);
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
	o.colour = ground(pin);
	o.glow = float4(o.colour.rgb * 0.36f, o.colour.a);
	return o;
}
#else
float4 psMain(VSOut pin) : SV_Target
{
	return ground(pin);
}
#endif
