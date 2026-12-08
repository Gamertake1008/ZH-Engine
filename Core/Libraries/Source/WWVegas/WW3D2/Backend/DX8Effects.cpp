/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2025 Electronic Arts Inc.
**
**	This program is free software: you can redistribute it and/or modify
**	it under the terms of the GNU General Public License as published by
**	the Free Software Foundation, either version 3 of the License, or
**	(at your option) any later version.
**
**	This program is distributed in the hope that it will be useful,
**	but WITHOUT ANY WARRANTY; without even the implied warranty of
**	MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
**	GNU General Public License for more details.
**
**	You should have received a copy of the GNU General Public License
**	along with this program.  If not, see <http://www.gnu.org/licenses/>.
*/

// DX8Effects.cpp
// The effects (rendereffect.h) in the Direct3D 8 renderer. Each one does exactly what
// the game code did before, call for call and in the same order, so that the pictures
// stay the same: this renderer is the reference the Direct3D 11 renderer is compared
// with. That includes what an effect leaves set behind it and what it takes over from
// the draw before (the next draw of the game may depend on it).

#include "WW3D2/Renderer.h"
#include "WW3D2/Backend/DX8Effects.h"

#include "WW3D2/dx8wrapper.h"
#include "WW3D2/dx8vertexbuffer.h"
#include "WW3D2/dx8indexbuffer.h"
#include "WW3D2/shader.h"
#include "WW3D2/surfaceclass.h"
#include "WW3D2/texture.h"
#include "WW3D2/vertmaterial.h"
#include "WWDebug/wwdebug.h"
#include "WWMath/matrix3d.h"
#include "WWMath/matrix4.h"

namespace
{

// ----------------------------------------------------------------------------
//
// Common parts
//
// ----------------------------------------------------------------------------

// Textures loaded by the asset manager come to the device only when first applied. A
// texture bound with Bind_Texture is not applied, so load it here.
void Ensure_Initialized(TextureClass * texture)
{
	if (!texture->Is_Initialized())
		texture->Init();
}

// The texture matrix of a projected layer on a stage that takes the camera space
// position as its coordinates: the inverse view matrix (back to world space), then the
// layer's steps, one D3DXMatrixMultiply each as the game computed them with D3DX:
//   inverse * T(origin) * S * T(offset), the translations only where the layer uses them
// The shroud has the origin only, clouds and the water noise the offset only, the mask
// both (or the origin only, when it scales to 0). A translation by 0 is not the same:
// it can turn a -0 into +0. Matrix4x4 holds the transpose of the Direct3D layout, so each
// D3DX product is the product the other way round; Inverse_SSE and the product give the
// same bits as D3DX (d3dxmathtest).
Matrix4x4 Translation(const float t[2])
{
	return Matrix4x4(
		1.0f, 0.0f, 0.0f, t[0],
		0.0f, 1.0f, 0.0f, t[1],
		0.0f, 0.0f, 1.0f, 0.0f,
		0.0f, 0.0f, 0.0f, 1.0f);
}

void Set_Projected_Layer_Transform(unsigned stage, const RenderProjectedLayer & layer)
{
	WWASSERT(layer.use_origin || (layer.origin[0] == 0.0f && layer.origin[1] == 0.0f));
	WWASSERT(layer.use_offset || (layer.offset[0] == 0.0f && layer.offset[1] == 0.0f));

	D3DMATRIX view;
	DX8Wrapper::_Get_DX8_Transform(D3DTS_VIEW, view);
	Matrix4x4 m;
	float det;
	Matrix4x4::Inverse_SSE(&m, &det, To_Matrix4x4(view));

	const Matrix4x4 scale(
		layer.scale[0], 0.0f, 0.0f, 0.0f,
		0.0f, layer.scale[1], 0.0f, 0.0f,
		0.0f, 0.0f, 1.0f, 0.0f,
		0.0f, 0.0f, 0.0f, 1.0f);
	if (layer.use_origin)
		m = Translation(layer.origin) * m;
	m = scale * m;
	if (layer.use_offset)
		m = Translation(layer.offset) * m;
	DX8Wrapper::_Set_DX8_Transform((D3DTRANSFORMSTATETYPE)(D3DTS_TEXTURE0 + stage), To_D3DMATRIX(m));
}

// The stage takes the camera space position as its coordinates, through the layer's
// texture matrix.
void Set_Projected_Coordinates(unsigned stage)
{
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXCOORDINDEX, D3DTSS_TCI_CAMERASPACEPOSITION);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_COUNT2);
}

void Set_Prelit_Material()
{
	VertexMaterialClass * material = VertexMaterialClass::Get_Preset(VertexMaterialClass::PRELIT_DIFFUSE);
	Renderer::Set_Material(material);
	REF_PTR_RELEASE(material);
}

// The shroud on a stage as W3DShaderManager's shroud shader set it up
// (ShroudTextureShader::set): on stage 0 with the shader of the shroud pass, and always
// with the depth compared for equal.
void Set_Shroud_Stage(unsigned stage, const RenderProjectedLayer & shroud, bool debug_alpha)
{
	Set_Prelit_Material();
	Renderer::Set_Texture(stage, shroud.texture);
	if (stage == 0)
		Renderer::Set_Shader(debug_alpha ? ShaderClass::_PresetAlphaSpriteShader : ShaderClass::_PresetMultiplicativeSpriteShader);
	Renderer::Apply_Render_State_Changes();

	Set_Projected_Coordinates(stage);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZFUNC, D3DCMP_EQUAL);
	Set_Projected_Layer_Transform(stage, shroud);
}

// ...and what the shroud shader's reset did with it.
void Reset_Shroud_Stage(unsigned stage)
{
	Renderer::Set_Texture(stage, nullptr);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZFUNC, D3DCMP_LESSEQUAL);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXCOORDINDEX, stage);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE);
}

// ----------------------------------------------------------------------------
//
// Water
//
// ----------------------------------------------------------------------------

// The pixel shaders the game wrote for its water (ps.1.1). t0 water texture, t1 sparkles,
// t2 noise, t3 the alpha edge of a river or the shroud of an area; v0 vertex colour.
static const DWORD riverWaterShader[] =
{
	D3DPS_VERSION(1, 1),
	0x00000042, 0xb00f0000,                         // tex t0
	0x00000042, 0xb00f0001,                         // tex t1
	0x00000042, 0xb00f0002,                         // tex t2
	0x00000042, 0xb00f0003,                         // tex t3
	0x00000005, 0x80070000, 0x90e40000, 0xb0e40000, // mul r0.rgb, v0, t0 ; blend vertex color into t0.
	0x00000001, 0x80080000, 0xb0e40000,             // mov r0.a, t0 ; keep vertex alpha from fading the base water.
	0x00000005, 0x800f0001, 0xb0e40001, 0xb0e40002, // mul r1, t1, t2
	0x00000002, 0x80070001, 0x80e40001, 0xb0e40003, // add r1.rgb, r1, t3
	0x00000005, 0x80070001, 0x80e40001, 0x90ff0000, // mul r1.rgb, r1, v0.a
	0x40000005, 0x80080000, 0x80e40000, 0xb0e40003, // +mul r0.a, r0, t3
	0x00000002, 0x80070000, 0x80e40000, 0x80e40001, // add r0.rgb, r0, r1
	D3DPS_END(),
};

static const DWORD trapezoidWaterShader[] =
{
	D3DPS_VERSION(1, 1),
	0x00000042, 0xb00f0000,                                     // tex t0 ; get water texture
	0x00000042, 0xb00f0001,                                     // tex t1 ; get white highlights on black background
	0x00000042, 0xb00f0002,                                     // tex t2 ; get white highlights with more tiling
	0x00000042, 0xb00f0003,                                     // tex t3 ; get black shroud
	0x00000005, 0x800f0000, 0x90e40000, 0xb0e40000,             // mul r0, v0, t0 ; blend vertex color and alpha into base texture.
	0x00000004, 0x80070000, 0xb0e40001, 0xb0e40002, 0x80e40000, // mad r0.rgb, t1, t2, r0 ; blend sparkles and noise
	0x00000005, 0x80070000, 0x80e40000, 0xb0e40003,             // mul r0.rgb, r0, t3 ; blend in black shroud
	D3DPS_END(),
};

// The game sets c0 for its water shaders; neither reads it.
const float WaterConstant[4] = { 0.1f, 0.1f, 0.1f, 1.0f };

bool WaterShadersCreated = false;
RenderPixelShader RiverShader = 0;
RenderPixelShader AreaShader = 0;

// Stage 3 of an area without shroud: white, as a pixel shader reads no texture as
// undefined colours on some cards.
TextureClass * WhiteTexture = nullptr;

bool Create_Water_Shaders()
{
	if (!WaterShadersCreated)
	{
		RiverShader = Renderer::Create_Pixel_Shader("WaterRiver", riverWaterShader);
		AreaShader = Renderer::Create_Pixel_Shader("WaterTrapezoid", trapezoidWaterShader);
		WaterShadersCreated = true;
		// Every card with Direct3D 8 drivers today runs pixel shader 1.1; the ways the
		// game had for cards without them are gone.
		WWASSERT(RiverShader != 0 && AreaShader != 0);
	}
	return RiverShader != 0 && AreaShader != 0;
}

void Fill_White_Texture()
{
	SurfaceClass * surface = WhiteTexture->Get_Surface_Level();
	int pitch;
	void * bits = surface->Lock(&pitch);
	const unsigned int bytes_per_pixel = surface->Get_Bytes_Per_Pixel();
	surface->Draw_Pixel(0, 0, 0xffffffff, bytes_per_pixel, bits, pitch);
	surface->Unlock();
	REF_PTR_RELEASE(surface);
}

TextureClass * White_Texture()
{
	if (WhiteTexture == nullptr)
	{
		WhiteTexture = W3DNEW TextureClass(1, 1, WW3D_FORMAT_A4R4G4B4, MIP_LEVELS_1);
		Fill_White_Texture();
	}
	else if (!WhiteTexture->Is_Initialized())
	{
		WhiteTexture->Init();
		Fill_White_Texture();
	}
	return WhiteTexture;
}

void Set_Water_Shader(const RenderWaterDesc & water)
{
	Renderer::Set_Shader(water.additive ? ShaderClass::_PresetAdditiveShader : ShaderClass::_PresetAlphaShader);
	Set_Prelit_Material();
}

// Sparkles on stage 1 and noise on stage 2, both from uv set 0 / the world position.
void Set_Sparkles_And_Noise(const RenderWaterDesc & water)
{
	Ensure_Initialized(water.sparkles);
	Renderer::Bind_Texture(1, water.sparkles);

	Ensure_Initialized(water.noise.texture);
	Renderer::Bind_Texture(2, water.noise.texture);

	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ADDRESSU, D3DTADDRESS_WRAP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ADDRESSV, D3DTADDRESS_WRAP);

	DX8Wrapper::Set_DX8_Texture_Stage_State(2, D3DTSS_TEXCOORDINDEX, D3DTSS_TCI_CAMERASPACEPOSITION);
	DX8Wrapper::Set_DX8_Texture_Stage_State(2, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_COUNT2);
	DX8Wrapper::Set_DX8_Texture_Stage_State(2, D3DTSS_ADDRESSU, D3DTADDRESS_WRAP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(2, D3DTSS_ADDRESSV, D3DTADDRESS_WRAP);
	Set_Projected_Layer_Transform(2, water.noise);
}

