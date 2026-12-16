// Layers.hlsli
// The vertex part of the effects with projected layers (terrain, roads): the vertex colour,
// the texture coordinates of stages 0 and 1 and the fog from the material (W3DVertex.hlsli),
// and the coordinates of up to two projected layers. A layer's coordinates are the
// camera-space position times its layer matrix (Render/W3DEffects.h,
// ProjectedLayerConstants), as Direct3D 8 mapped them (CAMERASPACEPOSITION through the
// stage's texture matrix, two coordinates).

cbuffer LayerConstants : register(b2)
{
	float4x4 layerMatrix[2];
	int4 layerTrilinear; // layer 0, layer 1: mip levels mixed in sampleStage
	float4 groundDetail; // Terrain.hlsl: y the strength of the large-scale variation, w its frequency; 0 = off
};

struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;
	float3 uv0      : TEXCOORD0; // u, v, q
	float3 uv1      : TEXCOORD1;
	float4 layerUV  : TEXCOORD2; // layer 0 in xy, layer 1 in zw
	float3 worldPos : TEXCOORD3; // the vertex position (the terrain's are in world space)
	float  fog      : FOG;
};

float2 layerUV(float3 viewPos, int i)
{
	return mul(float4(viewPos, 1.0f), layerMatrix[i]).xy;
}

VSOut vsMain(VSIn vin)
{
	const W3DVertex v = w3dVertex(vin);
	VSOut o;
	o.position = v.position;
	o.diffuse = v.diffuse;
	o.uv0 = v.uv0;
	o.uv1 = v.uv1;
	o.fog = v.fog;
	o.layerUV = float4(layerUV(v.viewPos, 0), layerUV(v.viewPos, 1));
	o.worldPos = vin.position.xyz;
	return o;
}
