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

// RHI.h
// Render Hardware Interface: the engine's only gateway to the GPU.
//
// Design rules:
//  - Modern, explicit model: immutable pipeline state objects instead of loose
//    render/texture-stage states. All fixed-function behaviour of the old
//    renderer is expressed through HLSL shaders bound by the material system.
//  - No backend types leak through this header. D3D11 is the backend today.
//  - 64-bit clean: sizes are explicit, no pointer/integer punning.
//  - Objects are owned by the caller through std::unique_ptr and must not
//    outlive the Device that created them.

#pragma once

#include <cstddef>
#include <cstdint>
#include <memory>
#include <span>
#include <string>
#include <vector>

namespace rhi
{

//-----------------------------------------------------------------------------
// Formats and flags
//-----------------------------------------------------------------------------

enum class Format : uint8_t
{
	Unknown,

	// Colour formats (texture and render target)
	R8G8B8A8_UNorm,
	B8G8R8A8_UNorm,
	B8G8R8X8_UNorm,
	B5G6R5_UNorm,
	B5G5R5A1_UNorm,
	B4G4R4A4_UNorm,
	A8_UNorm,
	R8_UNorm,     ///< Replaces D3D8 L8 (luminance); expanded to RGB in the shader.
	R8G8_UNorm,   ///< Replaces D3D8 A8L8; expanded in the shader.
	R8G8_SNorm,   ///< Signed two-channel data (D3D8 V8U8 is stored as RGBA16F, see Render/TextureFormat.h).
	BC1_UNorm,    ///< DXT1
	BC2_UNorm,    ///< DXT2/DXT3
	BC3_UNorm,    ///< DXT4/DXT5
	R16G16B16A16_Float,
	R32_Float,

	// Vertex attribute formats
	R32G32_Float,
	R32G32B32_Float,
	R32G32B32A32_Float,
	R8G8B8A8_UInt,
	B8G8R8A8_UNorm_Vertex, ///< D3DCOLOR packed vertex colour.

	// Index formats
	R16_UInt,
	R32_UInt,

	// Depth formats
	D24_UNorm_S8_UInt,
	D32_Float,

