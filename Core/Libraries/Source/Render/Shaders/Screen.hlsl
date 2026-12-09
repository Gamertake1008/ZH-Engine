// Screen.hlsl
// Rectangles in screen pixels with one colour (WW3D2/rendereffect.h: Draw_Occluded_Colour,
// Draw_Shadow_Fill): pretransformed vertices (XYZRHW) with a diffuse colour, drawn with the
// blending, colour writes, depth and stencil the device holds.
//
// What Direct3D 8 drew there is the vertex colour: the vertices are not lit or transformed,
// and at each caller the stage operations give the diffuse colour and alpha (texturing off,
// stage 0 without a texture, or SELECTARG2 DIFFUSE from Begin_Shadow_Volumes) with fog off.
//
// Position: Direct3D 8 takes x and y as pixels of the render target (pixel centres on whole
// numbers), z as depth, rhw as 1 / w. The renderer's viewport is moved by half a pixel
// (Set_Draw_Viewport), so mapping x and y through the same viewport gives the pixels
// Direct3D 8 covered.

cbuffer ScreenConstants : register(b2)
{
	float4 viewport; // x, y, width, height of the device viewport (Direct3D 8 terms)
};

struct VSIn
{
	float4 position : POSITION; // x, y, z, rhw
	float4 color1   : COLOR0;   // missing: white (the defaults stream)
};

struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;
};

VSOut vsMain(VSIn vin)
{
	const float w = 1.0 / vin.position.w;
	const float x = (vin.position.x - viewport.x) / viewport.z * 2.0 - 1.0;
	const float y = 1.0 - (vin.position.y - viewport.y) / viewport.w * 2.0;
	VSOut o;
	o.position = float4(x * w, y * w, vin.position.z * w, w);
	o.diffuse = vin.color1;
	return o;
}

float4 psMain(VSOut pin) : SV_Target
{
	return pin.diffuse;
}
