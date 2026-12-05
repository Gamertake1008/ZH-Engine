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

// Objects8.h
// The resource objects of D3D8on11: Direct3D 8 interfaces over Render/DeviceResources
// and Render/BufferResource.

#pragma once

#include "D3D8on11/D3D8on11.h"

#include "Render/BufferResource.h"
#include "Render/DeviceResources.h"

#include <memory>
#include <vector>

namespace d3d8on11
{

class Device8;

/// IUnknown and the private data methods every interface has.
template <class I>
class Unknown8 : public I
{
public:
	STDMETHOD(QueryInterface)(REFIID, void** object) override
	{
		if (object)
			*object = nullptr;
		return E_NOINTERFACE;
	}
	STDMETHOD_(ULONG, AddRef)() override { return ++m_refs; }
	STDMETHOD_(ULONG, Release)() override
	{
		const ULONG refs = --m_refs;
		if (refs == 0)
			delete this;
		return refs;
	}
	STDMETHOD(SetPrivateData)(REFGUID, CONST void*, DWORD, DWORD) override { return E_NOTIMPL; }
	STDMETHOD(GetPrivateData)(REFGUID, void*, DWORD*) override { return E_NOTIMPL; }
	STDMETHOD(FreePrivateData)(REFGUID) override { return E_NOTIMPL; }

protected:
	virtual ~Unknown8() = default;
	ULONG m_refs = 1;
};

/// IDirect3DResource8 methods of a resource created by a device.
template <class I>
class Resource8 : public Unknown8<I>
{
public:
	explicit Resource8(Device8* device) : m_device(device) {}
	STDMETHOD(GetDevice)(IDirect3DDevice8** device) override;
	STDMETHOD_(DWORD, SetPriority)(DWORD priority) override
	{
		const DWORD old = m_priority;
		m_priority = priority;
		return old;
	}
	STDMETHOD_(DWORD, GetPriority)() override { return m_priority; }
	STDMETHOD_(void, PreLoad)() override {}

protected:
	Device8* m_device;
	DWORD m_priority = 0;
};

class Surface8;

/// IDirect3DTexture8, IDirect3DCubeTexture8 and IDirect3DVolumeTexture8 share this:
/// a render::Texture with the methods of IDirect3DBaseTexture8.
template <class I>
class BaseTexture8 : public Resource8<I>
{
public:
	BaseTexture8(Device8* device, render::Texture* texture) : Resource8<I>(device), m_texture(texture) {}

	STDMETHOD_(DWORD, SetPriority)(DWORD priority) override { return m_texture->setPriority(priority); }
	STDMETHOD_(DWORD, GetPriority)() override { return m_texture->priority(); }
	STDMETHOD_(DWORD, SetLOD)(DWORD lod) override
	{
		const DWORD old = m_texture->lod();
		// Direct3D 8 keeps a LOD only for managed textures.
		if (m_texture->pool() == render::TexturePool::Managed)
			m_texture->setLod(lod);
		return old;
	}
	STDMETHOD_(DWORD, GetLOD)() override { return m_texture->lod(); }
	STDMETHOD_(DWORD, GetLevelCount)() override { return m_texture->levelCount(); }

	render::Texture* texture() const { return m_texture; }

protected:
	~BaseTexture8() override { m_texture->release(); }
	render::Texture* m_texture;
};

class Texture8 final : public BaseTexture8<IDirect3DTexture8>
{
public:
	Texture8(Device8* device, render::Texture* texture, DWORD usage);

	STDMETHOD_(D3DRESOURCETYPE, GetType)() override { return D3DRTYPE_TEXTURE; }
	STDMETHOD(GetLevelDesc)(UINT level, D3DSURFACE_DESC* desc) override;
	STDMETHOD(GetSurfaceLevel)(UINT level, IDirect3DSurface8** surface) override;
	STDMETHOD(LockRect)(UINT level, D3DLOCKED_RECT* locked, CONST RECT* rect, DWORD flags) override;
	STDMETHOD(UnlockRect)(UINT level) override;
	STDMETHOD(AddDirtyRect)(CONST RECT*) override { return D3D_OK; }

	DWORD usage() const { return m_usage; }

private:
	~Texture8() override;
	DWORD m_usage;
	std::vector<Surface8*> m_levels; ///< made on first GetSurfaceLevel; they share our reference count
};

class CubeTexture8 final : public BaseTexture8<IDirect3DCubeTexture8>
{
public:
	CubeTexture8(Device8* device, render::Texture* texture, DWORD usage) : BaseTexture8(device, texture), m_usage(usage) {}

	STDMETHOD_(D3DRESOURCETYPE, GetType)() override { return D3DRTYPE_CUBETEXTURE; }
	STDMETHOD(GetLevelDesc)(UINT level, D3DSURFACE_DESC* desc) override;
	STDMETHOD(GetCubeMapSurface)(D3DCUBEMAP_FACES, UINT, IDirect3DSurface8** surface) override;
	STDMETHOD(LockRect)(D3DCUBEMAP_FACES face, UINT level, D3DLOCKED_RECT* locked, CONST RECT* rect, DWORD flags) override;
	STDMETHOD(UnlockRect)(D3DCUBEMAP_FACES face, UINT level) override;
	STDMETHOD(AddDirtyRect)(D3DCUBEMAP_FACES, CONST RECT*) override { return D3D_OK; }

private:
	DWORD m_usage;
};

class VolumeTexture8 final : public BaseTexture8<IDirect3DVolumeTexture8>
{
public:
	VolumeTexture8(Device8* device, render::Texture* texture, DWORD usage) : BaseTexture8(device, texture), m_usage(usage) {}