// The shroud of an area on stage 3: the depth test the water needs after it, as the
// shroud shader compares depth for EQUAL and the water writes no depth.
void Set_Area_Shroud(const RenderProjectedLayer & shroud)
{
	Set_Shroud_Stage(3, shroud, false);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZFUNC, D3DCMP_LESSEQUAL);
}

// Everything an area and the grid set before their draw.
void Setup_Area(const RenderWaterDesc & water)
{
	Renderer::Set_Texture(0, water.water);
	Set_Water_Shader(water);
	Renderer::Apply_Render_State_Changes();

	if (water.shroud.texture != nullptr)
	{
		Set_Area_Shroud(water.shroud);
	}
	else
	{
		Renderer::Bind_Texture(3, White_Texture());
	}

	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ALPHAOP, D3DTOP_ADD);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 0);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_TEXCOORDINDEX, 0);

	Set_Sparkles_And_Noise(water);

	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(2, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(2, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);

	Renderer::Set_Pixel_Shader_Constant(0, WaterConstant, 1);
	Renderer::Set_Pixel_Shader(AreaShader);
}

void Draw_River(const RenderWaterDesc & water, const DynamicVBAccessClass & vertices,
	const DynamicIBAccessClass & indices, unsigned int start_index, unsigned int polygon_count,
	unsigned int min_vertex_index, unsigned int vertex_count)
{
	Renderer::Set_Transform(RenderTransform_World, Matrix3D(1));
	Renderer::Set_Index_Buffer(indices, 0);
	Renderer::Set_Vertex_Buffer(vertices);
	Renderer::Set_Texture(0, water.water);

	Set_Water_Shader(water);
	Renderer::Apply_Render_State_Changes();
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ALPHAOP, D3DTOP_ADD);
	Ensure_Initialized(water.alpha_edge);
	Renderer::Bind_Texture(3, water.alpha_edge);
	DX8Wrapper::Set_DX8_Texture_Stage_State(3, D3DTSS_ADDRESSU, D3DTADDRESS_WRAP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(3, D3DTSS_ADDRESSV, D3DTADDRESS_WRAP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 0);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_TEXCOORDINDEX, 0);
	DX8Wrapper::Set_DX8_Texture_Stage_State(3, D3DTSS_TEXCOORDINDEX, 1);

	Set_Sparkles_And_Noise(water);

	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(2, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(2, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(3, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(3, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);
	Renderer::Set_Pixel_Shader_Constant(0, WaterConstant, 1);
	Renderer::Set_Pixel_Shader(RiverShader);

	// Additive: the colour times alpha, so the alpha edge darkens the banks.
	if (water.additive)
		DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_SRCALPHA);

	Renderer::Set_Pixel_Shader(RiverShader);
	const unsigned cull = DX8Wrapper::Get_Current_DX8_Render_State(D3DRS_CULLMODE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_CULLMODE, D3DCULL_NONE);

	Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);

	Renderer::Set_Pixel_Shader(0);
	if (water.additive)
		DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_ONE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_CULLMODE, cull);
}

void Draw_Area(const RenderWaterDesc & water, const DynamicVBAccessClass & vertices,
	const DynamicIBAccessClass & indices, unsigned int start_index, unsigned int polygon_count,
	unsigned int min_vertex_index, unsigned int vertex_count)
{
	Renderer::Set_Transform(RenderTransform_World, Matrix3D(1));
	Renderer::Set_Index_Buffer(indices, 0);
	Renderer::Set_Vertex_Buffer(vertices);

	Setup_Area(water);

	if (water.soft_edge)
	{
		DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_DESTALPHA);
		if (!water.additive)
			DX8Wrapper::Set_DX8_Render_State(D3DRS_DESTBLEND, D3DBLEND_INVDESTALPHA);
	}

	const unsigned cull = DX8Wrapper::Get_Current_DX8_Render_State(D3DRS_CULLMODE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_CULLMODE, D3DCULL_NONE);

	Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);

	Renderer::Set_Pixel_Shader(0);
	// Blending back as the W3D shader set it.
	if (!water.additive)
	{
		DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_SRCALPHA);
		DX8Wrapper::Set_DX8_Render_State(D3DRS_DESTBLEND, D3DBLEND_INVSRCALPHA);
	}
	else
	{
		DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_ONE);
		DX8Wrapper::Set_DX8_Render_State(D3DRS_DESTBLEND, D3DBLEND_ONE);
	}

	if (water.shroud.texture != nullptr)
	{
		Reset_Shroud_Stage(3);
		Renderer::Bind_Texture(3, nullptr);
		// The game left EQUAL here, as the shroud shader works with it.
		DX8Wrapper::Set_DX8_Render_State(D3DRS_ZFUNC, D3DCMP_EQUAL);
	}
	DX8Wrapper::Set_DX8_Render_State(D3DRS_CULLMODE, cull);
}

} // namespace

void Renderer::Draw_Water(const RenderWaterDesc & water, const DynamicVBAccessClass & vertices,
	const DynamicIBAccessClass & indices, unsigned int start_index, unsigned int polygon_count,
	unsigned int min_vertex_index, unsigned int vertex_count)
{
	if (!Create_Water_Shaders())
		return;

	if (water.kind == RenderWater_River)
		Draw_River(water, vertices, indices, start_index, polygon_count, min_vertex_index, vertex_count);
	else
		Draw_Area(water, vertices, indices, start_index, polygon_count, min_vertex_index, vertex_count);
}

void Renderer::Draw_Water_Grid(const RenderWaterDesc & water, const Matrix3D & world,
	const VertexBufferClass * vertices, const IndexBufferClass * indices,
	unsigned int polygon_count, unsigned int vertex_count)
{
	WWASSERT(water.kind == RenderWater_Area);
	if (!Create_Water_Shaders())
		return;

	Renderer::Set_Transform(RenderTransform_World, world);
	Setup_Area(water);

	Renderer::Set_Index_Buffer(indices, 0);
	Renderer::Set_Vertex_Buffer(vertices);
	Renderer::Apply_Render_State_Changes();

	// The grid leaves the shroud on stage 3 and the depth test as they are.
	Renderer::Draw_Strip(0, polygon_count, 0, vertex_count);

	Renderer::Set_Pixel_Shader(0);
	Renderer::Set_Texture(0, nullptr);
	Renderer::Set_Texture(1, nullptr);
	ShaderClass::Invalidate();
}

// ----------------------------------------------------------------------------
//
// Layers on W3D materials: as W3DShaderManager's shroud, cloud and mask shaders and
// the places that used them set up the texture stages.
//
// ----------------------------------------------------------------------------

void Renderer::Begin_Shroud_Pass(const RenderProjectedLayer & shroud, bool debug_alpha)
{
	Set_Shroud_Stage(0, shroud, debug_alpha);
}

// The shore waves (W3DWaterTracks): the shroud stage, then the waves changed its
// colour and alpha to multiply and the depth test back to less or equal, as they write
// no depth.
void Renderer::Set_Shroud_Layer(unsigned stage, const RenderProjectedLayer & shroud)
{
	WWASSERT(stage > 0);
	Set_Shroud_Stage(stage, shroud, false);

	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG1, D3DTA_TEXTURE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG2, D3DTA_CURRENT);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLOROP, D3DTOP_MODULATE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAOP, D3DTOP_MODULATE);

	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZFUNC, D3DCMP_LESSEQUAL);
}

void Renderer::End_Shroud(unsigned stage)
{
	Reset_Shroud_Stage(stage);
}

// W3DShaderManager::setShroudTex: the alpha is the stage before's (SELECTARG2).
void Renderer::Set_Shroud_Colour_Layer(unsigned stage, const RenderProjectedLayer & shroud)
{
	Renderer::Set_Texture(stage, shroud.texture);

	Set_Projected_Coordinates(stage);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG1, D3DTA_TEXTURE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG2, D3DTA_CURRENT);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAARG1, D3DTA_TEXTURE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAARG2, D3DTA_CURRENT);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLOROP, D3DTOP_MODULATE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAOP, D3DTOP_SELECTARG2);

	Set_Projected_Layer_Transform(stage, shroud);
}

// CloudTextureShader. The texture is bound as it is: the game did not load it here.
void Renderer::Set_Cloud_Layer(unsigned stage, const RenderProjectedLayer & clouds)
{
	Set_Projected_Coordinates(stage);
	Set_Projected_Layer_Transform(stage, clouds);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ADDRESSU, D3DTADDRESS_WRAP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ADDRESSV, D3DTADDRESS_WRAP);

	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG1, D3DTA_TEXTURE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG2, D3DTA_CURRENT);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLOROP, D3DTOP_MODULATE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAARG1, D3DTA_TEXTURE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAARG2, D3DTA_CURRENT);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAOP, D3DTOP_MODULATE);

	Renderer::Bind_Texture(stage, clouds.texture);
}

void Renderer::End_Cloud_Layer(unsigned stage)
{
	Renderer::Bind_Texture(stage, nullptr);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXCOORDINDEX, D3DTSS_TCI_PASSTHRU | stage);

	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLOROP, D3DTOP_DISABLE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAOP, D3DTOP_DISABLE);
}

// MaskTextureShader.
void Renderer::Begin_Mask_Pass(const RenderProjectedLayer & mask)
{
	Set_Prelit_Material();
	Renderer::Set_Texture(0, mask.texture);
	ShaderClass shader = ShaderClass::_PresetOpaqueShader;
	shader.Set_Primary_Gradient(ShaderClass::GRADIENT_DISABLE);
	Renderer::Set_Shader(shader);
	Renderer::Apply_Render_State_Changes();

	Set_Projected_Coordinates(0);
	Set_Projected_Layer_Transform(0, mask);
}

void Renderer::End_Mask_Pass()
{
	Renderer::Set_Texture(0, nullptr);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 0);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE);
}

// ----------------------------------------------------------------------------
//
// Terrain: as W3DShaderManager's terrain shader set up the stages and reset them.
//
// ----------------------------------------------------------------------------

