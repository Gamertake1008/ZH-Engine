/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2026 TheSuperHackers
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

// TheSuperHackers @refactor bobtista 08/10/2026 DX8 definition of the Renderer
// methods. Init and Shutdown own the DX8Wrapper lifecycle. The rendering methods
// are one-line trampolines to the existing DX8Wrapper static API.

#include "WW3D2/Renderer.h"

#include "WW3D2/dx8wrapper.h"
#include "WWLib/thread.h"
#include "WW3D2/dx8caps.h"
#include "WW3D2/drawstatelog.h"
#include "WW3D2/Backend/DX8Effects.h"
#include "WW3D2/formconv.h"
#include "WW3D2/surfaceclass.h"
#include "WW3D2/texture.h"
#include "WW3D2/textureloader.h"
#include <cstring>
#include <d3dx8.h>
#include "WWMath/vector3.h"
#include "WW3D2/lightenvironment.h"
#include "WWDebug/wwdebug.h"
#include "Lib/BaseType.h"

static D3DTRANSFORMSTATETYPE To_D3D_Transform(RenderTransform transform)
{
    switch (transform)
    {
    case RenderTransform_World:
        return D3DTS_WORLD;
    case RenderTransform_View:
        return D3DTS_VIEW;
    case RenderTransform_Projection:
        return D3DTS_PROJECTION;
    }
    WWASSERT(0);
    return D3DTS_WORLD;
}

static DWORD DX8_Lock_Flags(RenderLockFlags flags)
{
    // Catches Direct3D 8 values (D3DLOCK_*) passed by mistake: they share no bit with these.
    WWASSERT((flags & ~(RenderLock_ReadOnly | RenderLock_Discard | RenderLock_NoOverwrite | RenderLock_NoSysLock)) == 0);
    DWORD d3d_flags = 0;
    if (flags & RenderLock_ReadOnly)    d3d_flags |= D3DLOCK_READONLY;
    if (flags & RenderLock_Discard)     d3d_flags |= D3DLOCK_DISCARD;
    if (flags & RenderLock_NoOverwrite) d3d_flags |= D3DLOCK_NOOVERWRITE;
    if (flags & RenderLock_NoSysLock)   d3d_flags |= D3DLOCK_NOSYSLOCK;
    return d3d_flags;
}

static bool Initialized = false;
static bool Lite = false;

bool Renderer::Init(void * window, bool lite)
{
    WWASSERT(!Initialized);
    if (Initialized)
    {
        return true;
    }

    Init_D3D_To_WW3_Conversion();
    WWDEBUG_SAY(("Init DX8Wrapper"));
    if (!DX8Wrapper::Init(window, lite))
    {
        return false;
    }

    Initialized = true;
    Lite = lite;
    return true;
}

bool Renderer::Is_Initialized()
{
    return DX8Wrapper::Is_Initted();
}

bool Renderer::Is_Main_Thread()
{
    return ThreadClass::_Get_Current_Thread_ID() == DX8Wrapper::_Get_Main_Thread_ID();
}

void Renderer::Set_Cleanup_Hook(RenderCleanupHook * hook)
{
    DX8Wrapper::SetCleanupHook(hook);
}

RenderDeviceState Renderer::Get_Device_State()
{
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    if (device == nullptr)
    {
        return RenderDevice_None;
    }
    switch (device->TestCooperativeLevel())
    {
    case D3D_OK:
        return RenderDevice_Ready;
    case D3DERR_DEVICENOTRESET:
        return RenderDevice_NeedsReset;
    default:
        return RenderDevice_Lost;
    }
}

void Renderer::Shutdown()
{
    if (Initialized && !Lite)
    {
        DX8Effects_Shutdown();
        DX8Wrapper::Shutdown();
    }
    Initialized = false;
}

int Renderer::Get_Render_Device_Count()
{
    return DX8Wrapper::Get_Render_Device_Count();
}

const RenderDeviceDescClass & Renderer::Get_Render_Device_Desc(int device_index)
{
    return DX8Wrapper::Get_Render_Device_Desc(device_index);
}

bool Renderer::Set_Render_Device(int dev, int width, int height, int bits, int windowed,
                                 bool resize_window, bool reset_device, bool restore_assets)
{
    return DX8Wrapper::Set_Render_Device(dev, width, height, bits, windowed, resize_window, reset_device, restore_assets);
}

bool Renderer::Set_Device_Resolution(int width, int height, int bits, int windowed, bool resize_window)
{
    return DX8Wrapper::Set_Device_Resolution(width, height, bits, windowed, resize_window);
}

bool Renderer::Reset_Device()
{
    return DX8Wrapper::Reset_Device();
}

void Renderer::Set_Texture_Bitdepth(int bits)
{
    DX8Wrapper::Set_Texture_Bitdepth(bits);
}

void Renderer::Set_Multisample_Count(int samples)
{
    switch (samples)
    {
    case 2: DX8Wrapper::Set_MSAA_Mode(D3DMULTISAMPLE_2_SAMPLES); break;
    case 4: DX8Wrapper::Set_MSAA_Mode(D3DMULTISAMPLE_4_SAMPLES); break;
    case 8: DX8Wrapper::Set_MSAA_Mode(D3DMULTISAMPLE_8_SAMPLES); break;
    default: DX8Wrapper::Set_MSAA_Mode(D3DMULTISAMPLE_NONE); break;
    }
}

int Renderer::Get_Multisample_Count()
{
    // D3DMULTISAMPLE_n_SAMPLES has the value n, D3DMULTISAMPLE_NONE 0.
    return (int)DX8Wrapper::Get_MSAA_Mode();
}

int Renderer::Get_Render_Device()
{
    return DX8Wrapper::Get_Render_Device();
}

const char * Renderer::Get_Render_Device_Name(int device_index)
{
    return DX8Wrapper::Get_Render_Device_Name(device_index);
}

