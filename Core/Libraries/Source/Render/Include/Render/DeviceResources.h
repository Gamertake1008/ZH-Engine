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

// DeviceResources.h
// The objects behind the resource handles of the WW3D2 Renderer interface
// (RenderTexture, RenderSurface) on Direct3D 11, with the behaviour of their
// Direct3D 8 counterparts:
//
//  - Texture: IDirect3DTexture8 / IDirect3DCubeTexture8 / IDirect3DVolumeTexture8,
//    including depth textures and the system memory pool;
//  - Surface: IDirect3DSurface8, either an image of its own (CreateImageSurface) or a
//    mip level of a 2D texture (GetSurfaceLevel), which keeps the texture alive;
//  - the D3DX / device operations on them (CopyRects, D3DXLoadSurfaceFromSurface,
//    UpdateTexture, D3DXFilterTexture) through Render/SurfaceOps.
//
// Both are reference counted like COM objects: creation returns one reference.
// Cube and volume textures exist only in memory so far (the engine creates them for
// its asset types but draws none of them); gpuTexture() is nullptr for them.

#pragma once

#include "Render/SurfaceOps.h"
#include "Render/TextureResource.h"

#include <cstdint>
#include <memory>
#include <string>
#include <vector>

namespace render
{

class RefCounted
{
public:
	RefCounted() = default;
	RefCounted(const RefCounted&) = delete;
	RefCounted& operator=(const RefCounted&) = delete;

	void addRef() { ++m_refs; }
	void release()
	{
		if (--m_refs == 0)
			delete this;
	}
	uint32_t refCount() const { return m_refs; }

protected:
	virtual ~RefCounted() = default;

private:
	uint32_t m_refs = 1;
};

enum class TexturePool : uint8_t
{
	Default,
	Managed,
	SystemMemory,
};

enum class TextureKind : uint8_t
{
	Texture2D,
	Depth,
	Cube,
	Volume,
};

/// A locked level or rectangle; bits == nullptr if the lock failed.
struct LevelLock
{
	void* bits = nullptr;
	uint32_t pitch = 0;
	uint32_t slicePitch = 0; ///< volume textures
};

class Texture final : public RefCounted
{
public:
	/// mipLevels 0 = full chain. nullptr and `error` on failure.
	static Texture* create2D(rhi::Device& device, const TextureFormatSupport& support, uint32_t width, uint32_t height,
		uint32_t format, uint32_t mipLevels, TexturePool pool, bool renderTarget, std::string* error = nullptr);
	/// d3dFormat is the Direct3D 8 depth format the engine asked for (reported by levelFormat).
	static Texture* createDepth(rhi::Device& device, uint32_t width, uint32_t height, rhi::Format depthFormat,
		uint32_t d3dFormat, std::string* error = nullptr);
	static Texture* createCube(uint32_t size, uint32_t format, uint32_t mipLevels, TexturePool pool,
		std::string* error = nullptr);
	static Texture* createVolume(uint32_t width, uint32_t height, uint32_t depth, uint32_t format, uint32_t mipLevels,
		TexturePool pool, std::string* error = nullptr);

	TextureKind kind() const { return m_kind; }
	TexturePool pool() const { return m_pool; }
	uint32_t format() const { return m_format; } ///< D3DFORMAT
	uint32_t levelCount() const { return uint32_t(m_levels.size()); }
	uint32_t levelWidth(uint32_t level) const { return m_levels[level].width; }
	uint32_t levelHeight(uint32_t level) const { return m_levels[level].height; }
	uint32_t levelDepth(uint32_t level) const { return m_levels[level].depth; }
	/// Bytes of the level in the Direct3D 8 format (D3DSURFACE_DESC::Size).
	uint32_t levelSizeBytes(uint32_t level) const;

	/// Locks a rectangle (nullptr = whole level) of a level; face selects the cube face.
	/// Depth textures cannot be locked.
	LevelLock lock(uint32_t face, uint32_t level, const SurfaceRect* rect, uint32_t flags);
	bool unlock(uint32_t face, uint32_t level);

	/// The GPU texture to sample or render into; nullptr for system memory, cube and volume textures.
	rhi::Texture* gpuTexture() const;
	TextureResource* resource() const { return m_resource.get(); }

	uint32_t lod() const { return m_lod; }
	void setLod(uint32_t lod) { m_lod = lod < levelCount() ? lod : levelCount() - 1; }
	uint32_t priority() const { return m_priority; }
	/// Returns the old priority, like IDirect3DResource8::SetPriority.
	uint32_t setPriority(uint32_t priority);

private:
	struct Level
	{
		uint32_t width = 0, height = 0, depth = 1;
		uint32_t pitch = 0, rows = 0;
		std::vector<uint8_t> data[6]; ///< per face; memory-only kinds
		bool locked[6] = {};
	};

	Texture(TextureKind kind, TexturePool pool, uint32_t format) : m_kind(kind), m_pool(pool), m_format(format) {}
	bool makeLevels(uint32_t width, uint32_t height, uint32_t depth, uint32_t mipLevels, uint32_t faces);

	TextureKind m_kind;
	TexturePool m_pool;
	uint32_t m_format;
	uint32_t m_faces = 1;
	std::vector<Level> m_levels;
	std::unique_ptr<TextureResource> m_resource; ///< 2D textures
	std::unique_ptr<rhi::Texture> m_depth;       ///< depth textures
	uint32_t m_lod = 0;
	uint32_t m_priority = 0;
};

class Surface final : public RefCounted
{
public:
	/// An image of its own in system memory (IDirect3DDevice8::CreateImageSurface).
	static Surface* createImage(uint32_t width, uint32_t height, uint32_t format, std::string* error = nullptr);
	/// A mip level of a 2D texture; holds a reference to the texture.
	static Surface* createLevel(Texture& texture, uint32_t level);

	uint32_t width() const { return m_width; }
	uint32_t height() const { return m_height; }
	uint32_t format() const { return m_format; }
	/// The texture this surface is a level of, else nullptr.
	Texture* texture() const { return m_texture; }
	uint32_t level() const { return m_level; }

	/// rect nullptr = whole surface. flags: D3DLOCK_* (READONLY, DISCARD).
	LevelLock lock(const SurfaceRect* rect, uint32_t flags);
	bool unlock();

private:
	Surface() = default;
	~Surface() override;

	uint32_t m_width = 0, m_height = 0, m_format = 0;
	Texture* m_texture = nullptr;
	uint32_t m_level = 0;
	uint32_t m_pitch = 0;
	std::vector<uint8_t> m_image;
	bool m_locked = false;
};

struct SurfacePoint
{
	uint32_t x = 0, y = 0;
};

/// IDirect3DDevice8::CopyRects: count rectangles of src to points of dst, no conversion
/// (formats must match). count 0 = the whole surface to (0, 0).
bool copySurfaceRects(Surface& src, const SurfaceRect* rects, uint32_t count, Surface& dst, const SurfacePoint* points);

/// D3DXLoadSurfaceFromSurface(dst, dstRect, src, srcRect, filter).
bool loadSurfaceFromSurface(Surface& dst, const SurfaceRect& dstRect, Surface& src, const SurfaceRect& srcRect,
	SurfaceFilter filter);

/// IDirect3DDevice8::UpdateTexture: copies every level of a system memory texture into a
/// texture of the same size, format and kind.
bool updateTexture(Texture& src, Texture& dst);

/// D3DXFilterTexture(texture, nullptr, 0, D3DX_FILTER_BOX): rebuilds levels 1.. from level 0.
bool generateMipLevels(Texture& texture);

} // namespace render
