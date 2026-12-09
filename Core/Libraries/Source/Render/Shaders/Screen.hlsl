// Screen.hlsl
// The vertex part for pretransformed vertices (XYZRHW): draws from memory
// (Renderer::Draw_User_Primitives) and the rectangles of Draw_Occluded_Colour and
// Draw_Shadow_Fill. Its output is that of the material shader's vertex part, so the
// material shader's pixel part (W3DMaterial.hlsl, psMain) colours the pixels with the
// stages as the device holds them.
//
// What Direct3D 8 does with such vertices (Wissen/D3D8-Verhalten.md): no transform, no
// lighting (diffuse and specular are the vertex colours, missing ones white and black), the
// stages read the vertex uv sets without the texture matrix (projected only with 3 or 4
// components; the game's formats have 2), fog from the alpha of the specular colour.
//
// Position: x and y in pixels of the render target (pixel centres on whole numbers), z as
// depth, rhw as 1 / w. The renderer's viewport is moved by half a pixel (Set_Draw_Viewport),
// so mapping x and y through the same viewport gives the pixels Direct3D 8 covered.

#include "W3DVertex.hlsli"

cbuffer ScreenConstants : register(b2)
{
	float4 viewport; // x, y, width, height of the device viewport (Direct3D 8 terms)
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
};

VSOut vsMain(VSIn vin)
{
	const float w = 1.0 / vin.position.w;
	const float x = (vin.position.x - viewport.x) / viewport.z * 2.0 - 1.0;
	const float y = 1.0 - (vin.position.y - viewport.y) / viewport.w * 2.0;
	VSOut o;
	o.position = float4(x * w, y * w, vin.position.z * w, w);
	o.diffuse = vin.color1;
	o.specular = vin.color2;
	o.uv0 = float3(vin.uv[mappingInput.y].xy, 1.0);
	o.uv1 = float3(vin.uv[mappingInput.w].xy, 1.0);
	o.fog = vin.color2.a;
	return o;
}