void Renderer::Get_Device_Resolution(int & width, int & height, int & bits, bool & windowed)
{
    DX8Wrapper::Get_Device_Resolution(width, height, bits, windowed);
}

void Renderer::Get_Render_Target_Resolution(int & width, int & height, int & bits, bool & windowed)
{
    DX8Wrapper::Get_Render_Target_Resolution(width, height, bits, windowed);
}

int Renderer::Get_Device_Resolution_Width()
{
    return DX8Wrapper::Get_Device_Resolution_Width();
}

int Renderer::Get_Device_Resolution_Height()
{
    return DX8Wrapper::Get_Device_Resolution_Height();
}

bool Renderer::Is_Windowed()
{
    return DX8Wrapper::Is_Windowed();
}

int Renderer::Get_Texture_Bitdepth()
{
    return DX8Wrapper::Get_Texture_Bitdepth();
}

bool Renderer::Has_Stencil()
{
    return DX8Wrapper::Has_Stencil();
}

WW3DFormat Renderer::Get_Back_Buffer_Format()
{
    return DX8Wrapper::getBackBufferFormat();
}

SurfaceClass * Renderer::Get_Back_Buffer()
{
    return DX8Wrapper::_Get_DX8_Back_Buffer();
}

bool Renderer::Supports_Texture_Format(WW3DFormat format)
{
    return DX8Wrapper::Get_Current_Caps()->Support_Texture_Format(format);
}

bool Renderer::Supports_DXTC()
{
    return DX8Wrapper::Get_Current_Caps()->Support_DXTC();
}

bool Renderer::Supports_Point_Sprites()
{
    return DX8Wrapper::Get_Current_Caps()->Support_PointSprites();
}

bool Renderer::Supports_NPatches()
{
    return DX8Wrapper::Get_Current_Caps()->Support_NPatches();
}

bool Renderer::Supports_Bump_Envmap()
{
    return DX8Wrapper::Get_Current_Caps()->Support_Bump_Envmap();
}

bool Renderer::Supports_Bump_Envmap_Luminance()
{
    return DX8Wrapper::Get_Current_Caps()->Support_Bump_Envmap_Luminance();
}

bool Renderer::Supports_ZBias()
{
    return DX8Wrapper::Get_Current_Caps()->Support_ZBias();
}

int Renderer::Get_Max_Textures_Per_Pass()
{
    return DX8Wrapper::Get_Current_Caps()->Get_Max_Textures_Per_Pass();
}

void Renderer::Get_Pixel_Shader_Version(int & major, int & minor)
{
    major = DX8Wrapper::Get_Current_Caps()->Get_Pixel_Shader_Major_Version();
    minor = DX8Wrapper::Get_Current_Caps()->Get_Pixel_Shader_Minor_Version();
}

int Renderer::Get_Max_Simultaneous_Textures()
{
    return DX8Wrapper::Get_Current_Caps()->Get_Max_Simultaneous_Textures();
}

void Renderer::Get_Texture_Limits(unsigned & max_width, unsigned & max_height, unsigned & max_volume_extent,
                                  unsigned & max_aspect_ratio)
{
    const D3DCAPS8 & caps = DX8Wrapper::Get_Current_Caps()->Get_DX8_Caps();
    max_width = caps.MaxTextureWidth;
    max_height = caps.MaxTextureHeight;
    max_volume_extent = caps.MaxVolumeExtent;
    max_aspect_ratio = caps.MaxTextureAspectRatio;
}

void Renderer::Set_Gamma(float gamma, float bright, float contrast, bool calibrate, bool uselimit)
{
    DX8Wrapper::Set_Gamma(gamma, bright, contrast, calibrate, uselimit);
}

void Renderer::Begin_Scene()
{
    DX8Wrapper::Begin_Scene();
}

void Renderer::End_Scene(bool flip_frame)
{
    DX8Wrapper::End_Scene(flip_frame);
}

void Renderer::Flip_To_Primary()
{
    DX8Wrapper::Flip_To_Primary();
}

void Renderer::Clear(bool clear_color, bool clear_z_stencil,
                     const Vector3 & color,
                     float dest_alpha, float z, unsigned int stencil)
{
    DX8Wrapper::Clear(clear_color, clear_z_stencil, color, dest_alpha, z, stencil);
}

void Renderer::Set_Viewport(const RenderViewport & viewport)
{
    D3DVIEWPORT8 vp;
    vp.X      = viewport.x;
    vp.Y      = viewport.y;
    vp.Width  = viewport.width;
    vp.Height = viewport.height;
    vp.MinZ   = viewport.min_z;
    vp.MaxZ   = viewport.max_z;
    DX8Wrapper::Set_Viewport(&vp);
}

void Renderer::Invalidate_Cached_Render_States()
{
    DX8Wrapper::Invalidate_Cached_Render_States();
}

TextureClass * Renderer::Create_Render_Target(int width, int height, WW3DFormat format)
{
    return DX8Wrapper::Create_Render_Target(width, height, format);
}

void Renderer::Set_Render_Target_With_Z(TextureClass * texture, ZTextureClass * ztexture)
{
    DX8Wrapper::Set_Render_Target_With_Z(texture, ztexture);
}

void Renderer::Set_Default_Render_Target()
{
    DX8Wrapper::Set_Render_Target(static_cast<IDirect3DSurface8 *>(nullptr));
}

bool Renderer::Is_Render_To_Texture()
{
    return DX8Wrapper::Is_Render_To_Texture();
}

void Renderer::Set_Shader(const ShaderClass & shader)
{
    DX8Wrapper::Set_Shader(shader);
}

void Renderer::Set_Material(const VertexMaterialClass * material)
{
    DX8Wrapper::Set_Material(material);
}

void Renderer::Set_Texture(unsigned stage, TextureBaseClass * texture)
{
    DX8Wrapper::Set_Texture(stage, texture);
}

void Renderer::Apply_Render_State_Changes()
{
    DX8Wrapper::Apply_Render_State_Changes();
}

