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

// Device8.cpp

#include "Device8.h"

#include <algorithm>
#include <cstring>
#include <iterator>

namespace d3d8on11
{

namespace
{

DWORD floatBits(float f)
{
	DWORD d;
	std::memcpy(&d, &f, sizeof(d));
	return d;
}

D3DMATRIX identity()
{
	D3DMATRIX m = {};
	m._11 = m._22 = m._33 = m._44 = 1.0f;
	return m;
}

/// The render states and texture stage states Direct3D 8 has; it rejects other numbers.
bool validRenderState(DWORD state)
{
	static const unsigned char valid[] = { 7, 8, 9, 10, 14, 15, 16, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 34, 35, 36, 37,
		38, 40, 47, 48, 52, 53, 54, 55, 56, 57, 58, 59, 60, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 139, 140, 141, 142,
		143, 145, 146, 147, 148, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 170,
		171, 172, 173 };
	return std::find(std::begin(valid), std::end(valid), state) != std::end(valid);
}

bool validStageState(DWORD type)
{
	return type >= D3DTSS_COLOROP && type <= D3DTSS_RESULTARG && type != 12;
}

template <class T>
void replaceRef(T*& slot, T* value)
{
	if (value)
		value->AddRef();
	if (slot)
		slot->Release();
	slot = value;
}

} // namespace

Device8* device8(IDirect3DDevice8* device)
{
	return static_cast<Device8*>(device);
}

IDirect3DDevice8* createResourceDevice(rhi::Device& device)
{
	return new Device8(device);
}

Device8::Device8(rhi::Device& device) : m_device(device), m_support(render::queryTextureFormatSupport(device))
{
	setDefaultState();
}

Device8::~Device8()
{
	for (IDirect3DBaseTexture8*& t : m_textures)
		replaceRef(t, static_cast<IDirect3DBaseTexture8*>(nullptr));
	for (Stream& s : m_streams)
		replaceRef(s.buffer, static_cast<VertexBuffer8*>(nullptr));
	replaceRef(m_indices, static_cast<IndexBuffer8*>(nullptr));
}

HRESULT Device8::QueryInterface(REFIID, void** object)
{
	if (object)
		*object = nullptr;
	return E_NOINTERFACE;
}

ULONG Device8::Release()
{
	const ULONG refs = --m_refs;
	if (refs == 0)
		delete this;
	return refs;
}

/// The Direct3D 8 defaults (render states, texture stage states, transforms).
void Device8::setDefaultState()
{
	DWORD* rs = m_renderStates;
	rs[D3DRS_ZENABLE] = D3DZB_TRUE;
	rs[D3DRS_FILLMODE] = D3DFILL_SOLID;
	rs[D3DRS_SHADEMODE] = D3DSHADE_GOURAUD;
	rs[D3DRS_ZWRITEENABLE] = TRUE;
	rs[D3DRS_ALPHATESTENABLE] = FALSE;
	rs[D3DRS_LASTPIXEL] = TRUE;
	rs[D3DRS_SRCBLEND] = D3DBLEND_ONE;
	rs[D3DRS_DESTBLEND] = D3DBLEND_ZERO;
	rs[D3DRS_CULLMODE] = D3DCULL_CCW;
	rs[D3DRS_ZFUNC] = D3DCMP_LESSEQUAL;
	rs[D3DRS_ALPHAREF] = 0;
	rs[D3DRS_ALPHAFUNC] = D3DCMP_ALWAYS;
	rs[D3DRS_DITHERENABLE] = FALSE;
	rs[D3DRS_ALPHABLENDENABLE] = FALSE;
	rs[D3DRS_FOGENABLE] = FALSE;
	rs[D3DRS_SPECULARENABLE] = FALSE;
	rs[D3DRS_FOGCOLOR] = 0;
	rs[D3DRS_FOGTABLEMODE] = D3DFOG_NONE;
	rs[D3DRS_FOGSTART] = floatBits(0.0f);
	rs[D3DRS_FOGEND] = floatBits(1.0f);
	rs[D3DRS_FOGDENSITY] = floatBits(1.0f);
	rs[D3DRS_ZBIAS] = 0;
	rs[D3DRS_RANGEFOGENABLE] = FALSE;
	rs[D3DRS_STENCILENABLE] = FALSE;
	rs[D3DRS_STENCILFAIL] = D3DSTENCILOP_KEEP;
	rs[D3DRS_STENCILZFAIL] = D3DSTENCILOP_KEEP;
	rs[D3DRS_STENCILPASS] = D3DSTENCILOP_KEEP;
	rs[D3DRS_STENCILFUNC] = D3DCMP_ALWAYS;
	rs[D3DRS_STENCILREF] = 0;
	rs[D3DRS_STENCILMASK] = 0xFFFFFFFF;
	rs[D3DRS_STENCILWRITEMASK] = 0xFFFFFFFF;
	rs[D3DRS_TEXTUREFACTOR] = 0xFFFFFFFF;
	rs[D3DRS_CLIPPING] = TRUE;
	rs[D3DRS_LIGHTING] = TRUE;
	rs[D3DRS_AMBIENT] = 0;
	rs[D3DRS_FOGVERTEXMODE] = D3DFOG_NONE;
	rs[D3DRS_COLORVERTEX] = TRUE;
	rs[D3DRS_LOCALVIEWER] = TRUE;
	rs[D3DRS_NORMALIZENORMALS] = FALSE;
	rs[D3DRS_DIFFUSEMATERIALSOURCE] = D3DMCS_COLOR1;
	rs[D3DRS_SPECULARMATERIALSOURCE] = D3DMCS_COLOR2;
	rs[D3DRS_AMBIENTMATERIALSOURCE] = D3DMCS_MATERIAL;
	rs[D3DRS_EMISSIVEMATERIALSOURCE] = D3DMCS_MATERIAL;
	rs[D3DRS_VERTEXBLEND] = D3DVBF_DISABLE;
	rs[D3DRS_CLIPPLANEENABLE] = 0;
	rs[D3DRS_POINTSIZE] = floatBits(1.0f);
	rs[D3DRS_POINTSIZE_MIN] = floatBits(1.0f);
	rs[D3DRS_POINTSPRITEENABLE] = FALSE;
	rs[D3DRS_POINTSCALEENABLE] = FALSE;
	rs[D3DRS_POINTSCALE_A] = floatBits(1.0f);
	rs[D3DRS_POINTSCALE_B] = floatBits(0.0f);
	rs[D3DRS_POINTSCALE_C] = floatBits(0.0f);
	rs[D3DRS_MULTISAMPLEANTIALIAS] = TRUE;
	rs[D3DRS_MULTISAMPLEMASK] = 0xFFFFFFFF;
	rs[D3DRS_PATCHSEGMENTS] = floatBits(1.0f);
	rs[D3DRS_POINTSIZE_MAX] = floatBits(64.0f);
	rs[D3DRS_INDEXEDVERTEXBLENDENABLE] = FALSE;
	rs[D3DRS_COLORWRITEENABLE] = 0x0F;
	rs[D3DRS_TWEENFACTOR] = floatBits(0.0f);
	rs[D3DRS_BLENDOP] = D3DBLENDOP_ADD;

	for (unsigned s = 0; s < MaxStages; ++s)
	{
		DWORD* ts = m_stageStates[s];
		ts[D3DTSS_COLOROP] = s == 0 ? D3DTOP_MODULATE : D3DTOP_DISABLE;
		ts[D3DTSS_COLORARG1] = D3DTA_TEXTURE;
		ts[D3DTSS_COLORARG2] = D3DTA_CURRENT;
		ts[D3DTSS_ALPHAOP] = s == 0 ? D3DTOP_SELECTARG1 : D3DTOP_DISABLE;
		ts[D3DTSS_ALPHAARG1] = D3DTA_TEXTURE;
		ts[D3DTSS_ALPHAARG2] = D3DTA_CURRENT;
		ts[D3DTSS_TEXCOORDINDEX] = s;
		ts[D3DTSS_ADDRESSU] = D3DTADDRESS_WRAP;
		ts[D3DTSS_ADDRESSV] = D3DTADDRESS_WRAP;
		ts[D3DTSS_ADDRESSW] = D3DTADDRESS_WRAP;
		ts[D3DTSS_MAGFILTER] = D3DTEXF_POINT;
		ts[D3DTSS_MINFILTER] = D3DTEXF_POINT;
		ts[D3DTSS_MIPFILTER] = D3DTEXF_NONE;
		ts[D3DTSS_MAXANISOTROPY] = 1;
		ts[D3DTSS_TEXTURETRANSFORMFLAGS] = D3DTTFF_DISABLE;
		ts[D3DTSS_COLORARG0] = D3DTA_CURRENT;
		ts[D3DTSS_ALPHAARG0] = D3DTA_CURRENT;
		ts[D3DTSS_RESULTARG] = D3DTA_CURRENT;
	}

	m_viewport = { 0, 0, m_device.backBufferWidth(), m_device.backBufferHeight(), 0.0f, 1.0f };
	m_vertexShader = 0;
	std::memset(&m_gamma, 0, sizeof(m_gamma));
	for (unsigned i = 0; i < 256; ++i)
		m_gamma.red[i] = m_gamma.green[i] = m_gamma.blue[i] = WORD(i * 257);
}

//-----------------------------------------------------------------------------
// Device (swap chain, cursor, gamma: not yet)
//-----------------------------------------------------------------------------

HRESULT Device8::TestCooperativeLevel()
{
	return D3D_OK;
}

UINT Device8::GetAvailableTextureMem()
{
	// Direct3D 8 reports the video and AGP memory in MB granularity; the engine only
	// compares it with a few MB, so the dedicated video memory is close enough.
	const uint64_t bytes = m_device.adapter().dedicatedVideoMemory;
	return UINT(std::min<uint64_t>(bytes, 0xFFF00000u));
}

HRESULT Device8::GetDirect3D(IDirect3D8** d3d)
{
	if (d3d)
		*d3d = nullptr;
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::GetDeviceCaps(D3DCAPS8*)
{
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::GetDisplayMode(D3DDISPLAYMODE*)
{
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::GetCreationParameters(D3DDEVICE_CREATION_PARAMETERS*)
{
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::SetCursorProperties(UINT, UINT, IDirect3DSurface8*)
{
	return D3DERR_INVALIDCALL;
}

void Device8::SetCursorPosition(UINT, UINT, DWORD)
{
}

BOOL Device8::ShowCursor(BOOL)
{
	return FALSE;
}

HRESULT Device8::CreateAdditionalSwapChain(D3DPRESENT_PARAMETERS*, IDirect3DSwapChain8** chain)
{
	if (chain)
		*chain = nullptr;
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::Reset(D3DPRESENT_PARAMETERS*)
{
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::Present(CONST RECT*, CONST RECT*, HWND, CONST RGNDATA*)
{
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::GetBackBuffer(UINT, D3DBACKBUFFER_TYPE, IDirect3DSurface8** surface)
{
	if (surface)
		*surface = nullptr;
	return D3DERR_INVALIDCALL;
}

void Device8::SetGammaRamp(DWORD, CONST D3DGAMMARAMP* ramp)
{
	if (ramp)
		m_gamma = *ramp;
}

void Device8::GetGammaRamp(D3DGAMMARAMP* ramp)
{
	if (ramp)
		*ramp = m_gamma;
}

//-----------------------------------------------------------------------------
// Resources
//-----------------------------------------------------------------------------

HRESULT Device8::CreateTexture(UINT width, UINT height, UINT levels, DWORD usage, D3DFORMAT format, D3DPOOL pool,
	IDirect3DTexture8** texture)
{
	if (!texture)
		return D3DERR_INVALIDCALL;
	*texture = nullptr;
	render::Texture* t = nullptr;
	if (usage & D3DUSAGE_DEPTHSTENCIL)
	{
		// Every depth format the engine asks for (D16, D24S8, D24X8, D32) is kept as D24S8:
		// the depth test compares the same values at 24 bits or more.
		t = render::Texture::createDepth(m_device, width, height, rhi::Format::D24_UNorm_S8_UInt, format);
	}
	else
	{
		t = render::Texture::create2D(m_device, m_support, width, height, format, levels, texturePool(pool),
			(usage & D3DUSAGE_RENDERTARGET) != 0);
	}
	if (!t)
		return D3DERR_INVALIDCALL;
	*texture = new Texture8(this, t, usage);
	return D3D_OK;
}

HRESULT Device8::CreateVolumeTexture(UINT width, UINT height, UINT depth, UINT levels, DWORD usage, D3DFORMAT format,
	D3DPOOL pool, IDirect3DVolumeTexture8** texture)
{
	if (!texture)
		return D3DERR_INVALIDCALL;
	*texture = nullptr;
	render::Texture* t = render::Texture::createVolume(width, height, depth, format, levels, texturePool(pool));
	if (!t)
		return D3DERR_INVALIDCALL;
	*texture = new VolumeTexture8(this, t, usage);
	return D3D_OK;
}

HRESULT Device8::CreateCubeTexture(UINT edge, UINT levels, DWORD usage, D3DFORMAT format, D3DPOOL pool,
	IDirect3DCubeTexture8** texture)
{
	if (!texture)
		return D3DERR_INVALIDCALL;
	*texture = nullptr;
	render::Texture* t = render::Texture::createCube(edge, format, levels, texturePool(pool));
	if (!t)
		return D3DERR_INVALIDCALL;
	*texture = new CubeTexture8(this, t, usage);
	return D3D_OK;
}

HRESULT Device8::CreateVertexBuffer(UINT length, DWORD usage, DWORD fvf, D3DPOOL pool, IDirect3DVertexBuffer8** buffer)
{
	if (!buffer)
		return D3DERR_INVALIDCALL;
	*buffer = nullptr;
	render::BufferCreateInfo info;
	info.kind = render::BufferKind::Vertex;
	info.sizeBytes = length;
	info.dynamic = (usage & D3DUSAGE_DYNAMIC) != 0;
	std::unique_ptr<render::BufferResource> b = render::BufferResource::create(m_device, info);
	if (!b)
		return D3DERR_OUTOFVIDEOMEMORY;
	*buffer = new VertexBuffer8(this, std::move(b), usage, fvf, pool);
	return D3D_OK;
}

HRESULT Device8::CreateIndexBuffer(UINT length, DWORD usage, D3DFORMAT format, D3DPOOL pool, IDirect3DIndexBuffer8** buffer)
{
	if (!buffer || (format != D3DFMT_INDEX16 && format != D3DFMT_INDEX32))
		return D3DERR_INVALIDCALL;
	*buffer = nullptr;
	render::BufferCreateInfo info;
	info.kind = format == D3DFMT_INDEX32 ? render::BufferKind::Index32 : render::BufferKind::Index16;
	info.sizeBytes = length;
	info.dynamic = (usage & D3DUSAGE_DYNAMIC) != 0;
	std::unique_ptr<render::BufferResource> b = render::BufferResource::create(m_device, info);
	if (!b)
		return D3DERR_OUTOFVIDEOMEMORY;
	*buffer = new IndexBuffer8(this, std::move(b), usage, format, pool);
	return D3D_OK;
}

HRESULT Device8::CreateRenderTarget(UINT, UINT, D3DFORMAT, D3DMULTISAMPLE_TYPE, BOOL, IDirect3DSurface8** surface)
{
	// The engine renders into textures only.
	if (surface)
		*surface = nullptr;
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::CreateDepthStencilSurface(UINT, UINT, D3DFORMAT, D3DMULTISAMPLE_TYPE, IDirect3DSurface8** surface)
{
	if (surface)
		*surface = nullptr;
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::CreateImageSurface(UINT width, UINT height, D3DFORMAT format, IDirect3DSurface8** surface)
{
	if (!surface)
		return D3DERR_INVALIDCALL;
	*surface = nullptr;
	render::Surface* s = render::Surface::createImage(width, height, format);
	if (!s)
		return D3DERR_INVALIDCALL;
	*surface = new Surface8(this, s, nullptr, 0, D3DPOOL_SYSTEMMEM);
	return D3D_OK;
}

HRESULT Device8::CopyRects(IDirect3DSurface8* src, CONST RECT* rects, UINT count, IDirect3DSurface8* dst, CONST POINT* points)
{
	if (!src || !dst)
		return D3DERR_INVALIDCALL;
	std::vector<render::SurfaceRect> r(count);
	std::vector<render::SurfacePoint> p(points ? count : 0);
	for (UINT i = 0; i < count; ++i)
	{
		r[i] = surfaceRect(rects[i]);
		if (points)
			p[i] = { uint32_t(points[i].x), uint32_t(points[i].y) };
	}
	return render::copySurfaceRects(*static_cast<Surface8*>(src)->surface(), count ? r.data() : nullptr, count,
		*static_cast<Surface8*>(dst)->surface(), points ? p.data() : nullptr) ? D3D_OK : D3DERR_INVALIDCALL;
}

HRESULT Device8::UpdateTexture(IDirect3DBaseTexture8* src, IDirect3DBaseTexture8* dst)
{
	render::Texture* s = textureOf(src);
	render::Texture* d = textureOf(dst);
	if (!s || !d)
		return D3DERR_INVALIDCALL;
	return render::updateTexture(*s, *d) ? D3D_OK : D3DERR_INVALIDCALL;
}

HRESULT Device8::GetFrontBuffer(IDirect3DSurface8*)
{
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::SetRenderTarget(IDirect3DSurface8*, IDirect3DSurface8*)
{
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::GetRenderTarget(IDirect3DSurface8** target)
{
	if (target)
		*target = nullptr;
	return D3DERR_INVALIDCALL;
}

HRESULT Device8::GetDepthStencilSurface(IDirect3DSurface8** depth)
{
	if (depth)
		*depth = nullptr;
	return D3DERR_INVALIDCALL;
}

//-----------------------------------------------------------------------------
// Frame
//-----------------------------------------------------------------------------

HRESULT Device8::BeginScene()
{
	if (m_inScene)
		return D3DERR_INVALIDCALL;
	m_inScene = true;
	return D3D_OK;
}

HRESULT Device8::EndScene()
{
	if (!m_inScene)
		return D3DERR_INVALIDCALL;
	m_inScene = false;
	return D3D_OK;
}

HRESULT Device8::Clear(DWORD, CONST D3DRECT*, DWORD, D3DCOLOR, float, DWORD)
{
	return E_NOTIMPL;
}

//-----------------------------------------------------------------------------
// State
//-----------------------------------------------------------------------------

HRESULT Device8::SetTransform(D3DTRANSFORMSTATETYPE state, CONST D3DMATRIX* matrix)
{
	if (!matrix)
		return D3DERR_INVALIDCALL;
	m_transforms[DWORD(state)] = *matrix;
	return D3D_OK;
}

HRESULT Device8::GetTransform(D3DTRANSFORMSTATETYPE state, D3DMATRIX* matrix)
{
	if (!matrix)
		return D3DERR_INVALIDCALL;
	const auto it = m_transforms.find(DWORD(state));
	*matrix = it != m_transforms.end() ? it->second : identity();
	return D3D_OK;
}

HRESULT Device8::MultiplyTransform(D3DTRANSFORMSTATETYPE state, CONST D3DMATRIX* matrix)
{
	if (!matrix)
		return D3DERR_INVALIDCALL;
	D3DMATRIX a;
	GetTransform(state, &a);
	D3DMATRIX r = {};
	for (int i = 0; i < 4; ++i)
		for (int j = 0; j < 4; ++j)
			for (int k = 0; k < 4; ++k)
				r.m[i][j] += matrix->m[i][k] * a.m[k][j];
	m_transforms[DWORD(state)] = r;
	return D3D_OK;
}

HRESULT Device8::SetViewport(CONST D3DVIEWPORT8* viewport)
{
	if (!viewport)
		return D3DERR_INVALIDCALL;
	m_viewport = *viewport;
	return D3D_OK;
}

HRESULT Device8::GetViewport(D3DVIEWPORT8* viewport)
{
	if (!viewport)
		return D3DERR_INVALIDCALL;
	*viewport = m_viewport;
	return D3D_OK;
}

HRESULT Device8::SetMaterial(CONST D3DMATERIAL8* material)
{
	if (!material)
		return D3DERR_INVALIDCALL;
	m_material = *material;
	return D3D_OK;
}

HRESULT Device8::GetMaterial(D3DMATERIAL8* material)
{
	if (!material)
		return D3DERR_INVALIDCALL;
	*material = m_material;
	return D3D_OK;
}

HRESULT Device8::SetLight(DWORD index, CONST D3DLIGHT8* light)
{
	if (!light)
		return D3DERR_INVALIDCALL;
	if (index >= m_lights.size())
	{
		m_lights.resize(index + 1);
		m_lightEnabled.resize(index + 1, FALSE);
	}
	m_lights[index] = *light;
	return D3D_OK;
}

HRESULT Device8::GetLight(DWORD index, D3DLIGHT8* light)
{
	if (!light || index >= m_lights.size())
		return D3DERR_INVALIDCALL;
	*light = m_lights[index];
	return D3D_OK;
}

HRESULT Device8::LightEnable(DWORD index, BOOL enable)
{
	if (index >= m_lights.size())
	{
		// Direct3D 8 creates a default light: white directional light along +z.
		D3DLIGHT8 light = {};
		light.Type = D3DLIGHT_DIRECTIONAL;
		light.Diffuse = { 1.0f, 1.0f, 1.0f, 0.0f };
		light.Direction = { 0.0f, 0.0f, 1.0f };
		SetLight(index, &light);
	}
	m_lightEnabled[index] = enable ? TRUE : FALSE;
	return D3D_OK;
}

HRESULT Device8::GetLightEnable(DWORD index, BOOL* enable)
{
	if (!enable || index >= m_lights.size())
		return D3DERR_INVALIDCALL;
	*enable = m_lightEnabled[index];
	return D3D_OK;
}

HRESULT Device8::SetClipPlane(DWORD index, CONST float* plane)
{
	if (!plane || index >= 6)
		return D3DERR_INVALIDCALL;
	std::memcpy(m_clipPlanes[index], plane, sizeof(m_clipPlanes[index]));
	return D3D_OK;
}

HRESULT Device8::GetClipPlane(DWORD index, float* plane)
{
	if (!plane || index >= 6)
		return D3DERR_INVALIDCALL;
	std::memcpy(plane, m_clipPlanes[index], sizeof(m_clipPlanes[index]));
	return D3D_OK;
}

HRESULT Device8::SetRenderState(D3DRENDERSTATETYPE state, DWORD value)
{
	if (!validRenderState(DWORD(state)))
		return D3DERR_INVALIDCALL;
	m_renderStates[state] = value;
	return D3D_OK;
}

HRESULT Device8::GetRenderState(D3DRENDERSTATETYPE state, DWORD* value)
{
	if (!value || !validRenderState(DWORD(state)))
		return D3DERR_INVALIDCALL;
	*value = m_renderStates[state];
	return D3D_OK;
}

HRESULT Device8::GetTexture(DWORD stage, IDirect3DBaseTexture8** texture)
{
	if (!texture || stage >= MaxStages)
		return D3DERR_INVALIDCALL;
	*texture = m_textures[stage];
	if (*texture)
		(*texture)->AddRef();
	return D3D_OK;
}

HRESULT Device8::SetTexture(DWORD stage, IDirect3DBaseTexture8* texture)
{
	if (stage >= MaxStages)
		return D3DERR_INVALIDCALL;
	replaceRef(m_textures[stage], texture);
	return D3D_OK;
}

HRESULT Device8::GetTextureStageState(DWORD stage, D3DTEXTURESTAGESTATETYPE type, DWORD* value)
{
	if (!value || stage >= MaxStages || !validStageState(DWORD(type)))
		return D3DERR_INVALIDCALL;
	*value = m_stageStates[stage][type];
	return D3D_OK;
}

HRESULT Device8::SetTextureStageState(DWORD stage, D3DTEXTURESTAGESTATETYPE type, DWORD value)
{
	if (stage >= MaxStages || !validStageState(DWORD(type)))
		return D3DERR_INVALIDCALL;
	m_stageStates[stage][type] = value;
	return D3D_OK;
}

HRESULT Device8::ValidateDevice(DWORD* passes)
{
	if (passes)
		*passes = 1;
	return D3D_OK;
}

//-----------------------------------------------------------------------------
// Drawing (not yet)
//-----------------------------------------------------------------------------

HRESULT Device8::DrawPrimitive(D3DPRIMITIVETYPE, UINT, UINT)
{
	return E_NOTIMPL;
}

HRESULT Device8::DrawIndexedPrimitive(D3DPRIMITIVETYPE, UINT, UINT, UINT, UINT)
{
	return E_NOTIMPL;
}

HRESULT Device8::DrawPrimitiveUP(D3DPRIMITIVETYPE, UINT, CONST void*, UINT)
{
	return E_NOTIMPL;
}

HRESULT Device8::DrawIndexedPrimitiveUP(D3DPRIMITIVETYPE, UINT, UINT, UINT, CONST void*, D3DFORMAT, CONST void*, UINT)
{
	return E_NOTIMPL;
}

//-----------------------------------------------------------------------------
// Shaders and streams
//-----------------------------------------------------------------------------

HRESULT Device8::CreateVertexShader(CONST DWORD* declaration, CONST DWORD* function, DWORD* handle, DWORD usage)
{
	if (!declaration || !handle)
		return D3DERR_INVALIDCALL;
	VertexShader vs;
	for (const DWORD* d = declaration;; ++d)
	{
		vs.declaration.push_back(*d);
		if (*d == D3DVSD_END())
			break;
	}
	if (function)
	{
		for (const DWORD* f = function;; ++f)
		{
			vs.function.push_back(*f);
			if (*f == 0x0000FFFF) // end token
				break;
		}
	}
	vs.usage = usage;
	// Handles are odd so they never look like an FVF code (bit 0 of an FVF is reserved).
	const DWORD h = (m_nextShaderHandle++ << 1) | 1;
	m_vertexShaders[h] = std::move(vs);
	*handle = h;
	return D3D_OK;
}

HRESULT Device8::SetVertexShader(DWORD handle)
{
	if ((handle & 1) && m_vertexShaders.find(handle) == m_vertexShaders.end())
		return D3DERR_INVALIDCALL;
	m_vertexShader = handle;
	return D3D_OK;
}

HRESULT Device8::GetVertexShader(DWORD* handle)
{
	if (!handle)
		return D3DERR_INVALIDCALL;
	*handle = m_vertexShader;
	return D3D_OK;
}

HRESULT Device8::DeleteVertexShader(DWORD handle)
{
	if (m_vertexShaders.erase(handle) == 0)
		return D3DERR_INVALIDCALL;
	if (m_vertexShader == handle)
		m_vertexShader = 0;
	return D3D_OK;
}

HRESULT Device8::SetVertexShaderConstant(DWORD reg, CONST void* data, DWORD count)
{
	if (!data || reg + count > 96)
		return D3DERR_INVALIDCALL;
	std::memcpy(m_vsConstants[reg], data, count * sizeof(m_vsConstants[0]));
	return D3D_OK;
}

HRESULT Device8::GetVertexShaderConstant(DWORD reg, void* data, DWORD count)
{
	if (!data || reg + count > 96)
		return D3DERR_INVALIDCALL;
	std::memcpy(data, m_vsConstants[reg], count * sizeof(m_vsConstants[0]));
	return D3D_OK;
}

HRESULT Device8::SetStreamSource(UINT stream, IDirect3DVertexBuffer8* buffer, UINT stride)
{
	if (stream >= MaxStreams)
		return D3DERR_INVALIDCALL;
	replaceRef(m_streams[stream].buffer, static_cast<VertexBuffer8*>(buffer));
	m_streams[stream].stride = stride;
	return D3D_OK;
}

HRESULT Device8::GetStreamSource(UINT stream, IDirect3DVertexBuffer8** buffer, UINT* stride)
{
	if (!buffer || !stride || stream >= MaxStreams)
		return D3DERR_INVALIDCALL;
	*buffer = m_streams[stream].buffer;
	if (*buffer)
		(*buffer)->AddRef();
	*stride = m_streams[stream].stride;
	return D3D_OK;
}

HRESULT Device8::SetIndices(IDirect3DIndexBuffer8* buffer, UINT baseVertex)
{
	replaceRef(m_indices, static_cast<IndexBuffer8*>(buffer));
	m_baseVertex = baseVertex;
	return D3D_OK;
}

HRESULT Device8::GetIndices(IDirect3DIndexBuffer8** buffer, UINT* baseVertex)
{
	if (!buffer || !baseVertex)
		return D3DERR_INVALIDCALL;
	*buffer = m_indices;
	if (*buffer)
		(*buffer)->AddRef();
	*baseVertex = m_baseVertex;
	return D3D_OK;
}

HRESULT Device8::CreatePixelShader(CONST DWORD* function, DWORD* handle)
{
	if (!function || !handle)
		return D3DERR_INVALIDCALL;
	std::vector<DWORD> code;
	for (const DWORD* f = function;; ++f)
	{
		code.push_back(*f);
		if (*f == 0x0000FFFF) // end token
			break;
	}
	const DWORD h = m_nextShaderHandle++ << 1;
	m_pixelShaders[h] = std::move(code);
	*handle = h;
	return D3D_OK;
}

HRESULT Device8::SetPixelShader(DWORD handle)
{
	if (handle && m_pixelShaders.find(handle) == m_pixelShaders.end())
		return D3DERR_INVALIDCALL;
	m_pixelShader = handle;
	return D3D_OK;
}

HRESULT Device8::GetPixelShader(DWORD* handle)
{
	if (!handle)
		return D3DERR_INVALIDCALL;
	*handle = m_pixelShader;
	return D3D_OK;
}

HRESULT Device8::DeletePixelShader(DWORD handle)
{
	if (m_pixelShaders.erase(handle) == 0)
		return D3DERR_INVALIDCALL;
	if (m_pixelShader == handle)
		m_pixelShader = 0;
	return D3D_OK;
}

HRESULT Device8::SetPixelShaderConstant(DWORD reg, CONST void* data, DWORD count)
{
	if (!data || reg + count > 8)
		return D3DERR_INVALIDCALL;
	std::memcpy(m_psConstants[reg], data, count * sizeof(m_psConstants[0]));
	return D3D_OK;
}

HRESULT Device8::GetPixelShaderConstant(DWORD reg, void* data, DWORD count)
{
	if (!data || reg + count > 8)
		return D3DERR_INVALIDCALL;
	std::memcpy(data, m_psConstants[reg], count * sizeof(m_psConstants[0]));
	return D3D_OK;
}

} // namespace d3d8on11