namespace
{

// The game's terrain pixel shaders (ps.1.1), assembled from terrain.nvp, terrainnoise.nvp
// and terrainnoise2.nvp (word for word the files in ShadersZH.big). t0/t1 tiles, t2/t3
// layers, v0 vertex colour.
static const DWORD terrainShader[] =
{
	D3DPS_VERSION(1, 1),
	0x00000042, 0xb00f0000,                         // tex t0
	0x00000042, 0xb00f0001,                         // tex t1
	0x00000012, 0x800f0000, 0x90ff0000, 0xb0e40001, 0xb0e40000, // lrp r0, v0.a, t1, t0 ; alpha blend between 2 textures
	0x00000005, 0x800f0000, 0x80e40000, 0x90e40000, // mul r0, r0, v0 ; apply diffuse lighting
	D3DPS_END(),
};

static const DWORD terrainNoise1Shader[] =
{
	D3DPS_VERSION(1, 1),
	0x00000042, 0xb00f0000,                         // tex t0
	0x00000042, 0xb00f0001,                         // tex t1
	0x00000042, 0xb00f0002,                         // tex t2
	0x00000012, 0x800f0000, 0x90ff0000, 0xb0e40001, 0xb0e40000, // lrp r0, v0.a, t1, t0
	0x00000005, 0x800f0000, 0x80e40000, 0x90e40000, // mul r0, r0, v0
	0x00000005, 0x800f0000, 0x80e40000, 0xb0e40002, // mul r0, r0, t2 ; modulate with texture 2
	D3DPS_END(),
};

static const DWORD terrainNoise2Shader[] =
{
	D3DPS_VERSION(1, 1),
	0x00000042, 0xb00f0000,                         // tex t0
	0x00000042, 0xb00f0001,                         // tex t1
	0x00000042, 0xb00f0002,                         // tex t2
	0x00000042, 0xb00f0003,                         // tex t3
	0x00000012, 0x800f0000, 0x90ff0000, 0xb0e40001, 0xb0e40000, // lrp r0, v0.a, t1, t0
	0x00000005, 0x800f0000, 0x80e40000, 0x90e40000, // mul r0, r0, v0
	0x00000005, 0x800f0000, 0x80e40000, 0xb0e40002, // mul r0, r0, t2
	0x00000005, 0x800f0000, 0x80e40000, 0xb0e40003, // mul r0, r0, t3 ; modulate with texture 3
	D3DPS_END(),
};

bool TerrainShadersCreated = false;
RenderPixelShader TerrainShader = 0;
RenderPixelShader TerrainNoise1Shader = 0;
RenderPixelShader TerrainNoise2Shader = 0;

bool Create_Terrain_Shaders()
{
	if (!TerrainShadersCreated)
	{
		TerrainShader = Renderer::Create_Pixel_Shader("Terrain", terrainShader);
		TerrainNoise1Shader = Renderer::Create_Pixel_Shader("TerrainNoise1", terrainNoise1Shader);
		TerrainNoise2Shader = Renderer::Create_Pixel_Shader("TerrainNoise2", terrainNoise2Shader);
		TerrainShadersCreated = true;
		WWASSERT(TerrainShader != 0 && TerrainNoise1Shader != 0 && TerrainNoise2Shader != 0);
	}
	return TerrainShader != 0 && TerrainNoise1Shader != 0 && TerrainNoise2Shader != 0;
}

void Release_Terrain_Shaders()
{
	Renderer::Release_Pixel_Shader(TerrainShader);
	Renderer::Release_Pixel_Shader(TerrainNoise1Shader);
	Renderer::Release_Pixel_Shader(TerrainNoise2Shader);
	TerrainShader = 0;
	TerrainNoise1Shader = 0;
	TerrainNoise2Shader = 0;
	TerrainShadersCreated = false;
}

void Set_Filter(unsigned stage, D3DTEXTUREFILTERTYPE min, D3DTEXTUREFILTERTYPE mag)
{
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_MINFILTER, min);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_MAGFILTER, mag);
}

void Set_Wrap(unsigned stage)
{
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ADDRESSU, D3DTADDRESS_WRAP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ADDRESSV, D3DTADDRESS_WRAP);
}

} // namespace

// TerrainShaderPixelShader::set. The texture matrices of the layers come last per stage,
// where the game set them.
void Renderer::Begin_Terrain(const RenderTerrainDesc & terrain)
{
	if (!Create_Terrain_Shaders())
		return;

	Renderer::Apply_Render_State_Changes();

	Renderer::Bind_Texture(0, terrain.tiles[0]);
	Renderer::Bind_Texture(1, terrain.tiles[1]);

	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSU, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSV, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ADDRESSU, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ADDRESSV, D3DTADDRESS_CLAMP);

	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 0);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_TEXCOORDINDEX, 1);

	if (terrain.filter != RenderTerrainFilter_Point)
	{
		Set_Filter(0, D3DTEXF_LINEAR, D3DTEXF_LINEAR);
		Set_Filter(1, D3DTEXF_LINEAR, D3DTEXF_LINEAR);
	}
	else
	{
		Set_Filter(0, D3DTEXF_POINT, D3DTEXF_POINT);
		Set_Filter(1, D3DTEXF_POINT, D3DTEXF_POINT);
	}
	if (terrain.filter == RenderTerrainFilter_Trilinear)
	{
		DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MIPFILTER, D3DTEXF_LINEAR);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_MIPFILTER, D3DTEXF_LINEAR);
	}
	else
	{
		DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MIPFILTER, D3DTEXF_POINT);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_MIPFILTER, D3DTEXF_LINEAR);
	}

	if (!terrain.use_clouds && !terrain.use_light_map)
	{
		Renderer::Set_Pixel_Shader(TerrainShader);
		return;
	}

	Set_Projected_Coordinates(2);
	Set_Wrap(2);

	if (terrain.use_clouds && terrain.use_light_map)
	{
		// clouds on stage 2, light map on stage 3
		Set_Wrap(3);
		Renderer::Bind_Texture(2, terrain.clouds.texture);
		Renderer::Bind_Texture(3, terrain.light_map.texture);
		Renderer::Set_Pixel_Shader(TerrainNoise2Shader);

		Set_Filter(2, D3DTEXF_LINEAR, D3DTEXF_LINEAR);
		Set_Filter(3, D3DTEXF_POINT, D3DTEXF_LINEAR);

		Set_Projected_Layer_Transform(2, terrain.clouds);
		Set_Projected_Layer_Transform(3, terrain.light_map);
		Set_Projected_Coordinates(3);
	}
	else
	{
		// the one layer on stage 2
		Renderer::Set_Pixel_Shader(TerrainNoise1Shader);
		if (terrain.use_clouds)
		{
			Renderer::Bind_Texture(2, terrain.clouds.texture);
			Set_Filter(2, D3DTEXF_LINEAR, D3DTEXF_LINEAR);
			Set_Projected_Layer_Transform(2, terrain.clouds);
		}
		else
		{
			Renderer::Bind_Texture(2, terrain.light_map.texture);
			Set_Filter(2, D3DTEXF_POINT, D3DTEXF_LINEAR);
			Set_Projected_Layer_Transform(2, terrain.light_map);
		}
	}
}

// TerrainShaderPixelShader::reset.
void Renderer::End_Terrain()
{
	Renderer::Bind_Texture(2, nullptr);
	Renderer::Bind_Texture(3, nullptr);

	Renderer::Set_Pixel_Shader(0);

	Renderer::Bind_Texture(0, nullptr);
	Renderer::Bind_Texture(1, nullptr);

	for (unsigned stage = 0; stage < 4; ++stage)
	{
		DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE);
		DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXCOORDINDEX, D3DTSS_TCI_PASSTHRU | stage);
	}

	Renderer::Invalidate_Cached_Render_States();
}

// ----------------------------------------------------------------------------
//
// Flat terrain: as W3DShaderManager's flat terrain shader set up the stages (its reset
// was the terrain's, End_Terrain).
//
// ----------------------------------------------------------------------------

namespace
{

// The game's flat terrain pixel shaders (ps.1.1), assembled from fterrain0.nvp,
// fterrain.nvp, fterrainnoise.nvp and fterrainnoise2.nvp (word for word the files in
// ShadersZH.big). t1 tile; t0, t2, t3 the layers in the order they were laid on.
static const DWORD flatTerrain0Shader[] =
{
	D3DPS_VERSION(1, 1),
	0x00000042, 0xb00f0001,                         // tex t1 ; get texture 1
	0x00000001, 0x800f0000, 0xb0e40001,             // mov r0, t1 ; load terrain
	0x00000005, 0x800f0000, 0x80e40000, 0x90e40000, // mul r0, r0, v0 ; apply diffuse lighting
	D3DPS_END(),
};

static const DWORD flatTerrainShader[] =
{
	D3DPS_VERSION(1, 1),
	0x00000042, 0xb00f0000,                         // tex t0
	0x00000042, 0xb00f0001,                         // tex t1
	0x00000005, 0x800f0000, 0xb0e40001, 0xb0e40000, // mul r0, t1, t0 ; multiply blend between 2 textures
	0x00000005, 0x800f0000, 0x80e40000, 0x90e40000, // mul r0, r0, v0 ; apply diffuse lighting
	D3DPS_END(),
};

static const DWORD flatTerrainNoise1Shader[] =
{
	D3DPS_VERSION(1, 1),
	0x00000042, 0xb00f0000,                         // tex t0
	0x00000042, 0xb00f0001,                         // tex t1
	0x00000042, 0xb00f0002,                         // tex t2
	0x00000005, 0x800f0000, 0xb0e40001, 0xb0e40000, // mul r0, t1, t0 ; multiply shroud into terrain
	0x00000005, 0x800f0000, 0x80e40000, 0x90e40000, // mul r0, r0, v0 ; apply diffuse lighting
	0x00000005, 0x800f0000, 0x80e40000, 0xb0e40002, // mul r0, r0, t2 ; modulate with texture 2
	D3DPS_END(),
};

static const DWORD flatTerrainNoise2Shader[] =
{
	D3DPS_VERSION(1, 1),
	0x00000042, 0xb00f0000,                         // tex t0
	0x00000042, 0xb00f0001,                         // tex t1
	0x00000042, 0xb00f0002,                         // tex t2
	0x00000042, 0xb00f0003,                         // tex t3
	0x00000005, 0x800f0000, 0xb0e40001, 0xb0e40000, // mul r0, t1, t0 ; multiply shroud into terrain
	0x00000005, 0x800f0000, 0x80e40000, 0x90e40000, // mul r0, r0, v0 ; apply diffuse lighting
	0x00000005, 0x800f0000, 0x80e40000, 0xb0e40002, // mul r0, r0, t2 ; modulate with texture 2
	0x00000005, 0x800f0000, 0x80e40000, 0xb0e40003, // mul r0, r0, t3 ; modulate with texture 3
	D3DPS_END(),
};

bool FlatTerrainShadersCreated = false;
RenderPixelShader FlatTerrainShaders[4] = {};	// by the number of layers

bool Create_Flat_Terrain_Shaders()
{
	if (!FlatTerrainShadersCreated)
	{
		FlatTerrainShaders[0] = Renderer::Create_Pixel_Shader("FlatTerrain0", flatTerrain0Shader);
		FlatTerrainShaders[1] = Renderer::Create_Pixel_Shader("FlatTerrain", flatTerrainShader);
		FlatTerrainShaders[2] = Renderer::Create_Pixel_Shader("FlatTerrainNoise1", flatTerrainNoise1Shader);
		FlatTerrainShaders[3] = Renderer::Create_Pixel_Shader("FlatTerrainNoise2", flatTerrainNoise2Shader);
		FlatTerrainShadersCreated = true;
		WWASSERT(FlatTerrainShaders[0] != 0 && FlatTerrainShaders[1] != 0 && FlatTerrainShaders[2] != 0 && FlatTerrainShaders[3] != 0);
	}
	return FlatTerrainShaders[0] != 0 && FlatTerrainShaders[1] != 0 && FlatTerrainShaders[2] != 0 && FlatTerrainShaders[3] != 0;
}

void Release_Flat_Terrain_Shaders()
{
	for (int i = 0; i < 4; ++i)
	{
		Renderer::Release_Pixel_Shader(FlatTerrainShaders[i]);
		FlatTerrainShaders[i] = 0;
	}
	FlatTerrainShadersCreated = false;
}

// The layers go on stage 0, 2, 3 in turn (stage 1 has the tile).
unsigned Next_Flat_Layer_Stage(unsigned stage)
{
	++stage;
	if (stage == 1)
		++stage;
	return stage;
}

// A cloud or light map layer of the flat terrain on a stage.
void Set_Flat_Terrain_Layer(unsigned stage, const RenderProjectedLayer & layer)
{
	Set_Projected_Coordinates(stage);
	Set_Wrap(stage);
	Renderer::Bind_Texture(stage, layer.texture);
	Set_Projected_Layer_Transform(stage, layer);
	Set_Filter(stage, D3DTEXF_LINEAR, D3DTEXF_LINEAR);
}

} // namespace

