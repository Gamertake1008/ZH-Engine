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

#include "WW3D2/devicesubsystems.h"
#include "WW3D2/dx8indexbuffer.h"
#include "WW3D2/dx8vertexbuffer.h"
#include "WW3D2/lightenvironment.h"
#include "WW3D2/rddesc.h"
#include "WW3D2/render2d.h"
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

#include <windows.h>
#include <dxgi.h>

#include <float.h>

#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <bit>
#include <cstring>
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
static TextureFilterClass::TextureFilterMode FilterMode = TextureFilterClass::TEXTURE_FILTER_BILINEAR;
static TextureFilterClass::AnisotropicFilterMode Anisotropy = TextureFilterClass::TEXTURE_FILTER_ANISOTROPIC_2X;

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

// The depth buffer of the back buffer: D24S8, which Direct3D 8 chose (Find_Z_Mode takes
// D24S8 first when the card offers it, as the measured one does).
static bool Create_Depth_Buffer()
{
    DepthBuffer.reset();
    rhi::TextureDesc desc;
    desc.width = Device->backBufferWidth();
    desc.height = Device->backBufferHeight();
    desc.format = rhi::Format::D24_UNorm_S8_UInt;
    desc.bind = rhi::BindFlags::DepthStencil;
    DepthBuffer = Device->createTexture(desc);
    if (!DepthBuffer)
    {
        Backend_Log("depth buffer %ux%u failed: %s", desc.width, desc.height, Device->lastError().c_str());
        return false;
    }
    return true;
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
    target.color = nullptr;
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
    if (!Create_Depth_Buffer())
    {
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

    FormatSupport = render::queryTextureFormatSupport(*Device);
    Set_Back_Buffer_Target();
    Renderer::Set_Texture_Filter_Mode(
        (TextureFilterClass::TextureFilterMode)WW3D::Get_Texture_Filter(),
        (TextureFilterClass::AnisotropicFilterMode)WW3D::Get_Anisotropy_Level());
    DeviceSubsystems::Init();
    return true;
}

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
    DepthBuffer.reset();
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
    if (!Create_Depth_Buffer())
    {
        return false;
    }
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
    if (IsWindowed)
    {
        BitDepth = 32;
    }
    else if (BitDepth == 16)
    {
        Report_Missing("16-bit back buffer (the picture is drawn in 32 bits)");
    }
    if (MultisampleCount > 0)
    {
        Report_Missing("multisampling");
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
    // The setting as asked: Direct3D 8 took 2, 4 and 8 on the measured card. Until this
    // renderer draws with it (reported as missing), the game's option keeps its value.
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
    std::vector<uint8_t> data;
    if (!Device->readTexture(nullptr, 0, data))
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

bool Renderer::Copy_Back_Buffer_Scaled(SurfaceClass * dest)
{
    (void)dest;
    Report_Missing("scaled back buffer copy");
    return false;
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

void Renderer::Set_Gamma(float gamma, float bright, float contrast, bool calibrate, bool uselimit)
{
    (void)gamma; (void)bright; (void)contrast; (void)calibrate; (void)uselimit;
    Report_Missing("gamma");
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
    // Kept for Clear and the draws; the device gets it with the draws (Weg Schritt 6f: the
    // half pixel goes in at one place there).
    Viewport = viewport;
}

void Renderer::Invalidate_Cached_Render_States()
{
    RenderChanged = 0;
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
    // The same answer here until multisampling comes (Weg Schritt 6f).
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
    // The Direct3D 8 renderer also leaves stage 0 at clamp, linear, no mip here (the copy is
    // not a power of 2 in size). The screen filter effects (Weg Schritt 6g) sample the copy
    // that way; every other draw sets its stages itself.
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

void Renderer::Apply_Render_State_Changes()
{
    // The draw state reaches the device with the draws (Weg Schritt 6f).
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
    (void)reference;
    Report_Missing("alpha test reference");
}

void Renderer::Set_Double_Multiply_Blend()
{
    Report_Missing("double multiply blend");
}

void Renderer::Set_Fill_Mode(RenderFillMode mode)
{
    FillMode = mode;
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
// Draws (Weg Schritt 6f)
//-----------------------------------------------------------------------------

void Renderer::Draw_Triangles(unsigned int buffer_type, unsigned int start_index, unsigned int polygon_count,
                              unsigned int min_vertex_index, unsigned int vertex_count)
{
    (void)buffer_type; (void)start_index; (void)polygon_count; (void)min_vertex_index; (void)vertex_count;
    Report_Missing("draws");
}

void Renderer::Draw_Triangles(unsigned int start_index, unsigned int polygon_count,
                              unsigned int min_vertex_index, unsigned int vertex_count)
{
    (void)start_index; (void)polygon_count; (void)min_vertex_index; (void)vertex_count;
    Report_Missing("draws");
}

void Renderer::Draw_Points(unsigned int start_vertex, unsigned int count)
{
    (void)start_vertex; (void)count;
    Report_Missing("draws");
}

void Renderer::Draw_Strip(unsigned int start_index, unsigned int polygon_count,
                          unsigned int min_vertex_index, unsigned int vertex_count)
{
    (void)start_index; (void)polygon_count; (void)min_vertex_index; (void)vertex_count;
    Report_Missing("draws");
}

void Renderer::Draw_User_Primitives(RenderPrimitive type, unsigned int primitive_count,
                                    RenderVertexFormat format, const void * vertices, unsigned int stride)
{
    (void)type; (void)primitive_count; (void)format; (void)vertices; (void)stride;
    Report_Missing("draws");
}

//-----------------------------------------------------------------------------
// Effects (Weg Schritt 6g)
//-----------------------------------------------------------------------------

void Renderer::Draw_Water(const RenderWaterDesc & water, const DynamicVBAccessClass & vertices,
                          const DynamicIBAccessClass & indices, unsigned int start_index,
                          unsigned int polygon_count, unsigned int min_vertex_index, unsigned int vertex_count)
{
    (void)water; (void)vertices; (void)indices; (void)start_index; (void)polygon_count; (void)min_vertex_index; (void)vertex_count;
    Report_Missing("effect");
}

void Renderer::Draw_Water_Grid(const RenderWaterDesc & water, const Matrix3D & world,
                               const VertexBufferClass * vertices, const IndexBufferClass * indices,
                               unsigned int polygon_count, unsigned int vertex_count)
{
    (void)water; (void)world; (void)vertices; (void)indices; (void)polygon_count; (void)vertex_count;
    Report_Missing("effect");
}

void Renderer::Begin_Shroud_Pass(const RenderProjectedLayer & shroud, bool debug_alpha)
{
    (void)shroud; (void)debug_alpha;
    Report_Missing("effect");
}

void Renderer::Set_Shroud_Layer(unsigned stage, const RenderProjectedLayer & shroud)
{
    (void)stage; (void)shroud;
    Report_Missing("effect");
}

void Renderer::End_Shroud(unsigned stage)
{
    (void)stage;
    Report_Missing("effect");
}

void Renderer::Set_Shroud_Colour_Layer(unsigned stage, const RenderProjectedLayer & shroud)
{
    (void)stage; (void)shroud;
    Report_Missing("effect");
}

void Renderer::Set_Cloud_Layer(unsigned stage, const RenderProjectedLayer & clouds)
{
    (void)stage; (void)clouds;
    Report_Missing("effect");
}

void Renderer::End_Cloud_Layer(unsigned stage)
{
    (void)stage;
    Report_Missing("effect");
}

void Renderer::Begin_Mask_Pass(const RenderProjectedLayer & mask)
{
    (void)mask;
    Report_Missing("effect");
}

void Renderer::End_Mask_Pass()
{
    Report_Missing("effect");
}

void Renderer::Begin_Terrain(const RenderTerrainDesc & terrain)
{
    (void)terrain;
    Report_Missing("effect");
}

void Renderer::End_Terrain()
{
    Report_Missing("effect");
}

void Renderer::Begin_Flat_Terrain(const RenderFlatTerrainDesc & terrain)
{
    (void)terrain;
    Report_Missing("effect");
}

void Renderer::Begin_Road(const RenderRoadDesc & road)
{
    (void)road;
    Report_Missing("effect");
}

void Renderer::End_Road()
{
    Report_Missing("effect");
}

void Renderer::Begin_Scorches(const RenderScorchDesc & scorches)
{
    (void)scorches;
    Report_Missing("effect");
}

void Renderer::Reset_Terrain_Stages(bool all_stages)
{
    (void)all_stages;
    Report_Missing("effect");
}

void Renderer::Draw_Monochrome(const RenderMonochromeDesc & filter)
{
    (void)filter;
    Report_Missing("effect");
}

void Renderer::Draw_Cross_Fade(const RenderCrossFadeDesc & filter)
{
    (void)filter;
    Report_Missing("effect");
}

void Renderer::Draw_Motion_Blur(const RenderMotionBlurDesc & filter)
{
    (void)filter;
    Report_Missing("effect");
}

void Renderer::Fill_Screen_Alpha(const RenderScreenQuad & quad)
{
    (void)quad;
    Report_Missing("effect");
}

void Renderer::Begin_Water_Edge_Alpha()
{
    Report_Missing("effect");
}

void Renderer::End_Water_Edge_Alpha()
{
    Report_Missing("effect");
}

void Renderer::Write_Colour_Without_Alpha()
{
    Report_Missing("effect");
}

void Renderer::Draw_Screen_Fade(RenderScreenFade fade, unsigned int start_index,
    unsigned int polygon_count, unsigned int min_vertex_index, unsigned int vertex_count)
{
    (void)fade; (void)start_index; (void)polygon_count; (void)min_vertex_index; (void)vertex_count;
    Report_Missing("effect");
}

void Renderer::Begin_Point_Sprites(const RenderPointSpriteDesc & sprites)
{
    (void)sprites;
    Report_Missing("effect");
}

void Renderer::End_Point_Sprites()
{
    Report_Missing("effect");
}

void Renderer::Draw_Grayscale_2D(unsigned int start_index, unsigned int polygon_count,
    unsigned int min_vertex_index, unsigned int vertex_count)
{
    (void)start_index; (void)polygon_count; (void)min_vertex_index; (void)vertex_count;
    Report_Missing("effect");
}

void Renderer::Begin_Smudges(TextureClass * copy)
{
    (void)copy;
    Report_Missing("effect");
}

void Renderer::End_Smudges()
{
    Report_Missing("effect");
}

void Renderer::Begin_Terrain_Particles()
{
    Report_Missing("effect");
}

void Renderer::End_Terrain_Particles(TextureClass * texture)
{
    (void)texture;
    Report_Missing("effect");
}

RenderVertexShader Renderer::Create_Tree_Shader()
{
    // 0: the trees draw with the fixed pipeline until the effect comes (Weg Schritt 6g).
    Report_Missing("effect");
    return 0;
}

void Renderer::Begin_Trees(RenderVertexShader tree_shader, const RenderTreeDesc & trees)
{
    (void)tree_shader; (void)trees;
    Report_Missing("effect");
}

void Renderer::Draw_Trees(RenderVertexShader tree_shader, unsigned int polygon_count, unsigned int vertex_count)
{
    (void)tree_shader; (void)polygon_count; (void)vertex_count;
    Report_Missing("effect");
}

void Renderer::End_Trees()
{
    Report_Missing("effect");
}

void Renderer::Begin_Scene_Pass(const RenderScenePassDesc & pass)
{
    (void)pass;
    Report_Missing("effect");
}

void Renderer::End_Scene_Pass(const RenderScenePassDesc & pass)
{
    (void)pass;
    Report_Missing("effect");
}

void Renderer::Begin_Wireframe_Terrain()
{
    Report_Missing("effect");
}

void Renderer::End_Wireframe_Terrain()
{
    Report_Missing("effect");
}

void Renderer::Set_Stencil(const RenderStencilDesc & stencil)
{
    (void)stencil;
    Report_Missing("effect");
}

void Renderer::Disable_Stencil()
{
    Report_Missing("effect");
}

void Renderer::Draw_Occluded_Colour(const RenderOccludedColourDesc & fill)
{
    (void)fill;
    Report_Missing("effect");
}

void Renderer::Begin_Shadow_Volumes(const RenderShadowVolumeDesc & volumes)
{
    (void)volumes;
    Report_Missing("effect");
}

void Renderer::Set_Shadow_Volume_Back_Faces()
{
    Report_Missing("effect");
}

void Renderer::End_Shadow_Volumes()
{
    Report_Missing("effect");
}

void Renderer::Draw_Shadow_Fill(const RenderShadowFillDesc & fill)
{
    (void)fill;
    Report_Missing("effect");
}

void Renderer::Begin_Projected_Shadow()
{
    Report_Missing("effect");
}

void Renderer::End_Projected_Shadow()
{
    Report_Missing("effect");
}

//-----------------------------------------------------------------------------
// The cursor drawn by the device (mouse cursor mode "DX8")
//-----------------------------------------------------------------------------

bool Renderer::Show_Device_Cursor(bool show)
{
    (void)show;
    if (!Device)
    {
        return false;
    }
    Report_Missing("device cursor");
    return true;
}

void Renderer::Set_Device_Cursor_Image(int hot_spot_x, int hot_spot_y, SurfaceClass * image)
{
    (void)hot_spot_x; (void)hot_spot_y; (void)image;
    Report_Missing("device cursor");
}

void Renderer::Set_Device_Cursor_Position(int x, int y)
{
    (void)x; (void)y;
    Report_Missing("device cursor");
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

void Renderer::Bind_Texture(unsigned stage, TextureBaseClass * texture)
{
    (void)stage; (void)texture;
    Report_Missing("binding textures past the draw state");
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
    // World or view straight to the device, past the deferred state (Renderer.h): with the
    // draws (Weg Schritt 6f).
    WWASSERT(transform == RenderTransform_World || transform == RenderTransform_View);
    (void)transform; (void)m;
    Report_Missing("transform past the draw state");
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

struct BufferObject
{
    std::unique_ptr<render::BufferResource> resource;
    RenderVertexFormat format = 0; // vertex buffers: the vertex format of the draws (Weg Schritt 6f)
};

static BufferObject * Buffer_Of(RenderBuffer buffer)
{
    return reinterpret_cast<BufferObject*>(buffer);
}

static RenderBuffer Create_Buffer(render::BufferKind kind, unsigned size_bytes, RenderVertexFormat format,
                                  unsigned usage, bool last_attempt)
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
    buffer->format = format;
    return reinterpret_cast<RenderBuffer>(buffer);
}

RenderBuffer Renderer::Create_Vertex_Buffer(unsigned size_bytes, RenderVertexFormat format, unsigned usage, bool last_attempt)
{
    WWASSERT(Is_Valid_Vertex_Format(format));
    // Points, N-patches and software processing change nothing for Direct3D 11.
    return Create_Buffer(render::BufferKind::Vertex, size_bytes, format, usage, last_attempt);
}

RenderBuffer Renderer::Create_Index_Buffer(unsigned size_bytes, unsigned usage, bool last_attempt)
{
    return Create_Buffer(render::BufferKind::Index16, size_bytes, 0, usage, last_attempt);
}

void Renderer::Release_Buffer(RenderBuffer buffer)
{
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
    (void)stage; (void)texture;
    Report_Missing("binding textures past the draw state");
}

//-----------------------------------------------------------------------------
// Texture filters (kept for the draws, Weg Schritt 6f)
//-----------------------------------------------------------------------------

void Renderer::Set_Texture_Filter_Mode(TextureFilterClass::TextureFilterMode mode,
                                       TextureFilterClass::AnisotropicFilterMode anisotropy)
{
    FilterMode = mode;
    Anisotropy = anisotropy;
}

void Renderer::Set_Max_Anisotropy(TextureFilterClass::AnisotropicFilterMode anisotropy)
{
    Anisotropy = anisotropy;
}

void Renderer::Apply_Texture_Filter(unsigned stage, const TextureFilterClass & filter)
{
    (void)stage; (void)filter;
    Report_Missing("texture filters on the stages");
}