void Renderer::Get_Render_State(RenderStateStruct & state)
{
    DX8Wrapper::Get_Render_State(state);
}

void Renderer::Set_Render_State(const RenderStateStruct & state)
{
    DX8Wrapper::Set_Render_State(state);
}

void Renderer::Release_Render_State()
{
    DX8Wrapper::Release_Render_State();
}

bool Renderer::Is_Triangle_Draw_Enabled()
{
    return DX8Wrapper::_Is_Triangle_Draw_Enabled();
}

void Renderer::Enable_Triangle_Draw(bool enable)
{
    DX8Wrapper::_Enable_Triangle_Draw(enable);
}

void Renderer::Set_Depth_Bias(unsigned int bias)
{
    DX8Wrapper::Set_DX8_Render_State(D3DRS_ZBIAS, bias);
}

void Renderer::Set_Alpha_Test_Reference(unsigned int reference)
{
    DX8Wrapper::Set_DX8_Render_State(D3DRS_ALPHAREF, reference);
}

void Renderer::Set_Double_Multiply_Blend()
{
    DX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_DESTCOLOR);
}

void Renderer::Disable_Culling()
{
    DX8Wrapper::Set_DX8_Render_State(D3DRS_CULLMODE, D3DCULL_NONE);
}

void Renderer::Disable_Lighting()
{
    DX8Wrapper::Set_DX8_Render_State(D3DRS_LIGHTING, FALSE);
}

void Renderer::Set_Fill_Mode(RenderFillMode mode)
{
    switch (mode)
    {
    case RenderFill_Point: DX8Wrapper::Set_DX8_Render_State(D3DRS_FILLMODE, D3DFILL_POINT); break;
    case RenderFill_Wireframe: DX8Wrapper::Set_DX8_Render_State(D3DRS_FILLMODE, D3DFILL_WIREFRAME); break;
    case RenderFill_Solid: DX8Wrapper::Set_DX8_Render_State(D3DRS_FILLMODE, D3DFILL_SOLID); break;
    }
}

void Renderer::Set_Vertex_Buffer(const VertexBufferClass * vb, unsigned stream)
{
    DX8Wrapper::Set_Vertex_Buffer(vb, stream);
}

void Renderer::Set_Vertex_Buffer(const DynamicVBAccessClass & vba)
{
    DX8Wrapper::Set_Vertex_Buffer(vba);
}

void Renderer::Set_Index_Buffer(const IndexBufferClass * ib, unsigned int index_base_offset)
{
    DX8Wrapper::Set_Index_Buffer(ib, check_cast<unsigned short>(index_base_offset));
}

void Renderer::Set_Index_Buffer(const DynamicIBAccessClass & iba, unsigned int index_base_offset)
{
    DX8Wrapper::Set_Index_Buffer(iba, check_cast<unsigned short>(index_base_offset));
}

void Renderer::Set_Index_Buffer_Index_Offset(unsigned offset)
{
    DX8Wrapper::Set_Index_Buffer_Index_Offset(offset);
}

void Renderer::Draw_Triangles(unsigned int buffer_type, unsigned int start_index, unsigned int polygon_count,
                              unsigned int min_vertex_index, unsigned int vertex_count)
{
    DX8Wrapper::Draw_Triangles(buffer_type, check_cast<unsigned short>(start_index), check_cast<unsigned short>(polygon_count),
                               check_cast<unsigned short>(min_vertex_index), check_cast<unsigned short>(vertex_count));
}

void Renderer::Draw_Triangles(unsigned int start_index, unsigned int polygon_count,
                              unsigned int min_vertex_index, unsigned int vertex_count)
{
    DX8Wrapper::Draw_Triangles(check_cast<unsigned short>(start_index), check_cast<unsigned short>(polygon_count),
                               check_cast<unsigned short>(min_vertex_index), check_cast<unsigned short>(vertex_count));
}

void Renderer::Draw_User_Primitives(RenderPrimitive type, unsigned int primitive_count,
                                    RenderVertexFormat format, const void * vertices, unsigned int stride)
{
    static const D3DPRIMITIVETYPE D3DTypes[] =
    {
        D3DPT_POINTLIST, D3DPT_LINELIST, D3DPT_LINESTRIP, D3DPT_TRIANGLELIST, D3DPT_TRIANGLESTRIP, D3DPT_TRIANGLEFAN,
    };
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    if (device == nullptr)
    {
        return;
    }
    WWASSERT(stride == VertexFormatInfoClass::Get_Vertex_Size(format));
    DX8Wrapper::Set_Vertex_Shader(To_D3D_FVF(format));
    DrawStateLog::Record("up", D3DTypes[type]);
    device->DrawPrimitiveUP(D3DTypes[type], primitive_count, vertices, stride);
}

int Renderer::Read_Render_Target_Rect(int x, int y, int width, int height, void * buf, int buf_size)
{
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    if (device == nullptr)
    {
        return 0;
    }
    IDirect3DSurface8 * surface = nullptr;
    IDirect3DSurface8 * temp_surface = nullptr;
    int result = 0;
    device->GetRenderTarget(&surface);
    if (surface != nullptr)
    {
        D3DSURFACE_DESC desc;
        surface->GetDesc(&desc);
        RECT src_rect = { x, y, x + width, y + height };
        POINT dst_point = { 0, 0 };
        D3DLOCKED_RECT locked;
        if (device->CreateImageSurface(width, height, desc.Format, &temp_surface) == S_OK
            && device->CopyRects(surface, &src_rect, 1, temp_surface, &dst_point) == S_OK
            && temp_surface->LockRect(&locked, nullptr, D3DLOCK_READONLY) == S_OK)
        {
            temp_surface->GetDesc(&desc);
            result = (int)desc.Size < buf_size ? (int)desc.Size : buf_size;
            memcpy(buf, locked.pBits, result);
            temp_surface->UnlockRect();
        }
    }
    if (surface != nullptr)
    {
        surface->Release();
    }
    if (temp_surface != nullptr)
    {
        temp_surface->Release();
    }
    return result;
}