// FlatTerrainShaderPixelShader::set.
void Renderer::Begin_Flat_Terrain(const RenderFlatTerrainDesc & terrain)
{
	if (!Create_Flat_Terrain_Shaders())
		return;

	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSU, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSV, D3DTADDRESS_CLAMP);
	Renderer::Set_Texture(0, terrain.clouds.texture);
	Renderer::Set_Texture(1, terrain.clouds.texture);
	Renderer::Apply_Render_State_Changes();

	// the tile on stage 1
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ADDRESSU, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ADDRESSV, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_TEXCOORDINDEX, 0);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE);
	if (terrain.filter != RenderTerrainFilter_Point)
		Set_Filter(1, D3DTEXF_LINEAR, D3DTEXF_LINEAR);
	else
		Set_Filter(1, D3DTEXF_POINT, D3DTEXF_POINT);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_MIPFILTER,
		terrain.filter == RenderTerrainFilter_Trilinear ? D3DTEXF_LINEAR : D3DTEXF_POINT);

	unsigned stage = 0;
	unsigned layers = 0;
	if (terrain.use_shroud)
	{
		Set_Projected_Coordinates(stage);
		Set_Projected_Layer_Transform(stage, terrain.shroud);
		DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ADDRESSU, D3DTADDRESS_CLAMP);
		DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ADDRESSV, D3DTADDRESS_CLAMP);
		Set_Filter(stage, D3DTEXF_LINEAR, D3DTEXF_LINEAR);
		Renderer::Bind_Texture(stage, terrain.shroud.texture);
		stage = Next_Flat_Layer_Stage(stage);
		++layers;
	}
	if (terrain.use_clouds)
	{
		Set_Flat_Terrain_Layer(stage, terrain.clouds);
		stage = Next_Flat_Layer_Stage(stage);
		++layers;
	}
	if (terrain.use_light_map)
	{
		Set_Flat_Terrain_Layer(stage, terrain.light_map);
		stage = Next_Flat_Layer_Stage(stage);
		++layers;
	}
	Renderer::Set_Pixel_Shader(FlatTerrainShaders[layers]);

	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHABLENDENABLE, false);
	Renderer::Apply_Render_State_Changes();
	// The game bound the light map once more, on the stage after the last layer.
	Renderer::Bind_Texture(stage, terrain.light_map.texture);
}

// ----------------------------------------------------------------------------
//
// Roads: as W3DShaderManager's road shaders set up the stages and reset them. With
// both layers the game drew them with a pixel shader, else with the texture stages.
//
// ----------------------------------------------------------------------------

namespace
{

// The game's road pixel shader (ps.1.1), assembled from roadnoise2.nvp (word for word
// the file in ShadersZH.big). t0 road, t1 clouds, t2 light map, v0 vertex colour.
static const DWORD roadNoise2Shader[] =
{
	D3DPS_VERSION(1, 1),
	0x00000042, 0xb00f0000,                         // tex t0 ; get road texture
	0x00000042, 0xb00f0001,                         // tex t1 ; get cloud shadow texture
	0x00000042, 0xb00f0002,                         // tex t2 ; get noise texture
	0x00000005, 0x800f0000, 0xb0e40000, 0xb0e40001, // mul r0, t0, t1 ; modulate with cloud
	0x00000005, 0x800f0000, 0x80e40000, 0xb0e40002, // mul r0, r0, t2 ; modulate with noise
	0x00000005, 0x800f0000, 0x80e40000, 0x90e40000, // mul r0, r0, v0 ; apply diffuse lighting
	D3DPS_END(),
};

bool RoadShaderCreated = false;
RenderPixelShader RoadNoise2Shader = 0;

// What Begin_Road drew with, for End_Road.
bool RoadWithPixelShader = false;

bool Create_Road_Shader()
{
	if (!RoadShaderCreated)
	{
		RoadNoise2Shader = Renderer::Create_Pixel_Shader("RoadNoise2", roadNoise2Shader);
		RoadShaderCreated = true;
		WWASSERT(RoadNoise2Shader != 0);
	}
	return RoadNoise2Shader != 0;
}

void Release_Road_Shader()
{
	Renderer::Release_Pixel_Shader(RoadNoise2Shader);
	RoadNoise2Shader = 0;
	RoadShaderCreated = false;
}

// Depth, lighting and blending of every road.
void Set_Road_States()
{
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZFUNC, D3DCMP_LESSEQUAL);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZWRITEENABLE, FALSE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_LIGHTING, FALSE);
}

void Set_Road_Blending()
{
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHABLENDENABLE, true);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_SRCALPHA);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_DESTBLEND, D3DBLEND_INVSRCALPHA);
}

void Set_Modulate(unsigned stage, DWORD arg2)
{
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG1, D3DTA_TEXTURE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG2, arg2);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLOROP, D3DTOP_MODULATE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAARG1, D3DTA_TEXTURE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAARG2, arg2);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAOP, D3DTOP_MODULATE);
}

// The terrain's filter on a stage, as the game's terrain textures set it when applied.
void Set_Terrain_Texture_Filter(unsigned stage, RenderTerrainFilter filter)
{
	if (filter != RenderTerrainFilter_Point)
		Set_Filter(stage, D3DTEXF_LINEAR, D3DTEXF_LINEAR);
	else
		Set_Filter(stage, D3DTEXF_POINT, D3DTEXF_POINT);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_MIPFILTER,
		filter == RenderTerrainFilter_Trilinear ? D3DTEXF_LINEAR : D3DTEXF_POINT);
}

// The road texture on stage 0, applied. For the terrain's tile atlas also what the
// game's alpha terrain texture (AlphaTerrainTextureClass::Apply on stage 0) set up:
// the game applied it each time (measured), and the road then set most of it over.
void Set_Road_Texture(const RenderRoadDesc & road)
{
	Renderer::Set_Texture(0, road.texture);
	Renderer::Apply_Render_State_Changes();
	if (!road.terrain_tiles)
		return;

	Set_Terrain_Texture_Filter(0, road.filter);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSU, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSV, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_COLORARG1, D3DTA_TEXTURE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_COLORARG2, D3DTA_DIFFUSE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_COLOROP, D3DTOP_MODULATE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ALPHAOP, D3DTOP_MODULATE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 1);
	Set_Road_Blending();
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_COLOROP, D3DTOP_DISABLE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ALPHAOP, D3DTOP_DISABLE);
}

// RoadShaderPixelShader::set: both layers.
void Begin_Road_Pixel_Shader(const RenderRoadDesc & road)
{
	Set_Road_Texture(road);

	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 0);

	Set_Road_States();
	Set_Road_Blending();

	const D3DTEXTUREFILTERTYPE mip = road.filter == RenderTerrainFilter_Trilinear ? D3DTEXF_LINEAR : D3DTEXF_POINT;
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MIPFILTER, mip);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_MIPFILTER, mip);

	Set_Projected_Coordinates(1);
	Set_Wrap(1);
	Set_Wrap(2);

	Renderer::Set_Texture(1, road.clouds.texture);
	Renderer::Set_Texture(2, road.light_map.texture);

	Renderer::Set_Pixel_Shader(RoadNoise2Shader);

	Set_Filter(1, D3DTEXF_LINEAR, D3DTEXF_LINEAR);
	Set_Filter(2, D3DTEXF_POINT, D3DTEXF_LINEAR);

	Set_Projected_Layer_Transform(1, road.clouds);
	Set_Projected_Layer_Transform(2, road.light_map);

	Set_Projected_Coordinates(2);
}

// RoadShader2Stage::set: no or one layer.
void Begin_Road_Stages(const RenderRoadDesc & road)
{
	Set_Road_Texture(road);

	Set_Road_States();

	// lighting comes from the vertex colour
	Set_Modulate(0, D3DTA_DIFFUSE);

	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 0);
	Set_Road_Blending();

	if (road.use_clouds || road.use_light_map)
	{
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_MIPFILTER, road.filter == RenderTerrainFilter_Trilinear ? D3DTEXF_LINEAR : D3DTEXF_POINT);

		Set_Projected_Coordinates(1);
		Set_Wrap(1);

		Set_Modulate(1, D3DTA_CURRENT);

		if (road.use_clouds)
		{
			Renderer::Set_Texture(1, road.clouds.texture);
			Set_Filter(1, D3DTEXF_LINEAR, D3DTEXF_LINEAR);
			Set_Projected_Layer_Transform(1, road.clouds);
		}
		else
		{
			Renderer::Set_Texture(1, road.light_map.texture);
			Set_Filter(1, D3DTEXF_POINT, D3DTEXF_LINEAR);
			Set_Projected_Layer_Transform(1, road.light_map);
		}
	}
	else
	{
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_COLOROP, D3DTOP_DISABLE);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ALPHAOP, D3DTOP_DISABLE);
	}
}

void Reset_Texture_Coordinates(unsigned stage)
{
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXCOORDINDEX, D3DTSS_TCI_PASSTHRU | stage);
}

} // namespace

void Renderer::Begin_Road(const RenderRoadDesc & road)
{
	RoadWithPixelShader = road.use_clouds && road.use_light_map;
	if (RoadWithPixelShader)
	{
		if (!Create_Road_Shader())
			return;
		Begin_Road_Pixel_Shader(road);
	}
	else
	{
		Begin_Road_Stages(road);
	}
}

// RoadShaderPixelShader::reset / RoadShader2Stage::reset.
void Renderer::End_Road()
{
	if (RoadWithPixelShader)
	{
		Renderer::Set_Pixel_Shader(0);
		for (unsigned stage = 0; stage < 4; ++stage)
			Reset_Texture_Coordinates(stage);
		Renderer::Invalidate_Cached_Render_States();
	}
	else
	{
		ShaderClass::Invalidate();
		Reset_Texture_Coordinates(0);
		Reset_Texture_Coordinates(1);
	}
}

// ----------------------------------------------------------------------------
//
// Scorch marks: W3DScorch set W3D's alpha shader and the scorch texture, whose Apply
// (ScorchTextureClass) set up stage 0 after the shader (measured: applied once for
// every draw).
//
// ----------------------------------------------------------------------------

void Renderer::Begin_Scorches(const RenderScorchDesc & scorches)
{
	Renderer::Set_Shader(ShaderClass::_PresetAlphaShader);
	Renderer::Set_Texture(0, scorches.texture);
	Renderer::Apply_Render_State_Changes();

	Set_Terrain_Texture_Filter(0, scorches.filter);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSU, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSV, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_COLORARG1, D3DTA_TEXTURE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_COLORARG2, D3DTA_DIFFUSE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_COLOROP, D3DTOP_MODULATE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ALPHAOP, D3DTOP_SELECTARG1);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 0);
	Set_Road_Blending();
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_COLOROP, D3DTOP_DISABLE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ALPHAOP, D3DTOP_DISABLE);
}