	Count
};

enum class BindFlags : uint32_t
{
	None            = 0,
	VertexBuffer    = 1u << 0,
	IndexBuffer     = 1u << 1,
	ConstantBuffer  = 1u << 2,
	ShaderResource  = 1u << 3,
	RenderTarget    = 1u << 4,
	DepthStencil    = 1u << 5,
};

constexpr BindFlags operator|(BindFlags a, BindFlags b) { return static_cast<BindFlags>(static_cast<uint32_t>(a) | static_cast<uint32_t>(b)); }
constexpr bool hasFlag(BindFlags value, BindFlags flag) { return (static_cast<uint32_t>(value) & static_cast<uint32_t>(flag)) != 0; }

enum class ResourceUsage : uint8_t
{
	Immutable, ///< Initialised once at creation, never changed.
	Default,   ///< GPU memory, updated occasionally via CommandContext::updateTexture/updateBuffer.
	Dynamic,   ///< Rewritten by the CPU every frame via map/unmap.
};

//-----------------------------------------------------------------------------
// Resources
//-----------------------------------------------------------------------------

struct BufferDesc
{
	uint32_t sizeBytes = 0;
	BindFlags bind = BindFlags::None;
	ResourceUsage usage = ResourceUsage::Default;
	const char* debugName = nullptr;
};

struct TextureDesc
{
	uint32_t width = 0;
	uint32_t height = 0;
	uint32_t mipLevels = 1; ///< 0 = full chain.
	Format format = Format::Unknown;
	BindFlags bind = BindFlags::ShaderResource;
	ResourceUsage usage = ResourceUsage::Default;
	uint32_t sampleCount = 1;
	/// B8G8R8A8_UNorm render targets only: the texture can be resolved in linear light
	/// (CommandContext::resolveGammaCorrect). It is drawn into and read as B8G8R8A8_UNorm.
	bool gammaResolve = false;
	const char* debugName = nullptr;
};

/// Initial contents of one mip level.
struct SubresourceData
{
	const void* data = nullptr;
	uint32_t rowPitch = 0; ///< Bytes per row (per block row for BC formats).
};

class Buffer
{
public:
	virtual ~Buffer() = default;
	virtual const BufferDesc& desc() const = 0;
};

class Texture
{
public:
	virtual ~Texture() = default;
	virtual const TextureDesc& desc() const = 0;
};

//-----------------------------------------------------------------------------
// Shaders and fixed pipeline state
//-----------------------------------------------------------------------------

enum class ShaderStage : uint8_t { Vertex, Pixel, Count };

/// Shaders are compiled from HLSL at build time; only bytecode reaches the RHI.
struct ShaderDesc
{
	ShaderStage stage = ShaderStage::Vertex;
	std::span<const uint8_t> bytecode;
	const char* debugName = nullptr;
};

class Shader
{
public:
	virtual ~Shader() = default;
	virtual ShaderStage stage() const = 0;
};

enum class BlendFactor : uint8_t
{
	Zero, One,
	SrcColor, InvSrcColor, SrcAlpha, InvSrcAlpha,
	DestColor, InvDestColor, DestAlpha, InvDestAlpha,
	SrcAlphaSaturate, Constant, InvConstant,
};

enum class BlendOp : uint8_t { Add, Subtract, ReverseSubtract, Min, Max };

enum class ColorWrite : uint8_t { None = 0, R = 1, G = 2, B = 4, A = 8, All = 15 };

struct BlendState
{
	bool enable = false;
	BlendFactor srcColor = BlendFactor::One;
	BlendFactor dstColor = BlendFactor::Zero;
	BlendOp colorOp = BlendOp::Add;
	BlendFactor srcAlpha = BlendFactor::One;
	BlendFactor dstAlpha = BlendFactor::Zero;
	BlendOp alphaOp = BlendOp::Add;
	ColorWrite writeMask = ColorWrite::All;
	bool secondTargetWritesAll = false; ///< the second target (setRenderTargets2) takes all channels, whatever writeMask says
};

enum class CompareFunc : uint8_t { Never, Less, Equal, LessEqual, Greater, NotEqual, GreaterEqual, Always };

enum class StencilOp : uint8_t { Keep, Zero, Replace, IncrementSaturate, DecrementSaturate, Invert, IncrementWrap, DecrementWrap };

struct StencilFace
{
	StencilOp fail = StencilOp::Keep;
	StencilOp depthFail = StencilOp::Keep;
	StencilOp pass = StencilOp::Keep;
	CompareFunc func = CompareFunc::Always;
};

struct DepthStencilState
{
	bool depthTest = true;
	bool depthWrite = true;
	CompareFunc depthFunc = CompareFunc::LessEqual;
	bool stencilEnable = false;
	uint8_t stencilReadMask = 0xFF;
	uint8_t stencilWriteMask = 0xFF;
	StencilFace front;
	StencilFace back;
};

enum class CullMode : uint8_t { None, Front, Back };
enum class FillMode : uint8_t { Solid, Wireframe };

struct RasterState
{
	CullMode cull = CullMode::Back;
	FillMode fill = FillMode::Solid;
	bool frontCounterClockwise = false;
	int32_t depthBias = 0;
	float slopeScaledDepthBias = 0.0f;
	bool scissor = false;
	bool depthClip = true;
	bool multisample = false;
};

enum class Topology : uint8_t { PointList, LineList, LineStrip, TriangleList, TriangleStrip };

struct VertexElement
{
	const char* semantic = nullptr; ///< HLSL semantic name, e.g. "POSITION".
	uint32_t semanticIndex = 0;
	Format format = Format::Unknown;
	uint32_t slot = 0;              ///< Vertex buffer slot.
	uint32_t offset = 0;            ///< Byte offset inside the vertex.
	bool perInstance = false;       ///< Advances once per instance (drawInstanced), not per vertex.
};

struct PipelineDesc
{
	const Shader* vertexShader = nullptr;
	const Shader* pixelShader = nullptr;
	std::span<const VertexElement> vertexLayout;
	BlendState blend;
	DepthStencilState depthStencil;
	RasterState raster;
	Topology topology = Topology::TriangleList;
	const char* debugName = nullptr;
};

class Pipeline
{
public:
	virtual ~Pipeline() = default;
};

enum class Filter : uint8_t { Point, Linear, Anisotropic };
enum class MipFilter : uint8_t { None, Point, Linear };
enum class AddressMode : uint8_t { Wrap, Clamp, Mirror, Border };

struct SamplerDesc
{
	Filter filter = Filter::Linear;      ///< minification (and magnification unless separateMag)
	bool separateMag = false;            ///< magnification uses magFilter (Direct3D 8 sets MIN/MAG apart)
	Filter magFilter = Filter::Linear;
	MipFilter mipFilter = MipFilter::Linear;
	AddressMode addressU = AddressMode::Wrap;
	AddressMode addressV = AddressMode::Wrap;
	AddressMode addressW = AddressMode::Wrap;
	uint32_t maxAnisotropy = 1;
	float mipLodBias = 0.0f;
	float minLod = 0.0f;                 ///< most detailed mip level sampled (Direct3D 8 SetLOD of a managed texture)
	float borderColor[4] = { 0.0f, 0.0f, 0.0f, 0.0f };
	/// A comparison sampler (SampleCmp, shadow maps): the texel is compared with the given
	/// value by compareFunc and the filter mixes the results (0 or 1).
	bool comparison = false;
	CompareFunc compareFunc = CompareFunc::LessEqual;
};

class Sampler
{
public:
	virtual ~Sampler() = default;
};

//-----------------------------------------------------------------------------
// Command recording
//-----------------------------------------------------------------------------

struct Viewport
{
	float x = 0.0f, y = 0.0f, width = 0.0f, height = 0.0f;
	float minDepth = 0.0f, maxDepth = 1.0f;
};

struct Rect
{
	int32_t left = 0, top = 0, right = 0, bottom = 0;
};

enum class MapMode : uint8_t
{
	WriteDiscard,     ///< Previous contents are thrown away (start of a new ring pass).
	WriteNoOverwrite, ///< Caller promises not to touch data the GPU may still read.
};

enum class ClearFlags : uint8_t { Depth = 1, Stencil = 2, DepthStencil = 3 };

class CommandContext
{
public:
	virtual ~CommandContext() = default;

