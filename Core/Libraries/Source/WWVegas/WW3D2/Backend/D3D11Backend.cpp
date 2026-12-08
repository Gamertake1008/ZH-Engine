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
// the device questions (answered as Direct3D 8 answered them on the measured card), and
// the deferred draw state (renderstate.h) with the reference counting of Direct3D 8's.
// Everything else reports itself once in the log the first time it is called (see
// Report_Missing) and does nothing; the plan (Plan/DirectX11.md, Weg Schritt 6) says which
// step brings it.
//
// The log: the file in the environment variable ZH_D3D11_LOG, else the debugger output.

#include "WW3D2/Renderer.h"

#include "RHI/RHI.h"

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

static const unsigned D3D8_MAX_TEXTURE_SIZE = 16384;
static const unsigned D3D8_MAX_VOLUME_EXTENT = 8192;
static const unsigned D3D8_MAX_TEXTURE_ASPECT_RATIO = 8192;
static const int D3D8_MAX_SIMULTANEOUS_TEXTURES = 8;
static const int D3D8_PIXEL_SHADER_MAJOR = 1;
static const int D3D8_PIXEL_SHADER_MINOR = 4;

// CheckDeviceFormat for textures (display format X8R8G8B8): R8G8B8, R3G3B2, A8R3G3B2,
// X4R4G4B4, A8P8, P8 and L6V5U5 were refused, the others the engine knows were taken.
static bool D3D8_Took_Texture_Format(WW3DFormat format)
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

static RenderViewport Viewport = {};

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

// The back buffer and its depth buffer as the render target, the viewport over all of it.
static void Set_Back_Buffer_Target()
{
    Device->context().setRenderTargets(nullptr, DepthBuffer.get());
    RenderViewport viewport;
    viewport.x = 0;
    viewport.y = 0;
    viewport.width = Device->backBufferWidth();
    viewport.height = Device->backBufferHeight();
    viewport.min_z = 0.0f;
    viewport.max_z = 1.0f;
    Renderer::Set_Viewport(viewport);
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
    DepthBuffer.reset();
    Device.reset();
}

