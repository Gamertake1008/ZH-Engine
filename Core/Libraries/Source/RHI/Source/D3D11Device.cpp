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

// D3D11Device.cpp
// Direct3D 11 backend of the RHI.

#include "RHI/RHI.h"

#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <d3d11.h>
#include <dxgi1_5.h>

#include <algorithm>
#include <array>
#include <cstdio>
#include <cstring>
#include <deque>
#include <unordered_map>

namespace rhi
{
namespace
{

//-----------------------------------------------------------------------------
// Small COM pointer (keeps the RHI free of WRL/ATL dependencies)
//-----------------------------------------------------------------------------

template <typename T>
class ComPtr
{
public:
	ComPtr() = default;
	ComPtr(const ComPtr& other) : m_ptr(other.m_ptr) { if (m_ptr) m_ptr->AddRef(); }
	ComPtr(ComPtr&& other) noexcept : m_ptr(other.m_ptr) { other.m_ptr = nullptr; }
	~ComPtr() { reset(); }
	ComPtr& operator=(const ComPtr& other) { if (this != &other) { reset(); m_ptr = other.m_ptr; if (m_ptr) m_ptr->AddRef(); } return *this; }
	ComPtr& operator=(ComPtr&& other) noexcept { if (this != &other) { reset(); m_ptr = other.m_ptr; other.m_ptr = nullptr; } return *this; }

	void reset() { if (m_ptr) { m_ptr->Release(); m_ptr = nullptr; } }
	T* get() const { return m_ptr; }
	T* operator->() const { return m_ptr; }
	T** put() { reset(); return &m_ptr; }
	explicit operator bool() const { return m_ptr != nullptr; }

	template <typename U>
	ComPtr<U> as() const
	{
		ComPtr<U> out;
		if (m_ptr)
			m_ptr->QueryInterface(__uuidof(U), reinterpret_cast<void**>(out.put()));
		return out;
	}

private:
	T* m_ptr = nullptr;
};

void setDebugName(ID3D11DeviceChild* object, const char* name)
{
	// WKPDID_D3DDebugObjectName, defined here to avoid linking dxguid.lib.
	static const GUID kDebugObjectName = { 0x429b8c22, 0x9188, 0x4b0c, { 0x87, 0x42, 0xac, 0xb0, 0xbf, 0x85, 0xc2, 0x00 } };
	if (object && name)
		object->SetPrivateData(kDebugObjectName, static_cast<UINT>(std::strlen(name)), name);
}

std::string hresultText(const char* what, HRESULT hr)
{
	char buffer[160];
	std::snprintf(buffer, sizeof(buffer), "%s failed (HRESULT 0x%08lX)", what, static_cast<unsigned long>(hr));
	return buffer;
}

//-----------------------------------------------------------------------------
// Enum translation
//-----------------------------------------------------------------------------

DXGI_FORMAT toDxgi(Format format)
{
	switch (format)
	{
	case Format::R8G8B8A8_UNorm:        return DXGI_FORMAT_R8G8B8A8_UNORM;
	case Format::B8G8R8A8_UNorm:        return DXGI_FORMAT_B8G8R8A8_UNORM;
	case Format::B8G8R8X8_UNorm:        return DXGI_FORMAT_B8G8R8X8_UNORM;
	case Format::B5G6R5_UNorm:          return DXGI_FORMAT_B5G6R5_UNORM;
	case Format::B5G5R5A1_UNorm:        return DXGI_FORMAT_B5G5R5A1_UNORM;
	case Format::B4G4R4A4_UNorm:        return DXGI_FORMAT_B4G4R4A4_UNORM;
	case Format::A8_UNorm:              return DXGI_FORMAT_A8_UNORM;
	case Format::R8_UNorm:              return DXGI_FORMAT_R8_UNORM;
	case Format::R8G8_UNorm:            return DXGI_FORMAT_R8G8_UNORM;
	case Format::R8G8_SNorm:            return DXGI_FORMAT_R8G8_SNORM;
	case Format::BC1_UNorm:             return DXGI_FORMAT_BC1_UNORM;
	case Format::BC2_UNorm:             return DXGI_FORMAT_BC2_UNORM;
	case Format::BC3_UNorm:             return DXGI_FORMAT_BC3_UNORM;
	case Format::R16G16B16A16_Float:    return DXGI_FORMAT_R16G16B16A16_FLOAT;
	case Format::R32_Float:             return DXGI_FORMAT_R32_FLOAT;
	case Format::R32G32_Float:          return DXGI_FORMAT_R32G32_FLOAT;
	case Format::R32G32B32_Float:       return DXGI_FORMAT_R32G32B32_FLOAT;
	case Format::R32G32B32A32_Float:    return DXGI_FORMAT_R32G32B32A32_FLOAT;
	case Format::R8G8B8A8_UInt:         return DXGI_FORMAT_R8G8B8A8_UINT;
	case Format::B8G8R8A8_UNorm_Vertex: return DXGI_FORMAT_B8G8R8A8_UNORM;
	case Format::R16_UInt:              return DXGI_FORMAT_R16_UINT;
	case Format::R32_UInt:              return DXGI_FORMAT_R32_UINT;
	case Format::D24_UNorm_S8_UInt:     return DXGI_FORMAT_D24_UNORM_S8_UINT;
	case Format::D32_Float:             return DXGI_FORMAT_D32_FLOAT;
	default:                            return DXGI_FORMAT_UNKNOWN;
	}
}

D3D11_BLEND toD3D(BlendFactor f)
{
	switch (f)
	{
	case BlendFactor::Zero:             return D3D11_BLEND_ZERO;
	case BlendFactor::One:              return D3D11_BLEND_ONE;
	case BlendFactor::SrcColor:         return D3D11_BLEND_SRC_COLOR;
	case BlendFactor::InvSrcColor:      return D3D11_BLEND_INV_SRC_COLOR;
	case BlendFactor::SrcAlpha:         return D3D11_BLEND_SRC_ALPHA;
	case BlendFactor::InvSrcAlpha:      return D3D11_BLEND_INV_SRC_ALPHA;
	case BlendFactor::DestColor:        return D3D11_BLEND_DEST_COLOR;
	case BlendFactor::InvDestColor:     return D3D11_BLEND_INV_DEST_COLOR;
	case BlendFactor::DestAlpha:        return D3D11_BLEND_DEST_ALPHA;
	case BlendFactor::InvDestAlpha:     return D3D11_BLEND_INV_DEST_ALPHA;
	case BlendFactor::SrcAlphaSaturate: return D3D11_BLEND_SRC_ALPHA_SAT;
	case BlendFactor::Constant:         return D3D11_BLEND_BLEND_FACTOR;
	case BlendFactor::InvConstant:      return D3D11_BLEND_INV_BLEND_FACTOR;
	}
	return D3D11_BLEND_ONE;
}

/// Alpha blend factors may not reference colour channels in D3D11.
D3D11_BLEND toD3DAlpha(BlendFactor f)
{
	switch (f)
	{
	case BlendFactor::SrcColor:     return D3D11_BLEND_SRC_ALPHA;
	case BlendFactor::InvSrcColor:  return D3D11_BLEND_INV_SRC_ALPHA;
	case BlendFactor::DestColor:    return D3D11_BLEND_DEST_ALPHA;
	case BlendFactor::InvDestColor: return D3D11_BLEND_INV_DEST_ALPHA;
	default:                        return toD3D(f);
	}
}

D3D11_BLEND_OP toD3D(BlendOp op)
{
	switch (op)
	{
	case BlendOp::Add:             return D3D11_BLEND_OP_ADD;
	case BlendOp::Subtract:        return D3D11_BLEND_OP_SUBTRACT;
	case BlendOp::ReverseSubtract: return D3D11_BLEND_OP_REV_SUBTRACT;
	case BlendOp::Min:             return D3D11_BLEND_OP_MIN;
	case BlendOp::Max:             return D3D11_BLEND_OP_MAX;
	}
	return D3D11_BLEND_OP_ADD;
}

D3D11_COMPARISON_FUNC toD3D(CompareFunc f)
{
	return static_cast<D3D11_COMPARISON_FUNC>(static_cast<int>(f) + 1); // Same order, D3D11 starts at 1.
}

D3D11_STENCIL_OP toD3D(StencilOp op)
{
	return static_cast<D3D11_STENCIL_OP>(static_cast<int>(op) + 1); // Same order, D3D11 starts at 1.
}

D3D11_PRIMITIVE_TOPOLOGY toD3D(Topology t)
{
	switch (t)
	{
	case Topology::PointList:     return D3D11_PRIMITIVE_TOPOLOGY_POINTLIST;
	case Topology::LineList:      return D3D11_PRIMITIVE_TOPOLOGY_LINELIST;
	case Topology::LineStrip:     return D3D11_PRIMITIVE_TOPOLOGY_LINESTRIP;
	case Topology::TriangleList:  return D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST;
	case Topology::TriangleStrip: return D3D11_PRIMITIVE_TOPOLOGY_TRIANGLESTRIP;
	}
	return D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST;
}

D3D11_TEXTURE_ADDRESS_MODE toD3D(AddressMode m)
{
	switch (m)
	{
	case AddressMode::Wrap:   return D3D11_TEXTURE_ADDRESS_WRAP;
	case AddressMode::Clamp:  return D3D11_TEXTURE_ADDRESS_CLAMP;
	case AddressMode::Mirror: return D3D11_TEXTURE_ADDRESS_MIRROR;
	case AddressMode::Border: return D3D11_TEXTURE_ADDRESS_BORDER;
	}
	return D3D11_TEXTURE_ADDRESS_WRAP;
}

D3D11_FILTER toD3D(Filter filter, MipFilter mip)
{
	if (filter == Filter::Anisotropic)
		return D3D11_FILTER_ANISOTROPIC;
	const bool linear = filter == Filter::Linear;
	const bool mipLinear = mip == MipFilter::Linear;
	if (linear)
		return mipLinear ? D3D11_FILTER_MIN_MAG_MIP_LINEAR : D3D11_FILTER_MIN_MAG_LINEAR_MIP_POINT;
	return mipLinear ? D3D11_FILTER_MIN_MAG_POINT_MIP_LINEAR : D3D11_FILTER_MIN_MAG_MIP_POINT;
}

UINT toD3DBind(BindFlags bind)
{
	UINT out = 0;
	if (hasFlag(bind, BindFlags::VertexBuffer))   out |= D3D11_BIND_VERTEX_BUFFER;
	if (hasFlag(bind, BindFlags::IndexBuffer))    out |= D3D11_BIND_INDEX_BUFFER;
	if (hasFlag(bind, BindFlags::ConstantBuffer)) out |= D3D11_BIND_CONSTANT_BUFFER;
	if (hasFlag(bind, BindFlags::ShaderResource)) out |= D3D11_BIND_SHADER_RESOURCE;
	if (hasFlag(bind, BindFlags::RenderTarget))   out |= D3D11_BIND_RENDER_TARGET;
	if (hasFlag(bind, BindFlags::DepthStencil))   out |= D3D11_BIND_DEPTH_STENCIL;
	return out;
}

void toD3DUsage(ResourceUsage usage, D3D11_USAGE& d3dUsage, UINT& cpuAccess)
{
	switch (usage)
	{
	case ResourceUsage::Immutable: d3dUsage = D3D11_USAGE_IMMUTABLE; cpuAccess = 0; break;
	case ResourceUsage::Default:   d3dUsage = D3D11_USAGE_DEFAULT;   cpuAccess = 0; break;
	case ResourceUsage::Dynamic:   d3dUsage = D3D11_USAGE_DYNAMIC;   cpuAccess = D3D11_CPU_ACCESS_WRITE; break;
	}
}

bool isBlockCompressed(Format f)
{
	return f == Format::BC1_UNorm || f == Format::BC2_UNorm || f == Format::BC3_UNorm;
}

//-----------------------------------------------------------------------------
// Resource classes
//-----------------------------------------------------------------------------

class D3D11Buffer final : public Buffer
{
public:
	D3D11Buffer(const BufferDesc& desc, ComPtr<ID3D11Buffer> buffer) : m_desc(desc), m_buffer(std::move(buffer)) { m_desc.debugName = nullptr; }
	const BufferDesc& desc() const override { return m_desc; }
	ID3D11Buffer* get() const { return m_buffer.get(); }

private:
	BufferDesc m_desc;
	ComPtr<ID3D11Buffer> m_buffer;
};

class D3D11Texture final : public Texture
{
public:
	D3D11Texture(const TextureDesc& desc, ComPtr<ID3D11Texture2D> texture) : m_desc(desc), m_texture(std::move(texture)) { m_desc.debugName = nullptr; }
	const TextureDesc& desc() const override { return m_desc; }

