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

// Device8.h
// IDirect3DDevice8 on Direct3D 11. The device keeps the whole Direct3D 8 state the way
// Direct3D 8 does (render states, texture stage states, transforms, lights, material,
// textures, streams, shaders) and answers the Get methods from it.
//
// The frame is drawn into a colour texture of its own (B8G8R8A8 = the A8R8G8B8 back
// buffer, multisampled if the present parameters ask for it) with a D24S8 depth buffer;
// Present copies (resolves) it into the swap chain. So the back buffer stays readable
// (screenshots) and multisampling works with the flip-model swap chain.
//
// So far: resources, state, back/depth buffer, render targets, Present/Reset, Clear.
// Drawing follows (Plan/DirectX11.md in the vault).

#pragma once

#include "Objects8.h"

#include "RHI/RHI.h"
#include "Render/TextureFormat.h"

#include <map>
#include <vector>

namespace d3d8on11
{

class Direct3D8;

class Device8 final : public IDirect3DDevice8
{
public:
	/// Resources only, on a device someone else owns (createResourceDevice).
	explicit Device8(rhi::Device& device);
	/// A full device (IDirect3D8::CreateDevice): owns the Direct3D 11 device and its frame buffers.
	Device8(Direct3D8* d3d, std::unique_ptr<rhi::Device> device, const D3DPRESENT_PARAMETERS& pp,
		const D3DDEVICE_CREATION_PARAMETERS& creation);
	/// False if the frame buffers could not be made (check after constructing a full device).
	bool valid() const { return m_valid; }

	rhi::Device& rhiDevice() const { return m_device; }
	const render::TextureFormatSupport& formatSupport() const { return m_support; }
	/// Reads what has been drawn into a back buffer surface, as A8R8G8B8 rows.
	bool readBackBuffer(Surface8& surface, std::vector<uint8_t>& out);

	// IUnknown
	STDMETHOD(QueryInterface)(REFIID, void** object) override;
	STDMETHOD_(ULONG, AddRef)() override { return ++m_refs; }
	STDMETHOD_(ULONG, Release)() override;

	// Device
	STDMETHOD(TestCooperativeLevel)() override;
	STDMETHOD_(UINT, GetAvailableTextureMem)() override;
	STDMETHOD(ResourceManagerDiscardBytes)(DWORD) override { return D3D_OK; }
	STDMETHOD(GetDirect3D)(IDirect3D8** d3d) override;
	STDMETHOD(GetDeviceCaps)(D3DCAPS8* caps) override;
	STDMETHOD(GetDisplayMode)(D3DDISPLAYMODE* mode) override;
	STDMETHOD(GetCreationParameters)(D3DDEVICE_CREATION_PARAMETERS* parameters) override;
	STDMETHOD(SetCursorProperties)(UINT, UINT, IDirect3DSurface8*) override;
	STDMETHOD_(void, SetCursorPosition)(UINT, UINT, DWORD) override;
	STDMETHOD_(BOOL, ShowCursor)(BOOL show) override;
	STDMETHOD(CreateAdditionalSwapChain)(D3DPRESENT_PARAMETERS*, IDirect3DSwapChain8**) override;
	STDMETHOD(Reset)(D3DPRESENT_PARAMETERS*) override;
	STDMETHOD(Present)(CONST RECT*, CONST RECT*, HWND, CONST RGNDATA*) override;
	STDMETHOD(GetBackBuffer)(UINT, D3DBACKBUFFER_TYPE, IDirect3DSurface8**) override;
	STDMETHOD(GetRasterStatus)(D3DRASTER_STATUS*) override { return D3DERR_INVALIDCALL; }
	STDMETHOD_(void, SetGammaRamp)(DWORD, CONST D3DGAMMARAMP* ramp) override;
	STDMETHOD_(void, GetGammaRamp)(D3DGAMMARAMP* ramp) override;

	// Resources
	STDMETHOD(CreateTexture)(UINT width, UINT height, UINT levels, DWORD usage, D3DFORMAT format, D3DPOOL pool,
		IDirect3DTexture8** texture) override;
	STDMETHOD(CreateVolumeTexture)(UINT width, UINT height, UINT depth, UINT levels, DWORD usage, D3DFORMAT format,
		D3DPOOL pool, IDirect3DVolumeTexture8** texture) override;
	STDMETHOD(CreateCubeTexture)(UINT edge, UINT levels, DWORD usage, D3DFORMAT format, D3DPOOL pool,
		IDirect3DCubeTexture8** texture) override;
	STDMETHOD(CreateVertexBuffer)(UINT length, DWORD usage, DWORD fvf, D3DPOOL pool, IDirect3DVertexBuffer8** buffer) override;
	STDMETHOD(CreateIndexBuffer)(UINT length, DWORD usage, D3DFORMAT format, D3DPOOL pool, IDirect3DIndexBuffer8** buffer) override;
	STDMETHOD(CreateRenderTarget)(UINT, UINT, D3DFORMAT, D3DMULTISAMPLE_TYPE, BOOL, IDirect3DSurface8**) override;
	STDMETHOD(CreateDepthStencilSurface)(UINT, UINT, D3DFORMAT, D3DMULTISAMPLE_TYPE, IDirect3DSurface8**) override;
	STDMETHOD(CreateImageSurface)(UINT width, UINT height, D3DFORMAT format, IDirect3DSurface8** surface) override;
	STDMETHOD(CopyRects)(IDirect3DSurface8* src, CONST RECT* rects, UINT count, IDirect3DSurface8* dst, CONST POINT* points) override;
	STDMETHOD(UpdateTexture)(IDirect3DBaseTexture8* src, IDirect3DBaseTexture8* dst) override;
	STDMETHOD(GetFrontBuffer)(IDirect3DSurface8*) override;
	STDMETHOD(SetRenderTarget)(IDirect3DSurface8* target, IDirect3DSurface8* depth) override;
	STDMETHOD(GetRenderTarget)(IDirect3DSurface8** target) override;
	STDMETHOD(GetDepthStencilSurface)(IDirect3DSurface8** depth) override;

