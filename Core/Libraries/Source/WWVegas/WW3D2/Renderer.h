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

// TheSuperHackers @refactor bobtista 08/10/2026 Static rendering interface so WW3D2
// rendering can be re-targeted to other backends. The build links exactly one
// backend, and that backend defines the methods below. The DX8 backend is the
// reference implementation.

#pragma once

#include "WW3D2/ww3dformat.h"
#include "WW3D2/vertexformat.h"
#include "WW3D2/rendereffect.h"
#include "WW3D2/texturefilter.h"

// Forward declarations keep this header includable without pulling in the full
// WW3D2 header graph. All W3D classes below are passed by pointer or reference.

class DynamicIBAccessClass;
class DynamicVBAccessClass;
class IndexBufferClass;
class LightEnvironmentClass;
class Matrix3D;
class RenderDeviceDescClass;
struct RenderStateStruct;
class Matrix4x4;
class ShaderClass;
class SurfaceClass;
class TextureBaseClass;
class TextureClass;
class Vector3;
class VertexBufferClass;
class VertexMaterialClass;
class ZTextureClass;

struct RenderViewport
{
    unsigned int x;
    unsigned int y;
    unsigned int width;
    unsigned int height;
    float min_z;
    float max_z;
};

// Whether the device can render now. Direct3D 8 loses its device when another
// application takes the screen (Alt+Tab in exclusive fullscreen); it must then be
// reset before rendering continues.
enum RenderDeviceState
{
    RenderDevice_None,       // no device created (yet)
    RenderDevice_Ready,
    RenderDevice_Lost,       // not available, wait
    RenderDevice_NeedsReset, // available again, Reset_Device before rendering
};

// Primitive types for drawing vertices straight from memory.
enum RenderPrimitive
{
    RenderPrimitive_PointList,
    RenderPrimitive_LineList,
    RenderPrimitive_LineStrip,
    RenderPrimitive_TriangleList,
    RenderPrimitive_TriangleStrip,
    RenderPrimitive_TriangleFan,
};

enum RenderTransform
{
    RenderTransform_World,
    RenderTransform_View,
    RenderTransform_Projection
};

// A light of the fixed lighting model (Set_Light, lights 0..3). The light environment
// (LightEnvironmentClass::Get_Render_Light) makes them. Colours are linear RGB, positions
// and directions in world space.
enum RenderLightType
{
    RenderLight_Directional,  // shines in direction everywhere
    RenderLight_Point,        // shines from position up to range
};

struct RenderLightDesc
{
    RenderLightType type;
    float diffuse[3];
    float specular[3];
    float ambient[3];
    float position[3];        // point
    float direction[3];       // directional: the direction the light travels
    float range;              // point: no light at all beyond this distance
    float attenuation[3];     // point: strength 1 / (a0 + a1 d + a2 d^2), d = distance
};

// A pixel shader made by Create_Pixel_Shader; 0 = none.
typedef unsigned long RenderPixelShader;
// A vertex shader made by Create_Vertex_Shader (trees: Create_Tree_Shader); 0 = none.
typedef unsigned long RenderVertexShader;

// A vertex or index buffer of the backend (Create_Vertex_Buffer / Create_Index_Buffer);
// nullptr = none. The buffer classes (dx8vertexbuffer, dx8indexbuffer) own it.
struct RenderBufferHandle;
typedef RenderBufferHandle * RenderBuffer;

// Usage of a buffer, as DX8VertexBufferClass::UsageType / DX8IndexBufferClass::UsageType.
enum RenderBufferUsage
{
    RenderBufferUsage_Dynamic = 1,            // rewritten every frame (ring with DISCARD / NOOVERWRITE)
    RenderBufferUsage_SoftwareProcessing = 2,
    RenderBufferUsage_NPatches = 4,
    RenderBufferUsage_Points = 8,             // point sprites (Draw_Points)
};

// How Lock_Buffer, Lock_Surface and Lock_Texture_Level lock. 0 = read and write.
typedef unsigned int RenderLockFlags;
enum RenderLockFlags_ CPP_11(: RenderLockFlags)
{
    RenderLock_None = 0,
    RenderLock_ReadOnly = 1 << 0,    // only read (surfaces)
    // Dynamic buffers filled as a ring every frame: Discard starts the ring again (the
    // old contents may go, the GPU keeps drawing from them); NoOverwrite appends and
    // promises not to touch what is still being drawn.
    RenderLock_Discard = 1 << 1,
    RenderLock_NoOverwrite = 1 << 2,
    // Hint for a short lock of the dynamic vertex ring: the Direct3D 8 backend passes it
    // on (D3DLOCK_NOSYSLOCK); it changes no result.
    RenderLock_NoSysLock = 1 << 3,
};

struct RenderSurfaceHandle;
typedef RenderSurfaceHandle * RenderSurface;

// Same layout as the Win32 RECT / POINT.
struct RenderRect
{
    long left;
    long top;
    long right;
    long bottom;
};

struct RenderPoint
{
    long x;
    long y;
};

enum RenderSurfaceFilter
{
    RenderSurfaceFilter_None,     // nearest, sizes must match
    RenderSurfaceFilter_Triangle, // box filter when stretching
};

