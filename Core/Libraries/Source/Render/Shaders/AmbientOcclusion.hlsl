// AmbientOcclusion.hlsl
// Ambient occlusion from the depth buffer (Grafik C3, Render/AmbientOcclusion.h).
//
// psDistance: the depth buffer as distances from the camera (half or full size; half size takes
// every second pixel, never an average: an average of a roof and the ground would be neither).
// psOcclusion: for each pixel its place and surface normal from the distances. In a few directions
// on the screen it walks to both sides and keeps the highest thing seen above the surface (the
// horizon); what lies between the two horizons is open sky. Things further away than the radius
// fade out, so a tower does not darken the street far away. The share of open sky, weighed with
// the cosine to the normal, has a closed form for each direction (Jimenez et al. 2016, "Practical
// Realtime Strategies for Accurate Indirect Occlusion"). The directions turn from pixel to pixel;
// psBlur: smooths that pattern away, along a surface, not across edges.
// psApply: multiplies it into the picture, each full pixel (and sample) from the occlusion pixels
// around it that lie on the same surface.

cbuffer OcclusionConstants : register(b7)
{
	float4 pixelToView; // full pixel centre to view x / z, y / z: scale xy, offset zw
	float4 depthInfo;   // distance = x / (depth * z + w + y)
	float4 viewInfo;    // the 3D view: x, y, width, height in full pixels
	float4 radiusInfo;  // radius in world units, full pixels of a unit at distance 1, most full pixels, strength
	float4 passInfo;    // full pixels per occlusion pixel, directions, steps to a side, exponent
	float4 blurInfo;    // blur direction x, y
};

Texture2D<float> depthCopy : register(t7);
Texture2DMS<float> depthCopyMS : register(t8);
Texture2D<float> distances : register(t9);
Texture2D<float> occlusions : register(t10);

static const float PI = 3.14159265f;
static const float FAR_AWAY = 1e6f;

float4 vsScreen(uint id : SV_VertexID) : SV_Position
{
	const float2 corner = float2((id << 1) & 2, id & 2);
	return float4(corner * float2(2.0f, -2.0f) + float2(-1.0f, 1.0f), 0.0f, 1.0f);
}

float toDistance(float depth)
{
	return depth >= 1.0f ? FAR_AWAY : depthInfo.x / (depth * depthInfo.z + depthInfo.w + depthInfo.y);
}

// Occlusion pixels stay inside the 3D view.
int2 clampLow(int2 p)
{
	const int2 low = int2(floor(viewInfo.xy / passInfo.x));
	const int2 high = int2(ceil((viewInfo.xy + viewInfo.zw) / passInfo.x)) - 1;
	return clamp(p, low, high);
}

int2 fullPixel(int2 low)
{
	return min(low * int(passInfo.x), int2(viewInfo.xy + viewInfo.zw) - 1);
}

float psDistance(float4 position : SV_Position) : SV_Target
{
	return toDistance(depthCopy.Load(int3(fullPixel(int2(position.xy)), 0)));
}

float psDistanceMS(float4 position : SV_Position) : SV_Target
{
	return toDistance(depthCopyMS.Load(fullPixel(int2(position.xy)), 0));
}

// The place (x right, y up, z away from the camera) of an occlusion pixel.
float3 placeOf(int2 low, float z)
{
	const float2 full = float2(low * int(passInfo.x)) + 0.5f;
	return float3((full * pixelToView.xy + pixelToView.zw) * z, z);
}

float3 placeAt(int2 low)
{
	low = clampLow(low);
	return placeOf(low, distances.Load(int3(low, 0)));
}

float3 nearer(float3 P, float3 before, float3 after)
{
	const float3 a = after - P;
	const float3 b = P - before;
	return abs(a.z) < abs(b.z) ? a : b;
}

// An even, but not regular pattern (interleaved gradient noise).
float pattern(float2 p)
{
	return frac(52.9829189f * frac(dot(p, float2(0.06711056f, 0.00583715f))));
}

