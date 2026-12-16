// Trees.hlsl
// The vertex part of the trees of the Direct3D 11 renderer (WW3D2/rendereffect.h,
// RenderTreeDesc): Trees.vso as the game shipped it (vs.1.1, source
// GeneralsMD/.../Shaders/Trees.nvv, bytecode treesShader in Backend/DX8Effects.cpp), one
// statement per instruction, with the constants as Renderer::Begin_Trees sets them
// (Render/W3DEffects.h, TreeConstants). The colour is the W3D material's pixel shader
// (W3DMaterial.hlsl, with DEPTH_OUT: it writes the depth itself, see there) with the shader the
// caller set and stage 1 as the device holds it (the shroud as a colour layer), as the texture
// stages did after Trees.vso.
//
// The vertices (RenderVertex_XYZNDUV1) misuse the normal: x = the sway type (0 = none),
// y = the colour scale, z = the height of the tree's base.

#include "W3DVertex.hlsli"

#define TREE_SWAY_ENTRIES 11 // c8 (no sway) and c9 .. c18 (RenderTrees_MaxSwayTypes)

cbuffer TreeConstants : register(b2)
{
	float4 transform[4];              // c4 - c7: world-view-projection, one row per register
	float4 sway[TREE_SWAY_ENTRIES];   // c8 - c18
	float4 shroudOffset;              // c32
	float4 shroudScale;               // c33
};

// The input of the W3D material's pixel shader (W3DMaterial.hlsl, VSOut): same members,
// same semantics, same order.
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

VSOut vsMain(VSIn vin)
{
	// v0 and v1 are declared FLOAT3: their w reads as 1. v7 (uv) is FLOAT2.
	const float4 v0 = float4(vin.position.xyz, 1.0f);
	const float4 v1 = float4(vin.normal, 1.0f);

	float4 r2 = v1.wwzw;                          // mov  r2, v1.wwzw
	r2 = v0 - r2;                                 // sub  r2, v0, r2
	const int a0 = (int)floor(v1.x);              // mov  a0.x, v1 (the sway types are whole numbers)
	const float4 r0 = sway[a0];                   // mov  r0, c[a0.x+8]
	float4 r1 = mad(r2.zzzw, r0, v0);             // mad  r1, r2.zzzw, r0, v0
	VSOut o;
	o.position = float4(dot(r1, transform[0]),    // m4x4 oPos, r1, c4
	                    dot(r1, transform[1]),
	                    dot(r1, transform[2]),
	                    dot(r1, transform[3]));
	r2 = v1.yyyw;                                 // mov  r2, v1.yyyw
	o.diffuse = saturate(vin.color1 * r2);        // mul  oD0, v2, r2 (colour outputs are clamped)
	o.uv0 = float3(vin.uv[0].xy, 1.0f);           // mov  oT0, v7
	r1 = v0 + shroudOffset;                       // add  r1, v0, c32
	o.uv1 = float3((r1 * shroudScale).xy, 1.0f);  // mul  oT1, r1, c33 (read as 2D: no texture transform)

	// Not written by Trees.vso: no specular (the tree shaders have no secondary gradient)
	// and no fog (they have FOG_DISABLE).
	o.specular = 0.0f;
	o.fog = 1.0f;
	o.viewPos = 0.0f;
	return o;
}
