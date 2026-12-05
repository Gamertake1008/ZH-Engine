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

// TextureResource.h
// A texture with the behaviour of a Direct3D 8 texture, on Direct3D 11.
//
// The engine creates textures in a Direct3D 8 format with a mip chain and fills
// and changes them by locking a level (or a rectangle of it), writing texels in
// that format and unlocking (texture loader, shroud, radar, terrain, mouse
// cursor, fonts ...). Some code also reads locked texels back.
//
// Ordinary textures behave like the Direct3D 8 managed pool: a system memory copy
// of every level in the Direct3D 8 format is kept. A lock returns a pointer into
// that copy, so reading gives what was written; unlock converts the locked
// rectangle into the storage format (Render/TextureFormat) and uploads only it.
//
// System memory textures (Direct3D 8 D3DPOOL_SYSTEMMEM) have only the copy; they
// are sources for Update_Texture and are never sampled.
//
// Render targets have no copy: their content is made by the GPU. Locking one
// reads the level back from the GPU first (unless the lock discards it).

#pragma once

#include "Render/TextureFormat.h"

#include <memory>
#include <string>
#include <vector>

namespace render
{

struct TextureCreateInfo
{
	uint32_t format = d3dfmt::A8R8G8B8; ///< D3DFORMAT
	uint32_t width = 0;
	uint32_t height = 0;
	uint32_t mipLevels = 1;             ///< 0 = full chain down to 1x1 (as in Direct3D 8)
	bool renderTarget = false;
	bool systemMemory = false;          ///< D3DPOOL_SYSTEMMEM: only the memory copy, no GPU texture
	const uint32_t* palette = nullptr;  ///< 256 D3DCOLOR entries for P8 / A8P8
	const char* debugName = nullptr;
};

/// Lock flags (D3DLOCK_*).
namespace lock
{
constexpr uint32_t ReadOnly = 0x10;  ///< D3DLOCK_READONLY: nothing is uploaded on unlock
constexpr uint32_t Discard = 0x2000; ///< D3DLOCK_DISCARD: old content need not be kept
}

struct LockedRect
{
	void* bits = nullptr;
	uint32_t pitch = 0; ///< bytes per row (per block row for DXT)
};

class TextureResource
{
public:
	/// Returns nullptr and fills `error` on failure (unknown format, device error).
	static std::unique_ptr<TextureResource> create(rhi::Device& device, const TextureCreateInfo& info,
		const TextureFormatSupport& support, std::string* error = nullptr);

	uint32_t format() const { return m_info.format; }
	uint32_t levelCount() const { return uint32_t(m_levels.size()); }
	uint32_t width(uint32_t level) const { return m_levels[level].width; }
	uint32_t height(uint32_t level) const { return m_levels[level].height; }
	bool isRenderTarget() const { return m_info.renderTarget; }
	const TextureStorage& storage() const { return m_storage; }
	rhi::Texture* gpuTexture() const { return m_texture.get(); }

	/// Locks a level or a rectangle of it (DXT: rectangle on 4-texel boundaries).
	/// The pointer addresses the rectangle's first texel (block) in the Direct3D 8 format.
	/// Returns bits == nullptr if the level is already locked or the rectangle is invalid.
	LockedRect lock(uint32_t level, const rhi::Rect* rect = nullptr, uint32_t flags = 0);
	/// Uploads what was locked for writing. Returns false if the level was not locked.
	bool unlock(uint32_t level);
	bool isLocked(uint32_t level) const { return m_levels[level].locked; }

	/// Replaces the palette of a P8 / A8P8 texture and uploads every level again.
	void setPalette(const uint32_t* palette);

private:
	struct Level
	{
		uint32_t width = 0, height = 0;
		uint32_t pitch = 0, rows = 0;    ///< of the system memory copy (Direct3D 8 format)
		std::vector<uint8_t> copy;       ///< empty for render targets until locked
		bool locked = false;
		bool readOnly = false;
		rhi::Rect lockRect;
	};

	TextureResource(rhi::Device& device, const TextureCreateInfo& info) : m_device(device), m_info(info) {}
	bool readBack(uint32_t level);
	void upload(uint32_t level, const rhi::Rect& rect);

	rhi::Device& m_device;
	TextureCreateInfo m_info;
	TextureStorage m_storage;
	std::unique_ptr<rhi::Texture> m_texture;
	std::vector<Level> m_levels;
	std::vector<uint32_t> m_palette;
	std::vector<uint8_t> m_scratch; ///< converted texels on their way to the GPU
};

} // namespace render