bool Renderer::Has_Device()
{
    return DX8Wrapper::_Get_D3D_Device8() != nullptr;
}

bool Renderer::Show_Device_Cursor(bool show)
{
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    if (device == nullptr)
    {
        return false;
    }
    device->ShowCursor(show ? TRUE : FALSE);
    return true;
}

void Renderer::Set_Device_Cursor_Image(int hot_spot_x, int hot_spot_y, SurfaceClass * image)
{
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    if (device != nullptr && image != nullptr)
    {
        device->SetCursorProperties(hot_spot_x, hot_spot_y, reinterpret_cast<IDirect3DSurface8*>(image->Peek_Render_Surface()));
    }
}

void Renderer::Set_Device_Cursor_Position(int x, int y)
{
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    if (device != nullptr)
    {
        device->SetCursorPosition(x, y, D3DCURSOR_IMMEDIATE_UPDATE);
    }
}

RenderPixelShader Renderer::Create_Pixel_Shader(const char * name, const unsigned long * d3d8_code)
{
    (void)name; // the Direct3D 11 renderer picks its HLSL shader by this name
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    DWORD shader = 0;
    if (device == nullptr || FAILED(device->CreatePixelShader(d3d8_code, &shader)))
    {
        return 0;
    }
    DrawStateLog::Name_Shader(true, shader, name);
    return shader;
}

void Renderer::Release_Pixel_Shader(RenderPixelShader shader)
{
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    if (shader == 0 || device == nullptr)
    {
        return;
    }
    // A new shader can get the same handle: the wrapper must not think it is still set.
    if (DX8Wrapper::Get_Pixel_Shader() == shader)
    {
        DX8Wrapper::Set_Pixel_Shader(0);
    }
    device->DeletePixelShader(shader);
}

void Renderer::Set_Pixel_Shader(RenderPixelShader shader)
{
    DX8Wrapper::Set_Pixel_Shader(shader);
}

void Renderer::Set_Pixel_Shader_Constant(unsigned reg, const float * values, unsigned count)
{
    // Always written: W3DShaderManager still sets constants on the device past the
    // wrapper's copy, so a "value unchanged" test against that copy could skip a change.
    DX8Wrapper::_Get_D3D_Device8()->SetPixelShaderConstant(reg, values, count);
}

void Renderer::Bind_Texture(unsigned stage, TextureBaseClass * texture)
{
    DX8Wrapper::Set_DX8_Texture(stage, texture ? reinterpret_cast<IDirect3DBaseTexture8*>(texture->Peek_Render_Texture()) : nullptr);
}

void Renderer::Set_Texture_Filter_Mode(TextureFilterClass::TextureFilterMode mode,
                                       TextureFilterClass::AnisotropicFilterMode anisotropy)
{
    DX8Wrapper::Init_Texture_Filters(mode, anisotropy);
}

void Renderer::Set_Max_Anisotropy(TextureFilterClass::AnisotropicFilterMode anisotropy)
{
    DX8Wrapper::Set_Max_Anisotropy(anisotropy);
}

void Renderer::Apply_Texture_Filter(unsigned stage, const TextureFilterClass & filter)
{
    DX8Wrapper::Apply_Texture_Filter(stage, filter);
}

RenderVertexShader Renderer::Create_Vertex_Shader(const char * name, const unsigned long * declaration,
                                                  const unsigned long * d3d8_code, unsigned long usage)
{
    (void)name; // the Direct3D 11 renderer picks its HLSL shader by this name
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    DWORD shader = 0;
    if (device == nullptr || FAILED(device->CreateVertexShader(declaration, d3d8_code, &shader, usage)))
    {
        return 0;
    }
    DrawStateLog::Name_Shader(false, shader, name);
    return shader;
}

void Renderer::Release_Vertex_Shader(RenderVertexShader shader)
{
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    if (shader == 0 || device == nullptr)
    {
        return;
    }
    if (DX8Wrapper::Get_Vertex_Shader() == shader)
    {
        DX8Wrapper::Set_Vertex_Shader(0);
    }
    device->DeleteVertexShader(shader);
}

void Renderer::Set_Vertex_Shader(RenderVertexShader shader)
{
    // 0 = the fixed pipeline: Direct3D 8 then needs the FVF code of the vertices, so take
    // the format of the vertex buffer set now (the next Apply sets it again anyway).
    if (shader == 0)
    {
        const VertexBufferClass * vb = DX8Wrapper::render_state.vertex_buffers[0];
        const unsigned type = DX8Wrapper::render_state.vertex_buffer_types[0];
        if (vb != nullptr && (type == BUFFER_TYPE_DX8 || type == BUFFER_TYPE_DYNAMIC_DX8))
        {
            shader = To_D3D_FVF(vb->Format_Info().Get_Format());
        }
    }
    DX8Wrapper::Set_Vertex_Shader(shader);
}

void Renderer::Set_Vertex_Shader_Constant(unsigned reg, const float * values, unsigned count)
{
    // Always written, like the pixel shader constants: W3DShaderManager still sets
    // them on the device past the wrapper's copy.
    DX8Wrapper::_Get_D3D_Device8()->SetVertexShaderConstant(reg, values, count);
}

void Renderer::Draw_Points(unsigned int start_vertex, unsigned int count)
{
    DX8Wrapper::Apply_Render_State_Changes();
    DrawStateLog::Record("points", D3DPT_POINTLIST);
    DX8Wrapper::_Get_D3D_Device8()->DrawPrimitive(D3DPT_POINTLIST, start_vertex, count);
}

void Renderer::Draw_Strip(unsigned int start_index, unsigned int polygon_count,
                          unsigned int min_vertex_index, unsigned int vertex_count)
{
    DX8Wrapper::Draw_Strip(check_cast<unsigned short>(start_index), check_cast<unsigned short>(polygon_count),
                           check_cast<unsigned short>(min_vertex_index), check_cast<unsigned short>(vertex_count));
}