// A texture of any kind (2D, depth, cube, volume).
struct RenderTextureHandle;
typedef RenderTextureHandle * RenderTexture;

enum RenderTexturePool
{
    RenderTexturePool_Default,      // GPU memory; lost with the device (see DX8TextureManagerClass)
    RenderTexturePool_Managed,      // copied to the GPU when needed
    RenderTexturePool_SystemMemory, // source for Update_Texture
};

struct RenderTextureLevelDescription
{
    unsigned width;
    unsigned height;
    unsigned depth;              // volume textures, else 1
    WW3DFormat format;
    WW3DZFormat depth_format;    // the format read as a depth format (depth textures)
    unsigned size_bytes;
};

// The interface holds only the methods that callers route through. The rest of
// the DX8Wrapper API is called directly.

enum RenderFillMode
{
    RenderFill_Point,
    RenderFill_Wireframe,
    RenderFill_Solid,
};

// The game object told about device resets (Renderer::Set_Cleanup_Hook, one at a time):
// before a reset it releases everything it created on the device, or the reset fails;
// after the reset, when the assets are restored, it creates them again. Added for
// Generals (the terrain; in WorldBuilder its 3D view).
class RenderCleanupHook
{
public:
    virtual void ReleaseResources() = 0;
    virtual void ReAcquireResources() = 0;
};

class Renderer
{
public:
    // Initialized in WW3D::Init and shut down in WW3D::Shutdown.
    static bool Init(void * window, bool lite);
    static void Shutdown();
    // True after Init without lite until Shutdown: the graphics API is loaded (lite, for
    // the tools, loads none). The Supports_ queries below need it.
    static bool Is_Initialized();
    // True on the thread that called Init, the only one that may use the device.
    static bool Is_Main_Thread();

    static int Get_Render_Device_Count();
    static int Get_Render_Device();
    static const char * Get_Render_Device_Name(int device_index);
    // The adapter's description and its display modes (rddesc.h).
    static const RenderDeviceDescClass & Get_Render_Device_Desc(int device_index);
    // Creates the device on adapter dev (-1: the current one) with the given resolution, bit
    // depth and window mode (-1: keep). resize_window fits the window to the resolution;
    // reset_device resets an existing device instead of recreating it, restore_assets then
    // reloads the textures and buffers. False when it fails.
    static bool Set_Render_Device(int dev, int width, int height, int bits, int windowed,
                                  bool resize_window, bool reset_device, bool restore_assets);
    // Changes the resolution of the existing device (-1: keep); false when it fails.
    static bool Set_Device_Resolution(int width, int height, int bits, int windowed, bool resize_window);
    // Resets the device after it was lost (Get_Device_State: RenderDevice_NeedsReset) and
    // reloads what lives on it. False when it fails.
    static bool Reset_Device();
    // The object told about device resets (nullptr: none), see RenderCleanupHook.
    static void Set_Cleanup_Hook(RenderCleanupHook * hook);
    // Bit depth of the textures created from now on (16 or 32).
    static void Set_Texture_Bitdepth(int bits);
    // Samples per pixel of the back buffer created with the next Set_Render_Device
    // (0 = no multisampling, 2, 4, 8); Get_Multisample_Count gives the value set.
    static void Set_Multisample_Count(int samples);
    static int Get_Multisample_Count();
    static void Get_Device_Resolution(int & width, int & height, int & bits, bool & windowed);
    static void Get_Render_Target_Resolution(int & width, int & height, int & bits, bool & windowed);
    static int Get_Device_Resolution_Width();
    static int Get_Device_Resolution_Height();
    static bool Is_Windowed();
    static int Get_Texture_Bitdepth();
    static bool Has_Stencil();
    static WW3DFormat Get_Back_Buffer_Format();
    // The back buffer as a surface (one reference for the caller), nullptr without one.
    static SurfaceClass * Get_Back_Buffer();
    // The back buffer scaled down into dest (A8R8G8B8, at most as high as wide), for the
    // profiler's frame images: the whole back buffer into the whole of dest, bytes in
    // R, G, B, A order (not the B, G, R, A of the format), sampled with the filter stage 0
    // has at that moment. Changes render target, viewport, pixel shader and the texture
    // of stage 0 and sets the default render target again. False when it fails (dest
    // is then unchanged).
    static bool Copy_Back_Buffer_Scaled(SurfaceClass * dest);

    static bool Supports_Texture_Format(WW3DFormat format);
    static bool Supports_DXTC();
    static bool Supports_Point_Sprites();
    static bool Supports_NPatches();
    static bool Supports_Bump_Envmap();
    static bool Supports_Bump_Envmap_Luminance();
    static bool Supports_ZBias();
    static int Get_Max_Textures_Per_Pass();
    // The device's class as the game sorts cards (W3DShaderManager::getChipset): the
    // highest pixel shader version it takes (1.1, 1.4 ...) and how many textures a pass
    // can sample, as the device reports them (unlike Get_Max_Textures_Per_Pass, without
    // the renderer's own limits). Direct3D 8 reports at most 1.4 and 8 on today's cards;
    // a renderer on a newer API answers what Direct3D 8 reported on such a card, or the
    // game would pick other detail presets (GameLOD.ini).
    static void Get_Pixel_Shader_Version(int & major, int & minor);
    static int Get_Max_Simultaneous_Textures();
    // Largest texture the device takes; max_aspect_ratio 0 = no limit.
    static void Get_Texture_Limits(unsigned & max_width, unsigned & max_height, unsigned & max_volume_extent,
                                   unsigned & max_aspect_ratio);

