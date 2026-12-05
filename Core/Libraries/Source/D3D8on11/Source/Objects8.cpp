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

// Objects8.cpp

#include "Device8.h"

namespace d3d8on11
{

render::TexturePool texturePool(D3DPOOL pool)
{
	switch (pool)
	{
	case D3DPOOL_DEFAULT:   return render::TexturePool::Default;
	case D3DPOOL_SYSTEMMEM: return render::TexturePool::SystemMemory;
	default:                return render::TexturePool::Managed;
	}
}

static D3DPOOL d3dPool(render::TexturePool pool)
{
	switch (pool)
	{
	case render::TexturePool::Default:      return D3DPOOL_DEFAULT;
	case render::TexturePool::SystemMemory: return D3DPOOL_SYSTEMMEM;
	default:                                return D3DPOOL_MANAGED;
	}
}

render::SurfaceRect surfaceRect(const RECT& rect)
{
	return { uint32_t(rect.left), uint32_t(rect.top), uint32_t(rect.right), uint32_t(rect.bottom) };
}

template <class I>
HRESULT Resource8<I>::GetDevice(IDirect3DDevice8** device)
{
	if (!device)
		return D3DERR_INVALIDCALL;
	*device = m_device;
	m_device->AddRef();
	return D3D_OK;
}

template class Resource8<IDirect3DTexture8>;
template class Resource8<IDirect3DCubeTexture8>;
template class Resource8<IDirect3DVolumeTexture8>;
template class Resource8<IDirect3DVertexBuffer8>;
template class Resource8<IDirect3DIndexBuffer8>;

static void levelDesc(const render::Texture& t, UINT level, DWORD usage, D3DRESOURCETYPE type, D3DSURFACE_DESC& desc)
{
	desc.Format = D3DFORMAT(t.format());
	desc.Type = type;
	desc.Usage = usage;
	desc.Pool = d3dPool(t.pool());
	desc.Size = t.levelSizeBytes(level);
	desc.MultiSampleType = D3DMULTISAMPLE_NONE;
	desc.Width = t.levelWidth(level);
	desc.Height = t.levelHeight(level);
}

static HRESULT lockResult(const render::LevelLock& l, D3DLOCKED_RECT* locked)
{
	if (!l.bits)
		return D3DERR_INVALIDCALL;
	locked->pBits = l.bits;
	locked->Pitch = INT(l.pitch);
	return D3D_OK;
}

//-----------------------------------------------------------------------------
// Textures
//-----------------------------------------------------------------------------

Texture8::Texture8(Device8* device, render::Texture* texture, DWORD usage)
	: BaseTexture8(device, texture), m_usage(usage), m_levels(texture->levelCount(), nullptr)
{
}

Texture8::~Texture8()
{
	for (Surface8* s : m_levels)
		delete s;
}

HRESULT Texture8::GetLevelDesc(UINT level, D3DSURFACE_DESC* desc)
{
	if (!desc || level >= m_texture->levelCount())
		return D3DERR_INVALIDCALL;
	levelDesc(*m_texture, level, m_usage, D3DRTYPE_SURFACE, *desc);
	return D3D_OK;
}

HRESULT Texture8::GetSurfaceLevel(UINT level, IDirect3DSurface8** surface)
{
	if (!surface || level >= m_texture->levelCount())
		return D3DERR_INVALIDCALL;
	if (!m_levels[level])
	{
		render::Surface* s = render::Surface::createLevel(*m_texture, level);
		if (!s)
			return D3DERR_INVALIDCALL;
		m_levels[level] = new Surface8(m_device, s, this, m_usage, d3dPool(m_texture->pool()));
	}
	*surface = m_levels[level];
	AddRef();
	return D3D_OK;
}

HRESULT Texture8::LockRect(UINT level, D3DLOCKED_RECT* locked, CONST RECT* rect, DWORD flags)
{
	if (!locked)
		return D3DERR_INVALIDCALL;
	render::SurfaceRect r;
	if (rect)
		r = surfaceRect(*rect);
	return lockResult(m_texture->lock(0, level, rect ? &r : nullptr, flags), locked);
}

HRESULT Texture8::UnlockRect(UINT level)
{
	return m_texture->unlock(0, level) ? D3D_OK : D3DERR_INVALIDCALL;
}

HRESULT CubeTexture8::GetLevelDesc(UINT level, D3DSURFACE_DESC* desc)
{
	if (!desc || level >= m_texture->levelCount())
		return D3DERR_INVALIDCALL;
	levelDesc(*m_texture, level, m_usage, D3DRTYPE_SURFACE, *desc);
	return D3D_OK;
}

HRESULT CubeTexture8::GetCubeMapSurface(D3DCUBEMAP_FACES, UINT, IDirect3DSurface8** surface)
{
	// The engine never asks for the surfaces of a cube texture.
	if (surface)
		*surface = nullptr;
	return D3DERR_INVALIDCALL;
}

HRESULT CubeTexture8::LockRect(D3DCUBEMAP_FACES face, UINT level, D3DLOCKED_RECT* locked, CONST RECT* rect, DWORD flags)
{
	if (!locked)
		return D3DERR_INVALIDCALL;
	render::SurfaceRect r;
	if (rect)
		r = surfaceRect(*rect);
	return lockResult(m_texture->lock(UINT(face), level, rect ? &r : nullptr, flags), locked);
}

HRESULT CubeTexture8::UnlockRect(D3DCUBEMAP_FACES face, UINT level)
{
	return m_texture->unlock(UINT(face), level) ? D3D_OK : D3DERR_INVALIDCALL;
}

HRESULT VolumeTexture8::GetLevelDesc(UINT level, D3DVOLUME_DESC* desc)
{
	if (!desc || level >= m_texture->levelCount())
		return D3DERR_INVALIDCALL;
	desc->Format = D3DFORMAT(m_texture->format());
	desc->Type = D3DRTYPE_VOLUME;
	desc->Usage = m_usage;
	desc->Pool = d3dPool(m_texture->pool());
	desc->Size = m_texture->levelSizeBytes(level);
	desc->Width = m_texture->levelWidth(level);
	desc->Height = m_texture->levelHeight(level);
	desc->Depth = m_texture->levelDepth(level);
	return D3D_OK;
}

HRESULT VolumeTexture8::GetVolumeLevel(UINT, IDirect3DVolume8** volume)
{
	// The engine never asks for the volumes of a volume texture.
	if (volume)
		*volume = nullptr;
	return D3DERR_INVALIDCALL;
}

HRESULT VolumeTexture8::LockBox(UINT level, D3DLOCKED_BOX* locked, CONST D3DBOX* box, DWORD flags)
{
	if (!locked || box)
		return D3DERR_INVALIDCALL;
	const render::LevelLock l = m_texture->lock(0, level, nullptr, flags);
	if (!l.bits)
		return D3DERR_INVALIDCALL;
	locked->pBits = l.bits;
	locked->RowPitch = INT(l.pitch);
	locked->SlicePitch = INT(l.slicePitch);
	return D3D_OK;
}

HRESULT VolumeTexture8::UnlockBox(UINT level)
{
	return m_texture->unlock(0, level) ? D3D_OK : D3DERR_INVALIDCALL;
}

render::Texture* textureOf(IDirect3DBaseTexture8* texture)
{
	if (!texture)
		return nullptr;
	switch (texture->GetType())
	{
	case D3DRTYPE_TEXTURE:       return static_cast<Texture8*>(texture)->texture();
	case D3DRTYPE_CUBETEXTURE:   return static_cast<CubeTexture8*>(texture)->texture();
	case D3DRTYPE_VOLUMETEXTURE: return static_cast<VolumeTexture8*>(texture)->texture();
	default:                     return nullptr;
	}
}

//-----------------------------------------------------------------------------
// Surfaces
//-----------------------------------------------------------------------------

Surface8::Surface8(Device8* device, render::Surface* surface, Texture8* container, DWORD usage, D3DPOOL pool)
	: m_device(device), m_surface(surface), m_container(container), m_width(surface->width()), m_height(surface->height()),
	  m_format(D3DFORMAT(surface->format())), m_usage(usage), m_pool(pool)
{
}

Surface8::Surface8(Device8* device, rhi::Texture* gpu, UINT width, UINT height, D3DFORMAT format, DWORD usage,
	D3DMULTISAMPLE_TYPE multiSample)
	: m_device(device), m_gpu(gpu), m_width(width), m_height(height), m_format(format), m_usage(usage),
	  m_multiSample(multiSample)
{
}

Surface8::~Surface8()
{
	if (m_surface)
		m_surface->release();
}

rhi::Texture* Surface8::gpuTarget() const
{
	if (m_gpu)
		return m_gpu;
	if (m_container && m_surface->level() == 0 && (m_usage & (D3DUSAGE_RENDERTARGET | D3DUSAGE_DEPTHSTENCIL)))
		return m_container->texture()->gpuTexture();
	return nullptr;
}

ULONG Surface8::AddRef()
{
	return m_container ? m_container->AddRef() : Unknown8::AddRef();
}

ULONG Surface8::Release()
{
	return m_container ? m_container->Release() : Unknown8::Release();
}

HRESULT Surface8::GetDevice(IDirect3DDevice8** device)
{
	if (!device)
		return D3DERR_INVALIDCALL;
	*device = m_device;
	m_device->AddRef();
	return D3D_OK;
}

HRESULT Surface8::GetContainer(REFIID, void** container)
{
	if (!container)
		return D3DERR_INVALIDCALL;
	if (m_container)
	{
		m_container->AddRef();
		*container = static_cast<IDirect3DTexture8*>(m_container);
		return D3D_OK;
	}
	m_device->AddRef();
	*container = static_cast<IDirect3DDevice8*>(m_device);
	return D3D_OK;
}

HRESULT Surface8::GetDesc(D3DSURFACE_DESC* desc)
{
	if (!desc)
		return D3DERR_INVALIDCALL;
	desc->Format = m_format;
	desc->Type = D3DRTYPE_SURFACE;
	desc->Usage = m_usage;
	desc->Pool = m_pool;
	// Direct3D 8 reports Size 0 for the back buffer and the depth buffer of the device.
	desc->Size = m_gpu ? 0 : isDepth() ? m_width * m_height * 4
		: ((render::sourceRowPitch(m_format, m_width) + 3) & ~3u) * render::sourceRowCount(m_format, m_height);
	desc->MultiSampleType = m_multiSample;
	desc->Width = m_width;
	desc->Height = m_height;
	return D3D_OK;
}

HRESULT Surface8::LockRect(D3DLOCKED_RECT* locked, CONST RECT* rect, DWORD flags)
{
	if (!locked)
		return D3DERR_INVALIDCALL;
	if (!m_surface)
	{
		// Back buffer: what has been drawn so far, read from the GPU (writes are not kept).
		if (isDepth() || m_locked || !m_device->readBackBuffer(*this, m_readback))
			return D3DERR_INVALIDCALL;
		const UINT pitch = m_width * 4;
		size_t offset = 0;
		if (rect)
		{
			if (rect->left < 0 || rect->top < 0 || UINT(rect->right) > m_width || UINT(rect->bottom) > m_height
				|| rect->left >= rect->right || rect->top >= rect->bottom)
				return D3DERR_INVALIDCALL;
			offset = size_t(rect->top) * pitch + size_t(rect->left) * 4;
		}
		m_locked = true;
		locked->pBits = m_readback.data() + offset;
		locked->Pitch = INT(pitch);
		return D3D_OK;
	}
	render::SurfaceRect r;
	if (rect)
		r = surfaceRect(*rect);
	return lockResult(m_surface->lock(rect ? &r : nullptr, flags), locked);
}

HRESULT Surface8::UnlockRect()
{
	if (!m_surface)
	{
		if (!m_locked)
			return D3DERR_INVALIDCALL;
		m_locked = false;
		return D3D_OK;
	}
	return m_surface->unlock() ? D3D_OK : D3DERR_INVALIDCALL;
}

//-----------------------------------------------------------------------------
// Buffers
//-----------------------------------------------------------------------------

HRESULT VertexBuffer8::Lock(UINT offset, UINT size, BYTE** data, DWORD flags)
{
	if (!data)
		return D3DERR_INVALIDCALL;
	*data = static_cast<BYTE*>(m_buffer->lock(offset, size, flags));
	return *data ? D3D_OK : D3DERR_INVALIDCALL;
}

HRESULT VertexBuffer8::Unlock()
{
	return m_buffer->unlock() ? D3D_OK : D3DERR_INVALIDCALL;
}

HRESULT VertexBuffer8::GetDesc(D3DVERTEXBUFFER_DESC* desc)
{
	if (!desc)
		return D3DERR_INVALIDCALL;
	desc->Format = D3DFMT_VERTEXDATA;
	desc->Type = D3DRTYPE_VERTEXBUFFER;
	desc->Usage = m_usage;
	desc->Pool = m_pool;
	desc->Size = m_buffer->sizeBytes();
	desc->FVF = m_fvf;
	return D3D_OK;
}

HRESULT IndexBuffer8::Lock(UINT offset, UINT size, BYTE** data, DWORD flags)
{
	if (!data)
		return D3DERR_INVALIDCALL;
	*data = static_cast<BYTE*>(m_buffer->lock(offset, size, flags));
	return *data ? D3D_OK : D3DERR_INVALIDCALL;
}

HRESULT IndexBuffer8::Unlock()
{
	return m_buffer->unlock() ? D3D_OK : D3DERR_INVALIDCALL;
}

HRESULT IndexBuffer8::GetDesc(D3DINDEXBUFFER_DESC* desc)
{
	if (!desc)
		return D3DERR_INVALIDCALL;
	desc->Format = m_format;
	desc->Type = D3DRTYPE_INDEXBUFFER;
	desc->Usage = m_usage;
	desc->Pool = m_pool;
	desc->Size = m_buffer->sizeBytes();
	return D3D_OK;
}

} // namespace d3d8on11