	ID3D11Texture2D* texture() const { return m_texture.get(); }
	ID3D11ShaderResourceView* srv() const { return m_srv.get(); }
	ID3D11RenderTargetView* rtv() const { return m_rtv.get(); }
	ID3D11DepthStencilView* dsv() const { return m_dsv.get(); }

	ComPtr<ID3D11ShaderResourceView> m_srv;
	ComPtr<ID3D11RenderTargetView> m_rtv;
	ComPtr<ID3D11DepthStencilView> m_dsv;

private:
	TextureDesc m_desc;
	ComPtr<ID3D11Texture2D> m_texture;
};

class D3D11Shader final : public Shader
{
public:
	D3D11Shader(ShaderStage stage, std::span<const uint8_t> bytecode) : m_stage(stage), m_bytecode(bytecode.begin(), bytecode.end()) {}
	ShaderStage stage() const override { return m_stage; }

	ComPtr<ID3D11VertexShader> m_vs;
	ComPtr<ID3D11PixelShader> m_ps;
	ShaderStage m_stage;
	std::vector<uint8_t> m_bytecode; ///< Kept for input layout creation.
};

class D3D11Pipeline final : public Pipeline
{
public:
	ComPtr<ID3D11VertexShader> vs;
	ComPtr<ID3D11PixelShader> ps;
	ComPtr<ID3D11InputLayout> inputLayout;
	ComPtr<ID3D11BlendState> blend;
	ComPtr<ID3D11DepthStencilState> depthStencil;
	ComPtr<ID3D11RasterizerState> raster;
	D3D11_PRIMITIVE_TOPOLOGY topology = D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST;
};

class D3D11Sampler final : public Sampler
{
public:
	ComPtr<ID3D11SamplerState> state;
};

//-----------------------------------------------------------------------------
// State object cache: D3D11 state objects are deduplicated by their description,
// so thousands of pipelines that share e.g. "alpha blend" share one object.
//-----------------------------------------------------------------------------

template <typename Desc>
struct DescKey
{
	Desc desc;
	bool operator==(const DescKey& o) const { return std::memcmp(&desc, &o.desc, sizeof(Desc)) == 0; }
};

template <typename Desc>
struct DescKeyHash
{
	size_t operator()(const DescKey<Desc>& k) const
	{
		// FNV-1a over the raw bytes. Descs are zero-initialised before filling, so padding is stable.
		const auto* bytes = reinterpret_cast<const uint8_t*>(&k.desc);
		size_t h = static_cast<size_t>(1469598103934665603ull);
		for (size_t i = 0; i < sizeof(Desc); ++i)
			h = (h ^ bytes[i]) * static_cast<size_t>(1099511628211ull);
		return h;
	}
};

//-----------------------------------------------------------------------------
// Device + immediate context
//-----------------------------------------------------------------------------

class D3D11Device final : public Device, public CommandContext
{
public:
	bool init(const DeviceDesc& desc, std::string* error);

	// Device
	std::unique_ptr<Buffer> createBuffer(const BufferDesc& desc, const void* initialData) override;
	std::unique_ptr<Texture> createTexture(const TextureDesc& desc, std::span<const SubresourceData> initialData) override;
	std::unique_ptr<Shader> createShader(const ShaderDesc& desc) override;
	std::unique_ptr<Pipeline> createPipeline(const PipelineDesc& desc) override;
	std::unique_ptr<Sampler> createSampler(const SamplerDesc& desc) override;
	CommandContext& context() override { return *this; }
	bool isFormatSupported(Format format, BindFlags bind) const override;
	uint32_t maxSampleCount(Format format, uint32_t wanted) const override;
	const AdapterInfo& adapter() const override { return m_adapter; }
	uint32_t backBufferWidth() const override { return m_width; }
	uint32_t backBufferHeight() const override { return m_height; }
	bool resize(uint32_t width, uint32_t height, bool fullscreen) override;
	bool isFullscreen() const override { return m_fullscreen; }
	void present() override;
	bool captureBackBuffer(Image& out) override;
	bool readTexture(const Texture* texture, uint32_t mipLevel, std::vector<uint8_t>& data) override;
	const std::string& lastError() const override { return m_lastError; }