    static RenderDeviceState Get_Device_State();
    // True while a device exists (it may be lost); cheap, for per-draw checks.
    static bool Has_Device();
    static bool Is_Device_Ready() { return Get_Device_State() == RenderDevice_Ready; }
    // A device exists but cannot render now (lost, or waiting for its reset).
    static bool Is_Device_Unavailable()
    {
        const RenderDeviceState state = Get_Device_State();
        return state == RenderDevice_Lost || state == RenderDevice_NeedsReset;
    }

    static void Set_Gamma(float gamma, float bright, float contrast, bool calibrate = true, bool uselimit = true);

    static void Begin_Scene();
    static void End_Scene(bool flip_frame = true);
    // The post effects (rendereffect.h) on the picture drawn so far: call once per frame
    // after the 3D world, before the user interface.
    static void Apply_Post_Effects(const RenderPostEffectsDesc & effects);
    // Call before the 3D world with the same effects: starts collecting what glows (the
    // additive draws into the back buffer) for the selective bloom.
    static void Begin_Post_Effects(const RenderPostEffectsDesc & effects);
    // Soft particles (rendereffect.h): the draws that follow are billboard particles that fade
    // where they come nearer than fade_distance world units to the scene (0 = not soft).
    // Soft_Particle_Distance: the fade distance for particles of this width.
    // Are_Soft_Particles_On: the effect is on in this frame.
    static void Set_Soft_Particles(float fade_distance);
    static float Soft_Particle_Distance(float particle_size);
    static bool Are_Soft_Particles_On();
    // TheSuperHackers @feature Judgement 16/12/2026 Damage marks (damagemarks.h): the draws that follow are
    // the opaque meshes of a building with these marks (nullptr = none). meshrenderer.cpp sets and clears it.
    static void Set_Damage_Marks(const struct RenderDamageMarks * marks);
    // TheSuperHackers @performance Judgement 24/12/2026 Skins on the graphics card: the draws that follow are a
    // skin whose vertices hang on these bones (uv set 2 of the vertex holds the bone; 12 floats per
    // bone, the rows of its matrix to world space). nullptr = no skin. The bones are copied here.
    // meshrenderer.cpp sets and clears it. MAX_SKIN_BONES is the most one skin may use.
    enum { MAX_SKIN_BONES = 256 };
    static void Set_Skin_Bones(const float * bones, unsigned count);
    // TheSuperHackers @feature Judgement 16/12/2026 Glowing tracers: additive draws without a texture
    // normally do not glow (the flash of lightning over the screen); the draws that follow while this
    // is on do (line3d.cpp, additive lines). Set it back to false after the draw.
    static void Set_Glow_Untextured(bool glow);
    // TheSuperHackers @feature Judgement 17/12/2026 Dynamic lights per pixel (Grafik C1): the point lights
    // of the frame in world space for the terrain and the roads (count 0 = none: they are drawn as before,
    // with the lights in their vertex colours). Set once per frame before the world is drawn.
    static void Set_Pixel_Lights(const struct RenderPixelLight * lights, int count);
    // The terrain's normals for the lights per pixel: width * height texels of x, y, z, 0 (one per height
    // sample, the map's border included); the map index of a world position is world xy * scale + offset.
    // Kept until the next call (nullptr = none).
    static void Set_Terrain_Normals(const float * normals, int width, int height, float scale, float offset);
    // Billboard particles are drawn: while sharp particles are on, their textures are sampled with
    // a mip bias (one level sharper), so the HD levels of the effect textures show at 1080 lines.
    static void Set_Particle_Billboard(bool billboard);
    // Opaque models are drawn (DX8MeshRendererClass::Flush): while sharp models are on, their textures
    // are sampled with a mip bias, so the HD levels of the building textures show at 1080 lines.
    static void Set_Model_Mesh(bool model);
    static void Flip_To_Primary();
    static void Clear(bool clear_color, bool clear_z_stencil,
                      const Vector3 & color,
                      float dest_alpha = 0.0f, float z = 1.0f, unsigned int stencil = 0);
    static void Set_Viewport(const RenderViewport & viewport);
    static void Invalidate_Cached_Render_States();

    // A texture to render into (Set_Render_Target_With_Z). WW3D_FORMAT_UNKNOWN: the format
    // of the back buffer. Returns nullptr when the card cannot render into that format.
    static TextureClass * Create_Render_Target(int width, int height, WW3DFormat format = WW3D_FORMAT_UNKNOWN);
    static void Set_Render_Target_With_Z(TextureClass * texture, ZTextureClass * ztexture = nullptr);
    static void Set_Default_Render_Target();
    static bool Is_Render_To_Texture();