	// Frame
	STDMETHOD(BeginScene)() override;
	STDMETHOD(EndScene)() override;
	STDMETHOD(Clear)(DWORD count, CONST D3DRECT* rects, DWORD flags, D3DCOLOR color, float z, DWORD stencil) override;

	// State
	STDMETHOD(SetTransform)(D3DTRANSFORMSTATETYPE state, CONST D3DMATRIX* matrix) override;
	STDMETHOD(GetTransform)(D3DTRANSFORMSTATETYPE state, D3DMATRIX* matrix) override;
	STDMETHOD(MultiplyTransform)(D3DTRANSFORMSTATETYPE, CONST D3DMATRIX*) override;
	STDMETHOD(SetViewport)(CONST D3DVIEWPORT8* viewport) override;
	STDMETHOD(GetViewport)(D3DVIEWPORT8* viewport) override;
	STDMETHOD(SetMaterial)(CONST D3DMATERIAL8* material) override;
	STDMETHOD(GetMaterial)(D3DMATERIAL8* material) override;
	STDMETHOD(SetLight)(DWORD index, CONST D3DLIGHT8* light) override;
	STDMETHOD(GetLight)(DWORD index, D3DLIGHT8* light) override;
	STDMETHOD(LightEnable)(DWORD index, BOOL enable) override;
	STDMETHOD(GetLightEnable)(DWORD index, BOOL* enable) override;
	STDMETHOD(SetClipPlane)(DWORD index, CONST float* plane) override;
	STDMETHOD(GetClipPlane)(DWORD index, float* plane) override;
	STDMETHOD(SetRenderState)(D3DRENDERSTATETYPE state, DWORD value) override;
	STDMETHOD(GetRenderState)(D3DRENDERSTATETYPE state, DWORD* value) override;
	STDMETHOD(BeginStateBlock)() override { return D3DERR_INVALIDCALL; }
	STDMETHOD(EndStateBlock)(DWORD*) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(ApplyStateBlock)(DWORD) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(CaptureStateBlock)(DWORD) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(DeleteStateBlock)(DWORD) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(CreateStateBlock)(D3DSTATEBLOCKTYPE, DWORD*) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(SetClipStatus)(CONST D3DCLIPSTATUS8*) override { return D3D_OK; }
	STDMETHOD(GetClipStatus)(D3DCLIPSTATUS8*) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(GetTexture)(DWORD stage, IDirect3DBaseTexture8** texture) override;
	STDMETHOD(SetTexture)(DWORD stage, IDirect3DBaseTexture8* texture) override;
	STDMETHOD(GetTextureStageState)(DWORD stage, D3DTEXTURESTAGESTATETYPE type, DWORD* value) override;
	STDMETHOD(SetTextureStageState)(DWORD stage, D3DTEXTURESTAGESTATETYPE type, DWORD value) override;
	STDMETHOD(ValidateDevice)(DWORD* passes) override;
	STDMETHOD(GetInfo)(DWORD, void*, DWORD) override { return S_FALSE; }
	STDMETHOD(SetPaletteEntries)(UINT, CONST PALETTEENTRY*) override { return D3D_OK; }
	STDMETHOD(GetPaletteEntries)(UINT, PALETTEENTRY*) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(SetCurrentTexturePalette)(UINT) override { return D3D_OK; }
	STDMETHOD(GetCurrentTexturePalette)(UINT*) override { return D3DERR_INVALIDCALL; }

	// Drawing
	STDMETHOD(DrawPrimitive)(D3DPRIMITIVETYPE type, UINT startVertex, UINT count) override;
	STDMETHOD(DrawIndexedPrimitive)(D3DPRIMITIVETYPE type, UINT minIndex, UINT vertexCount, UINT startIndex, UINT count) override;
	STDMETHOD(DrawPrimitiveUP)(D3DPRIMITIVETYPE type, UINT count, CONST void* vertices, UINT stride) override;
	STDMETHOD(DrawIndexedPrimitiveUP)(D3DPRIMITIVETYPE, UINT, UINT, UINT, CONST void*, D3DFORMAT, CONST void*, UINT) override;
	STDMETHOD(ProcessVertices)(UINT, UINT, UINT, IDirect3DVertexBuffer8*, DWORD) override { return D3DERR_INVALIDCALL; }

