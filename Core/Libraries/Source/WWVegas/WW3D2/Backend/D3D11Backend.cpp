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

// Direct3D 11 definition of the Renderer methods (WW3D2/Renderer.h), on the RHI
// (core_rhi) and the Direct3D 8 resource behaviour of core_render.
//
// What is done here so far: the device list (one device per monitor output, as Direct3D 8
// lists them), the device with its swap chain and depth buffer, clearing and presenting,
// the device questions (answered as Direct3D 8 answered them on the measured card), the
// deferred draw state (renderstate.h) with the reference counting of Direct3D 8's, and the
// resources: buffers, surfaces and textures (core_render), render targets, the screen copy,
// the back buffer as a surface and reading the render target back.
// Everything else reports itself once in the log the first time it is called (see
// Report_Missing) and does nothing; the plan (Plan/DirectX11.md, Weg Schritt 6) says which
// step brings it.
//
// The log: the file in the environment variable ZH_D3D11_LOG, else the debugger output.

#include "WW3D2/Renderer.h"

#include "RHI/RHI.h"
#include "Render/BufferResource.h"
#include "Render/DeviceResources.h"
#include "Render/GammaRamp.h"
#include "Render/PostEffects.h"
#include "Render/ScaledCopy.h"
#include "Render/ShadowMap.h"
#include "Render/AmbientOcclusion.h"
#include "Render/TextureResource.h"
#include "Render/VertexFormat.h"
#include "Render/W3DEffects.h"
#include "Render/W3DMaterial.h"

#include "WW3D2/devicesubsystems.h"
#include "WW3D2/indexbuffer.h"
#include "WW3D2/vertexbuffer.h"
#include "WW3D2/lightenvironment.h"
#include "WW3D2/mapper.h"
#include "WW3D2/sortingrenderer.h"
#include "WW3D2/rddesc.h"
#include "WW3D2/render2d.h"
#include "WW3D2/rendereffect.h"
#include "WW3D2/renderstate.h"
#include "WW3D2/renderwindow.h"
#include "WW3D2/shader.h"
#include "WW3D2/surfaceclass.h"
#include "WW3D2/texture.h"
#include "WW3D2/textureloader.h"
#include "WW3D2/vertexformat.h"
#include "WW3D2/vertmaterial.h"
#include "WW3D2/ww3d.h"
#include "WWDebug/wwdebug.h"
#include "WWLib/thread.h"
#include "Lib/BaseType.h"
#include "WWMath/matrix3d.h"
#include "WWMath/matrix4.h"
#include "WWMath/rect.h"
#include "WWMath/vector3.h"
#include "WW3D2/packedcolor.h"
#include "WW3D2/damagemarks.h"

#include <windows.h>
#include <dxgi.h>

#include <float.h>

#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <bit>
#include <cstring>
#include <map>
#include <unordered_map>
#include <memory>
#include <string>
#include <utility>
#include <vector>

//-----------------------------------------------------------------------------
// The log
//-----------------------------------------------------------------------------

static FILE * LogFile = nullptr;
static bool LogOpened = false;

static void Backend_Log(const char * format, ...)
{
    char line[1024];
    va_list args;
    va_start(args, format);
    vsnprintf(line, sizeof(line), format, args);
    va_end(args);

    if (!LogOpened)
    {
        LogOpened = true;
        const char * path = getenv("ZH_D3D11_LOG");
        if (path != nullptr && path[0] != '\0')
        {
            LogFile = fopen(path, "w");
        }
    }
    if (LogFile != nullptr)
    {
        fprintf(LogFile, "%s\n", line);
        fflush(LogFile);
    }
    OutputDebugStringA("D3D11Backend: ");
    OutputDebugStringA(line);
    OutputDebugStringA("\n");
}

// Reports a part this backend does not do yet, the first time it is called.
#define Report_Missing(what) \
    do { \
        static bool reported = false; \
        if (!reported) { \
            reported = true; \
            Backend_Log("missing: %s (%s)", what, __FUNCTION__); \
        } \
    } while (0)

//-----------------------------------------------------------------------------
// What Direct3D 8 reported, measured on Windows 10 (AMD Radeon RX 9060 XT, 2026-12-08).
// The game takes its decisions from these answers (detail presets, texture formats, card
// class), so the Direct3D 11 renderer gives the same ones (Renderer.h,
// Get_Pixel_Shader_Version).
//-----------------------------------------------------------------------------

static const unsigned MEASURED_MAX_TEXTURE_SIZE = 16384;
static const unsigned MEASURED_MAX_VOLUME_EXTENT = 8192;
static const unsigned MEASURED_MAX_TEXTURE_ASPECT_RATIO = 8192;
static const int MEASURED_MAX_SIMULTANEOUS_TEXTURES = 8;
static const int MEASURED_PIXEL_SHADER_MAJOR = 1;
static const int MEASURED_PIXEL_SHADER_MINOR = 4;

// CheckDeviceFormat for textures (display format X8R8G8B8): R8G8B8, R3G3B2, A8R3G3B2,
// X4R4G4B4, A8P8, P8 and L6V5U5 were refused, the others the engine knows were taken.
static bool Measured_Texture_Format(WW3DFormat format)
{
    switch (format)
    {
    case WW3D_FORMAT_A8R8G8B8:
    case WW3D_FORMAT_X8R8G8B8:
    case WW3D_FORMAT_R5G6B5:
    case WW3D_FORMAT_X1R5G5B5:
    case WW3D_FORMAT_A1R5G5B5:
    case WW3D_FORMAT_A4R4G4B4:
    case WW3D_FORMAT_A8:
    case WW3D_FORMAT_L8:
    case WW3D_FORMAT_A8L8:
    case WW3D_FORMAT_A4L4:
    case WW3D_FORMAT_U8V8:
    case WW3D_FORMAT_X8L8V8U8:
    case WW3D_FORMAT_DXT1:
    case WW3D_FORMAT_DXT2:
    case WW3D_FORMAT_DXT3:
    case WW3D_FORMAT_DXT4:
    case WW3D_FORMAT_DXT5:
        return true;
    default:
        return false;
    }
}

//-----------------------------------------------------------------------------
// The state of the backend
//-----------------------------------------------------------------------------

// The bits of RenderChanged, as DX8Wrapper's: Set_Render_State sets all of them (identity
// bits included, so Get_Transform then gives the identity, as on Direct3D 8).
enum
{
    WORLD_CHANGED = 1 << 0,
    VIEW_CHANGED = 1 << 1,
    LIGHT0_CHANGED = 1 << 2,
    LIGHTS_CHANGED = LIGHT0_CHANGED * 0xf,
    TEXTURE0_CHANGED = 1 << 6,
    MATERIAL_CHANGED = 1 << 14,
    SHADER_CHANGED = 1 << 15,
    VERTEX_BUFFER_CHANGED = 1 << 16,
    INDEX_BUFFER_CHANGED = 1 << 17,
    WORLD_IDENTITY = 1 << 18,
    VIEW_IDENTITY = 1 << 19,
};

// One render device: an output (monitor) of an adapter, the way Direct3D 8 counts them.
struct DeviceEntry
{
    unsigned adapter = 0;
    unsigned output = 0;
    RECT desktop = {};
    std::string name;           // the adapter's description
    std::string driver_version; // a.b.c.d, empty when DXGI does not say
    std::vector<std::pair<int, int>> modes; // width, height in DXGI order, each once
};

// The resolution before Set_Render_Device, as DX8Wrapper's.
static const int DEFAULT_RESOLUTION_WIDTH = 640;
static const int DEFAULT_RESOLUTION_HEIGHT = 480;
static const int DEFAULT_BIT_DEPTH = 32;

static bool Initialized = false;
static bool Lite = false;
static HWND Window = nullptr;
static unsigned MainThreadID = 0;
static RenderCleanupHook * CleanupHook = nullptr;

static DynamicVectorClass<StringClass> DeviceNames;
static DynamicVectorClass<RenderDeviceDescClass> DeviceDescs;
static std::vector<DeviceEntry> Devices;
static int CurRenderDevice = -1;

static int ResolutionWidth = DEFAULT_RESOLUTION_WIDTH;
static int ResolutionHeight = DEFAULT_RESOLUTION_HEIGHT;
static int BitDepth = DEFAULT_BIT_DEPTH;
static bool IsWindowed = false;
static int TextureBitDepth = 16;
static int MultisampleCount = 0;
static unsigned long FrameCount = 0;

static std::unique_ptr<rhi::Device> Device;
static std::unique_ptr<rhi::Texture> DepthBuffer;
// With multisampling (the AntiAliasing option) the back buffer of the draws: Direct3D 8's
// back buffer was multisampled. It is resolved into the swap chain's at the end of the frame
// and before the back buffer is read. nullptr without multisampling.
static std::unique_ptr<rhi::Texture> MultisampleColor;
// With a gamma ramp in full screen (Set_Gamma) the picture the game draws and reads: the ramp
// goes on it into the swap chain's back buffer at the end of the frame, as Direct3D 8's ramp
// went on it in the display (GammaRamp.h). nullptr otherwise: the swap chain's back buffer.
static std::unique_ptr<rhi::Texture> GammaPicture;
static std::unique_ptr<render::GammaRamp> Gamma;
static std::unique_ptr<render::ScaledCopy> ProfilerImage; // Copy_Back_Buffer_Scaled, made on first use
static std::unique_ptr<rhi::Texture> ProfilerPicture;     // its copy of the swap chain's buffer, made on first use
// The post effects (Apply_Post_Effects), made on first use, and the copy of the picture they
// read, the back buffer's size.
static std::unique_ptr<render::PostEffects> Post;
static std::unique_ptr<rhi::Texture> PostPicture;
static float SurfaceDetail[4] = {};    // relief, gloss of the sun, of the sky (Begin_Post_Effects); relief 0 = off
static float NightWindows = 0.0f;      // strength of lit windows and lamps at night, 0 = off
static int ObjectNightLights = 0;      // of the object drawn (LightEnvironmentClass::Get_Night_Lights)
static std::unique_ptr<rhi::Buffer> SurfaceConstants[3]; // b9 [NightLight]
enum NightLight { NightNone, NightPanes, NightPainted }; // lit panes and painted windows, or only the painted ones
static bool OcclusionPending = false; // Draw_Ambient_Occlusion: not drawn yet this frame
static bool PostFailed = false;
// Selective glow: between Begin_Post_Effects and Apply_Post_Effects the additive draws into
// the back buffer write GlowSource too (as the back buffer target: same size and samples;
// RGBA16F, so that what they add up may go above 1). GlowResolved: its resolve when
// multisampled. GlowBound: GlowSource is bound as the second target now.
static std::unique_ptr<rhi::Texture> GlowSource;
static std::unique_ptr<rhi::Texture> GlowResolved;
static bool GlowCapture = false;
static bool GlowBound = false;
// Soft particles: between Begin_Post_Effects and Apply_Post_Effects (SoftOn) the draws of
// billboard particles read SoftDepth, a copy of the back buffer's depth buffer made before the
// first of them in a frame (SoftDepthFrame). SoftConstants: their constants (b3), SoftNone: the
// same with the effect off for the other draws. SoftBound: what b3 holds now.
// Ground detail (Begin_Terrain, Terrain.hlsl): on between Begin_Post_Effects and Apply_Post_Effects.
static bool GroundDetailOn = false;
static bool SoftOn = false;
static float SoftDistance = 8.0f;
// Sharp particles (Aufgabe 44): mip bias of billboard particle textures, 0 = off.
static float ParticleMipBias = 0.0f;
static float ModelMipBias = 0.0f;
static std::unique_ptr<rhi::Texture> SoftDepth;
static unsigned long SoftDepthFrame = ~0ul;
static std::unique_ptr<rhi::Buffer> SoftConstants;
static std::unique_ptr<rhi::Buffer> SoftNone;
static const rhi::Buffer * SoftBound = nullptr;
// Damage marks (damagemarks.h, Plan/Grafik-Gesamtplan D1): the marks of the building whose opaque
// meshes are drawn now (Set_Damage_Marks, meshrenderer.cpp), else none. DamageConstants: their
// constants (b4), DamageNone: all zero for every other draw. DamageBound: what b4 holds now.
static const RenderDamageMarks * DamageMarksNow = nullptr;
// Additive draws without a texture glow only while this is on (Renderer::Set_Glow_Untextured).
static bool GlowUntextured = false;
static std::unique_ptr<rhi::Buffer> DamageConstants;
static std::unique_ptr<rhi::Buffer> DamageNone;
static const rhi::Buffer * DamageBound = nullptr;
// Skins (Set_Skin_Bones, meshrenderer.cpp): the bones of the figure drawn now (b8 of the vertex
// shader), SkinNone: all zero for every other draw. SkinBound: what b8 holds now.
static bool SkinNow = false;
static std::unique_ptr<rhi::Buffer> SkinConstants;
static std::unique_ptr<rhi::Buffer> SkinNone;
static const rhi::Buffer * SkinBound = nullptr;
// Dynamic lights per pixel (Plan/Licht-pro-Pixel.md, Grafik C1): the lights of the frame and the
// terrain's normals (Set_Pixel_Lights, Set_Terrain_Normals). The terrain and the roads take the
// lit shader variant while there are lights and normals (Pixel_Lights_Active); else they are
// drawn as before. The normals are kept on the CPU too: the texture is made again after a reset.
static render::PixelLightConstants PixelLightFrame = {};
static bool PixelLightsChanged = false;
static std::unique_ptr<rhi::Buffer> PixelLightBuffer;
static std::vector<float> TerrainNormalData;
static int TerrainNormalWidth = 0;
static int TerrainNormalHeight = 0;
static std::unique_ptr<rhi::Texture> TerrainNormalMap;
// Units and buildings (stage 2): the light environment of the mesh being drawn asks for the lights
// per pixel (LightEnvironmentClass::Get_Pixel_Lights); camera to world of the lit draws (b6).
static bool ObjectPixelLights = false;
static std::unique_ptr<rhi::Buffer> PixelLightViewBuffer;
static render::PixelLightViewConstants PixelLightViewNow = {};
static bool PixelLightViewSet = false;
static bool GammaSet = false;
static uint16_t GammaValues[256];
static render::TextureFormatSupport FormatSupport;

static RenderViewport Viewport = {};

// The render target as the game set it (DX8Wrapper's CurrentRenderTarget, IsRenderToTexture):
// nullptr = the back buffer. TargetDepth is its own depth texture, nullptr = the back buffer's.
static render::Texture * TargetTexture = nullptr;
static render::Texture * TargetDepth = nullptr;
static bool RenderToTexture = false;

// What the device draws into now (Direct3D 8's current render target and depth buffer).
// width, height: the size the game draws into. proxied: a texture smaller than the back
// buffer that shares the back buffer's depth buffer; it is drawn through Proxy (see
// Bind_Texture_Target).
struct BoundTarget
{
    rhi::Texture * color = nullptr;   // nullptr = the back buffer
    rhi::Texture * depth = nullptr;
    uint32_t format = 0;              // D3DFORMAT of what is drawn into
    unsigned width = 0;
    unsigned height = 0;
    render::Texture * proxied = nullptr;
    // The texture drawn into, with a reference while it is bound: Direct3D 8's device held
    // its render target, so a texture the game lets go of stays alive while bound (a refused
    // target leaves the one before bound).
    render::Texture * texture = nullptr;
};
static BoundTarget Bound;
static std::unique_ptr<rhi::Texture> Proxy;

// The screen copy (Create_Screen_Copy): set while the copy exists. When the rendering into
// it stops, the game's own target is bound again (Rebind_Game_Target).
static bool ScreenCopyReady = false;

// The back buffer as a surface (Get_Back_Buffer): an image of the back buffer's size,
// filled from the back buffer whenever it is read.
static render::Surface * BackBufferSurface = nullptr;

// The deferred draw state.
static RenderStateStruct RenderState;
static unsigned RenderChanged = 0;
static bool TriangleDrawEnabled = true;
static LightEnvironmentClass * LightEnvironment = nullptr;
static uint32_t Ambient = 0;
static bool FogEnable = false;
static uint32_t FogColor = 0;
static float FogStart = 0.0f;
static float FogEnd = 0.0f;
static bool NormalizeNormals = false;
static unsigned DepthBias = 0;
static RenderFillMode FillMode = RenderFill_Solid;
static Matrix4x4 Projection(true);
static float ZNear = 0.0f;
static float ZFar = 0.0f;

// What the device holds for the draws. Direct3D 8 is a state machine: Apply_Render_State_Changes
// moves the parts of the deferred draw state that changed onto the device, Apply_Shader only the
// states whose ShaderClass bits changed, and some calls set device states directly
// (Set_Depth_Bias, Set_Alpha_Test_Reference, Set_Double_Multiply_Blend, Set_Transform_Now).
// What the device holds stays until something sets it again, across draws and frames, and
// every draw draws with all of it. DrawDevice is that device state in the terms of the material
// shader (W3DMaterial); it changes exactly where the Direct3D 8 renderer changed the device
// (DX8Wrapper::Apply_Render_State_Changes, Apply_Shader, Apply_Vertex_Material,
// Apply_Texture_Mapping, Apply_Texture_Filter). The values that are set directly and nowhere
// else (ambient, fog range, normalisation, depth bias, fill mode, projection, viewport) are
// the plain statics above. Start values: those of a new Direct3D 8 device, then
// Set_Default_Global_Render_States (Reset_Draw_Device).

// Texture filters as the device takes them (D3DTEXF_*).
enum class TexFilter : uint8_t { None, Point, Linear, Anisotropic };

struct DeviceStage
{
    // The texture of the stage, with a reference (the Direct3D 8 device held its textures).
    render::Texture * texture = nullptr;
    TexFilter minFilter = TexFilter::Point;
    TexFilter magFilter = TexFilter::Point;
    TexFilter mipFilter = TexFilter::None;
    // ADDRESSU, ADDRESSV (wrap, clamp, border) and BORDERCOLOR (ARGB).
    rhi::AddressMode addressU = rhi::AddressMode::Wrap;
    rhi::AddressMode addressV = rhi::AddressMode::Wrap;
    uint32_t borderColor = 0;
    unsigned maxAnisotropy = 1;
    // Texture coordinates: TEXCOORDINDEX and TEXTURETRANSFORMFLAGS with the texture matrix,
    // in W3D terms (a disabled transform is the identity on the vertex uv set).
    render::TextureMapping mapping;
    float bumpMatrix[4] = { 1, 0, 0, 1 }; // BUMPENVMAT00, 01, 10, 11
};

// A vertex or index buffer of the backend (RenderBuffer): a core_render BufferResource, with
// the behaviour of a Direct3D 8 buffer (static ones written now and then, dynamic ones as a ring).
struct BufferObject
{
    std::unique_ptr<render::BufferResource> resource;
};

static BufferObject * Buffer_Of(RenderBuffer buffer)
{
    return reinterpret_cast<BufferObject*>(buffer);
}

struct DrawDeviceState
{
    // Blending and alpha test (ALPHABLENDENABLE, SRCBLEND, DESTBLEND, ALPHATESTENABLE, ALPHAREF).
    bool blendEnable = false;
    rhi::BlendFactor srcBlend = rhi::BlendFactor::One;
    rhi::BlendFactor dstBlend = rhi::BlendFactor::Zero;
    unsigned alphaReference = 0;
    // COLORWRITEENABLE: no ShaderClass bit sets it, only the effects (Write_Colour_Without_Alpha ...).
    rhi::ColorWrite colorWrite = rhi::ColorWrite::All;
    // FOGENABLE and FOGCOLOR as the last Apply_Shader with changed fog bits left them.
    bool fogOn = false;
    uint32_t fogColor = 0;
    // ZFUNC and ZWRITEENABLE as the last Apply_Shader that reached them left them, or an effect
    // set them (roads ...). Defaults of a new device.
    rhi::CompareFunc depthFunc = rhi::CompareFunc::LessEqual;
    bool depthWrite = true;
    // ALPHATESTENABLE and CULLMODE as the last Apply_Shader that reached them left them, or an
    // effect set them (shadow volumes, texture shadows). The draws take them from here, not
    // from the applied bits. CULLMODE CW is CullMode::Back (front faces are counterclockwise);
    // a new device culls CCW.
    bool alphaTest = false;
    rhi::CullMode cull = rhi::CullMode::Front;
    // The stencil states (STENCILENABLE, STENCILFUNC, STENCILREF, STENCILMASK, STENCILWRITEMASK,
    // STENCILFAIL, STENCILZFAIL, STENCILPASS): only the effects set them. Direct3D 8 tests
    // both faces alike. The values are those of the 8 stencil bits of the depth buffer (D24S8):
    // the device used the low 8 bits of the reference and masks. Defaults of a new device.
    bool stencilEnable = false;
    rhi::CompareFunc stencilFunc = rhi::CompareFunc::Always;
    uint8_t stencilRef = 0;
    uint8_t stencilReadMask = 0xff;
    uint8_t stencilWriteMask = 0xff;
    rhi::StencilOp stencilFail = rhi::StencilOp::Keep;
    rhi::StencilOp stencilDepthFail = rhi::StencilOp::Keep;
    rhi::StencilOp stencilPass = rhi::StencilOp::Keep;
    // BLENDOP: only the screen fade sets it.
    rhi::BlendOp blendOp = rhi::BlendOp::Add;
    // POINTSPRITEENABLE, POINTSCALEENABLE, POINTSIZE, POINTSIZE_MIN, POINTSIZE_MAX and
    // POINTSCALE_A, _B, _C (Begin_Point_Sprites): defaults of a new device.
    bool pointSprites = false;
    bool pointScale = false;
    float pointSize = 1.0f;
    float pointSizeMin = 0.0f;
    float pointSizeMax = 256.0f;
    float pointScaleABC[3] = { 1.0f, 0.0f, 0.0f };
    // The operations of stage 1 (COLOROP, ALPHAOP) in W3D terms, the detail colour and alpha
    // functions (ShaderClass::DetailColorFuncType, DetailAlphaFuncType): as the last
    // Apply_Shader that set them left them, or a layer on stage 1 (Set_Cloud_Layer ...). The
    // material shader takes them in place of the bits' own. Off on a new device.
    unsigned detailColorFunc = ShaderClass::DETAILCOLOR_DISABLE;
    unsigned detailAlphaFunc = ShaderClass::DETAILALPHA_DISABLE;
    // Stage 0's colour and alpha select the texture factor (SELECTARG2 TFACTOR): set by
    // Apply_Shader when it sets stage 0 with WW3D::Enable_Coloring on (the wireframe view).
    bool coloring = false;
    // TEXTUREFACTOR: 0 on a new device (Set_Default_Global_Render_States).
    uint32_t textureFactor = 0;
    // The material (SetMaterial, LIGHTING and the colour sources).
    render::MaterialColors material;
    // The lights (SetLight, LightEnable).
    RenderLightDesc lights[4];
    bool lightOn[4] = {};
    // World and view (SetTransform).
    Matrix4x4 world = Matrix4x4(true);
    Matrix4x4 view = Matrix4x4(true);
    DeviceStage stages[MAX_TEXTURE_STAGES];
    // Stream 0 with its stride and vertex format (SetStreamSource, the FVF vertex shader) and
    // the indices with their base vertex (SetIndices). A draw from sorting buffers leaves
    // its dynamic copies bound, as in Direct3D 8.
    BufferObject * vertexBuffer = nullptr;
    unsigned vertexStride = 0;
    RenderVertexFormat vertexFormat = 0;
    BufferObject * indexBuffer = nullptr;
    unsigned baseVertex = 0;
};
static DrawDeviceState DrawDevice;
// Trilinear: the shaders mix the mip levels themselves (render::mixLevelsInShader).
static bool MixLevelsInShader = false;
// The alpha test compares 8 bits or the float alpha (render::alphaTestIn8Bits).
static bool AlphaTestIn8Bits = true;
// ZBIAS and the alpha of a missing texture as Direct3D 8 drew them on this card
// (render::zbiasAsOnAmd, render::missingTextureAlpha).
static bool ZBiasAsOnAmd = false;
static float MissingTextureAlpha = 1.0f;

// The filter of each TextureFilterClass::FilterType per stage, as DX8Wrapper::Init_Texture_Filters
// fills them (Set_Texture_Filter_Mode).
static TexFilter MinTextureFilters[MAX_TEXTURE_STAGES][TextureFilterClass::FILTER_TYPE_COUNT];
static TexFilter MagTextureFilters[MAX_TEXTURE_STAGES][TextureFilterClass::FILTER_TYPE_COUNT];
static TexFilter MipMapFilters[MAX_TEXTURE_STAGES][TextureFilterClass::FILTER_TYPE_COUNT];

// What the draws need on the device: the material shader, the vertex defaults (attributes a
// vertex format lacks), its constant buffers, and pipelines and samplers made on first use.
static render::W3DMaterialShaders MaterialShaders;
static render::W3DEffectShaders EffectShaders;
static std::unique_ptr<rhi::Buffer> VertexDefaults;
static std::unique_ptr<rhi::Buffer> VertexConstants;
static std::unique_ptr<rhi::Buffer> PixelConstants;
static std::unique_ptr<rhi::Buffer> EffectConstants;
// Draws from memory (Draw_From_Memory): their vertices and constants.
constexpr size_t ScreenVerticesSize = 4096;
static std::unique_ptr<rhi::Buffer> ScreenVertices;
static std::unique_ptr<rhi::Buffer> ScreenConstants;
static std::unique_ptr<rhi::Buffer> TreeConstantsBuffer;
// Pipelines by two key words: the fixed states (Draw_Pipeline) and which shaders draw.
static std::map<std::pair<uint64_t, uint64_t>, std::unique_ptr<rhi::Pipeline>> Pipelines;
static std::map<uint64_t, std::unique_ptr<rhi::Sampler>> Samplers;

// The effect the draws are made with (rendereffect.h): between Begin_<Effect> and its end,
// the game's draws (Draw_Triangles ...) go through the effect's shader instead of the material
// shader. The effect keeps the description it was begun with.
enum class DrawEffect : uint8_t
{
    Material, // no effect: the material shader
    Terrain,
    FlatTerrain, // until End_Terrain (the game's reset of the flat terrain was the terrain's)
    Road,
    Scorches, // until the stage operations are set again (Apply_Shader, Reset_Terrain_Stages)
    Trees,    // the tree shader's vertex part, the material's pixel shader
    VertexAlpha, // stage 0's alpha from the vertex colour (smudges, zoom blur): until End_Smudges
                 // or the stage operations are set again (Apply_Shader)
    Energy,      // an effect of energy (ActiveEnergy): until End_Energy
    Monochrome,  // the black and white filter's pixel shader (Draw_Monochrome)
    Grayscale, // until the stage operations are set again (Apply_Shader after ShaderClass::Invalidate)
    Water,    // during a draw of Draw_Water / Draw_Water_Grid (WaterKind)
};
static DrawEffect ActiveEffect = DrawEffect::Material;
static unsigned ActiveEnergy = 0;                       // Renderer::EnergyEffect
static unsigned EffectLayers = 0;                       // projected layers in use (0 to 2)
static unsigned FlatLayers = 0;                         // of the flat terrain: 0 to 3, on stages 0, 2, 3
static render::ProjectedLayerConstants LayerEffect;     // their matrices, of the effect begun last
static render::TreeConstants TreeEffect;                // Trees.vso's constants (Begin_Trees)
// The water of Grafik C4 (Shaders/Water.hlsl psSurface): from Begin_Post_Effects to Apply_Post_Effects.
static float WaterSurface[6] = {};           // strength (0 = off), seconds, direction to the sun, strength of the sun
static bool WaterSurfaceDraw = false;        // during a draw of Draw_River / Draw_Area that takes it
static bool WaterSurfaceFailed = false;
static unsigned long WaterPictureFrame = ~0ul; // the frame PostPicture and ShadowReceiverDepth are from
static std::unique_ptr<rhi::Texture> ShadowReceiverDepth;
static std::unique_ptr<rhi::Buffer> WaterSurfaceBuffer;
static std::unique_ptr<rhi::Sampler> WaterPictureSampler;
static unsigned WaterKind = 0;                          // 0 river, 1 area (Shaders/Water.hlsl)
static TextureClass * WaterWhiteTexture = nullptr;      // stage 3 of an area without shroud (white)

// The device state of a new or reset device (Direct3D 8's Reset sets every render, stage
// and transform state to its default, measured: Wissen/D3D8-Verhalten.md), then what
// DX8Wrapper::Set_Default_Global_Render_States sets after it: ZBIAS 0 and the bump matrix of
// stage 0 to the identity (the bump luminance it sets on stage 1 is not read, the material
// shader takes stage 0's, 0 / 0). The defaults of a new device: lighting on, diffuse from
// vertex colour 1, a black material (the game sets a material before it draws), fog range
// 0 to 1, no normalisation, solid fill, identity transforms. The viewport comes with the
// render target (Set_Back_Buffer_Target).
static void Reset_Draw_Device()
{
    for (DeviceStage & stage : DrawDevice.stages)
    {
        if (stage.texture != nullptr)
        {
            stage.texture->release();
        }
    }
    DrawDevice = DrawDeviceState();
    DrawDevice.material.lighting = true;
    DrawDevice.material.ambient[0] = DrawDevice.material.ambient[1] = DrawDevice.material.ambient[2] = 0.0f;
    DrawDevice.material.diffuse[0] = DrawDevice.material.diffuse[1] = DrawDevice.material.diffuse[2] = 0.0f;
    DrawDevice.material.opacity = 0.0f;
    DrawDevice.material.shininess = 0.0f;
    DrawDevice.material.diffuseSource = render::MaterialColorSource::Color1;
    for (unsigned i = 0; i < MAX_TEXTURE_STAGES; ++i)
    {
        DrawDevice.stages[i].mapping.uvSet = i; // TEXCOORDINDEX = the stage
    }
    Ambient = 0;
    DepthBias = 0;
    FogStart = 0.0f;
    FogEnd = 1.0f;
    NormalizeNormals = false;
    FillMode = RenderFill_Solid;
    Projection.Make_Identity();
    ZNear = 0.0f;
    ZFar = 0.0f;
    ShaderClass::Invalidate();
    ActiveEffect = DrawEffect::Material;
}

static bool Create_Draw_Resources()
{
    if (!render::createW3DMaterialShaders(*Device, MaterialShaders))
    {
        Backend_Log("material shader failed: %s", Device->lastError().c_str());
        return false;
    }
    if (!render::createW3DEffectShaders(*Device, EffectShaders))
    {
        Backend_Log("effect shaders failed: %s", Device->lastError().c_str());
        return false;
    }
    const render::VertexDefaults defaults;
    VertexDefaults = Device->createBuffer(
        { sizeof(defaults), rhi::BindFlags::VertexBuffer, rhi::ResourceUsage::Immutable, "VertexDefaults" }, &defaults);
    VertexConstants = Device->createBuffer(
        { sizeof(render::W3DVertexConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "W3DVertex" });
    PixelConstants = Device->createBuffer(
        { sizeof(render::W3DPixelConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "W3DPixel" });
    EffectConstants = Device->createBuffer(
        { sizeof(render::ProjectedLayerConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "Effect" });
    ScreenVertices = Device->createBuffer(
        { uint32_t(ScreenVerticesSize), rhi::BindFlags::VertexBuffer, rhi::ResourceUsage::Dynamic, "ScreenVertices" });
    ScreenConstants = Device->createBuffer(
        { sizeof(render::ScreenConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "Screen" });
    TreeConstantsBuffer = Device->createBuffer(
        { sizeof(render::TreeConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "Trees" });
    const render::SoftParticleConstants no_soft = {};
    SoftNone = Device->createBuffer(
        { sizeof(no_soft), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Immutable, "SoftNone" }, &no_soft);
    SoftConstants = Device->createBuffer(
        { sizeof(render::SoftParticleConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "Soft" });
    if (!SoftNone || !SoftConstants)
    {
        Backend_Log("soft particle buffers failed: %s", Device->lastError().c_str());
        return false;
    }
    const render::DamageMarkConstants no_damage = {};
    DamageNone = Device->createBuffer(
        { sizeof(no_damage), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Immutable, "DamageNone" }, &no_damage);
    DamageConstants = Device->createBuffer(
        { sizeof(render::DamageMarkConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "Damage" });
    if (!DamageNone || !DamageConstants)
    {
        Backend_Log("damage mark buffers failed: %s", Device->lastError().c_str());
        return false;
    }
    static_assert(unsigned(Renderer::MAX_SKIN_BONES) == render::MaxSkinBones, "the bones of the shader");
    static const render::SkinConstants no_skin = {};
    SkinNone = Device->createBuffer(
        { sizeof(no_skin), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Immutable, "SkinNone" }, &no_skin);
    SkinConstants = Device->createBuffer(
        { sizeof(render::SkinConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "Skin" });
    if (!SkinNone || !SkinConstants)
    {
        Backend_Log("skin buffers failed: %s", Device->lastError().c_str());
        return false;
    }
    if (!VertexDefaults || !VertexConstants || !PixelConstants || !EffectConstants || !ScreenVertices || !ScreenConstants
        || !TreeConstantsBuffer)
    {
        Backend_Log("draw buffers failed: %s", Device->lastError().c_str());
        return false;
    }
    return true;
}

static void Release_Shadow_Maps();

static void Release_Draw_Resources()
{
    Pipelines.clear();
    Samplers.clear();
    ScreenConstants.reset();
    ScreenVertices.reset();
    TreeConstantsBuffer.reset();
    SoftConstants.reset();
    SoftNone.reset();
    SoftBound = nullptr;
    DamageConstants.reset();
    DamageNone.reset();
    DamageBound = nullptr;
    DamageMarksNow = nullptr;
    SkinConstants.reset();
    SkinNone.reset();
    SkinBound = nullptr;
    SkinNow = false;
    PixelLightBuffer.reset();
    TerrainNormalMap.reset();
    PixelLightViewBuffer.reset();
    PixelLightViewSet = false;
    PixelLightsChanged = true;
    GlowUntextured = false;
    SoftDepth.reset();
    SoftDepthFrame = ~0ul;
    Release_Shadow_Maps();
    SoftOn = false;
    EffectConstants.reset();
    PixelConstants.reset();
    VertexConstants.reset();
    VertexDefaults.reset();
    EffectShaders = render::W3DEffectShaders();
    MaterialShaders = render::W3DMaterialShaders();
}

static void Release_Device();
static void Set_Back_Buffer_Target();
static void Leave_Texture_Target();
static void Release_Resource_State();
static void Refill_Proxy();

//-----------------------------------------------------------------------------
// Start and end
//-----------------------------------------------------------------------------

static std::string Narrow(const wchar_t * text)
{
    char buffer[256] = {};
    WideCharToMultiByte(CP_ACP, 0, text, -1, buffer, sizeof(buffer) - 1, nullptr, nullptr);
    return buffer;
}

// The render devices as Direct3D 8 lists them (measured on Windows 10): one per output of
// an adapter, in DXGI order, an output without a display mode left out.
static void Enumerate_Devices()
{
    IDXGIFactory1 * factory = nullptr;
    if (FAILED(CreateDXGIFactory1(__uuidof(IDXGIFactory1), reinterpret_cast<void**>(&factory))))
    {
        Backend_Log("CreateDXGIFactory1 failed: no render devices");
        return;
    }
    IDXGIAdapter1 * adapter = nullptr;
    for (unsigned adapter_index = 0; factory->EnumAdapters1(adapter_index, &adapter) != DXGI_ERROR_NOT_FOUND; ++adapter_index)
    {
        DXGI_ADAPTER_DESC1 adapter_desc = {};
        adapter->GetDesc1(&adapter_desc);
        LARGE_INTEGER umd = {};
        std::string driver_version;
        if (SUCCEEDED(adapter->CheckInterfaceSupport(__uuidof(IDXGIDevice), &umd)))
        {
            char version[64];
            sprintf(version, "%d.%d.%d.%d",
                HIWORD(umd.HighPart), LOWORD(umd.HighPart), HIWORD(umd.LowPart), LOWORD(umd.LowPart));
            driver_version = version;
        }

        IDXGIOutput * output = nullptr;
        for (unsigned output_index = 0; adapter->EnumOutputs(output_index, &output) != DXGI_ERROR_NOT_FOUND; ++output_index)
        {
            DeviceEntry entry;
            entry.adapter = adapter_index;
            entry.output = output_index;
            entry.name = Narrow(adapter_desc.Description);
            entry.driver_version = driver_version;

            DXGI_OUTPUT_DESC output_desc = {};
            output->GetDesc(&output_desc);
            entry.desktop = output_desc.DesktopCoordinates;

            UINT mode_count = 0;
            output->GetDisplayModeList(DXGI_FORMAT_B8G8R8A8_UNORM, 0, &mode_count, nullptr);
            std::vector<DXGI_MODE_DESC> modes(mode_count);
            if (mode_count > 0)
            {
                output->GetDisplayModeList(DXGI_FORMAT_B8G8R8A8_UNORM, 0, &mode_count, modes.data());
            }
            output->Release();

            // Refresh rates and scaling variants folded together.
            for (UINT i = 0; i < mode_count; ++i)
            {
                const std::pair<int, int> size((int)modes[i].Width, (int)modes[i].Height);
                if (std::find(entry.modes.begin(), entry.modes.end(), size) == entry.modes.end())
                {
                    entry.modes.push_back(size);
                }
            }
            if (!entry.modes.empty())
            {
                Backend_Log("render device %d: %s (adapter %u, output %u), %d sizes",
                    (int)Devices.size(), entry.name.c_str(), adapter_index, output_index, (int)entry.modes.size());
                Devices.push_back(entry);
            }
        }
        adapter->Release();
    }
    factory->Release();
}

bool Renderer::Init(void * window, bool lite)
{
    WWASSERT(!Initialized);
    if (Initialized)
    {
        return true;
    }

    Window = (HWND)window;
    MainThreadID = ThreadClass::_Get_Current_Thread_ID();
    CurRenderDevice = -1;
    ResolutionWidth = DEFAULT_RESOLUTION_WIDTH;
    ResolutionHeight = DEFAULT_RESOLUTION_HEIGHT;
    Render2DClass::Set_Screen_Resolution(RectClass(0, 0, ResolutionWidth, ResolutionHeight));
    BitDepth = DEFAULT_BIT_DEPTH;
    IsWindowed = false;
    Render_Is_Windowed = false;
    Invalidate_Cached_Render_States();

    if (!lite)
    {
        // Each device lists its 32-bit modes, then all of them again as 16-bit modes: Direct3D 8
        // offers every mode also as R5G6B5 (measured). The game picks from the 32-bit ones.
        Enumerate_Devices();
        for (const DeviceEntry & entry : Devices)
        {
            RenderDeviceDescClass desc;
            desc.set_device_name(entry.name.c_str());
            // Direct3D 8 named the driver file here (D3DADAPTER_IDENTIFIER8::Driver); DXGI does
            // not know it. Only the device log of Set_Render_Device showed it.
            desc.set_driver_name("");
            desc.set_driver_version(entry.driver_version.c_str());
            desc.reset_resolution_list();
            for (const std::pair<int, int> & size : entry.modes)
            {
                desc.add_resolution(size.first, size.second, 32);
            }
            for (const std::pair<int, int> & size : entry.modes)
            {
                desc.add_resolution(size.first, size.second, 16);
            }
            DeviceNames.Add(StringClass(entry.name.c_str(), true));
            DeviceDescs.Add(desc);
        }
    }

    Initialized = true;
    Lite = lite;
    return true;
}

bool Renderer::Is_Initialized()
{
    return Initialized && !Lite;
}

bool Renderer::Is_Main_Thread()
{
    return ThreadClass::_Get_Current_Thread_ID() == MainThreadID;
}

void Renderer::Shutdown()
{
    if (Initialized && !Lite)
    {
        REF_PTR_RELEASE(WaterWhiteTexture);
        Release_Device();
        DeviceNames.Clear();
        DeviceDescs.Clear();
        Devices.clear();
    }
    if (LogFile != nullptr)
    {
        fclose(LogFile);
        LogFile = nullptr;
    }
    Initialized = false;
}

void Renderer::Set_Cleanup_Hook(RenderCleanupHook * hook)
{
    CleanupHook = hook;
}

//-----------------------------------------------------------------------------
// The device
//-----------------------------------------------------------------------------

int Renderer::Get_Render_Device_Count()
{
    return DeviceNames.Count();
}

int Renderer::Get_Render_Device()
{
    WWASSERT(Initialized);
    return CurRenderDevice;
}

const char * Renderer::Get_Render_Device_Name(int device_index)
{
    device_index = device_index % DeviceNames.Count();
    return DeviceNames[device_index];
}

const RenderDeviceDescClass & Renderer::Get_Render_Device_Desc(int device_index)
{
    WWASSERT(Initialized);
    if (device_index == -1 && CurRenderDevice == -1)
    {
        CurRenderDevice = 0;
    }
    if (device_index == -1)
    {
        return DeviceDescs[CurRenderDevice];
    }
    WWASSERT(device_index >= 0 && device_index < DeviceDescs.Count());
    return DeviceDescs[device_index];
}

// The gamma ramp works in full screen only: Direct3D 8 ignored SetGammaRamp in a window
// (the game does not set it there either, W3DDisplay::setGamma).
static bool Gamma_Active()
{
    return GammaSet && !IsWindowed;
}

static bool Create_Gamma_Picture()
{
    GammaPicture.reset();
    if (!Gamma_Active())
    {
        return true;
    }
    if (!Gamma)
    {
        std::string error;
        Gamma = render::GammaRamp::create(*Device, &error);
        if (!Gamma || !Gamma->setRamp(*Device, GammaValues, GammaValues, GammaValues))
        {
            Backend_Log("gamma ramp failed: %s", Gamma ? Device->lastError().c_str() : error.c_str());
            Gamma.reset();
            return true; // the picture without the ramp
        }
    }
    rhi::TextureDesc desc;
    desc.width = Device->backBufferWidth();
    desc.height = Device->backBufferHeight();
    desc.format = rhi::Format::B8G8R8A8_UNorm;
    desc.bind = rhi::BindFlags::RenderTarget | rhi::BindFlags::ShaderResource;
    desc.debugName = "GammaPicture";
    GammaPicture = Device->createTexture(desc);
    if (!GammaPicture)
    {
        Backend_Log("gamma picture %ux%u failed: %s", desc.width, desc.height, Device->lastError().c_str());
        return false;
    }
    return true;
}

// The depth buffer of the back buffer: D24S8, which Direct3D 8 chose (Find_Z_Mode takes
// D24S8 first when the card offers it, as the measured one does). With multisampling also
// the multisampled colour target, and the depth buffer multisampled like it.
static bool Create_Back_Buffer_Targets()
{
    DepthBuffer.reset();
    MultisampleColor.reset();
    if (MultisampleCount > 0)
    {
        // DX8Wrapper::Set_Render_Device: a sample count the card refuses for the back buffer
        // or the depth buffer means no multisampling (it took 2, 4 and 8 on the measured
        // card, as feature level 11_0 does for these formats).
        if (Device->maxSampleCount(rhi::Format::B8G8R8A8_UNorm, MultisampleCount) != (uint32_t)MultisampleCount
            || Device->maxSampleCount(rhi::Format::D24_UNorm_S8_UInt, MultisampleCount) != (uint32_t)MultisampleCount)
        {
            Backend_Log("%d samples refused: no multisampling", MultisampleCount);
            MultisampleCount = 0;
        }
    }
    rhi::TextureDesc desc;
    desc.width = Device->backBufferWidth();
    desc.height = Device->backBufferHeight();
    desc.sampleCount = MultisampleCount > 0 ? MultisampleCount : 1;
    if (MultisampleCount > 0)
    {
        desc.format = rhi::Format::B8G8R8A8_UNorm; // the swap chain's format
        desc.bind = rhi::BindFlags::RenderTarget;
        desc.gammaResolve = true; // Resolve_Back_Buffer
        desc.debugName = "MultisampleBackBuffer";
        MultisampleColor = Device->createTexture(desc);
        if (!MultisampleColor)
        {
            Backend_Log("multisampled back buffer %ux%u failed: %s", desc.width, desc.height, Device->lastError().c_str());
            return false;
        }
    }
    desc.format = rhi::Format::D24_UNorm_S8_UInt;
    desc.bind = rhi::BindFlags::DepthStencil;
    desc.gammaResolve = false;
    desc.debugName = "DepthBuffer";
    DepthBuffer = Device->createTexture(desc);
    if (!DepthBuffer)
    {
        Backend_Log("depth buffer %ux%u failed: %s", desc.width, desc.height, Device->lastError().c_str());
        return false;
    }
    return Create_Gamma_Picture();
}

// What was drawn into the multisampled back buffer so far, into the swap chain's back buffer.
// The samples are averaged in linear light (sRGB), not in the stored values: measured on the
// Direct3D 8 renderer (AMD Radeon RX 9060 XT, 8 samples, the menu's frame lines), its resolve
// gave the sRGB average to within 1 (blue 125 where the plain average is 103). A device that
// cannot resolve so takes the plain average.
static void Resolve_Back_Buffer()
{
    if (!MultisampleColor)
    {
        return;
    }
    if (!Device->context().resolveGammaCorrect(GammaPicture.get(), MultisampleColor.get()))
    {
        static bool logged = false;
        if (!logged)
        {
            Backend_Log("%s: resolving the plain average", Device->lastError().c_str());
            logged = true;
        }
        Device->context().copyTexture(GammaPicture.get(), MultisampleColor.get());
    }
}

// Binds a colour target and depth buffer; the viewport covers all of the target, as
// Direct3D 8's SetRenderTarget set it (measured, Wissen/D3D8-Verhalten.md).
static void Bind_Target(const BoundTarget & target)
{
    if (target.texture != nullptr)
    {
        target.texture->addRef();
    }
    if (Bound.texture != nullptr)
    {
        Bound.texture->release();
    }
    Bound = target;
    Device->context().setRenderTargets(target.proxied != nullptr ? Proxy.get() : target.color, target.depth);
    GlowBound = false;
    RenderViewport viewport;
    viewport.x = 0;
    viewport.y = 0;
    viewport.width = target.width;
    viewport.height = target.height;
    viewport.min_z = 0.0f;
    viewport.max_z = 1.0f;
    Renderer::Set_Viewport(viewport);
}

// The back buffer and its depth buffer as the render target, the viewport over all of it.
static void Set_Back_Buffer_Target()
{
    BoundTarget target;
    // nullptr: the swap chain's back buffer
    target.color = MultisampleColor ? MultisampleColor.get() : GammaPicture.get();
    target.depth = DepthBuffer.get();
    target.format = render::d3dfmt::A8R8G8B8; // Get_Back_Buffer_Format
    target.width = Device->backBufferWidth();
    target.height = Device->backBufferHeight();
    Bind_Target(target);
}

static bool Create_Device()
{
    WWASSERT(!Device);
    const DeviceEntry & entry = Devices[CurRenderDevice];

    // Full screen covers the monitor the window is on: put it on the chosen output first.
    if (!IsWindowed)
    {
        SetWindowPos(Window, nullptr, entry.desktop.left, entry.desktop.top, 0, 0, SWP_NOSIZE | SWP_NOZORDER);
    }

    rhi::DeviceDesc desc;
    desc.windowHandle = Window;
    desc.adapterIndex = entry.adapter;
    desc.width = ResolutionWidth;
    desc.height = ResolutionHeight;
    desc.fullscreen = !IsWindowed;
    // Direct3D 8 waited for the vertical blank only in full screen
    // (FullScreen_PresentationInterval DEFAULT); a windowed Present did not.
    desc.vsync = !IsWindowed;
    std::string error;
    Device = rhi::createD3D11Device(desc, &error);
    if (!Device)
    {
        Backend_Log("device creation failed: %s", error.c_str());
        return false;
    }
    if (!Create_Back_Buffer_Targets())
    {
        MultisampleColor.reset();
        GammaPicture.reset();
        Gamma.reset();
        ProfilerImage.reset();
        ProfilerPicture.reset();
        Post.reset();
        PostPicture.reset();
        GlowSource.reset();
        GlowResolved.reset();
        Device.reset();
        return false;
    }
    // Direct3D 8 set the floating point unit to single precision and round to nearest when
    // it created the device (unless D3DCREATE_FPU_PRESERVE); Direct3D 11 leaves it alone.
    // Done here as well, so both renderers run the game with the same FPU state.
    if (!Render_Preserve_FPU)
    {
        _controlfp(_PC_24 | _RC_NEAR, _MCW_PC | _MCW_RC);
    }
    Backend_Log("device: %s, %dx%d, %s", Device->adapter().name.c_str(), ResolutionWidth, ResolutionHeight,
        IsWindowed ? "window" : "full screen");
    MixLevelsInShader = render::mixLevelsInShader(Device->adapter());
    Backend_Log("trilinear: %s", MixLevelsInShader ? "mixed in the shaders" : "sampler");
    AlphaTestIn8Bits = render::alphaTestIn8Bits(Device->adapter());
    Backend_Log("alpha test: %s", AlphaTestIn8Bits ? "8 bits" : "float");
    ZBiasAsOnAmd = render::zbiasAsOnAmd(Device->adapter());
    MissingTextureAlpha = render::missingTextureAlpha(Device->adapter());
    Backend_Log("zbias: %s, missing texture alpha: %g", ZBiasAsOnAmd ? "AMD" : "NVIDIA", MissingTextureAlpha);

    FormatSupport = render::queryTextureFormatSupport(*Device);
    if (!Create_Draw_Resources())
    {
        Release_Draw_Resources();
        DepthBuffer.reset();
        MultisampleColor.reset();
        GammaPicture.reset();
        Gamma.reset();
        ProfilerImage.reset();
        ProfilerPicture.reset();
        Post.reset();
        PostPicture.reset();
        GlowSource.reset();
        GlowResolved.reset();
        Device.reset();
        return false;
    }
    Reset_Draw_Device();
    Set_Back_Buffer_Target();
    Renderer::Set_Texture_Filter_Mode(
        (TextureFilterClass::TextureFilterMode)WW3D::Get_Texture_Filter(),
        (TextureFilterClass::AnisotropicFilterMode)WW3D::Get_Anisotropy_Level());
    DeviceSubsystems::Init();
    return true;
}

static void Release_Device_Cursor();

static void Release_Device()
{
    if (!Device)
    {
        return;
    }
    // As DX8Wrapper::Release_Device: the buffers, material and textures of the draw state go
    // first, then the subsystems.
    Renderer::Release_Render_State();
    DeviceSubsystems::Shutdown();
    Release_Resource_State();
    Reset_Draw_Device();
    Release_Draw_Resources();
    Release_Device_Cursor();
    DepthBuffer.reset();
    MultisampleColor.reset();
    GammaPicture.reset();
    Gamma.reset();
    ProfilerImage.reset();
    ProfilerPicture.reset();
    Post.reset();
    PostPicture.reset();
    GlowSource.reset();
    GlowResolved.reset();
    GlowCapture = false;
    GlowBound = false;
    PostFailed = false;
    GammaSet = false; // a new device has the display's own ramp
    Device.reset();
}

// Direct3D 11 does not lose its device on Alt+Tab (flip model, full screen without its own
// display mode), so a reset only brings the swap chain and depth buffer to the resolution.
static bool Resize_Device()
{
    // Direct3D 8's Reset set the back buffer as the render target again.
    Leave_Texture_Target();
    Proxy.reset();
    if (!Device->resize(ResolutionWidth, ResolutionHeight, !IsWindowed))
    {
        Backend_Log("resize to %dx%d failed: %s", ResolutionWidth, ResolutionHeight, Device->lastError().c_str());
        return false;
    }
    if (!Create_Back_Buffer_Targets())
    {
        return false;
    }
    // Direct3D 8's Reset set every device state to its default; DX8Wrapper::Reset_Device
    // then invalidated its caches and set the global defaults again.
    Reset_Draw_Device();
    Renderer::Invalidate_Cached_Render_States();
    Set_Back_Buffer_Target();
    return true;
}

bool Renderer::Set_Render_Device(int dev, int width, int height, int bits, int windowed,
                                 bool resize_window, bool reset_device, bool restore_assets)
{
    (void)restore_assets; // nothing is lost on a resize (Resize_Device)
    WWASSERT(Initialized);
    WWASSERT(dev >= -1);
    WWASSERT(dev < DeviceNames.Count());
    if (DeviceNames.Count() == 0)
    {
        return false;
    }

    if (CurRenderDevice == -1 && dev == -1)
    {
        CurRenderDevice = 0;
    }
    else if (dev != -1)
    {
        CurRenderDevice = dev;
    }
    if (width != -1) ResolutionWidth = width;
    if (height != -1) ResolutionHeight = height;
    if (bits != -1) BitDepth = bits;
    if (windowed != -1) IsWindowed = (windowed != 0);
    Render_Is_Windowed = IsWindowed;

    // A window shows the desktop's format, 32 bits today (Direct3D 8 took the bit depth from it).
    // 16 bits in full screen asks only W3DDisplay::init's fallback after the 32-bit device
    // failed (cards of the Voodoo kind); a 32-bit Direct3D 11 device does not fail for its bit
    // depth on feature level 11_0, the minimum, so the picture is always drawn in 32 bits.
    if (IsWindowed)
    {
        BitDepth = 32;
    }
    if (resize_window)
    {
        Fit_Render_Window(Window, ResolutionWidth, ResolutionHeight, IsWindowed);
    }

    WWASSERT(reset_device || !Device);
    bool ret;
    if (reset_device && Device)
    {
        ret = Resize_Device();
    }
    else
    {
        ret = Create_Device();
    }

    if (ret)
    {
        Render2DClass::Set_Screen_Resolution(RectClass(0, 0, ResolutionWidth, ResolutionHeight));
    }
    return ret;
}

bool Renderer::Set_Device_Resolution(int width, int height, int bits, int windowed, bool resize_window)
{
    (void)bits;     // as on Direct3D 8: bit depth and window mode stay
    (void)windowed;
    if (!Device)
    {
        return false;
    }
    if (width != -1) ResolutionWidth = width;
    if (height != -1) ResolutionHeight = height;
    if (resize_window)
    {
        Fit_Render_Window(Window, ResolutionWidth, ResolutionHeight, IsWindowed);
    }
    return Resize_Device();
}

bool Renderer::Reset_Device()
{
    if (!Device)
    {
        return false;
    }
    return Resize_Device();
}

void Renderer::Set_Texture_Bitdepth(int bits)
{
    WWASSERT(bits == 16 || bits == 32);
    TextureBitDepth = bits;
}

int Renderer::Get_Texture_Bitdepth()
{
    return TextureBitDepth;
}

void Renderer::Set_Multisample_Count(int samples)
{
    MultisampleCount = (samples == 2 || samples == 4 || samples == 8) ? samples : 0;
}

int Renderer::Get_Multisample_Count()
{
    // The count drawn with: 0 when the card refused the asked one (Create_Back_Buffer_Targets).
    return MultisampleCount;
}

void Renderer::Get_Device_Resolution(int & width, int & height, int & bits, bool & windowed)
{
    WWASSERT(Initialized);
    width = ResolutionWidth;
    height = ResolutionHeight;
    bits = BitDepth;
    windowed = IsWindowed;
}

void Renderer::Get_Render_Target_Resolution(int & width, int & height, int & bits, bool & windowed)
{
    // As DX8Wrapper: the size of the render target the game set (also when Direct3D 8 had
    // refused it), bit depth and window mode of the device.
    WWASSERT(Initialized);
    if (TargetTexture != nullptr)
    {
        width = TargetTexture->levelWidth(0);
        height = TargetTexture->levelHeight(0);
        bits = BitDepth;
        windowed = IsWindowed;
        return;
    }
    Get_Device_Resolution(width, height, bits, windowed);
}

int Renderer::Get_Device_Resolution_Width()
{
    return ResolutionWidth;
}

int Renderer::Get_Device_Resolution_Height()
{
    return ResolutionHeight;
}

bool Renderer::Is_Windowed()
{
    return IsWindowed;
}

bool Renderer::Has_Stencil()
{
    return true;
}

WW3DFormat Renderer::Get_Back_Buffer_Format()
{
    // Direct3D 8 promoted a 32-bit back buffer to A8R8G8B8 (destination alpha).
    return WW3D_FORMAT_A8R8G8B8;
}

// The back buffer as a surface. Direct3D 8 made the back buffer without
// D3DPRESENTFLAG_LOCKABLE_BACKBUFFER, so it could not be locked: the game copies it into a
// surface of its own (Copy_Surface_Rects; screenshots, frame captures, film) and reads that.
// Here the surface is an image that is filled from the back buffer (alpha as drawn) each
// time it is copied from.
SurfaceClass * Renderer::Get_Back_Buffer()
{
    if (!Device)
    {
        return nullptr;
    }
    const unsigned width = Device->backBufferWidth();
    const unsigned height = Device->backBufferHeight();
    if (BackBufferSurface != nullptr && (BackBufferSurface->width() != width || BackBufferSurface->height() != height))
    {
        // A surface of the old size that the game still holds stays an image of its own.
        BackBufferSurface->release();
        BackBufferSurface = nullptr;
    }
    if (BackBufferSurface == nullptr)
    {
        std::string error;
        BackBufferSurface = render::Surface::createImage(width, height, render::d3dfmt::A8R8G8B8, &error);
        if (BackBufferSurface == nullptr)
        {
            Backend_Log("back buffer surface %ux%u failed: %s", width, height, error.c_str());
            return nullptr;
        }
    }
    return NEW_REF(SurfaceClass, (reinterpret_cast<RenderSurfaceHandle*>(BackBufferSurface)));
}

// Fills the back buffer surface with what the back buffer holds now.
static bool Refresh_Back_Buffer_Surface()
{
    // Multisampled, the back buffer is resolved first. Direct3D 8 could not copy from a
    // multisampled back buffer (not measured); here screenshots show the picture as drawn.
    Resolve_Back_Buffer();
    std::vector<uint8_t> data;
    if (!Device->readTexture(GammaPicture.get(), 0, data))
    {
        Backend_Log("reading the back buffer failed: %s", Device->lastError().c_str());
        return false;
    }
    const render::LevelLock lock = BackBufferSurface->lock(nullptr, 0);
    if (lock.bits == nullptr)
    {
        return false;
    }
    // B8G8R8A8 has the memory layout of A8R8G8B8.
    const uint32_t row_bytes = BackBufferSurface->width() * 4;
    for (unsigned y = 0; y < BackBufferSurface->height(); ++y)
    {
        memcpy(static_cast<uint8_t*>(lock.bits) + size_t(y) * lock.pitch, data.data() + size_t(y) * row_bytes, row_bytes);
    }
    BackBufferSurface->unlock();
    return true;
}

static render::Surface * Surface_Of(RenderSurface surface);

// W3DProfilerFrameCapture::Capture: the back buffer scaled down into dest (A8R8G8B8, the
// profiler's image size), its bytes in R, G, B, A order (Render/ScaledCopy.h). The picture
// before the gamma ramp, as the back buffer was.
bool Renderer::Copy_Back_Buffer_Scaled(SurfaceClass * dest)
{
    if (!Device || dest == nullptr)
    {
        return false;
    }
    render::Surface * surface = Surface_Of(dest->Peek_Render_Surface());
    if (surface == nullptr || surface->format() != render::d3dfmt::A8R8G8B8)
    {
        return false;
    }
    if (!ProfilerImage)
    {
        std::string error;
        ProfilerImage = render::ScaledCopy::create(*Device, &error);
        if (!ProfilerImage)
        {
            Backend_Log("profiler image copy failed: %s", error.c_str());
            return false;
        }
    }
    Resolve_Back_Buffer();
    // The picture: GammaPicture, or without it (a window, no gamma ramp) the swap chain's
    // buffer, which cannot be sampled: it is copied into a texture that can.
    const rhi::Texture * picture = GammaPicture.get();
    if (picture == nullptr)
    {
        if (!ProfilerPicture || ProfilerPicture->desc().width != Device->backBufferWidth()
            || ProfilerPicture->desc().height != Device->backBufferHeight())
        {
            rhi::TextureDesc desc;
            desc.width = Device->backBufferWidth();
            desc.height = Device->backBufferHeight();
            desc.format = rhi::Format::B8G8R8A8_UNorm;
            desc.bind = rhi::BindFlags::ShaderResource;
            desc.debugName = "ProfilerPicture";
            ProfilerPicture = Device->createTexture(desc);
            if (!ProfilerPicture)
            {
                Backend_Log("profiler picture failed: %s", Device->lastError().c_str());
                return false;
            }
        }
        Device->context().copyTextureRegion(ProfilerPicture.get(), 0, 0, nullptr, nullptr);
        picture = ProfilerPicture.get();
    }
    // Drawn with the blending and colour write mask the game set last, as Direct3D 8 drew it.
    rhi::BlendState blend = render::materialBlendState(DrawDevice.blendEnable, DrawDevice.srcBlend, DrawDevice.dstBlend);
    blend.writeMask = DrawDevice.colorWrite;
    blend.colorOp = DrawDevice.blendOp;
    blend.alphaOp = DrawDevice.blendOp;
    std::vector<uint8_t> pixels;
    const bool read = ProfilerImage->read(*Device, *picture, blend, surface->width(), surface->height(), pixels);
    Device->context().setRenderTargets(Bound.proxied != nullptr ? Proxy.get() : Bound.color, Bound.depth);
    GlowBound = false;
    if (!read)
    {
        Backend_Log("profiler image read failed: %s", Device->lastError().c_str());
        return false;
    }
    const render::LevelLock lock = surface->lock(nullptr, 0);
    if (lock.bits == nullptr)
    {
        return false;
    }
    const size_t row_bytes = size_t(surface->width()) * 4;
    for (unsigned y = 0; y < surface->height(); ++y)
    {
        memcpy(static_cast<uint8_t*>(lock.bits) + size_t(y) * lock.pitch, pixels.data() + y * row_bytes, row_bytes);
    }
    surface->unlock();
    return true;
}

bool Renderer::Supports_Texture_Format(WW3DFormat format)
{
    return Measured_Texture_Format(format);
}

bool Renderer::Supports_DXTC()
{
    return true;
}

bool Renderer::Supports_Point_Sprites()
{
    return true; // MaxPointSize 256
}

bool Renderer::Supports_NPatches()
{
    return false;
}

bool Renderer::Supports_Bump_Envmap()
{
    return true;
}

bool Renderer::Supports_Bump_Envmap_Luminance()
{
    return true;
}

bool Renderer::Supports_ZBias()
{
    return true;
}

int Renderer::Get_Max_Textures_Per_Pass()
{
    return MEASURED_MAX_SIMULTANEOUS_TEXTURES;
}

void Renderer::Get_Pixel_Shader_Version(int & major, int & minor)
{
    major = MEASURED_PIXEL_SHADER_MAJOR;
    minor = MEASURED_PIXEL_SHADER_MINOR;
}

int Renderer::Get_Max_Simultaneous_Textures()
{
    return MEASURED_MAX_SIMULTANEOUS_TEXTURES;
}

void Renderer::Get_Texture_Limits(unsigned & max_width, unsigned & max_height, unsigned & max_volume_extent,
                                  unsigned & max_aspect_ratio)
{
    max_width = MEASURED_MAX_TEXTURE_SIZE;
    max_height = MEASURED_MAX_TEXTURE_SIZE;
    max_volume_extent = MEASURED_MAX_VOLUME_EXTENT;
    max_aspect_ratio = MEASURED_MAX_TEXTURE_ASPECT_RATIO;
}

RenderDeviceState Renderer::Get_Device_State()
{
    return Device ? RenderDevice_Ready : RenderDevice_None;
}

bool Renderer::Has_Device()
{
    return Device != nullptr;
}

bool Renderer::Get_Adapter_Info(unsigned int & vendor_id, unsigned int & device_id,
                                unsigned long long & driver_version)
{
    if (!Device)
    {
        return false;
    }
    const rhi::AdapterInfo & adapter = Device->adapter();
    vendor_id = adapter.vendorId;
    device_id = adapter.deviceId;
    driver_version = adapter.driverVersion;
    return true;
}

// DX8Wrapper::Set_Gamma: the same ramp, one for all three channels. calibrate (use a
// calibrator, D3DSGR_CALIBRATE) changed nothing without one installed.
static float Gamma_Bound(float x, float lo, float hi)
{
    return x < lo ? lo : (x > hi ? hi : x);
}

void Renderer::Set_Gamma(float gamma, float bright, float contrast, bool calibrate, bool uselimit)
{
    (void)calibrate;
    gamma = Gamma_Bound(gamma, 0.6f, 6.0f);
    bright = Gamma_Bound(bright, -0.5f, 0.5f);
    contrast = Gamma_Bound(contrast, 0.5f, 2.0f);
    const float oo_gamma = 1.0f / gamma;
    const float limit = uselimit ? (contrast - 1) / 2 * contrast : 0.0f;
    for (int i = 0; i < 256; i++)
    {
        const float in = i / 256.0f;
        float x = Gamma_Bound(in - limit, 0.0f, 1.0f);
        x = powf(x, oo_gamma);
        const float out = Gamma_Bound(contrast * x + bright, 0.0f, 1.0f);
        GammaValues[i] = (uint16_t)(out * 65535);
    }
    GammaSet = true;
    if (!Device)
    {
        return;
    }
    if (Gamma && !Gamma->setRamp(*Device, GammaValues, GammaValues, GammaValues))
    {
        Backend_Log("gamma ramp failed: %s", Device->lastError().c_str());
        Gamma.reset();
    }
    // A picture of its own from now on: the back buffer, if bound, is bound again (the
    // viewport stays, as SetGammaRamp leaves it).
    rhi::Texture * old_picture = MultisampleColor ? MultisampleColor.get() : GammaPicture.get();
    std::unique_ptr<rhi::Texture> keep = std::move(GammaPicture);
    if (!Create_Gamma_Picture())
    {
        GammaPicture = std::move(keep);
        return;
    }
    rhi::Texture * new_picture = MultisampleColor ? MultisampleColor.get() : GammaPicture.get();
    if (Bound.texture == nullptr && Bound.proxied == nullptr && Bound.color == old_picture)
    {
        Bound.color = new_picture;
        Device->context().setRenderTargets(Bound.color, Bound.depth);
        GlowBound = false;
    }
}

//-----------------------------------------------------------------------------
// The frame
//-----------------------------------------------------------------------------

void Renderer::Begin_Scene()
{
    WWASSERT(Is_Main_Thread());
}

void Renderer::End_Scene(bool flip_frame)
{
    WWASSERT(Is_Main_Thread());
    if (flip_frame && Device)
    {
        Resolve_Back_Buffer();
        if (GammaPicture)
        {
            rhi::CommandContext & context = Device->context();
            Gamma->apply(context, *GammaPicture, Device->backBufferWidth(), Device->backBufferHeight());
            context.setRenderTargets(Bound.proxied != nullptr ? Proxy.get() : Bound.color, Bound.depth);
            GlowBound = false;
        }
        Device->present();
        ++FrameCount;
    }

    // Each frame, release all of the buffers and textures (as Direct3D 8's End_Scene).
    Set_Vertex_Buffer(nullptr);
    Set_Index_Buffer(static_cast<const IndexBufferClass *>(nullptr), 0);
    for (int i = 0; i < MEASURED_MAX_SIMULTANEOUS_TEXTURES; ++i)
    {
        Set_Texture(i, nullptr);
    }
    Set_Material(nullptr);
}

// Binds GlowSource as the second target (glow) or takes it away again.
static void Bind_Glow_Target(bool glow)
{
    if (glow == GlowBound)
    {
        return;
    }
    if (glow)
    {
        Device->context().setRenderTargets2(Bound.color, GlowSource.get(), Bound.depth);
    }
    else
    {
        Device->context().setRenderTargets(Bound.proxied != nullptr ? Proxy.get() : Bound.color, Bound.depth);
    }
    GlowBound = glow;
}

// TheSuperHackers @fix Judgement 16/12/2026 How far in front of the scene particles of this width
// fade: a quarter of their width (half their radius), at most the set distance. With one distance
// for all, a small impact (a rocket hitting a wall or the ground, hardly wider than the distance)
// lay wholly inside it and vanished (user 16/12/2026: "the rockets have no explosion on the ground
// or at the building"); big explosions keep the full distance. Rounded to 0.5, 1, 2, 4, 8 ...,
// so that sorted particles of different systems mostly still share one draw.
float Renderer::Soft_Particle_Distance(float particle_size)
{
    const float wanted = particle_size * 0.25f;
    float step = 0.5f;
    while (step * 1.5f < wanted && step < SoftDistance)
    {
        step *= 2.0f;
    }
    return step < SoftDistance ? step : SoftDistance;
}

// The render state keeps the fade distance: the sorting renderer sets it again as it was, and
// draws with the same distance stay one draw.
void Renderer::Set_Soft_Particles(float fade_distance)
{
    RenderState.soft_particles = fade_distance;
}

void Renderer::Set_Particle_Billboard(bool billboard)
{
    RenderState.particle_billboard = billboard;
}

void Renderer::Set_Model_Mesh(bool model)
{
    RenderState.model_mesh = model;
}

void Renderer::Set_Damage_Marks(const RenderDamageMarks * marks)
{
    DamageMarksNow = marks;
}

void Renderer::Set_Skin_Bones(const float * bones, unsigned count)
{
    SkinNow = bones != nullptr && Device && SkinConstants;
    if (!SkinNow)
    {
        return;
    }
    WWASSERT(count <= render::MaxSkinBones);
    rhi::CommandContext & context = Device->context();
    render::SkinConstants * c = static_cast<render::SkinConstants *>(context.map(SkinConstants.get(), rhi::MapMode::WriteDiscard));
    const float on[4] = { 1.0f, 0.0f, 0.0f, 0.0f };
    std::memcpy(c->info, on, sizeof(on));
    std::memcpy(c->bones, bones, size_t(count) * 12 * sizeof(float));
    context.unmap(SkinConstants.get());
}

void Renderer::Set_Glow_Untextured(bool glow)
{
    GlowUntextured = glow;
}

void Renderer::Set_Pixel_Lights(const RenderPixelLight * lights, int count)
{
    if (count < 0 || lights == nullptr)
    {
        count = 0;
    }
    if (count > int(render::MaxPixelLights))
    {
        count = int(render::MaxPixelLights);
    }
    if (count == 0 && PixelLightFrame.info[0] == 0.0f)
    {
        return;
    }
    PixelLightFrame.info[0] = float(count);
    for (int i = 0; i < count; ++i)
    {
        const RenderPixelLight & l = lights[i];
        PixelLightFrame.position[i][0] = l.position[0];
        PixelLightFrame.position[i][1] = l.position[1];
        PixelLightFrame.position[i][2] = l.position[2];
        PixelLightFrame.position[i][3] = l.outer;
        PixelLightFrame.diffuse[i][0] = l.diffuse[0];
        PixelLightFrame.diffuse[i][1] = l.diffuse[1];
        PixelLightFrame.diffuse[i][2] = l.diffuse[2];
        PixelLightFrame.diffuse[i][3] = l.inner;
        PixelLightFrame.ambient[i][0] = l.ambient[0];
        PixelLightFrame.ambient[i][1] = l.ambient[1];
        PixelLightFrame.ambient[i][2] = l.ambient[2];
        PixelLightFrame.ambient[i][3] = l.farAttenuation ? 1.0f : 0.0f;
    }
    PixelLightsChanged = true;
}

void Renderer::Set_Terrain_Normals(const float * normals, int width, int height, float scale, float offset)
{
    TerrainNormalMap.reset();
    if (normals == nullptr || width < 2 || height < 2)
    {
        TerrainNormalData.clear();
        TerrainNormalWidth = TerrainNormalHeight = 0;
        return;
    }
    TerrainNormalData.assign(normals, normals + size_t(width) * size_t(height) * 4);
    TerrainNormalWidth = width;
    TerrainNormalHeight = height;
    PixelLightFrame.info[1] = scale;
    PixelLightFrame.info[2] = offset;
    PixelLightFrame.normalSize[0] = float(width);
    PixelLightFrame.normalSize[1] = float(height);
    PixelLightsChanged = true;
}

// The terrain and the roads take their lit variant: there are lights this frame and normals.
static bool Pixel_Lights_Active()
{
    return PixelLightFrame.info[0] > 0.0f && TerrainNormalWidth > 0 && Device != nullptr;
}

// The lights (b5) of a lit draw; false if the buffer could not be made (the shader then finds
// no lights: unbound constants read zero).
static bool Bind_Pixel_Light_Constants(rhi::CommandContext & context)
{
    if (!PixelLightBuffer)
    {
        PixelLightBuffer = Device->createBuffer(
            { sizeof(render::PixelLightConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "PixelLights" });
        PixelLightsChanged = true;
        if (!PixelLightBuffer)
        {
            Backend_Log("pixel light buffer failed: %s", Device->lastError().c_str());
            return false;
        }
    }
    if (PixelLightsChanged)
    {
        std::memcpy(context.map(PixelLightBuffer.get(), rhi::MapMode::WriteDiscard), &PixelLightFrame, sizeof(PixelLightFrame));
        context.unmap(PixelLightBuffer.get());
        PixelLightsChanged = false;
    }
    context.setConstantBuffer(rhi::ShaderStage::Pixel, render::lightslot::Constants, PixelLightBuffer.get());
    return true;
}

// The lights (b5) and the normals (t6) of a lit terrain or road draw.
static bool Bind_Pixel_Lights(rhi::CommandContext & context)
{
    if (!Bind_Pixel_Light_Constants(context))
    {
        return false;
    }
    if (!TerrainNormalMap)
    {
        rhi::TextureDesc desc;
        desc.width = uint32_t(TerrainNormalWidth);
        desc.height = uint32_t(TerrainNormalHeight);
        desc.format = rhi::Format::R32G32B32A32_Float;
        desc.usage = rhi::ResourceUsage::Immutable;
        desc.debugName = "TerrainNormals";
        rhi::SubresourceData data;
        data.data = TerrainNormalData.data();
        data.rowPitch = uint32_t(TerrainNormalWidth) * 4 * sizeof(float);
        TerrainNormalMap = Device->createTexture(desc, std::span<const rhi::SubresourceData>(&data, 1));
        if (!TerrainNormalMap)
        {
            Backend_Log("terrain normals %dx%d failed: %s", TerrainNormalWidth, TerrainNormalHeight, Device->lastError().c_str());
            TerrainNormalData.clear();
            TerrainNormalWidth = TerrainNormalHeight = 0;
            return false;
        }
    }
    context.setTexture(rhi::ShaderStage::Pixel, render::lightslot::Normals, TerrainNormalMap.get());
    return true;
}

// A material draw takes the lit variant: its light environment asks for the lights per pixel,
// there are lights this frame and the draw is lit (the lights add to the lit colour only).
static bool Object_Pixel_Lights_Active()
{
    return ObjectPixelLights && PixelLightFrame.info[0] > 0.0f && Device != nullptr && DrawDevice.material.lighting;
}

// A material draw takes relief and gloss: an opaque lit model with a texture of its own (not a
// mapped environment) in the 3D view. Not the soldiers (skins): cloth neither shines nor has gaps.
static bool Surface_Model_Draw()
{
    return RenderState.model_mesh && !SkinNow && !DrawDevice.blendEnable && Device != nullptr
        && DrawDevice.material.lighting && DrawDevice.stages[0].texture != nullptr
        && DrawDevice.stages[0].mapping.input == render::MappingInput::VertexUV && !DrawDevice.stages[0].mapping.projected
        // The lit vertex part goes with the lights per pixel: not where the object has them in its vertex lights.
        && (ObjectPixelLights || PixelLightFrame.info[0] == 0.0f);
}

// Lit panes at night: buildings, but not the textures in the player's colour ("#colour#name",
// W3DAssetManager.cpp Munge_Texture_Name): a blue player's plates are no glass.
static NightLight Night_Light_Of_Draw()
{
    const TextureBaseClass * texture = RenderState.Textures[0];
    if (NightWindows <= 0.0f || ObjectNightLights == 0 || texture == nullptr || texture->Get_Texture_Name()[0] == '#')
    {
        return NightNone;
    }
    // Dark panes only in the textures that have some (jgx..., the buildings of the superweapon general).
    // By colour alone tanks, blue roofs, trims and badges would be lit too.
    const bool glass = _strnicmp(texture->Get_Texture_Name().str(), "jgx", 3) == 0;
    return (glass && (ObjectNightLights & LightEnvironmentClass::NIGHT_PANES)) ? NightPanes : NightPainted;
}

static bool Surface_Detail_Active()
{
    return (SurfaceDetail[0] > 0.0f || (NightWindows > 0.0f && ObjectNightLights != 0)) && Surface_Model_Draw();
}

static void Bind_Surface_Constants(rhi::CommandContext & context, NightLight night)
{
    std::unique_ptr<rhi::Buffer> & buffer = SurfaceConstants[night];
    if (!buffer)
    {
        const float values[4] = { SurfaceDetail[0], SurfaceDetail[1], SurfaceDetail[2], night == NightPanes ? NightWindows : night == NightPainted ? -NightWindows : 0.0f };
        buffer = Device->createBuffer(
            { sizeof(values), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "SurfaceDetail" });
        if (!buffer)
        {
            Backend_Log("surface detail buffer failed: %s", Device->lastError().c_str());
            return;
        }
        std::memcpy(context.map(buffer.get(), rhi::MapMode::WriteDiscard), values, sizeof(values));
        context.unmap(buffer.get());
    }
    context.setConstantBuffer(rhi::ShaderStage::Pixel, 9, buffer.get());
}

static void Bind_Surface_Detail(rhi::CommandContext & context, NightLight night)
{
    Bind_Surface_Constants(context, night);
    context.setConstantBuffer(rhi::ShaderStage::Pixel, render::w3dslot::VertexConstants, VertexConstants.get()); // the scene's lights
}

// The lights (b5) and camera to world (b6) of a lit material draw, with the view of the draw.
static void Bind_Object_Pixel_Lights(rhi::CommandContext & context)
{
    Bind_Pixel_Light_Constants(context);
    if (!PixelLightViewBuffer)
    {
        PixelLightViewBuffer = Device->createBuffer(
            { sizeof(render::PixelLightViewConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "PixelLightView" });
        PixelLightViewSet = false;
        if (!PixelLightViewBuffer)
        {
            Backend_Log("pixel light view buffer failed: %s", Device->lastError().c_str());
            return;
        }
    }
    // The view is rigid (a rotation, mirrored for the water's reflection, and a move): its
    // rotation transposed and the move taken back give camera space to world space.
    const Matrix4x4 & view = DrawDevice.view;
    render::PixelLightViewConstants c = {};
    for (int row = 0; row < 3; ++row)
    {
        float move = 0.0f;
        for (int col = 0; col < 3; ++col)
        {
            c.viewToWorld[row][col] = view[col][row];
            move -= view[col][row] * view[col][3];
        }
        c.viewToWorld[row][3] = move;
    }
    if (!PixelLightViewSet || std::memcmp(&c, &PixelLightViewNow, sizeof(c)) != 0)
    {
        PixelLightViewNow = c;
        PixelLightViewSet = true;
        std::memcpy(context.map(PixelLightViewBuffer.get(), rhi::MapMode::WriteDiscard), &c, sizeof(c));
        context.unmap(PixelLightViewBuffer.get());
    }
    context.setConstantBuffer(rhi::ShaderStage::Pixel, render::lightslot::View, PixelLightViewBuffer.get());
}

bool Renderer::Are_Soft_Particles_On()
{
    return SoftOn;
}

void Renderer::Begin_Post_Effects(const RenderPostEffectsDesc & effects)
{
    WWASSERT(Is_Main_Thread());
    GlowCapture = false;
    OcclusionPending = true;
    SoftOn = effects.soft_particles && effects.soft_particle_distance > 0.0f && Device != nullptr;
    GroundDetailOn = effects.ground_detail;
    SoftDistance = effects.soft_particle_distance;
    ParticleMipBias = effects.particle_mip_bias;
    ModelMipBias = effects.model_mip_bias;
    SurfaceDetail[0] = effects.surface_bump;
    SurfaceDetail[1] = effects.surface_gloss;
    SurfaceDetail[2] = effects.surface_sky;
    NightWindows = effects.night_windows;
    WaterSurface[0] = effects.water_surface;
    WaterSurface[1] = effects.water_seconds;
    for (int i = 0; i < 4; ++i)
    {
        WaterSurface[2 + i] = effects.water_sun[i];
    }
    if (!effects.bloom || !(effects.bloom_strength > 0.0f) || !Device || PostFailed)
    {
        return;
    }
    if (Bound.texture != nullptr || Bound.proxied != nullptr)
    {
        return;
    }
    const uint32_t width = Device->backBufferWidth();
    const uint32_t height = Device->backBufferHeight();
    const uint32_t samples = Bound.color != nullptr ? Bound.color->desc().sampleCount : 1;
    if (!GlowSource || GlowSource->desc().width != width || GlowSource->desc().height != height
        || GlowSource->desc().sampleCount != samples)
    {
        GlowSource.reset();
        GlowResolved.reset();
        rhi::TextureDesc desc;
        desc.width = width;
        desc.height = height;
        desc.format = rhi::Format::R16G16B16A16_Float;
        desc.sampleCount = samples;
        desc.bind = samples > 1 ? rhi::BindFlags::RenderTarget : rhi::BindFlags::RenderTarget | rhi::BindFlags::ShaderResource;
        desc.debugName = "GlowSource";
        GlowSource = Device->createTexture(desc);
        if (GlowSource && samples > 1)
        {
            desc.sampleCount = 1;
            desc.bind = rhi::BindFlags::ShaderResource;
            desc.debugName = "GlowResolved";
            GlowResolved = Device->createTexture(desc);
        }
        if (!GlowSource || (samples > 1 && !GlowResolved))
        {
            Backend_Log("glow target %ux%u (%u samples) failed: %s", width, height, samples, Device->lastError().c_str());
            GlowSource.reset();
            GlowResolved.reset();
            PostFailed = true;
            return;
        }
    }
    const float black[4] = { 0.0f, 0.0f, 0.0f, 0.0f };
    Device->context().clearColor(GlowSource.get(), black);
    GlowCapture = true;
}

// PostPicture: the picture so far, one sample per pixel (the end of the world's picture, the water).
static bool Copy_Picture(uint32_t width, uint32_t height)
{
    if (!PostPicture || PostPicture->desc().width != width || PostPicture->desc().height != height)
    {
        rhi::TextureDesc desc;
        desc.width = width;
        desc.height = height;
        desc.format = rhi::Format::B8G8R8A8_UNorm;
        desc.bind = rhi::BindFlags::ShaderResource;
        desc.debugName = "PostPicture";
        PostPicture = Device->createTexture(desc);
        if (!PostPicture)
        {
            Backend_Log("post effect picture %ux%u failed: %s", width, height, Device->lastError().c_str());
            return false;
        }
    }
    // The picture so far: multisampled, resolved as at the end of the frame (in linear
    // light); otherwise copied from GammaPicture or the swap chain's buffer.
    rhi::CommandContext & context = Device->context();
    if (MultisampleColor)
    {
        if (!context.resolveGammaCorrect(PostPicture.get(), MultisampleColor.get()))
        {
            context.copyTexture(PostPicture.get(), MultisampleColor.get());
        }
    }
    else
    {
        context.copyTextureRegion(PostPicture.get(), 0, 0, GammaPicture.get(), nullptr);
    }
    return true;
}

void Renderer::Apply_Post_Effects(const RenderPostEffectsDesc & effects)
{
    WWASSERT(Is_Main_Thread());
    render::PostEffectSettings settings;
    settings.bloom = effects.bloom;
    settings.bloomStrength = effects.bloom_strength;
    settings.bloomThreshold = effects.bloom_threshold;
    settings.bloomKnee = effects.bloom_threshold * 0.5f;
    settings.bloomLimit = effects.bloom_limit;
    settings.bloomSourceLimit = effects.bloom_source_limit;
    settings.debugGlow = effects.bloom_debug;
    settings.sharpness = effects.sharpness;
    settings.grading = effects.grading;
    settings.shockwaveCount = 0;
    for (int i = 0; i < effects.shockwave_count && i < render::PostEffectSettings::MaxShockwaves; ++i)
    {
        for (int k = 0; k < 4; ++k)
        {
            settings.shockwaves[i][k] = effects.shockwaves[i][k];
        }
        ++settings.shockwaveCount;
    }
    settings.lensFlareCount = 0;
    for (int i = 0; i < effects.lens_flare_count && i < render::PostEffectSettings::MaxLensFlares; ++i)
    {
        for (int k = 0; k < 4; ++k)
        {
            settings.lensFlares[i][k] = effects.lens_flares[i][k];
            settings.lensFlareColors[i][k] = effects.lens_flare_colors[i][k];
        }
        ++settings.lensFlareCount;
    }
    if (effects.heat_shimmer > 0.0f && Device)
    {
        settings.heatShimmer = effects.heat_shimmer * float(Device->backBufferHeight()) / 1080.0f;
        settings.time = effects.time_seconds;
    }
    OcclusionPending = false;
    SurfaceDetail[0] = 0.0f;
    NightWindows = 0.0f;
    WaterSurface[0] = 0.0f;
    const bool captured = GlowCapture;
    GlowCapture = false;
    SoftOn = false;
    GroundDetailOn = false;
    if (GlowBound)
    {
        Bind_Glow_Target(false);
    }
    // Nothing glows without its texture (bloom off or not begun): the finish alone.
    if (!captured)
    {
        settings.bloom = false;
    }
    if (!settings.anyActive() || !Device || PostFailed)
    {
        return;
    }
    // Only on the picture of the back buffer, not while the game draws into a texture.
    if (Bound.texture != nullptr || Bound.proxied != nullptr)
    {
        return;
    }
    if (!Post)
    {
        std::string error;
        Post = render::PostEffects::create(*Device, &error);
        if (!Post)
        {
            Backend_Log("post effects failed: %s", error.c_str());
            PostFailed = true;
            return;
        }
    }
    const uint32_t width = Device->backBufferWidth();
    const uint32_t height = Device->backBufferHeight();
    if (!Copy_Picture(width, height))
    {
        return;
    }
    rhi::CommandContext & context = Device->context();
    // What glowed, one sample per pixel.
    const rhi::Texture * glow = settings.glowActive() ? GlowSource.get() : nullptr;
    if (glow != nullptr && GlowResolved)
    {
        context.copyTexture(GlowResolved.get(), GlowSource.get());
        glow = GlowResolved.get();
    }
    if (!Post->apply(*Device, *PostPicture, glow, Bound.color, width, height, settings))
    {
        Backend_Log("post effects: glow textures for %ux%u failed: %s", width, height, Device->lastError().c_str());
    }
    // The draws set everything else again (pipeline, textures, samplers, constants, viewport).
    context.setRenderTargets(Bound.color, Bound.depth);
    GlowBound = false;
}

void Renderer::Flip_To_Primary()
{
    // Direct3D 8 presented once more in full screen when an odd frame was showing, so the
    // first buffer of its flip chain was the visible one. The flip model shows the last
    // presented frame: nothing to do.
}

void Renderer::Clear(bool clear_color, bool clear_z_stencil, const Vector3 & color,
                     float dest_alpha, float z, unsigned int stencil)
{
    WWASSERT(Is_Main_Thread());
    if (!Device)
    {
        return;
    }
    // Direct3D 8 clears the viewport only. A clear of part of the target comes with the
    // draws (Weg Schritt 6f).
    if (Viewport.x != 0 || Viewport.y != 0 || Viewport.width != Bound.width || Viewport.height != Bound.height)
    {
        Report_Missing("clear of a part of the target");
        return;
    }
    rhi::CommandContext & context = Device->context();
    if (clear_color)
    {
        // The colour as Direct3D 8 got it: packed into 8 bits per channel.
        const Vector4 packed = Unpack_Color(Pack_Color(color, dest_alpha));
        const float rgba[4] = { packed.X, packed.Y, packed.Z, packed.W };
        // A texture drawn through the proxy is cleared whole in itself, then goes into the
        // proxy again (Bind_Texture_Target).
        context.clearColor(Bound.color, rgba);
        Refill_Proxy();
    }
    if (clear_z_stencil && Bound.depth != nullptr)
    {
        if (Bound.proxied != nullptr)
        {
            // Direct3D 8 cleared the corner of the shared depth buffer under the target. The
            // game never does (the texture shadows clear colour only, TexProjectClass).
            Report_Missing("clear of the depth buffer under a render target smaller than the back buffer");
        }
        else
        {
            context.clearDepthStencil(Bound.depth, rhi::ClearFlags::DepthStencil, z, (uint8_t)stencil);
        }
    }
}

void Renderer::Set_Viewport(const RenderViewport & viewport)
{
    // Kept for Clear and the draws; the device gets it with each draw (Set_Draw_Viewport,
    // where the half pixel goes in).
    Viewport = viewport;
}

static void Bind_Stage_Texture(unsigned stage, render::Texture * texture);

void Renderer::Invalidate_Cached_Render_States()
{
    RenderChanged = 0;
    // DX8Wrapper::Invalidate_Cached_Render_States sets every stage's texture to null on the
    // device ("otherwise app will not be able to set it to null because of redundant state
    // checker").
    for (unsigned i = 0; i < MAX_TEXTURE_STAGES; ++i)
    {
        Bind_Stage_Texture(i, nullptr);
    }
    ShaderClass::Invalidate();
    // Need to explicitly set render_state texture pointers to null. MW
    Release_Render_State();
}

//-----------------------------------------------------------------------------
// Render targets, the screen copy and reading the target back
//
// Direct3D 8 draws into a texture with the back buffer's depth buffer when the texture has
// no depth texture of its own (DX8Wrapper::Set_Render_Target with the default depth buffer):
// the depth buffer may be larger than the texture, and the draws test against and write
// into its top left corner. Direct3D 11 binds a depth buffer only with a colour target of
// the same size. A texture smaller than the back buffer is therefore drawn through Proxy, a
// colour target of the back buffer's size in the texture's format: on binding, the texture
// is copied into Proxy's top left corner, the draws use the real depth buffer, and on
// leaving (or before the texture is read) the corner is copied back. Depth and stencil are
// then exactly what Direct3D 8 had, also what is left in the depth buffer afterwards.
// The game's only such target is the 512 x 512 one of the texture shadows
// (W3DProjectedShadow, Shadow = SHADOW_PROJECTION, mods only); it is drawn before the
// frame clears the depth buffer, so it tests against the depth of the frame before.
// A texture larger than the depth buffer Direct3D 8 refused (D3DERR_INVALIDCALL): the
// draws went on into the target bound before. The same here.
//-----------------------------------------------------------------------------

static render::Texture * Texture_Of(RenderTextureHandle * texture)
{
    return reinterpret_cast<render::Texture*>(texture);
}

// A colour target of the back buffer's size in the storage format of the texture.
static bool Make_Proxy(const render::Texture & texture)
{
    const rhi::Format format = texture.resource()->storage().format;
    if (Proxy && Proxy->desc().format == format
        && Proxy->desc().width == Device->backBufferWidth() && Proxy->desc().height == Device->backBufferHeight())
    {
        return true;
    }
    Proxy.reset();
    rhi::TextureDesc desc;
    desc.width = Device->backBufferWidth();
    desc.height = Device->backBufferHeight();
    desc.mipLevels = 1;
    desc.format = format;
    desc.bind = rhi::BindFlags::RenderTarget;
    desc.debugName = "RenderTargetProxy";
    Proxy = Device->createTexture(desc);
    if (!Proxy)
    {
        Backend_Log("render target proxy failed: %s", Device->lastError().c_str());
        return false;
    }
    return true;
}

// What was drawn into the proxied texture, from the proxy's corner into the texture.
static void Flush_Proxy()
{
    if (Bound.proxied != nullptr)
    {
        const rhi::Rect corner = { 0, 0, (int32_t)Bound.width, (int32_t)Bound.height };
        Device->context().copyTextureRegion(Bound.color, 0, 0, Proxy.get(), &corner);
    }
}

// The proxied texture into the proxy's corner, so the draws go on from what it holds.
static void Refill_Proxy()
{
    if (Bound.proxied != nullptr)
    {
        Device->context().copyTextureRegion(Proxy.get(), 0, 0, Bound.color, nullptr);
    }
}

// Before the CPU reads or copies a texture: what was drawn into it so far.
static void Sync_From_Target(const render::Texture * texture)
{
    if (texture != nullptr && texture == Bound.proxied)
    {
        Flush_Proxy();
    }
}

// After the CPU changed a texture: the draws into it go on from the new content.
static void Sync_To_Target(const render::Texture * texture)
{
    if (texture != nullptr && texture == Bound.proxied)
    {
        Refill_Proxy();
    }
}

// Binds level 0 of a texture (and its own depth texture, if any) as Direct3D 8's
// SetRenderTarget did. False if Direct3D 8 would have refused it; the target bound before
// stays then.
static bool Bind_Texture_Target(render::Texture * texture, render::Texture * depth)
{
    rhi::Texture * color = texture->gpuTexture();
    if (color == nullptr)
    {
        Backend_Log("render target: the texture has no GPU texture");
        return false;
    }
    // The target bound so far gets what was drawn into it before Proxy may change.
    Flush_Proxy();

    const unsigned width = texture->levelWidth(0);
    const unsigned height = texture->levelHeight(0);
    BoundTarget target;
    target.color = color;
    target.format = texture->format();
    target.width = width;
    target.height = height;
    target.texture = texture;
    if (depth != nullptr)
    {
        // A depth texture of its own: DX8Wrapper::Create_Render_Target with a depth format
        // makes both the same size. Nothing in the game makes one (no ZTextureClass is
        // created); another size is not done.
        if (depth->levelWidth(0) != width || depth->levelHeight(0) != height || depth->gpuTexture() == nullptr)
        {
            Report_Missing("render target with a depth texture of another size");
            return false;
        }
        target.depth = depth->gpuTexture();
    }
    else if (width > Device->backBufferWidth() || height > Device->backBufferHeight())
    {
        Backend_Log("render target %ux%u larger than the depth buffer %ux%u: refused, as Direct3D 8 refused it",
            width, height, Device->backBufferWidth(), Device->backBufferHeight());
        return false;
    }
    else if (MultisampleCount > 0)
    {
        // Direct3D 8 paired the texture with the multisampled depth buffer; what it drew
        // then is not measured (only the texture shadows of mods get here; the screen copy
        // is refused with multisampling). Direct3D 11 cannot pair them: drawn without depth.
        Report_Missing("drawing into a texture with the multisampled depth buffer (drawn without depth)");
        target.depth = nullptr;
    }
    else
    {
        target.depth = DepthBuffer.get();
        if (width != Device->backBufferWidth() || height != Device->backBufferHeight())
        {
            if (!Make_Proxy(*texture))
            {
                return false;
            }
            target.proxied = texture;
        }
    }
    Bind_Target(target);
    Refill_Proxy();
    return true;
}

// The game's render target is the back buffer again (DX8Wrapper::Set_Render_Target(nullptr)).
static void Leave_Texture_Target()
{
    Flush_Proxy();
    Bound.proxied = nullptr;
    if (TargetTexture != nullptr)
    {
        TargetTexture->release();
        TargetTexture = nullptr;
    }
    if (TargetDepth != nullptr)
    {
        TargetDepth->release();
        TargetDepth = nullptr;
    }
    RenderToTexture = false;
}

// Binds the render target the game set (after the screen copy).
static void Rebind_Game_Target()
{
    if (TargetTexture == nullptr || !Bind_Texture_Target(TargetTexture, TargetDepth))
    {
        Set_Back_Buffer_Target();
    }
}

static void Release_Resource_State()
{
    Leave_Texture_Target();
    if (Bound.texture != nullptr)
    {
        Bound.texture->release();
    }
    Bound = BoundTarget();
    Proxy.reset();
    ScreenCopyReady = false;
    if (BackBufferSurface != nullptr)
    {
        BackBufferSurface->release();
        BackBufferSurface = nullptr;
    }
}

TextureClass * Renderer::Create_Render_Target(int width, int height, WW3DFormat format)
{
    // As DX8Wrapper::Create_Render_Target.
    if (!Device)
    {
        return nullptr;
    }
    // No format: the display format, the desktop's in a window (32 bits today), else the
    // chosen mode's.
    if (format == WW3D_FORMAT_UNKNOWN)
    {
        format = BitDepth == 16 ? WW3D_FORMAT_R5G6B5 : WW3D_FORMAT_X8R8G8B8;
    }
    // Direct3D 8 asked the card whether the format can be a render target
    // (Support_Render_To_Texture_Format, not measured; the game asks for A8R8G8B8 only).
    // Here the texture creation answers: it refuses formats that cannot be drawn into.

    // The width and height become equal and a power of two, from the smaller side.
    unsigned size = width;
    if (height > 0 && height < width)
    {
        size = height;
    }
    size = std::bit_ceil(size);
    size = std::min(size, MEASURED_MAX_TEXTURE_SIZE);

    TextureClass * texture = NEW_REF(TextureClass, (size, size, format, MIP_LEVELS_1, TextureClass::POOL_DEFAULT, true));
    if (texture->Peek_Render_Texture() == nullptr)
    {
        Backend_Log("render target %ux%u failed", size, size);
        REF_PTR_RELEASE(texture);
    }
    return texture;
}

void Renderer::Set_Render_Target_With_Z(TextureClass * texture, ZTextureClass * ztexture)
{
    WWASSERT(texture != nullptr);
    if (!Device || texture == nullptr)
    {
        return;
    }
    render::Texture * color = Texture_Of(texture->Peek_Render_Texture());
    render::Texture * depth = ztexture != nullptr ? Texture_Of(ztexture->Peek_Render_Texture()) : nullptr;
    WWASSERT(color != nullptr);
    if (color != nullptr && (color != TargetTexture || depth != TargetDepth))
    {
        color->addRef();
        if (depth != nullptr)
        {
            depth->addRef();
        }
        if (TargetTexture != nullptr)
        {
            TargetTexture->release();
        }
        if (TargetDepth != nullptr)
        {
            TargetDepth->release();
        }
        TargetTexture = color;
        TargetDepth = depth;
        Bind_Texture_Target(color, depth);
    }
    RenderToTexture = true;
}

void Renderer::Set_Default_Render_Target()
{
    // As DX8Wrapper::Set_Render_Target(nullptr): the device is set only when a texture was
    // the target, so the viewport stays otherwise.
    if (!Device)
    {
        return;
    }
    if (TargetTexture != nullptr)
    {
        Leave_Texture_Target();
        Set_Back_Buffer_Target();
    }
    RenderToTexture = false;
}

bool Renderer::Is_Render_To_Texture()
{
    return RenderToTexture;
}

// The screen copy (W3DShaderManager, screen filters): a render target of the size and
// format of the current target, drawn into with the current depth buffer. Starting and
// stopping set the device's target only, not the game's (as the Direct3D 8 renderer).
TextureClass * Renderer::Create_Screen_Copy()
{
    if (!Device)
    {
        return nullptr;
    }
    ScreenCopyReady = false;
    // With multisampling Direct3D 8's back buffer was multisampled and the copy was refused
    // (TheSuperHackers fix in the Direct3D 8 renderer): the screen filters are off then.
    // The same answer here (resolving into the copy would allow them: a later improvement).
    if (MultisampleCount > 0)
    {
        return nullptr;
    }
    std::string error;
    render::Texture * texture = render::Texture::create2D(*Device, FormatSupport, Bound.width, Bound.height,
        Bound.format, 1, render::TexturePool::Default, true, &error);
    if (texture == nullptr)
    {
        Backend_Log("screen copy %ux%u failed: %s", Bound.width, Bound.height, error.c_str());
        return nullptr;
    }
    TextureClass * copy = NEW_REF(TextureClass, (reinterpret_cast<RenderTextureHandle*>(texture)));
    texture->release(); // the TextureClass holds its own reference
    ScreenCopyReady = true;
    return copy;
}

bool Renderer::Start_Rendering_To_Screen_Copy(TextureClass * copy)
{
    if (!Device || copy == nullptr || !ScreenCopyReady)
    {
        return false;
    }
    render::Texture * texture = Texture_Of(copy->Peek_Render_Texture());
    if (texture == nullptr || texture->gpuTexture() == nullptr)
    {
        return false;
    }
    // Made with the back buffer's size; after a resolution change it is made again.
    if (texture->levelWidth(0) != Device->backBufferWidth() || texture->levelHeight(0) != Device->backBufferHeight())
    {
        Backend_Log("screen copy %ux%u does not fit the depth buffer", texture->levelWidth(0), texture->levelHeight(0));
        return false;
    }
    Flush_Proxy();
    BoundTarget target;
    target.color = texture->gpuTexture();
    target.depth = DepthBuffer.get();
    target.format = texture->format();
    target.width = texture->levelWidth(0);
    target.height = texture->levelHeight(0);
    target.texture = texture;
    Bind_Target(target);
    return true;
}

bool Renderer::Stop_Rendering_To_Screen_Copy()
{
    if (!Device || !ScreenCopyReady)
    {
        return false;
    }
    Rebind_Game_Target();
    // Stage 0 for drawing the copy, as the game set it here (W3DShaderManager::endRenderToTexture;
    // the copy is not a power of 2 in size): clamp, linear, no mip. The screen filters
    // (Draw_Motion_Blur, Draw_Monochrome ...) bind the copy without applying its filter and
    // sample it this way. ADDRESSW has no 2D texture to act on.
    DrawDevice.stages[0].addressU = rhi::AddressMode::Clamp;
    DrawDevice.stages[0].addressV = rhi::AddressMode::Clamp;
    DrawDevice.stages[0].minFilter = TexFilter::Linear;
    DrawDevice.stages[0].magFilter = TexFilter::Linear;
    DrawDevice.stages[0].mipFilter = TexFilter::None;
    return true;
}

void Renderer::Release_Screen_Copy(TextureClass * copy)
{
    REF_PTR_RELEASE(copy);
    ScreenCopyReady = false;
}

// Copies a rectangle of the current render target into buf, rows of width texels each
// padded to 4 bytes (a Direct3D 8 image surface of that size). Returns the bytes copied, at
// most buf_size; 0 if the rectangle is not inside the target.
int Renderer::Read_Render_Target_Rect(int x, int y, int width, int height, void * buf, int buf_size)
{
    if (!Device || x < 0 || y < 0 || width <= 0 || height <= 0
        || unsigned(x + width) > Bound.width || unsigned(y + height) > Bound.height)
    {
        return 0;
    }
    const render::TextureFormatInfo * info = render::textureFormatInfo(Bound.format);
    if (info == nullptr || info->compressed)
    {
        return 0;
    }
    // A proxied texture is the proxy's top left corner; render targets are stored in their
    // Direct3D 8 layout (TextureResource), the back buffer as B8G8R8A8 = A8R8G8B8.
    const rhi::Texture * source = Bound.proxied != nullptr ? Proxy.get() : Bound.color;
    if (source != nullptr && source == MultisampleColor.get())
    {
        // Read from the resolved back buffer (as Refresh_Back_Buffer_Surface).
        Resolve_Back_Buffer();
        source = GammaPicture.get();
    }
    std::vector<uint8_t> data;
    if (!Device->readTexture(source, 0, data))
    {
        Backend_Log("reading the render target failed: %s", Device->lastError().c_str());
        return 0;
    }
    const size_t source_pitch = source != nullptr
        ? rhi::rowPitch(source->desc().format, source->desc().width)
        : rhi::rowPitch(rhi::Format::B8G8R8A8_UNorm, Device->backBufferWidth());
    const size_t row_bytes = size_t(width) * info->bytes;
    const size_t pitch = (row_bytes + 3) & ~size_t(3);
    std::vector<uint8_t> image(pitch * height, 0);
    for (int row = 0; row < height; ++row)
    {
        memcpy(image.data() + row * pitch, data.data() + (y + row) * source_pitch + size_t(x) * info->bytes, row_bytes);
    }
    const int result = (int)image.size() < buf_size ? (int)image.size() : buf_size;
    memcpy(buf, image.data(), result);
    return result;
}

//-----------------------------------------------------------------------------
// The deferred draw state (renderstate.h), with the reference counting of DX8Wrapper:
// the state holds a reference to its material, textures and buffers, the buffers also an
// engine reference while they are set.
//-----------------------------------------------------------------------------

void Renderer::Set_Shader(const ShaderClass & shader)
{
    if (!ShaderClass::ShaderDirty && ((unsigned&)shader == (unsigned&)RenderState.shader))
    {
        return;
    }
    RenderState.shader = shader;
    RenderChanged |= SHADER_CHANGED;
}

void Renderer::Set_Material(const VertexMaterialClass * material)
{
    REF_PTR_SET(RenderState.material, const_cast<VertexMaterialClass*>(material));
    RenderChanged |= MATERIAL_CHANGED;
}

void Renderer::Set_Texture(unsigned stage, TextureBaseClass * texture)
{
    WWASSERT(stage < (unsigned)MEASURED_MAX_SIMULTANEOUS_TEXTURES);
    if (texture == RenderState.Textures[stage])
    {
        return;
    }
    REF_PTR_SET(RenderState.Textures[stage], texture);
    RenderChanged |= (TEXTURE0_CHANGED << stage);
}

//-----------------------------------------------------------------------------
// Applying the draw state to the device (DrawDevice), as DX8Wrapper::Apply_Render_State_Changes
// and the Apply_* functions of the Direct3D 8 renderer change the device.
//-----------------------------------------------------------------------------

// DX8Wrapper::Apply_Shader: only the states whose bits changed since the last apply (all of
// them after ShaderClass::Invalidate). What the material shader reads from the bits
// themselves (colour equation, specular, depth, culling) needs no device copy; the device
// copy is kept for what other calls also set (blending, alpha reference) and for fog, which
// also depends on the scene fog at the time of the apply. current and dirty are
// ShaderClass::CurrentShader and ShaderDirty (the renderer's, passed by Renderer).
static void Apply_Shader(const ShaderClass & shader, unsigned long & current, bool & dirty)
{
    const unsigned long bits = shader.Get_Bits();
    unsigned long diff = dirty ? 0xffffffffUL : (current ^ bits);
    if (!diff)
    {
        return;
    }
    current = bits;
    dirty = false;

    if (diff & (ShaderClass::MASK_COLORMASK | ShaderClass::MASK_SRCBLEND | ShaderClass::MASK_DSTBLEND | ShaderClass::MASK_ALPHATEST))
    {
        rhi::BlendFactor sf, df;
        render::materialBlendFactors(bits, sf, df);
        const bool on = sf != rhi::BlendFactor::One || df != rhi::BlendFactor::Zero;
        // SRCBLEND and DESTBLEND are written only when blending is on.
        if (on)
        {
            DrawDevice.srcBlend = sf;
            DrawDevice.dstBlend = df;
        }
        DrawDevice.blendEnable = on;
        // Direct3D 8 turns the test around (0xff - 0x60, LESSEQUAL) for a source blend of
        // INVSRCALPHA, which no ShaderClass value gives (entry 3 of the source table blends
        // with DESTCOLOR): alpha >= reference always.
        if (shader.Get_Alpha_Test() == ShaderClass::ALPHATEST_ENABLE)
        {
            DrawDevice.alphaReference = render::w3d::AlphaTestReference;
        }
        DrawDevice.alphaTest = shader.Get_Alpha_Test() == ShaderClass::ALPHATEST_ENABLE;
        diff &= ~(ShaderClass::MASK_COLORMASK | ShaderClass::MASK_SRCBLEND | ShaderClass::MASK_DSTBLEND | ShaderClass::MASK_ALPHATEST);
        if (!diff)
        {
            return;
        }
    }

    if (diff & ShaderClass::MASK_FOG)
    {
        // Is_Fog_Allowed is false only on PowerVR cards, below the minimum requirement.
        DrawDevice.fogOn = false;
        if (FogEnable)
        {
            switch (shader.Get_Fog_Func())
            {
            case ShaderClass::FOG_ENABLE:
                DrawDevice.fogOn = true;
                DrawDevice.fogColor = FogColor;
                break;
            case ShaderClass::FOG_SCALE_FRAGMENT:
                DrawDevice.fogOn = true;
                DrawDevice.fogColor = 0;
                break;
            case ShaderClass::FOG_WHITE:
                DrawDevice.fogOn = true;
                DrawDevice.fogColor = 0xffffff;
                break;
            default:
                break;
            }
        }
        diff &= ~ShaderClass::MASK_FOG;
        if (!diff)
        {
            return;
        }
    }

    // The operations of stages 0 and 1 (COLOROP ...): the material shader reads stage 0's from
    // the bits, stage 1's from the device copy. Setting stage 0's again ends the scorch marks,
    // smudges and grayscale draws, which had set their own over them.
    const unsigned long pri_mask = ShaderClass::MASK_PRIGRADIENT | ShaderClass::MASK_TEXTURING;
    const unsigned long sec_mask = ShaderClass::MASK_POSTDETAILALPHAFUNC | ShaderClass::MASK_POSTDETAILCOLORFUNC | ShaderClass::MASK_TEXTURING;
    if (diff & pri_mask)
    {
        if (ActiveEffect == DrawEffect::Scorches || ActiveEffect == DrawEffect::VertexAlpha || ActiveEffect == DrawEffect::Grayscale)
        {
            ActiveEffect = DrawEffect::Material;
        }
        DrawDevice.coloring = WW3D::Is_Coloring_Enabled();
        diff &= ~ShaderClass::MASK_PRIGRADIENT;
    }
    if (diff & sec_mask)
    {
        // Without texturing Direct3D 8 left stage 1 off.
        const bool texturing = shader.Get_Texturing() == ShaderClass::TEXTURING_ENABLE;
        DrawDevice.detailColorFunc = texturing ? unsigned(shader.Get_Post_Detail_Color_Func()) : unsigned(ShaderClass::DETAILCOLOR_DISABLE);
        DrawDevice.detailAlphaFunc = texturing ? unsigned(shader.Get_Post_Detail_Alpha_Func()) : unsigned(ShaderClass::DETAILALPHA_DISABLE);
        diff &= ~(ShaderClass::MASK_POSTDETAILCOLORFUNC | ShaderClass::MASK_POSTDETAILALPHAFUNC | ShaderClass::MASK_TEXTURING);
    }
    if (!diff)
    {
        return;
    }

    // With any other bit changed Direct3D 8 set SPECULARENABLE, ZFUNC, ZWRITEENABLE, CULLMODE and
    // ALPHATESTENABLE from the bits. The material shader reads specular from the bits
    // themselves; the others are kept, effects set them too.
    DrawDevice.depthFunc = static_cast<rhi::CompareFunc>(shader.Get_Depth_Compare());
    DrawDevice.depthWrite = shader.Get_Depth_Mask() != ShaderClass::DEPTH_WRITE_DISABLE;
    DrawDevice.cull = shader.Get_Cull_Mode() ? rhi::CullMode::Back : rhi::CullMode::None;
    DrawDevice.alphaTest = shader.Get_Alpha_Test() == ShaderClass::ALPHATEST_ENABLE;
}

// TextureClass::Apply / Apply_Null (Bind_Texture_Handle) and Apply_Texture_Filter set the
// stage's texture and filter.
static void Bind_Stage_Texture(unsigned stage, render::Texture * texture)
{
    DeviceStage & s = DrawDevice.stages[stage];
    if (texture != nullptr)
    {
        texture->addRef();
    }
    if (s.texture != nullptr)
    {
        s.texture->release();
    }
    s.texture = texture;
}

static void Transpose(float out[4][4], const Matrix4x4 & m)
{
    for (int r = 0; r < 4; ++r)
    {
        for (int c = 0; c < 4; ++c)
        {
            out[r][c] = m[c][r];
        }
    }
}

// DX8Wrapper::Apply_Texture_Mapping: matrix, coordinate source and count on the mapper's own
// stage, the bump matrix only from a bump mapper.
static void Apply_Texture_Mapping(unsigned stage, const TextureMapperClass::MappingStruct & mapping)
{
    if (stage >= MAX_TEXTURE_STAGES)
    {
        return;
    }
    DeviceStage & s = DrawDevice.stages[stage];
    Transpose(s.mapping.matrix, mapping.Matrix);
    s.mapping.transformed = true;
    switch (mapping.Input)
    {
    case TextureMapperClass::MAPPING_INPUT_CAMERA_NORMAL:     s.mapping.input = render::MappingInput::CameraNormal; break;
    case TextureMapperClass::MAPPING_INPUT_CAMERA_POSITION:   s.mapping.input = render::MappingInput::CameraPosition; break;
    case TextureMapperClass::MAPPING_INPUT_CAMERA_REFLECTION: s.mapping.input = render::MappingInput::CameraReflection; break;
    default:
        s.mapping.input = render::MappingInput::VertexUV;
        s.mapping.uvSet = mapping.UVSource;
        break;
    }
    s.mapping.projected = mapping.Projected;
    if (mapping.HasBumpMatrix)
    {
        s.bumpMatrix[0] = mapping.BumpMatrix[0][0];
        s.bumpMatrix[1] = mapping.BumpMatrix[0][1];
        s.bumpMatrix[2] = mapping.BumpMatrix[1][0];
        s.bumpMatrix[3] = mapping.BumpMatrix[1][1];
    }
}

// TEXCOORDINDEX = PASSTHRU | uv set, TEXTURETRANSFORMFLAGS = DISABLE: the vertex uv set as it is.
static void Set_Stage_Passthrough(unsigned stage, unsigned uv_set)
{
    render::TextureMapping & m = DrawDevice.stages[stage].mapping;
    m = render::TextureMapping();
    m.input = render::MappingInput::VertexUV;
    m.uvSet = uv_set;
}

static void Set_Material_Color(float out[3], const Vector4 & color)
{
    out[0] = color.X;
    out[1] = color.Y;
    out[2] = color.Z;
}

static render::MaterialColorSource To_Color_Source(VertexMaterialClass::ColorSourceType source)
{
    switch (source)
    {
    case VertexMaterialClass::COLOR1: return render::MaterialColorSource::Color1;
    case VertexMaterialClass::COLOR2: return render::MaterialColorSource::Color2;
    default:                          return render::MaterialColorSource::Material;
    }
}

// DX8Wrapper::Apply_Vertex_Material.
static void Apply_Vertex_Material(const VertexMaterialClass * material)
{
    render::MaterialColors & m = DrawDevice.material;
    if (material == nullptr)
    {
        // Lighting off, a white material from itself, the stages straight on their own uv set.
        m = render::MaterialColors();
        m.lighting = false;
        m.ambient[0] = m.ambient[1] = m.ambient[2] = 1.0f;
        m.diffuse[0] = m.diffuse[1] = m.diffuse[2] = 1.0f;
        m.opacity = 1.0f;
        m.specular[0] = m.specular[1] = m.specular[2] = 0.0f;
        m.emissive[0] = m.emissive[1] = m.emissive[2] = 0.0f;
        m.shininess = 1.0f;
        m.ambientSource = m.diffuseSource = m.emissiveSource = render::MaterialColorSource::Material;
        for (int i = 0; i < MeshBuilderClass::MAX_STAGES; ++i)
        {
            Set_Stage_Passthrough(i, i);
        }
        return;
    }

    const VertexMaterialClass::ColorsType & colors = material->Peek_Colors();
    Set_Material_Color(m.diffuse, colors.Diffuse);
    m.opacity = colors.Diffuse.W;
    Set_Material_Color(m.ambient, colors.Ambient);
    Set_Material_Color(m.specular, colors.Specular);
    Set_Material_Color(m.emissive, colors.Emissive);
    m.shininess = colors.Power;
    // Colouring (WW3D::Enable_Coloring) switches the lighting off, as in the Direct3D 8 renderer.
    m.lighting = WW3D::Is_Coloring_Enabled() ? false : material->Get_Lighting();
    m.ambientSource = To_Color_Source(material->Get_Ambient_Color_Source());
    m.diffuseSource = To_Color_Source(material->Get_Diffuse_Color_Source());
    m.emissiveSource = To_Color_Source(material->Get_Emissive_Color_Source());

    for (int i = 0; i < MeshBuilderClass::MAX_STAGES; ++i)
    {
        TextureMapperClass * mapper = material->Peek_Mapper(i);
        if (mapper)
        {
            // Get_Mapping advances time-variant mappers: once per apply, as Direct3D 8.
            TextureMapperClass::MappingStruct mapping;
            mapper->Get_Mapping(material->Get_UV_Source(i), mapping);
            Apply_Texture_Mapping(mapper->Get_Stage(), mapping);
        }
        else
        {
            Set_Stage_Passthrough(i, material->Get_UV_Source(i));
        }
    }
}

void Renderer::Apply_Render_State_Changes()
{
    if (!RenderChanged)
    {
        return;
    }
    if (RenderChanged & SHADER_CHANGED)
    {
        Apply_Shader(RenderState.shader, ShaderClass::CurrentShader, ShaderClass::ShaderDirty);
    }

    unsigned mask = TEXTURE0_CHANGED;
    for (int i = 0; i < MEASURED_MAX_SIMULTANEOUS_TEXTURES; ++i, mask <<= 1)
    {
        if (RenderChanged & mask)
        {
            if (RenderState.Textures[i])
            {
                RenderState.Textures[i]->Apply(i);
            }
            else
            {
                TextureBaseClass::Apply_Null(i);
            }
        }
    }

    if (RenderChanged & MATERIAL_CHANGED)
    {
        Apply_Vertex_Material(RenderState.material);
    }

    if (RenderChanged & LIGHTS_CHANGED)
    {
        unsigned light_mask = LIGHT0_CHANGED;
        for (unsigned index = 0; index < 4; ++index, light_mask <<= 1)
        {
            if (RenderChanged & light_mask)
            {
                DrawDevice.lightOn[index] = RenderState.LightEnable[index];
                if (RenderState.LightEnable[index])
                {
                    DrawDevice.lights[index] = RenderState.Lights[index];
                }
            }
        }
    }

    if (RenderChanged & WORLD_CHANGED)
    {
        DrawDevice.world = RenderState.world;
    }
    if (RenderChanged & VIEW_CHANGED)
    {
        DrawDevice.view = RenderState.view;
    }
    if (RenderChanged & VERTEX_BUFFER_CHANGED)
    {
        // Stream 0 only: the second stream is never set (MAX_VERTEX_STREAMS, legacy pipeline).
        const VertexBufferClass * vb = RenderState.vertex_buffers[0];
        if (vb)
        {
            switch (RenderState.vertex_buffer_types[0])
            {
            case BUFFER_TYPE_DX8:
            case BUFFER_TYPE_DYNAMIC_DX8:
                DrawDevice.vertexBuffer = Buffer_Of(static_cast<DX8VertexBufferClass*>(const_cast<VertexBufferClass*>(vb))->Peek_Render_Buffer());
                DrawDevice.vertexStride = vb->Format_Info().Get_Vertex_Size();
                DrawDevice.vertexFormat = vb->Format_Info().Get_Format();
                break;
            case BUFFER_TYPE_SORTING:
            case BUFFER_TYPE_DYNAMIC_SORTING:
                break;
            default:
                WWASSERT(0);
            }
        }
        else
        {
            DrawDevice.vertexBuffer = nullptr;
            DrawDevice.vertexStride = 0;
        }
    }
    if (RenderChanged & INDEX_BUFFER_CHANGED)
    {
        const IndexBufferClass * ib = RenderState.index_buffer;
        if (ib)
        {
            switch (RenderState.index_buffer_type)
            {
            case BUFFER_TYPE_DX8:
            case BUFFER_TYPE_DYNAMIC_DX8:
                DrawDevice.indexBuffer = Buffer_Of(static_cast<DX8IndexBufferClass*>(const_cast<IndexBufferClass*>(ib))->Peek_Render_Buffer());
                DrawDevice.baseVertex = RenderState.index_base_offset + RenderState.vba_offset;
                break;
            case BUFFER_TYPE_SORTING:
            case BUFFER_TYPE_DYNAMIC_SORTING:
                break;
            default:
                WWASSERT(0);
            }
        }
        else
        {
            DrawDevice.indexBuffer = nullptr;
            DrawDevice.baseVertex = 0;
        }
    }

    RenderChanged &= (WORLD_IDENTITY | VIEW_IDENTITY);
}

void Renderer::Get_Render_State(RenderStateStruct & state)
{
    state = RenderState;
}

void Renderer::Set_Render_State(const RenderStateStruct & state)
{
    if (RenderState.index_buffer)
    {
        RenderState.index_buffer->Release_Engine_Ref();
    }
    for (unsigned i = 0; i < MAX_VERTEX_STREAMS; ++i)
    {
        if (RenderState.vertex_buffers[i])
        {
            RenderState.vertex_buffers[i]->Release_Engine_Ref();
        }
    }

    RenderState = state;
    RenderChanged = 0xffffffff;

    if (RenderState.index_buffer)
    {
        RenderState.index_buffer->Add_Engine_Ref();
    }
    for (unsigned i = 0; i < MAX_VERTEX_STREAMS; ++i)
    {
        if (RenderState.vertex_buffers[i])
        {
            RenderState.vertex_buffers[i]->Add_Engine_Ref();
        }
    }
}

void Renderer::Release_Render_State()
{
    if (RenderState.index_buffer)
    {
        RenderState.index_buffer->Release_Engine_Ref();
    }
    for (unsigned i = 0; i < MAX_VERTEX_STREAMS; ++i)
    {
        if (RenderState.vertex_buffers[i])
        {
            RenderState.vertex_buffers[i]->Release_Engine_Ref();
        }
    }
    for (unsigned i = 0; i < MAX_VERTEX_STREAMS; ++i)
    {
        REF_PTR_RELEASE(RenderState.vertex_buffers[i]);
    }
    REF_PTR_RELEASE(RenderState.index_buffer);
    REF_PTR_RELEASE(RenderState.material);
    for (unsigned i = 0; i < MAX_TEXTURE_STAGES; ++i)
    {
        REF_PTR_RELEASE(RenderState.Textures[i]);
    }
}

bool Renderer::Is_Triangle_Draw_Enabled()
{
    return TriangleDrawEnabled;
}

void Renderer::Enable_Triangle_Draw(bool enable)
{
    TriangleDrawEnabled = enable;
}

void Renderer::Set_Depth_Bias(unsigned int bias)
{
    DepthBias = bias;
}

void Renderer::Set_Alpha_Test_Reference(unsigned int reference)
{
    // ALPHAREF on the device.
    DrawDevice.alphaReference = reference;
}

void Renderer::Set_Double_Multiply_Blend()
{
    // SRCBLEND = DESTCOLOR on the device (blending stays as the applied shader left it).
    DrawDevice.srcBlend = rhi::BlendFactor::DestColor;
}

void Renderer::Set_Fill_Mode(RenderFillMode mode)
{
    FillMode = mode;
}

void Renderer::Disable_Culling()
{
    // CULLMODE NONE on the device; Apply_Shader sets it from the bits again.
    DrawDevice.cull = rhi::CullMode::None;
}

void Renderer::Disable_Lighting()
{
    // LIGHTING FALSE on the device; Apply_Vertex_Material sets it again.
    DrawDevice.material.lighting = false;
}

void Renderer::Set_Vertex_Buffer(const VertexBufferClass * vb, unsigned stream)
{
    RenderState.vba_offset = 0;
    RenderState.vba_count = 0;
    if (RenderState.vertex_buffers[stream])
    {
        RenderState.vertex_buffers[stream]->Release_Engine_Ref();
    }
    REF_PTR_SET(RenderState.vertex_buffers[stream], const_cast<VertexBufferClass*>(vb));
    if (vb)
    {
        vb->Add_Engine_Ref();
        RenderState.vertex_buffer_types[stream] = vb->Type();
    }
    else
    {
        RenderState.vertex_buffer_types[stream] = BUFFER_TYPE_INVALID;
    }
    RenderChanged |= VERTEX_BUFFER_CHANGED;
}

void Renderer::Set_Vertex_Buffer(const DynamicVBAccessClass & vba_)
{
    // Release all streams (only one stream allowed in the legacy pipeline)
    for (unsigned i = 1; i < MAX_VERTEX_STREAMS; ++i)
    {
        Set_Vertex_Buffer(nullptr, i);
    }
    if (RenderState.vertex_buffers[0])
    {
        RenderState.vertex_buffers[0]->Release_Engine_Ref();
    }
    DynamicVBAccessClass & vba = const_cast<DynamicVBAccessClass&>(vba_);
    RenderState.vertex_buffer_types[0] = vba.Get_Type();
    RenderState.vba_offset = vba.VertexBufferOffset;
    RenderState.vba_count = vba.Get_Vertex_Count();
    REF_PTR_SET(RenderState.vertex_buffers[0], vba.VertexBuffer);
    RenderState.vertex_buffers[0]->Add_Engine_Ref();
    RenderChanged |= VERTEX_BUFFER_CHANGED;
    RenderChanged |= INDEX_BUFFER_CHANGED; // vba_offset changes so index buffer needs to be reset as well.
}

void Renderer::Set_Index_Buffer(const IndexBufferClass * ib, unsigned int index_base_offset)
{
    RenderState.iba_offset = 0;
    if (RenderState.index_buffer)
    {
        RenderState.index_buffer->Release_Engine_Ref();
    }
    REF_PTR_SET(RenderState.index_buffer, const_cast<IndexBufferClass*>(ib));
    RenderState.index_base_offset = check_cast<unsigned short>(index_base_offset);
    if (ib)
    {
        ib->Add_Engine_Ref();
        RenderState.index_buffer_type = ib->Type();
    }
    else
    {
        RenderState.index_buffer_type = BUFFER_TYPE_INVALID;
    }
    RenderChanged |= INDEX_BUFFER_CHANGED;
}

void Renderer::Set_Index_Buffer(const DynamicIBAccessClass & iba_, unsigned int index_base_offset)
{
    if (RenderState.index_buffer)
    {
        RenderState.index_buffer->Release_Engine_Ref();
    }
    DynamicIBAccessClass & iba = const_cast<DynamicIBAccessClass&>(iba_);
    RenderState.index_base_offset = check_cast<unsigned short>(index_base_offset);
    RenderState.index_buffer_type = iba.Get_Type();
    RenderState.iba_offset = iba.IndexBufferOffset;
    REF_PTR_SET(RenderState.index_buffer, iba.IndexBuffer);
    RenderState.index_buffer->Add_Engine_Ref();
    RenderChanged |= INDEX_BUFFER_CHANGED;
}

void Renderer::Set_Index_Buffer_Index_Offset(unsigned offset)
{
    if (RenderState.index_base_offset == offset)
    {
        return;
    }
    RenderState.index_base_offset = check_cast<unsigned short>(offset);
    RenderChanged |= INDEX_BUFFER_CHANGED;
}

//-----------------------------------------------------------------------------
// Draws: what the device holds (DrawDevice) drawn with the material shader (W3DMaterial).
//-----------------------------------------------------------------------------

static rhi::Filter To_RHI_Filter(TexFilter filter)
{
    switch (filter)
    {
    case TexFilter::Anisotropic: return rhi::Filter::Anisotropic;
    case TexFilter::Linear:      return rhi::Filter::Linear;
    default:                     return rhi::Filter::Point;
    }
}

// The sampler of a stage's filter and address states. lod is the texture's SetLOD level:
// the most detailed level it is sampled from.
static const rhi::Sampler * Stage_Sampler(const DeviceStage & stage, unsigned lod, float mip_bias = 0.0f)
{
    // MAXANISOTROPY counts only for anisotropic filters: kept out of the key otherwise.
    const bool anisotropic = stage.minFilter == TexFilter::Anisotropic || stage.magFilter == TexFilter::Anisotropic;
    const unsigned anisotropy = anisotropic ? std::min(stage.maxAnisotropy, 255u) : 1u;
    const uint64_t key = uint64_t(stage.minFilter) | uint64_t(stage.magFilter) << 2 | uint64_t(stage.mipFilter) << 4
        | uint64_t(stage.addressU) << 6 | uint64_t(stage.addressV) << 8 | uint64_t(anisotropy) << 10 | uint64_t(lod) << 18
        | uint64_t(stage.borderColor) << 32;
    // The mip bias (sharp particles) in quarter levels, -8..7, in bits 22-25 (lod ends at 21, the border colour starts at 32).
    const int bias_quarters = std::max(-8, std::min(7, int(floorf(mip_bias * 4.0f + 0.5f))));
    const uint64_t full_key = key | (uint64_t(bias_quarters & 15) << 22);
    auto it = Samplers.find(full_key);
    if (it != Samplers.end())
    {
        return it->second.get();
    }
    rhi::SamplerDesc desc;
    desc.filter = To_RHI_Filter(stage.minFilter);
    desc.separateMag = true;
    desc.magFilter = To_RHI_Filter(stage.magFilter);
    desc.mipFilter = stage.mipFilter == TexFilter::Linear ? rhi::MipFilter::Linear
        : stage.mipFilter == TexFilter::None ? rhi::MipFilter::None : rhi::MipFilter::Point;
    desc.addressU = stage.addressU;
    desc.addressV = stage.addressV;
    desc.borderColor[0] = ((stage.borderColor >> 16) & 0xff) / 255.0f;
    desc.borderColor[1] = ((stage.borderColor >> 8) & 0xff) / 255.0f;
    desc.borderColor[2] = (stage.borderColor & 0xff) / 255.0f;
    desc.borderColor[3] = (stage.borderColor >> 24) / 255.0f;
    desc.maxAnisotropy = anisotropy;
    desc.minLod = float(lod);
    desc.mipLodBias = float(bias_quarters) * 0.25f;
    std::unique_ptr<rhi::Sampler> sampler = Device->createSampler(desc);
    if (!sampler)
    {
        Backend_Log("sampler failed: %s", Device->lastError().c_str());
        return nullptr;
    }
    const rhi::Sampler * raw = sampler.get();
    Samplers.emplace(full_key, std::move(sampler));
    return raw;
}

// The shaders of a draw: the material shader, or the shaders of the active effect. id tells
// them apart in the pipeline key (each pair of shaders has its own id).
struct DrawShaders
{
    const rhi::Shader * vertexShader = nullptr;
    const rhi::Shader * pixelShader = nullptr;
    uint32_t id = 0;
    const char * name = nullptr;
};

// The shader bits a draw is made with: the applied bits (ShaderClass::CurrentShader) with the
// alpha test the device holds (ALPHATESTENABLE, which effects set too).
static uint32_t Device_Bits(uint32_t bits)
{
    bits &= ~render::w3d::MASK_ALPHATEST;
    return DrawDevice.alphaTest ? bits | render::w3d::MASK_ALPHATEST : bits;
}

// The shaders of a draw with the device's shader bits (the alpha test is a shader variant).
static DrawShaders Draw_Shaders(uint32_t bits)
{
    const unsigned alpha_test = (bits & render::w3d::MASK_ALPHATEST) ? 1 : 0;
    DrawShaders shaders;
    switch (ActiveEffect)
    {
    case DrawEffect::Terrain:
    {
        const unsigned lit = Pixel_Lights_Active() ? 1 : 0;
        shaders.vertexShader = EffectShaders.layerVertexShader.get();
        shaders.pixelShader = EffectShaders.terrainPixelShader[EffectLayers][alpha_test][lit].get();
        shaders.id = 0x100 | lit << 4 | EffectLayers << 1 | alpha_test;
        shaders.name = "Terrain";
        break;
    }
    case DrawEffect::FlatTerrain:
        shaders.vertexShader = EffectShaders.layerVertexShader.get();
        shaders.pixelShader = EffectShaders.flatTerrainPixelShader[FlatLayers][alpha_test].get();
        shaders.id = 0xC00 | FlatLayers << 1 | alpha_test;
        shaders.name = "FlatTerrain";
        break;
    case DrawEffect::Road:
    {
        const unsigned lit = Pixel_Lights_Active() ? 1 : 0;
        shaders.vertexShader = EffectShaders.layerVertexShader.get();
        shaders.pixelShader = EffectShaders.roadPixelShader[EffectLayers][alpha_test][lit].get();
        shaders.id = 0x200 | lit << 4 | EffectLayers << 1 | alpha_test;
        shaders.name = "Road";
        break;
    }
    case DrawEffect::Scorches:
        shaders.vertexShader = EffectShaders.scorchVertexShader.get();
        shaders.pixelShader = EffectShaders.scorchPixelShader[alpha_test].get();
        shaders.id = 0x300 | alpha_test;
        shaders.name = "Scorch";
        break;
    case DrawEffect::Water:
        if (WaterSurfaceDraw)
        {
            shaders.vertexShader = EffectShaders.waterSurfaceVertexShader[WaterKind].get();
            shaders.pixelShader = EffectShaders.waterSurfacePixelShader[WaterKind].get();
            shaders.id = 0x910 | WaterKind << 1;
            shaders.name = "Water surface";
            break;
        }
        shaders.vertexShader = EffectShaders.waterVertexShader[WaterKind].get();
        shaders.pixelShader = EffectShaders.waterPixelShader[WaterKind][alpha_test].get();
        shaders.id = 0x900 | WaterKind << 1 | alpha_test;
        shaders.name = "Water";
        break;
    case DrawEffect::Trees:
        shaders.vertexShader = EffectShaders.treeVertexShader.get();
        shaders.pixelShader = EffectShaders.treePixelShader[alpha_test].get();
        shaders.id = 0x400 | alpha_test;
        shaders.name = "Trees";
        break;
    case DrawEffect::VertexAlpha:
        shaders.vertexShader = EffectShaders.scorchVertexShader.get();
        shaders.pixelShader = EffectShaders.smudgePixelShader[alpha_test].get();
        shaders.id = 0x600 | alpha_test;
        shaders.name = "Smudge";
        break;
    case DrawEffect::Energy:
        shaders.vertexShader = EffectShaders.energyVertexShader[ActiveEnergy].get();
        shaders.pixelShader = EffectShaders.energyPixelShader[ActiveEnergy][0].get();
        shaders.id = 0xD00 | ActiveEnergy;
        shaders.name = "Energy";
        break;
    case DrawEffect::Grayscale:
        // The opaque preset has no alpha test; ALPHATESTENABLE does not change the grayscale.
        shaders.vertexShader = EffectShaders.scorchVertexShader.get();
        shaders.pixelShader = EffectShaders.grayscalePixelShader.get();
        shaders.id = 0x700;
        shaders.name = "Grayscale";
        break;
    default:
        if (Surface_Detail_Active())
        {
            shaders.vertexShader = MaterialShaders.vertexShaderLit.get();
            shaders.pixelShader = MaterialShaders.pixelShaderDetail[alpha_test].get();
            shaders.id = 0x20 | alpha_test;
            shaders.name = "W3DMaterialDetail";
            break;
        }
        if (Object_Pixel_Lights_Active())
        {
            // Dynamic lights per pixel: the lit vertex part with the lit pixel variant.
            shaders.vertexShader = MaterialShaders.vertexShaderLit.get();
            shaders.pixelShader = MaterialShaders.pixelShaderLit[alpha_test].get();
            shaders.id = 0x10 | alpha_test;
            shaders.name = "W3DMaterialLit";
            break;
        }
        shaders.vertexShader = MaterialShaders.vertexShader.get();
        shaders.pixelShader = MaterialShaders.pixelShaderFor(bits);
        shaders.id = alpha_test;
        shaders.name = "W3DMaterial";
        break;
    }
    return shaders;
}

// Which glow shader a material draw takes while the glow is collected: emit for additive
// draws, block for the usual alpha blend; nullptr for every other draw (not into the back
// buffer, other blends), which then leaves the glow target alone.
static bool Glow_Target_Fits()
{
    if (!GlowCapture || Bound.texture != nullptr || Bound.proxied != nullptr || !GlowSource)
    {
        return false;
    }
    const uint32_t samples = Bound.color != nullptr ? Bound.color->desc().sampleCount : 1;
    return GlowSource->desc().sampleCount == samples;
}

static bool Glow_Collects()
{
    return DrawDevice.blendEnable && DrawDevice.blendOp == rhi::BlendOp::Add && Glow_Target_Fits();
}

static const rhi::Shader * Glow_Pixel_Shader(uint32_t bits, uint32_t & id_flag, bool lit)
{
    id_flag = 0;
    if (!Glow_Collects())
    {
        return nullptr;
    }
    const unsigned alpha_test = (bits & render::w3d::MASK_ALPHATEST) ? 1 : 0;
    if (DrawDevice.dstBlend == rhi::BlendFactor::One)
    {
        // Measured (blitze.rep, 2026-12-16): the night passes of buildings (ntwalls*.tga,
        // ntpwrplantslab.tga ...) and their lamps (pmredlight.tga, coplight4.tga ...) are lit
        // ONE / ONE or SRC_ALPHA / ONE draws over the model: only their bright parts glow.
        // Particles, lasers and streaks are unlit and glow whole. Additive draws without a
        // texture (the flash of lightning over the screen, the heat vision pass) do not glow,
        // unless the draw asks for it (Set_Glow_Untextured: the glowing tracers, line3d.cpp).
        if (DrawDevice.stages[0].texture == nullptr && !GlowUntextured)
        {
            return nullptr;
        }
        if (DrawDevice.material.lighting)
        {
            if (NightWindows > 0.0f && ObjectNightLights != 0)
            {
                id_flag = 0x6000;
                return MaterialShaders.pixelShaderNightLamps[lit ? 1 : 0][alpha_test].get();
            }
            id_flag = 0x4000;
            return lit ? MaterialShaders.pixelShaderGlowEmissiveMapLit[alpha_test].get()
                       : MaterialShaders.pixelShaderGlowEmissiveMap[alpha_test].get();
        }
        id_flag = 0x1000;
        return MaterialShaders.pixelShaderGlowEmit[alpha_test].get();
    }
    if (DrawDevice.srcBlend == rhi::BlendFactor::SrcAlpha && DrawDevice.dstBlend == rhi::BlendFactor::InvSrcAlpha)
    {
        id_flag = 0x2000;
        return lit ? MaterialShaders.pixelShaderGlowBlockLit[alpha_test].get()
                   : MaterialShaders.pixelShaderGlowBlock[alpha_test].get();
    }
    if (DrawDevice.srcBlend == rhi::BlendFactor::One && DrawDevice.dstBlend == rhi::BlendFactor::InvSrcAlpha)
    {
        // No lit variant: the particle atlas is not lit. A lit draw of this blend (none known)
        // keeps its vertex lighting without the lights per pixel.
        id_flag = 0x3000;
        return MaterialShaders.pixelShaderGlowPremultiplied[alpha_test].get();
    }
    return nullptr;
}

// A material draw's shaders with the glow variant when it takes one; true if it does (the
// glow target must then be bound for the draw).
static bool Use_Glow_Shader(DrawShaders & shaders, uint32_t bits)
{
    if (ActiveEffect == DrawEffect::Energy)
    {
        if (!Glow_Collects())
        {
            return false;
        }
        shaders.pixelShader = EffectShaders.energyPixelShader[ActiveEnergy][1].get();
        shaders.id |= 0x1000;
        return true;
    }
    const unsigned alpha_test = (bits & render::w3d::MASK_ALPHATEST) ? 1 : 0;
    if (shaders.pixelShader == MaterialShaders.pixelShaderDetail[alpha_test].get())
    {
        // An opaque model at night: the lit panes of buildings glow, every other model covers
        // the panes behind it.
        if (NightWindows <= 0.0f || ObjectNightLights == 0 || !Glow_Target_Fits())
        {
            return false;
        }
        shaders.pixelShader = MaterialShaders.pixelShaderWindows[alpha_test].get();
        shaders.id |= 0x5000;
        return true;
    }
    const bool lit = shaders.pixelShader == MaterialShaders.pixelShaderLit[alpha_test].get();
    if (shaders.pixelShader != MaterialShaders.pixelShaderFor(bits) && !lit)
    {
        return false;
    }
    uint32_t flag = 0;
    const rhi::Shader * glow = Glow_Pixel_Shader(bits, flag, lit);
    if (glow == nullptr)
    {
        return false;
    }
    shaders.pixelShader = glow;
    shaders.id |= flag;
    return true;
}

// Damage marks: the constants (b4) of a draw, the marks moved into camera space with the view of
// the draw. Without marks the shader finds zero marks (DamageNone).
static void Bind_Damage_Marks(rhi::CommandContext & context)
{
    const RenderDamageMarks * marks = DamageMarksNow;
    if (marks == nullptr || marks->count <= 0 || !DamageConstants)
    {
        if (DamageBound != DamageNone.get() && DamageNone)
        {
            context.setConstantBuffer(rhi::ShaderStage::Pixel, render::damageslot::Constants, DamageNone.get());
            DamageBound = DamageNone.get();
        }
        return;
    }
    const Matrix4x4 & view = DrawDevice.view;
    render::DamageMarkConstants c = {};
    const int count = marks->count < RenderDamageMarks::MAX_MARKS ? marks->count : int(RenderDamageMarks::MAX_MARKS);
    c.info[0] = float(count);
    // The view is rigid: its rotation transposed takes camera space offsets back to world space.
    for (int row = 0; row < 3; ++row)
    {
        for (int col = 0; col < 3; ++col)
        {
            c.viewToWorld[row][col] = view[col][row];
        }
    }
    for (int i = 0; i < count; ++i)
    {
        const Vector4 p = view * Vector3(marks->marks[i][0], marks->marks[i][1], marks->marks[i][2]);
        c.marks[i][0] = p.X;
        c.marks[i][1] = p.Y;
        c.marks[i][2] = p.Z;
        c.marks[i][3] = marks->marks[i][3];
        c.params[i][0] = marks->params[i][0];
        c.params[i][1] = marks->params[i][1];
    }
    std::memcpy(context.map(DamageConstants.get(), rhi::MapMode::WriteDiscard), &c, sizeof(c));
    context.unmap(DamageConstants.get());
    context.setConstantBuffer(rhi::ShaderStage::Pixel, render::damageslot::Constants, DamageConstants.get());
    DamageBound = DamageConstants.get();
}

// Skins: the bones (b8) of the draw, or none.
static void Bind_Skin(rhi::CommandContext & context)
{
    if (SkinNow && ActiveEffect != DrawEffect::Material && ActiveEffect != DrawEffect::Grayscale
        && ActiveEffect != DrawEffect::VertexAlpha && ActiveEffect != DrawEffect::Scorches)
    {
        Report_Missing("skins in an effect whose vertex shader does not know bones");
    }
    const rhi::Buffer * want = SkinNow ? SkinConstants.get() : SkinNone.get();
    if (SkinBound != want)
    {
        context.setConstantBuffer(rhi::ShaderStage::Vertex, render::skinslot::Constants, want);
        SkinBound = want;
    }
}

// Soft particles: the constants (b3) and the depth copy (t4, multisampled t5) of a draw. With
// the effect off nothing is bound and the shader reads zeros (unbound constants): no change.
static void Bind_Soft_Particles(rhi::CommandContext & context)
{
    if (!SoftOn && SoftBound == nullptr)
    {
        return;
    }
    float mode = 0.0f;
    if (SoftOn && RenderState.soft_particles > 0.0f && Bound.texture == nullptr && Bound.proxied == nullptr
        && Bound.depth != nullptr && Bound.depth == DepthBuffer.get() && DrawDevice.blendEnable
        && DrawDevice.blendOp == rhi::BlendOp::Add)
    {
        // How a draw fades, by its blending: additive draws add less colour, alpha-blended ones
        // cover less, premultiplied ones (the particle atlas) both.
        if (DrawDevice.dstBlend == rhi::BlendFactor::One)
        {
            mode = 2.0f;
        }
        else if (DrawDevice.srcBlend == rhi::BlendFactor::SrcAlpha && DrawDevice.dstBlend == rhi::BlendFactor::InvSrcAlpha)
        {
            mode = 1.0f;
        }
        else if (DrawDevice.srcBlend == rhi::BlendFactor::One && DrawDevice.dstBlend == rhi::BlendFactor::InvSrcAlpha)
        {
            mode = 3.0f;
        }
    }
    if (mode != 0.0f && SoftDepthFrame != FrameCount)
    {
        const rhi::TextureDesc & depth = DepthBuffer->desc();
        if (!SoftDepth || SoftDepth->desc().width != depth.width || SoftDepth->desc().height != depth.height
            || SoftDepth->desc().sampleCount != depth.sampleCount)
        {
            rhi::TextureDesc desc;
            desc.width = depth.width;
            desc.height = depth.height;
            desc.format = rhi::Format::D24_UNorm_S8_UInt;
            desc.sampleCount = depth.sampleCount;
            desc.bind = rhi::BindFlags::ShaderResource;
            desc.debugName = "SoftDepth";
            SoftDepth = Device->createTexture(desc);
            if (!SoftDepth)
            {
                Backend_Log("soft particle depth %ux%u failed: %s", desc.width, desc.height, Device->lastError().c_str());
                SoftOn = false;
            }
        }
        if (SoftDepth)
        {
            context.setTexture(rhi::ShaderStage::Pixel, 4, nullptr);
            context.setTexture(rhi::ShaderStage::Pixel, 5, nullptr);
            context.copyTexture(SoftDepth.get(), DepthBuffer.get());
            SoftDepthFrame = FrameCount;
        }
    }
    if (mode == 0.0f || SoftDepthFrame != FrameCount)
    {
        if (SoftBound != SoftNone.get())
        {
            context.setConstantBuffer(rhi::ShaderStage::Pixel, render::softslot::Constants, SoftNone.get());
            SoftBound = SoftNone.get();
        }
        return;
    }
    // The view depth of a depth buffer value d: with the row-vector projection P,
    // z_ndc = (z P22 + P32) / (z P23 + P33), so z = (P32 - z_ndc P33) / (z_ndc P23 - P22).
    float projection[4][4];
    Transpose(projection, Projection);
    render::SoftParticleConstants c = {};
    c.mode = mode;
    c.inverseDistance = 1.0f / RenderState.soft_particles;
    c.multisampled = DepthBuffer->desc().sampleCount > 1 ? 1.0f : 0.0f;
    c.projection[0] = projection[2][2];
    c.projection[1] = projection[3][2];
    c.projection[2] = projection[2][3];
    c.projection[3] = projection[3][3];
    c.depthRange[0] = Viewport.min_z;
    c.depthRange[1] = Viewport.max_z > Viewport.min_z ? Viewport.max_z - Viewport.min_z : 1.0f;
    std::memcpy(context.map(SoftConstants.get(), rhi::MapMode::WriteDiscard), &c, sizeof(c));
    context.unmap(SoftConstants.get());
    context.setConstantBuffer(rhi::ShaderStage::Pixel, render::softslot::Constants, SoftConstants.get());
    SoftBound = SoftConstants.get();
    context.setTexture(rhi::ShaderStage::Pixel, c.multisampled != 0.0f ? 5 : 4, SoftDepth.get());
}

// The pipeline of a draw: the culling and alpha test variant of the applied shader bits, the
// depth states, blending and colour writes the device holds, the vertex format, fill mode,
// depth bias, topology and the shaders.
static const rhi::Pipeline * Draw_Pipeline(uint32_t bits, const render::VertexFormat & format, rhi::Topology topology,
                                           const DrawShaders & shaders, bool point_sprites = false)
{
    const uint32_t keep = render::w3d::MASK_ALPHATEST;
    const bool wireframe = FillMode == RenderFill_Wireframe;
    const unsigned bias = std::min(DepthBias, 255u);
    // D3DRS_MULTISAMPLEANTIALIAS is on (its default, the game never sets it): a multisampled
    // target is drawn with all its samples (for lines too).
    const bool multisample = MultisampleColor && Bound.color == MultisampleColor.get();
    const uint64_t states = uint64_t(bits & keep) | uint64_t(format.code & 0xffff) << 20 | uint64_t(DrawDevice.blendEnable) << 36
        | uint64_t(DrawDevice.srcBlend) << 37 | uint64_t(DrawDevice.dstBlend) << 42 | uint64_t(wireframe) << 47
        | uint64_t(topology) << 48 | uint64_t(bias) << 52 | uint64_t(multisample) << 60;
    const uint64_t more = uint64_t(DrawDevice.colorWrite) | uint64_t(shaders.id) << 8 | uint64_t(DrawDevice.depthFunc) << 24
        | uint64_t(DrawDevice.depthWrite) << 28 | uint64_t(DrawDevice.cull) << 29 | uint64_t(DrawDevice.stencilEnable) << 31
        | uint64_t(DrawDevice.stencilFunc) << 32 | uint64_t(DrawDevice.stencilReadMask) << 35
        | uint64_t(DrawDevice.stencilWriteMask) << 43 | uint64_t(DrawDevice.stencilFail) << 51
        | uint64_t(DrawDevice.stencilDepthFail) << 54 | uint64_t(DrawDevice.stencilPass) << 57
        | uint64_t(DrawDevice.blendOp) << 60 | uint64_t(point_sprites) << 63;
    const std::pair<uint64_t, uint64_t> key(states, more);
    auto it = Pipelines.find(key);
    if (it != Pipelines.end())
    {
        return it->second.get();
    }
    render::MaterialPipelineState state = render::materialPipelineState(bits);
    state.blend = render::materialBlendState(DrawDevice.blendEnable, DrawDevice.srcBlend, DrawDevice.dstBlend);
    state.blend.writeMask = DrawDevice.colorWrite;
    // The mark of light without heat goes into the glow target's alpha (GLOW_WINDOWS), which the
    // game keeps from the picture (Write_Colour_Without_Alpha).
    state.blend.secondTargetWritesAll = (shaders.id & 0xF000) == 0x5000;
    state.blend.colorOp = DrawDevice.blendOp;
    state.blend.alphaOp = DrawDevice.blendOp;
    state.depthStencil.depthFunc = DrawDevice.depthFunc;
    state.depthStencil.depthWrite = DrawDevice.depthWrite;
    state.depthStencil.stencilEnable = DrawDevice.stencilEnable;
    state.depthStencil.stencilReadMask = DrawDevice.stencilReadMask;
    state.depthStencil.stencilWriteMask = DrawDevice.stencilWriteMask;
    state.depthStencil.front.func = DrawDevice.stencilFunc;
    state.depthStencil.front.fail = DrawDevice.stencilFail;
    state.depthStencil.front.depthFail = DrawDevice.stencilDepthFail;
    state.depthStencil.front.pass = DrawDevice.stencilPass;
    state.depthStencil.back = state.depthStencil.front;
    // Direct3D 8 does not cull points; the squares of point sprites are not either.
    state.raster.cull = point_sprites ? rhi::CullMode::None : DrawDevice.cull;
    state.raster.fill = wireframe ? rhi::FillMode::Wireframe : rhi::FillMode::Solid;
    state.raster.multisample = multisample;
    // ZBIAS as measured on Direct3D 8 on this card (render::zbiasDepthBias, Wissen/D3D8-Verhalten.md).
    state.raster.depthBias = render::zbiasDepthBias(bias, ZBiasAsOnAmd);
    state.raster.slopeScaledDepthBias = render::zbiasSlopeScale(bias, ZBiasAsOnAmd);
    render::VertexInputLayout layout = render::vertexInputLayout(format);
    if (point_sprites)
    {
        // One point per instance (Shaders/PointSprite.hlsl).
        for (rhi::VertexElement & e : layout.elements)
        {
            e.perInstance = e.slot == 0 && e.semantic != nullptr;
        }
    }
    rhi::PipelineDesc desc;
    desc.vertexShader = shaders.vertexShader;
    desc.pixelShader = shaders.pixelShader;
    desc.vertexLayout = layout.elements;
    desc.blend = state.blend;
    desc.depthStencil = state.depthStencil;
    desc.raster = state.raster;
    desc.topology = topology;
    desc.debugName = shaders.name;
    std::unique_ptr<rhi::Pipeline> pipeline = Device->createPipeline(desc);
    if (!pipeline)
    {
        Backend_Log("pipeline failed: %s", Device->lastError().c_str());
        return nullptr;
    }
    const rhi::Pipeline * raw = pipeline.get();
    Pipelines.emplace(key, std::move(pipeline));
    return raw;
}

static void Unpack_Rgb(float out[3], uint32_t color)
{
    out[0] = ((color >> 16) & 0xff) / 255.0f;
    out[1] = ((color >> 8) & 0xff) / 255.0f;
    out[2] = (color & 0xff) / 255.0f;
}

// The material shader's description of a draw from the device state.
static void Make_Material_Draw(render::W3DMaterialDraw & d, uint32_t bits, const render::VertexFormat & format)
{
    // Stage 1's operations as the device holds them.
    d.shaderBits = (bits & ~(render::w3d::MASK_POSTDETAILCOLORFUNC | render::w3d::MASK_POSTDETAILALPHAFUNC))
        | DrawDevice.detailColorFunc << render::w3d::SHIFT_POSTDETAILCOLORFUNC
        | DrawDevice.detailAlphaFunc << render::w3d::SHIFT_POSTDETAILALPHAFUNC;
    d.alphaReference = DrawDevice.alphaReference;
    d.alphaTest8Bits = AlphaTestIn8Bits;
    d.missingTextureAlpha = MissingTextureAlpha;
    d.coloring = DrawDevice.coloring;
    d.textureFactor = DrawDevice.textureFactor;
    Transpose(d.world, DrawDevice.world);
    Transpose(d.view, DrawDevice.view);
    Transpose(d.projection, Projection);
    d.normalizeNormals = NormalizeNormals;
    d.vertexHasColor1 = format.diffuseOffset >= 0;
    d.vertexHasColor2 = format.specularOffset >= 0;
    d.material = DrawDevice.material;

    // The enabled lights in index order (Direct3D 8 lights the enabled ones).
    Unpack_Rgb(d.lights.sceneAmbient, Ambient);
    d.lights.count = 0;
    for (unsigned i = 0; i < 4; ++i)
    {
        if (!DrawDevice.lightOn[i])
        {
            continue;
        }
        const RenderLightDesc & l = DrawDevice.lights[i];
        render::RenderLight & o = d.lights.lights[d.lights.count++];
        o.kind = l.type == RenderLight_Point ? render::RenderLightKind::Point : render::RenderLightKind::Directional;
        std::memcpy(o.diffuse, l.diffuse, sizeof(o.diffuse));
        std::memcpy(o.specular, l.specular, sizeof(o.specular));
        std::memcpy(o.ambient, l.ambient, sizeof(o.ambient));
        std::memcpy(o.position, l.position, sizeof(o.position));
        std::memcpy(o.direction, l.direction, sizeof(o.direction));
        o.range = l.range;
        std::memcpy(o.attenuation, l.attenuation, sizeof(o.attenuation));
    }

    for (int i = 0; i < 2; ++i)
    {
        d.mapping[i] = DrawDevice.stages[i].mapping;
        // Anisotropic stages leave the mip levels to the sampler: SampleLevel would filter
        // isotropically (Etappe 3b, anisotropic filtering as default).
        d.trilinear[i] = MixLevelsInShader && DrawDevice.stages[i].mipFilter == TexFilter::Linear
            && DrawDevice.stages[i].minFilter != TexFilter::Anisotropic;
    }
    d.sceneFog = DrawDevice.fogOn;
    d.fogColor = DrawDevice.fogColor;
    d.fogStart = FogStart;
    d.fogEnd = FogEnd;
    std::memcpy(d.bumpMatrix, DrawDevice.stages[0].bumpMatrix, sizeof(d.bumpMatrix));
}

// The texture of a stage the material shader samples (slot = stage).
static void Set_Stage_Texture(rhi::CommandContext & context, unsigned stage, bool & has_texture)
{
    const DeviceStage & s = DrawDevice.stages[stage];
    const rhi::Texture * gpu = nullptr;
    unsigned lod = 0;
    if (s.texture != nullptr)
    {
        gpu = s.texture->gpuTexture();
        lod = s.texture->lod();
        if (gpu == nullptr)
        {
            Report_Missing("cube, volume and system memory textures in draws");
        }
    }
    has_texture = gpu != nullptr;
    context.setTexture(rhi::ShaderStage::Pixel, stage, gpu);
    // Sharp particles and models: billboard particle textures (ParticleMipBias) and opaque model
    // textures (ModelMipBias) sharper, drawing only.
    const float mip_bias = RenderState.particle_billboard ? ParticleMipBias
        : RenderState.model_mesh ? ModelMipBias : 0.0f;
    context.setSampler(rhi::ShaderStage::Pixel, stage, Stage_Sampler(s, lod, mip_bias));
}

// The viewport of the draws. Direct3D 8 puts the pixel centres on whole coordinates: the
// whole image moves by half a pixel, here at this one place (Entscheidungen in the vault).
static void Set_Draw_Viewport(rhi::CommandContext & context)
{
    rhi::Viewport viewport;
    viewport.x = float(Viewport.x) + 0.5f;
    viewport.y = float(Viewport.y) + 0.5f;
    viewport.width = float(Viewport.width);
    viewport.height = float(Viewport.height);
    viewport.minDepth = Viewport.min_z;
    viewport.maxDepth = Viewport.max_z;
    context.setViewport(viewport);
}

// DrawIndexedPrimitive with what the device holds; bits = ShaderClass::CurrentShader, the
// shader applied last.
static void Draw_Indexed(uint32_t applied_bits, rhi::Topology topology, unsigned index_count, unsigned first_index)
{
    const uint32_t bits = Device_Bits(applied_bits);
    if (DrawDevice.vertexBuffer == nullptr || DrawDevice.indexBuffer == nullptr)
    {
        Backend_Log("draw without a vertex or index buffer");
        return;
    }
    render::VertexFormat format;
    if (!render::decodeVertexFormat(DrawDevice.vertexFormat, format))
    {
        Backend_Log("draw with the unknown vertex format %#x", (unsigned)DrawDevice.vertexFormat);
        return;
    }
    if (format.pretransformed)
    {
        // The game draws such vertices only in effects (Weg Schritt 6g).
        Report_Missing("draws of pretransformed vertices");
        return;
    }
    DrawShaders shaders = Draw_Shaders(bits);
    const bool glow = Use_Glow_Shader(shaders, bits);
    const rhi::Pipeline * pipeline = Draw_Pipeline(bits, format, topology, shaders);
    if (pipeline == nullptr)
    {
        return;
    }
    Bind_Glow_Target(glow);

    rhi::CommandContext & context = Device->context();
    render::W3DMaterialDraw draw;
    Make_Material_Draw(draw, bits, format);
    Set_Stage_Texture(context, 0, draw.hasTexture[0]);
    Set_Stage_Texture(context, 1, draw.hasTexture[1]);
    render::W3DVertexConstants vertex_constants;
    render::W3DPixelConstants pixel_constants;
    render::w3dMaterialConstants(draw, vertex_constants, pixel_constants);
    std::memcpy(context.map(VertexConstants.get(), rhi::MapMode::WriteDiscard), &vertex_constants, sizeof(vertex_constants));
    context.unmap(VertexConstants.get());
    std::memcpy(context.map(PixelConstants.get(), rhi::MapMode::WriteDiscard), &pixel_constants, sizeof(pixel_constants));
    context.unmap(PixelConstants.get());
    Bind_Soft_Particles(context);
    Bind_Damage_Marks(context);
    Bind_Skin(context);
    if ((ActiveEffect == DrawEffect::Terrain || ActiveEffect == DrawEffect::Road) && Pixel_Lights_Active())
    {
        // The lit variant was chosen (Draw_Shaders): its lights and normals.
        Bind_Pixel_Lights(context);
    }
    else if (shaders.vertexShader == MaterialShaders.vertexShaderLit.get())
    {
        Bind_Object_Pixel_Lights(context);
        const bool windows = shaders.pixelShader == MaterialShaders.pixelShaderWindows[0].get()
            || shaders.pixelShader == MaterialShaders.pixelShaderWindows[1].get();
        if (windows || shaders.pixelShader == MaterialShaders.pixelShaderDetail[0].get() || shaders.pixelShader == MaterialShaders.pixelShaderDetail[1].get())
        {
            Bind_Surface_Detail(context, windows ? Night_Light_Of_Draw() : NightNone);
        }
    }
    if (glow && (shaders.id & 0xF000) == 0x6000)
    {
        Bind_Surface_Constants(context, NightPanes); // how much more they shine
    }

    if (ActiveEffect == DrawEffect::Terrain || ActiveEffect == DrawEffect::FlatTerrain || ActiveEffect == DrawEffect::Road
        || ActiveEffect == DrawEffect::Water)
    {
        // The projected layers with their layer matrices (from Begin_<Effect>): of the terrain
        // on stages 2 and 3, of the roads on stages 1 and 2. The water reads stages 2 and 3
        // (the noise, and the alpha edge or the shroud), the flat terrain stages 2 and 3 (a
        // layer on stage 0 goes through the material's mapping).
        const unsigned first = ActiveEffect == DrawEffect::Road ? 1 : 2;
        bool has_layer = false;
        for (unsigned stage = 2; stage < first + 2; ++stage)
        {
            Set_Stage_Texture(context, stage, has_layer);
        }
        if (WaterSurfaceDraw)
        {
            const bool multisampled = DepthBuffer->desc().sampleCount > 1;
            context.setConstantBuffer(rhi::ShaderStage::Pixel, 10, WaterSurfaceBuffer.get());
            context.setTexture(rhi::ShaderStage::Pixel, multisampled ? 8 : 7, ShadowReceiverDepth.get());
            context.setTexture(rhi::ShaderStage::Pixel, 9, PostPicture.get());
            context.setSampler(rhi::ShaderStage::Pixel, 4, WaterPictureSampler.get());
        }
        LayerEffect.layerTrilinear[0] = MixLevelsInShader && DrawDevice.stages[first].mipFilter == TexFilter::Linear;
        LayerEffect.layerTrilinear[1] = MixLevelsInShader && DrawDevice.stages[first + 1].mipFilter == TexFilter::Linear;
        std::memcpy(context.map(EffectConstants.get(), rhi::MapMode::WriteDiscard), &LayerEffect, sizeof(LayerEffect));
        context.unmap(EffectConstants.get());
        context.setConstantBuffer(rhi::ShaderStage::Vertex, render::effectslot::EffectConstants, EffectConstants.get());
        context.setConstantBuffer(rhi::ShaderStage::Pixel, render::effectslot::EffectConstants, EffectConstants.get());
    }

    if (ActiveEffect == DrawEffect::Trees)
    {
        // Trees.vso's constants (from Begin_Trees); the material's constants serve its pixel shader.
        std::memcpy(context.map(TreeConstantsBuffer.get(), rhi::MapMode::WriteDiscard), &TreeEffect, sizeof(TreeEffect));
        context.unmap(TreeConstantsBuffer.get());
        context.setConstantBuffer(rhi::ShaderStage::Vertex, render::effectslot::EffectConstants, TreeConstantsBuffer.get());
    }

    context.setVertexBuffer(0, DrawDevice.vertexBuffer->resource->gpuBuffer(), DrawDevice.vertexStride, 0);
    context.setVertexBuffer(render::VertexDefaultsSlot, VertexDefaults.get(), 0, 0);
    context.setIndexBuffer(DrawDevice.indexBuffer->resource->gpuBuffer(), rhi::Format::R16_UInt, 0);
    context.setConstantBuffer(rhi::ShaderStage::Vertex, render::w3dslot::VertexConstants, VertexConstants.get());
    context.setConstantBuffer(rhi::ShaderStage::Pixel, render::w3dslot::PixelConstants, PixelConstants.get());
    context.setPipeline(pipeline);
    context.setStencilRef(DrawDevice.stencilRef);
    Set_Draw_Viewport(context);
    context.drawIndexed(index_count, first_index, int32_t(DrawDevice.baseVertex));
    if (SoftBound == SoftConstants.get())
    {
        // The other draw paths do not bind b3: they must find the effect off.
        context.setConstantBuffer(rhi::ShaderStage::Pixel, render::softslot::Constants, SoftNone.get());
        SoftBound = SoftNone.get();
    }
    if (DamageBound == DamageConstants.get())
    {
        // The other draw paths do not bind b4: they must find no marks.
        context.setConstantBuffer(rhi::ShaderStage::Pixel, render::damageslot::Constants, DamageNone.get());
        DamageBound = DamageNone.get();
    }
}

void Renderer::Draw_Triangles(unsigned int buffer_type, unsigned int start_index, unsigned int polygon_count,
                              unsigned int min_vertex_index, unsigned int vertex_count)
{
    if (buffer_type == BUFFER_TYPE_SORTING || buffer_type == BUFFER_TYPE_DYNAMIC_SORTING)
    {
        SortingRendererClass::Insert_Triangles(check_cast<unsigned short>(start_index), check_cast<unsigned short>(polygon_count),
                                               check_cast<unsigned short>(min_vertex_index), check_cast<unsigned short>(vertex_count));
    }
    else
    {
        Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
    }
}

// DX8Wrapper::Draw: the count of the vertices used when the caller gives fewer than 3.
static unsigned Draw_Vertex_Count(unsigned min_vertex_index, unsigned vertex_count)
{
    if (vertex_count >= 3)
    {
        return vertex_count;
    }
    switch (RenderState.vertex_buffer_types[0])
    {
    case BUFFER_TYPE_DX8:
    case BUFFER_TYPE_SORTING:
        return RenderState.vertex_buffers[0]->Get_Vertex_Count() - RenderState.index_base_offset - RenderState.vba_offset - min_vertex_index;
    case BUFFER_TYPE_DYNAMIC_DX8:
    case BUFFER_TYPE_DYNAMIC_SORTING:
        return RenderState.vba_count;
    default:
        return vertex_count;
    }
}

static bool Is_Sorting_Type(unsigned type)
{
    return type == BUFFER_TYPE_SORTING || type == BUFFER_TYPE_DYNAMIC_SORTING;
}

void Renderer::Draw_Triangles(unsigned int start_index, unsigned int polygon_count,
                              unsigned int min_vertex_index, unsigned int vertex_count)
{
    WWASSERT(Is_Main_Thread());
    Apply_Render_State_Changes();
    if (!TriangleDrawEnabled || !Device)
    {
        return;
    }
    if (vertex_count < 3)
    {
        min_vertex_index = 0;
        vertex_count = Draw_Vertex_Count(min_vertex_index, vertex_count);
    }

    const bool sorting_vb = Is_Sorting_Type(RenderState.vertex_buffer_types[0]);
    const bool sorting_ib = Is_Sorting_Type(RenderState.index_buffer_type);
    if (sorting_vb != sorting_ib)
    {
        WWASSERT_PRINT(0, "VB and IB must of same type (sorting or dx8)");
        return;
    }
    if (!sorting_vb)
    {
        Draw_Indexed(ShaderClass::CurrentShader, rhi::Topology::TriangleList, polygon_count * 3, start_index + RenderState.iba_offset);
        return;
    }

    // DX8Wrapper::Draw_Sorting_IB_VB: the vertices and indices of the sorting buffers into
    // the dynamic buffers, which stay bound on the device afterwards.
    DynamicVBAccessClass dyn_vb_access(BUFFER_TYPE_DYNAMIC_DX8, dynamic_vertex_format, check_cast<unsigned short>(vertex_count));
    {
        DynamicVBAccessClass::WriteLockClass lock(&dyn_vb_access);
        const VertexFormatXYZNDUV2 * src = static_cast<SortingVertexBufferClass*>(RenderState.vertex_buffers[0])->VertexBuffer;
        src += RenderState.vba_offset + RenderState.index_base_offset + min_vertex_index;
        std::memcpy(lock.Get_Formatted_Vertex_Array(), src, dyn_vb_access.Format_Info().Get_Vertex_Size() * vertex_count);
    }
    DrawDevice.vertexBuffer = Buffer_Of(static_cast<DX8VertexBufferClass*>(dyn_vb_access.VertexBuffer)->Peek_Render_Buffer());
    DrawDevice.vertexStride = dyn_vb_access.Format_Info().Get_Vertex_Size();
    DrawDevice.vertexFormat = dyn_vb_access.Format_Info().Get_Format();

    const unsigned index_count = polygon_count * 3;
    DynamicIBAccessClass dyn_ib_access(BUFFER_TYPE_DYNAMIC_DX8, check_cast<unsigned short>(index_count));
    {
        DynamicIBAccessClass::WriteLockClass lock(&dyn_ib_access);
        unsigned short * dest = lock.Get_Index_Array();
        const unsigned short * src = static_cast<SortingIndexBufferClass*>(RenderState.index_buffer)->index_buffer;
        src += RenderState.iba_offset + start_index;
        for (unsigned i = 0; i < index_count; ++i)
        {
            const unsigned short index = (unsigned short)(*src++ - min_vertex_index);
            WWASSERT(index < vertex_count);
            *dest++ = index;
        }
    }
    DrawDevice.indexBuffer = Buffer_Of(static_cast<DX8IndexBufferClass*>(dyn_ib_access.IndexBuffer)->Peek_Render_Buffer());
    DrawDevice.baseVertex = dyn_vb_access.VertexBufferOffset;

    Draw_Indexed(ShaderClass::CurrentShader, rhi::Topology::TriangleList, index_count, dyn_ib_access.IndexBufferOffset);
}

// DrawPrimitive with a point list. The game draws points only as point sprites (the snow,
// W3DSnow): squares from Shaders/PointSprite.hlsl, one instance per point.
void Renderer::Draw_Points(unsigned int start_vertex, unsigned int count)
{
    WWASSERT(Is_Main_Thread());
    Apply_Render_State_Changes();
    if (!TriangleDrawEnabled || !Device || count == 0)
    {
        return;
    }
    if (!DrawDevice.pointSprites)
    {
        Report_Missing("points without point sprites");
        return;
    }
    if (ActiveEffect != DrawEffect::Material)
    {
        Report_Missing("point sprites in an effect");
        return;
    }
    if (DrawDevice.vertexBuffer == nullptr)
    {
        Backend_Log("draw without a vertex buffer");
        return;
    }
    render::VertexFormat format;
    if (!render::decodeVertexFormat(DrawDevice.vertexFormat, format) || format.pretransformed)
    {
        Report_Missing("point sprites of this vertex format");
        return;
    }
    const uint32_t bits = Device_Bits(ShaderClass::CurrentShader);
    DrawShaders shaders;
    shaders.vertexShader = EffectShaders.pointSpriteVertexShader.get();
    shaders.pixelShader = MaterialShaders.pixelShaderFor(bits);
    shaders.id = 0x500 | ((bits & render::w3d::MASK_ALPHATEST) ? 1 : 0);
    shaders.name = "PointSprite";
    const bool glow = Use_Glow_Shader(shaders, bits);
    const rhi::Pipeline * pipeline = Draw_Pipeline(bits, format, rhi::Topology::TriangleStrip, shaders, true);
    if (pipeline == nullptr)
    {
        return;
    }

    rhi::CommandContext & context = Device->context();
    render::W3DMaterialDraw draw;
    Make_Material_Draw(draw, bits, format);
    Set_Stage_Texture(context, 0, draw.hasTexture[0]);
    Set_Stage_Texture(context, 1, draw.hasTexture[1]);
    render::W3DVertexConstants vertex_constants;
    render::W3DPixelConstants pixel_constants;
    render::w3dMaterialConstants(draw, vertex_constants, pixel_constants);
    std::memcpy(context.map(VertexConstants.get(), rhi::MapMode::WriteDiscard), &vertex_constants, sizeof(vertex_constants));
    context.unmap(VertexConstants.get());
    std::memcpy(context.map(PixelConstants.get(), rhi::MapMode::WriteDiscard), &pixel_constants, sizeof(pixel_constants));
    context.unmap(PixelConstants.get());
    render::PointSpriteConstants constants;
    constants.viewport[0] = float(Viewport.x);
    constants.viewport[1] = float(Viewport.y);
    constants.viewport[2] = float(Viewport.width);
    constants.viewport[3] = float(Viewport.height);
    constants.pointSize[0] = DrawDevice.pointSize;
    constants.pointSize[1] = DrawDevice.pointSizeMin;
    constants.pointSize[2] = DrawDevice.pointSizeMax;
    constants.pointSize[3] = DrawDevice.pointScale ? 1.0f : 0.0f;
    constants.pointScale[0] = DrawDevice.pointScaleABC[0];
    constants.pointScale[1] = DrawDevice.pointScaleABC[1];
    constants.pointScale[2] = DrawDevice.pointScaleABC[2];
    constants.pointScale[3] = 0.0f;
    static_assert(sizeof(render::PointSpriteConstants) <= sizeof(render::ProjectedLayerConstants), "EffectConstants holds them");
    std::memcpy(context.map(EffectConstants.get(), rhi::MapMode::WriteDiscard), &constants, sizeof(constants));
    context.unmap(EffectConstants.get());

    context.setVertexBuffer(0, DrawDevice.vertexBuffer->resource->gpuBuffer(), DrawDevice.vertexStride, 0);
    context.setVertexBuffer(render::VertexDefaultsSlot, VertexDefaults.get(), 0, 0);
    context.setConstantBuffer(rhi::ShaderStage::Vertex, render::w3dslot::VertexConstants, VertexConstants.get());
    context.setConstantBuffer(rhi::ShaderStage::Pixel, render::w3dslot::PixelConstants, PixelConstants.get());
    context.setConstantBuffer(rhi::ShaderStage::Vertex, render::effectslot::EffectConstants, EffectConstants.get());
    context.setPipeline(pipeline);
    context.setStencilRef(DrawDevice.stencilRef);
    Set_Draw_Viewport(context);
    Bind_Glow_Target(glow);
    context.drawInstanced(4, count, 0, start_vertex);
}

void Renderer::Draw_Strip(unsigned int start_index, unsigned int polygon_count,
                          unsigned int min_vertex_index, unsigned int vertex_count)
{
    WWASSERT(Is_Main_Thread());
    Apply_Render_State_Changes();
    if (!TriangleDrawEnabled || !Device)
    {
        return;
    }
    (void)min_vertex_index; (void)vertex_count; // the vertex range only matters to sorting buffers
    if (Is_Sorting_Type(RenderState.vertex_buffer_types[0]) || Is_Sorting_Type(RenderState.index_buffer_type))
    {
        // The only strips are the water tracks' (W3DWaterTracks), from DX8 buffers.
        Report_Missing("strips from sorting buffers");
        return;
    }
    Draw_Indexed(ShaderClass::CurrentShader, rhi::Topology::TriangleStrip, polygon_count + 2, start_index + RenderState.iba_offset);
}

// DrawPrimitiveUP: vertices from memory, drawn with what the device holds and the applied
// shader bits. The game draws only pretransformed vertices so (the smudges' hardware test,
// the rectangles of the stencil effects): the vertex part of Shaders/Screen.hlsl with the
// material shader's pixel part. Direct3D 8 leaves stream 0 unset after such a draw; the
// vertex format is the one of the draw.
static void Draw_From_Memory(uint32_t applied_bits, rhi::Topology topology, unsigned vertex_count,
                             RenderVertexFormat vertex_format, const void * vertices, unsigned stride)
{
    DrawDevice.vertexBuffer = nullptr;
    DrawDevice.vertexStride = 0;
    DrawDevice.vertexFormat = vertex_format;
    render::VertexFormat format;
    if (!render::decodeVertexFormat(vertex_format, format) || format.stride != stride)
    {
        Backend_Log("draw from memory with the unknown vertex format %#x", (unsigned)vertex_format);
        return;
    }
    if (!format.pretransformed)
    {
        Report_Missing("draws from memory of untransformed vertices");
        return;
    }
    const size_t size = size_t(vertex_count) * stride;
    if (size > ScreenVerticesSize)
    {
        Report_Missing("draws from memory of many vertices");
        return;
    }
    const uint32_t bits = Device_Bits(applied_bits);
    const unsigned alpha_test = (bits & render::w3d::MASK_ALPHATEST) ? 1 : 0;
    DrawShaders shaders;
    shaders.vertexShader = EffectShaders.screenVertexShader.get();
    switch (ActiveEffect)
    {
    case DrawEffect::Material:
        shaders.pixelShader = MaterialShaders.pixelShaderFor(bits);
        shaders.id = 0x800 | alpha_test;
        shaders.name = "Screen";
        break;
    case DrawEffect::VertexAlpha:
        shaders.pixelShader = EffectShaders.smudgeScreenPixelShader[alpha_test].get();
        shaders.id = 0xA00 | alpha_test; // 0x900 is the water
        shaders.name = "ScreenVertexAlpha";
        break;
    case DrawEffect::Monochrome:
        // monochrome.nvp replaces the stages; the filter draws with the opaque preset (no alpha test).
        shaders.pixelShader = EffectShaders.monochromePixelShader.get();
        shaders.id = 0xB00;
        shaders.name = "Monochrome";
        break;
    default:
        Report_Missing("draws from memory in this effect");
        return;
    }
    const rhi::Pipeline * pipeline = Draw_Pipeline(bits, format, topology, shaders);
    if (pipeline == nullptr)
    {
        return;
    }

    rhi::CommandContext & context = Device->context();
    render::W3DMaterialDraw draw;
    Make_Material_Draw(draw, bits, format);
    Set_Stage_Texture(context, 0, draw.hasTexture[0]);
    Set_Stage_Texture(context, 1, draw.hasTexture[1]);
    render::W3DVertexConstants vertex_constants;
    render::W3DPixelConstants pixel_constants;
    render::w3dMaterialConstants(draw, vertex_constants, pixel_constants);
    std::memcpy(context.map(VertexConstants.get(), rhi::MapMode::WriteDiscard), &vertex_constants, sizeof(vertex_constants));
    context.unmap(VertexConstants.get());
    std::memcpy(context.map(PixelConstants.get(), rhi::MapMode::WriteDiscard), &pixel_constants, sizeof(pixel_constants));
    context.unmap(PixelConstants.get());
    std::memcpy(context.map(ScreenVertices.get(), rhi::MapMode::WriteDiscard), vertices, size);
    context.unmap(ScreenVertices.get());
    render::ScreenConstants constants;
    constants.viewport[0] = float(Viewport.x);
    constants.viewport[1] = float(Viewport.y);
    constants.viewport[2] = float(Viewport.width);
    constants.viewport[3] = float(Viewport.height);
    std::memcpy(context.map(ScreenConstants.get(), rhi::MapMode::WriteDiscard), &constants, sizeof(constants));
    context.unmap(ScreenConstants.get());

    context.setVertexBuffer(0, ScreenVertices.get(), stride, 0);
    context.setVertexBuffer(render::VertexDefaultsSlot, VertexDefaults.get(), 0, 0);
    context.setConstantBuffer(rhi::ShaderStage::Vertex, render::w3dslot::VertexConstants, VertexConstants.get());
    context.setConstantBuffer(rhi::ShaderStage::Pixel, render::w3dslot::PixelConstants, PixelConstants.get());
    context.setConstantBuffer(rhi::ShaderStage::Vertex, render::effectslot::EffectConstants, ScreenConstants.get());
    if (ActiveEffect == DrawEffect::Monochrome)
    {
        // MonochromeConstants, filled by Draw_Monochrome.
        context.setConstantBuffer(rhi::ShaderStage::Pixel, render::effectslot::EffectConstants, EffectConstants.get());
    }
    context.setPipeline(pipeline);
    context.setStencilRef(DrawDevice.stencilRef);
    Set_Draw_Viewport(context);
    Bind_Glow_Target(false);
    context.draw(vertex_count, 0);
}

void Renderer::Draw_User_Primitives(RenderPrimitive type, unsigned int primitive_count,
                                    RenderVertexFormat format, const void * vertices, unsigned int stride)
{
    WWASSERT(Is_Main_Thread());
    if (!Device)
    {
        return;
    }
    unsigned count = 0;
    rhi::Topology topology = rhi::Topology::TriangleList;
    switch (type)
    {
    case RenderPrimitive_PointList:     topology = rhi::Topology::PointList;     count = primitive_count; break;
    case RenderPrimitive_LineList:      topology = rhi::Topology::LineList;      count = primitive_count * 2; break;
    case RenderPrimitive_LineStrip:     topology = rhi::Topology::LineStrip;     count = primitive_count + 1; break;
    case RenderPrimitive_TriangleList:  topology = rhi::Topology::TriangleList;  count = primitive_count * 3; break;
    case RenderPrimitive_TriangleStrip: topology = rhi::Topology::TriangleStrip; count = primitive_count + 2; break;
    default:
        // Direct3D 11 has no fans; the game draws none from memory.
        Report_Missing("triangle fans from memory");
        return;
    }
    Draw_From_Memory(ShaderClass::CurrentShader, topology, count, format, vertices, stride);
}

//-----------------------------------------------------------------------------
// Effects (Weg Schritt 6g)
//-----------------------------------------------------------------------------


//-----------------------------------------------------------------------------
// Terrain (Shaders/Terrain.hlsl). What the effects change on the device (DrawDevice) is
// changed where the Direct3D 8 renderer changes it (Backend/DX8Effects.cpp): the stages'
// textures, filters, addressing and coordinate sources stay set after the effect, and the
// draws after it may depend on them. The colour itself is the effect's shader. The projected
// layers' coordinates are the camera-space position times their layer matrix, which the
// effect's vertex shader computes (the matrix built as Direct3D 8's texture matrix was); the
// stages' coordinate sources are not used for them, End_Terrain resets them as Direct3D 8 did.
//-----------------------------------------------------------------------------

static void Set_Stage_Filter(unsigned stage, TexFilter min, TexFilter mag)
{
    DrawDevice.stages[stage].minFilter = min;
    DrawDevice.stages[stage].magFilter = mag;
}

static void Set_Stage_Clamp(unsigned stage, bool clamp)
{
    const rhi::AddressMode mode = clamp ? rhi::AddressMode::Clamp : rhi::AddressMode::Wrap;
    DrawDevice.stages[stage].addressU = mode;
    DrawDevice.stages[stage].addressV = mode;
}

// TEXCOORDINDEX = uv set: the stage reads that vertex uv set, through the texture matrix it has.
static void Set_Stage_UV_Set(unsigned stage, unsigned uv_set)
{
    render::TextureMapping & m = DrawDevice.stages[stage].mapping;
    m.input = render::MappingInput::VertexUV;
    m.uvSet = uv_set;
}

// The layer matrix of a projected layer (Render/W3DEffects.h), with the steps of
// Set_Projected_Layer_Transform in Backend/DX8Effects.cpp: the inverse of the view as it is
// now, then one product per step of the layer, the translations only where the layer uses
// them (a translation by 0 can turn a -0 into +0). Matrix4x4 holds the transpose of the
// Direct3D layout, so each product is the D3DX product the other way round; Inverse_SSE and
// the product give the same bits as D3DX.
static Matrix4x4 Layer_Translation(const float t[2])
{
    return Matrix4x4(
        1.0f, 0.0f, 0.0f, t[0],
        0.0f, 1.0f, 0.0f, t[1],
        0.0f, 0.0f, 1.0f, 0.0f,
        0.0f, 0.0f, 0.0f, 1.0f);
}

static void Projected_Layer_Matrix(float out[4][4], const RenderProjectedLayer & layer)
{
    WWASSERT(layer.use_origin || (layer.origin[0] == 0.0f && layer.origin[1] == 0.0f));
    WWASSERT(layer.use_offset || (layer.offset[0] == 0.0f && layer.offset[1] == 0.0f));

    Matrix4x4 m;
    float det;
    Matrix4x4::Inverse_SSE(&m, &det, DrawDevice.view);

    const Matrix4x4 scale(
        layer.scale[0], 0.0f, 0.0f, 0.0f,
        0.0f, layer.scale[1], 0.0f, 0.0f,
        0.0f, 0.0f, 1.0f, 0.0f,
        0.0f, 0.0f, 0.0f, 1.0f);
    if (layer.use_origin)
    {
        m = Layer_Translation(layer.origin) * m;
    }
    m = scale * m;
    if (layer.use_offset)
    {
        m = Layer_Translation(layer.offset) * m;
    }
    Transpose(out, m);
}

static void Set_Effect_Layer(int index, const RenderProjectedLayer & layer)
{
    Projected_Layer_Matrix(LayerEffect.layer[index], layer);
}

//-----------------------------------------------------------------------------
// Water (Shaders/Water.hlsl): rivers, areas and the grid, with the device changes of the
// water in Backend/DX8Effects.cpp in the same order. The two pixel shaders of the game are
// Water.hlsl; the stages hold what Direct3D 8's stages held for them: the water texture and
// the sparkles on uv set 0, the noise as a projected layer on stage 2, on stage 3 the alpha
// edge on uv set 1 (river) or the shroud as a projected layer (area). The mip filters of
// stages 1 and 2 stay as the draws before left them, as in Direct3D 8 (Plan/Effekte).
//-----------------------------------------------------------------------------

static void Set_Prelit_Material();

static void Fill_Water_White_Texture()
{
    SurfaceClass * surface = WaterWhiteTexture->Get_Surface_Level();
    int pitch;
    void * bits = surface->Lock(&pitch);
    const unsigned int bytes_per_pixel = surface->Get_Bytes_Per_Pixel();
    surface->Draw_Pixel(0, 0, 0xffffffff, bytes_per_pixel, bits, pitch);
    surface->Unlock();
    REF_PTR_RELEASE(surface);
}

static TextureClass * Water_White_Texture()
{
    if (WaterWhiteTexture == nullptr)
    {
        WaterWhiteTexture = W3DNEW TextureClass(1, 1, WW3D_FORMAT_A4R4G4B4, MIP_LEVELS_1);
        Fill_Water_White_Texture();
    }
    else if (!WaterWhiteTexture->Is_Initialized())
    {
        WaterWhiteTexture->Init();
        Fill_Water_White_Texture();
    }
    return WaterWhiteTexture;
}

static void Ensure_Initialized(TextureClass * texture)
{
    if (!texture->Is_Initialized())
    {
        texture->Init();
    }
}

// TEXCOORDINDEX = CAMERASPACEPOSITION, TEXTURETRANSFORMFLAGS = COUNT2, the layer matrix, on
// any stage (the water's draws read stages 2 and 3 through LayerEffect).
static void Set_Projected_Mapping(unsigned stage, const RenderProjectedLayer & layer)
{
    render::TextureMapping & m = DrawDevice.stages[stage].mapping;
    m.input = render::MappingInput::CameraPosition;
    m.projected = false;
    m.transformed = true;
    Projected_Layer_Matrix(m.matrix, layer);
}

static void Set_Water_Shader(const RenderWaterDesc & water)
{
    Renderer::Set_Shader(water.additive ? ShaderClass::_PresetAdditiveShader : ShaderClass::_PresetAlphaShader);
    Set_Prelit_Material();
}

// Sparkles on stage 1 and noise on stage 2, both from uv set 0 / the camera position.
static void Set_Sparkles_And_Noise(const RenderWaterDesc & water)
{
    Ensure_Initialized(water.sparkles);
    Renderer::Bind_Texture(1, water.sparkles);

    Ensure_Initialized(water.noise.texture);
    Renderer::Bind_Texture(2, water.noise.texture);

    Set_Stage_Clamp(1, false);

    Set_Projected_Mapping(2, water.noise);
    Set_Stage_Clamp(2, false);
    Set_Effect_Layer(0, water.noise);
}

// The shroud of an area on stage 3 (Set_Shroud_Stage), then the depth test the water needs
// after it: the shroud compares for equal, the water writes no depth.
static void Set_Area_Shroud(const RenderProjectedLayer & shroud)
{
    Set_Prelit_Material();
    Renderer::Set_Texture(3, shroud.texture);
    Renderer::Apply_Render_State_Changes();
    Set_Projected_Mapping(3, shroud);
    Set_Effect_Layer(1, shroud);
    DrawDevice.depthFunc = rhi::CompareFunc::LessEqual;
}

// Everything an area and the grid set before their draw.
static void Setup_Area(const RenderWaterDesc & water)
{
    Renderer::Set_Texture(0, water.water);
    Set_Water_Shader(water);
    Renderer::Apply_Render_State_Changes();

    LayerEffect = render::ProjectedLayerConstants();
    if (water.shroud.texture != nullptr)
    {
        Set_Area_Shroud(water.shroud);
    }
    else
    {
        Renderer::Bind_Texture(3, Water_White_Texture());
    }

    // ALPHAOP ADD on stage 0 has no effect: the pixel shader makes the colour. Direct3D 8
    // keeps it afterwards for the next shader with the same texturing bits; this backend does
    // not, because the callers clear it: WaterRenderObjClass::Render and the WorldBuilder's
    // DrawObject invalidate the cached states after the water. In the game only the sky box
    // (DrawSkyBox, off unless an INI turns it on) is drawn before that and could take it over.
    Set_Stage_UV_Set(0, 0);
    Set_Stage_UV_Set(1, 0);

    Set_Sparkles_And_Noise(water);

    Set_Stage_Filter(0, TexFilter::Linear, TexFilter::Linear);
    Set_Stage_Filter(1, TexFilter::Linear, TexFilter::Linear);
    Set_Stage_Filter(2, TexFilter::Linear, TexFilter::Linear);
    // c0 = 0.1: neither shader reads it.
    WaterKind = 1;
}

// The copies are written again next frame: not bound then.
static void End_Water_Surface()
{
    WaterSurfaceDraw = false;
    rhi::CommandContext & context = Device->context();
    context.setTexture(rhi::ShaderStage::Pixel, 7, nullptr);
    context.setTexture(rhi::ShaderStage::Pixel, 8, nullptr);
    context.setTexture(rhi::ShaderStage::Pixel, 9, nullptr);
}

static bool Copy_Receiver_Depth();
static bool Invert4(double out[4][4], const double in[4][4]);
static void To_Double4(double out[4][4], const Matrix4x4 & m);

// Whether this water is drawn with psSurface: only the 3D view on the back buffer. Copies the
// picture and the depth without water before the first water of the frame.
static bool Prepare_Water_Surface(const RenderWaterDesc & water)
{
    if (!(WaterSurface[0] > 0.0f) || WaterSurfaceFailed || !Device || water.additive || Bound.texture != nullptr
        || Bound.proxied != nullptr || Bound.depth != DepthBuffer.get()
        || Projection[3][2] != -1.0f || Projection[0][0] == 0.0f || Projection[1][1] == 0.0f)
    {
        return false;
    }
    double view[4][4], camera[4][4];
    To_Double4(view, DrawDevice.view);
    if (!Invert4(camera, view))
    {
        return false;
    }
    if (!WaterSurfaceBuffer)
    {
        WaterSurfaceBuffer = Device->createBuffer(
            { sizeof(render::WaterSurfaceConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "WaterSurface" });
        rhi::SamplerDesc desc;
        desc.mipFilter = rhi::MipFilter::Point;
        desc.addressU = desc.addressV = desc.addressW = rhi::AddressMode::Clamp;
        WaterPictureSampler = Device->createSampler(desc);
    }
    if (!WaterSurfaceBuffer || !WaterPictureSampler)
    {
        Backend_Log("water surface failed: %s", Device->lastError().c_str());
        WaterSurfaceFailed = true;
        return false;
    }
    rhi::CommandContext & context = Device->context();
    const uint32_t width = Device->backBufferWidth();
    const uint32_t height = Device->backBufferHeight();
    if (WaterPictureFrame != FrameCount)
    {
        const bool copied = Copy_Receiver_Depth() && Copy_Picture(width, height);
        // The game's target again (the glow target is bound again by the next draw that glows).
        context.setRenderTargets(Bound.color, Bound.depth);
        GlowBound = false;
        if (!copied)
        {
            WaterSurfaceFailed = true;
            return false;
        }
        WaterPictureFrame = FrameCount;
    }
    // As in Draw_Ambient_Occlusion.
    const float vx = float(Viewport.x) + 0.5f;
    const float vy = float(Viewport.y) + 0.5f;
    const float vw = float(Viewport.width);
    const float vh = float(Viewport.height);
    const float z_range = Viewport.max_z > Viewport.min_z ? Viewport.max_z - Viewport.min_z : 1.0f;
    render::WaterSurfaceConstants c = {};
    c.pixelToView[0] = 2.0f / vw / Projection[0][0];
    c.pixelToView[1] = -2.0f / vh / Projection[1][1];
    c.pixelToView[2] = (-2.0f * vx / vw - 1.0f + Projection[0][2]) / Projection[0][0];
    c.pixelToView[3] = (2.0f * vy / vh + 1.0f + Projection[1][2]) / Projection[1][1];
    c.depthInfo[0] = Projection[2][3];
    c.depthInfo[1] = Projection[2][2];
    c.depthInfo[2] = 1.0f / z_range;
    c.depthInfo[3] = -Viewport.min_z / z_range;
    c.viewInfo[0] = float(Viewport.x);
    c.viewInfo[1] = float(Viewport.y);
    c.viewInfo[2] = vw;
    c.viewInfo[3] = vh;
    for (int r = 0; r < 3; ++r)
    {
        for (int k = 0; k < 4; ++k)
        {
            c.viewToWorld[r][k] = float(camera[r][k]);
        }
    }
    for (int i = 0; i < 4; ++i)
    {
        c.sun[i] = WaterSurface[2 + i];
    }
    c.surfaceInfo[0] = WaterSurface[1];
    c.surfaceInfo[1] = DepthBuffer->desc().sampleCount > 1 ? 1.0f : 0.0f;
    c.surfaceInfo[2] = 1.0f / float(width);
    c.surfaceInfo[3] = 1.0f / float(height);
    std::memcpy(context.map(WaterSurfaceBuffer.get(), rhi::MapMode::WriteDiscard), &c, sizeof(c));
    context.unmap(WaterSurfaceBuffer.get());
    return true;
}

static void Draw_River(const RenderWaterDesc & water, const DynamicVBAccessClass & vertices,
                       const DynamicIBAccessClass & indices, unsigned int start_index, unsigned int polygon_count,
                       unsigned int min_vertex_index, unsigned int vertex_count)
{
    Renderer::Set_Transform(RenderTransform_World, Matrix3D(1));
    Renderer::Set_Index_Buffer(indices, 0);
    Renderer::Set_Vertex_Buffer(vertices);
    Renderer::Set_Texture(0, water.water);

    Set_Water_Shader(water);
    Renderer::Apply_Render_State_Changes();
    // ALPHAOP ADD on stage 0: as for the areas (Setup_Area).
    Ensure_Initialized(water.alpha_edge);
    Renderer::Bind_Texture(3, water.alpha_edge);
    Set_Stage_Clamp(3, false);
    Set_Stage_UV_Set(0, 0);
    Set_Stage_UV_Set(1, 0);
    Set_Stage_UV_Set(3, 1);

    LayerEffect = render::ProjectedLayerConstants();
    Set_Sparkles_And_Noise(water);

    Set_Stage_Filter(0, TexFilter::Linear, TexFilter::Linear);
    Set_Stage_Filter(1, TexFilter::Linear, TexFilter::Linear);
    Set_Stage_Filter(2, TexFilter::Linear, TexFilter::Linear);
    Set_Stage_Filter(3, TexFilter::Linear, TexFilter::Linear);
    WaterKind = 0;
    WaterSurfaceDraw = Prepare_Water_Surface(water);
    ActiveEffect = DrawEffect::Water;

    // Additive: the colour times alpha, so the alpha edge darkens the banks.
    if (water.additive)
    {
        DrawDevice.srcBlend = rhi::BlendFactor::SrcAlpha;
    }
    const rhi::CullMode cull = DrawDevice.cull;
    DrawDevice.cull = rhi::CullMode::None;

    Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);

    ActiveEffect = DrawEffect::Material;
    if (WaterSurfaceDraw)
    {
        End_Water_Surface();
    }
    if (water.additive)
    {
        DrawDevice.srcBlend = rhi::BlendFactor::One;
    }
    DrawDevice.cull = cull;
}

static void Draw_Area(const RenderWaterDesc & water, const DynamicVBAccessClass & vertices,
                      const DynamicIBAccessClass & indices, unsigned int start_index, unsigned int polygon_count,
                      unsigned int min_vertex_index, unsigned int vertex_count)
{
    Renderer::Set_Transform(RenderTransform_World, Matrix3D(1));
    Renderer::Set_Index_Buffer(indices, 0);
    Renderer::Set_Vertex_Buffer(vertices);

    Setup_Area(water);
    WaterSurfaceDraw = Prepare_Water_Surface(water);
    ActiveEffect = DrawEffect::Water;

    // The soft edge: the destination alpha the terrain wrote (back buffer with alpha). psSurface
    // has its edge from the depth of the water.
    if (water.soft_edge && !WaterSurfaceDraw)
    {
        DrawDevice.srcBlend = rhi::BlendFactor::DestAlpha;
        if (!water.additive)
        {
            DrawDevice.dstBlend = rhi::BlendFactor::InvDestAlpha;
        }
    }

    const rhi::CullMode cull = DrawDevice.cull;
    DrawDevice.cull = rhi::CullMode::None;

    Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);

    ActiveEffect = DrawEffect::Material;
    if (WaterSurfaceDraw)
    {
        End_Water_Surface();
    }
    // Blending back as the W3D shader set it.
    if (!water.additive)
    {
        DrawDevice.srcBlend = rhi::BlendFactor::SrcAlpha;
        DrawDevice.dstBlend = rhi::BlendFactor::InvSrcAlpha;
    }
    else
    {
        DrawDevice.srcBlend = rhi::BlendFactor::One;
        DrawDevice.dstBlend = rhi::BlendFactor::One;
    }

    if (water.shroud.texture != nullptr)
    {
        // Reset_Shroud_Stage(3) and the stage's texture off; the game left EQUAL here.
        Renderer::Set_Texture(3, nullptr);
        Set_Stage_Passthrough(3, 3);
        Renderer::Bind_Texture(3, nullptr);
        DrawDevice.depthFunc = rhi::CompareFunc::Equal;
    }
    DrawDevice.cull = cull;
}

void Renderer::Draw_Water(const RenderWaterDesc & water, const DynamicVBAccessClass & vertices,
                          const DynamicIBAccessClass & indices, unsigned int start_index,
                          unsigned int polygon_count, unsigned int min_vertex_index, unsigned int vertex_count)
{
    if (water.kind == RenderWater_River)
    {
        Draw_River(water, vertices, indices, start_index, polygon_count, min_vertex_index, vertex_count);
    }
    else
    {
        Draw_Area(water, vertices, indices, start_index, polygon_count, min_vertex_index, vertex_count);
    }
}

void Renderer::Draw_Water_Grid(const RenderWaterDesc & water, const Matrix3D & world,
                               const VertexBufferClass * vertices, const IndexBufferClass * indices,
                               unsigned int polygon_count, unsigned int vertex_count)
{
    WWASSERT(water.kind == RenderWater_Area);
    Renderer::Set_Transform(RenderTransform_World, world);
    Setup_Area(water);

    Renderer::Set_Index_Buffer(indices, 0);
    Renderer::Set_Vertex_Buffer(vertices);
    Renderer::Apply_Render_State_Changes();

    // The grid leaves the shroud on stage 3 and the depth test as they are.
    ActiveEffect = DrawEffect::Water;
    Renderer::Draw_Strip(0, polygon_count, 0, vertex_count);
    ActiveEffect = DrawEffect::Material;

    Renderer::Set_Texture(0, nullptr);
    Renderer::Set_Texture(1, nullptr);
    ShaderClass::Invalidate();
}

//-----------------------------------------------------------------------------
// Layers on W3D materials (rendereffect.h): the shroud, the clouds and the cross-fade mask on
// one stage of a W3D material, as W3DShaderManager's shaders set them up (Backend/
// DX8Effects.cpp). They draw with the material shader: the stage takes its coordinates from
// the camera-space position through the layer matrix (MappingInput::CameraPosition, the same
// product as Direct3D 8's CAMERASPACEPOSITION with two coordinates), and a layer on stage 1
// modulates colour and alpha with what stage 0 gave, which are the detail functions SCALE and
// SCALE (texture * current). Stages 0 and 1 only: the game sets no layer on others.
//-----------------------------------------------------------------------------

// TEXCOORDINDEX = CAMERASPACEPOSITION, TEXTURETRANSFORMFLAGS = COUNT2, the layer matrix.
static void Set_Projected_Stage(unsigned stage, const RenderProjectedLayer & layer)
{
    WWASSERT(stage < 2);
    render::TextureMapping & m = DrawDevice.stages[stage].mapping;
    m.input = render::MappingInput::CameraPosition;
    m.projected = false;
    m.transformed = true;
    Projected_Layer_Matrix(m.matrix, layer);
}

static void Set_Prelit_Material()
{
    VertexMaterialClass * material = VertexMaterialClass::Get_Preset(VertexMaterialClass::PRELIT_DIFFUSE);
    Renderer::Set_Material(material);
    REF_PTR_RELEASE(material);
}

// ShroudTextureShader::set: on stage 0 with the shader of the shroud pass, always with the
// depth compared for equal.
static void Set_Shroud_Stage(unsigned stage, const RenderProjectedLayer & shroud, bool debug_alpha)
{
    Set_Prelit_Material();
    Renderer::Set_Texture(stage, shroud.texture);
    if (stage == 0)
    {
        Renderer::Set_Shader(debug_alpha ? ShaderClass::_PresetAlphaSpriteShader : ShaderClass::_PresetMultiplicativeSpriteShader);
    }
    Renderer::Apply_Render_State_Changes();

    DrawDevice.depthFunc = rhi::CompareFunc::Equal;
    Set_Projected_Stage(stage, shroud);
}

void Renderer::Begin_Shroud_Pass(const RenderProjectedLayer & shroud, bool debug_alpha)
{
    Set_Shroud_Stage(0, shroud, debug_alpha);
}

// The shore waves: the shroud stage, its colour and alpha times the shroud, the depth test
// back to less or equal.
void Renderer::Set_Shroud_Layer(unsigned stage, const RenderProjectedLayer & shroud)
{
    WWASSERT(stage == 1);
    // A layer on stage 1 with texturing off was a combination the game never drew.
    WWASSERT((ShaderClass::CurrentShader & ShaderClass::MASK_TEXTURING) != 0);
    Set_Shroud_Stage(stage, shroud, false);
    DrawDevice.detailColorFunc = ShaderClass::DETAILCOLOR_SCALE;
    DrawDevice.detailAlphaFunc = ShaderClass::DETAILALPHA_SCALE;
    DrawDevice.depthFunc = rhi::CompareFunc::LessEqual;
}

// ShroudTextureShader::reset: no texture, depth less or equal, the stage on its own uv set
// without a texture matrix. Its operations stay as they were.
void Renderer::End_Shroud(unsigned stage)
{
    Renderer::Set_Texture(stage, nullptr);
    DrawDevice.depthFunc = rhi::CompareFunc::LessEqual;
    Set_Stage_Passthrough(stage, stage);
}

// The trees' shroud (W3DShaderManager::setShroudTex in the original): the colour times the
// shroud, the alpha the stage before's (SELECTARG2, the detail alpha off). The texture is
// set (applied with the next Apply_Render_State_Changes), the stage projected.
void Renderer::Set_Shroud_Colour_Layer(unsigned stage, const RenderProjectedLayer & shroud)
{
    WWASSERT(stage == 1);
    Renderer::Set_Texture(stage, shroud.texture);
    Set_Projected_Stage(stage, shroud);
    DrawDevice.detailColorFunc = ShaderClass::DETAILCOLOR_SCALE;
    DrawDevice.detailAlphaFunc = ShaderClass::DETAILALPHA_DISABLE;
}

// CloudTextureShader: linear, repeating, colour and alpha times the clouds. The texture is
// bound as it is.
void Renderer::Set_Cloud_Layer(unsigned stage, const RenderProjectedLayer & clouds)
{
    WWASSERT(stage == 1);
    WWASSERT((ShaderClass::CurrentShader & ShaderClass::MASK_TEXTURING) != 0);
    Set_Projected_Stage(stage, clouds);
    Set_Stage_Filter(stage, TexFilter::Linear, TexFilter::Linear);
    Set_Stage_Clamp(stage, false);
    DrawDevice.detailColorFunc = ShaderClass::DETAILCOLOR_SCALE;
    DrawDevice.detailAlphaFunc = ShaderClass::DETAILALPHA_SCALE;
    Renderer::Bind_Texture(stage, clouds.texture);
}

void Renderer::End_Cloud_Layer(unsigned stage)
{
    WWASSERT(stage == 1);
    Renderer::Bind_Texture(stage, nullptr);
    Set_Stage_Passthrough(stage, stage);
    DrawDevice.detailColorFunc = ShaderClass::DETAILCOLOR_DISABLE;
    DrawDevice.detailAlphaFunc = ShaderClass::DETAILALPHA_DISABLE;
}

// MaskTextureShader: the prelit material, the mask on stage 0, opaque without lighting
// gradient (the colour is the mask).
void Renderer::Begin_Mask_Pass(const RenderProjectedLayer & mask)
{
    Set_Prelit_Material();
    Renderer::Set_Texture(0, mask.texture);
    ShaderClass shader = ShaderClass::_PresetOpaqueShader;
    shader.Set_Primary_Gradient(ShaderClass::GRADIENT_DISABLE);
    Renderer::Set_Shader(shader);
    Renderer::Apply_Render_State_Changes();

    Set_Projected_Stage(0, mask);
}

void Renderer::End_Mask_Pass()
{
    Renderer::Set_Texture(0, nullptr);
    Set_Stage_Passthrough(0, 0);
}

// TerrainShaderPixelShader::set: the tiles on stages 0 and 1 (uv sets 0 and 1, clamped), the
// layers in use on stage 2 (and 3).
void Renderer::Begin_Terrain(const RenderTerrainDesc & terrain)
{
    Apply_Render_State_Changes();

    Bind_Texture(0, terrain.tiles[0]);
    Bind_Texture(1, terrain.tiles[1]);
    Set_Stage_Clamp(0, true);
    Set_Stage_Clamp(1, true);
    Set_Stage_UV_Set(0, 0);
    Set_Stage_UV_Set(1, 1);

    const TexFilter filter = terrain.filter != RenderTerrainFilter_Point ? TexFilter::Linear : TexFilter::Point;
    Set_Stage_Filter(0, filter, filter);
    Set_Stage_Filter(1, filter, filter);
    // TheSuperHackers @feature Kollege 16/12/2026 With the anisotropic texture filter (the
    // option) the ground's tiles too: it stays sharp into the distance (Etappe 3b).
    if (terrain.filter != RenderTerrainFilter_Point
        && WW3D::Get_Texture_Filter() == TextureFilterClass::TEXTURE_FILTER_ANISOTROPIC)
    {
        for (unsigned stage = 0; stage < 2; ++stage)
        {
            DrawDevice.stages[stage].minFilter = TexFilter::Anisotropic;
            DrawDevice.stages[stage].magFilter = TexFilter::Anisotropic;
            DrawDevice.stages[stage].mipFilter = TexFilter::Linear;
        }
    }
    else if (terrain.filter == RenderTerrainFilter_Trilinear)
    {
        DrawDevice.stages[0].mipFilter = TexFilter::Linear;
        DrawDevice.stages[1].mipFilter = TexFilter::Linear;
    }
    else
    {
        DrawDevice.stages[0].mipFilter = TexFilter::Point;
        DrawDevice.stages[1].mipFilter = TexFilter::Linear;
    }

    ActiveEffect = DrawEffect::Terrain;
    LayerEffect = render::ProjectedLayerConstants();
    if (GroundDetailOn)
    {
        // Brightness varies by up to 8 % over about 80 world units (8 map cells).
        LayerEffect.groundDetail[1] = 0.08f;
        LayerEffect.groundDetail[3] = 1.0f / 80.0f;
    }
    if (!terrain.use_clouds && !terrain.use_light_map)
    {
        EffectLayers = 0;
        return;
    }

    Set_Stage_Clamp(2, false);
    if (terrain.use_clouds && terrain.use_light_map)
    {
        // clouds on stage 2, the light map on stage 3
        Set_Stage_Clamp(3, false);
        Bind_Texture(2, terrain.clouds.texture);
        Bind_Texture(3, terrain.light_map.texture);
        Set_Stage_Filter(2, TexFilter::Linear, TexFilter::Linear);
        Set_Stage_Filter(3, TexFilter::Point, TexFilter::Linear);
        Set_Effect_Layer(0, terrain.clouds);
        Set_Effect_Layer(1, terrain.light_map);
        EffectLayers = 2;
    }
    else if (terrain.use_clouds)
    {
        Bind_Texture(2, terrain.clouds.texture);
        Set_Stage_Filter(2, TexFilter::Linear, TexFilter::Linear);
        Set_Effect_Layer(0, terrain.clouds);
        EffectLayers = 1;
    }
    else
    {
        Bind_Texture(2, terrain.light_map.texture);
        Set_Stage_Filter(2, TexFilter::Point, TexFilter::Linear);
        Set_Effect_Layer(0, terrain.light_map);
        EffectLayers = 1;
    }
}

// TerrainShaderPixelShader::reset: the textures off, every stage back on its own uv set
// without a texture matrix, then the cached states invalidated.
void Renderer::End_Terrain()
{
    Bind_Texture(2, nullptr);
    Bind_Texture(3, nullptr);
    Bind_Texture(0, nullptr);
    Bind_Texture(1, nullptr);
    for (unsigned stage = 0; stage < 4; ++stage)
    {
        Set_Stage_Passthrough(stage, stage);
    }
    ActiveEffect = DrawEffect::Material;
    Invalidate_Cached_Render_States();
}

// The flat terrain (Shaders/FlatTerrain.hlsl), as FlatTerrainShaderPixelShader::set set up the
// stages (Backend/DX8Effects.cpp): the tile on stage 1 from uv set 0, the layers in use
// (shroud, clouds, light map) on stage 0, 2, 3 in turn, each as a projected layer.
static unsigned Next_Flat_Layer_Stage(unsigned stage)
{
    ++stage;
    if (stage == 1)
    {
        ++stage;
    }
    return stage;
}

// A projected layer of the flat terrain on a stage: the stage's mapping (stage 0 is read
// through it) and, on stages 2 and 3, the effect's layer matrix (Layers.hlsli).
static void Set_Flat_Projected_Layer(unsigned stage, const RenderProjectedLayer & layer)
{
    Set_Projected_Mapping(stage, layer);
    if (stage >= 2)
    {
        Set_Effect_Layer(int(stage - 2), layer);
    }
}

// A cloud or light map layer of the flat terrain (Set_Flat_Terrain_Layer).
static void Set_Flat_Terrain_Layer(unsigned stage, const RenderProjectedLayer & layer)
{
    Set_Stage_Clamp(stage, false);
    Renderer::Bind_Texture(stage, layer.texture);
    Set_Flat_Projected_Layer(stage, layer);
    Set_Stage_Filter(stage, TexFilter::Linear, TexFilter::Linear);
}

void Renderer::Begin_Flat_Terrain(const RenderFlatTerrainDesc & terrain)
{
    Set_Stage_Clamp(0, true);
    Set_Texture(0, terrain.clouds.texture);
    Set_Texture(1, terrain.clouds.texture);
    Apply_Render_State_Changes();

    // the tile on stage 1
    Set_Stage_Clamp(1, true);
    Set_Stage_Passthrough(1, 0);
    const TexFilter filter = terrain.filter != RenderTerrainFilter_Point ? TexFilter::Linear : TexFilter::Point;
    Set_Stage_Filter(1, filter, filter);
    DrawDevice.stages[1].mipFilter = terrain.filter == RenderTerrainFilter_Trilinear ? TexFilter::Linear : TexFilter::Point;

    LayerEffect = render::ProjectedLayerConstants();
    unsigned stage = 0;
    unsigned layers = 0;
    if (terrain.use_shroud)
    {
        Set_Flat_Projected_Layer(stage, terrain.shroud);
        Set_Stage_Clamp(stage, true);
        Set_Stage_Filter(stage, TexFilter::Linear, TexFilter::Linear);
        Bind_Texture(stage, terrain.shroud.texture);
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
    // Set_Pixel_Shader(FlatTerrainShaders[layers])
    ActiveEffect = DrawEffect::FlatTerrain;
    FlatLayers = layers;

    DrawDevice.blendEnable = false;
    Apply_Render_State_Changes();
    // The game bound the light map once more, on the stage after the last layer.
    Bind_Texture(stage, terrain.light_map.texture);
}

//-----------------------------------------------------------------------------
// Roads (Shaders/Road.hlsl) and scorch marks (Shaders/Scorch.hlsl), with the device changes of
// the road shaders and the scorch texture in Backend/DX8Effects.cpp. The textures they set
// (Renderer::Set_Texture) are applied with the next Apply_Render_State_Changes and may set
// their own filters and addressing then, as in Direct3D 8.
//-----------------------------------------------------------------------------

// What Begin_Road drew with, for End_Road: with both layers the game's pixel shader, else the
// texture stages; they were reset differently.
static bool RoadWithBothLayers = false;

// The terrain's filter on a stage, as the game's terrain textures set it when applied.
static void Set_Terrain_Texture_Filter(unsigned stage, RenderTerrainFilter filter)
{
    const TexFilter f = filter != RenderTerrainFilter_Point ? TexFilter::Linear : TexFilter::Point;
    Set_Stage_Filter(stage, f, f);
    DrawDevice.stages[stage].mipFilter = filter == RenderTerrainFilter_Trilinear ? TexFilter::Linear : TexFilter::Point;
}

// Blended over by alpha.
static void Set_Road_Blending()
{
    DrawDevice.blendEnable = true;
    DrawDevice.srcBlend = rhi::BlendFactor::SrcAlpha;
    DrawDevice.dstBlend = rhi::BlendFactor::InvSrcAlpha;
}

// Depth tested (less or equal) but not written, unlit.
static void Set_Road_States()
{
    DrawDevice.depthFunc = rhi::CompareFunc::LessEqual;
    DrawDevice.depthWrite = false;
    DrawDevice.material.lighting = false;
}

// The road texture on stage 0, applied. For the terrain's tile atlas also what the game's alpha
// terrain texture set up when applied (clamped, the terrain's filter, uv set 1, blended; its
// stage operations are the effect's shader), which the road then sets over.
static void Set_Road_Texture(const RenderRoadDesc & road)
{
    Renderer::Set_Texture(0, road.texture);
    Renderer::Apply_Render_State_Changes();
    if (!road.terrain_tiles)
    {
        return;
    }
    Set_Terrain_Texture_Filter(0, road.filter);
    Set_Stage_Clamp(0, true);
    Set_Stage_UV_Set(0, 1);
    Set_Road_Blending();
}

// RoadShaderPixelShader::set: both layers, the clouds on stage 1, the light map on stage 2.
static void Begin_Road_Both_Layers(const RenderRoadDesc & road)
{
    Set_Road_Texture(road);
    Set_Stage_UV_Set(0, 0);
    Set_Road_States();
    Set_Road_Blending();

    const TexFilter mip = road.filter == RenderTerrainFilter_Trilinear ? TexFilter::Linear : TexFilter::Point;
    DrawDevice.stages[0].mipFilter = mip;
    DrawDevice.stages[1].mipFilter = mip;

    Set_Stage_Clamp(1, false);
    Set_Stage_Clamp(2, false);
    Renderer::Set_Texture(1, road.clouds.texture);
    Renderer::Set_Texture(2, road.light_map.texture);
    Set_Stage_Filter(1, TexFilter::Linear, TexFilter::Linear);
    Set_Stage_Filter(2, TexFilter::Point, TexFilter::Linear);
    Set_Effect_Layer(0, road.clouds);
    Set_Effect_Layer(1, road.light_map);
    EffectLayers = 2;
}

// RoadShader2Stage::set: no layer, or one on stage 1.
static void Begin_Road_Stages(const RenderRoadDesc & road)
{
    Set_Road_Texture(road);
    Set_Road_States();
    Set_Stage_UV_Set(0, 0);
    Set_Road_Blending();

    if (!road.use_clouds && !road.use_light_map)
    {
        EffectLayers = 0;
        return;
    }
    DrawDevice.stages[1].mipFilter = road.filter == RenderTerrainFilter_Trilinear ? TexFilter::Linear : TexFilter::Point;
    Set_Stage_Clamp(1, false);
    if (road.use_clouds)
    {
        Renderer::Set_Texture(1, road.clouds.texture);
        Set_Stage_Filter(1, TexFilter::Linear, TexFilter::Linear);
        Set_Effect_Layer(0, road.clouds);
    }
    else
    {
        Renderer::Set_Texture(1, road.light_map.texture);
        Set_Stage_Filter(1, TexFilter::Point, TexFilter::Linear);
        Set_Effect_Layer(0, road.light_map);
    }
    EffectLayers = 1;
}

void Renderer::Begin_Road(const RenderRoadDesc & road)
{
    LayerEffect = render::ProjectedLayerConstants();
    RoadWithBothLayers = road.use_clouds && road.use_light_map;
    if (RoadWithBothLayers)
    {
        Begin_Road_Both_Layers(road);
    }
    else
    {
        Begin_Road_Stages(road);
    }
    ActiveEffect = DrawEffect::Road;
}

// RoadShaderPixelShader::reset / RoadShader2Stage::reset: the stages back on their own uv set
// without a texture matrix (all four, or the two in use), the cached states invalidated or
// the shader set again with the next draw.
void Renderer::End_Road()
{
    if (RoadWithBothLayers)
    {
        for (unsigned stage = 0; stage < 4; ++stage)
        {
            Set_Stage_Passthrough(stage, stage);
        }
        Invalidate_Cached_Render_States();
    }
    else
    {
        ShaderClass::Invalidate();
        Set_Stage_Passthrough(0, 0);
        Set_Stage_Passthrough(1, 1);
    }
    ActiveEffect = DrawEffect::Material;
}

// W3DScorch set W3D's alpha shader and the scorch texture, whose Apply set up stage 0 after
// the shader: clamped, the terrain's filter, uv set 0 without a texture matrix, blended. The
// game reset nothing afterwards: the scorch marks' stage operations (the effect's shader) stay
// until the shader's are set again (Apply_Shader with changed bits, Reset_Terrain_Stages).
void Renderer::Begin_Scorches(const RenderScorchDesc & scorches)
{
    Renderer::Set_Shader(ShaderClass::_PresetAlphaShader);
    Renderer::Set_Texture(0, scorches.texture);
    Renderer::Apply_Render_State_Changes();

    Set_Terrain_Texture_Filter(0, scorches.filter);
    // TheSuperHackers @feature Judgement 18/12/2026 With the anisotropic texture filter (the option)
    // the scorch marks too, as the ground's tiles (Begin_Terrain): seen at the camera's slant they
    // otherwise fall to a smaller mip level and blur, however fine the texture (Grafik B8).
    if (scorches.filter != RenderTerrainFilter_Point
        && WW3D::Get_Texture_Filter() == TextureFilterClass::TEXTURE_FILTER_ANISOTROPIC)
    {
        DrawDevice.stages[0].minFilter = TexFilter::Anisotropic;
        DrawDevice.stages[0].magFilter = TexFilter::Anisotropic;
        DrawDevice.stages[0].mipFilter = TexFilter::Linear;
    }
    Set_Stage_Passthrough(0, 0);
    Set_Stage_Clamp(0, true);
    Set_Road_Blending();
    ActiveEffect = DrawEffect::Scorches;
}

// CloudMapTerrainTextureClass::restore: stages 0 and 1 repeat and read uv set 0 without a
// texture matrix, blending off with the factors of alpha blending; with all_stages also every
// stage without a texture and on its own uv set. It set the stage operations too, which ends
// the scorch marks. Those operations are not kept: the game invalidates the shader after each
// call (ShaderClass::Invalidate), so they are set again from the bits before the next draw.
void Renderer::Reset_Terrain_Stages(bool all_stages)
{
    if (ActiveEffect == DrawEffect::Scorches)
    {
        ActiveEffect = DrawEffect::Material;
    }
    for (unsigned stage = 0; stage < 2; ++stage)
    {
        Set_Stage_Clamp(stage, false);
        Set_Stage_Passthrough(stage, 0);
    }
    DrawDevice.blendEnable = false;
    DrawDevice.srcBlend = rhi::BlendFactor::SrcAlpha;
    DrawDevice.dstBlend = rhi::BlendFactor::InvSrcAlpha;

    if (all_stages)
    {
        for (unsigned stage = 0; stage < 8; ++stage)
        {
            Set_Stage_UV_Set(stage, stage);
            Bind_Stage_Texture(stage, nullptr);
        }
    }
}

//-----------------------------------------------------------------------------
// Screen filters (Backend/DX8Effects.cpp): what the filters of W3DShaderManager did in
// postRender (set, the quad, reset), and the alpha fill of startRenderToTexture. The quads
// are drawn from memory as Direct3D 8 drew them (DrawPrimitiveUP, the shader applied last).
//-----------------------------------------------------------------------------

namespace
{

// The quad as the game built it: pretransformed, half a pixel up and left so that the pixel
// centres take the texels, a triangle strip from the bottom right corner.
struct ScreenQuadVertex
{
    float x, y, z, rhw;
    uint32_t colour;
    float u, v;
};
static_assert(sizeof(ScreenQuadVertex) == 28, "XYZRHW | DIFFUSE | TEX1");

struct ScreenQuadVertex2
{
    float x, y, z, rhw;
    uint32_t colour;
    float u, v;
    float u1, v1;
};
static_assert(sizeof(ScreenQuadVertex2) == 36, "XYZRHW | DIFFUSE | TEX2");

template <class Vertex>
void Set_Screen_Positions(Vertex v[4], const RenderScreenQuad & quad)
{
    const int x = quad.x;
    const int y = quad.y;
    const int width = quad.width;
    const int height = quad.height;
    v[0].x = x + width - 0.5f;  v[0].y = y + height - 0.5f; // bottom right
    v[1].x = x + width - 0.5f;  v[1].y = y - 0.5f;          // top right
    v[2].x = x - 0.5f;          v[2].y = y + height - 0.5f; // bottom left
    v[3].x = x - 0.5f;          v[3].y = y - 0.5f;          // top left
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
    ScreenQuadVertex v[4];
    Set_Screen_Positions(v, quad);
    Set_Screen_UV(v, uv);
    Renderer::Draw_User_Primitives(RenderPrimitive_TriangleStrip, 2,
        RenderVertex_XYZRHW | RenderVertex_Diffuse | RenderVertex_UV1, v, sizeof(ScreenQuadVertex));
}

// The start of each filter's set: the prelit material, the shader, no textures, applied;
// then depth off.
void Set_Screen_Filter_States(const ShaderClass & shader, bool clear_stage_1)
{
    Set_Prelit_Material();
    Renderer::Set_Shader(shader);
    Renderer::Set_Texture(0, nullptr);
    if (clear_stage_1)
    {
        Renderer::Set_Texture(1, nullptr);
    }
    Renderer::Apply_Render_State_Changes();
}

void Set_Screen_Filter_Depth()
{
    DrawDevice.depthFunc = rhi::CompareFunc::Always;
    DrawDevice.depthWrite = false;
}

} // namespace

// ScreenBWFilter: monochrome.nvp as Shaders/Monochrome.hlsl, its constants c0 - c2.
void Renderer::Draw_Monochrome(const RenderMonochromeDesc & filter)
{
    if (!Device)
    {
        return;
    }
    Set_Screen_Filter_States(ShaderClass::_PresetOpaqueShader, false);
    Set_Screen_Filter_Depth();
    Renderer::Apply_Render_State_Changes();

    render::MonochromeConstants constants;
    const float weights[4] = { 0.3f, 0.59f, 0.11f, 1.0f };
    const float tint[4] = { filter.tint[0], filter.tint[1], filter.tint[2], 1.0f };
    const float fade[4] = { filter.fade, filter.fade, filter.fade, 1.0f };
    std::memcpy(constants.weights, weights, sizeof(weights));
    std::memcpy(constants.tint, tint, sizeof(tint));
    std::memcpy(constants.fade, fade, sizeof(fade));
    static_assert(sizeof(render::MonochromeConstants) <= sizeof(render::ProjectedLayerConstants), "EffectConstants holds them");
    rhi::CommandContext & context = Device->context();
    std::memcpy(context.map(EffectConstants.get(), rhi::MapMode::WriteDiscard), &constants, sizeof(constants));
    context.unmap(EffectConstants.get());
    ActiveEffect = DrawEffect::Monochrome;

    Renderer::Bind_Texture(0, filter.copy);
    Draw_Screen_Quad(filter.quad, filter.quad.uv);

    Renderer::Bind_Texture(0, nullptr);
    ActiveEffect = DrawEffect::Material; // Set_Pixel_Shader(0)
    Renderer::Invalidate_Cached_Render_States();
}

// ScreenCrossFadeFilter: the alpha preset (copy times vertex colour), times the mask on
// stage 1 (MODULATE TEXTURE, CURRENT for colour and alpha: the detail functions SCALE).
void Renderer::Draw_Cross_Fade(const RenderCrossFadeDesc & filter)
{
    Set_Screen_Filter_States(ShaderClass::_PresetAlphaShader, true);

    Set_Stage_Clamp(0, true);
    if (filter.mask != nullptr)
    {
        DrawDevice.detailColorFunc = ShaderClass::DETAILCOLOR_SCALE;
        DrawDevice.detailAlphaFunc = ShaderClass::DETAILALPHA_SCALE;
        Set_Stage_UV_Set(1, 1);
        Set_Stage_Clamp(1, true);
        DrawDevice.stages[1].mipFilter = TexFilter::None;
    }
    Set_Screen_Filter_Depth();

    Renderer::Bind_Texture(0, filter.copy);
    if (filter.mask != nullptr)
    {
        Renderer::Bind_Texture(1, filter.mask);
    }

    ScreenQuadVertex2 v[4];
    Set_Screen_Positions(v, filter.quad);
    Set_Screen_UV(v, filter.quad.uv);
    v[0].u1 = filter.mask_uv[2];  v[0].v1 = filter.mask_uv[3];
    v[1].u1 = filter.mask_uv[2];  v[1].v1 = filter.mask_uv[1];
    v[2].u1 = filter.mask_uv[0];  v[2].v1 = filter.mask_uv[3];
    v[3].u1 = filter.mask_uv[0];  v[3].v1 = filter.mask_uv[1];
    Renderer::Draw_User_Primitives(RenderPrimitive_TriangleStrip, 2,
        RenderVertex_XYZRHW | RenderVertex_Diffuse | RenderVertex_UV2, v, sizeof(ScreenQuadVertex2));

    DrawDevice.detailColorFunc = ShaderClass::DETAILCOLOR_DISABLE;
    DrawDevice.detailAlphaFunc = ShaderClass::DETAILALPHA_DISABLE;
    Renderer::Bind_Texture(0, nullptr);
    Renderer::Invalidate_Cached_Render_States();
}

// ScreenMotionBlurFilter: the copy unblended, then the layers blended over it. Stage 0's
// alpha is the vertex alpha (ALPHAOP SELECTARG1 CURRENT) for the copy and the layers: the
// applies in between change no stage (Shaders/Smudge.hlsl with SCREEN).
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
    DrawDevice.srcBlend = rhi::BlendFactor::SrcAlpha;
    DrawDevice.dstBlend = filter.additive ? rhi::BlendFactor::One : rhi::BlendFactor::InvSrcAlpha;
    DrawDevice.blendEnable = false;
    Renderer::Apply_Render_State_Changes();

    ActiveEffect = DrawEffect::VertexAlpha;
    Draw_Screen_Quad(filter.quad, filter.quad.uv);
    DrawDevice.blendEnable = true;
    Renderer::Apply_Render_State_Changes();

    RenderScreenQuad layer = filter.quad;
    layer.colour = filter.layer_colour;
    for (unsigned i = 0; i < filter.layer_count; ++i)
    {
        Draw_Screen_Quad(layer, filter.layer_uv[i]);
    }

    Renderer::Bind_Texture(0, nullptr);
    Renderer::Invalidate_Cached_Render_States();
}

// W3DShaderManager::startRenderToTexture with soft water edges (only under the motion blur and
// cross fade filters): the view's alpha filled with the quad's, colour kept, as on the device
// (Backend/DX8Effects.cpp, Draw_Screen_Quad: corners half a pixel up and left).
void Renderer::Fill_Screen_Alpha(const RenderScreenQuad & quad)
{
    DrawDevice.colorWrite = rhi::ColorWrite::A;
    ShaderClass shader = ShaderClass::_PresetOpaqueSolidShader;
    shader.Set_Depth_Compare(ShaderClass::PASS_ALWAYS);
    shader.Set_Depth_Mask(ShaderClass::DEPTH_WRITE_DISABLE);
    Renderer::Set_Shader(shader);
    Set_Prelit_Material();

    Draw_Screen_Quad(quad, quad.uv);
    DrawDevice.colorWrite = rhi::ColorWrite(unsigned(rhi::ColorWrite::R) | unsigned(rhi::ColorWrite::G) | unsigned(rhi::ColorWrite::B));
}

// BaseHeightMapRenderObjClass::renderShoreLines/renderShoreLinesSorted: only the alpha of
// the shore tiles is written (the soft edge of the water reads it), stage 0 on uv set 0.
void Renderer::Begin_Water_Edge_Alpha()
{
    DrawDevice.colorWrite = rhi::ColorWrite::A;
    Set_Stage_UV_Set(0, 0);
}

void Renderer::End_Water_Edge_Alpha()
{
    Write_Colour_Without_Alpha();
}

// Before the terrain passes (back buffer with alpha): colour is written, alpha not.
void Renderer::Write_Colour_Without_Alpha()
{
    DrawDevice.colorWrite = rhi::ColorWrite(unsigned(rhi::ColorWrite::R) | unsigned(rhi::ColorWrite::G) | unsigned(rhi::ColorWrite::B));
}

// W3DStatusCircle::Render: the script fade, the blending set as the game did around the
// draws of its quad (Backend/DX8Effects.cpp). What it sets stays set, as on the device:
// SRCBLEND and DESTBLEND of saturate and multiply until the next Apply_Shader that writes them.
void Renderer::Draw_Screen_Fade(RenderScreenFade fade, unsigned int start_index,
    unsigned int polygon_count, unsigned int min_vertex_index, unsigned int vertex_count)
{
    switch (fade)
    {
    default:
    case RenderScreenFade_Add:
        Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
        break;
    case RenderScreenFade_Subtract:
        DrawDevice.blendOp = rhi::BlendOp::ReverseSubtract;
        Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
        DrawDevice.blendOp = rhi::BlendOp::Add;
        break;
    case RenderScreenFade_Saturate:
        DrawDevice.srcBlend = rhi::BlendFactor::DestColor;
        DrawDevice.dstBlend = rhi::BlendFactor::SrcColor;
        Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
        Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
        break;
    case RenderScreenFade_Multiply:
        DrawDevice.srcBlend = rhi::BlendFactor::Zero;
        DrawDevice.dstBlend = rhi::BlendFactor::SrcColor;
        Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
        break;
    }
}

// W3DSnowManager::render: the point sprite states as the game set them, ended by turning
// sprites and scaling off again (size, limits and factors stay).
void Renderer::Begin_Point_Sprites(const RenderPointSpriteDesc & sprites)
{
    DrawDevice.pointSprites = true;
    DrawDevice.pointScale = true;
    DrawDevice.pointSize = sprites.size;
    DrawDevice.pointSizeMin = sprites.min_size;
    DrawDevice.pointSizeMax = sprites.max_size;
    DrawDevice.pointScaleABC[0] = 0.0f;
    DrawDevice.pointScaleABC[1] = 0.0f;
    DrawDevice.pointScaleABC[2] = 1.0f;
}

void Renderer::End_Point_Sprites()
{
    DrawDevice.pointSprites = false;
    DrawDevice.pointScale = false;
}

// Render2DClass::Render with Enable_Grayscale: the opaque preset applied, then the stage
// operations of Shaders/Grayscale.hlsl over it (every card of the minimum requirement has
// DOTPRODUCT3), the draw, and the shader invalidated so the next draw sets both stages again.
void Renderer::Draw_Grayscale_2D(unsigned int start_index, unsigned int polygon_count,
    unsigned int min_vertex_index, unsigned int vertex_count)
{
    Renderer::Set_Shader(ShaderClass::_PresetOpaqueShader);
    Renderer::Apply_Render_State_Changes(); // force update of all regular W3D states.
    DrawDevice.textureFactor = 0x80A5CA8E; // Shaders/Grayscale.hlsl holds it as a constant
    ActiveEffect = DrawEffect::Grayscale;
    Renderer::Draw_Triangles(start_index, polygon_count, min_vertex_index, vertex_count);
    ShaderClass::Invalidate(); // force both stages to be reset.
}

// W3DSmudgeManager::render: the states in the game's order. The stage states set before
// Apply_Render_State_Changes are overwritten there by the copy's own filter and address
// settings whenever the copy is newly set on stage 0 (see rendereffect.h). Then the alpha of
// stage 0 is the vertex alpha alone (Shaders/Smudge.hlsl), until End_Smudges.
void Renderer::Begin_Smudges(TextureClass * copy)
{
    Renderer::Set_Shader(ShaderClass::_PresetAlphaShader);

    Renderer::Set_Texture(0, copy);
    Set_Stage_Clamp(0, true);
    Set_Stage_Filter(0, TexFilter::Linear, TexFilter::Linear);
    DrawDevice.stages[0].mipFilter = TexFilter::None;
    VertexMaterialClass * vmat = VertexMaterialClass::Get_Preset(VertexMaterialClass::PRELIT_DIFFUSE);
    Renderer::Set_Material(vmat);
    REF_PTR_RELEASE(vmat);
    Renderer::Apply_Render_State_Changes();

    ActiveEffect = DrawEffect::VertexAlpha;
}

void Renderer::End_Smudges()
{
    // COLOROP and ALPHAOP of stage 0 back to MODULATE: the alpha preset's own.
    if (ActiveEffect == DrawEffect::VertexAlpha)
    {
        ActiveEffect = DrawEffect::Material;
    }
}

// W3DShieldFx, W3DRailFx, W3DDomeFx, W3DGroundFx: premultiplied, no texture, both sides.
void Renderer::Begin_Energy(EnergyEffect effect)
{
    ShaderClass shader = ShaderClass::_PresetAlphaShader;
    shader.Set_Src_Blend_Func(ShaderClass::SRCBLEND_ONE);
    shader.Set_Dst_Blend_Func(ShaderClass::DSTBLEND_ONE_MINUS_SRC_ALPHA);
    shader.Set_Alpha_Test(ShaderClass::ALPHATEST_DISABLE);
    shader.Set_Cull_Mode(ShaderClass::CULL_MODE_DISABLE);
    shader.Set_Texturing(ShaderClass::TEXTURING_DISABLE);
    Renderer::Set_Shader(shader);
    Renderer::Set_Texture(0, nullptr);
    VertexMaterialClass * vmat = VertexMaterialClass::Get_Preset(VertexMaterialClass::PRELIT_DIFFUSE);
    Renderer::Set_Material(vmat);
    REF_PTR_RELEASE(vmat);
    Renderer::Apply_Render_State_Changes();

    static_assert(static_cast<int>(EnergyEffect::Count) == render::W3DEffectShaders::ENERGY_EFFECTS, "a shader for each effect");
    ActiveEffect = DrawEffect::Energy;
    ActiveEnergy = static_cast<unsigned>(effect);
}

void Renderer::End_Energy()
{
    if (ActiveEffect == DrawEffect::Energy)
    {
        ActiveEffect = DrawEffect::Material;
    }
}

// W3DTerrainParticles::updateSettings / restoreSettings: the states in the game's order.
// Applied first, so the texture's own address settings (set when it is newly set on
// stage 0) do not overwrite the border.
void Renderer::Begin_Terrain_Particles()
{
    Renderer::Apply_Render_State_Changes();
    DrawDevice.stages[0].addressU = rhi::AddressMode::Border;
    DrawDevice.stages[0].addressV = rhi::AddressMode::Border;
    DrawDevice.stages[0].borderColor = 0x00000000;
}

void Renderer::End_Terrain_Particles(TextureClass * texture)
{
    Renderer::Apply_Texture_Filter(0, texture->Get_Filter());
}

//-----------------------------------------------------------------------------
// Trees (Shaders/Trees.hlsl): Trees.vso as HLSL, the colour from the material's pixel shader
// with the shader and textures the caller set and the shroud on stage 1, as Backend/
// DX8Effects.cpp sets up the device. The tree shader is the effect's vertex shader; there is
// no handle behind it. Without it the game drew the trees with the fixed pipeline, but the
// game always has it here: W3DShaderManager::getChipset gives every card with a Direct3D 11
// device a pixel shader class (GeForce 4 for NVIDIA, the measured pixel shader 1.4 and 8
// stages for the others), so W3DTreeBuffer always makes it.
//-----------------------------------------------------------------------------

static const RenderVertexShader TreeShaderHandle = 1;

RenderVertexShader Renderer::Create_Tree_Shader()
{
    return TreeShaderHandle;
}

// W3DTreeBuffer::drawTrees: stages 0 and 1 on uv sets 0 and 1, the shroud layer, then the
// constants of Trees.vso as the original set them.
void Renderer::Begin_Trees(RenderVertexShader tree_shader, const RenderTreeDesc & trees)
{
    Set_Stage_UV_Set(0, 0);
    Set_Stage_UV_Set(1, 1);
    Apply_Render_State_Changes();
    if (trees.has_shroud)
    {
        Set_Shroud_Colour_Layer(1, trees.shroud);
    }
    Apply_Render_State_Changes();

    if (tree_shader != TreeShaderHandle)
    {
        Report_Missing("trees without the tree shader");
        return;
    }
    if (ActiveEffect != DrawEffect::Material)
    {
        // The scorch marks' stage 0 would still be on the device (no shader bits changed).
        Report_Missing("trees after an effect that is still set");
        return;
    }

    // c4 - c7: the world-view-projection matrix, one row per register, the products grouped
    // as the original did them with D3DX (view * projection first), so the bits are the same.
    Matrix4x4 matWorld, matView, matProj;
    Get_Transform(RenderTransform_World, matWorld);
    Get_Transform(RenderTransform_View, matView);
    Get_Transform(RenderTransform_Projection, matProj);
    const Matrix4x4 viewProj = matProj * matView;
    const Matrix4x4 mat = viewProj * matWorld;
    static_assert(sizeof(TreeEffect.transform) == sizeof(Matrix4x4), "four rows");
    std::memcpy(TreeEffect.transform, &mat, sizeof(TreeEffect.transform));

    // c8: no sway, c9 ..: the sway types.
    static_assert(render::TreeSwayTypes == RenderTrees_MaxSwayTypes, "sway types of the renderer");
    for (float & value : TreeEffect.sway[0])
    {
        value = 0.0f;
    }
    for (int i = 0; i < RenderTrees_MaxSwayTypes; ++i)
    {
        TreeEffect.sway[i + 1][0] = trees.sway[i][0];
        TreeEffect.sway[i + 1][1] = trees.sway[i][1];
        TreeEffect.sway[i + 1][2] = trees.sway[i][2];
        TreeEffect.sway[i + 1][3] = 0.0f;
    }

    // c32, c33: offset and scale of the shroud coordinates.
    if (trees.has_shroud)
    {
        const float offset[4] = { trees.shroud_offset[0], trees.shroud_offset[1], 0.0f, 0.0f };
        const float scale[4] = { trees.shroud_scale[0], trees.shroud_scale[1], 1.0f, 1.0f };
        std::memcpy(TreeEffect.shroudOffset, offset, sizeof(offset));
        std::memcpy(TreeEffect.shroudScale, scale, sizeof(scale));
    }
    else
    {
        std::memset(TreeEffect.shroudOffset, 0, sizeof(TreeEffect.shroudOffset));
        std::memset(TreeEffect.shroudScale, 0, sizeof(TreeEffect.shroudScale));
    }
    ActiveEffect = DrawEffect::Trees;
}

// After the applied buffers the stages read uv sets 0 and 1, stage 1 without a texture matrix.
void Renderer::Draw_Trees(RenderVertexShader tree_shader, unsigned int polygon_count, unsigned int vertex_count)
{
    (void)tree_shader;
    Apply_Render_State_Changes();
    if (ActiveEffect != DrawEffect::Trees)
    {
        return; // reported by Begin_Trees
    }
    Set_Stage_UV_Set(0, 0);
    Set_Stage_Passthrough(1, 1);
    Draw_Triangles(0, polygon_count, 0, vertex_count);
}

// Back to the material shader, the cached states invalidated (the trees changed W3D states).
void Renderer::End_Trees()
{
    if (ActiveEffect == DrawEffect::Trees)
    {
        ActiveEffect = DrawEffect::Material;
    }
    Invalidate_Cached_Render_States();
}

//-----------------------------------------------------------------------------
// Scene passes (W3DScene: the alpha mask of the projected wireframe, the wireframe view) and
// the wireframe pass of the terrain, as Backend/DX8Effects.cpp sets them.
//-----------------------------------------------------------------------------

// The alpha only pass also sets the depth bias to 0 on the device, past DX8Wrapper.
void Renderer::Begin_Scene_Pass(const RenderScenePassDesc & pass)
{
    if (pass.alpha_only)
    {
        DrawDevice.colorWrite = rhi::ColorWrite::A;
        DepthBias = 0;
    }
    if (pass.wireframe)
    {
        FillMode = RenderFill_Wireframe;
    }
}

void Renderer::End_Scene_Pass(const RenderScenePassDesc & pass)
{
    if (pass.alpha_only)
    {
        DrawDevice.colorWrite = rhi::ColorWrite(unsigned(rhi::ColorWrite::R) | unsigned(rhi::ColorWrite::G) | unsigned(rhi::ColorWrite::B));
    }
    if (pass.wireframe)
    {
        FillMode = RenderFill_Solid;
    }
}

// HeightMapRenderObjClass::Render, wireframe pass: textures off, coloring on. Coloring has
// stage 0 select the texture factor already (Apply_Shader); the game set COLORARG2 TFACTOR
// once more, which changes nothing then. Without coloring (the game never drew so) it would
// combine the factor with the gradient's operation.
void Renderer::Begin_Wireframe_Terrain()
{
    if (!DrawDevice.coloring)
    {
        Report_Missing("wireframe terrain without coloring");
    }
    DrawDevice.textureFactor = 0xff808080;
}

void Renderer::End_Wireframe_Terrain()
{
    DrawDevice.textureFactor = 0xff008000;
}

//-----------------------------------------------------------------------------
// Stencil (Weg Schritt 6g6): units behind buildings, volume and texture shadows. As in
// Backend/DX8Effects.cpp, the effects set the device states (DrawDevice) that the Direct3D 8
// renderer set there; what they set stays set, as it did on the device. The rectangles over
// the view are drawn as Direct3D 8 drew them from memory (Draw_Screen_Rectangle).
//-----------------------------------------------------------------------------

// Direct3D 8 counts compare functions and stencil operations from 1, in the order of
// RenderCompare and RenderStencilOp; rhi::CompareFunc and rhi::StencilOp count in the same order from 0.
static rhi::CompareFunc To_RHI_Compare(RenderCompare compare)
{
    return static_cast<rhi::CompareFunc>(compare);
}

static rhi::StencilOp To_RHI_Stencil_Op(RenderStencilOp op)
{
    return static_cast<rhi::StencilOp>(op);
}

// The stencil holds 8 bits: the device used the low 8 bits of the reference and masks.
static uint8_t Stencil_Bits(unsigned value)
{
    return uint8_t(value & 0xff);
}

// The game's rectangle over the view (Draw_Occluded_Colour, Draw_Shadow_Fill): a triangle
// strip of four XYZRHW | DIFFUSE vertices from memory, top corners at 0, not at ypos.
struct ScreenVertex
{
    float x, y, z, rhw;
    uint32_t colour;
};
static_assert(sizeof(ScreenVertex) == 20, "XYZRHW | DIFFUSE");

static void Draw_Screen_Rectangle(uint32_t applied_bits, int xpos, int ypos, int width, int height, uint32_t colour)
{
    if (!TriangleDrawEnabled)
    {
        return;
    }
    const ScreenVertex v[4] =
    {
        { float(xpos + width), float(ypos + height), 0.0f, 1.0f, colour },
        { float(xpos + width), 0.0f, 0.0f, 1.0f, colour },
        { float(xpos), float(ypos + height), 0.0f, 1.0f, colour },
        { float(xpos), 0.0f, 0.0f, 1.0f, colour },
    };
    Draw_From_Memory(applied_bits, rhi::Topology::TriangleStrip, 4, RenderVertex_XYZRHW | RenderVertex_Diffuse, v, sizeof(ScreenVertex));
}

void Renderer::Set_Stencil(const RenderStencilDesc & stencil)
{
    DrawDevice.stencilEnable = true;
    DrawDevice.stencilFunc = To_RHI_Compare(stencil.compare);
    DrawDevice.stencilRef = Stencil_Bits(stencil.ref);
    DrawDevice.stencilReadMask = Stencil_Bits(stencil.read_mask);
    DrawDevice.stencilWriteMask = Stencil_Bits(stencil.write_mask);
    DrawDevice.stencilFail = To_RHI_Stencil_Op(stencil.fail);
    DrawDevice.stencilDepthFail = To_RHI_Stencil_Op(stencil.depth_fail);
    DrawDevice.stencilPass = To_RHI_Stencil_Op(stencil.pass);
}

void Renderer::Disable_Stencil()
{
    DrawDevice.stencilEnable = false;
}

// renderStenciledPlayerColor in W3DScene.cpp, as the game drew it. The caller applied
// PlayerColorShader (no texturing, no fog, depth ALWAYS without writing): the colour is the
// vertex colour.
void Renderer::Draw_Occluded_Colour(const RenderOccludedColourDesc & fill)
{
    if (!Device)
    {
        return; // need device to render anything.
    }
    // ZENABLE TRUE: the depth test is always on in this renderer.
    DrawDevice.stencilEnable = true;
    rhi::ColorWrite old_colour_write = DrawDevice.colorWrite;
    if (fill.clear)
    {
        // Clears the stencil to a known value wherever a player index is stored: where the
        // stencil test passes (an occluded player colour) the depth test NEVER fails and the
        // stencil gets the MSB (REPLACE with 0x80), where it fails the stencil is cleared
        // (ZERO). Nothing reaches the frame buffer.
        DrawDevice.stencilRef = Stencil_Bits(0x80808080);
        DrawDevice.stencilReadMask = Stencil_Bits(fill.clear_read_mask);
        DrawDevice.stencilWriteMask = 0xff;
        DrawDevice.stencilFunc = rhi::CompareFunc::Less;
        DrawDevice.stencilDepthFail = rhi::StencilOp::Replace;
        DrawDevice.stencilPass = rhi::StencilOp::Replace;
        DrawDevice.stencilFail = rhi::StencilOp::Zero;
        DrawDevice.depthFunc = rhi::CompareFunc::Never;
        DrawDevice.colorWrite = rhi::ColorWrite::None;
    }
    else
    {
        DrawDevice.stencilRef = Stencil_Bits(fill.stencil_ref);
        DrawDevice.stencilReadMask = 0xff;
        DrawDevice.stencilWriteMask = 0xff;
        DrawDevice.stencilFunc = rhi::CompareFunc::Equal;
        DrawDevice.stencilDepthFail = rhi::StencilOp::Keep;
        DrawDevice.stencilPass = rhi::StencilOp::Keep;
        DrawDevice.stencilFail = rhi::StencilOp::Keep;
        // The occluded pixels blended with the colour's alpha.
        DrawDevice.blendEnable = true;
        DrawDevice.srcBlend = rhi::BlendFactor::SrcAlpha;
        DrawDevice.dstBlend = rhi::BlendFactor::InvSrcAlpha;
    }

    Draw_Screen_Rectangle(ShaderClass::CurrentShader, fill.view_x, fill.view_y, fill.view_width, fill.view_height, fill.colour);

    DrawDevice.stencilEnable = false;
    DrawDevice.blendEnable = false;
    DrawDevice.srcBlend = rhi::BlendFactor::One;
    DrawDevice.dstBlend = rhi::BlendFactor::Zero;
    DrawDevice.depthFunc = rhi::CompareFunc::Always;
    if (fill.clear)
    {
        DrawDevice.colorWrite = old_colour_write;
    }
}

// W3DVolumetricShadowManager::renderShadows, as the game drew the volumes.
static rhi::ColorWrite ShadowVolumeOldColourWrite = rhi::ColorWrite::All;
static bool ShadowVolumesActive = false;

void Renderer::Begin_Shadow_Volumes(const RenderShadowVolumeDesc & volumes)
{
    WWASSERT(!ShadowVolumesActive);
    ShadowVolumesActive = true;

    // Depth test without writing, no alpha test, no fog.
    DrawDevice.depthFunc = rhi::CompareFunc::LessEqual;
    DrawDevice.depthWrite = false;
    DrawDevice.alphaTest = false;
    DrawDevice.fogOn = false;

    // The stages: lighting off, stage 0 the diffuse colour (SELECTARG2 DIFFUSE, alpha
    // disabled), stage 1 off, the coordinate sets 0 and 1, no textures. SHADEMODE FLAT gives
    // nothing to change here: no colour is written, and the rectangle after it has one colour.
    DrawDevice.material.lighting = false;
    DrawDevice.detailColorFunc = ShaderClass::DETAILCOLOR_DISABLE;
    DrawDevice.detailAlphaFunc = ShaderClass::DETAILALPHA_DISABLE;
    Set_Stage_UV_Set(0, 0);
    Set_Stage_UV_Set(1, 1);
    Bind_Stage_Texture(0, nullptr);
    Bind_Stage_Texture(1, nullptr);

    // No colour writes; the front faces count up with wrapping (INCR, not INCRSAT), as the
    // game had it.
    ShadowVolumeOldColourWrite = DrawDevice.colorWrite;
    DrawDevice.colorWrite = rhi::ColorWrite::None;
    DrawDevice.stencilEnable = true;
    DrawDevice.stencilFunc = To_RHI_Compare(volumes.compare);
    DrawDevice.stencilRef = Stencil_Bits(volumes.ref);
    DrawDevice.stencilReadMask = Stencil_Bits(volumes.read_mask);
    DrawDevice.stencilWriteMask = 0xff;
    DrawDevice.stencilDepthFail = rhi::StencilOp::Keep;
    DrawDevice.stencilFail = rhi::StencilOp::Keep;
    DrawDevice.stencilPass = rhi::StencilOp::IncrementWrap;

    DrawDevice.cull = rhi::CullMode::Back; // CULLMODE CW
}

void Renderer::Set_Shadow_Volume_Back_Faces()
{
    WWASSERT(ShadowVolumesActive);
    // The back faces count down (DECRSAT): culling CCW draws them.
    DrawDevice.stencilPass = rhi::StencilOp::DecrementSaturate;
    DrawDevice.cull = rhi::CullMode::Front;
}

void Renderer::End_Shadow_Volumes()
{
    WWASSERT(ShadowVolumesActive);
    ShadowVolumesActive = false;
    DrawDevice.cull = rhi::CullMode::Back;
    DrawDevice.colorWrite = ShadowVolumeOldColourWrite;
}

// W3DVolumetricShadowManager::renderStencilShadows, as the game drew it. The colour is the
// vertex colour: after the volumes stage 0 selects the diffuse colour, and without volumes
// the caller applied the opaque preset with no texture on stage 0 (a stage without its
// texture is off, Wissen/D3D8-Verhalten.md); fog is off in both.
void Renderer::Draw_Shadow_Fill(const RenderShadowFillDesc & fill)
{
    if (!Device)
    {
        return; // need device to render anything.
    }
    // Multiply the shadow colour into the frame buffer.
    DrawDevice.blendEnable = true;
    DrawDevice.srcBlend = rhi::BlendFactor::DestColor;
    DrawDevice.dstBlend = rhi::BlendFactor::Zero;
    DrawDevice.depthFunc = rhi::CompareFunc::Always;
    // Only where the stencil count, read with count_read_mask, is 1 or more. The write mask
    // and the fail operations stay as they were.
    DrawDevice.stencilEnable = true;
    DrawDevice.stencilFunc = rhi::CompareFunc::LessEqual;
    DrawDevice.stencilPass = rhi::StencilOp::Keep;
    DrawDevice.stencilReadMask = Stencil_Bits(fill.count_read_mask);
    DrawDevice.stencilRef = 1;

    Draw_Screen_Rectangle(ShaderClass::CurrentShader, fill.view_x, fill.view_y, fill.view_width, fill.view_height, fill.colour);

    // SRCBLEND and DESTBLEND stay as set: Direct3D 8 turned only the blending off.
    DrawDevice.blendEnable = false;
    DrawDevice.stencilEnable = false;
}

//-----------------------------------------------------------------------------
// Shadow maps (Grafik C2, rendereffect.h, Render/ShadowMap.h)
//-----------------------------------------------------------------------------

// Each map: ShadowMapSize texels square. Its side in world units is the receivers' box seen from
// its sun, rounded up to ShadowMapStep, so that it does not change with every small camera move,
// and its centre moves in whole texels (the shadow edges do not crawl when the view scrolls).
static const uint32_t ShadowMapSize = 2048;
static const double ShadowMapStep = 64.0;
static const double ShadowMapMaxSide = 4096.0;
// The soft edge: the filter radius in texels; the bias against self-shadowing: along the
// surface normal in texels, and in depth in world units.
static const double ShadowFilterTexels = 2.5;
static const double ShadowNormalTexels = 1.5;
static const double ShadowDepthBias = 0.35;

static std::unique_ptr<render::ShadowMap> ShadowMaps;
static bool ShadowMapFailed = false;
static bool ShadowMapActive = false;
// Ambient occlusion (Grafik C3, Render/AmbientOcclusion.h): OcclusionPending from
// Begin_Post_Effects until the first scene of the frame drew it.
static std::unique_ptr<render::AmbientOcclusion> Occlusion;
static bool OcclusionFailed = false;
struct ShadowCasterBuffers
{
    std::unique_ptr<rhi::Buffer> vertices;
    std::unique_ptr<rhi::Buffer> indices;
    uint32_t index_count = 0;
};
static std::unordered_map<const void *, ShadowCasterBuffers> ShadowCasters;
// One map of this frame: world to the map's clip space (x, y -1..1, z 0 at the sun .. 1), the
// light axes (x, y across, z towards the sun), the square's centre and half side, the depth range.
struct ShadowLayer
{
    double world_to_clip[4][4];
    double axis[3][3];
    double center[2];
    double half_side;
    double near_z;
    double far_z;
    double texel;
    bool drawn; // the map was made and cleared this frame
};
static ShadowLayer ShadowLayers[render::MaxShadowLayers];
static int ShadowLayerCount = 0;
static int ShadowLayerNow = -1; // the layer Draw_Shadow_Caster draws into

static_assert(RenderShadowMapLayers == render::MaxShadowLayers, "the layers of the game and of the renderer");

static void Release_Shadow_Maps()
{
    ShadowMaps.reset();
    Occlusion.reset();
    SurfaceConstants[0].reset();
    SurfaceConstants[1].reset();
    SurfaceConstants[2].reset();
    OcclusionFailed = false;
    ShadowReceiverDepth.reset();
    WaterSurfaceBuffer.reset();
    WaterPictureSampler.reset();
    WaterPictureFrame = ~0ul;
    ShadowCasters.clear();
    ShadowMapFailed = false;
    ShadowMapActive = false;
    ShadowLayerCount = 0;
    ShadowLayerNow = -1;
}

static double Dot3(const double a[3], const double b[3])
{
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}

// out = a * b, 4x4, column vectors.
static void Multiply4(double out[4][4], const double a[4][4], const double b[4][4])
{
    double r[4][4];
    for (int i = 0; i < 4; ++i)
    {
        for (int j = 0; j < 4; ++j)
        {
            r[i][j] = a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j] + a[i][3] * b[3][j];
        }
    }
    std::memcpy(out, r, sizeof(r));
}

// Inverse of a 4x4 matrix (Gauss-Jordan with pivoting). False if it has none.
static bool Invert4(double out[4][4], const double in[4][4])
{
    double a[4][8];
    for (int i = 0; i < 4; ++i)
    {
        for (int j = 0; j < 4; ++j)
        {
            a[i][j] = in[i][j];
            a[i][j + 4] = i == j ? 1.0 : 0.0;
        }
    }
    for (int c = 0; c < 4; ++c)
    {
        int pivot = c;
        for (int r = c + 1; r < 4; ++r)
        {
            if (fabs(a[r][c]) > fabs(a[pivot][c]))
            {
                pivot = r;
            }
        }
        if (fabs(a[pivot][c]) < 1e-300)
        {
            return false;
        }
        if (pivot != c)
        {
            for (int j = 0; j < 8; ++j)
            {
                std::swap(a[c][j], a[pivot][j]);
            }
        }
        const double scale = 1.0 / a[c][c];
        for (int j = 0; j < 8; ++j)
        {
            a[c][j] *= scale;
        }
        for (int r = 0; r < 4; ++r)
        {
            if (r != c && a[r][c] != 0.0)
            {
                const double f = a[r][c];
                for (int j = 0; j < 8; ++j)
                {
                    a[r][j] -= f * a[c][j];
                }
            }
        }
    }
    for (int i = 0; i < 4; ++i)
    {
        for (int j = 0; j < 4; ++j)
        {
            out[i][j] = a[i][j + 4];
        }
    }
    return true;
}

static void To_Double4(double out[4][4], const Matrix4x4 & m)
{
    for (int r = 0; r < 4; ++r)
    {
        for (int c = 0; c < 4; ++c)
        {
            out[r][c] = m[r][c];
        }
    }
}

static void To_Float4(float out[4][4], const double in[4][4])
{
    for (int r = 0; r < 4; ++r)
    {
        for (int c = 0; c < 4; ++c)
        {
            out[r][c] = float(in[r][c]);
        }
    }
}

// The map of one sun over the receivers' box. False if the sun stands in the box's centre.
static bool Make_Shadow_Layer(ShadowLayer & layer, const float sun[3], const RenderShadowMapDesc & map)
{
    // The light's axes: z towards the sun, x and y across.
    const double center[3] = { map.box_center[0], map.box_center[1], map.box_center[2] };
    double z[3] = { sun[0] - center[0], sun[1] - center[1], sun[2] - center[2] };
    const double z_length = sqrt(Dot3(z, z));
    if (z_length <= 0.0)
    {
        return false;
    }
    for (double & v : z)
    {
        v /= z_length;
    }
    const double up[3] = { 0.0, 0.0, 1.0 };
    const double side[3] = { 0.0, 1.0, 0.0 };
    const double * ref = fabs(z[2]) > 0.99 ? side : up;
    double x[3] = { ref[1] * z[2] - ref[2] * z[1], ref[2] * z[0] - ref[0] * z[2], ref[0] * z[1] - ref[1] * z[0] };
    const double x_length = sqrt(Dot3(x, x));
    for (double & v : x)
    {
        v /= x_length;
    }
    const double y[3] = { z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0] };
    // The receivers' box in light space.
    double low[3] = { 1e30, 1e30, 1e30 };
    double high[3] = { -1e30, -1e30, -1e30 };
    for (int corner = 0; corner < 8; ++corner)
    {
        const double p[3] =
        {
            center[0] + ((corner & 1) ? map.box_extent[0] : -map.box_extent[0]),
            center[1] + ((corner & 2) ? map.box_extent[1] : -map.box_extent[1]),
            center[2] + ((corner & 4) ? map.box_extent[2] : -map.box_extent[2]),
        };
        const double l[3] = { Dot3(p, x), Dot3(p, y), Dot3(p, z) };
        for (int i = 0; i < 3; ++i)
        {
            low[i] = std::min(low[i], l[i]);
            high[i] = std::max(high[i], l[i]);
        }
    }
    double side_length = std::max(high[0] - low[0], high[1] - low[1]);
    side_length = std::min(ShadowMapMaxSide, std::max(ShadowMapStep, ceil(side_length / ShadowMapStep) * ShadowMapStep));
    layer.texel = side_length / ShadowMapSize;
    layer.half_side = side_length * 0.5;
    layer.center[0] = floor((low[0] + high[0]) * 0.5 / layer.texel) * layer.texel;
    layer.center[1] = floor((low[1] + high[1]) * 0.5 / layer.texel) * layer.texel;
    layer.far_z = low[2] - 1.0;
    layer.near_z = high[2] + map.caster_reach;
    std::memcpy(layer.axis[0], x, sizeof(x));
    std::memcpy(layer.axis[1], y, sizeof(y));
    std::memcpy(layer.axis[2], z, sizeof(z));
    const double depth_range = layer.near_z - layer.far_z;
    const double h = layer.half_side;
    const double m[4][4] =
    {
        { x[0] / h, x[1] / h, x[2] / h, -layer.center[0] / h },
        { y[0] / h, y[1] / h, y[2] / h, -layer.center[1] / h },
        { -z[0] / depth_range, -z[1] / depth_range, -z[2] / depth_range, layer.near_z / depth_range },
        { 0.0, 0.0, 0.0, 1.0 },
    };
    std::memcpy(layer.world_to_clip, m, sizeof(m));
    layer.drawn = false;
    return true;
}

bool Renderer::Shadow_Maps_Available()
{
    return Device != nullptr && !ShadowMapFailed;
}

bool Renderer::Begin_Shadow_Map(const RenderShadowMapDesc & map)
{
    WWASSERT(!ShadowMapActive);
    if (!Device || ShadowMapFailed || map.layer_count <= 0 || map.layer_count > render::MaxShadowLayers)
    {
        return false;
    }
    if (!ShadowMaps)
    {
        std::string error;
        ShadowMaps = render::ShadowMap::create(*Device, &error);
        if (!ShadowMaps)
        {
            Backend_Log("shadow maps failed: %s", error.c_str());
            ShadowMapFailed = true;
            return false;
        }
    }
    for (int i = 0; i < map.layer_count; ++i)
    {
        if (!Make_Shadow_Layer(ShadowLayers[i], map.sun[i], map))
        {
            return false;
        }
    }
    ShadowLayerCount = map.layer_count;
    ShadowLayerNow = -1;
    ShadowMapActive = true;
    return true;
}

bool Renderer::Begin_Shadow_Map_Layer(int layer)
{
    WWASSERT(ShadowMapActive);
    ShadowLayerNow = -1;
    if (!ShadowMapActive || layer < 0 || layer >= ShadowLayerCount)
    {
        return false;
    }
    if (!ShadowMaps->beginCasters(*Device, ShadowMapSize, layer))
    {
        Backend_Log("shadow map %d (%u) failed: %s", layer, ShadowMapSize, Device->lastError().c_str());
        ShadowMapFailed = true;
        return false;
    }
    ShadowLayers[layer].drawn = true;
    ShadowLayerNow = layer;
    return true;
}

void Renderer::Draw_Shadow_Caster(const RenderShadowCaster & caster)
{
    WWASSERT(ShadowMapActive);
    if (!ShadowMapActive || ShadowLayerNow < 0 || caster.vertex_count <= 0 || caster.index_count <= 0 || caster.vertex_count > 65536)
    {
        return;
    }
    const ShadowLayer & layer = ShadowLayers[ShadowLayerNow];
    // Outside the map's square, or behind all receivers: no shadow in view.
    const double c[3] = { caster.center[0], caster.center[1], caster.center[2] };
    const double r = caster.radius;
    if (fabs(Dot3(c, layer.axis[0]) - layer.center[0]) > layer.half_side + r
        || fabs(Dot3(c, layer.axis[1]) - layer.center[1]) > layer.half_side + r
        || Dot3(c, layer.axis[2]) + r < layer.far_z)
    {
        return;
    }
    auto it = ShadowCasters.find(caster.key);
    if (it == ShadowCasters.end())
    {
        ShadowCasterBuffers buffers;
        buffers.vertices = Device->createBuffer({ uint32_t(caster.vertex_count * 3 * sizeof(float)), rhi::BindFlags::VertexBuffer,
            rhi::ResourceUsage::Immutable, "ShadowCaster" }, caster.positions);
        // Index buffers in whole 4 bytes: the count may be odd.
        std::vector<unsigned short> indices(caster.indices, caster.indices + caster.index_count);
        indices.resize((caster.index_count + 1) & ~1, 0);
        buffers.indices = Device->createBuffer({ uint32_t(indices.size() * sizeof(unsigned short)), rhi::BindFlags::IndexBuffer,
            rhi::ResourceUsage::Immutable, "ShadowCaster" }, indices.data());
        if (!buffers.vertices || !buffers.indices)
        {
            Backend_Log("shadow caster buffers failed: %s", Device->lastError().c_str());
            return;
        }
        buffers.index_count = uint32_t(caster.index_count);
        it = ShadowCasters.emplace(caster.key, std::move(buffers)).first;
    }
    const Matrix3D & t = *caster.transform;
    const double object[4][4] =
    {
        { t[0][0], t[0][1], t[0][2], t[0][3] },
        { t[1][0], t[1][1], t[1][2], t[1][3] },
        { t[2][0], t[2][1], t[2][2], t[2][3] },
        { 0.0, 0.0, 0.0, 1.0 },
    };
    double object_to_clip[4][4];
    Multiply4(object_to_clip, layer.world_to_clip, object);
    float m[4][4];
    To_Float4(m, object_to_clip);
    ShadowMaps->drawCaster(Device->context(), *it->second.vertices, *it->second.indices, it->second.index_count, m);
}

// ShadowReceiverDepth: the depth buffer as it is now, readable. Unbinds textures 7 and 8.
static bool Copy_Receiver_Depth()
{
    const rhi::TextureDesc & depth = DepthBuffer->desc();
    if (!ShadowReceiverDepth || ShadowReceiverDepth->desc().width != depth.width || ShadowReceiverDepth->desc().height != depth.height
        || ShadowReceiverDepth->desc().sampleCount != depth.sampleCount)
    {
        rhi::TextureDesc desc;
        desc.width = depth.width;
        desc.height = depth.height;
        desc.format = rhi::Format::D24_UNorm_S8_UInt;
        desc.sampleCount = depth.sampleCount;
        desc.bind = rhi::BindFlags::ShaderResource;
        desc.debugName = "ShadowReceiverDepth";
        ShadowReceiverDepth = Device->createTexture(desc);
        if (!ShadowReceiverDepth)
        {
            Backend_Log("shadow receiver depth %ux%u failed: %s", desc.width, desc.height, Device->lastError().c_str());
            return false;
        }
    }
    rhi::CommandContext & context = Device->context();
    context.setTexture(rhi::ShaderStage::Pixel, 7, nullptr);
    context.setTexture(rhi::ShaderStage::Pixel, 8, nullptr);
    context.copyTexture(ShadowReceiverDepth.get(), DepthBuffer.get());
    return true;
}

void Renderer::End_Shadow_Map(const RenderShadowMapResolveDesc & resolve)
{
    WWASSERT(ShadowMapActive);
    if (!ShadowMapActive)
    {
        return;
    }
    ShadowMapActive = false;
    ShadowLayerNow = -1;
    rhi::CommandContext & context = Device->context();
    // The game's target again (the glow target is bound again by the next draw that glows).
    context.setRenderTargets(Bound.proxied != nullptr ? Proxy.get() : Bound.color, Bound.depth);
    GlowBound = false;
    // The maps drawn this frame, in order (a layer that could not be made ends the list).
    int layers = 0;
    while (layers < ShadowLayerCount && ShadowLayers[layers].drawn)
    {
        ++layers;
    }
    if (layers == 0 || !TriangleDrawEnabled || Bound.depth != DepthBuffer.get() || Bound.proxied != nullptr)
    {
        return;
    }
    // The receivers: a copy of the depth buffer.
    if (!Copy_Receiver_Depth())
    {
        ShadowMapFailed = true;
        return;
    }
    const rhi::TextureDesc & depth = DepthBuffer->desc();

    // A pixel (its centre as SV_Position) and its depth to world. The scene is drawn with the
    // viewport moved by half a pixel (Set_Draw_Viewport, as Direct3D 8).
    const double vx = double(Viewport.x) + 0.5;
    const double vy = double(Viewport.y) + 0.5;
    const double vw = double(Viewport.width);
    const double vh = double(Viewport.height);
    const double z_range = Viewport.max_z > Viewport.min_z ? double(Viewport.max_z) - Viewport.min_z : 1.0;
    const double screen_to_ndc[4][4] =
    {
        { 2.0 / vw, 0.0, 0.0, -2.0 * vx / vw - 1.0 },
        { 0.0, -2.0 / vh, 0.0, 2.0 * vy / vh + 1.0 },
        { 0.0, 0.0, 1.0 / z_range, -double(Viewport.min_z) / z_range },
        { 0.0, 0.0, 0.0, 1.0 },
    };
    double view[4][4], projection[4][4], view_projection[4][4], ndc_to_world[4][4], screen_to_world[4][4], camera[4][4];
    To_Double4(view, DrawDevice.view);
    To_Double4(projection, Projection);
    Multiply4(view_projection, projection, view);
    if (!Invert4(ndc_to_world, view_projection) || !Invert4(camera, view))
    {
        return;
    }
    Multiply4(screen_to_world, ndc_to_world, screen_to_ndc);
    // World to a map's u, v (0..1, v down) and depth.
    const double clip_to_uv[4][4] =
    {
        { 0.5, 0.0, 0.0, 0.5 },
        { 0.0, -0.5, 0.0, 0.5 },
        { 0.0, 0.0, 1.0, 0.0 },
        { 0.0, 0.0, 0.0, 1.0 },
    };

    render::ShadowResolveConstants c = {};
    To_Float4(c.screenToWorld, screen_to_world);
    for (int i = 0; i < layers; ++i)
    {
        const ShadowLayer & layer = ShadowLayers[i];
        double world_to_map[4][4];
        Multiply4(world_to_map, clip_to_uv, layer.world_to_clip);
        To_Float4(c.worldToMap[i], world_to_map);
        c.layerInfo[i][0] = float(ShadowFilterTexels / ShadowMapSize);
        c.layerInfo[i][1] = float(ShadowDepthBias / (layer.near_z - layer.far_z));
        c.layerInfo[i][2] = float(ShadowNormalTexels * layer.texel);
    }
    c.shadowColour[0] = ((resolve.colour >> 16) & 0xff) / 255.0f;
    c.shadowColour[1] = ((resolve.colour >> 8) & 0xff) / 255.0f;
    c.shadowColour[2] = (resolve.colour & 0xff) / 255.0f;
    c.shadowColour[3] = (resolve.colour >> 24) / 255.0f;
    c.cameraPos[0] = float(camera[0][3]);
    c.cameraPos[1] = float(camera[1][3]);
    c.cameraPos[2] = float(camera[2][3]);
    c.cameraPos[3] = float(layers);
    c.viewInfo[0] = float(Viewport.x);
    c.viewInfo[1] = float(Viewport.y);
    c.viewInfo[2] = float(Viewport.width);
    c.viewInfo[3] = float(Viewport.height);

    render::ShadowResolveState state;
    state.stencilFunc = To_RHI_Compare(resolve.where.compare);
    state.stencilRef = Stencil_Bits(resolve.where.ref);
    state.stencilReadMask = Stencil_Bits(resolve.where.read_mask);
    // As the volume shadows' rectangle: the shadow colour multiplied into the picture.
    state.blend = render::materialBlendState(true, rhi::BlendFactor::DestColor, rhi::BlendFactor::Zero);
    state.blend.writeMask = DrawDevice.colorWrite;
    state.multisampled = depth.sampleCount > 1;
    rhi::Viewport viewport;
    viewport.x = float(Viewport.x);
    viewport.y = float(Viewport.y);
    viewport.width = float(Viewport.width);
    viewport.height = float(Viewport.height);
    ShadowMaps->resolve(*Device, *ShadowReceiverDepth, layers, c, viewport, state);
}

void Renderer::Draw_Ambient_Occlusion(const RenderAmbientOcclusionDesc & occlusion)
{
    // Only the 3D view on the back buffer, not a scene drawn into a texture (reflections).
    if (!OcclusionPending || !Device || OcclusionFailed || occlusion.quality <= 0 || !(occlusion.strength > 0.0f)
        || !TriangleDrawEnabled || Bound.texture != nullptr || Bound.proxied != nullptr || Bound.depth != DepthBuffer.get())
    {
        return;
    }
    // Only a perspective view (a clip w that is the distance).
    if (Projection[3][2] != -1.0f || Projection[0][0] == 0.0f || Projection[1][1] == 0.0f)
    {
        return;
    }
    OcclusionPending = false;
    if (!Occlusion)
    {
        std::string error;
        Occlusion = render::AmbientOcclusion::create(*Device, &error);
        if (!Occlusion)
        {
            Backend_Log("ambient occlusion failed: %s", error.c_str());
            OcclusionFailed = true;
            return;
        }
    }
    if (!Copy_Receiver_Depth())
    {
        OcclusionFailed = true;
        return;
    }
    // With Z the distance in front of the camera (the view looks along -z):
    // x / w = (P00 * x - P02 * Z) / Z, depth = (P23 - P22 * Z) / Z. The scene is drawn with the
    // viewport moved by half a pixel (Set_Draw_Viewport), as in End_Shadow_Map.
    const float vx = float(Viewport.x) + 0.5f;
    const float vy = float(Viewport.y) + 0.5f;
    const float vw = float(Viewport.width);
    const float vh = float(Viewport.height);
    const float z_range = Viewport.max_z > Viewport.min_z ? Viewport.max_z - Viewport.min_z : 1.0f;
    render::OcclusionConstants c = {};
    c.pixelToView[0] = 2.0f / vw / Projection[0][0];
    c.pixelToView[1] = -2.0f / vh / Projection[1][1];
    c.pixelToView[2] = (-2.0f * vx / vw - 1.0f + Projection[0][2]) / Projection[0][0];
    c.pixelToView[3] = (2.0f * vy / vh + 1.0f + Projection[1][2]) / Projection[1][1];
    c.depthInfo[0] = Projection[2][3];
    c.depthInfo[1] = Projection[2][2];
    c.depthInfo[2] = 1.0f / z_range;
    c.depthInfo[3] = -Viewport.min_z / z_range;
    c.viewInfo[0] = float(Viewport.x);
    c.viewInfo[1] = float(Viewport.y);
    c.viewInfo[2] = vw;
    c.viewInfo[3] = vh;
    c.radiusInfo[0] = occlusion.radius;
    c.radiusInfo[1] = 0.5f * vh * Projection[1][1];
    c.radiusInfo[2] = vh * 0.12f; // near the camera: no further than an eighth of the view
    c.radiusInfo[3] = occlusion.strength;
    c.passInfo[0] = occlusion.quality >= 2 ? 1.0f : 2.0f;
    c.passInfo[1] = occlusion.quality >= 2 ? 3.0f : 2.0f;
    c.passInfo[2] = occlusion.quality >= 2 ? 5.0f : 4.0f;
    c.passInfo[3] = occlusion.exponent;

    rhi::CommandContext & context = Device->context();
    const rhi::TextureDesc & depth = DepthBuffer->desc();
    const bool made = Occlusion->compute(*Device, *ShadowReceiverDepth, depth.width, depth.height, c);
    // The game's target again (the glow target is bound again by the next draw that glows).
    context.setRenderTargets(Bound.color, Bound.depth);
    GlowBound = false;
    if (!made)
    {
        Backend_Log("ambient occlusion textures %ux%u failed: %s", depth.width, depth.height, Device->lastError().c_str());
        OcclusionFailed = true;
        return;
    }
    render::OcclusionState state;
    state.stencilFunc = To_RHI_Compare(occlusion.where.compare);
    state.stencilRef = Stencil_Bits(occlusion.where.ref);
    state.stencilReadMask = Stencil_Bits(occlusion.where.read_mask);
    state.colourWrite = DrawDevice.colorWrite;
    state.multisampled = depth.sampleCount > 1;
    state.debug = occlusion.debug;
    Occlusion->apply(*Device, *ShadowReceiverDepth, state);
}

void Renderer::Forget_Shadow_Caster(const void * key)
{
    ShadowCasters.erase(key);
}

// W3DProjectedShadowManager::renderProjectedTerrainShadow (rendereffect.h), repaired as in
// Backend/DX8Effects.cpp: no colour writes, the alpha test with its own reference (0x60,
// alpha >= reference, the material shader's test), the stencil counts the shadow.
static bool ProjectedShadowActive = false;
static rhi::ColorWrite ProjectedShadowOldColourWrite = rhi::ColorWrite::All;

void Renderer::Begin_Projected_Shadow()
{
    WWASSERT(!ProjectedShadowActive);
    ProjectedShadowActive = true;
    ProjectedShadowOldColourWrite = DrawDevice.colorWrite;
    DrawDevice.colorWrite = rhi::ColorWrite::None;
    DrawDevice.alphaTest = true;
    DrawDevice.alphaReference = 0x60;
    DrawDevice.stencilEnable = true;
    DrawDevice.stencilFunc = rhi::CompareFunc::Always;
    DrawDevice.stencilRef = 1;
    DrawDevice.stencilReadMask = 0xff;
    DrawDevice.stencilWriteMask = 0xff;
    DrawDevice.stencilDepthFail = rhi::StencilOp::Keep;
    DrawDevice.stencilFail = rhi::StencilOp::Keep;
    DrawDevice.stencilPass = rhi::StencilOp::IncrementWrap;
}

void Renderer::End_Projected_Shadow()
{
    WWASSERT(ProjectedShadowActive);
    ProjectedShadowActive = false;
    DrawDevice.alphaTest = false;
    DrawDevice.stencilEnable = false;
    DrawDevice.colorWrite = ProjectedShadowOldColourWrite;
}

//-----------------------------------------------------------------------------
// The cursor drawn by the device (mouse cursor mode "DX8")
//-----------------------------------------------------------------------------

// Direct3D 8 on Windows 10 makes the device cursor a cursor of the system (a "hardware"
// cursor: it is not in the frame, so screenshots and the frame captures do not show it, and
// it moves with the mouse without a frame). The same here: the image becomes a Windows
// cursor, shown with SetCursor. The mouse thread of the game (W3DMouse, its animation
// frames) calls in as well: the state is guarded, and a thread other than the window's
// shares the window thread's input state so its SetCursor takes effect.
static CRITICAL_SECTION * Cursor_Lock()
{
    static CRITICAL_SECTION section;
    static const bool made = (InitializeCriticalSection(&section), true);
    (void)made;
    return &section;
}

static HCURSOR DeviceCursor = nullptr;
static bool DeviceCursorShown = false;

static void Attach_To_Window_Thread()
{
    static thread_local bool attached = false;
    const DWORD window_thread = GetWindowThreadProcessId(Window, nullptr);
    if (!attached && window_thread != 0 && window_thread != GetCurrentThreadId())
    {
        attached = AttachThreadInput(GetCurrentThreadId(), window_thread, TRUE) != FALSE;
    }
}

static void Apply_Device_Cursor()
{
    Attach_To_Window_Thread();
    SetCursor(DeviceCursorShown ? DeviceCursor : nullptr);
}

static void Release_Device_Cursor()
{
    EnterCriticalSection(Cursor_Lock());
    if (DeviceCursor != nullptr)
    {
        if (DeviceCursorShown)
        {
            SetCursor(nullptr);
        }
        DestroyCursor(DeviceCursor);
        DeviceCursor = nullptr;
    }
    DeviceCursorShown = false;
    LeaveCriticalSection(Cursor_Lock());
}

// A Windows cursor of an A8R8G8B8 surface, the only format IDirect3DDevice8::SetCursorProperties
// took (D3DERR_INVALIDCALL else); its alpha is kept (an alpha blended cursor).
static render::Surface * Surface_Of(RenderSurface surface);

static HCURSOR Make_Cursor(render::Surface & surface, int hot_spot_x, int hot_spot_y)
{
    if (surface.format() != render::d3dfmt::A8R8G8B8)
    {
        Backend_Log("device cursor: format %u refused, as Direct3D 8 refused it", surface.format());
        return nullptr;
    }
    const int width = (int)surface.width();
    const int height = (int)surface.height();
    BITMAPV5HEADER header = {};
    header.bV5Size = sizeof(header);
    header.bV5Width = width;
    header.bV5Height = -height; // top down, as the surface
    header.bV5Planes = 1;
    header.bV5BitCount = 32;
    header.bV5Compression = BI_BITFIELDS;
    header.bV5RedMask = 0x00ff0000;
    header.bV5GreenMask = 0x0000ff00;
    header.bV5BlueMask = 0x000000ff;
    header.bV5AlphaMask = 0xff000000;
    void * bits = nullptr;
    HDC dc = GetDC(nullptr);
    HBITMAP color = CreateDIBSection(dc, reinterpret_cast<BITMAPINFO*>(&header), DIB_RGB_COLORS, &bits, nullptr, 0);
    ReleaseDC(nullptr, dc);
    if (color == nullptr)
    {
        return nullptr;
    }
    // Read only: a texture level is only read from its memory copy (nothing goes to the GPU,
    // so the mouse thread may do it).
    const render::LevelLock lock = surface.lock(nullptr, render::lock::ReadOnly);
    if (lock.bits == nullptr)
    {
        DeleteObject(color);
        return nullptr;
    }
    for (int y = 0; y < height; ++y)
    {
        memcpy(static_cast<uint8_t*>(bits) + size_t(y) * width * 4, static_cast<const uint8_t*>(lock.bits) + size_t(y) * lock.pitch, size_t(width) * 4);
    }
    surface.unlock();
    HBITMAP mask = CreateBitmap(width, height, 1, 1, nullptr);
    ICONINFO info = {};
    info.fIcon = FALSE;
    info.xHotspot = (DWORD)std::max(hot_spot_x, 0);
    info.yHotspot = (DWORD)std::max(hot_spot_y, 0);
    info.hbmMask = mask;
    info.hbmColor = color;
    HCURSOR cursor = (HCURSOR)CreateIconIndirect(&info);
    DeleteObject(mask);
    DeleteObject(color);
    return cursor;
}

bool Renderer::Show_Device_Cursor(bool show)
{
    if (!Device)
    {
        return false;
    }
    EnterCriticalSection(Cursor_Lock());
    DeviceCursorShown = show;
    Apply_Device_Cursor();
    LeaveCriticalSection(Cursor_Lock());
    return true;
}

void Renderer::Set_Device_Cursor_Image(int hot_spot_x, int hot_spot_y, SurfaceClass * image)
{
    if (!Device || image == nullptr)
    {
        return;
    }
    HCURSOR cursor = Make_Cursor(*Surface_Of(image->Peek_Render_Surface()), hot_spot_x, hot_spot_y);
    if (cursor == nullptr)
    {
        return; // Direct3D 8 kept the image it had
    }
    EnterCriticalSection(Cursor_Lock());
    HCURSOR old = DeviceCursor;
    DeviceCursor = cursor;
    if (DeviceCursorShown)
    {
        Apply_Device_Cursor();
    }
    if (old != nullptr)
    {
        DestroyCursor(old);
    }
    LeaveCriticalSection(Cursor_Lock());
}

void Renderer::Set_Device_Cursor_Position(int x, int y)
{
    // The game sets the position the system cursor has (GetCursorPos, in full screen only):
    // a cursor of the system is there already. Moving it (SetCursorPos) would be wrong on a
    // monitor that does not start at the desktop's origin.
    (void)x; (void)y;
}

//-----------------------------------------------------------------------------
// Shaders of the game (Weg Schritt 6g). 0 = the device cannot: the callers then draw
// with the texture stages alone (Renderer.h).
//-----------------------------------------------------------------------------

RenderPixelShader Renderer::Create_Pixel_Shader(const char * name, const unsigned long * d3d8_code)
{
    (void)d3d8_code;
    Backend_Log("missing: pixel shader %s", name);
    return 0;
}

void Renderer::Release_Pixel_Shader(RenderPixelShader shader)
{
    (void)shader;
}

void Renderer::Set_Pixel_Shader(RenderPixelShader shader)
{
    WWASSERT(shader == 0);
    (void)shader;
}

void Renderer::Set_Pixel_Shader_Constant(unsigned reg, const float * values, unsigned count)
{
    (void)reg; (void)values; (void)count;
    Report_Missing("shader constants");
}

// Past the draw state, as DX8Wrapper::Set_DX8_Texture: the texture as it is now (not loaded
// first), the stage holds it until something else is set. W3DShaderInterface::reset unbinds
// stages 0 and 1 this way after a shader of the game.
void Renderer::Bind_Texture(unsigned stage, TextureBaseClass * texture)
{
    if (stage >= MAX_TEXTURE_STAGES)
    {
        return;
    }
    Bind_Stage_Texture(stage, texture != nullptr ? Texture_Of(texture->Peek_Render_Texture()) : nullptr);
}

RenderVertexShader Renderer::Create_Vertex_Shader(const char * name, const unsigned long * declaration,
                                                  const unsigned long * d3d8_code, unsigned long usage)
{
    (void)declaration; (void)d3d8_code; (void)usage;
    Backend_Log("missing: vertex shader %s", name);
    return 0;
}

void Renderer::Release_Vertex_Shader(RenderVertexShader shader)
{
    (void)shader;
}

void Renderer::Set_Vertex_Shader(RenderVertexShader shader)
{
    WWASSERT(shader == 0);
    (void)shader;
}

void Renderer::Set_Vertex_Shader_Constant(unsigned reg, const float * values, unsigned count)
{
    (void)reg; (void)values; (void)count;
    Report_Missing("shader constants");
}

//-----------------------------------------------------------------------------
// Transforms, lights and fog (kept for the draws, Weg Schritt 6f)
//-----------------------------------------------------------------------------

void Renderer::Set_Transform(RenderTransform transform, const Matrix4x4 & m)
{
    switch (transform)
    {
    case RenderTransform_World:
        RenderState.world = m;
        RenderChanged |= WORLD_CHANGED;
        RenderChanged &= ~(unsigned)WORLD_IDENTITY;
        break;
    case RenderTransform_View:
        RenderState.view = m;
        RenderChanged |= VIEW_CHANGED;
        RenderChanged &= ~(unsigned)VIEW_IDENTITY;
        break;
    case RenderTransform_Projection:
        Projection = m;
        ZNear = 0.0f;
        ZFar = 0.0f;
        break;
    }
}

void Renderer::Set_Transform(RenderTransform transform, const Matrix3D & m)
{
    switch (transform)
    {
    case RenderTransform_World:
        RenderState.world = Matrix4x4(m);
        RenderChanged |= WORLD_CHANGED;
        RenderChanged &= ~(unsigned)WORLD_IDENTITY;
        break;
    case RenderTransform_View:
        RenderState.view = Matrix4x4(m);
        RenderChanged |= VIEW_CHANGED;
        RenderChanged &= ~(unsigned)VIEW_IDENTITY;
        break;
    case RenderTransform_Projection:
        Projection = Matrix4x4(m);
        break;
    }
}

void Renderer::Get_Transform(RenderTransform transform, Matrix4x4 & m)
{
    switch (transform)
    {
    case RenderTransform_World:
        if (RenderChanged & WORLD_IDENTITY) m.Make_Identity();
        else m = RenderState.world;
        break;
    case RenderTransform_View:
        if (RenderChanged & VIEW_IDENTITY) m.Make_Identity();
        else m = RenderState.view;
        break;
    case RenderTransform_Projection:
        m = Projection;
        break;
    }
}

void Renderer::Set_Transform_Now(RenderTransform transform, const Matrix4x4 & m)
{
    // World or view straight to the device, past the deferred state (Renderer.h).
    WWASSERT(transform == RenderTransform_World || transform == RenderTransform_View);
    if (transform == RenderTransform_World)
    {
        DrawDevice.world = m;
    }
    else
    {
        DrawDevice.view = m;
    }
}

void Renderer::Set_World_Identity()
{
    if (RenderChanged & WORLD_IDENTITY)
    {
        return;
    }
    RenderState.world.Make_Identity();
    RenderChanged |= WORLD_CHANGED | WORLD_IDENTITY;
}

void Renderer::Set_View_Identity()
{
    if (RenderChanged & VIEW_IDENTITY)
    {
        return;
    }
    RenderState.view.Make_Identity();
    RenderChanged |= VIEW_CHANGED | VIEW_IDENTITY;
}

void Renderer::Set_Projection_Transform_With_Z_Bias(const Matrix4x4 & matrix, float znear, float zfar)
{
    // Supports_ZBias is true, so the matrix stays as it is (DX8Wrapper bends it only
    // without z bias).
    ZFar = zfar;
    ZNear = znear;
    Projection = matrix;
}

void Renderer::Set_Ambient(const Vector3 & color)
{
    Ambient = Pack_Color(color, 0.0f);
}

void Renderer::Set_Light_Environment(LightEnvironmentClass * light_env)
{
    LightEnvironment = light_env;
    if (light_env)
    {
        ObjectPixelLights = light_env->Get_Pixel_Lights();
        ObjectNightLights = light_env->Get_Night_Lights();
        const int light_count = light_env->Get_Light_Count();
        const uint32_t color = Pack_Color(light_env->Get_Equivalent_Ambient(), 0.0f);
        if (Ambient != color)
        {
            Ambient = color;
            RenderChanged |= MATERIAL_CHANGED;
        }
        RenderLightDesc light;
        int l = 0;
        for (; l < light_count; ++l)
        {
            light_env->Get_Render_Light(l, light);
            Set_Light(l, light);
        }
        for (; l < 4; ++l)
        {
            Clear_Light(l);
        }
    }
}

void Renderer::Set_Light(unsigned index, const RenderLightDesc & light)
{
    RenderState.Lights[index] = light;
    RenderState.LightEnable[index] = true;
    RenderChanged |= (LIGHT0_CHANGED << index);
}

void Renderer::Clear_Light(unsigned index)
{
    RenderState.LightEnable[index] = false;
    RenderChanged |= (LIGHT0_CHANGED << index);
}

void Renderer::Set_Normalize_Normals(bool enable)
{
    NormalizeNormals = enable;
}

void Renderer::Set_Fog(bool enable, const Vector3 & color, float start, float end)
{
    FogEnable = enable;
    FogColor = Pack_Color(color, 0.0f);
    // The shader's fog states depend on these (DX8Wrapper::Set_Fog).
    ShaderClass::Invalidate();
    FogStart = start;
    FogEnd = end;
}

//-----------------------------------------------------------------------------
// Formats. WW3DFormat and WW3DZFormat are Direct3D 8 formats (formconv.cpp of the
// Direct3D 8 renderer); core_render takes their D3DFORMAT numbers (Render/TextureFormat.h).
//-----------------------------------------------------------------------------

static uint32_t To_D3D_Format(WW3DFormat format)
{
    using namespace render::d3dfmt;
    switch (format)
    {
    case WW3D_FORMAT_R8G8B8:   return R8G8B8;
    case WW3D_FORMAT_A8R8G8B8: return A8R8G8B8;
    case WW3D_FORMAT_X8R8G8B8: return X8R8G8B8;
    case WW3D_FORMAT_R5G6B5:   return R5G6B5;
    case WW3D_FORMAT_X1R5G5B5: return X1R5G5B5;
    case WW3D_FORMAT_A1R5G5B5: return A1R5G5B5;
    case WW3D_FORMAT_A4R4G4B4: return A4R4G4B4;
    case WW3D_FORMAT_R3G3B2:   return R3G3B2;
    case WW3D_FORMAT_A8:       return A8;
    case WW3D_FORMAT_A8R3G3B2: return A8R3G3B2;
    case WW3D_FORMAT_X4R4G4B4: return X4R4G4B4;
    case WW3D_FORMAT_A8P8:     return A8P8;
    case WW3D_FORMAT_P8:       return P8;
    case WW3D_FORMAT_L8:       return L8;
    case WW3D_FORMAT_A8L8:     return A8L8;
    case WW3D_FORMAT_A4L4:     return A4L4;
    case WW3D_FORMAT_U8V8:     return V8U8;
    case WW3D_FORMAT_L6V5U5:   return L6V5U5;
    case WW3D_FORMAT_X8L8V8U8: return X8L8V8U8;
    case WW3D_FORMAT_DXT1:     return DXT1;
    case WW3D_FORMAT_DXT2:     return DXT2;
    case WW3D_FORMAT_DXT3:     return DXT3;
    case WW3D_FORMAT_DXT4:     return DXT4;
    case WW3D_FORMAT_DXT5:     return DXT5;
    default:                   return 0; // D3DFMT_UNKNOWN
    }
}

static WW3DFormat From_D3D_Format(uint32_t code)
{
    for (int format = WW3D_FORMAT_UNKNOWN + 1; format < WW3D_FORMAT_COUNT; ++format)
    {
        if (To_D3D_Format((WW3DFormat)format) == code)
        {
            return (WW3DFormat)format;
        }
    }
    return WW3D_FORMAT_UNKNOWN;
}

// D3DFORMAT numbers of the depth formats (d3d8types.h).
static uint32_t To_D3D_ZFormat(WW3DZFormat format)
{
    switch (format)
    {
    case WW3D_ZFORMAT_D16_LOCKABLE: return 70;
    case WW3D_ZFORMAT_D32:          return 71;
    case WW3D_ZFORMAT_D15S1:        return 73;
    case WW3D_ZFORMAT_D24S8:        return 75;
    case WW3D_ZFORMAT_D24X8:        return 77;
    case WW3D_ZFORMAT_D24X4S4:      return 79;
    case WW3D_ZFORMAT_D16:          return 80;
    default:                        return 0;
    }
}

static WW3DZFormat From_D3D_ZFormat(uint32_t code)
{
    for (int format = WW3D_ZFORMAT_UNKNOWN + 1; format < WW3D_ZFORMAT_COUNT; ++format)
    {
        if (To_D3D_ZFormat((WW3DZFormat)format) == code)
        {
            return (WW3DZFormat)format;
        }
    }
    return WW3D_ZFORMAT_UNKNOWN;
}

// RenderLockFlags as the D3DLOCK_* values core_render takes.
static uint32_t To_D3D_Lock_Flags(RenderLockFlags flags)
{
    WWASSERT((flags & ~(RenderLock_ReadOnly | RenderLock_Discard | RenderLock_NoOverwrite | RenderLock_NoSysLock)) == 0);
    uint32_t d3d_flags = 0;
    if (flags & RenderLock_ReadOnly)    d3d_flags |= render::lock::ReadOnly;      // D3DLOCK_READONLY
    if (flags & RenderLock_Discard)     d3d_flags |= render::lock::Discard;       // D3DLOCK_DISCARD
    if (flags & RenderLock_NoOverwrite) d3d_flags |= render::bufferLock::NoOverwrite; // D3DLOCK_NOOVERWRITE
    // RenderLock_NoSysLock is a hint without a result (Renderer.h).
    return d3d_flags;
}

static render::TexturePool To_Texture_Pool(RenderTexturePool pool)
{
    switch (pool)
    {
    case RenderTexturePool_Default:      return render::TexturePool::Default;
    case RenderTexturePool_SystemMemory: return render::TexturePool::SystemMemory;
    case RenderTexturePool_Managed:
    default:                             return render::TexturePool::Managed;
    }
}

//-----------------------------------------------------------------------------
// Buffers: the handle is a BufferObject (core_render BufferResource, with the behaviour of
// a Direct3D 8 buffer: static ones written now and then, dynamic ones as a ring).
//-----------------------------------------------------------------------------


static RenderBuffer Create_Buffer(render::BufferKind kind, unsigned size_bytes, unsigned usage, bool last_attempt)
{
    if (!Device)
    {
        return nullptr;
    }
    render::BufferCreateInfo info;
    info.kind = kind;
    info.sizeBytes = size_bytes;
    info.dynamic = (usage & RenderBufferUsage_Dynamic) != 0;
    info.debugName = kind == render::BufferKind::Vertex ? "VertexBuffer" : "IndexBuffer";
    std::string error;
    std::unique_ptr<render::BufferResource> resource = render::BufferResource::create(*Device, info, &error);
    if (!resource)
    {
        // The caller frees memory and tries again; the last attempt is an error (Renderer.h).
        if (last_attempt)
        {
            Backend_Log("buffer of %u bytes failed: %s", size_bytes, error.c_str());
        }
        return nullptr;
    }
    BufferObject * buffer = new BufferObject;
    buffer->resource = std::move(resource);
    return reinterpret_cast<RenderBuffer>(buffer);
}

RenderBuffer Renderer::Create_Vertex_Buffer(unsigned size_bytes, RenderVertexFormat format, unsigned usage, bool last_attempt)
{
    WWASSERT(Is_Valid_Vertex_Format(format));
    (void)format; // the draws take the format from the buffer class (Format_Info), as Direct3D 8
    // Points, N-patches and software processing change nothing for Direct3D 11.
    return Create_Buffer(render::BufferKind::Vertex, size_bytes, usage, last_attempt);
}

RenderBuffer Renderer::Create_Index_Buffer(unsigned size_bytes, unsigned usage, bool last_attempt)
{
    return Create_Buffer(render::BufferKind::Index16, size_bytes, usage, last_attempt);
}

void Renderer::Release_Buffer(RenderBuffer buffer)
{
    // The Direct3D 8 device held the buffers bound to it. The game binds a buffer anew
    // before it draws from it again; one let go of while bound is no longer drawn from.
    if (DrawDevice.vertexBuffer == Buffer_Of(buffer))
    {
        DrawDevice.vertexBuffer = nullptr;
    }
    if (DrawDevice.indexBuffer == Buffer_Of(buffer))
    {
        DrawDevice.indexBuffer = nullptr;
    }
    delete Buffer_Of(buffer);
}

void * Renderer::Lock_Buffer(RenderBuffer buffer, unsigned offset, unsigned size_bytes, RenderLockFlags flags)
{
    void * data = Buffer_Of(buffer)->resource->lock(offset, size_bytes, To_D3D_Lock_Flags(flags));
    if (data == nullptr)
    {
        Backend_Log("buffer lock %u+%u of %u bytes failed", offset, size_bytes, Buffer_Of(buffer)->resource->sizeBytes());
    }
    return data;
}

void Renderer::Unlock_Buffer(RenderBuffer buffer)
{
    if (!Buffer_Of(buffer)->resource->unlock())
    {
        Backend_Log("buffer unlock without a lock");
    }
}

void Renderer::Discard_Managed_Resources()
{
    // Direct3D 8 evicted managed resources from video memory here. Resources here keep
    // their memory copy and the driver manages video memory: nothing to free.
}

//-----------------------------------------------------------------------------
// Surfaces: the handle is a core_render Surface (an image of its own or a texture level,
// reference counted like IDirect3DSurface8).
//-----------------------------------------------------------------------------

static render::Surface * Surface_Of(RenderSurface surface)
{
    return reinterpret_cast<render::Surface*>(surface);
}

static bool To_Surface_Rect(const RenderRect & rect, render::SurfaceRect & out)
{
    if (rect.left < 0 || rect.top < 0 || rect.right < rect.left || rect.bottom < rect.top)
    {
        return false;
    }
    out.left = (uint32_t)rect.left;
    out.top = (uint32_t)rect.top;
    out.right = (uint32_t)rect.right;
    out.bottom = (uint32_t)rect.bottom;
    return true;
}

RenderSurface Renderer::Create_Surface(unsigned width, unsigned height, WW3DFormat format)
{
    WWASSERT(format != WW3D_FORMAT_P8);
    std::string error;
    render::Surface * surface = render::Surface::createImage(width, height, To_D3D_Format(format), &error);
    if (surface == nullptr)
    {
        Backend_Log("surface %ux%u failed: %s", width, height, error.c_str());
    }
    return reinterpret_cast<RenderSurface>(surface);
}

RenderSurface Renderer::Create_Surface_From_File(const char * filename)
{
    return TextureLoader::Load_Surface_From_File(filename);
}

void Renderer::Add_Ref_Surface(RenderSurface surface)
{
    if (surface)
    {
        Surface_Of(surface)->addRef();
    }
}

void Renderer::Release_Surface(RenderSurface surface)
{
    if (surface)
    {
        Surface_Of(surface)->release();
    }
}

void Renderer::Get_Surface_Description(RenderSurface surface, unsigned & width, unsigned & height, WW3DFormat & format)
{
    const render::Surface * s = Surface_Of(surface);
    width = s->width();
    height = s->height();
    format = From_D3D_Format(s->format());
}

void * Renderer::Lock_Surface(RenderSurface surface, const RenderRect * rect, RenderLockFlags flags, int * pitch)
{
    *pitch = 0;
    render::Surface * s = Surface_Of(surface);
    if (s == BackBufferSurface)
    {
        // Direct3D 8's back buffer was not lockable (Get_Back_Buffer).
        Backend_Log("lock of the back buffer refused, as on Direct3D 8");
        return nullptr;
    }
    render::SurfaceRect r;
    if (rect != nullptr && !To_Surface_Rect(*rect, r))
    {
        return nullptr;
    }
    Sync_From_Target(s->texture());
    const render::LevelLock lock = s->lock(rect != nullptr ? &r : nullptr, To_D3D_Lock_Flags(flags));
    if (lock.bits == nullptr)
    {
        Backend_Log("surface lock failed (%ux%u)", s->width(), s->height());
        return nullptr;
    }
    *pitch = (int)lock.pitch;
    return lock.bits;
}

void Renderer::Unlock_Surface(RenderSurface surface)
{
    render::Surface * s = Surface_Of(surface);
    if (!s->unlock())
    {
        Backend_Log("surface unlock without a lock");
        return;
    }
    Sync_To_Target(s->texture());
}

void Renderer::Copy_Surface_Rects(RenderSurface src, const RenderRect * rects, unsigned count,
    RenderSurface dst, const RenderPoint * points)
{
    render::Surface * from = Surface_Of(src);
    render::Surface * to = Surface_Of(dst);
    if (to == BackBufferSurface)
    {
        // Nothing in the game copies into the back buffer.
        Report_Missing("copying into the back buffer");
        return;
    }
    if (from == BackBufferSurface && !Refresh_Back_Buffer_Surface())
    {
        return;
    }
    std::vector<render::SurfaceRect> surface_rects(count);
    std::vector<render::SurfacePoint> surface_points(points != nullptr ? count : 0);
    for (unsigned i = 0; i < count; ++i)
    {
        if (!To_Surface_Rect(rects[i], surface_rects[i]) || (points != nullptr && (points[i].x < 0 || points[i].y < 0)))
        {
            Backend_Log("Copy_Surface_Rects: negative rectangle or point");
            return;
        }
        if (points != nullptr)
        {
            surface_points[i].x = (uint32_t)points[i].x;
            surface_points[i].y = (uint32_t)points[i].y;
        }
    }
    Sync_From_Target(from->texture());
    Sync_From_Target(to->texture());
    if (!render::copySurfaceRects(*from, count ? surface_rects.data() : nullptr, count, *to,
                                  points != nullptr ? surface_points.data() : nullptr))
    {
        Backend_Log("Copy_Surface_Rects failed (%ux%u to %ux%u)", from->width(), from->height(), to->width(), to->height());
        return;
    }
    Sync_To_Target(to->texture());
}

void Renderer::Load_Surface(RenderSurface dst, const RenderRect & dst_rect,
    RenderSurface src, const RenderRect & src_rect, RenderSurfaceFilter filter)
{
    render::Surface * to = Surface_Of(dst);
    render::Surface * from = Surface_Of(src);
    if (to == BackBufferSurface || from == BackBufferSurface)
    {
        // Nothing in the game converts from or into the back buffer (what D3DX 8 did with
        // the unlockable back buffer is not measured).
        Report_Missing("converting from or into the back buffer");
        return;
    }
    render::SurfaceRect d, s;
    if (!To_Surface_Rect(dst_rect, d) || !To_Surface_Rect(src_rect, s))
    {
        Backend_Log("Load_Surface: negative rectangle");
        return;
    }
    Sync_From_Target(from->texture());
    Sync_From_Target(to->texture());
    const render::SurfaceFilter surface_filter =
        filter == RenderSurfaceFilter_Triangle ? render::SurfaceFilter::Triangle : render::SurfaceFilter::None;
    if (!render::loadSurfaceFromSurface(*to, d, *from, s, surface_filter))
    {
        Backend_Log("Load_Surface failed (%ux%u to %ux%u)", from->width(), from->height(), to->width(), to->height());
        return;
    }
    Sync_To_Target(to->texture());
}

//-----------------------------------------------------------------------------
// Textures: the handle is a core_render Texture (2D, depth, cube or volume, reference
// counted like IDirect3DBaseTexture8).
//-----------------------------------------------------------------------------

static RenderTexture Render_Texture(render::Texture * texture)
{
    return reinterpret_cast<RenderTexture>(texture);
}

RenderTexture Renderer::Create_Texture(unsigned width, unsigned height, WW3DFormat format, unsigned mip_level_count,
    RenderTexturePool pool, bool render_target)
{
    // The game passes formats the card takes (Get_Valid_Texture_Format, Supports_Texture_Format).
    WWASSERT(format != WW3D_FORMAT_P8);
    if (!Device)
    {
        return nullptr;
    }
    std::string error;
    render::Texture * texture = render::Texture::create2D(*Device, FormatSupport, width, height, To_D3D_Format(format),
        mip_level_count, To_Texture_Pool(pool), render_target, &error);
    if (texture == nullptr)
    {
        Backend_Log("texture %ux%u format %d%s failed: %s", width, height, (int)format,
            render_target ? " (render target)" : "", error.c_str());
    }
    return Render_Texture(texture);
}

RenderTexture Renderer::Create_Texture_From_Surface(RenderSurface surface, unsigned mip_level_count)
{
    // As DX8Wrapper::_Create_DX8_Texture(surface): a managed texture of the surface's size
    // and format, level 0 loaded from the surface (D3DXLoadSurfaceFromSurface, box filter),
    // the other levels made from it (D3DXFilterTexture, box filter).
    if (!Device)
    {
        return nullptr;
    }
    render::Surface * source = Surface_Of(surface);
    std::string error;
    render::Texture * texture = render::Texture::create2D(*Device, FormatSupport, source->width(), source->height(),
        source->format(), mip_level_count, render::TexturePool::Managed, false, &error);
    if (texture == nullptr)
    {
        Backend_Log("texture from surface %ux%u failed: %s", source->width(), source->height(), error.c_str());
        return nullptr;
    }
    render::Surface * level = render::Surface::createLevel(*texture, 0);
    Sync_From_Target(source->texture());
    const render::SurfaceRect whole = { 0, 0, source->width(), source->height() };
    if (source == BackBufferSurface || !render::loadSurfaceFromSurface(*level, whole, *source, whole, render::SurfaceFilter::Box))
    {
        Backend_Log("texture from surface: loading level 0 failed");
    }
    level->release();
    if (mip_level_count != MIP_LEVELS_1 && !render::generateMipLevels(*texture))
    {
        Backend_Log("texture from surface: mip levels failed");
    }
    return Render_Texture(texture);
}

RenderTexture Renderer::Create_Depth_Texture(unsigned width, unsigned height, WW3DZFormat format,
    unsigned mip_level_count, RenderTexturePool pool)
{
    // Nothing in the game makes a depth texture (no ZTextureClass is created). Direct3D 11
    // has the depth formats with 24 bits of depth (stencil or not) as they are; the others
    // are not done. One level in the default pool, as Direct3D 8 made depth textures.
    (void)mip_level_count;
    (void)pool;
    if (!Device)
    {
        return nullptr;
    }
    if (format != WW3D_ZFORMAT_D24S8 && format != WW3D_ZFORMAT_D24X8)
    {
        Report_Missing("depth textures other than D24S8 and D24X8");
        return nullptr;
    }
    std::string error;
    render::Texture * texture = render::Texture::createDepth(*Device, width, height, rhi::Format::D24_UNorm_S8_UInt,
        To_D3D_ZFormat(format), &error);
    if (texture == nullptr)
    {
        Backend_Log("depth texture %ux%u failed: %s", width, height, error.c_str());
    }
    return Render_Texture(texture);
}

RenderTexture Renderer::Create_Cube_Texture(unsigned width, unsigned height, WW3DFormat format,
    unsigned mip_level_count, RenderTexturePool pool, bool render_target)
{
    // The engine creates cube textures for its asset types but draws none (DeviceResources.h):
    // they live in memory only, and none is a render target.
    WWASSERT(width == height);
    (void)height;
    if (render_target)
    {
        Report_Missing("cube render targets");
        return nullptr;
    }
    std::string error;
    render::Texture * texture = render::Texture::createCube(width, To_D3D_Format(format), mip_level_count,
        To_Texture_Pool(pool), &error);
    if (texture == nullptr)
    {
        Backend_Log("cube texture %u failed: %s", width, error.c_str());
    }
    return Render_Texture(texture);
}

RenderTexture Renderer::Create_Volume_Texture(unsigned width, unsigned height, unsigned depth, WW3DFormat format,
    unsigned mip_level_count, RenderTexturePool pool)
{
    std::string error;
    render::Texture * texture = render::Texture::createVolume(width, height, depth, To_D3D_Format(format),
        mip_level_count, To_Texture_Pool(pool), &error);
    if (texture == nullptr)
    {
        Backend_Log("volume texture %ux%ux%u failed: %s", width, height, depth, error.c_str());
    }
    return Render_Texture(texture);
}

void Renderer::Add_Ref_Texture(RenderTexture texture)
{
    if (texture)
    {
        Texture_Of(texture)->addRef();
    }
}

void Renderer::Release_Texture(RenderTexture texture)
{
    if (texture)
    {
        Texture_Of(texture)->release();
    }
}

unsigned Renderer::Get_Texture_Level_Count(RenderTexture texture)
{
    return Texture_Of(texture)->levelCount();
}

void Renderer::Get_Texture_Level_Description(RenderTexture texture, unsigned level, RenderTextureLevelDescription & desc)
{
    const render::Texture * t = Texture_Of(texture);
    desc.width = t->levelWidth(level);
    desc.height = t->levelHeight(level);
    desc.depth = t->kind() == render::TextureKind::Volume ? t->levelDepth(level) : 1;
    // As the Direct3D 8 renderer: the one format read both ways, the other way gives unknown.
    desc.format = From_D3D_Format(t->format());
    desc.depth_format = From_D3D_ZFormat(t->format());
    desc.size_bytes = t->levelSizeBytes(level);
}

RenderSurface Renderer::Get_Texture_Surface(RenderTexture texture, unsigned level)
{
    render::Surface * surface = render::Surface::createLevel(*Texture_Of(texture), level);
    if (surface == nullptr)
    {
        Backend_Log("surface of texture level %u failed", level);
    }
    return reinterpret_cast<RenderSurface>(surface);
}

void * Renderer::Lock_Texture_Level(RenderTexture texture, unsigned face, unsigned level, RenderLockFlags flags,
    int * pitch, int * slice_pitch)
{
    render::Texture * t = Texture_Of(texture);
    Sync_From_Target(t);
    const render::LevelLock lock = t->lock(face, level, nullptr, To_D3D_Lock_Flags(flags));
    if (lock.bits == nullptr)
    {
        Backend_Log("texture lock of face %u level %u failed", face, level);
    }
    *pitch = (int)lock.pitch;
    if (slice_pitch)
    {
        *slice_pitch = (int)lock.slicePitch;
    }
    return lock.bits;
}

void Renderer::Unlock_Texture_Level(RenderTexture texture, unsigned face, unsigned level)
{
    render::Texture * t = Texture_Of(texture);
    if (!t->unlock(face, level))
    {
        Backend_Log("texture unlock of face %u level %u without a lock", face, level);
        return;
    }
    Sync_To_Target(t);
}

void Renderer::Update_Texture(RenderTexture src, RenderTexture dst)
{
    if (!render::updateTexture(*Texture_Of(src), *Texture_Of(dst)))
    {
        Backend_Log("Update_Texture failed");
        return;
    }
    Sync_To_Target(Texture_Of(dst));
}

void Renderer::Generate_Mip_Levels(RenderTexture texture)
{
    render::Texture * t = Texture_Of(texture);
    Sync_From_Target(t);
    if (!render::generateMipLevels(*t))
    {
        Backend_Log("Generate_Mip_Levels failed");
    }
}

void Renderer::Set_Texture_LOD(RenderTexture texture, unsigned lod)
{
    // Kept for the draws (Weg Schritt 6f): the sampler starts at this level.
    Texture_Of(texture)->setLod(lod);
}

unsigned Renderer::Get_Texture_Priority(RenderTexture texture)
{
    return Texture_Of(texture)->priority();
}

unsigned Renderer::Set_Texture_Priority(RenderTexture texture, unsigned priority)
{
    return Texture_Of(texture)->setPriority(priority);
}

void Renderer::Bind_Texture_Handle(unsigned stage, RenderTexture texture)
{
    // IDirect3DDevice8::SetTexture: the stage holds the texture until something else is set.
    if (stage >= MAX_TEXTURE_STAGES)
    {
        return;
    }
    Bind_Stage_Texture(stage, texture != nullptr ? Texture_Of(texture) : nullptr);
}

//-----------------------------------------------------------------------------
// Texture filters: what DX8Wrapper::Init_Texture_Filters makes of the TextureFilter option
// per stage and filter type, and the stage states Apply_Texture_Filter sets from them.
//-----------------------------------------------------------------------------

void Renderer::Set_Texture_Filter_Mode(TextureFilterClass::TextureFilterMode mode,
                                       TextureFilterClass::AnisotropicFilterMode anisotropy)
{
    // Init_Texture_Filters asks the Direct3D 8 caps for linear, linear mip and anisotropic
    // filtering. Direct3D 8 reports all of them on this card (measured, MaxAnisotropy 16),
    // and feature level 11_0 has all of them: the branches without them are left out.
    const int NONE = TextureFilterClass::FILTER_TYPE_NONE;
    const int FAST = TextureFilterClass::FILTER_TYPE_FAST;
    const int BEST = TextureFilterClass::FILTER_TYPE_BEST;
    const int DEFAULT = TextureFilterClass::FILTER_TYPE_DEFAULT;

    MinTextureFilters[0][NONE] = TexFilter::Point;
    MagTextureFilters[0][NONE] = TexFilter::Point;
    MipMapFilters[0][NONE] = TexFilter::None;

    MinTextureFilters[0][FAST] = TexFilter::Linear;
    MagTextureFilters[0][FAST] = TexFilter::Linear;
    MipMapFilters[0][FAST] = TexFilter::Point;

    MinTextureFilters[0][BEST] = TexFilter::Anisotropic;
    MagTextureFilters[0][BEST] = TexFilter::Anisotropic;
    MipMapFilters[0][BEST] = TexFilter::Linear;

    switch (mode)
    {
    default:
        DEBUG_CRASH(("Invalid filter type passed into Renderer::Set_Texture_Filter_Mode()"));
        FALLTHROUGH;

    case TextureFilterClass::TEXTURE_FILTER_NONE:
        MinTextureFilters[0][FAST] = TexFilter::Point;
        MagTextureFilters[0][FAST] = TexFilter::Point;
        MipMapFilters[0][FAST] = TexFilter::None;
        MinTextureFilters[0][BEST] = TexFilter::Point;
        MagTextureFilters[0][BEST] = TexFilter::Point;
        MipMapFilters[0][BEST] = TexFilter::None;
        break;

    case TextureFilterClass::TEXTURE_FILTER_POINT:
        MinTextureFilters[0][FAST] = TexFilter::Point;
        MagTextureFilters[0][FAST] = TexFilter::Point;
        MipMapFilters[0][FAST] = TexFilter::Point;
        MinTextureFilters[0][BEST] = TexFilter::Point;
        MagTextureFilters[0][BEST] = TexFilter::Point;
        MipMapFilters[0][BEST] = TexFilter::Point;
        break;

    case TextureFilterClass::TEXTURE_FILTER_BILINEAR:
        MinTextureFilters[0][BEST] = TexFilter::Linear;
        MagTextureFilters[0][BEST] = TexFilter::Linear;
        MipMapFilters[0][BEST] = TexFilter::Point;
        break;

    case TextureFilterClass::TEXTURE_FILTER_TRILINEAR:
        MinTextureFilters[0][BEST] = TexFilter::Linear;
        MagTextureFilters[0][BEST] = TexFilter::Linear;
        MipMapFilters[0][BEST] = TexFilter::Linear;
        break;

    case TextureFilterClass::TEXTURE_FILTER_ANISOTROPIC:
        // The level for all stages (on the device, it lasts until set again).
        Set_Max_Anisotropy(anisotropy);
        MinTextureFilters[0][BEST] = TexFilter::Anisotropic;
        MagTextureFilters[0][BEST] = TexFilter::Anisotropic;
        MipMapFilters[0][BEST] = TexFilter::Linear;
        break;
    }

    // The stages above zero as stage zero, but linear where stage zero is anisotropic.
    for (int i = 1; i < (int)MAX_TEXTURE_STAGES; ++i)
    {
        MinTextureFilters[i][NONE] = MinTextureFilters[0][NONE];
        MagTextureFilters[i][NONE] = MagTextureFilters[0][NONE];
        MipMapFilters[i][NONE] = MipMapFilters[0][NONE];

        MinTextureFilters[i][FAST] = MinTextureFilters[0][FAST];
        MagTextureFilters[i][FAST] = MagTextureFilters[0][FAST];
        MipMapFilters[i][FAST] = MipMapFilters[0][FAST];

        MagTextureFilters[i][BEST] = MagTextureFilters[0][BEST] == TexFilter::Anisotropic ? TexFilter::Linear : MagTextureFilters[0][BEST];
        MinTextureFilters[i][BEST] = MinTextureFilters[0][BEST] == TexFilter::Anisotropic ? TexFilter::Linear : MinTextureFilters[0][BEST];
        MipMapFilters[i][BEST] = MipMapFilters[0][BEST];
    }

    // DEFAULT is BEST.
    for (int i = 0; i < (int)MAX_TEXTURE_STAGES; ++i)
    {
        MinTextureFilters[i][DEFAULT] = MinTextureFilters[i][BEST];
        MagTextureFilters[i][DEFAULT] = MagTextureFilters[i][BEST];
        MipMapFilters[i][DEFAULT] = MipMapFilters[i][BEST];
    }
}

void Renderer::Set_Max_Anisotropy(TextureFilterClass::AnisotropicFilterMode anisotropy)
{
    // MAXANISOTROPY of all stages.
    for (DeviceStage & stage : DrawDevice.stages)
    {
        stage.maxAnisotropy = (unsigned)anisotropy;
    }
}

void Renderer::Apply_Texture_Filter(unsigned stage, const TextureFilterClass & filter)
{
    if (stage >= MAX_TEXTURE_STAGES)
    {
        return;
    }
    DeviceStage & s = DrawDevice.stages[stage];
    s.minFilter = MinTextureFilters[stage][filter.Get_Min_Filter()];
    s.magFilter = MagTextureFilters[stage][filter.Get_Mag_Filter()];
    s.mipFilter = MipMapFilters[stage][filter.Get_Mip_Mapping()];
    s.addressU = filter.Get_U_Addr_Mode() == TextureFilterClass::TEXTURE_ADDRESS_CLAMP ? rhi::AddressMode::Clamp : rhi::AddressMode::Wrap;
    s.addressV = filter.Get_V_Addr_Mode() == TextureFilterClass::TEXTURE_ADDRESS_CLAMP ? rhi::AddressMode::Clamp : rhi::AddressMode::Wrap;
}