    // The screen copy: a render target texture as large as the back buffer, for the
    // screen filters (motion blur, cross-fade, black and white) and the smudges, which
    // draw the 3D view into it and then onto the screen. Create_Screen_Copy remembers
    // the render target and depth buffer that are set now (the back buffer): the copy
    // is drawn with that depth buffer and Stop_Rendering_To_Screen_Copy returns to that
    // target. nullptr when the device cannot (multisampled back buffer: a texture
    // cannot share its depth buffer). Not for nesting; does not change
    // Is_Render_To_Texture. Release_Screen_Copy frees the texture and what was kept.
    // The Direct3D 8 renderer sets stage 0 for drawing the copy when it stops (clamp,
    // linear, no mip levels), as the game did; the next draws keep that until they set
    // their own.
    static TextureClass * Create_Screen_Copy();
    static bool Start_Rendering_To_Screen_Copy(TextureClass * copy);
    static bool Stop_Rendering_To_Screen_Copy();
    static void Release_Screen_Copy(TextureClass * copy);

    // PCI vendor of the display adapter (0x10DE NVIDIA, 0x1002 ATI ...) and its driver
    // version; false when there is no device.
    static bool Get_Adapter_Info(unsigned int & vendor_id, unsigned int & device_id,
                                 unsigned long long & driver_version);

    static void Set_Shader(const ShaderClass & shader);
    static void Set_Material(const VertexMaterialClass * material);
    static void Set_Texture(unsigned stage, TextureBaseClass * texture);
    static void Apply_Render_State_Changes();
    // The deferred draw state (renderstate.h), for SortingRendererClass. Get_Render_State
    // copies it. Set_Render_State replaces it with a copy and marks all of it as changed, so
    // the next draw applies all of it; Release_Render_State lets go of what it holds
    // (buffers, material, textures). Set_Render_State and Release_Render_State go in pairs
    // around one draw.
    static void Get_Render_State(RenderStateStruct & state);
    static void Set_Render_State(const RenderStateStruct & state);
    static void Release_Render_State();
    // Whether draws reach the device (false skips them, a debugging switch; true by default).
    static bool Is_Triangle_Draw_Enabled();
    static void Enable_Triangle_Draw(bool enable);
    // Pulls the next draws towards the viewer, so a flat mark on a surface (waves, decals)
    // wins the depth test against it: bias 0 (none, the default) to 16, in the steps of
    // Direct3D 8's z bias, as Direct3D 8 drew them on the card (measured with materialtest
    // --scene zbias; AMD and NVIDIA differ: render::zbiasDepthBias / zbiasSlopeScale).
    // Stays set until set again; the shader and material do not change it.
    static void Set_Depth_Bias(unsigned int bias);
    // Alpha test reference (0..255) for the next draws, in place of the one the applied
    // shader set (0x60, with SRCBLEND_ONE_MINUS_SRC_ALPHA 0xff - 0x60, see Apply_Shader).
    // Call after Apply_Render_State_Changes. Lasts until set again or until a shader is
    // applied whose blend, colour mask or alpha test bits differ from the applied one.
    // Used by meshes faded out with an alpha override (DX8TextureCategoryClass::Render).
    static void Set_Alpha_Test_Reference(unsigned int reference);
    // Turns the blend of the applied shader (SRCBLEND_ZERO, DSTBLEND_SRC_COLOR: source x
    // destination) into source x destination + destination x source, twice the multiply.
    // Call after Apply_Render_State_Changes; lasts like Set_Alpha_Test_Reference. Only the
    // WorldBuilder object preview (DX8TextureCategoryClass::SetForceMultiply).
    static void Set_Double_Multiply_Blend();
    // How triangles are filled from now on (scene polygon mode): points at the corners,
    // the edges only, or filled (the default). Stays set until set again.
    static void Set_Fill_Mode(RenderFillMode mode);
    // Turns culling off for the next draws (D3DRS_CULLMODE NONE). Lasts until a shader is
    // applied whose bits differ from the applied one in more than the gradients and texturing
    // (that sets the culling from its bits again, DX8Wrapper::Apply_Shader). The WorldBuilder's
    // feedback shapes.
    static void Disable_Culling();
    // Turns the lighting off for the next draws (D3DRS_LIGHTING FALSE). Lasts until the next
    // vertex material is applied. The WorldBuilder's feedback shapes.
    static void Disable_Lighting();

    static void Set_Vertex_Buffer(const VertexBufferClass * vb, unsigned stream = 0);
    static void Set_Vertex_Buffer(const DynamicVBAccessClass & vba);
    static void Set_Index_Buffer(const IndexBufferClass * ib, unsigned int index_base_offset);
    static void Set_Index_Buffer(const DynamicIBAccessClass & iba, unsigned int index_base_offset);
    static void Set_Index_Buffer_Index_Offset(unsigned offset);

    static void Draw_Triangles(unsigned int buffer_type, unsigned int start_index, unsigned int polygon_count,
                               unsigned int min_vertex_index, unsigned int vertex_count);
    static void Draw_Triangles(unsigned int start_index, unsigned int polygon_count,
                               unsigned int min_vertex_index, unsigned int vertex_count);
    // Draws count points of the vertex buffer set now, from start_vertex on, without an
    // index buffer (between Begin_Point_Sprites and End_Point_Sprites as point sprites).
    static void Draw_Points(unsigned int start_vertex, unsigned int count);
    static void Draw_Strip(unsigned int start_index, unsigned int polygon_count,
                           unsigned int min_vertex_index, unsigned int vertex_count);