	// CommandContext
	void setRenderTargets(Texture* color, Texture* depth) override;
	void setRenderTargets2(Texture* color, Texture* second, Texture* depth) override;
	void setDepthTarget(Texture* depth) override;
	void clearColor(Texture* color, const float rgba[4]) override;
	void clearDepthStencil(Texture* depth, ClearFlags flags, float depthValue, uint8_t stencilValue) override;
	void setViewport(const Viewport& viewport) override;
	void setScissor(const Rect& rect) override;
	void setPipeline(const Pipeline* pipeline) override;
	void setStencilRef(uint8_t ref) override;
	void setBlendConstant(const float rgba[4]) override;
	void setVertexBuffer(uint32_t slot, const Buffer* buffer, uint32_t stride, uint32_t offset) override;
	void setIndexBuffer(const Buffer* buffer, Format format, uint32_t offset) override;
	void setConstantBuffer(ShaderStage stage, uint32_t slot, const Buffer* buffer) override;
	void setTexture(ShaderStage stage, uint32_t slot, const Texture* texture) override;
	void setSampler(ShaderStage stage, uint32_t slot, const Sampler* sampler) override;
	void draw(uint32_t vertexCount, uint32_t firstVertex) override;
	void drawInstanced(uint32_t vertexCountPerInstance, uint32_t instanceCount, uint32_t firstVertex, uint32_t firstInstance) override;
	void drawIndexed(uint32_t indexCount, uint32_t firstIndex, int32_t baseVertex) override;
	void* map(Buffer* buffer, MapMode mode) override;
	void unmap(Buffer* buffer) override;
	void updateBuffer(Buffer* buffer, const void* data, uint32_t sizeBytes, uint32_t offset) override;
	void updateTexture(Texture* texture, uint32_t mipLevel, const Rect* rect, const void* data, uint32_t rowPitch) override;
	void copyTexture(Texture* dst, const Texture* src) override;
	bool resolveGammaCorrect(Texture* dst, const Texture* src) override;
	void copyTextureRegion(Texture* dst, uint32_t dstX, uint32_t dstY, const Texture* src, const Rect* srcRect) override;

private:
	bool createBackBufferViews();
	bool fail(std::string message) { m_lastError = std::move(message); return false; }
	void applyOutputMergerState();
	void trackUpload(uint64_t bytes);

	ID3D11BlendState* cachedBlendState(const BlendState& state);
	ID3D11DepthStencilState* cachedDepthStencilState(const DepthStencilState& state);
	ID3D11RasterizerState* cachedRasterState(const RasterState& state);

	ComPtr<ID3D11Device> m_device;
	ComPtr<ID3D11DeviceContext> m_context;
	ComPtr<IDXGISwapChain1> m_swapChain;
	std::unique_ptr<D3D11Texture> m_backBuffer;
	HWND m_window = nullptr;
	uint32_t m_width = 0;
	uint32_t m_height = 0;
	bool m_vsync = true;
	bool m_fullscreen = false;
	LONG_PTR m_windowedStyle = 0;
	RECT m_windowedRect = {};
	bool m_tearingSupported = false;
	// resolveGammaCorrect: the typeless single-sample texture resolved into before the copy.
	ComPtr<ID3D11Texture2D> m_gammaResolveTemp;
	uint32_t m_gammaResolveWidth = 0;
	uint32_t m_gammaResolveHeight = 0;
	AdapterInfo m_adapter;
	std::string m_lastError;

	// Upload memory in flight (trackUpload): one event query per kUploadFenceBytes.
	std::deque<ComPtr<ID3D11Query>> m_uploadFences;
	uint64_t m_uploadBytesSinceFence = 0;

	// Output merger state (D3D11 sets these together, the RHI sets them separately).
	const D3D11Pipeline* m_pipeline = nullptr;
	uint8_t m_stencilRef = 0;
	float m_blendConstant[4] = { 1.0f, 1.0f, 1.0f, 1.0f };