void Renderer::Set_Transform(RenderTransform transform, const Matrix4x4 & m)
{
    DX8Wrapper::Set_Transform(To_D3D_Transform(transform), m);
}

void Renderer::Set_Transform(RenderTransform transform, const Matrix3D & m)
{
    DX8Wrapper::Set_Transform(To_D3D_Transform(transform), m);
}

void Renderer::Get_Transform(RenderTransform transform, Matrix4x4 & m)
{
    DX8Wrapper::Get_Transform(To_D3D_Transform(transform), m);
}

void Renderer::Set_Transform_Now(RenderTransform transform, const Matrix4x4 & m)
{
    WWASSERT(transform == RenderTransform_World || transform == RenderTransform_View);
    DX8Wrapper::_Set_DX8_Transform(To_D3D_Transform(transform), To_D3DMATRIX(m));
}

void Renderer::Set_World_Identity()
{
    DX8Wrapper::Set_World_Identity();
}

void Renderer::Set_View_Identity()
{
    DX8Wrapper::Set_View_Identity();
}

void Renderer::Set_Projection_Transform_With_Z_Bias(const Matrix4x4 & matrix, float znear, float zfar)
{
    DX8Wrapper::Set_Projection_Transform_With_Z_Bias(matrix, znear, zfar);
}

void Renderer::Set_Ambient(const Vector3 & color)
{
    DX8Wrapper::Set_Ambient(color);
}

void Renderer::Set_Light_Environment(LightEnvironmentClass * light_env)
{
    DX8Wrapper::Set_Light_Environment(light_env);
}

void Renderer::Set_Light(unsigned index, const RenderLightDesc & light)
{
    DX8Wrapper::Set_Light(index, &light);
}

void Renderer::Clear_Light(unsigned index)
{
    DX8Wrapper::Set_Light(index, nullptr);
}

void Renderer::Set_Normalize_Normals(bool enable)
{
    DX8Wrapper::Set_DX8_Render_State(D3DRS_NORMALIZENORMALS, enable ? TRUE : FALSE);
}

void Renderer::Set_Fog(bool enable, const Vector3 & color, float start, float end)
{
    DX8Wrapper::Set_Fog(enable, color, start, end);
}

// The render target and depth buffer the screen copy returns to and draws with.
static IDirect3DSurface8 * ScreenCopyReturnTarget = nullptr;
static IDirect3DSurface8 * ScreenCopyDepth = nullptr;

static void Release_Screen_Copy_Surfaces()
{
    if (ScreenCopyReturnTarget != nullptr)
    {
        ScreenCopyReturnTarget->Release();
        ScreenCopyReturnTarget = nullptr;
    }
    if (ScreenCopyDepth != nullptr)
    {
        ScreenCopyDepth->Release();
        ScreenCopyDepth = nullptr;
    }
}

TextureClass * Renderer::Create_Screen_Copy()
{
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    if (device == nullptr)
    {
        return nullptr;
    }
    Release_Screen_Copy_Surfaces();
    if (device->GetRenderTarget(&ScreenCopyReturnTarget) != S_OK || ScreenCopyReturnTarget == nullptr)
    {
        ScreenCopyReturnTarget = nullptr;
        return nullptr;
    }
    D3DSURFACE_DESC desc;
    ScreenCopyReturnTarget->GetDesc(&desc);

    // TheSuperHackers @bugfix Redirecting rendering to a non-multisampled texture
    // while using a multisampled depth buffer is an API violation in DX8.
    IDirect3DTexture8 * d3d_texture = nullptr;
    if (desc.MultiSampleType != D3DMULTISAMPLE_NONE
        || device->CreateTexture(desc.Width, desc.Height, 1, D3DUSAGE_RENDERTARGET, desc.Format,
                                 D3DPOOL_DEFAULT, &d3d_texture) != S_OK
        || device->GetDepthStencilSurface(&ScreenCopyDepth) != S_OK)
    {
        if (d3d_texture != nullptr)
        {
            d3d_texture->Release();
        }
        ScreenCopyDepth = nullptr;
        Release_Screen_Copy_Surfaces();
        return nullptr;
    }
    TextureClass * copy = NEW_REF(TextureClass, (reinterpret_cast<RenderTextureHandle*>(d3d_texture)));
    d3d_texture->Release(); // the TextureClass holds its own reference
    return copy;
}

bool Renderer::Start_Rendering_To_Screen_Copy(TextureClass * copy)
{
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    if (device == nullptr || copy == nullptr || ScreenCopyDepth == nullptr)
    {
        return false;
    }
    IDirect3DSurface8 * surface = nullptr;
    if (reinterpret_cast<IDirect3DTexture8*>(copy->Peek_Render_Texture())->GetSurfaceLevel(0, &surface) != S_OK)
    {
        return false;
    }
    const HRESULT hr = device->SetRenderTarget(surface, ScreenCopyDepth);
    surface->Release();
    return hr == S_OK;
}

bool Renderer::Stop_Rendering_To_Screen_Copy()
{
    IDirect3DDevice8 * device = DX8Wrapper::_Get_D3D_Device8();
    if (device == nullptr || device->SetRenderTarget(ScreenCopyReturnTarget, ScreenCopyDepth) != S_OK)
    {
        return false;
    }
    // Stage 0 for drawing the copy, as the game set it here (W3DShaderManager::endRenderToTexture):
    // the copy is not a power of 2 in size.
    DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSU, D3DTADDRESS_CLAMP);
    DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSV, D3DTADDRESS_CLAMP);
    DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_ADDRESSW, D3DTADDRESS_CLAMP);
    DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MAGFILTER, D3DTEXF_LINEAR);
    DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MINFILTER, D3DTEXF_LINEAR);
    DX8Wrapper::Set_DX8_Texture_Stage_State(0, D3DTSS_MIPFILTER, D3DTEXF_NONE);
    return true;
}