    // Draws vertices from memory in any vertex format (vertexformat.h), with the
    // render states that are set now. For the few places that draw a handful of
    // vertices without a vertex buffer (screen quads, debug lines).
    static void Draw_User_Primitives(RenderPrimitive type, unsigned int primitive_count,
                                     RenderVertexFormat format, const void * vertices, unsigned int stride);

    // Effects (rendereffect.h). Each call draws with everything its effect needs and
    // takes the camera's view and projection as they are set.

    // Water: indexed triangles from the dynamic buffers, placed in the world as they are
    // (counts as in Draw_Triangles).
    static void Draw_Water(const RenderWaterDesc & water, const DynamicVBAccessClass & vertices,
                           const DynamicIBAccessClass & indices, unsigned int start_index,
                           unsigned int polygon_count, unsigned int min_vertex_index, unsigned int vertex_count);
    // The water grid: an indexed triangle strip from its own buffers, placed by world.
    static void Draw_Water_Grid(const RenderWaterDesc & water, const Matrix3D & world,
                                const VertexBufferClass * vertices, const IndexBufferClass * indices,
                                unsigned int polygon_count, unsigned int vertex_count);

    // Layers on W3D materials (rendereffect.h). Set after the material, shader and
    // textures of the draws they are for (and Apply_Render_State_Changes); they last for
    // the draws until their end.
    //
    // The shroud pass on stage 0, for the draws until End_Shroud(0). It sets the prelit
    // material, the shroud on stage 0 and the shader of the pass itself. debug_alpha:
    // blended by the shroud's alpha (debug builds with fog of war).
    static void Begin_Shroud_Pass(const RenderProjectedLayer & shroud, bool debug_alpha);
    // The shroud layer on a stage above 0, until End_Shroud(stage). It sets the prelit
    // material as the game did (its only user, the shore waves, draws with it anyway).
    static void Set_Shroud_Layer(unsigned stage, const RenderProjectedLayer & shroud);
    static void End_Shroud(unsigned stage);
    // The shroud colour layer: stays until the next draws set their stage states again.
    static void Set_Shroud_Colour_Layer(unsigned stage, const RenderProjectedLayer & shroud);
    static void Set_Cloud_Layer(unsigned stage, const RenderProjectedLayer & clouds);
    static void End_Cloud_Layer(unsigned stage);
    // The mask pass on stage 0, for the draws until End_Mask_Pass. Sets the prelit
    // material, the mask on stage 0 and the shader of the pass itself.
    static void Begin_Mask_Pass(const RenderProjectedLayer & mask);
    static void End_Mask_Pass();

    // The terrain (rendereffect.h) for the draws until End_Terrain, over the material and
    // shader set before (applied here). End_Terrain leaves the stages it used empty.
    static void Begin_Terrain(const RenderTerrainDesc & terrain);
    static void End_Terrain();
    // The flat terrain, also ended with End_Terrain.
    static void Begin_Flat_Terrain(const RenderFlatTerrainDesc & terrain);
    // The roads (rendereffect.h) for the draws until End_Road, over the material and
    // shader set before (applied here).
    static void Begin_Road(const RenderRoadDesc & road);
    static void End_Road();
    // The scorch marks (rendereffect.h) for the next draw: sets W3D's alpha shader and the
    // texture and applies them. There is no end.
    static void Begin_Scorches(const RenderScorchDesc & scorches);
    // After the terrain, roads, bridges and scorch marks were drawn: stage 0 and 1 back
    // to W3D's defaults (texture * diffuse, wrap, uv set 0, untransformed), blending off.
    // all_stages (MultiPassTerrain = No in GameData.ini; the game's has Yes) also turns off all
    // 8 stages, empties them and sets each stage to its own uv set.
    static void Reset_Terrain_Stages(bool all_stages);