	std::unordered_map<DescKey<D3D11_BLEND_DESC>, ComPtr<ID3D11BlendState>, DescKeyHash<D3D11_BLEND_DESC>> m_blendCache;
	std::unordered_map<DescKey<D3D11_DEPTH_STENCIL_DESC>, ComPtr<ID3D11DepthStencilState>, DescKeyHash<D3D11_DEPTH_STENCIL_DESC>> m_depthCache;
	std::unordered_map<DescKey<D3D11_RASTERIZER_DESC>, ComPtr<ID3D11RasterizerState>, DescKeyHash<D3D11_RASTERIZER_DESC>> m_rasterCache;
};

bool D3D11Device::init(const DeviceDesc& desc, std::string* error)
{
	m_window = static_cast<HWND>(desc.windowHandle);
	m_width = desc.width;
	m_height = desc.height;
	m_vsync = desc.vsync;

	ComPtr<IDXGIFactory2> factory;
	HRESULT hr = CreateDXGIFactory1(__uuidof(IDXGIFactory2), reinterpret_cast<void**>(factory.put()));
	if (FAILED(hr))
	{
		if (error) *error = hresultText("CreateDXGIFactory1", hr);
		return false;
	}

	// Tearing (needed for uncapped frame rates with vsync off on flip-model swap chains).
	if (auto factory5 = factory.as<IDXGIFactory5>())
	{
		BOOL allow = FALSE;
		if (SUCCEEDED(factory5->CheckFeatureSupport(DXGI_FEATURE_PRESENT_ALLOW_TEARING, &allow, sizeof(allow))))
			m_tearingSupported = allow != FALSE;
	}

	UINT flags = D3D11_CREATE_DEVICE_BGRA_SUPPORT;
	if (desc.debugLayer)
		flags |= D3D11_CREATE_DEVICE_DEBUG;

	ComPtr<IDXGIAdapter1> chosenAdapter;
	hr = factory->EnumAdapters1(desc.adapterIndex, chosenAdapter.put());
	if (FAILED(hr))
	{
		if (error) *error = hresultText("IDXGIFactory1::EnumAdapters1", hr);
		return false;
	}

	const D3D_FEATURE_LEVEL levels[] = { D3D_FEATURE_LEVEL_11_1, D3D_FEATURE_LEVEL_11_0 };
	D3D_FEATURE_LEVEL obtained = {};
	// An explicit adapter needs D3D_DRIVER_TYPE_UNKNOWN.
	hr = D3D11CreateDevice(chosenAdapter.get(), D3D_DRIVER_TYPE_UNKNOWN, nullptr, flags, levels, static_cast<UINT>(std::size(levels)),
		D3D11_SDK_VERSION, m_device.put(), &obtained, m_context.put());
	if (FAILED(hr) && desc.debugLayer)
	{
		// Graphics Tools (debug layer) not installed: retry without.
		flags &= ~D3D11_CREATE_DEVICE_DEBUG;
		hr = D3D11CreateDevice(chosenAdapter.get(), D3D_DRIVER_TYPE_UNKNOWN, nullptr, flags, levels, static_cast<UINT>(std::size(levels)),
			D3D11_SDK_VERSION, m_device.put(), &obtained, m_context.put());
	}
	if (FAILED(hr))
	{
		if (error) *error = hresultText("D3D11CreateDevice (feature level 11.0 required)", hr);
		return false;
	}

	// Adapter information, from the adapter the device actually runs on.
	if (auto dxgiDevice = m_device.as<IDXGIDevice>())
	{
		ComPtr<IDXGIAdapter> adapter;
		if (SUCCEEDED(dxgiDevice->GetAdapter(adapter.put())))
		{
			DXGI_ADAPTER_DESC ad = {};
			adapter->GetDesc(&ad);
			char name[256] = {};
			WideCharToMultiByte(CP_UTF8, 0, ad.Description, -1, name, sizeof(name) - 1, nullptr, nullptr);
			m_adapter.name = name;
			m_adapter.dedicatedVideoMemory = ad.DedicatedVideoMemory;
			m_adapter.vendorId = ad.VendorId;
			m_adapter.deviceId = ad.DeviceId;
			LARGE_INTEGER umd = {};
			if (SUCCEEDED(adapter->CheckInterfaceSupport(__uuidof(IDXGIDevice), &umd)))
				m_adapter.driverVersion = static_cast<uint64_t>(umd.QuadPart);
		}
	}

	DXGI_SWAP_CHAIN_DESC1 sc = {};
	sc.Width = m_width;
	sc.Height = m_height;
	sc.Format = DXGI_FORMAT_B8G8R8A8_UNORM;
	sc.SampleDesc.Count = 1;
	sc.BufferUsage = DXGI_USAGE_RENDER_TARGET_OUTPUT;
	sc.BufferCount = 2;
	sc.SwapEffect = DXGI_SWAP_EFFECT_FLIP_DISCARD;
	sc.Scaling = DXGI_SCALING_STRETCH;
	sc.AlphaMode = DXGI_ALPHA_MODE_IGNORE;
	sc.Flags = m_tearingSupported ? DXGI_SWAP_CHAIN_FLAG_ALLOW_TEARING : 0;

	hr = factory->CreateSwapChainForHwnd(m_device.get(), m_window, &sc, nullptr, nullptr, m_swapChain.put());
	if (FAILED(hr))
	{
		if (error) *error = hresultText("CreateSwapChainForHwnd", hr);
		return false;
	}
	// The engine handles Alt+Enter itself.
	factory->MakeWindowAssociation(m_window, DXGI_MWA_NO_ALT_ENTER);

	if (!createBackBufferViews())
	{
		if (error) *error = m_lastError;
		return false;
	}

	if (desc.fullscreen && !resize(m_width, m_height, true))
	{
		if (error) *error = m_lastError;
		return false;
	}
	return true;
}

bool D3D11Device::createBackBufferViews()
{
	ComPtr<ID3D11Texture2D> buffer;
	HRESULT hr = m_swapChain->GetBuffer(0, __uuidof(ID3D11Texture2D), reinterpret_cast<void**>(buffer.put()));
	if (FAILED(hr))
		return fail(hresultText("IDXGISwapChain::GetBuffer", hr));

	TextureDesc td;
	td.width = m_width;
	td.height = m_height;
	td.format = Format::B8G8R8A8_UNorm;
	td.bind = BindFlags::RenderTarget;
	m_backBuffer = std::make_unique<D3D11Texture>(td, buffer);

	hr = m_device->CreateRenderTargetView(buffer.get(), nullptr, m_backBuffer->m_rtv.put());
	if (FAILED(hr))
		return fail(hresultText("CreateRenderTargetView (back buffer)", hr));
	setDebugName(m_backBuffer->m_rtv.get(), "BackBuffer");
	return true;
}

bool D3D11Device::resize(uint32_t width, uint32_t height, bool fullscreen)
{
	m_context->OMSetRenderTargets(0, nullptr, nullptr);
	m_context->ClearState();
	m_pipeline = nullptr;
	m_backBuffer.reset();
	m_context->Flush();

	// Fullscreen is borderless: the window covers its monitor and the flip-model swap
	// chain gets independent flip from the compositor (same latency as exclusive mode,
	// instant Alt+Tab, no mode switch). A back buffer smaller than the monitor is scaled.
	if (fullscreen != m_fullscreen)
	{
		if (fullscreen)
		{
			m_windowedStyle = GetWindowLongPtrA(m_window, GWL_STYLE);
			GetWindowRect(m_window, &m_windowedRect);
			MONITORINFO mi = { sizeof(mi) };
			GetMonitorInfoA(MonitorFromWindow(m_window, MONITOR_DEFAULTTONEAREST), &mi);
			SetWindowLongPtrA(m_window, GWL_STYLE, (m_windowedStyle & ~static_cast<LONG_PTR>(WS_OVERLAPPEDWINDOW)) | WS_POPUP);
			SetWindowPos(m_window, HWND_TOP, mi.rcMonitor.left, mi.rcMonitor.top,
				mi.rcMonitor.right - mi.rcMonitor.left, mi.rcMonitor.bottom - mi.rcMonitor.top, SWP_FRAMECHANGED | SWP_SHOWWINDOW);
		}
		else
		{
			SetWindowLongPtrA(m_window, GWL_STYLE, m_windowedStyle);
			SetWindowPos(m_window, nullptr, m_windowedRect.left, m_windowedRect.top,
				m_windowedRect.right - m_windowedRect.left, m_windowedRect.bottom - m_windowedRect.top,
				SWP_FRAMECHANGED | SWP_NOZORDER | SWP_SHOWWINDOW);
		}
		m_fullscreen = fullscreen;
	}

	HRESULT hr = m_swapChain->ResizeBuffers(0, width, height, DXGI_FORMAT_UNKNOWN,
		m_tearingSupported ? DXGI_SWAP_CHAIN_FLAG_ALLOW_TEARING : 0);
	if (FAILED(hr))
		return fail(hresultText("ResizeBuffers", hr));

	m_width = width;
	m_height = height;
	return createBackBufferViews();
}

void D3D11Device::present()
{
	UINT flags = 0;
	if (!m_vsync && m_tearingSupported)
		flags |= DXGI_PRESENT_ALLOW_TEARING;
	// The flip model unbinds the back buffer from the pipeline at Present. The targets bound
	// before stay bound afterwards, so the next frame draws on without binding them again.
	ID3D11RenderTargetView* rtv = nullptr;
	ID3D11DepthStencilView* dsv = nullptr;
	m_context->OMGetRenderTargets(1, &rtv, &dsv);
	m_swapChain->Present(m_vsync ? 1 : 0, flags);
	m_context->OMSetRenderTargets(rtv ? 1 : 0, rtv ? &rtv : nullptr, dsv);
	if (rtv)
		rtv->Release();
	if (dsv)
		dsv->Release();
}

bool D3D11Device::isFormatSupported(Format format, BindFlags bind) const
{
	UINT support = 0;
	if (FAILED(m_device->CheckFormatSupport(toDxgi(format), &support)))
		return false;
	if (hasFlag(bind, BindFlags::ShaderResource) && !(support & D3D11_FORMAT_SUPPORT_TEXTURE2D)) return false;
	if (hasFlag(bind, BindFlags::RenderTarget) && !(support & D3D11_FORMAT_SUPPORT_RENDER_TARGET)) return false;
	if (hasFlag(bind, BindFlags::DepthStencil) && !(support & D3D11_FORMAT_SUPPORT_DEPTH_STENCIL)) return false;
	if (hasFlag(bind, BindFlags::VertexBuffer) && !(support & D3D11_FORMAT_SUPPORT_IA_VERTEX_BUFFER)) return false;
	return true;
}

uint32_t D3D11Device::maxSampleCount(Format format, uint32_t wanted) const
{
	for (uint32_t count = std::min(wanted, 8u); count > 1; count /= 2)
	{
		UINT quality = 0;
		if (SUCCEEDED(m_device->CheckMultisampleQualityLevels(toDxgi(format), count, &quality)) && quality > 0)
			return count;
	}
	return 1;
}

std::unique_ptr<Buffer> D3D11Device::createBuffer(const BufferDesc& desc, const void* initialData)
{
	D3D11_BUFFER_DESC bd = {};
	bd.ByteWidth = desc.sizeBytes;
	if (hasFlag(desc.bind, BindFlags::ConstantBuffer))
		bd.ByteWidth = (desc.sizeBytes + 15u) & ~15u; // Constant buffers are sized in 16-byte registers.
	bd.BindFlags = toD3DBind(desc.bind);
	toD3DUsage(desc.usage, bd.Usage, bd.CPUAccessFlags);

	D3D11_SUBRESOURCE_DATA init = {};
	init.pSysMem = initialData;

	ComPtr<ID3D11Buffer> buffer;
	HRESULT hr = m_device->CreateBuffer(&bd, initialData ? &init : nullptr, buffer.put());
	if (FAILED(hr))
	{
		fail(hresultText("CreateBuffer", hr));
		return nullptr;
	}
	if (initialData)
		trackUpload(bd.ByteWidth);
	setDebugName(buffer.get(), desc.debugName);
	return std::make_unique<D3D11Buffer>(desc, std::move(buffer));
}

std::unique_ptr<Texture> D3D11Device::createTexture(const TextureDesc& desc, std::span<const SubresourceData> initialData)
{
	D3D11_TEXTURE2D_DESC td = {};
	td.Width = desc.width;
	td.Height = desc.height;
	td.MipLevels = desc.mipLevels;
	td.ArraySize = 1;
	td.Format = toDxgi(desc.format);
	td.SampleDesc.Count = std::max(1u, desc.sampleCount);
	td.BindFlags = toD3DBind(desc.bind);
	toD3DUsage(desc.usage, td.Usage, td.CPUAccessFlags);

	if (td.Format == DXGI_FORMAT_UNKNOWN)
	{
		fail("createTexture: unsupported format");
		return nullptr;
	}
	// gammaResolve: stored typeless, so it can also be resolved as sRGB; the views stay UNORM.
	const DXGI_FORMAT viewFormat = td.Format;
	if (desc.gammaResolve)
	{
		if (desc.format != Format::B8G8R8A8_UNorm)
		{
			fail("createTexture: gammaResolve needs B8G8R8A8_UNorm");
			return nullptr;
		}
		td.Format = DXGI_FORMAT_B8G8R8A8_TYPELESS;
	}
	const bool multisampled = td.SampleDesc.Count > 1;
	// A D24S8 texture that shaders read (the copy of the depth buffer for soft particles):
	// stored typeless, read as R24 depth, as a depth target D24S8.
	const bool readableDepth = desc.format == Format::D24_UNorm_S8_UInt && hasFlag(desc.bind, BindFlags::ShaderResource);
	if (readableDepth)
		td.Format = DXGI_FORMAT_R24G8_TYPELESS;

	std::vector<D3D11_SUBRESOURCE_DATA> init;
	for (const SubresourceData& s : initialData)
		init.push_back({ s.data, s.rowPitch, 0 });

	if (!init.empty() && init.size() != (desc.mipLevels == 0 ? 0u : desc.mipLevels))
	{
		fail("createTexture: initial data must cover every mip level");
		return nullptr;
	}

	ComPtr<ID3D11Texture2D> texture;
	HRESULT hr = m_device->CreateTexture2D(&td, init.empty() ? nullptr : init.data(), texture.put());
	if (FAILED(hr))
	{
		fail(hresultText("CreateTexture2D", hr));
		return nullptr;
	}
	uint64_t initialBytes = 0;
	for (size_t level = 0; level < init.size(); ++level)
		initialBytes += uint64_t(init[level].SysMemPitch) * rowCount(desc.format, std::max(1u, desc.height >> level));
	trackUpload(initialBytes);
	setDebugName(texture.get(), desc.debugName);

	// Record the real mip count (mipLevels == 0 requests the full chain).
	D3D11_TEXTURE2D_DESC created = {};
	texture->GetDesc(&created);
	TextureDesc finalDesc = desc;
	finalDesc.mipLevels = created.MipLevels;

	auto out = std::make_unique<D3D11Texture>(finalDesc, texture);
	if (hasFlag(desc.bind, BindFlags::ShaderResource))
	{
		D3D11_SHADER_RESOURCE_VIEW_DESC vd = {};
		vd.Format = readableDepth ? DXGI_FORMAT_R24_UNORM_X8_TYPELESS : viewFormat;
		vd.ViewDimension = multisampled ? D3D11_SRV_DIMENSION_TEXTURE2DMS : D3D11_SRV_DIMENSION_TEXTURE2D;
		vd.Texture2D.MipLevels = UINT(-1);
		hr = m_device->CreateShaderResourceView(texture.get(), (desc.gammaResolve || readableDepth) ? &vd : nullptr, out->m_srv.put());
		if (FAILED(hr)) { fail(hresultText("CreateShaderResourceView", hr)); return nullptr; }
	}
	if (hasFlag(desc.bind, BindFlags::RenderTarget))
	{
		D3D11_RENDER_TARGET_VIEW_DESC vd = {};
		vd.Format = viewFormat;
		vd.ViewDimension = multisampled ? D3D11_RTV_DIMENSION_TEXTURE2DMS : D3D11_RTV_DIMENSION_TEXTURE2D;
		hr = m_device->CreateRenderTargetView(texture.get(), desc.gammaResolve ? &vd : nullptr, out->m_rtv.put());
		if (FAILED(hr)) { fail(hresultText("CreateRenderTargetView", hr)); return nullptr; }
	}
	if (hasFlag(desc.bind, BindFlags::DepthStencil))
	{
		D3D11_DEPTH_STENCIL_VIEW_DESC dd = {};
		dd.Format = DXGI_FORMAT_D24_UNORM_S8_UINT;
		dd.ViewDimension = multisampled ? D3D11_DSV_DIMENSION_TEXTURE2DMS : D3D11_DSV_DIMENSION_TEXTURE2D;
		hr = m_device->CreateDepthStencilView(texture.get(), readableDepth ? &dd : nullptr, out->m_dsv.put());
		if (FAILED(hr)) { fail(hresultText("CreateDepthStencilView", hr)); return nullptr; }
	}
	return out;
}

std::unique_ptr<Shader> D3D11Device::createShader(const ShaderDesc& desc)
{
	auto shader = std::make_unique<D3D11Shader>(desc.stage, desc.bytecode);
	HRESULT hr = E_INVALIDARG;
	if (desc.stage == ShaderStage::Vertex)
	{
		hr = m_device->CreateVertexShader(desc.bytecode.data(), desc.bytecode.size(), nullptr, shader->m_vs.put());
		setDebugName(shader->m_vs.get(), desc.debugName);
	}
	else if (desc.stage == ShaderStage::Pixel)
	{
		hr = m_device->CreatePixelShader(desc.bytecode.data(), desc.bytecode.size(), nullptr, shader->m_ps.put());
		setDebugName(shader->m_ps.get(), desc.debugName);
	}
	if (FAILED(hr))
	{
		fail(hresultText(desc.stage == ShaderStage::Vertex ? "CreateVertexShader" : "CreatePixelShader", hr));
		return nullptr;
	}
	return shader;
}

ID3D11BlendState* D3D11Device::cachedBlendState(const BlendState& s)
{
	DescKey<D3D11_BLEND_DESC> key;
	std::memset(&key.desc, 0, sizeof(key.desc));
	D3D11_RENDER_TARGET_BLEND_DESC& rt = key.desc.RenderTarget[0];
	rt.BlendEnable = s.enable ? TRUE : FALSE;
	rt.SrcBlend = toD3D(s.srcColor);
	rt.DestBlend = toD3D(s.dstColor);
	rt.BlendOp = toD3D(s.colorOp);
	rt.SrcBlendAlpha = toD3DAlpha(s.srcAlpha);
	rt.DestBlendAlpha = toD3DAlpha(s.dstAlpha);
	rt.BlendOpAlpha = toD3D(s.alphaOp);
	rt.RenderTargetWriteMask = static_cast<UINT8>(s.writeMask);
	if (s.secondTargetWritesAll)
	{
		key.desc.IndependentBlendEnable = TRUE;
		key.desc.RenderTarget[1] = rt;
		key.desc.RenderTarget[1].RenderTargetWriteMask = D3D11_COLOR_WRITE_ENABLE_ALL;
	}

	auto it = m_blendCache.find(key);
	if (it != m_blendCache.end())
		return it->second.get();
	ComPtr<ID3D11BlendState> state;
	if (FAILED(m_device->CreateBlendState(&key.desc, state.put())))
		return nullptr;
	return m_blendCache.emplace(key, std::move(state)).first->second.get();
}

ID3D11DepthStencilState* D3D11Device::cachedDepthStencilState(const DepthStencilState& s)
{
	DescKey<D3D11_DEPTH_STENCIL_DESC> key;
	std::memset(&key.desc, 0, sizeof(key.desc));
	D3D11_DEPTH_STENCIL_DESC& d = key.desc;
	d.DepthEnable = s.depthTest ? TRUE : FALSE;
	d.DepthWriteMask = s.depthWrite ? D3D11_DEPTH_WRITE_MASK_ALL : D3D11_DEPTH_WRITE_MASK_ZERO;
	d.DepthFunc = toD3D(s.depthFunc);
	d.StencilEnable = s.stencilEnable ? TRUE : FALSE;
	d.StencilReadMask = s.stencilReadMask;
	d.StencilWriteMask = s.stencilWriteMask;
	d.FrontFace = { toD3D(s.front.fail), toD3D(s.front.depthFail), toD3D(s.front.pass), toD3D(s.front.func) };
	d.BackFace = { toD3D(s.back.fail), toD3D(s.back.depthFail), toD3D(s.back.pass), toD3D(s.back.func) };

	auto it = m_depthCache.find(key);
	if (it != m_depthCache.end())
		return it->second.get();
	ComPtr<ID3D11DepthStencilState> state;
	if (FAILED(m_device->CreateDepthStencilState(&key.desc, state.put())))
		return nullptr;
	return m_depthCache.emplace(key, std::move(state)).first->second.get();
}

ID3D11RasterizerState* D3D11Device::cachedRasterState(const RasterState& s)
{
	DescKey<D3D11_RASTERIZER_DESC> key;
	std::memset(&key.desc, 0, sizeof(key.desc));
	D3D11_RASTERIZER_DESC& r = key.desc;
	r.FillMode = s.fill == FillMode::Wireframe ? D3D11_FILL_WIREFRAME : D3D11_FILL_SOLID;
	r.CullMode = s.cull == CullMode::None ? D3D11_CULL_NONE : (s.cull == CullMode::Front ? D3D11_CULL_FRONT : D3D11_CULL_BACK);
	r.FrontCounterClockwise = s.frontCounterClockwise ? TRUE : FALSE;
	r.DepthBias = s.depthBias;
	r.SlopeScaledDepthBias = s.slopeScaledDepthBias;
	r.DepthClipEnable = s.depthClip ? TRUE : FALSE;
	r.ScissorEnable = s.scissor ? TRUE : FALSE;
	r.MultisampleEnable = s.multisample ? TRUE : FALSE;

	auto it = m_rasterCache.find(key);
	if (it != m_rasterCache.end())
		return it->second.get();
	ComPtr<ID3D11RasterizerState> state;
	if (FAILED(m_device->CreateRasterizerState(&key.desc, state.put())))
		return nullptr;
	return m_rasterCache.emplace(key, std::move(state)).first->second.get();
}

std::unique_ptr<Pipeline> D3D11Device::createPipeline(const PipelineDesc& desc)
{
	const auto* vs = static_cast<const D3D11Shader*>(desc.vertexShader);
	const auto* ps = static_cast<const D3D11Shader*>(desc.pixelShader);
	if (!vs || vs->stage() != ShaderStage::Vertex || (ps && ps->stage() != ShaderStage::Pixel))
	{
		fail("createPipeline: needs a vertex shader and an optional pixel shader");
		return nullptr;
	}

	auto pipeline = std::make_unique<D3D11Pipeline>();
	pipeline->vs = vs->m_vs;
	if (ps)
		pipeline->ps = ps->m_ps;
	pipeline->topology = toD3D(desc.topology);

	if (!desc.vertexLayout.empty())
	{
		std::vector<D3D11_INPUT_ELEMENT_DESC> elements;
		elements.reserve(desc.vertexLayout.size());
		for (const VertexElement& e : desc.vertexLayout)
		{
			D3D11_INPUT_ELEMENT_DESC d = {};
			d.SemanticName = e.semantic;
			d.SemanticIndex = e.semanticIndex;
			d.Format = toDxgi(e.format);
			d.InputSlot = e.slot;
			d.AlignedByteOffset = e.offset;
			d.InputSlotClass = e.perInstance ? D3D11_INPUT_PER_INSTANCE_DATA : D3D11_INPUT_PER_VERTEX_DATA;
			d.InstanceDataStepRate = e.perInstance ? 1 : 0;
			elements.push_back(d);
		}
		HRESULT hr = m_device->CreateInputLayout(elements.data(), static_cast<UINT>(elements.size()),
			vs->m_bytecode.data(), vs->m_bytecode.size(), pipeline->inputLayout.put());
		if (FAILED(hr))
		{
			fail(hresultText("CreateInputLayout (vertex layout does not match the vertex shader)", hr));
			return nullptr;
		}
	}

	ID3D11BlendState* blend = cachedBlendState(desc.blend);
	ID3D11DepthStencilState* depth = cachedDepthStencilState(desc.depthStencil);
	ID3D11RasterizerState* raster = cachedRasterState(desc.raster);
	if (!blend || !depth || !raster)
	{
		fail("createPipeline: invalid blend/depth/raster state");
		return nullptr;
	}
	blend->AddRef();  *pipeline->blend.put() = blend;
	depth->AddRef();  *pipeline->depthStencil.put() = depth;
	raster->AddRef(); *pipeline->raster.put() = raster;
	return pipeline;
}

std::unique_ptr<Sampler> D3D11Device::createSampler(const SamplerDesc& desc)
{
	D3D11_SAMPLER_DESC sd = {};
	sd.Filter = toD3D(desc.filter, desc.mipFilter);
	if (desc.separateMag && desc.filter != Filter::Anisotropic && desc.magFilter != desc.filter)
	{
		const auto type = [](Filter f) { return f == Filter::Point ? D3D11_FILTER_TYPE_POINT : D3D11_FILTER_TYPE_LINEAR; };
		sd.Filter = D3D11_ENCODE_BASIC_FILTER(type(desc.filter), type(desc.magFilter),
			desc.mipFilter == MipFilter::Linear ? D3D11_FILTER_TYPE_LINEAR : D3D11_FILTER_TYPE_POINT, D3D11_FILTER_REDUCTION_TYPE_STANDARD);
	}
	sd.AddressU = toD3D(desc.addressU);
	sd.AddressV = toD3D(desc.addressV);
	sd.AddressW = toD3D(desc.addressW);
	sd.MipLODBias = desc.mipLodBias;
	sd.MaxAnisotropy = std::clamp(desc.maxAnisotropy, 1u, 16u);
	sd.ComparisonFunc = D3D11_COMPARISON_NEVER;
	if (desc.comparison)
	{
		// The comparison filters: the basic filter with the comparison reduction.
		sd.Filter = static_cast<D3D11_FILTER>(sd.Filter | (D3D11_FILTER_REDUCTION_TYPE_COMPARISON << D3D11_FILTER_REDUCTION_TYPE_SHIFT));
		sd.ComparisonFunc = toD3D(desc.compareFunc);
	}
	std::memcpy(sd.BorderColor, desc.borderColor, sizeof(sd.BorderColor));
	sd.MinLOD = desc.minLod;
	// No mip filter: the first level only (minLod, 0 unless a level was chosen). Not MaxLOD =
	// MinLOD: Direct3D 11 decides between the min and the mag filter on the clamped LOD, so it
	// would always magnify. 0.25 more still rounds to that level with point mip selection,
	// and minification keeps the min filter as in D3D8.
	sd.MaxLOD = desc.mipFilter == MipFilter::None ? desc.minLod + 0.25f : D3D11_FLOAT32_MAX;

	auto sampler = std::make_unique<D3D11Sampler>();
	HRESULT hr = m_device->CreateSamplerState(&sd, sampler->state.put());
	if (FAILED(hr))
	{
		fail(hresultText("CreateSamplerState", hr));
		return nullptr;
	}
	return sampler;
}

bool D3D11Device::captureBackBuffer(Image& out)
{
	if (!m_backBuffer)
		return false;

	D3D11_TEXTURE2D_DESC td = {};
	m_backBuffer->texture()->GetDesc(&td);
	td.BindFlags = 0;
	td.MiscFlags = 0;
	td.Usage = D3D11_USAGE_STAGING;
	td.CPUAccessFlags = D3D11_CPU_ACCESS_READ;

	ComPtr<ID3D11Texture2D> staging;
	if (FAILED(m_device->CreateTexture2D(&td, nullptr, staging.put())))
		return false;
	m_context->CopyResource(staging.get(), m_backBuffer->texture());

	D3D11_MAPPED_SUBRESOURCE mapped = {};
	if (FAILED(m_context->Map(staging.get(), 0, D3D11_MAP_READ, 0, &mapped)))
		return false;

	out.width = td.Width;
	out.height = td.Height;
	out.rgba.resize(static_cast<size_t>(td.Width) * td.Height * 4);
	for (uint32_t y = 0; y < td.Height; ++y)
	{
		const uint8_t* src = static_cast<const uint8_t*>(mapped.pData) + static_cast<size_t>(y) * mapped.RowPitch;
		uint8_t* dst = out.rgba.data() + static_cast<size_t>(y) * td.Width * 4;
		for (uint32_t x = 0; x < td.Width; ++x)
		{
			dst[x * 4 + 0] = src[x * 4 + 2]; // BGRA -> RGBA
			dst[x * 4 + 1] = src[x * 4 + 1];
			dst[x * 4 + 2] = src[x * 4 + 0];
			dst[x * 4 + 3] = 255;
		}
	}
	m_context->Unmap(staging.get(), 0);
	return true;
}

bool D3D11Device::readTexture(const Texture* texture, uint32_t mipLevel, std::vector<uint8_t>& data)
{
	const auto* t = texture ? static_cast<const D3D11Texture*>(texture) : m_backBuffer.get();
	if (!t || t->desc().sampleCount > 1 || mipLevel >= t->desc().mipLevels)
	{
		fail("readTexture: invalid texture or mip level");
		return false;
	}
	const TextureDesc& desc = t->desc();
	const uint32_t width = std::max(1u, desc.width >> mipLevel);
	const uint32_t height = std::max(1u, desc.height >> mipLevel);

	// The staging texture has the whole chain: a level of a block-compressed texture
	// smaller than 4x4 cannot be the top level of a texture of its own.
	D3D11_TEXTURE2D_DESC td = {};
	td.Width = desc.width;
	td.Height = desc.height;
	td.MipLevels = desc.mipLevels;
	td.ArraySize = 1;
	td.Format = toDxgi(desc.format);
	td.SampleDesc.Count = 1;
	td.Usage = D3D11_USAGE_STAGING;
	td.CPUAccessFlags = D3D11_CPU_ACCESS_READ;
	ComPtr<ID3D11Texture2D> staging;
	HRESULT hr = m_device->CreateTexture2D(&td, nullptr, staging.put());
	if (FAILED(hr))
	{
		fail(hresultText("readTexture: CreateTexture2D", hr));
		return false;
	}
	const UINT subresource = D3D11CalcSubresource(mipLevel, 0, desc.mipLevels);
	m_context->CopySubresourceRegion(staging.get(), subresource, 0, 0, 0, t->texture(), subresource, nullptr);

	D3D11_MAPPED_SUBRESOURCE mapped = {};
	hr = m_context->Map(staging.get(), subresource, D3D11_MAP_READ, 0, &mapped);
	if (FAILED(hr))
	{
		fail(hresultText("readTexture: Map", hr));
		return false;
	}
	const uint32_t pitch = rowPitch(desc.format, width);
	const uint32_t rows = rowCount(desc.format, height);
	data.resize(size_t(pitch) * rows);
	for (uint32_t y = 0; y < rows; ++y)
		std::memcpy(data.data() + size_t(y) * pitch, static_cast<const uint8_t*>(mapped.pData) + size_t(y) * mapped.RowPitch, pitch);
	m_context->Unmap(staging.get(), subresource);
	return true;
}

//-----------------------------------------------------------------------------
// Command context
//-----------------------------------------------------------------------------

void D3D11Device::setRenderTargets(Texture* color, Texture* depth)
{
	auto* c = color ? static_cast<D3D11Texture*>(color) : m_backBuffer.get();
	auto* d = static_cast<D3D11Texture*>(depth);
	ID3D11RenderTargetView* rtv = c ? c->rtv() : nullptr;
	m_context->OMSetRenderTargets(rtv ? 1 : 0, rtv ? &rtv : nullptr, d ? d->dsv() : nullptr);
}

void D3D11Device::setRenderTargets2(Texture* color, Texture* second, Texture* depth)
{
	auto* c = color ? static_cast<D3D11Texture*>(color) : m_backBuffer.get();
	auto* s = static_cast<D3D11Texture*>(second);
	auto* d = static_cast<D3D11Texture*>(depth);
	ID3D11RenderTargetView* rtv[2] = { c ? c->rtv() : nullptr, s ? s->rtv() : nullptr };
	m_context->OMSetRenderTargets(2, rtv, d ? d->dsv() : nullptr);
}

void D3D11Device::setDepthTarget(Texture* depth)
{
	auto* d = static_cast<D3D11Texture*>(depth);
	m_context->OMSetRenderTargets(0, nullptr, d ? d->dsv() : nullptr);
}

void D3D11Device::clearColor(Texture* color, const float rgba[4])
{
	auto* c = color ? static_cast<D3D11Texture*>(color) : m_backBuffer.get();
	if (c && c->rtv())
		m_context->ClearRenderTargetView(c->rtv(), rgba);
}

void D3D11Device::clearDepthStencil(Texture* depth, ClearFlags flags, float depthValue, uint8_t stencilValue)
{
	auto* d = static_cast<D3D11Texture*>(depth);
	if (!d || !d->dsv())
		return;
	UINT f = 0;
	if (static_cast<uint8_t>(flags) & static_cast<uint8_t>(ClearFlags::Depth)) f |= D3D11_CLEAR_DEPTH;
	if (static_cast<uint8_t>(flags) & static_cast<uint8_t>(ClearFlags::Stencil)) f |= D3D11_CLEAR_STENCIL;
	m_context->ClearDepthStencilView(d->dsv(), f, depthValue, stencilValue);
}

void D3D11Device::setViewport(const Viewport& v)
{
	D3D11_VIEWPORT vp = { v.x, v.y, v.width, v.height, v.minDepth, v.maxDepth };
	m_context->RSSetViewports(1, &vp);
}

void D3D11Device::setScissor(const Rect& r)
{
	D3D11_RECT rect = { r.left, r.top, r.right, r.bottom };
	m_context->RSSetScissorRects(1, &rect);
}

void D3D11Device::applyOutputMergerState()
{
	if (!m_pipeline)
		return;
	m_context->OMSetBlendState(m_pipeline->blend.get(), m_blendConstant, 0xFFFFFFFFu);
	m_context->OMSetDepthStencilState(m_pipeline->depthStencil.get(), m_stencilRef);
}

void D3D11Device::setPipeline(const Pipeline* pipeline)
{
	const auto* p = static_cast<const D3D11Pipeline*>(pipeline);
	if (p == m_pipeline)
		return;
	m_pipeline = p;
	if (!p)
		return;
	m_context->IASetInputLayout(p->inputLayout.get());
	m_context->IASetPrimitiveTopology(p->topology);
	m_context->VSSetShader(p->vs.get(), nullptr, 0);
	m_context->PSSetShader(p->ps.get(), nullptr, 0);
	m_context->RSSetState(p->raster.get());
	applyOutputMergerState();
}

void D3D11Device::setStencilRef(uint8_t ref)
{
	m_stencilRef = ref;
	applyOutputMergerState();
}

void D3D11Device::setBlendConstant(const float rgba[4])
{
	std::memcpy(m_blendConstant, rgba, sizeof(m_blendConstant));
	applyOutputMergerState();
}

void D3D11Device::setVertexBuffer(uint32_t slot, const Buffer* buffer, uint32_t stride, uint32_t offset)
{
	ID3D11Buffer* b = buffer ? static_cast<const D3D11Buffer*>(buffer)->get() : nullptr;
	m_context->IASetVertexBuffers(slot, 1, &b, &stride, &offset);
}

void D3D11Device::setIndexBuffer(const Buffer* buffer, Format format, uint32_t offset)
{
	ID3D11Buffer* b = buffer ? static_cast<const D3D11Buffer*>(buffer)->get() : nullptr;
	m_context->IASetIndexBuffer(b, toDxgi(format), offset);
}

void D3D11Device::setConstantBuffer(ShaderStage stage, uint32_t slot, const Buffer* buffer)
{
	ID3D11Buffer* b = buffer ? static_cast<const D3D11Buffer*>(buffer)->get() : nullptr;
	if (stage == ShaderStage::Vertex)
		m_context->VSSetConstantBuffers(slot, 1, &b);
	else
		m_context->PSSetConstantBuffers(slot, 1, &b);
}

void D3D11Device::setTexture(ShaderStage stage, uint32_t slot, const Texture* texture)
{
	ID3D11ShaderResourceView* srv = texture ? static_cast<const D3D11Texture*>(texture)->srv() : nullptr;
	if (stage == ShaderStage::Vertex)
		m_context->VSSetShaderResources(slot, 1, &srv);
	else
		m_context->PSSetShaderResources(slot, 1, &srv);
}

void D3D11Device::setSampler(ShaderStage stage, uint32_t slot, const Sampler* sampler)
{
	ID3D11SamplerState* s = sampler ? static_cast<const D3D11Sampler*>(sampler)->state.get() : nullptr;
	if (stage == ShaderStage::Vertex)
		m_context->VSSetSamplers(slot, 1, &s);
	else
		m_context->PSSetSamplers(slot, 1, &s);
}

void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)
{
	m_context->Draw(vertexCount, firstVertex);
}

void D3D11Device::drawInstanced(uint32_t vertexCountPerInstance, uint32_t instanceCount, uint32_t firstVertex, uint32_t firstInstance)
{
	m_context->DrawInstanced(vertexCountPerInstance, instanceCount, firstVertex, firstInstance);
}

void D3D11Device::drawIndexed(uint32_t indexCount, uint32_t firstIndex, int32_t baseVertex)
{
	m_context->DrawIndexed(indexCount, firstIndex, baseVertex);
}

void* D3D11Device::map(Buffer* buffer, MapMode mode)
{
	auto* b = static_cast<D3D11Buffer*>(buffer);
	if (!b || b->desc().usage != ResourceUsage::Dynamic)
		return nullptr;
	D3D11_MAPPED_SUBRESOURCE mapped = {};
	const D3D11_MAP d3dMode = mode == MapMode::WriteDiscard ? D3D11_MAP_WRITE_DISCARD : D3D11_MAP_WRITE_NO_OVERWRITE;
	if (FAILED(m_context->Map(b->get(), 0, d3dMode, 0, &mapped)))
		return nullptr;
	return mapped.pData;
}

void D3D11Device::unmap(Buffer* buffer)
{
	if (auto* b = static_cast<D3D11Buffer*>(buffer))
		m_context->Unmap(b->get(), 0);
}

void D3D11Device::updateBuffer(Buffer* buffer, const void* data, uint32_t sizeBytes, uint32_t offset)
{
	auto* b = static_cast<D3D11Buffer*>(buffer);
	if (!b || b->desc().usage != ResourceUsage::Default)
		return;
	if (hasFlag(b->desc().bind, BindFlags::ConstantBuffer))
	{
		m_context->UpdateSubresource(b->get(), 0, nullptr, data, 0, 0); // Constant buffers update whole.
		return;
	}
	D3D11_BOX box = { offset, 0, 0, offset + sizeBytes, 1, 1 };
	m_context->UpdateSubresource(b->get(), 0, &box, data, 0, 0);
	trackUpload(sizeBytes);
}

void D3D11Device::updateTexture(Texture* texture, uint32_t mipLevel, const Rect* rect, const void* data, uint32_t pitch)
{
	auto* t = static_cast<D3D11Texture*>(texture);
	if (!t || t->desc().usage != ResourceUsage::Default)
		return;
	const UINT subresource = D3D11CalcSubresource(mipLevel, 0, t->desc().mipLevels);
	if (rect)
	{
		D3D11_BOX box = { static_cast<UINT>(rect->left), static_cast<UINT>(rect->top), 0,
			static_cast<UINT>(rect->right), static_cast<UINT>(rect->bottom), 1 };
		m_context->UpdateSubresource(t->texture(), subresource, &box, data, pitch, 0);
		trackUpload(uint64_t(pitch) * rowCount(t->desc().format, uint32_t(rect->bottom - rect->top)));
	}
	else
	{
		m_context->UpdateSubresource(t->texture(), subresource, nullptr, data, pitch, 0);
		trackUpload(uint64_t(pitch) * rowCount(t->desc().format, std::max(1u, t->desc().height >> mipLevel)));
	}
}

/// UpdateSubresource and initial data go through upload memory that the driver keeps
/// in the process until the GPU has copied the data. Loading a map uploads several
/// hundred MB with almost no GPU work in between; the AMD driver then held over 1 GB
/// of write-combined memory (tournament-city: 1.4 GB private against 355 MB with
/// Direct3D 8), and the 32-bit game ran out of address space. So after every
/// kUploadFenceBytes an event query marks the uploads, and with more than
/// kUploadFencesInFlight marks open the oldest is waited for. A normal frame uploads
/// far less and never waits.
void D3D11Device::trackUpload(uint64_t bytes)
{
	constexpr uint64_t kUploadFenceBytes = 32ull << 20;
	constexpr size_t kUploadFencesInFlight = 2;

	m_uploadBytesSinceFence += bytes;
	if (m_uploadBytesSinceFence < kUploadFenceBytes)
		return;
	m_uploadBytesSinceFence = 0;

	while (!m_uploadFences.empty()
		&& m_context->GetData(m_uploadFences.front().get(), nullptr, 0, D3D11_ASYNC_GETDATA_DONOTFLUSH) == S_OK)
		m_uploadFences.pop_front();

	const D3D11_QUERY_DESC qd = { D3D11_QUERY_EVENT, 0 };
	ComPtr<ID3D11Query> fence;
	if (FAILED(m_device->CreateQuery(&qd, fence.put())))
		return;
	m_context->End(fence.get());
	m_context->Flush();
	m_uploadFences.push_back(std::move(fence));

	while (m_uploadFences.size() > kUploadFencesInFlight)
	{
		HRESULT hr;
		while ((hr = m_context->GetData(m_uploadFences.front().get(), nullptr, 0, 0)) == S_FALSE)
			SwitchToThread();
		m_uploadFences.pop_front(); // S_OK, or an error (device removed): nothing left to wait for
	}
}

void D3D11Device::copyTexture(Texture* dst, const Texture* src)
{
	auto* d = dst ? static_cast<D3D11Texture*>(dst) : m_backBuffer.get();
	const auto* s = static_cast<const D3D11Texture*>(src);
	if (!d || !s)
		return;
	if (s->desc().sampleCount > 1 && d->desc().sampleCount <= 1)
		m_context->ResolveSubresource(d->texture(), 0, s->texture(), 0, toDxgi(s->desc().format));
	else
		m_context->CopyResource(d->texture(), s->texture());
}

bool D3D11Device::resolveGammaCorrect(Texture* dst, const Texture* src)
{
	auto* d = dst ? static_cast<D3D11Texture*>(dst) : m_backBuffer.get();
	const auto* s = static_cast<const D3D11Texture*>(src);
	if (!d || !s || !s->desc().gammaResolve || s->desc().sampleCount <= 1
		|| d->desc().width != s->desc().width || d->desc().height != s->desc().height)
		return fail("resolveGammaCorrect: needs a multisampled gammaResolve texture and a target of its size");
	UINT support = 0;
	if (FAILED(m_device->CheckFormatSupport(DXGI_FORMAT_B8G8R8A8_UNORM_SRGB, &support))
		|| !(support & D3D11_FORMAT_SUPPORT_MULTISAMPLE_RESOLVE))
		return fail("resolveGammaCorrect: the device cannot resolve B8G8R8A8 as sRGB");
	// The target may be typed UNORM (the back buffer): resolve into a typeless texture of the
	// same family and copy that, a plain copy of the bits.
	if (!m_gammaResolveTemp || m_gammaResolveWidth != s->desc().width || m_gammaResolveHeight != s->desc().height)
	{
		m_gammaResolveTemp.reset();
		D3D11_TEXTURE2D_DESC td = {};
		td.Width = s->desc().width;
		td.Height = s->desc().height;
		td.MipLevels = 1;
		td.ArraySize = 1;
		td.Format = DXGI_FORMAT_B8G8R8A8_TYPELESS;
		td.SampleDesc.Count = 1;
		td.Usage = D3D11_USAGE_DEFAULT;
		HRESULT hr = m_device->CreateTexture2D(&td, nullptr, m_gammaResolveTemp.put());
		if (FAILED(hr))
			return fail(hresultText("CreateTexture2D (gamma resolve)", hr));
		setDebugName(m_gammaResolveTemp.get(), "GammaResolve");
		m_gammaResolveWidth = td.Width;
		m_gammaResolveHeight = td.Height;
	}
	m_context->ResolveSubresource(m_gammaResolveTemp.get(), 0, s->texture(), 0, DXGI_FORMAT_B8G8R8A8_UNORM_SRGB);
	m_context->CopyResource(d->texture(), m_gammaResolveTemp.get());
	return true;
}

void D3D11Device::copyTextureRegion(Texture* dst, uint32_t dstX, uint32_t dstY, const Texture* src, const Rect* srcRect)
{
	auto* d = dst ? static_cast<D3D11Texture*>(dst) : m_backBuffer.get();
	const auto* s = src ? static_cast<const D3D11Texture*>(src) : m_backBuffer.get();
	if (!d || !s || d->desc().sampleCount > 1 || s->desc().sampleCount > 1)
		return;
	D3D11_BOX box = { 0, 0, 0, s->desc().width, s->desc().height, 1 };
	if (srcRect)
		box = { UINT(srcRect->left), UINT(srcRect->top), 0, UINT(srcRect->right), UINT(srcRect->bottom), 1 };
	if (box.left >= box.right || box.top >= box.bottom || box.right > s->desc().width || box.bottom > s->desc().height
		|| dstX + (box.right - box.left) > d->desc().width || dstY + (box.bottom - box.top) > d->desc().height)
		return;
	m_context->CopySubresourceRegion(d->texture(), 0, dstX, dstY, 0, s->texture(), 0, &box);
}

} // namespace