void Renderer::Release_Screen_Copy(TextureClass * copy)
{
    REF_PTR_RELEASE(copy);
    Release_Screen_Copy_Surfaces();
}

bool Renderer::Get_Adapter_Info(unsigned int & vendor_id, unsigned int & device_id,
                                unsigned long long & driver_version)
{
    IDirect3D8 * d3d8 = DX8Wrapper::_Get_D3D8();
    if (d3d8 == nullptr || DX8Wrapper::_Get_D3D_Device8() == nullptr)
    {
        return false;
    }
    D3DADAPTER_IDENTIFIER8 did;
    ::ZeroMemory(&did, sizeof(did));
    d3d8->GetAdapterIdentifier(0, D3DENUM_NO_WHQL_LEVEL, &did);
    vendor_id = did.VendorId;
    device_id = did.DeviceId;
    driver_version = (unsigned long long)did.DriverVersion.QuadPart;
    return true;
}


//-----------------------------------------------------------------------------
// Vertex and index buffers: a RenderBuffer is the IDirect3DVertexBuffer8 /
// IDirect3DIndexBuffer8 itself (both are IDirect3DResource8).
//-----------------------------------------------------------------------------

static unsigned DX8_Buffer_Usage(unsigned usage)
{
	unsigned usage_flags=
		D3DUSAGE_WRITEONLY|
		((usage&RenderBufferUsage_Dynamic) ? D3DUSAGE_DYNAMIC : 0)|
		((usage&RenderBufferUsage_NPatches) ? D3DUSAGE_NPATCHES : 0)|
		((usage&RenderBufferUsage_SoftwareProcessing) ? D3DUSAGE_SOFTWAREPROCESSING : 0)|
		((usage&RenderBufferUsage_Points) ? D3DUSAGE_POINTS : 0);
	if (!DX8Wrapper::Get_Current_Caps()->Support_TnL()) {
		usage_flags|=D3DUSAGE_SOFTWAREPROCESSING;
	}
	return usage_flags;
}

RenderBuffer Renderer::Create_Vertex_Buffer(unsigned size_bytes, RenderVertexFormat format, unsigned usage, bool last_attempt)
{
	IDirect3DVertexBuffer8* vb=nullptr;
	HRESULT ret=DX8Wrapper::_Get_D3D_Device8()->CreateVertexBuffer(
		size_bytes,
		DX8_Buffer_Usage(usage),
		To_D3D_FVF(format),
		(usage&RenderBufferUsage_Dynamic) ? D3DPOOL_DEFAULT : D3DPOOL_MANAGED,
		&vb);
	if (FAILED(ret)) {
		if (last_attempt) {
			DX8_ErrorCode(ret);
		}
		return nullptr;
	}
	return reinterpret_cast<RenderBuffer>(vb);
}

RenderBuffer Renderer::Create_Index_Buffer(unsigned size_bytes, unsigned usage, bool last_attempt)
{
	IDirect3DIndexBuffer8* ib=nullptr;
	HRESULT ret=DX8Wrapper::_Get_D3D_Device8()->CreateIndexBuffer(
		size_bytes,
		DX8_Buffer_Usage(usage & ~RenderBufferUsage_Points),
		D3DFMT_INDEX16,
		(usage&RenderBufferUsage_Dynamic) ? D3DPOOL_DEFAULT : D3DPOOL_MANAGED,
		&ib);
	if (FAILED(ret)) {
		if (last_attempt) {
			DX8_ErrorCode(ret);
		}
		return nullptr;
	}
	return reinterpret_cast<RenderBuffer>(ib);
}

void Renderer::Release_Buffer(RenderBuffer buffer)
{
	if (buffer) {
		reinterpret_cast<IDirect3DResource8*>(buffer)->Release();
	}
}

void * Renderer::Lock_Buffer(RenderBuffer buffer, unsigned offset, unsigned size_bytes, RenderLockFlags flags)
{
	const DWORD d3d_flags=DX8_Lock_Flags(flags);
	// Both buffer interfaces have Lock(offset, size, data, flags) / Unlock(); the
	// resource type tells which one it is.
	IDirect3DResource8* resource=reinterpret_cast<IDirect3DResource8*>(buffer);
	BYTE* data=nullptr;
	HRESULT ret;
	if (resource->GetType()==D3DRTYPE_VERTEXBUFFER) {
		ret=static_cast<IDirect3DVertexBuffer8*>(resource)->Lock(offset, size_bytes, &data, d3d_flags);
	} else {
		ret=static_cast<IDirect3DIndexBuffer8*>(resource)->Lock(offset, size_bytes, &data, d3d_flags);
	}
	if (FAILED(ret)) {
		DX8_ErrorCode(ret);
		return nullptr;
	}
	return data;
}

void Renderer::Unlock_Buffer(RenderBuffer buffer)
{
	IDirect3DResource8* resource=reinterpret_cast<IDirect3DResource8*>(buffer);
	if (resource->GetType()==D3DRTYPE_VERTEXBUFFER) {
		DX8_ErrorCode(static_cast<IDirect3DVertexBuffer8*>(resource)->Unlock());
	} else {
		DX8_ErrorCode(static_cast<IDirect3DIndexBuffer8*>(resource)->Unlock());
	}
}

void Renderer::Discard_Managed_Resources()
{
	DX8Wrapper::_Get_D3D_Device8()->ResourceManagerDiscardBytes(0);
}


// Surfaces: the handle is the IDirect3DSurface8 itself.

static IDirect3DSurface8 * DX8_Surface(RenderSurface surface)
{
	return reinterpret_cast<IDirect3DSurface8*>(surface);
}

RenderSurface Renderer::Create_Surface(unsigned width, unsigned height, WW3DFormat format)
{
	return reinterpret_cast<RenderSurface>(DX8Wrapper::_Create_DX8_Surface(width, height, format));
}