    // Screen filters (rendereffect.h): each draws the screen copy over the view and sets
    // everything it needs; afterwards the cached render states are invalid (the next
    // draw sets its own).
    static void Draw_Monochrome(const RenderMonochromeDesc & filter);
    static void Draw_Cross_Fade(const RenderCrossFadeDesc & filter);
    static void Draw_Motion_Blur(const RenderMotionBlurDesc & filter);
    // Writes only the alpha of the rectangle (soft water edges, before drawing into the
    // screen copy without clearing it).
    static void Fill_Screen_Alpha(const RenderScreenQuad & quad);
    // Soft water edges, the shore tiles of the terrain (BaseHeightMap): the draws until
    // End_Water_Edge_Alpha write only the target's alpha (how much of the ground the water
    // lets through at the shore), stage 0 with texture coordinate set 0.
    // End_Water_Edge_Alpha writes colour without alpha again (Write_Colour_Without_Alpha).
    static void Begin_Water_Edge_Alpha();
    static void End_Water_Edge_Alpha();
    // The next draws write colour but leave the target's alpha alone, so the soft water edge
    // keeps the alpha written for it (the terrain). Stays set until set again.
    static void Write_Colour_Without_Alpha();
    // The script fade (rendereffect.h) with the index and vertex buffer set (counts as in
    // Draw_Triangles).
    static void Draw_Screen_Fade(RenderScreenFade fade, unsigned int start_index,
        unsigned int polygon_count, unsigned int min_vertex_index, unsigned int vertex_count);
    // Point sprites (rendereffect.h) for the Draw_Points until End_Point_Sprites. Not for
    // nesting.
    static void Begin_Point_Sprites(const RenderPointSpriteDesc & sprites);
    static void End_Point_Sprites();
    // Grey 2D image (rendereffect.h) with the index and vertex buffer, material, texture
    // and transforms set (counts as in Draw_Triangles). Sets its own shader; afterwards
    // the shader is set anew by the next draw.
    static void Draw_Grayscale_2D(unsigned int start_index, unsigned int polygon_count,
        unsigned int min_vertex_index, unsigned int vertex_count);
    // Smudges (rendereffect.h) for the draws until End_Smudges, copy = the texture the back
    // buffer was copied into. Sets the shader, material and texture of stage 0. Not for nesting.
    static void Begin_Smudges(TextureClass * copy);
    static void End_Smudges();
    // Effects of energy (rendereffect.h), each with a shader of its own, for the draws until End_Energy.
    // Sets the shader, material and texture of stage 0. Not for nesting.
    enum class EnergyEffect
    {
        Shield, // W3DShieldFx
        Rail,   // W3DRailFx
        Dome,   // W3DDomeFx
        Ground, // W3DGroundFx
        Lightning, // W3DLightningFx
        Count
    };
    static void Begin_Energy(EnergyEffect effect);
    static void End_Energy();
    // Terrain particles (rendereffect.h): Begin_Terrain_Particles after the shader, material
    // and texture of stage 0 are set (only with a texture); then the draws;
    // End_Terrain_Particles with the same texture. Not for nesting.
    static void Begin_Terrain_Particles();
    static void End_Terrain_Particles(TextureClass * texture);
    // Trees (rendereffect.h). Create_Tree_Shader makes the tree shader (0 if the device
    // cannot), released with Release_Vertex_Shader. Begin_Trees after the shader and the
    // textures of stage 0 and 1 are set; then per buffer Set_Index_Buffer, Set_Vertex_Buffer
    // and Draw_Trees; End_Trees. tree_shader may be 0 (fixed pipeline). Not for nesting.
    static RenderVertexShader Create_Tree_Shader();
    static void Begin_Trees(RenderVertexShader tree_shader, const RenderTreeDesc & trees);
    static void Draw_Trees(RenderVertexShader tree_shader, unsigned int polygon_count, unsigned int vertex_count);
    static void End_Trees();

    // A pass of the 3D scene (rendereffect.h) for the draws until End_Scene_Pass, which
    // must be given the same description. Not for nesting.
    static void Begin_Scene_Pass(const RenderScenePassDesc & pass);
    static void End_Scene_Pass(const RenderScenePassDesc & pass);
    // Colours of the wireframe view (rendereffect.h): the terrain draws itself in grey
    // between Begin_Wireframe_Terrain and End_Wireframe_Terrain; the end sets the green of
    // everything drawn after it.
    static void Begin_Wireframe_Terrain();
    static void End_Wireframe_Terrain();

    // The stencil test (rendereffect.h) for the next draws: Set_Stencil turns it on with
    // the given settings, Disable_Stencil turns it off.
    static void Set_Stencil(const RenderStencilDesc & stencil);
    static void Disable_Stencil();
    // The colour of units behind buildings (rendereffect.h).
    static void Draw_Occluded_Colour(const RenderOccludedColourDesc & fill);

    // Volume shadows (rendereffect.h): Begin_Shadow_Volumes, the front face draws,
    // Set_Shadow_Volume_Back_Faces, the back face draws, End_Shadow_Volumes. Not for nesting.
    static void Begin_Shadow_Volumes(const RenderShadowVolumeDesc & volumes);
    static void Set_Shadow_Volume_Back_Faces();
    static void End_Shadow_Volumes();
    // The shadow rectangle over the counted stencil (rendereffect.h).
    static void Draw_Shadow_Fill(const RenderShadowFillDesc & fill);
    // Shadow maps (rendereffect.h, Grafik C2): Shadow_Maps_Available says whether this renderer
    // draws them. Begin_Shadow_Map; for each layer Begin_Shadow_Map_Layer and Draw_Shadow_Caster
    // for each of its casters; End_Shadow_Map. Not for nesting. Begin_Shadow_Map returns false if
    // there are no maps (then nothing else); Begin_Shadow_Map_Layer false if that map could not be
    // made (then no Draw for it, End_Shadow_Map still).
    static bool Shadow_Maps_Available();
    static bool Begin_Shadow_Map(const RenderShadowMapDesc & map);
    static bool Begin_Shadow_Map_Layer(int layer);
    static void Draw_Shadow_Caster(const RenderShadowCaster & caster);
    static void End_Shadow_Map(const RenderShadowMapResolveDesc & resolve);
    static void Forget_Shadow_Caster(const void * key);
    // Ambient occlusion (rendereffect.h, Grafik C3), after the opaque objects, before water and
    // particles. Draws once a frame (between Begin_Post_Effects and Apply_Post_Effects) and only
    // into the back buffer; otherwise nothing.
    static void Draw_Ambient_Occlusion(const RenderAmbientOcclusionDesc & occlusion);
    // Texture shadows on the terrain (rendereffect.h): for the terrain draws until
    // End_Projected_Shadow. Not for nesting.
    static void Begin_Projected_Shadow();
    static void End_Projected_Shadow();