// ----------------------------------------------------------------------------
//
// After the terrain: what CloudMapTerrainTextureClass::restore set.
//
// ----------------------------------------------------------------------------

void Renderer::Reset_Terrain_Stages(bool all_stages)
{
	for (unsigned stage = 0; stage < 2; ++stage)
	{
		DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG1, D3DTA_TEXTURE);
		DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG2, D3DTA_DIFFUSE);
		DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLOROP, D3DTOP_MODULATE);
		DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAOP, D3DTOP_DISABLE);

		Set_Wrap(stage);
		DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXCOORDINDEX, 0);
		DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE);
	}
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHABLENDENABLE, false);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_SRCALPHA);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_DESTBLEND, D3DBLEND_INVSRCALPHA);

	if (all_stages)
	{
		for (unsigned stage = 0; stage < 8; ++stage)
		{
			DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLOROP, D3DTOP_DISABLE);
			DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_TEXCOORDINDEX, stage);
			DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG1, D3DTA_TEXTURE);
			DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_COLORARG2, D3DTA_DIFFUSE);
			DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAOP, D3DTOP_DISABLE);
			DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAARG1, D3DTA_TEXTURE);
			DX8Wrapper::Set_DX8_Texture_Stage_State(stage, D3DTSS_ALPHAARG2, D3DTA_DIFFUSE);

			DX8Wrapper::Set_DX8_Texture(stage, nullptr);
		}
	}
}

// ----------------------------------------------------------------------------
//
// Screen filters: what the filters of W3DShaderManager did in postRender (set, the quad,
// reset), and the alpha fill of startRenderToTexture (drawViewport).
//
// ----------------------------------------------------------------------------

namespace
{

// monochrome.nvp (ps.1.1): t0 the screen copy, c0 the grey weights, c1 the tint, c2 the fade.
static const DWORD monochromeShader[] =
{
	D3DPS_VERSION(1, 1),
	0x00000042, 0xb00f0000,                                     // tex t0
	0x00000008, 0x800f0001, 0xb0e40000, 0xa0e40000,             // dp3 r1, t0, c0 ; black & white conversion
	0x00000005, 0x800f0001, 0x80e40001, 0xa0e40001,             // mul r1, r1, c1 ; modulate by filter color
	0x00000012, 0x800f0000, 0xa0e40002, 0x80e40001, 0xb0e40000, // lrp r0, c2, r1, t0 ; fade
	D3DPS_END(),
};

bool MonochromeShaderCreated = false;
RenderPixelShader MonochromeShader = 0;

bool Create_Monochrome_Shader()
{
	if (!MonochromeShaderCreated)
	{
		MonochromeShader = Renderer::Create_Pixel_Shader("Monochrome", monochromeShader);
		MonochromeShaderCreated = true;
		WWASSERT(MonochromeShader != 0);
	}
	return MonochromeShader != 0;
}

void Release_Monochrome_Shader()
{
	Renderer::Release_Pixel_Shader(MonochromeShader);
	MonochromeShader = 0;
	MonochromeShaderCreated = false;
}

// The quad as the game built it: pretransformed, half a pixel up and left so that the
// pixel centres take the texels, a triangle strip from the bottom right corner.
struct ScreenVertex
{
	float x, y, z, rhw;
	DWORD colour;
	float u, v;
};

struct ScreenVertex2
{
	float x, y, z, rhw;
	DWORD colour;
	float u, v;
	float u1, v1;
};

template <class Vertex>
void Set_Screen_Positions(Vertex v[4], const RenderScreenQuad & quad)
{
	const int x = quad.x;
	const int y = quad.y;
	const int width = quad.width;
	const int height = quad.height;
	v[0].x = x+width-0.5f;  v[0].y = y+height-0.5f;  // bottom right
	v[1].x = x+width-0.5f;  v[1].y = y-0.5f;         // top right
	v[2].x = x-0.5f;        v[2].y = y+height-0.5f;  // bottom left
	v[3].x = x-0.5f;        v[3].y = y-0.5f;         // top left
	for (int i = 0; i < 4; ++i)
	{
		v[i].z = 0.0f;
		v[i].rhw = 1.0f;
		v[i].colour = quad.colour;
	}
}

// uv: left, top, right, bottom
template <class Vertex>
void Set_Screen_UV(Vertex v[4], const float uv[4])
{
	v[0].u = uv[2];  v[0].v = uv[3];
	v[1].u = uv[2];  v[1].v = uv[1];
	v[2].u = uv[0];  v[2].v = uv[3];
	v[3].u = uv[0];  v[3].v = uv[1];
}

void Draw_Screen_Quad(const RenderScreenQuad & quad, const float uv[4])
{
	ScreenVertex v[4];
	Set_Screen_Positions(v, quad);
	Set_Screen_UV(v, uv);
	Renderer::Draw_User_Primitives(RenderPrimitive_TriangleStrip, 2,
		RenderVertex_XYZRHW | RenderVertex_Diffuse | RenderVertex_UV1, v, sizeof(ScreenVertex));
}

// The start of each filter's set: the prelit material, the shader, no textures, applied;
// then depth off.
void Set_Screen_Filter_States(const ShaderClass & shader, bool clear_stage_1)
{
	Set_Prelit_Material();
	Renderer::Set_Shader(shader);
	Renderer::Set_Texture(0, nullptr);
	if (clear_stage_1)
		Renderer::Set_Texture(1, nullptr);
	Renderer::Apply_Render_State_Changes();
}

void Set_Screen_Filter_Depth()
{
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZFUNC, D3DCMP_ALWAYS);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZWRITEENABLE, FALSE);
}

} // namespace

// ScreenBWFilter
void Renderer::Draw_Monochrome(const RenderMonochromeDesc & filter)
{
	if (!Create_Monochrome_Shader())
		return;

	Set_Screen_Filter_States(ShaderClass::_PresetOpaqueShader, false);
	Set_Screen_Filter_Depth();
	Renderer::Apply_Render_State_Changes();

	const float weights[4] = { 0.3f, 0.59f, 0.11f, 1.0f };
	const float tint[4] = { filter.tint[0], filter.tint[1], filter.tint[2], 1.0f };
	const float fade[4] = { filter.fade, filter.fade, filter.fade, 1.0f };
	Renderer::Set_Pixel_Shader(MonochromeShader);
	Renderer::Set_Pixel_Shader_Constant(0, weights, 1);
	Renderer::Set_Pixel_Shader_Constant(1, tint, 1);
	Renderer::Set_Pixel_Shader_Constant(2, fade, 1);

	Renderer::Bind_Texture(0, filter.copy);
	Draw_Screen_Quad(filter.quad, filter.quad.uv);

	Renderer::Bind_Texture(0, nullptr);
	Renderer::Set_Pixel_Shader(0);
	Renderer::Invalidate_Cached_Render_States();
}

// ScreenCrossFadeFilter
void Renderer::Draw_Cross_Fade(const RenderCrossFadeDesc & filter)
{
	Set_Screen_Filter_States(ShaderClass::_PresetAlphaShader, true);

	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSU, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSV, D3DTADDRESS_CLAMP);
	if (filter.mask != nullptr)
	{
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_COLORARG1, D3DTA_TEXTURE);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_COLORARG2, D3DTA_CURRENT);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_COLOROP, D3DTOP_MODULATE);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ALPHAARG1, D3DTA_TEXTURE);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ALPHAARG2, D3DTA_CURRENT);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ALPHAOP, D3DTOP_MODULATE);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_TEXCOORDINDEX, 1);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ADDRESSU, D3DTADDRESS_CLAMP);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ADDRESSV, D3DTADDRESS_CLAMP);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_MIPFILTER, D3DTEXF_NONE);
	}
	Set_Screen_Filter_Depth();

	Renderer::Bind_Texture(0, filter.copy);
	if (filter.mask != nullptr)
		Renderer::Bind_Texture(1, filter.mask);

	ScreenVertex2 v[4];
	Set_Screen_Positions(v, filter.quad);
	Set_Screen_UV(v, filter.quad.uv);
	v[0].u1 = filter.mask_uv[2];  v[0].v1 = filter.mask_uv[3];
	v[1].u1 = filter.mask_uv[2];  v[1].v1 = filter.mask_uv[1];
	v[2].u1 = filter.mask_uv[0];  v[2].v1 = filter.mask_uv[3];
	v[3].u1 = filter.mask_uv[0];  v[3].v1 = filter.mask_uv[1];
	Renderer::Draw_User_Primitives(RenderPrimitive_TriangleStrip, 2,
		RenderVertex_XYZRHW | RenderVertex_Diffuse | RenderVertex_UV2, v, sizeof(ScreenVertex2));

	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_COLOROP, D3DTOP_DISABLE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ALPHAOP, D3DTOP_DISABLE);
	Renderer::Bind_Texture(0, nullptr);
	Renderer::Invalidate_Cached_Render_States();
}

// ScreenMotionBlurFilter
void Renderer::Draw_Motion_Blur(const RenderMotionBlurDesc & filter)
{
	WWASSERT(filter.layer_count <= RenderMotionBlur_MaxLayers);

	if (!filter.no_setup)
	{
		Set_Screen_Filter_States(ShaderClass::_PresetOpaqueShader, true);
		Set_Screen_Filter_Depth();
		Renderer::Apply_Render_State_Changes();
	}

	Renderer::Bind_Texture(0, filter.copy);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_SRCALPHA);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_DESTBLEND, filter.additive ? D3DBLEND_ONE : D3DBLEND_INVSRCALPHA);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHABLENDENABLE, false);
	Renderer::Apply_Render_State_Changes();

	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ALPHAARG1, D3DTA_CURRENT);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ALPHAARG2, D3DTA_TEXTURE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ALPHAOP, D3DTOP_SELECTARG1);
	Draw_Screen_Quad(filter.quad, filter.quad.uv);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHABLENDENABLE, true);
	Renderer::Apply_Render_State_Changes();

	RenderScreenQuad layer = filter.quad;
	layer.colour = filter.layer_colour;
	for (unsigned i = 0; i < filter.layer_count; ++i)
		Draw_Screen_Quad(layer, filter.layer_uv[i]);

	Renderer::Bind_Texture(0, nullptr);
	Renderer::Invalidate_Cached_Render_States();
}

// W3DShaderManager::startRenderToTexture with soft water edges.
void Renderer::Fill_Screen_Alpha(const RenderScreenQuad & quad)
{
	DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE, D3DCOLORWRITEENABLE_ALPHA);
	ShaderClass shader = ShaderClass::_PresetOpaqueSolidShader;
	shader.Set_Depth_Compare(ShaderClass::PASS_ALWAYS);
	shader.Set_Depth_Mask(ShaderClass::DEPTH_WRITE_DISABLE);
	Renderer::Set_Shader(shader);
	Set_Prelit_Material();

	Draw_Screen_Quad(quad, quad.uv);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE,
		D3DCOLORWRITEENABLE_RED | D3DCOLORWRITEENABLE_GREEN | D3DCOLORWRITEENABLE_BLUE);
}

