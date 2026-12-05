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

// DeviceResources.cpp

#include "Render/DeviceResources.h"

#include <algorithm>
#include <cstring>

namespace render
{

namespace
{

void setError(std::string* error, const std::string& text)
{
	if (error)
		*error = text;
}

uint32_t fullChainLength(uint32_t width, uint32_t height, uint32_t depth)
{
	uint32_t levels = 1;
	for (uint32_t size = std::max({ width, height, depth }); size > 1; size >>= 1)
		++levels;
	return levels;
}

uint32_t blockSize(uint32_t format)
{
	const TextureFormatInfo* info = textureFormatInfo(format);
	return info && info->compressed ? 4 : 1;
}

/// Checks a rectangle against a level of width x height (DXT: on block boundaries
/// except at the right and bottom edge) and returns the byte offset of its first texel.
bool rectOffset(uint32_t format, uint32_t width, uint32_t height, uint32_t pitch, const SurfaceRect* rect, size_t& offset)
{
	offset = 0;
	if (!rect)
		return true;
	const uint32_t block = blockSize(format);
	const SurfaceRect& r = *rect;
	if (r.left >= r.right || r.top >= r.bottom || r.right > width || r.bottom > height)
		return false;
	if (r.left % block || r.top % block || (r.right % block && r.right != width) || (r.bottom % block && r.bottom != height))
		return false;
	offset = size_t(r.top / block) * pitch + size_t(r.left / block) * textureFormatInfo(format)->bytes;
	return true;
}

/// Locks a whole surface and describes it for SurfaceOps.
struct WholeLock
{
	Surface& surface;
	SurfaceView view;
	bool ok = false;