RenderSurface Renderer::Create_Surface_From_File(const char * filename)
{
	return TextureLoader::Load_Surface_From_File(filename);
}

void Renderer::Add_Ref_Surface(RenderSurface surface)
{
	if (surface) {
		DX8_Surface(surface)->AddRef();
	}
}

void Renderer::Release_Surface(RenderSurface surface)
{
	if (surface) {
		DX8_Surface(surface)->Release();
	}
}

void Renderer::Get_Surface_Description(RenderSurface surface, unsigned & width, unsigned & height, WW3DFormat & format)
{
	D3DSURFACE_DESC d3d_desc;
	::ZeroMemory(&d3d_desc, sizeof(D3DSURFACE_DESC));
	DX8_ErrorCode(DX8_Surface(surface)->GetDesc(&d3d_desc));
	format = D3DFormat_To_WW3DFormat(d3d_desc.Format);
	height = d3d_desc.Height;
	width = d3d_desc.Width;
}

static_assert(sizeof(RenderRect) == sizeof(RECT), "RenderRect must match RECT");
static_assert(sizeof(RenderPoint) == sizeof(POINT), "RenderPoint must match POINT");

void * Renderer::Lock_Surface(RenderSurface surface, const RenderRect * rect, RenderLockFlags flags, int * pitch)
{
	D3DLOCKED_RECT lock_rect;
	::ZeroMemory(&lock_rect, sizeof(D3DLOCKED_RECT));
	DX8_ErrorCode(DX8_Surface(surface)->LockRect(&lock_rect, reinterpret_cast<const RECT*>(rect), DX8_Lock_Flags(flags)));
	*pitch = lock_rect.Pitch;
	return lock_rect.pBits;
}

void Renderer::Unlock_Surface(RenderSurface surface)
{
	DX8_ErrorCode(DX8_Surface(surface)->UnlockRect());
}

void Renderer::Copy_Surface_Rects(RenderSurface src, const RenderRect * rects, unsigned count,
	RenderSurface dst, const RenderPoint * points)
{
	DX8Wrapper::_Copy_DX8_Rects(DX8_Surface(src), reinterpret_cast<const RECT*>(rects), count,
		DX8_Surface(dst), reinterpret_cast<const POINT*>(points));
}

void Renderer::Load_Surface(RenderSurface dst, const RenderRect & dst_rect,
	RenderSurface src, const RenderRect & src_rect, RenderSurfaceFilter filter)
{
	const DWORD d3d_filter = filter == RenderSurfaceFilter_Triangle ? D3DX_FILTER_TRIANGLE : D3DX_FILTER_NONE;
	DX8_ErrorCode(D3DXLoadSurfaceFromSurface(DX8_Surface(dst), nullptr, reinterpret_cast<const RECT*>(&dst_rect),
		DX8_Surface(src), nullptr, reinterpret_cast<const RECT*>(&src_rect), d3d_filter, 0));
}


// Textures: the handle is the IDirect3DBaseTexture8 itself.

static IDirect3DBaseTexture8 * DX8_Texture(RenderTexture texture)
{
	return reinterpret_cast<IDirect3DBaseTexture8*>(texture);
}

static RenderTexture Render_Texture(IDirect3DBaseTexture8 * texture)
{
	return reinterpret_cast<RenderTexture>(texture);
}

static D3DPOOL DX8_Pool(RenderTexturePool pool)
{
	switch (pool)
	{
	case RenderTexturePool_Default:      return D3DPOOL_DEFAULT;
	case RenderTexturePool_Managed:      return D3DPOOL_MANAGED;
	case RenderTexturePool_SystemMemory: return D3DPOOL_SYSTEMMEM;
	}
	return D3DPOOL_MANAGED;
}

RenderTexture Renderer::Create_Texture(unsigned width, unsigned height, WW3DFormat format, unsigned mip_level_count,
	RenderTexturePool pool, bool render_target)
{
	return Render_Texture(DX8Wrapper::_Create_DX8_Texture(width, height, format, (MipCountType)mip_level_count,
		DX8_Pool(pool), render_target));
}

RenderTexture Renderer::Create_Texture_From_Surface(RenderSurface surface, unsigned mip_level_count)
{
	return Render_Texture(DX8Wrapper::_Create_DX8_Texture(DX8_Surface(surface), (MipCountType)mip_level_count));
}

RenderTexture Renderer::Create_Depth_Texture(unsigned width, unsigned height, WW3DZFormat format,
	unsigned mip_level_count, RenderTexturePool pool)
{
	return Render_Texture(DX8Wrapper::_Create_DX8_ZTexture(width, height, format, (MipCountType)mip_level_count,
		DX8_Pool(pool)));
}

RenderTexture Renderer::Create_Cube_Texture(unsigned width, unsigned height, WW3DFormat format,
	unsigned mip_level_count, RenderTexturePool pool, bool render_target)
{
	return Render_Texture(DX8Wrapper::_Create_DX8_Cube_Texture(width, height, format, (MipCountType)mip_level_count,
		DX8_Pool(pool), render_target));
}

RenderTexture Renderer::Create_Volume_Texture(unsigned width, unsigned height, unsigned depth, WW3DFormat format,
	unsigned mip_level_count, RenderTexturePool pool)
{
	return Render_Texture(DX8Wrapper::_Create_DX8_Volume_Texture(width, height, depth, format,
		(MipCountType)mip_level_count, DX8_Pool(pool)));
}

void Renderer::Add_Ref_Texture(RenderTexture texture)
{
	if (texture) {
		DX8_Texture(texture)->AddRef();
	}
}

void Renderer::Release_Texture(RenderTexture texture)
{
	if (texture) {
		DX8_Texture(texture)->Release();
	}
}

unsigned Renderer::Get_Texture_Level_Count(RenderTexture texture)
{
	return DX8_Texture(texture)->GetLevelCount();
}