	STDMETHOD_(D3DRESOURCETYPE, GetType)() override { return D3DRTYPE_VOLUMETEXTURE; }
	STDMETHOD(GetLevelDesc)(UINT level, D3DVOLUME_DESC* desc) override;
	STDMETHOD(GetVolumeLevel)(UINT, IDirect3DVolume8** volume) override;
	STDMETHOD(LockBox)(UINT level, D3DLOCKED_BOX* locked, CONST D3DBOX* box, DWORD flags) override;
	STDMETHOD(UnlockBox)(UINT level) override;
	STDMETHOD(AddDirtyBox)(CONST D3DBOX*) override { return D3D_OK; }

private:
	DWORD m_usage;
};

/// The render::Texture behind any of the texture interfaces of this library.
render::Texture* textureOf(IDirect3DBaseTexture8* texture);

/// IDirect3DSurface8: an image of its own, a level of a Texture8 (shares the reference
/// count of its texture, as in Direct3D 8), or a surface of the device itself (the back
/// buffer or the depth buffer: a GPU texture).
class Surface8 final : public Unknown8<IDirect3DSurface8>
{
public:
	Surface8(Device8* device, render::Surface* surface, Texture8* container, DWORD usage, D3DPOOL pool);
	/// A back buffer (usage D3DUSAGE_RENDERTARGET) or depth buffer (D3DUSAGE_DEPTHSTENCIL) of the device.
	Surface8(Device8* device, rhi::Texture* gpu, UINT width, UINT height, D3DFORMAT format, DWORD usage,
		D3DMULTISAMPLE_TYPE multiSample);

	STDMETHOD_(ULONG, AddRef)() override;
	STDMETHOD_(ULONG, Release)() override;
	STDMETHOD(GetDevice)(IDirect3DDevice8** device) override;
	STDMETHOD(GetContainer)(REFIID, void** container) override;
	STDMETHOD(GetDesc)(D3DSURFACE_DESC* desc) override;
	STDMETHOD(LockRect)(D3DLOCKED_RECT* locked, CONST RECT* rect, DWORD flags) override;
	STDMETHOD(UnlockRect)() override;

	/// nullptr for back and depth buffers.
	render::Surface* surface() const { return m_surface; }
	Texture8* container() const { return m_container; }
	/// The GPU texture to render into: the device buffer, or level 0 of a render target /
	/// depth texture; nullptr otherwise.
	rhi::Texture* gpuTarget() const;
	bool isDepth() const { return (m_usage & D3DUSAGE_DEPTHSTENCIL) != 0; }
	UINT width() const { return m_width; }
	UINT height() const { return m_height; }
	D3DMULTISAMPLE_TYPE multiSample() const { return m_multiSample; }

private:
	friend class Texture8;
	~Surface8() override;
	Device8* m_device;
	render::Surface* m_surface = nullptr;
	Texture8* m_container = nullptr;
	rhi::Texture* m_gpu = nullptr;
	UINT m_width = 0, m_height = 0;
	D3DFORMAT m_format = D3DFMT_UNKNOWN;
	DWORD m_usage;
	D3DPOOL m_pool = D3DPOOL_DEFAULT;
	D3DMULTISAMPLE_TYPE m_multiSample = D3DMULTISAMPLE_NONE;
	std::vector<uint8_t> m_readback; ///< locked back buffer
	bool m_locked = false;
};

class VertexBuffer8 final : public Resource8<IDirect3DVertexBuffer8>
{
public:
	VertexBuffer8(Device8* device, std::unique_ptr<render::BufferResource> buffer, DWORD usage, DWORD fvf, D3DPOOL pool)
		: Resource8(device), m_buffer(std::move(buffer)), m_usage(usage), m_fvf(fvf), m_pool(pool) {}

	STDMETHOD_(D3DRESOURCETYPE, GetType)() override { return D3DRTYPE_VERTEXBUFFER; }
	STDMETHOD(Lock)(UINT offset, UINT size, BYTE** data, DWORD flags) override;
	STDMETHOD(Unlock)() override;
	STDMETHOD(GetDesc)(D3DVERTEXBUFFER_DESC* desc) override;

	render::BufferResource& buffer() const { return *m_buffer; }
	DWORD fvf() const { return m_fvf; }

private:
	std::unique_ptr<render::BufferResource> m_buffer;
	DWORD m_usage, m_fvf;
	D3DPOOL m_pool;
};

class IndexBuffer8 final : public Resource8<IDirect3DIndexBuffer8>
{
public:
	IndexBuffer8(Device8* device, std::unique_ptr<render::BufferResource> buffer, DWORD usage, D3DFORMAT format, D3DPOOL pool)
		: Resource8(device), m_buffer(std::move(buffer)), m_usage(usage), m_format(format), m_pool(pool) {}

	STDMETHOD_(D3DRESOURCETYPE, GetType)() override { return D3DRTYPE_INDEXBUFFER; }
	STDMETHOD(Lock)(UINT offset, UINT size, BYTE** data, DWORD flags) override;
	STDMETHOD(Unlock)() override;
	STDMETHOD(GetDesc)(D3DINDEXBUFFER_DESC* desc) override;

	render::BufferResource& buffer() const { return *m_buffer; }
	D3DFORMAT format() const { return m_format; }

private:
	std::unique_ptr<render::BufferResource> m_buffer;
	DWORD m_usage;
	D3DFORMAT m_format;
	D3DPOOL m_pool;
};

render::TexturePool texturePool(D3DPOOL pool);
render::SurfaceRect surfaceRect(const RECT& rect);

} // namespace d3d8on11