// BaseHeightMapRenderObjClass::renderShoreLines/renderShoreLinesSorted.
void Renderer::Begin_Water_Edge_Alpha()
{
	DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE, D3DCOLORWRITEENABLE_ALPHA);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 0);
}

void Renderer::End_Water_Edge_Alpha()
{
	Write_Colour_Without_Alpha();
}

// HeightMapRenderObjClass and FlatHeightMapRenderObjClass before the terrain passes, with a
// back buffer that has alpha.
void Renderer::Write_Colour_Without_Alpha()
{
	DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE,
		D3DCOLORWRITEENABLE_BLUE | D3DCOLORWRITEENABLE_GREEN | D3DCOLORWRITEENABLE_RED);
}

// W3DStatusCircle::Render: the script fade, the blending set as the game did around the
// draws of its quad.
void Renderer::Draw_Screen_Fade(RenderScreenFade fade, unsigned int start_index,
	unsigned int polygon_count, unsigned int min_vertex_index, unsigned int vertex_count)
{
	switch (fade) {
		default:
		case RenderScreenFade_Add:
			Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
			break;
		case RenderScreenFade_Subtract:
			DX8Wrapper::Set_DX8_Render_State(D3DRS_BLENDOP, D3DBLENDOP_REVSUBTRACT);
			Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
			DX8Wrapper::Set_DX8_Render_State(D3DRS_BLENDOP, D3DBLENDOP_ADD);
			break;
		case RenderScreenFade_Saturate:
			DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_DESTCOLOR);
			DX8Wrapper::Set_DX8_Render_State(D3DRS_DESTBLEND, D3DBLEND_SRCCOLOR);
			Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
			Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
			break;
		case RenderScreenFade_Multiply:
			DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_ZERO);
			DX8Wrapper::Set_DX8_Render_State(D3DRS_DESTBLEND, D3DBLEND_SRCCOLOR);
			Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
			break;
	}
}

// W3DSnowManager::render: the point sprite states as the game set them, ended by turning
// sprites and scaling off again (size, limits and factors stay).
void Renderer::Begin_Point_Sprites(const RenderPointSpriteDesc & sprites)
{
	DX8Wrapper::Set_DX8_Render_State(D3DRS_POINTSPRITEENABLE, TRUE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_POINTSCALEENABLE, TRUE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_POINTSIZE, F2DW(sprites.size));
	DX8Wrapper::Set_DX8_Render_State(D3DRS_POINTSIZE_MIN, F2DW(sprites.min_size));
	DX8Wrapper::Set_DX8_Render_State(D3DRS_POINTSIZE_MAX, F2DW(sprites.max_size));
	DX8Wrapper::Set_DX8_Render_State(D3DRS_POINTSCALE_A, F2DW(0.00f));
	DX8Wrapper::Set_DX8_Render_State(D3DRS_POINTSCALE_B, F2DW(0.00f));
	DX8Wrapper::Set_DX8_Render_State(D3DRS_POINTSCALE_C, F2DW(1.00f));
}

void Renderer::End_Point_Sprites()
{
	DX8Wrapper::Set_DX8_Render_State(D3DRS_POINTSPRITEENABLE, FALSE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_POINTSCALEENABLE, FALSE);
}

// Render2DClass::Render with Enable_Grayscale: the states in the game's order.
void Renderer::Draw_Grayscale_2D(unsigned int start_index, unsigned int polygon_count,
    unsigned int min_vertex_index, unsigned int vertex_count)
{
	Renderer::Set_Shader(ShaderClass::_PresetOpaqueShader);
	Renderer::Apply_Render_State_Changes();	//force update of all regular W3D states.
	if (DX8Wrapper::Get_Current_Caps()->Support_Dot3())
	{
		//Override W3D states with customizations for grayscale
		DX8Wrapper::Set_DX8_Render_State(D3DRS_TEXTUREFACTOR, 0x80A5CA8E);
		DX8Wrapper::Set_DX8_Texture_Stage_State( 0, D3DTSS_COLORARG0, D3DTA_TFACTOR | D3DTA_ALPHAREPLICATE);
		DX8Wrapper::Set_DX8_Texture_Stage_State( 0, D3DTSS_COLORARG1, D3DTA_TEXTURE);
		DX8Wrapper::Set_DX8_Texture_Stage_State( 0, D3DTSS_COLORARG2, D3DTA_TFACTOR | D3DTA_ALPHAREPLICATE);
		DX8Wrapper::Set_DX8_Texture_Stage_State( 0, D3DTSS_COLOROP, D3DTOP_MULTIPLYADD);

		DX8Wrapper::Set_DX8_Texture_Stage_State( 1, D3DTSS_COLORARG1, D3DTA_CURRENT);
		DX8Wrapper::Set_DX8_Texture_Stage_State( 1, D3DTSS_COLORARG2, D3DTA_TFACTOR);
		DX8Wrapper::Set_DX8_Texture_Stage_State( 1, D3DTSS_COLOROP, D3DTOP_DOTPRODUCT3);
	}
	else
	{
		//doesn't have DOT3 blend mode so fake it another way.
		DX8Wrapper::Set_DX8_Render_State(D3DRS_TEXTUREFACTOR, 0x60606060);
		DX8Wrapper::Set_DX8_Texture_Stage_State( 0, D3DTSS_COLORARG1, D3DTA_TEXTURE);
		DX8Wrapper::Set_DX8_Texture_Stage_State( 0, D3DTSS_COLORARG2, D3DTA_TFACTOR);
		DX8Wrapper::Set_DX8_Texture_Stage_State( 0, D3DTSS_COLOROP, D3DTOP_MODULATE);
		DX8Wrapper::Set_DX8_Texture_Stage_State( 1, D3DTSS_COLOROP, D3DTOP_DISABLE);
	}
	Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
	ShaderClass::Invalidate();	//force both stages to be reset.
}

// W3DSmudgeManager::render: the states in the game's order. The stage states set before
// Apply_Render_State_Changes are overwritten there by the copy's own filter and address
// settings whenever the copy is newly set on stage 0 (see rendereffect.h).
void Renderer::Begin_Smudges(TextureClass * copy)
{
	Renderer::Set_Shader(ShaderClass::_PresetAlphaShader);

	Renderer::Set_Texture(0, copy);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSU, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSV, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSW, D3DTADDRESS_CLAMP);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MIPFILTER, D3DTEXF_NONE);
	VertexMaterialClass *vmat = VertexMaterialClass::Get_Preset(VertexMaterialClass::PRELIT_DIFFUSE);
	Renderer::Set_Material(vmat);
	REF_PTR_RELEASE(vmat);
	Renderer::Apply_Render_State_Changes();

	// The copy's alpha is undefined: alpha from the vertices only.
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ALPHAOP, D3DTOP_SELECTARG2);
}

void Renderer::End_Smudges()
{
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_COLOROP, D3DTOP_MODULATE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ALPHAOP, D3DTOP_MODULATE);
}

// W3DTerrainParticles::updateSettings / restoreSettings: the states in the game's order.
// Applied first, so the texture's own address settings (set when it is newly set on
// stage 0) do not overwrite the border.
void Renderer::Begin_Terrain_Particles()
{
	Renderer::Apply_Render_State_Changes();
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSU, D3DTADDRESS_BORDER);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSV, D3DTADDRESS_BORDER);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_BORDERCOLOR, 0x00000000);
}

void Renderer::End_Terrain_Particles(TextureClass * texture)
{
	DX8Wrapper::Apply_Texture_Filter(0, texture->Get_Filter());
}

// Trees.vso as the game shipped it (ShadersZH.big; source GeneralsMD/.../Shaders/Trees.nvv,
// assemble-shaders.py checks that they stay the same). Constants: c4-c7 world-view-
// projection (one row per register), c8 no sway, c9.. the sway types, c32/c33 shroud
// offset and scale.
static const DWORD treesShader[] =
{
	0xfffe0101, 0x00000001, 0x800f0002, 0x90ef0001, 0x00000002, 0x800f0002,
	0x90e40000, 0x81e40002, 0x00000001, 0xb0010000, 0x90e40001, 0x00000001,
	0x800f0000, 0xa0e42008, 0x00000004, 0x800f0001, 0x80ea0002, 0x80e40000,
	0x90e40000, 0x00000014, 0xc00f0000, 0x80e40001, 0xa0e40004, 0x00000001,
	0x800f0002, 0x90d50001, 0x00000005, 0xd00f0000, 0x90e40002, 0x80e40002,
	0x00000001, 0xe00f0000, 0x90e40007, 0x00000002, 0x800f0001, 0x90e40000,
	0xa0e40020, 0x00000005, 0xe00f0001, 0x80e40001, 0xa0e40021, 0x0000ffff,
};

// RenderVertex_XYZNDUV1
static const DWORD treesDeclaration[] =
{
	D3DVSD_STREAM(0),
	D3DVSD_REG(0, D3DVSDT_FLOAT3),   // position
	D3DVSD_REG(1, D3DVSDT_FLOAT3),   // normal: sway type, colour scale, base height
	D3DVSD_REG(2, D3DVSDT_D3DCOLOR), // diffuse
	D3DVSD_REG(7, D3DVSDT_FLOAT2),   // uv
	D3DVSD_END()
};

RenderVertexShader Renderer::Create_Tree_Shader()
{
	return Renderer::Create_Vertex_Shader("Trees", treesDeclaration, treesShader, 0);
}

// W3DTreeBuffer::drawTrees: the states and constants as the game set them.
void Renderer::Begin_Trees(RenderVertexShader tree_shader, const RenderTreeDesc & trees)
{
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 0);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_TEXCOORDINDEX, 1);
	Renderer::Apply_Render_State_Changes();
	if (trees.has_shroud)
		Renderer::Set_Shroud_Colour_Layer(1, trees.shroud);
	Renderer::Apply_Render_State_Changes();

	if (tree_shader) {
		// c4 - c7: composite world-view-projection matrix, one row per register (the shader
		// takes four dot products). The products are grouped as the original did them with
		// D3DX (view * projection first), so the bits are the same.
		Matrix4x4 matWorld, matView, matProj;
		Renderer::Get_Transform(RenderTransform_World, matWorld);
		Renderer::Get_Transform(RenderTransform_View, matView);
		Renderer::Get_Transform(RenderTransform_Projection, matProj);
		const Matrix4x4 viewProj = matProj * matView;
		const Matrix4x4 mat = viewProj * matWorld;
		Renderer::Set_Vertex_Shader_Constant(4, (const float *)&mat, 4);
		Vector4 noSway(0,0,0,0);
		Renderer::Set_Vertex_Shader_Constant(8, (const float *)&noSway, 1);

		// c9 - c9+RenderTrees_MaxSwayTypes - the sway amount.
		for (int i=0; i<RenderTrees_MaxSwayTypes; i++) {
			Vector4 sway4(trees.sway[i][0], trees.sway[i][1], trees.sway[i][2], 0);
			Renderer::Set_Vertex_Shader_Constant(9+i, (const float *)&sway4, 1);
		}

		if (trees.has_shroud) {
			Vector4 offset(trees.shroud_offset[0], trees.shroud_offset[1], 0, 0);
			Renderer::Set_Vertex_Shader_Constant(32, (const float *)&offset, 1);
			offset.Set(trees.shroud_scale[0], trees.shroud_scale[1], 1, 1);
			Renderer::Set_Vertex_Shader_Constant(33, (const float *)&offset, 1);
		} else {
			Vector4 offset(0,0,0,0);
			Renderer::Set_Vertex_Shader_Constant(32, (const float *)&offset, 1);
			Renderer::Set_Vertex_Shader_Constant(33, (const float *)&offset, 1);
		}

		Renderer::Set_Vertex_Shader(tree_shader);
	} else {
		Renderer::Set_Vertex_Shader(0);	// fixed pipeline; each buffer below brings its format
	}
}

