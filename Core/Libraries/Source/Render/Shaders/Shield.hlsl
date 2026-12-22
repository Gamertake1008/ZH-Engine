// Shield.hlsl
// Energy shields (General Mercer): what one sees of a unit's shield when it is hit. The geometry is
// a piece of an ellipsoid around the unit (W3DShieldFx.cpp), or all of it when the shield breaks.
// No texture: honeycombs around the point of the hit, made here.
//
//   normal = the direction from the shield's centre (unit length, world space)
//   uv 0   = the direction of the hit, octahedral
//   uv 1   = x: age 0..1, y: kind (0 hit, 1 break, 2 power failure)
//   colour = the shield's colour, alpha = strength of the hit
//
// The result is premultiplied (ONE / INV_SRC_ALPHA). It covers a part of what is behind it: added
// alone, violet on bright sand would turn pink, the colour of a team.
//
// GLOW: a part of the colour goes into the glow target too, all of it would wash out the combs (Render/PostEffects.h).

#include "W3DVertex.hlsli"
#include "W3DPixel.hlsli"

struct VSOut
{
	float4 position : SV_Position;
	float4 colour   : COLOR0;
	float3 dir      : TEXCOORD0;
	float3 viewDir  : TEXCOORD1; // dir in camera space
	float3 viewPos  : TEXCOORD2;
	nointerpolation float3 hit : TEXCOORD3;
	nointerpolation float2 state : TEXCOORD4; // age, kind
	float  fog      : FOG;
};

float3 fromOctahedral(float2 e)
{
	float3 v = float3(e, 1.0f - abs(e.x) - abs(e.y));
	if (v.z < 0.0f)
		v.xy = (1.0f - abs(v.yx)) * float2(v.x >= 0.0f ? 1.0f : -1.0f, v.y >= 0.0f ? 1.0f : -1.0f);
	return normalize(v);
}

VSOut vsMain(VSIn vin)
{
	const W3DVertex v = w3dVertex(vin);
	VSOut o;
	o.position = v.position;
	o.colour = vin.color1;
	o.dir = vin.normal;
	o.viewDir = mul(vin.normal, (float3x3)worldView);
	o.viewPos = v.viewPos;
	o.hit = fromOctahedral(vin.uv[0].xy);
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
	const float3 n = normalize(pin.dir);
	const float3 h = pin.hit;
	const float age = pin.state.x;
	const float kind = pin.state.y;
	const float strength = pin.colour.a;

	// The shield unrolled around the point of the hit: nothing is distorted near it.
	const float angle = acos(clamp(dot(n, h), -1.0f, 1.0f));
	const float3 up = abs(h.z) > 0.95f ? float3(1.0f, 0.0f, 0.0f) : float3(0.0f, 0.0f, 1.0f);
	const float3 tx = normalize(cross(up, h));
	const float3 ty = cross(h, tx);
	const float2 around = float2(dot(n, tx), dot(n, ty));
	const float2 p = around * (angle / max(length(around), 1.0e-4f));
	const float cells = 4.0f; // per radian
	const float3 cell = honeycomb(p * cells);
	const float cellAngle = length(cell.xy) / cells;
	const float random = hash(floor(cell.xy * 2.0f + 0.5f) + 17.0f);

	// How flat one looks onto the shield: its rim is brighter, the far side is dimmer.
	const float facing = dot(normalize(pin.viewDir), normalize(-pin.viewPos));
	const float rim = pow(1.0f - abs(facing), 2.0f);
	const float side = facing > 0.0f ? 1.0f : 0.70f;

	const float width = max(fwidth(cell.z), 0.001f);
	float border = 0.0f; // the lines
	float inside = 0.0f; // the area of the combs
	float white = 0.0f;  // towards white: the hottest parts

	if (kind < 0.5f)
	{
		// A hit: a flash where it lands, a wave running outward from comb to comb, then it fades.
		const float reach = 0.75f + 0.35f * strength;
		const float fade = 1.0f - age * age;
		const float near = exp(-cellAngle * cellAngle / (reach * reach * 0.30f));
		const float front = age * 1.5f * reach;
		const float wave = exp(-pow((cellAngle - front) / 0.20f, 2.0f)) * saturate(1.0f - age * 1.15f);
		const float lit = saturate(near * fade * (0.55f + 0.45f * random) + wave * 0.9f);
		const float lineWidth = 0.055f + 0.07f * lit;
		const float hexLine = 1.0f - smoothstep(lineWidth - width, lineWidth + width, cell.z);
		border = hexLine * lit * 1.5f;
		inside = lit * lit * 0.32f + exp(-angle * angle / 0.05f) * fade * fade * 0.9f;
		white = saturate(exp(-angle * angle / 0.018f) * pow(1.0f - age, 4.0f) + wave * hexLine * 0.30f);
		border *= smoothstep(1.35f, 1.0f, angle); // out before the border of the geometry
		inside *= smoothstep(1.35f, 1.0f, angle);
	}
	else
	{
		// It breaks: all combs flare up, then one after the other shrinks and goes out, first where
		// the hit was. Without power the combs flicker and go out from the top down.
		const bool failure = kind > 1.5f;
		const float start = failure ? 0.10f + 0.40f * saturate(0.5f - 0.5f * n.z) + 0.25f * random
			: 0.06f + 0.40f * (angle / 3.1416f) + 0.30f * random;
		const float gone = saturate((age - start) / 0.24f);
		const float shrink = gone * 0.5f;
		const float alive = step(shrink, cell.z) * (1.0f - gone);
		const float lineWidth = shrink + 0.075f;
		const float hexLine = 1.0f - smoothstep(lineWidth - width, lineWidth + width, cell.z);
		float flash = failure ? 0.75f * (hash(float2(floor(age * 22.0f), random * 91.0f)) > 0.35f ? 1.0f : 0.35f)
			: 1.0f + 0.8f * exp(-age * 14.0f);
		border = hexLine * alive * flash;
		inside = alive * flash * (0.07f + 0.12f * exp(-age * 9.0f));
		// A comb that starts to go flashes up once.
		const float spark = failure ? 0.0f : exp(-pow((gone - 0.18f) / 0.12f, 2.0f));
		inside += alive * spark * 0.40f;
		// White only where the hit was.
		white = saturate((failure ? 0.0f : exp(-age * 16.0f - angle * angle * 1.5f)) + spark * 0.35f);
	}

	const float light = (border + inside) * (0.70f + 0.90f * rim) * side;
	const float3 colour = lerp(pin.colour.rgb, float3(0.86f, 0.74f, 1.0f), saturate(white) * 0.80f);
	const float cover = saturate(light * 0.85f);
	const float3 rgb = saturate(colour * light);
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
	o.glow = float4(o.colour.rgb * 0.55f, o.colour.a);
	return o;
}
#else
float4 psMain(VSOut pin) : SV_Target
{
	return shield(pin);
}
#endif