void Renderer::Get_Texture_Level_Description(RenderTexture texture, unsigned level, RenderTextureLevelDescription & desc)
{
	IDirect3DBaseTexture8 * base = DX8_Texture(texture);
	D3DFORMAT format = D3DFMT_UNKNOWN;
	desc.depth = 1;
	switch (base->GetType())
	{
	case D3DRTYPE_VOLUMETEXTURE:
	{
		D3DVOLUME_DESC d3d_desc;
		::ZeroMemory(&d3d_desc, sizeof(D3DVOLUME_DESC));
		DX8_ErrorCode(static_cast<IDirect3DVolumeTexture8*>(base)->GetLevelDesc(level, &d3d_desc));
		format = d3d_desc.Format;
		desc.width = d3d_desc.Width;
		desc.height = d3d_desc.Height;
		desc.depth = d3d_desc.Depth;
		desc.size_bytes = d3d_desc.Size;
		break;
	}
	case D3DRTYPE_CUBETEXTURE:
	{
		D3DSURFACE_DESC d3d_desc;
		::ZeroMemory(&d3d_desc, sizeof(D3DSURFACE_DESC));
		DX8_ErrorCode(static_cast<IDirect3DCubeTexture8*>(base)->GetLevelDesc(level, &d3d_desc));
		format = d3d_desc.Format;
		desc.width = d3d_desc.Width;
		desc.height = d3d_desc.Height;
		desc.size_bytes = d3d_desc.Size;
		break;
	}
	default:
	{
		D3DSURFACE_DESC d3d_desc;
		::ZeroMemory(&d3d_desc, sizeof(D3DSURFACE_DESC));
		DX8_ErrorCode(static_cast<IDirect3DTexture8*>(base)->GetLevelDesc(level, &d3d_desc));
		format = d3d_desc.Format;
		desc.width = d3d_desc.Width;
		desc.height = d3d_desc.Height;
		desc.size_bytes = d3d_desc.Size;
		break;
	}
	}
	desc.format = D3DFormat_To_WW3DFormat(format);
	desc.depth_format = D3DFormat_To_WW3DZFormat(format);
}

RenderSurface Renderer::Get_Texture_Surface(RenderTexture texture, unsigned level)
{
	IDirect3DSurface8 * surface = nullptr;
	DX8_ErrorCode(static_cast<IDirect3DTexture8*>(DX8_Texture(texture))->GetSurfaceLevel(level, &surface));
	return reinterpret_cast<RenderSurface>(surface);
}

void * Renderer::Lock_Texture_Level(RenderTexture texture, unsigned face, unsigned level, RenderLockFlags flags,
	int * pitch, int * slice_pitch)
{
	const DWORD d3d_flags = DX8_Lock_Flags(flags);
	IDirect3DBaseTexture8 * base = DX8_Texture(texture);
	switch (base->GetType())
	{
	case D3DRTYPE_VOLUMETEXTURE:
	{
		D3DLOCKED_BOX locked_box;
		::ZeroMemory(&locked_box, sizeof(D3DLOCKED_BOX));
		DX8_ErrorCode(static_cast<IDirect3DVolumeTexture8*>(base)->LockBox(level, &locked_box, nullptr, d3d_flags));
		*pitch = locked_box.RowPitch;
		if (slice_pitch) {
			*slice_pitch = locked_box.SlicePitch;
		}
		return locked_box.pBits;
	}
	case D3DRTYPE_CUBETEXTURE:
	{
		D3DLOCKED_RECT locked_rect;
		::ZeroMemory(&locked_rect, sizeof(D3DLOCKED_RECT));
		DX8_ErrorCode(static_cast<IDirect3DCubeTexture8*>(base)->LockRect((D3DCUBEMAP_FACES)face, level, &locked_rect, nullptr, d3d_flags));
		*pitch = locked_rect.Pitch;
		return locked_rect.pBits;
	}
	default:
	{
		D3DLOCKED_RECT locked_rect;
		::ZeroMemory(&locked_rect, sizeof(D3DLOCKED_RECT));
		DX8_ErrorCode(static_cast<IDirect3DTexture8*>(base)->LockRect(level, &locked_rect, nullptr, d3d_flags));
		*pitch = locked_rect.Pitch;
		return locked_rect.pBits;
	}
	}
}

void Renderer::Unlock_Texture_Level(RenderTexture texture, unsigned face, unsigned level)
{
	IDirect3DBaseTexture8 * base = DX8_Texture(texture);
	switch (base->GetType())
	{
	case D3DRTYPE_VOLUMETEXTURE:
		DX8_ErrorCode(static_cast<IDirect3DVolumeTexture8*>(base)->UnlockBox(level));
		break;
	case D3DRTYPE_CUBETEXTURE:
		DX8_ErrorCode(static_cast<IDirect3DCubeTexture8*>(base)->UnlockRect((D3DCUBEMAP_FACES)face, level));
		break;
	default:
		DX8_ErrorCode(static_cast<IDirect3DTexture8*>(base)->UnlockRect(level));
		break;
	}
}

void Renderer::Update_Texture(RenderTexture src, RenderTexture dst)
{
	DX8CALL(UpdateTexture(DX8_Texture(src), DX8_Texture(dst)));
}

void Renderer::Generate_Mip_Levels(RenderTexture texture)
{
	DX8_ErrorCode(D3DXFilterTexture(DX8_Texture(texture), nullptr, 0, D3DX_FILTER_BOX));
}

void Renderer::Set_Texture_LOD(RenderTexture texture, unsigned lod)
{
	DX8_Texture(texture)->SetLOD(lod);
}

unsigned Renderer::Get_Texture_Priority(RenderTexture texture)
{
	return DX8_Texture(texture)->GetPriority();
}

unsigned Renderer::Set_Texture_Priority(RenderTexture texture, unsigned priority)
{
	return DX8_Texture(texture)->SetPriority(priority);
}

void Renderer::Bind_Texture_Handle(unsigned stage, RenderTexture texture)
{
	DX8Wrapper::Set_DX8_Texture(stage, DX8_Texture(texture));
}