void Renderer::Draw_Trees(RenderVertexShader tree_shader, unsigned int polygon_count, unsigned int vertex_count)
{
	Renderer::Apply_Render_State_Changes();
	if (tree_shader) {
		Renderer::Set_Vertex_Shader(tree_shader);
		DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 0);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_TEXCOORDINDEX, 1);
		DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE);
	}
	Renderer::Draw_Triangles(0, polygon_count, 0, vertex_count);
}

void Renderer::End_Trees()
{
	Renderer::Set_Vertex_Shader(0);	// back to the fixed pipeline with the tree buffer's format
	DX8Wrapper::Set_Pixel_Shader(0);
	Renderer::Invalidate_Cached_Render_States();	// the trees changed W3D states
}

// RTS3DScene::Render: the mask pass of the cross-fade filter and the wireframe view.
void Renderer::Begin_Scene_Pass(const RenderScenePassDesc & pass)
{
	if (pass.alpha_only)
	{
		DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE, D3DCOLORWRITEENABLE_ALPHA);
		DX8Wrapper::Set_DX8_Render_State(D3DRS_ZBIAS, 0);
	}
	if (pass.wireframe)
		DX8Wrapper::Set_DX8_Render_State(D3DRS_FILLMODE, D3DFILL_WIREFRAME);
}

void Renderer::End_Scene_Pass(const RenderScenePassDesc & pass)
{
	if (pass.alpha_only)
		DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE,
			D3DCOLORWRITEENABLE_BLUE | D3DCOLORWRITEENABLE_GREEN | D3DCOLORWRITEENABLE_RED);
	if (pass.wireframe)
		DX8Wrapper::Set_DX8_Render_State(D3DRS_FILLMODE, D3DFILL_SOLID);
}

// HeightMapRenderObjClass::Render, wireframe pass (textures off, coloring on). The
// coloring colour is the texture factor: with coloring on, Apply_Shader already selects
// it on stage 0; the game set the argument here once more, so this does too.
void Renderer::Begin_Wireframe_Terrain()
{
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_COLORARG2, D3DTA_TFACTOR);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_TEXTUREFACTOR, 0xff808080);
}

void Renderer::End_Wireframe_Terrain()
{
	DX8Wrapper::Set_DX8_Render_State(D3DRS_TEXTUREFACTOR, 0xff008000);
}

// Direct3D 8 counts compare functions and stencil operations from 1, in the order of
// RenderCompare and RenderStencilOp.
static D3DCMPFUNC To_D3D_Compare(RenderCompare compare)
{
	return (D3DCMPFUNC)(D3DCMP_NEVER + compare);
}

static D3DSTENCILOP To_D3D_Stencil_Op(RenderStencilOp op)
{
	return (D3DSTENCILOP)(D3DSTENCILOP_KEEP + op);
}

void Renderer::Set_Stencil(const RenderStencilDesc & stencil)
{
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILENABLE, TRUE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILFUNC, To_D3D_Compare(stencil.compare));
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILREF, stencil.ref);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILMASK, stencil.read_mask);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILWRITEMASK, stencil.write_mask);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILFAIL, To_D3D_Stencil_Op(stencil.fail));
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILZFAIL, To_D3D_Stencil_Op(stencil.depth_fail));
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILPASS, To_D3D_Stencil_Op(stencil.pass));
}

void Renderer::Disable_Stencil()
{
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILENABLE, FALSE);
}

// renderStenciledPlayerColor in W3DScene.cpp, as the game drew it.
void Renderer::Draw_Occluded_Colour(const RenderOccludedColourDesc & fill)
{
	struct _TRANSLITVERTEX {
		Vector4 p;
		DWORD color;   // diffuse color
	} v[4];

	const int xpos = fill.view_x;
	const int ypos = fill.view_y;
	const int width = fill.view_width;
	const int height = fill.view_height;

	// The top corners are at 0, not at ypos (the game's quad).
	v[0].p.Set(xpos+width, ypos+height, 0.0f, 1.0f );
	v[1].p.Set(xpos+width, 0, 0.0f, 1.0f );
	v[2].p.Set(xpos, ypos+height, 0.0f, 1.0f );
	v[3].p.Set(xpos,  0, 0.0f, 1.0f );
	v[0].color = fill.colour;
	v[1].color = fill.colour;
	v[2].color = fill.colour;
	v[3].color = fill.colour;

	if (Renderer::Get_Device_State() == RenderDevice_None)
		return;	//need device to render anything.

	// Set stencil states
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILENABLE, TRUE );
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZENABLE, TRUE );
	DWORD	oldColorWriteEnable=0;
	if (fill.clear)
	{
		//we want to clear the stencil buffer to some known value wherever a player index is stored
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILREF,      0x80808080 );
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILMASK,     fill.clear_read_mask );	//isolate bits containing occluder|playerIndex
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILWRITEMASK,0xffffffff );
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILFUNC,  D3DCMP_LESS );	//only draw to pixels that match the reference value
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILZFAIL, D3DSTENCILOP_REPLACE );
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILPASS,  D3DSTENCILOP_REPLACE );	//pixels which had occluded player colors, get MSB set.
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILFAIL,  D3DSTENCILOP_ZERO );	//pixels which had no occluded player colors are cleared.
		DX8Wrapper::Set_DX8_Render_State(D3DRS_ZFUNC, D3DCMP_NEVER  );	//fail all access to the frame buffer to improve memory bandwidth

		//disable writes to color buffer
		oldColorWriteEnable = DX8Wrapper::Get_Current_DX8_Render_State(D3DRS_COLORWRITEENABLE);
		DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE,0);
	}
	else
	{
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILREF,      fill.stencil_ref );
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILMASK,     0xffffffff );
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILWRITEMASK,0xffffffff );
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILFUNC,  D3DCMP_EQUAL );
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILZFAIL, D3DSTENCILOP_KEEP );
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILPASS,  D3DSTENCILOP_KEEP );
		DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILFAIL,  D3DSTENCILOP_KEEP );

		//Make occluded pixels transparent
		DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHABLENDENABLE, TRUE);
		DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_SRCALPHA );
		DX8Wrapper::Set_DX8_Render_State(D3DRS_DESTBLEND, D3DBLEND_INVSRCALPHA );
	}

	if (DX8Wrapper::_Is_Triangle_Draw_Enabled())
		//draw polygons like this is very inefficient but for only 2 triangles, it's
		//not worth bothering with index/vertex buffers.
		Renderer::Draw_User_Primitives(RenderPrimitive_TriangleStrip, 2, RenderVertex_XYZRHW | RenderVertex_Diffuse, v, sizeof(_TRANSLITVERTEX));

	// turn off the stencil buffer
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILENABLE, FALSE );
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHABLENDENABLE, FALSE);	//restore shader state
	DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_ONE );
	DX8Wrapper::Set_DX8_Render_State(D3DRS_DESTBLEND, D3DBLEND_ZERO );
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZFUNC, D3DCMP_ALWAYS);

	if (fill.clear)
		DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE,oldColorWriteEnable);
}

// W3DVolumetricShadowManager::renderShadows, as the game drew the volumes.
static DWORD ShadowVolumeOldColourWrite = 0;
static bool ShadowVolumesActive = false;

void Renderer::Begin_Shadow_Volumes(const RenderShadowVolumeDesc & volumes)
{
	WWASSERT(!ShadowVolumesActive);
	ShadowVolumesActive = true;

	// turn off z writing
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZFUNC, D3DCMP_LESSEQUAL);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZENABLE, TRUE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZWRITEENABLE, FALSE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHATESTENABLE, FALSE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_FOGENABLE, FALSE);

	// setup the TMU to default
	DX8Wrapper::Set_DX8_Render_State(D3DRS_SHADEMODE, D3DSHADE_FLAT);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_LIGHTING, FALSE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_COLORARG1, D3DTA_TEXTURE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_COLORARG2, D3DTA_DIFFUSE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_COLOROP, D3DTOP_SELECTARG2);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ALPHAOP, D3DTOP_DISABLE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_TEXCOORDINDEX, 0);

	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_COLOROP, D3DTOP_DISABLE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_ALPHAOP, D3DTOP_DISABLE);
	DX8Wrapper::Set_DX8_Texture_Stage_State(1, D3DTSS_TEXCOORDINDEX, 1);
	DX8Wrapper::Set_DX8_Texture(0, nullptr);
	DX8Wrapper::Set_DX8_Texture(1, nullptr);

	//disable writes to color buffer
	ShadowVolumeOldColourWrite = DX8Wrapper::Get_Current_DX8_Render_State(D3DRS_COLORWRITEENABLE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE, 0);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILENABLE, TRUE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILFUNC, To_D3D_Compare(volumes.compare));
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILREF, volumes.ref);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILMASK, volumes.read_mask);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILWRITEMASK, 0xffffffff);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILZFAIL, D3DSTENCILOP_KEEP);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILFAIL, D3DSTENCILOP_KEEP);
	// The front faces count up with wrapping (INCR, not INCRSAT), as the game had it.
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILPASS, D3DSTENCILOP_INCR);

	DX8Wrapper::Set_DX8_Render_State(D3DRS_CULLMODE, D3DCULL_CW);
}

void Renderer::Set_Shadow_Volume_Back_Faces()
{
	WWASSERT(ShadowVolumesActive);
	// change the stencil op to decrement
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILPASS, D3DSTENCILOP_DECRSAT);
	// invert normals of shadow volumes so we can decrement in the stencil buffer
	DX8Wrapper::Set_DX8_Render_State(D3DRS_CULLMODE, D3DCULL_CCW);
}

void Renderer::End_Shadow_Volumes()
{
	WWASSERT(ShadowVolumesActive);
	ShadowVolumesActive = false;
	DX8Wrapper::Set_DX8_Render_State(D3DRS_CULLMODE, D3DCULL_CW);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE, ShadowVolumeOldColourWrite);
}