//-----------------------------------------------------------------------------
// Public functions
//-----------------------------------------------------------------------------

std::unique_ptr<Device> createD3D11Device(const DeviceDesc& desc, std::string* error)
{
	auto device = std::make_unique<D3D11Device>();
	if (!device->init(desc, error))
		return nullptr;
	return device;
}

uint32_t rowPitch(Format format, uint32_t width)
{
	switch (format)
	{
	case Format::BC1_UNorm:
		return std::max(1u, (width + 3) / 4) * 8;
	case Format::BC2_UNorm:
	case Format::BC3_UNorm:
		return std::max(1u, (width + 3) / 4) * 16;
	case Format::A8_UNorm:
	case Format::R8_UNorm:
		return width;
	case Format::B5G6R5_UNorm:
	case Format::B5G5R5A1_UNorm:
	case Format::B4G4R4A4_UNorm:
	case Format::R8G8_UNorm:
	case Format::R8G8_SNorm:
	case Format::R16_UInt:
		return width * 2;
	case Format::R16G16B16A16_Float:
	case Format::R32G32_Float:
		return width * 8;
	case Format::R32G32B32_Float:
		return width * 12;
	case Format::R32G32B32A32_Float:
		return width * 16;
	default:
		return width * 4;
	}
}

uint32_t rowCount(Format format, uint32_t height)
{
	return isBlockCompressed(format) ? std::max(1u, (height + 3) / 4) : height;
}

} // namespace rhi