    // Copies a rectangle of the current render target into buf (its own format, rows
    // packed), at most buf_size bytes. Returns the bytes copied, 0 on failure.
    // Slow (waits for the GPU): for one-time hardware tests only.
    static int Read_Render_Target_Rect(int x, int y, int width, int height, void * buf, int buf_size);

    // The cursor image the display draws over the frame (mouse cursor mode "DX8").
    // Show_Device_Cursor returns false when there is no device.
    static bool Show_Device_Cursor(bool show);
    static void Set_Device_Cursor_Image(int hot_spot_x, int hot_spot_y, SurfaceClass * image);
    // Moves the image at once (full screen; in a window it follows the system cursor).
    static void Set_Device_Cursor_Position(int x, int y);

    // Pixel shaders written for the game (water, terrain effects). The Direct3D 11
    // renderer uses the HLSL shader called name (compiled at build time); the Direct3D 8
    // renderer creates d3d8_code (ps.1.x token code). Returns 0 when the device cannot
    // create it: the caller then draws with the texture stages alone.
    static RenderPixelShader Create_Pixel_Shader(const char * name, const unsigned long * d3d8_code);
    static void Release_Pixel_Shader(RenderPixelShader shader);
    // 0 = no pixel shader (the texture stage states decide the colour).
    static void Set_Pixel_Shader(RenderPixelShader shader);
    static void Set_Pixel_Shader_Constant(unsigned reg, const float * values, unsigned count);
    // Binds a texture to a stage at once, without its own filter and address settings
    // (stages a pixel shader reads: the caller sets their sampler states). nullptr unbinds.
    static void Bind_Texture(unsigned stage, TextureBaseClass * texture);

    // Vertex shaders of the game. Set_Vertex_Shader takes effect at once and lasts until
    // the next Set_Vertex_Shader or Set_Vertex_Buffer, so call it after Set_Vertex_Buffer
    // and Apply_Render_State_Changes. 0 = the fixed pipeline with the vertex format of the
    // vertex buffer set now; the next Set_Vertex_Buffer brings the format of its buffer.
    // name as in Create_Pixel_Shader; declaration and d3d8_code are the Direct3D 8
    // vertex declaration and vs.1.x token code, usage its D3DUSAGE flags. 0 on failure.
    static RenderVertexShader Create_Vertex_Shader(const char * name, const unsigned long * declaration,
                                                   const unsigned long * d3d8_code, unsigned long usage);
    static void Release_Vertex_Shader(RenderVertexShader shader);
    static void Set_Vertex_Shader(RenderVertexShader shader);
    static void Set_Vertex_Shader_Constant(unsigned reg, const float * values, unsigned count);

    static void Set_Transform(RenderTransform transform, const Matrix4x4 & m);
    static void Set_Transform(RenderTransform transform, const Matrix3D & m);
    static void Get_Transform(RenderTransform transform, Matrix4x4 & m);
    // World or view: sets the device at once, past the deferred draw state, which keeps its
    // own matrix (Set_Transform and Get_Transform do not see this one). The sorted draws
    // (SortingRendererClass) set theirs this way.
    static void Set_Transform_Now(RenderTransform transform, const Matrix4x4 & m);
    static void Set_World_Identity();
    static void Set_View_Identity();
    static void Set_Projection_Transform_With_Z_Bias(const Matrix4x4 & matrix, float znear, float zfar);

    static void Set_Ambient(const Vector3 & color);
    static void Set_Light_Environment(LightEnvironmentClass * light_env);
    // Lights 0..3 for the lit materials (VertexMaterialClass::Get_Lighting); like the
    // material, they take effect with the next draw.
    static void Set_Light(unsigned index, const RenderLightDesc & light);
    static void Clear_Light(unsigned index);
    // Renormalize the normals before lighting: for objects drawn with a scale.
    static void Set_Normalize_Normals(bool enable);
    static void Set_Fog(bool enable, const Vector3 & color, float start, float end);

    // Vertex and index buffers. format: vertex format of the vertices (vertexformat.h); index
    // buffers hold 16-bit indices. usage: RenderBufferUsage flags. Returns nullptr when
    // the buffer cannot be created; with last_attempt the failure is reported as an error
    // (the caller frees memory first and tries again, see Discard_Managed_Resources).
    static RenderBuffer Create_Vertex_Buffer(unsigned size_bytes, RenderVertexFormat format, unsigned usage, bool last_attempt);
    static RenderBuffer Create_Index_Buffer(unsigned size_bytes, unsigned usage, bool last_attempt);
    static void Release_Buffer(RenderBuffer buffer);
    // Locks size_bytes from offset (0, 0 = the whole buffer). nullptr if the lock fails.
    static void * Lock_Buffer(RenderBuffer buffer, unsigned offset, unsigned size_bytes, RenderLockFlags flags);
    static void Unlock_Buffer(RenderBuffer buffer);
    // Frees what the backend keeps of managed resources, so a failed creation can be retried.
    static void Discard_Managed_Resources();