// W3DVolumetricShadowManager::renderStencilShadows, as the game drew it.
void Renderer::Draw_Shadow_Fill(const RenderShadowFillDesc & fill)
{
	if (!Renderer::Has_Device())
		return;	//need device to render anything.

	struct _TRANSLITVERTEX {
		Vector4 p;
		DWORD color;   // diffuse color
	} v[4];

	const int xpos = fill.view_x;
	const int ypos = fill.view_y;
	const int width = fill.view_width;
	const int height = fill.view_height;

	// The top corners are at 0, not at ypos (the game's quad).
	v[0].p.Set(xpos+width, ypos+height, 0.0f, 1.0f );
	v[1].p.Set(xpos+width, 0, 0.0f, 1.0f );
	v[2].p.Set(xpos, ypos+height, 0.0f, 1.0f );
	v[3].p.Set(xpos,  0, 0.0f, 1.0f );
	v[0].color = fill.colour;
	v[1].color = fill.colour;
	v[2].color = fill.colour;
	v[3].color = fill.colour;

	// Multiply the shadow colour into the frame buffer
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHABLENDENABLE, TRUE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_DESTCOLOR);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_DESTBLEND, D3DBLEND_ZERO);

	// Set stencil states
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZENABLE, TRUE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ZFUNC, D3DCMP_ALWAYS);

	// Only write where stencil val >= 1 (count indicates # of shadows that
	// overlap that pixel)
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILENABLE, TRUE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILFUNC, D3DCMP_LESSEQUAL);	//reference value is less or equal to stencil
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILPASS, D3DSTENCILOP_KEEP);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILMASK, fill.count_read_mask);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILREF, 0x1);

	DX8Wrapper::Set_DX8_Render_State(D3DRS_SHADEMODE, D3DSHADE_FLAT);

	if (DX8Wrapper::_Is_Triangle_Draw_Enabled())
		//draw polygons like this is very inefficient but for only 2 triangles, it's
		//not worth bothering with index/vertex buffers.
		Renderer::Draw_User_Primitives(RenderPrimitive_TriangleStrip, 2, RenderVertex_XYZRHW | RenderVertex_Diffuse, v, sizeof(_TRANSLITVERTEX));

	DX8Wrapper::Set_DX8_Render_State(D3DRS_SHADEMODE, D3DSHADE_GOURAUD);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHABLENDENABLE, FALSE);
	// turn off the stencil buffer
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILENABLE, FALSE);
}

// W3DProjectedShadowManager::renderProjectedTerrainShadow (rendereffect.h). Repaired, not
// as the game drew it: the game wrote the colour of a missing diffuse colour (white on
// NVIDIA, other cards differ) and took the alpha test compare and reference from whatever
// was drawn before.
static bool ProjectedShadowActive = false;
static unsigned ProjectedShadowOldColourWrite = 0;

void Renderer::Begin_Projected_Shadow()
{
	WWASSERT(!ProjectedShadowActive);
	ProjectedShadowActive = true;
	ProjectedShadowOldColourWrite = DX8Wrapper::Get_Current_DX8_Render_State(D3DRS_COLORWRITEENABLE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE, 0);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHATESTENABLE, TRUE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHAREF, 0x60);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHAFUNC, D3DCMP_GREATEREQUAL);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILENABLE, TRUE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILFUNC, D3DCMP_ALWAYS);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILREF, 0x1);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILMASK, 0xffffffff);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILWRITEMASK, 0xffffffff);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILZFAIL, D3DSTENCILOP_KEEP);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILFAIL, D3DSTENCILOP_KEEP);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILPASS, D3DSTENCILOP_INCR);
}

void Renderer::End_Projected_Shadow()
{
	WWASSERT(ProjectedShadowActive);
	ProjectedShadowActive = false;
	DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHATESTENABLE, FALSE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_STENCILENABLE, FALSE);
	DX8Wrapper::Set_DX8_Render_State(D3DRS_COLORWRITEENABLE, ProjectedShadowOldColourWrite);
}

// W3DProfilerFrameCapture::Capture (the profiler's frame images): the calls in the
// game's order. The pixel shader swaps red and blue (B, G, R, A -> R, G, B, A).
static RenderPixelShader ProfilerSwizzleShader = 0;

bool Renderer::Copy_Back_Buffer_Scaled(SurfaceClass * dest)
{
	// create swizzle shader to convert BGRA to RGBA
	if (!ProfilerSwizzleShader)
	{
		static const unsigned long swizzleShader[] =
		{
			D3DPS_VERSION(1, 4),
			0x00000042, 0x800f0000, 0xb0e40000,                         // texld r0, t0
			0x00000001, 0x80080001, 0x80000000,                         // mov r1.a, r0.r
			0x00000001, 0x80080002, 0x80550000,                         // mov r2.a, r0.g
			0x00000001, 0x80080003, 0x80aa0000,                         // mov r3.a, r0.b
			0x00000005, 0x80070000, 0x80ff0003, 0xa0e40000,             // mul r0.rgb, r3.a, c0
			0x00000004, 0x80070000, 0x80ff0002, 0xa0e40001, 0x80e40000, // mad r0.rgb, r2.a, c1, r0
			0x00000004, 0x80070000, 0x80ff0001, 0xa0e40002, 0x80e40000, // mad r0.rgb, r1.a, c2, r0
			D3DPS_END(),
		};
		ProfilerSwizzleShader = Renderer::Create_Pixel_Shader("ProfilerSwizzle", swizzleShader);
		if (!ProfilerSwizzleShader)
			return false;
	}

	SurfaceClass::SurfaceDescription smallRenderDesc;
	dest->Get_Description(smallRenderDesc);

	// allocate render target
	TextureClass *renderTarget = DX8Wrapper::Create_Render_Target(smallRenderDesc.Width, smallRenderDesc.Width, WW3D_FORMAT_A8R8G8B8);
	if (!renderTarget)
		return false;

	// get the backbuffer
	SurfaceClass *backBuffer = DX8Wrapper::_Get_DX8_Back_Buffer();
	if (!backBuffer)
	{
		REF_PTR_RELEASE(renderTarget);
		return false;
	}

	IDirect3DSurface8 *backBufferSurface = reinterpret_cast<IDirect3DSurface8*>(backBuffer->Peek_Render_Surface());
	D3DSURFACE_DESC backBufferSurfaceDesc;
	HRESULT hr = backBufferSurface->GetDesc(&backBufferSurfaceDesc);
	if (FAILED(hr))
	{
		REF_PTR_RELEASE(backBuffer);
		REF_PTR_RELEASE(renderTarget);
		return false;
	}

	// allocate intermediate texture
	IDirect3DTexture8 *intermediateTexture = nullptr;
	hr = DX8Wrapper::_Get_D3D_Device8()->CreateTexture(
		backBufferSurfaceDesc.Width,
		backBufferSurfaceDesc.Height,
		1,
		D3DUSAGE_RENDERTARGET,
		backBufferSurfaceDesc.Format,
		D3DPOOL_DEFAULT,
		&intermediateTexture);
	if (FAILED(hr))
	{
		REF_PTR_RELEASE(backBuffer);
		REF_PTR_RELEASE(renderTarget);
		return false;
	}

	// draw backbuffer to intermediate texture
	IDirect3DSurface8 *intermediateTextureSurface;
	hr = intermediateTexture->GetSurfaceLevel(0, &intermediateTextureSurface);
	if (FAILED(hr))
	{
		REF_PTR_RELEASE(backBuffer);
		REF_PTR_RELEASE(renderTarget);
		intermediateTexture->Release();
		return false;
	}
	DX8Wrapper::_Copy_DX8_Rects(backBufferSurface, nullptr, 0, intermediateTextureSurface, nullptr);
	intermediateTextureSurface->Release();
	intermediateTextureSurface = nullptr;

	// release the backbuffer
	backBufferSurface = nullptr;
	REF_PTR_RELEASE(backBuffer);

	// set render target to a small surface
	IDirect3DSurface8 *smallRenderTargetSurface = reinterpret_cast<IDirect3DSurface8*>(renderTarget->Get_Render_Surface_Level());
	WWASSERT(smallRenderTargetSurface != nullptr);
	DX8Wrapper::Set_Render_Target(smallRenderTargetSurface, false);

	// set viewport
	IDirect3DDevice8 *device = DX8Wrapper::_Get_D3D_Device8();
	D3DVIEWPORT8 restoreViewport;
	device->GetViewport(&restoreViewport);

	D3DVIEWPORT8 viewport;
	viewport.X = 0;
	viewport.Y = 0;
	viewport.Width = smallRenderDesc.Width;
	viewport.Height = smallRenderDesc.Height;
	viewport.MinZ = 0.0f;
	viewport.MaxZ = 1.0f;
	DX8Wrapper::Set_Viewport(&viewport);

	// bind swizzle shader
	DX8Wrapper::Set_Pixel_Shader(ProfilerSwizzleShader);
	static const float kMaskR[4] = {1.0f, 0.0f, 0.0f, 0.0f};
	static const float kMaskG[4] = {0.0f, 1.0f, 0.0f, 0.0f};
	static const float kMaskB[4] = {0.0f, 0.0f, 1.0f, 0.0f};
	device->SetPixelShaderConstant(0, kMaskR, 1);
	device->SetPixelShaderConstant(1, kMaskG, 1);
	device->SetPixelShaderConstant(2, kMaskB, 1);

	// draw texture scaled-down onto a small surface
	struct QuadVertex
	{
		float x, y, z, rhw;
		float u, v;
	} vtx[4];
	const float left = -0.5f;
	const float top = -0.5f;
	const float right = (float)smallRenderDesc.Width - 0.5f;
	const float bottom = (float)smallRenderDesc.Height - 0.5f;
	vtx[0] = {right, bottom, 0.0f, 1.0f, 1.0f, 1.0f};
	vtx[1] = {right, top,    0.0f, 1.0f, 1.0f, 0.0f};
	vtx[2] = {left,  bottom, 0.0f, 1.0f, 0.0f, 1.0f};
	vtx[3] = {left,  top,    0.0f, 1.0f, 0.0f, 0.0f};
	DX8Wrapper::Set_DX8_Texture(0, intermediateTexture);
	DX8Wrapper::Set_Vertex_Shader(D3DFVF_XYZRHW | D3DFVF_TEX1);
	device->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP, 2, vtx, sizeof(QuadVertex));
	DX8Wrapper::Set_Pixel_Shader(0);
	DX8Wrapper::Set_DX8_Texture(0, nullptr);
	DX8Wrapper::Set_Viewport(&restoreViewport);
	DX8Wrapper::Set_Render_Target(static_cast<IDirect3DSurface8 *>(nullptr));

	// copy the small surface pixels from GPU to CPU
	RECT srcRect = { 0, 0, (LONG)smallRenderDesc.Width, (LONG)smallRenderDesc.Height };
	POINT dstPoint = { 0, 0 };
	DX8Wrapper::_Copy_DX8_Rects(
		smallRenderTargetSurface,
		&srcRect,
		1,
		reinterpret_cast<IDirect3DSurface8*>(dest->Peek_Render_Surface()),
		&dstPoint);
	smallRenderTargetSurface->Release();

	// cleanup
	intermediateTexture->Release();
	intermediateTexture = nullptr;
	REF_PTR_RELEASE(renderTarget);
	return true;
}

void DX8Effects_Release_Device_Resources()
{
	Renderer::Release_Pixel_Shader(ProfilerSwizzleShader);
	ProfilerSwizzleShader = 0;
	Renderer::Release_Pixel_Shader(RiverShader);
	Renderer::Release_Pixel_Shader(AreaShader);
	RiverShader = 0;
	AreaShader = 0;
	WaterShadersCreated = false;
	Release_Terrain_Shaders();
	Release_Flat_Terrain_Shaders();
	Release_Road_Shader();
	Release_Monochrome_Shader();
}

void DX8Effects_Shutdown()
{
	DX8Effects_Release_Device_Resources();
	REF_PTR_RELEASE(WhiteTexture);
}