	/// Binds colour/depth targets. nullptr colour = back buffer, nullptr depth = none.
	virtual void setRenderTargets(Texture* color, Texture* depth) = 0;
	/// Binds two colour targets (SV_Target0 and SV_Target1) of the same size and sample count;
	/// the pipeline's blend state applies to both. nullptr color = back buffer; second must
	/// not be nullptr.
	virtual void setRenderTargets2(Texture* color, Texture* second, Texture* depth) = 0;
	/// Binds only a depth target, no colour target (shadow maps).
	virtual void setDepthTarget(Texture* depth) = 0;
	virtual void clearColor(Texture* color, const float rgba[4]) = 0;
	virtual void clearDepthStencil(Texture* depth, ClearFlags flags, float depthValue, uint8_t stencilValue) = 0;

	virtual void setViewport(const Viewport& viewport) = 0;
	virtual void setScissor(const Rect& rect) = 0;

	virtual void setPipeline(const Pipeline* pipeline) = 0;
	virtual void setStencilRef(uint8_t ref) = 0;
	virtual void setBlendConstant(const float rgba[4]) = 0;

	virtual void setVertexBuffer(uint32_t slot, const Buffer* buffer, uint32_t stride, uint32_t offset) = 0;
	virtual void setIndexBuffer(const Buffer* buffer, Format format, uint32_t offset) = 0;
	virtual void setConstantBuffer(ShaderStage stage, uint32_t slot, const Buffer* buffer) = 0;
	virtual void setTexture(ShaderStage stage, uint32_t slot, const Texture* texture) = 0;
	virtual void setSampler(ShaderStage stage, uint32_t slot, const Sampler* sampler) = 0;

	virtual void draw(uint32_t vertexCount, uint32_t firstVertex) = 0;
	virtual void drawInstanced(uint32_t vertexCountPerInstance, uint32_t instanceCount, uint32_t firstVertex, uint32_t firstInstance) = 0;
	virtual void drawIndexed(uint32_t indexCount, uint32_t firstIndex, int32_t baseVertex) = 0;

	/// Only for ResourceUsage::Dynamic buffers.
	virtual void* map(Buffer* buffer, MapMode mode) = 0;
	virtual void unmap(Buffer* buffer) = 0;

	/// For ResourceUsage::Default resources. rect == nullptr updates the whole mip level.
	virtual void updateBuffer(Buffer* buffer, const void* data, uint32_t sizeBytes, uint32_t offset) = 0;
	virtual void updateTexture(Texture* texture, uint32_t mipLevel, const Rect* rect, const void* data, uint32_t rowPitch) = 0;