// Direct3D 11 does not lose its device on Alt+Tab (flip model, full screen without its own
// display mode), so a reset only brings the swap chain and depth buffer to the resolution.
static bool Resize_Device()
{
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
    // Render targets come with the resources (Weg Schritt 6e); until then it is the back buffer.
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

SurfaceClass * Renderer::Get_Back_Buffer()
{
    Report_Missing("back buffer as a surface");
    return nullptr;
}

bool Renderer::Copy_Back_Buffer_Scaled(SurfaceClass * dest)
{
    (void)dest;
    Report_Missing("scaled back buffer copy");
    return false;
}

bool Renderer::Supports_Texture_Format(WW3DFormat format)
{
    return D3D8_Took_Texture_Format(format);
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
    return D3D8_MAX_SIMULTANEOUS_TEXTURES;
}

void Renderer::Get_Pixel_Shader_Version(int & major, int & minor)
{
    major = D3D8_PIXEL_SHADER_MAJOR;
    minor = D3D8_PIXEL_SHADER_MINOR;
}

int Renderer::Get_Max_Simultaneous_Textures()
{
    return D3D8_MAX_SIMULTANEOUS_TEXTURES;
}

void Renderer::Get_Texture_Limits(unsigned & max_width, unsigned & max_height, unsigned & max_volume_extent,
                                  unsigned & max_aspect_ratio)
{
    max_width = D3D8_MAX_TEXTURE_SIZE;
    max_height = D3D8_MAX_TEXTURE_SIZE;
    max_volume_extent = D3D8_MAX_VOLUME_EXTENT;
    max_aspect_ratio = D3D8_MAX_TEXTURE_ASPECT_RATIO;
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
    for (int i = 0; i < D3D8_MAX_SIMULTANEOUS_TEXTURES; ++i)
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
    if (Viewport.x != 0 || Viewport.y != 0
        || Viewport.width != Device->backBufferWidth() || Viewport.height != Device->backBufferHeight())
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
        context.clearColor(nullptr, rgba);
    }
    if (clear_z_stencil && DepthBuffer)
    {
        context.clearDepthStencil(DepthBuffer.get(), rhi::ClearFlags::DepthStencil, z, (uint8_t)stencil);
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
// Render targets and the screen copy (Weg Schritt 6e)
//-----------------------------------------------------------------------------

TextureClass * Renderer::Create_Render_Target(int width, int height, WW3DFormat format)
{
    (void)width; (void)height; (void)format;
    Report_Missing("render targets");
    return nullptr;
}

void Renderer::Set_Render_Target_With_Z(TextureClass * texture, ZTextureClass * ztexture)
{
    (void)texture; (void)ztexture;
    Report_Missing("render targets");
}

void Renderer::Set_Default_Render_Target()
{
    if (Device)
    {
        Set_Back_Buffer_Target();
    }
}

bool Renderer::Is_Render_To_Texture()
{
    return false;
}

TextureClass * Renderer::Create_Screen_Copy()
{
    Report_Missing("screen copy");
    return nullptr;
}

bool Renderer::Start_Rendering_To_Screen_Copy(TextureClass * copy)
{
    (void)copy;
    Report_Missing("screen copy");
    return false;
}

bool Renderer::Stop_Rendering_To_Screen_Copy()
{
    Report_Missing("screen copy");
    return false;
}

void Renderer::Release_Screen_Copy(TextureClass * copy)
{
    REF_PTR_RELEASE(copy);
}

int Renderer::Read_Render_Target_Rect(int x, int y, int width, int height, void * buf, int buf_size)
{
    (void)x; (void)y; (void)width; (void)height; (void)buf; (void)buf_size;
    Report_Missing("reading the render target");
    return 0;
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
    WWASSERT(stage < (unsigned)D3D8_MAX_SIMULTANEOUS_TEXTURES);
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
// Buffers, surfaces and textures (Weg Schritt 6e)
//-----------------------------------------------------------------------------

RenderBuffer Renderer::Create_Vertex_Buffer(unsigned size_bytes, RenderVertexFormat format, unsigned usage, bool last_attempt)
{
    (void)size_bytes; (void)format; (void)usage; (void)last_attempt;
    Report_Missing("buffers");
    return nullptr;
}

RenderBuffer Renderer::Create_Index_Buffer(unsigned size_bytes, unsigned usage, bool last_attempt)
{
    (void)size_bytes; (void)usage; (void)last_attempt;
    Report_Missing("buffers");
    return nullptr;
}

void Renderer::Release_Buffer(RenderBuffer buffer)
{
    (void)buffer;
}

void * Renderer::Lock_Buffer(RenderBuffer buffer, unsigned offset, unsigned size_bytes, RenderLockFlags flags)
{
    (void)buffer; (void)offset; (void)size_bytes; (void)flags;
    Report_Missing("buffers");
    return nullptr;
}

void Renderer::Unlock_Buffer(RenderBuffer buffer)
{
    (void)buffer;
}

void Renderer::Discard_Managed_Resources()
{
    // Direct3D 8 evicted managed resources from video memory here. Resources here keep
    // their memory copy and the driver manages video memory: nothing to free.
}

RenderSurface Renderer::Create_Surface(unsigned width, unsigned height, WW3DFormat format)
{
    (void)width; (void)height; (void)format;
    Report_Missing("surfaces");
    return nullptr;
}

RenderSurface Renderer::Create_Surface_From_File(const char * filename)
{
    (void)filename;
    Report_Missing("surfaces");
    return nullptr;
}

void Renderer::Add_Ref_Surface(RenderSurface surface)
{
    (void)surface;
}

void Renderer::Release_Surface(RenderSurface surface)
{
    (void)surface;
}

void Renderer::Get_Surface_Description(RenderSurface surface, unsigned & width, unsigned & height, WW3DFormat & format)
{
    (void)surface;
    Report_Missing("surfaces");
    width = 0;
    height = 0;
    format = WW3D_FORMAT_UNKNOWN;
}

void * Renderer::Lock_Surface(RenderSurface surface, const RenderRect * rect, RenderLockFlags flags, int * pitch)
{
    (void)surface; (void)rect; (void)flags;
    Report_Missing("surfaces");
    *pitch = 0;
    return nullptr;
}

void Renderer::Unlock_Surface(RenderSurface surface)
{
    (void)surface;
}

void Renderer::Copy_Surface_Rects(RenderSurface src, const RenderRect * rects, unsigned count,
    RenderSurface dst, const RenderPoint * points)
{
    (void)src; (void)rects; (void)count; (void)dst; (void)points;
    Report_Missing("surfaces");
}

void Renderer::Load_Surface(RenderSurface dst, const RenderRect & dst_rect,
    RenderSurface src, const RenderRect & src_rect, RenderSurfaceFilter filter)
{
    (void)dst; (void)dst_rect; (void)src; (void)src_rect; (void)filter;
    Report_Missing("surfaces");
}

RenderTexture Renderer::Create_Texture(unsigned width, unsigned height, WW3DFormat format, unsigned mip_level_count,
    RenderTexturePool pool, bool render_target)
{
    (void)width; (void)height; (void)format; (void)mip_level_count; (void)pool; (void)render_target;
    Report_Missing("textures");
    return nullptr;
}

RenderTexture Renderer::Create_Texture_From_Surface(RenderSurface surface, unsigned mip_level_count)
{
    (void)surface; (void)mip_level_count;
    Report_Missing("textures");
    return nullptr;
}

RenderTexture Renderer::Create_Depth_Texture(unsigned width, unsigned height, WW3DZFormat format,
    unsigned mip_level_count, RenderTexturePool pool)
{
    (void)width; (void)height; (void)format; (void)mip_level_count; (void)pool;
    Report_Missing("textures");
    return nullptr;
}

RenderTexture Renderer::Create_Cube_Texture(unsigned width, unsigned height, WW3DFormat format,
    unsigned mip_level_count, RenderTexturePool pool, bool render_target)
{
    (void)width; (void)height; (void)format; (void)mip_level_count; (void)pool; (void)render_target;
    Report_Missing("textures");
    return nullptr;
}

RenderTexture Renderer::Create_Volume_Texture(unsigned width, unsigned height, unsigned depth, WW3DFormat format,
    unsigned mip_level_count, RenderTexturePool pool)
{
    (void)width; (void)height; (void)depth; (void)format; (void)mip_level_count; (void)pool;
    Report_Missing("textures");
    return nullptr;
}

void Renderer::Add_Ref_Texture(RenderTexture texture)
{
    (void)texture;
}

void Renderer::Release_Texture(RenderTexture texture)
{
    (void)texture;
}

unsigned Renderer::Get_Texture_Level_Count(RenderTexture texture)
{
    (void)texture;
    Report_Missing("textures");
    return 0;
}

void Renderer::Get_Texture_Level_Description(RenderTexture texture, unsigned level, RenderTextureLevelDescription & desc)
{
    (void)texture; (void)level;
    Report_Missing("textures");
    desc.width = 0;
    desc.height = 0;
    desc.depth = 1;
    desc.format = WW3D_FORMAT_UNKNOWN;
    desc.depth_format = WW3D_ZFORMAT_UNKNOWN;
    desc.size_bytes = 0;
}

RenderSurface Renderer::Get_Texture_Surface(RenderTexture texture, unsigned level)
{
    (void)texture; (void)level;
    Report_Missing("textures");
    return nullptr;
}

void * Renderer::Lock_Texture_Level(RenderTexture texture, unsigned face, unsigned level, RenderLockFlags flags,
    int * pitch, int * slice_pitch)
{
    (void)texture; (void)face; (void)level; (void)flags;
    Report_Missing("textures");
    *pitch = 0;
    if (slice_pitch)
    {
        *slice_pitch = 0;
    }
    return nullptr;
}

void Renderer::Unlock_Texture_Level(RenderTexture texture, unsigned face, unsigned level)
{
    (void)texture; (void)face; (void)level;
}

void Renderer::Update_Texture(RenderTexture src, RenderTexture dst)
{
    (void)src; (void)dst;
    Report_Missing("textures");
}

void Renderer::Generate_Mip_Levels(RenderTexture texture)
{
    (void)texture;
    Report_Missing("textures");
}

void Renderer::Set_Texture_LOD(RenderTexture texture, unsigned lod)
{
    (void)texture; (void)lod;
    Report_Missing("textures");
}

unsigned Renderer::Get_Texture_Priority(RenderTexture texture)
{
    (void)texture;
    Report_Missing("textures");
    return 0;
}

unsigned Renderer::Set_Texture_Priority(RenderTexture texture, unsigned priority)
{
    (void)texture; (void)priority;
    Report_Missing("textures");
    return 0;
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