	// Shaders
	STDMETHOD(CreateVertexShader)(CONST DWORD* declaration, CONST DWORD* function, DWORD* handle, DWORD usage) override;
	STDMETHOD(SetVertexShader)(DWORD handle) override;
	STDMETHOD(GetVertexShader)(DWORD* handle) override;
	STDMETHOD(DeleteVertexShader)(DWORD handle) override;
	STDMETHOD(SetVertexShaderConstant)(DWORD reg, CONST void* data, DWORD count) override;
	STDMETHOD(GetVertexShaderConstant)(DWORD reg, void* data, DWORD count) override;
	STDMETHOD(GetVertexShaderDeclaration)(DWORD, void*, DWORD*) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(GetVertexShaderFunction)(DWORD, void*, DWORD*) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(SetStreamSource)(UINT stream, IDirect3DVertexBuffer8* buffer, UINT stride) override;
	STDMETHOD(GetStreamSource)(UINT stream, IDirect3DVertexBuffer8** buffer, UINT* stride) override;
	STDMETHOD(SetIndices)(IDirect3DIndexBuffer8* buffer, UINT baseVertex) override;
	STDMETHOD(GetIndices)(IDirect3DIndexBuffer8** buffer, UINT* baseVertex) override;
	STDMETHOD(CreatePixelShader)(CONST DWORD* function, DWORD* handle) override;
	STDMETHOD(SetPixelShader)(DWORD handle) override;
	STDMETHOD(GetPixelShader)(DWORD* handle) override;
	STDMETHOD(DeletePixelShader)(DWORD handle) override;
	STDMETHOD(SetPixelShaderConstant)(DWORD reg, CONST void* data, DWORD count) override;
	STDMETHOD(GetPixelShaderConstant)(DWORD reg, void* data, DWORD count) override;
	STDMETHOD(GetPixelShaderFunction)(DWORD, void*, DWORD*) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(DrawRectPatch)(UINT, CONST float*, CONST D3DRECTPATCH_INFO*) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(DrawTriPatch)(UINT, CONST float*, CONST D3DTRIPATCH_INFO*) override { return D3DERR_INVALIDCALL; }
	STDMETHOD(DeletePatch)(UINT) override { return D3DERR_INVALIDCALL; }

private:
	~Device8();

	static constexpr unsigned MaxStages = 8;
	static constexpr unsigned MaxLights = 8;
	static constexpr unsigned MaxStreams = 16;

	struct Stream
	{
		VertexBuffer8* buffer = nullptr;
		UINT stride = 0;
	};

	struct VertexShader
	{
		std::vector<DWORD> declaration, function;
		DWORD usage = 0;
	};

	void setDefaultState();
	bool createFrameBuffers();
	void releaseFrameBuffers();
	void bindTargets();
	void fullViewport(Surface8* target);

	ULONG m_refs = 1;
	std::unique_ptr<rhi::Device> m_owned; ///< full devices; declared before m_device
	rhi::Device& m_device;
	render::TextureFormatSupport m_support;
	Direct3D8* m_d3d = nullptr;
	D3DPRESENT_PARAMETERS m_pp = {};
	D3DDEVICE_CREATION_PARAMETERS m_creation = {};
	bool m_valid = true;

	std::unique_ptr<rhi::Texture> m_frameColor, m_frameDepth, m_resolve;
	Surface8* m_backBuffer = nullptr;   ///< one reference held by the device
	Surface8* m_depthBuffer = nullptr;  ///< auto depth stencil, if asked for
	Surface8* m_target = nullptr;       ///< current render target (reference held)
	Surface8* m_depth = nullptr;        ///< current depth stencil (reference held), may be nullptr
	bool m_cursorVisible = false;

	DWORD m_renderStates[256] = {};
	DWORD m_stageStates[MaxStages][32] = {};
	std::map<DWORD, D3DMATRIX> m_transforms;
	D3DVIEWPORT8 m_viewport = {};
	D3DMATERIAL8 m_material = {};
	std::vector<D3DLIGHT8> m_lights;
	std::vector<BOOL> m_lightEnabled;
	float m_clipPlanes[6][4] = {};
	IDirect3DBaseTexture8* m_textures[MaxStages] = {};
	Stream m_streams[MaxStreams];
	IndexBuffer8* m_indices = nullptr;
	UINT m_baseVertex = 0;
	DWORD m_vertexShader = 0; ///< an FVF code or a handle of m_vertexShaders
	DWORD m_pixelShader = 0;
	std::map<DWORD, VertexShader> m_vertexShaders;
	std::map<DWORD, std::vector<DWORD>> m_pixelShaders;
	DWORD m_nextShaderHandle = 1;
	float m_vsConstants[96][4] = {};
	float m_psConstants[8][4] = {};
	D3DGAMMARAMP m_gamma = {};
	bool m_inScene = false;
};

Device8* device8(IDirect3DDevice8* device);

} // namespace d3d8on11