	/// Copies (and resolves, if multisampled) one colour texture into another of equal size.
	virtual void copyTexture(Texture* dst, const Texture* src) = 0;
	/// Resolves a multisampled texture made with gammaResolve into dst of equal size (nullptr =
	/// the back buffer), averaging the samples in linear light (sRGB) instead of in the stored
	/// values: "gamma-correct antialiasing", as the Direct3D 9 drivers of AMD resolve. False
	/// (and nothing resolved) if the device cannot resolve so.
	virtual bool resolveGammaCorrect(Texture* dst, const Texture* src) = 0;
	/// Copies a rectangle of mip level 0 of one colour texture to (dstX, dstY) in mip level 0
	/// of another of the same format, neither multisampled; nullptr = the back buffer,
	/// srcRect nullptr = all of src. The rectangle must lie inside both.
	virtual void copyTextureRegion(Texture* dst, uint32_t dstX, uint32_t dstY, const Texture* src, const Rect* srcRect) = 0;
};

//-----------------------------------------------------------------------------
// Device
//-----------------------------------------------------------------------------

struct DeviceDesc
{
	void* windowHandle = nullptr; ///< HWND
	uint32_t adapterIndex = 0;   ///< DXGI adapter (IDXGIFactory1::EnumAdapters1 order); 0 = the primary one.
	uint32_t width = 0;
	uint32_t height = 0;
	bool fullscreen = false;
	bool vsync = true;
	bool debugLayer = false;     ///< D3D11 validation messages (needs Graphics Tools installed).
};

struct AdapterInfo
{
	std::string name;
	uint64_t dedicatedVideoMemory = 0;
	uint32_t vendorId = 0;
	uint32_t deviceId = 0;
	uint64_t driverVersion = 0; ///< user mode driver version (a.b.c.d, 16 bits each, a highest)
};

/// RGBA8 copy of a rendered image, for screenshots and image comparison.
struct Image
{
	uint32_t width = 0;
	uint32_t height = 0;
	std::vector<uint8_t> rgba;
};

class Device
{
public:
	virtual ~Device() = default;

	virtual std::unique_ptr<Buffer> createBuffer(const BufferDesc& desc, const void* initialData = nullptr) = 0;
	virtual std::unique_ptr<Texture> createTexture(const TextureDesc& desc, std::span<const SubresourceData> initialData = {}) = 0;
	virtual std::unique_ptr<Shader> createShader(const ShaderDesc& desc) = 0;
	virtual std::unique_ptr<Pipeline> createPipeline(const PipelineDesc& desc) = 0;
	virtual std::unique_ptr<Sampler> createSampler(const SamplerDesc& desc) = 0;

	virtual CommandContext& context() = 0;

	virtual bool isFormatSupported(Format format, BindFlags bind) const = 0;
	/// Highest supported MSAA sample count (1, 2, 4, 8) for a render target or depth format, not above `wanted`.
	virtual uint32_t maxSampleCount(Format format, uint32_t wanted) const = 0;
	virtual const AdapterInfo& adapter() const = 0;

	virtual uint32_t backBufferWidth() const = 0;
	virtual uint32_t backBufferHeight() const = 0;
	virtual bool resize(uint32_t width, uint32_t height, bool fullscreen) = 0;
	virtual bool isFullscreen() const = 0;
	virtual void present() = 0;

	/// Reads back the current back buffer. Slow; for screenshots and tests only.
	virtual bool captureBackBuffer(Image& out) = 0;

	/// Reads one mip level of a (non-multisampled) texture in its own format, rows
	/// tightly packed (rowPitch(format, width) bytes); texture nullptr = the back buffer
	/// (B8G8R8A8, alpha as drawn). Waits for the GPU; for lock-for-read of render targets,
	/// screenshots and tests.
	virtual bool readTexture(const Texture* texture, uint32_t mipLevel, std::vector<uint8_t>& data) = 0;

	/// Last error from a failed create* call, for logging.
	virtual const std::string& lastError() const = 0;
};

/// Creates the D3D11 device. Returns nullptr and fills `error` on failure.
std::unique_ptr<Device> createD3D11Device(const DeviceDesc& desc, std::string* error);

/// Size in bytes of one row of `width` texels (or one row of 4x4 blocks for BC formats).
uint32_t rowPitch(Format format, uint32_t width);

/// Number of rows (block rows for BC formats) in a mip of the given height.
uint32_t rowCount(Format format, uint32_t height);

} // namespace rhi