float psOcclusion(float4 position : SV_Position) : SV_Target
{
	const int2 p = int2(position.xy);
	const float z = distances.Load(int3(p, 0));
	if (z >= FAR_AWAY * 0.5f)
	{
		return 1.0f;
	}
	const float3 P = placeOf(p, z);
	const float3 dx = nearer(P, placeAt(p - int2(1, 0)), placeAt(p + int2(1, 0)));
	const float3 dy = nearer(P, placeAt(p - int2(0, 1)), placeAt(p + int2(0, 1)));
	const float3 V = normalize(-P);
	float3 N = normalize(cross(dx, dy));
	N = dot(N, V) < 0.0f ? -N : N;

	const float radius = radiusInfo.x;
	const float reach = min(radius * radiusInfo.y / z, radiusInfo.z) / passInfo.x; // in occlusion pixels
	if (reach < 1.5f)
	{
		return 1.0f;
	}
	const int directions = int(passInfo.y);
	const int steps = int(passInfo.z);
	const float turn = pattern(float2(p));
	const float shift = pattern(float2(p) + float2(37.0f, 17.0f));

	float open = 0.0f;
	[loop] for (int d = 0; d < directions; ++d)
	{
		const float angle = (float(d) + turn) * PI / float(directions);
		const float2 dir = float2(cos(angle), sin(angle)); // on the screen, y down
		// The plane through the view ray and the direction; the normal seen in it.
		const float3 dirView = float3(dir.x, -dir.y, 0.0f);
		const float3 along = dirView - dot(dirView, V) * V;
		const float3 axis = normalize(cross(along, V));
		const float3 inPlane = N - axis * dot(N, axis);
		const float inLength = max(length(inPlane), 1e-4f);
		const float n = sign(dot(along, inPlane)) * acos(clamp(dot(inPlane, V) / inLength, -1.0f, 1.0f));

		// The horizons, as cosines to the view ray; they start in the surface itself.
		const float2 lowest = float2(cos(n + PI * 0.5f), cos(n - PI * 0.5f)); // side +, side -
		float2 horizon = lowest;
		[loop] for (int s = 0; s < steps; ++s)
		{
			// Closer steps near the pixel, where contact shadows are.
			float t = (float(s) + shift) / float(steps);
			t = t * t;
			const float2 offset = dir * (1.0f + t * (reach - 1.0f));
			const float3 a = placeAt(int2(position.xy + offset)) - P;
			const float3 b = placeAt(int2(position.xy - offset)) - P;
			const float2 len = float2(length(a), length(b));
			const float2 cosines = float2(dot(a, V), dot(b, V)) / max(len, 1e-4f);
			// Full weight up to half the radius, none from the radius on.
			const float2 weight = saturate(2.0f - 2.0f * len / radius);
			horizon = max(horizon, lerp(lowest, cosines, weight));
		}
		// The angles of the horizons, no further than the half sphere around the normal.
		const float h1 = n + min(acos(clamp(horizon.x, -1.0f, 1.0f)) - n, PI * 0.5f);
		const float h2 = n + max(-acos(clamp(horizon.y, -1.0f, 1.0f)) - n, -PI * 0.5f);
		const float cosN = cos(n);
		const float sinN = sin(n);
		open += inLength * 0.25f * ((cosN + 2.0f * h1 * sinN - cos(2.0f * h1 - n)) + (cosN + 2.0f * h2 * sinN - cos(2.0f * h2 - n)));
	}
	return saturate(open / float(directions));
}

// 9 pixels along blurInfo.xy. A neighbour counts while it lies on the surface of the middle pixel,
// continued in a straight line (the ground seen at a slant is one surface).
float psBlur(float4 position : SV_Position) : SV_Target
{
	const int2 p = int2(position.xy);
	const int2 step = int2(blurInfo.xy);
	const float z = distances.Load(int3(p, 0));
	const float before = z - distances.Load(int3(clampLow(p - step), 0));
	const float after = distances.Load(int3(clampLow(p + step), 0)) - z;
	const float slope = abs(before) < abs(after) ? before : after;
	const float tolerance = 1.0f / (0.4f + z * 0.0015f); // in world units
	float sum = occlusions.Load(int3(p, 0));
	float weights = 1.0f;
	[unroll] for (int i = -4; i <= 4; ++i)
	{
		if (i != 0)
		{
			const int2 q = clampLow(p + step * i);
			const float off = abs(distances.Load(int3(q, 0)) - (z + slope * float(i))) * tolerance;
			const float w = exp(-float(i * i) / 12.0f) * saturate(1.0f - off * 0.5f);
			sum += occlusions.Load(int3(q, 0)) * w;
			weights += w;
		}
	}
	return sum / weights;
}

float4 shade(int2 p, float depth)
{
	if (depth >= 1.0f)
	{
		discard;
	}
	const float z = toDistance(depth);
	const float tolerance = 1.0f / (0.6f + z * 0.004f);
	const bool small = passInfo.x > 1.5f;
	float open;
	[branch] if (!small && abs(distances.Load(int3(p, 0)) - z) * tolerance < 1.0f)
	{
		open = occlusions.Load(int3(p, 0));
	}
	else
	{
		// Half size: the four occlusion pixels around, by nearness and by how close they lie in
		// distance. Full size: a sample at an edge that is not the surface the pixel was taken
		// from; its surface is that of a neighbour.
		const float2 low = float2(p) / passInfo.x;
		const int2 base = int2(floor(low));
		const float2 f = low - float2(base);
		float sum = 0.0f;
		float weights = 0.0f;
		[unroll] for (int i = 0; i < 4; ++i)
		{
			const int2 corner = int2(i & 1, i >> 1);
			const int2 side = i < 2 ? int2(i * 2 - 1, 0) : int2(0, i * 2 - 5);
			const int2 q = clampLow(base + (small ? corner : side));
			const float2 b = small ? lerp(1.0f - f, f, float2(corner)) : 1.0f;
			const float off = abs(distances.Load(int3(q, 0)) - z) * tolerance;
			const float w = (b.x * b.y + 0.02f) / (0.05f + off * off);
			sum += occlusions.Load(int3(q, 0)) * w;
			weights += w;
		}
		open = sum / weights;
	}
	const float dark = lerp(1.0f, pow(saturate(open), passInfo.w), radiusInfo.w);
	// What the sky does not reach loses its blue first: a trace warmer.
	return float4(pow(max(dark, 1e-3f), float3(0.94f, 1.0f, 1.05f)), 1.0f);
}

float4 psApply(float4 position : SV_Position) : SV_Target
{
	const int2 p = int2(position.xy);
	return shade(p, depthCopy.Load(int3(p, 0)));
}

float4 psApplyMS(float4 position : SV_Position, uint sample : SV_SampleIndex) : SV_Target
{
	const int2 p = int2(position.xy);
	return shade(p, depthCopyMS.Load(p, sample));
}