    // Surfaces (SurfaceClass): system memory images and texture levels. A handle holds one
    // reference; Add_Ref_Surface / Release_Surface count them.
    static RenderSurface Create_Surface(unsigned width, unsigned height, WW3DFormat format);
    static RenderSurface Create_Surface_From_File(const char * filename);
    static void Add_Ref_Surface(RenderSurface surface);
    static void Release_Surface(RenderSurface surface);
    static void Get_Surface_Description(RenderSurface surface, unsigned & width, unsigned & height, WW3DFormat & format);
    // Locks rect (nullptr = all). flags: 0 or RenderLock_ReadOnly. Returns the bits of the
    // top left pixel and the pitch in bytes; nullptr and pitch 0 if the lock fails.
    static void * Lock_Surface(RenderSurface surface, const RenderRect * rect, RenderLockFlags flags, int * pitch);
    static void Unlock_Surface(RenderSurface surface);
    // Copies count rects of src to the points in dst without conversion (formats must
    // match). count 0 = the whole surface to (0,0).
    static void Copy_Surface_Rects(RenderSurface src, const RenderRect * rects, unsigned count,
                                   RenderSurface dst, const RenderPoint * points);
    // Copies src_rect of src into dst_rect of dst, converting the format and scaling.
    static void Load_Surface(RenderSurface dst, const RenderRect & dst_rect,
                             RenderSurface src, const RenderRect & src_rect, RenderSurfaceFilter filter);

    // Textures (TextureClass and its kinds). A handle holds one reference. mip_level_count is
    // a MipCountType (0 = all levels). nullptr if the texture cannot be created.
    static RenderTexture Create_Texture(unsigned width, unsigned height, WW3DFormat format, unsigned mip_level_count,
                                        RenderTexturePool pool, bool render_target);
    static RenderTexture Create_Texture_From_Surface(RenderSurface surface, unsigned mip_level_count);
    static RenderTexture Create_Depth_Texture(unsigned width, unsigned height, WW3DZFormat format,
                                              unsigned mip_level_count, RenderTexturePool pool);
    static RenderTexture Create_Cube_Texture(unsigned width, unsigned height, WW3DFormat format,
                                             unsigned mip_level_count, RenderTexturePool pool, bool render_target);
    static RenderTexture Create_Volume_Texture(unsigned width, unsigned height, unsigned depth, WW3DFormat format,
                                               unsigned mip_level_count, RenderTexturePool pool);
    static void Add_Ref_Texture(RenderTexture texture);
    static void Release_Texture(RenderTexture texture);
    static unsigned Get_Texture_Level_Count(RenderTexture texture);
    static void Get_Texture_Level_Description(RenderTexture texture, unsigned level, RenderTextureLevelDescription & desc);
    // A mip level of a 2D or depth texture as a surface (one reference for the caller).
    static RenderSurface Get_Texture_Surface(RenderTexture texture, unsigned level);
    // Locks a whole mip level. face: cube face (0..5, D3DCUBEMAP_FACES order), 0 for other
    // kinds. slice_pitch: volume textures, may be nullptr otherwise.
    static void * Lock_Texture_Level(RenderTexture texture, unsigned face, unsigned level, RenderLockFlags flags,
                                     int * pitch, int * slice_pitch = nullptr);
    static void Unlock_Texture_Level(RenderTexture texture, unsigned face, unsigned level);
    // Copies a system memory texture into a default pool texture of the same size and kind.
    static void Update_Texture(RenderTexture src, RenderTexture dst);
    // Rebuilds all mip levels from the top one (box filter).
    static void Generate_Mip_Levels(RenderTexture texture);
    static void Set_Texture_LOD(RenderTexture texture, unsigned lod);
    static unsigned Get_Texture_Priority(RenderTexture texture);
    static unsigned Set_Texture_Priority(RenderTexture texture, unsigned priority);
    // Binds a texture handle to a stage (nullptr unbinds); see Bind_Texture.
    static void Bind_Texture_Handle(unsigned stage, RenderTexture texture);

    // Texture filters. Set_Texture_Filter_Mode decides what FILTER_TYPE_BEST and
    // FILTER_TYPE_DEFAULT mean (the TextureFilter option, NONE..ANISOTROPIC; ANISOTROPIC
    // also sets the level), Set_Max_Anisotropy the level of anisotropic filtering
    // (AnisotropyLevel option). Both need the device. Apply_Texture_Filter sets the
    // filter and address settings of a texture on its stage at once.
    static void Set_Texture_Filter_Mode(TextureFilterClass::TextureFilterMode mode,
                                        TextureFilterClass::AnisotropicFilterMode anisotropy);
    static void Set_Max_Anisotropy(TextureFilterClass::AnisotropicFilterMode anisotropy);
    static void Apply_Texture_Filter(unsigned stage, const TextureFilterClass & filter);
};