	WholeLock(Surface& s, uint32_t flags) : surface(s)
	{
		const LevelLock l = s.lock(nullptr, flags);
		ok = l.bits != nullptr;
		view = { s.format(), l.bits, l.pitch, s.width(), s.height() };
	}
	~WholeLock()
	{
		if (ok)
			surface.unlock();
	}
};

} // namespace

//-----------------------------------------------------------------------------
// Texture
//-----------------------------------------------------------------------------

bool Texture::makeLevels(uint32_t width, uint32_t height, uint32_t depth, uint32_t mipLevels, uint32_t faces)
{
	const uint32_t full = fullChainLength(width, height, depth);
	const uint32_t count = mipLevels == 0 ? full : std::min(mipLevels, full);
	m_faces = faces;
	m_levels.resize(count);
	for (uint32_t i = 0; i < count; ++i)
	{
		Level& l = m_levels[i];
		l.width = std::max(1u, width >> i);
		l.height = std::max(1u, height >> i);
		l.depth = std::max(1u, depth >> i);
		if (m_kind == TextureKind::Depth)
			continue;
		l.pitch = sourceRowPitch(m_format, l.width);
		l.rows = sourceRowCount(m_format, l.height);
		if (m_kind == TextureKind::Cube || m_kind == TextureKind::Volume)
			for (uint32_t f = 0; f < faces; ++f)
				l.data[f].assign(size_t(l.pitch) * l.rows * l.depth, 0);
	}
	return true;
}

Texture* Texture::create2D(rhi::Device& device, const TextureFormatSupport& support, uint32_t width, uint32_t height,
	uint32_t format, uint32_t mipLevels, TexturePool pool, bool renderTarget, std::string* error)
{
	TextureCreateInfo info;
	info.format = format;
	info.width = width;
	info.height = height;
	info.mipLevels = mipLevels;
	info.renderTarget = renderTarget;
	info.systemMemory = pool == TexturePool::SystemMemory && !renderTarget;
	std::unique_ptr<TextureResource> resource = TextureResource::create(device, info, support, error);
	if (!resource)
		return nullptr;
	Texture* t = new Texture(TextureKind::Texture2D, pool, format);
	t->makeLevels(width, height, 1, resource->levelCount(), 1);
	t->m_resource = std::move(resource);
	return t;
}

Texture* Texture::createDepth(rhi::Device& device, uint32_t width, uint32_t height, rhi::Format depthFormat,
	uint32_t d3dFormat, std::string* error)
{
	rhi::TextureDesc desc;
	desc.width = width;
	desc.height = height;
	desc.mipLevels = 1;
	desc.format = depthFormat;
	desc.bind = rhi::BindFlags::DepthStencil;
	desc.debugName = "DepthTexture";
	std::unique_ptr<rhi::Texture> depth = device.createTexture(desc);
	if (!depth)
	{
		setError(error, "Texture: " + device.lastError());
		return nullptr;
	}
	Texture* t = new Texture(TextureKind::Depth, TexturePool::Default, d3dFormat);
	t->makeLevels(width, height, 1, 1, 1);
	t->m_depth = std::move(depth);
	return t;
}

Texture* Texture::createCube(uint32_t size, uint32_t format, uint32_t mipLevels, TexturePool pool, std::string* error)
{
	if (!textureFormatInfo(format) || size == 0)
	{
		setError(error, "Texture: unknown format or empty size");
		return nullptr;
	}
	Texture* t = new Texture(TextureKind::Cube, pool, format);
	t->makeLevels(size, size, 1, mipLevels, 6);
	return t;
}

Texture* Texture::createVolume(uint32_t width, uint32_t height, uint32_t depth, uint32_t format, uint32_t mipLevels,
	TexturePool pool, std::string* error)
{
	const TextureFormatInfo* info = textureFormatInfo(format);
	if (!info || info->compressed || width == 0 || height == 0 || depth == 0)
	{
		setError(error, "Texture: unknown format or empty size");
		return nullptr;
	}
	Texture* t = new Texture(TextureKind::Volume, pool, format);
	t->makeLevels(width, height, depth, mipLevels, 1);
	return t;
}

uint32_t Texture::levelSizeBytes(uint32_t level) const
{
	const Level& l = m_levels[level];
	if (m_kind == TextureKind::Depth)
		return l.width * l.height * 4;
	// Direct3D 8 reports rows padded to 4 bytes (a 1x1 R5G6B5 level has 4 bytes).
	return ((l.pitch + 3) & ~3u) * l.rows * l.depth;
}

LevelLock Texture::lock(uint32_t face, uint32_t level, const SurfaceRect* rect, uint32_t flags)
{
	if (level >= m_levels.size() || face >= m_faces || m_kind == TextureKind::Depth)
		return {};
	Level& l = m_levels[level];
	if (m_resource)
	{
		rhi::Rect r;
		if (rect)
			r = { int32_t(rect->left), int32_t(rect->top), int32_t(rect->right), int32_t(rect->bottom) };
		const LockedRect locked = m_resource->lock(level, rect ? &r : nullptr, flags);
		return { locked.bits, locked.pitch, locked.pitch * l.rows };
	}
	if (l.locked[face])
		return {};
	size_t offset = 0;
	if (m_kind == TextureKind::Volume ? rect != nullptr : !rectOffset(m_format, l.width, l.height, l.pitch, rect, offset))
		return {};
	l.locked[face] = true;
	return { l.data[face].data() + offset, l.pitch, l.pitch * l.rows };
}

bool Texture::unlock(uint32_t face, uint32_t level)
{
	if (level >= m_levels.size() || face >= m_faces)
		return false;
	if (m_resource)
		return m_resource->unlock(level);
	if (!m_levels[level].locked[face])
		return false;
	m_levels[level].locked[face] = false;
	return true;
}

rhi::Texture* Texture::gpuTexture() const
{
	if (m_resource)
		return m_resource->gpuTexture();
	return m_depth.get();
}

uint32_t Texture::setPriority(uint32_t priority)
{
	const uint32_t old = m_priority;
	// Direct3D 8 keeps a priority only for managed resources.
	if (m_pool == TexturePool::Managed)
		m_priority = priority;
	return old;
}

//-----------------------------------------------------------------------------
// Surface
//-----------------------------------------------------------------------------

Surface* Surface::createImage(uint32_t width, uint32_t height, uint32_t format, std::string* error)
{
	if (!textureFormatInfo(format) || width == 0 || height == 0)
	{
		setError(error, "Surface: unknown format or empty size");
		return nullptr;
	}
	Surface* s = new Surface;
	s->m_width = width;
	s->m_height = height;
	s->m_format = format;
	s->m_pitch = sourceRowPitch(format, width);
	s->m_image.assign(size_t(s->m_pitch) * sourceRowCount(format, height), 0);
	return s;
}

Surface* Surface::createLevel(Texture& texture, uint32_t level)
{
	if (level >= texture.levelCount() || (texture.kind() != TextureKind::Texture2D && texture.kind() != TextureKind::Depth))
		return nullptr;
	Surface* s = new Surface;
	s->m_width = texture.levelWidth(level);
	s->m_height = texture.levelHeight(level);
	s->m_format = texture.format();
	s->m_texture = &texture;
	s->m_level = level;
	texture.addRef();
	return s;
}

Surface::~Surface()
{
	if (m_texture)
		m_texture->release();
}

LevelLock Surface::lock(const SurfaceRect* rect, uint32_t flags)
{
	if (m_texture)
		return m_texture->lock(0, m_level, rect, flags);
	size_t offset = 0;
	if (m_locked || !rectOffset(m_format, m_width, m_height, m_pitch, rect, offset))
		return {};
	m_locked = true;
	return { m_image.data() + offset, m_pitch, 0 };
}

bool Surface::unlock()
{
	if (m_texture)
		return m_texture->unlock(0, m_level);
	if (!m_locked)
		return false;
	m_locked = false;
	return true;
}

//-----------------------------------------------------------------------------
// Operations
//-----------------------------------------------------------------------------

bool copySurfaceRects(Surface& src, const SurfaceRect* rects, uint32_t count, Surface& dst, const SurfacePoint* points)
{
	if (src.format() != dst.format())
		return false;
	const uint32_t format = src.format();
	const uint32_t block = blockSize(format);
	const uint32_t bytes = textureFormatInfo(format)->bytes;

	const SurfaceRect whole = { 0, 0, src.width(), src.height() };
	const SurfacePoint origin;
	if (count == 0)
	{
		rects = &whole;
		points = &origin;
		count = 1;
	}

	const bool same = &src == &dst;
	WholeLock s(src, same ? 0 : 0x10 /* D3DLOCK_READONLY */);
	if (!s.ok)
		return false;
	SurfaceView d = s.view;
	std::unique_ptr<WholeLock> dLock;
	if (!same)
	{
		dLock = std::make_unique<WholeLock>(dst, 0);
		if (!dLock->ok)
			return false;
		d = dLock->view;
	}

	for (uint32_t i = 0; i < count; ++i)
	{
		const SurfaceRect& r = rects[i];
		const SurfacePoint& p = points ? points[i] : SurfacePoint{ r.left, r.top };
		const uint32_t w = r.right - r.left, h = r.bottom - r.top;
		if (r.left >= r.right || r.top >= r.bottom || r.right > src.width() || r.bottom > src.height()
			|| p.x + w > dst.width() || p.y + h > dst.height())
			return false;
		if (r.left % block || r.top % block || p.x % block || p.y % block)
			return false;
		const uint32_t rowBytes = ((w + block - 1) / block) * bytes;
		const uint32_t rows = (h + block - 1) / block;
		const uint8_t* from = static_cast<const uint8_t*>(s.view.bits) + size_t(r.top / block) * s.view.pitch + size_t(r.left / block) * bytes;
		uint8_t* to = static_cast<uint8_t*>(d.bits) + size_t(p.y / block) * d.pitch + size_t(p.x / block) * bytes;
		for (uint32_t y = 0; y < rows; ++y)
			std::memmove(to + size_t(y) * d.pitch, from + size_t(y) * s.view.pitch, rowBytes);
	}
	return true;
}

bool loadSurfaceFromSurface(Surface& dst, const SurfaceRect& dstRect, Surface& src, const SurfaceRect& srcRect,
	SurfaceFilter filter)
{
	if (&src == &dst)
		return false;
	WholeLock s(src, 0x10 /* D3DLOCK_READONLY */);
	if (!s.ok)
		return false;
	WholeLock d(dst, 0);
	if (!d.ok)
		return false;
	return loadSurface(d.view, &dstRect, s.view, &srcRect, filter);
}

bool updateTexture(Texture& src, Texture& dst)
{
	if (src.kind() != dst.kind() || src.format() != dst.format() || src.levelCount() == 0 || dst.levelCount() == 0
		|| src.levelWidth(0) != dst.levelWidth(0) || src.levelHeight(0) != dst.levelHeight(0))
		return false;
	const uint32_t faces = src.kind() == TextureKind::Cube ? 6 : 1;
	const uint32_t levels = std::min(src.levelCount(), dst.levelCount());
	for (uint32_t f = 0; f < faces; ++f)
	{
		for (uint32_t level = 0; level < levels; ++level)
		{
			const LevelLock s = src.lock(f, level, nullptr, 0x10 /* D3DLOCK_READONLY */);
			if (!s.bits)
				return false;
			const LevelLock d = dst.lock(f, level, nullptr, 0x2000 /* D3DLOCK_DISCARD */);
			if (!d.bits)
			{
				src.unlock(f, level);
				return false;
			}
			const size_t bytes = src.levelSizeBytes(level);
			std::memcpy(d.bits, s.bits, std::min(bytes, size_t(dst.levelSizeBytes(level))));
			dst.unlock(f, level);
			src.unlock(f, level);
		}
	}
	return true;
}

bool generateMipLevels(Texture& texture)
{
	if (texture.kind() != TextureKind::Texture2D && texture.kind() != TextureKind::Cube)
		return false;
	const uint32_t faces = texture.kind() == TextureKind::Cube ? 6 : 1;
	const uint32_t levels = texture.levelCount();
	bool ok = true;
	for (uint32_t f = 0; f < faces && ok; ++f)
	{
		std::vector<SurfaceView> views(levels);
		uint32_t locked = 0;
		for (; locked < levels; ++locked)
		{
			const LevelLock l = texture.lock(f, locked, nullptr, locked == 0 ? 0x10 /* D3DLOCK_READONLY */ : 0);
			if (!l.bits)
				break;
			views[locked] = { texture.format(), l.bits, l.pitch, texture.levelWidth(locked), texture.levelHeight(locked) };
		}
		ok = locked == levels && filterMipChain(views, SurfaceFilter::Box);
		for (uint32_t i = 0; i < locked; ++i)
			texture.unlock(f, i);
	}
	return ok;
}

} // namespace render
