// PointSprite.hlsl
// Point sprites (WW3D2/rendereffect.h, Begin_Point_Sprites; the snow): Direct3D 11 has none,
// so each point is a square of two triangles. The point is one instance (its vertex comes
// once per instance), the four corners are SV_VertexID 0 to 3 of a triangle strip. The
// point itself goes through the material shader's vertex part (W3DVertex.hlsli); the
// pixels through the material shader's pixel part (W3DMaterial.hlsl, psMain).
//
// Size as Direct3D 8 computes it, in pixels: with POINTSCALEENABLE
//   size = viewport height * POINTSIZE * sqrt(1 / (A + B * d + C * d * d)),
// d the distance from the camera, else POINTSIZE; then limited to POINTSIZE_MIN and
// POINTSIZE_MAX (and the device's maximum, 256). The square is centred on the projected
// point, all corners at its depth; the texture coordinates of every stage run from (0, 0)
// at the top left to (1, 1) at the bottom right.

#include "W3DVertex.hlsli"

cbuffer PointSpriteConstants : register(b2)
{
	float4 viewport;   // x, y, width, height of the device viewport
	float4 pointSize;  // size, min, max, scaling on (1) or off (0)
	float4 pointScale; // A, B, C
};

// As in W3DMaterial.hlsl.
struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;
	float4 specular : COLOR1;
	float3 uv0      : TEXCOORD0;
	float3 uv1      : TEXCOORD1;
	float  fog      : FOG;
	float3 viewPos  : TEXCOORD2; // damage marks only: never any on these draws
};

VSOut vsMain(VSIn vin, uint corner : SV_VertexID)
{
	const W3DVertex v = w3dVertex(vin);

	float size = pointSize.x;
	if (pointSize.w != 0.0)
	{
		const float d = length(v.viewPos);
		size = viewport.w * pointSize.x * sqrt(1.0 / (pointScale.x + pointScale.y * d + pointScale.z * d * d));
	}
	size = clamp(size, pointSize.y, pointSize.z);
	size = min(size, 256.0);

	// Corners of the strip: 0 top left, 1 top right, 2 bottom left, 3 bottom right.
	const float2 uv = float2(corner & 1, corner >> 1);
	const float2 offset = (uv * 2.0 - 1.0) * float2(1.0, -1.0) * size / viewport.zw;

	VSOut o;
	o.position = v.position;
	o.position.xy += offset * v.position.w;
	o.diffuse = v.diffuse;
	o.specular = v.specular;
	o.uv0 = float3(uv, 1.0);
	o.uv1 = float3(uv, 1.0);
	o.fog = v.fog;
	o.viewPos = v.viewPos;
	return o;
}
