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

// TextureResource.cpp

#include "Render/TextureResource.h"

#include <algorithm>
#include <cstring>

namespace render
{

namespace
{

uint32_t fullChainLength(uint32_t width, uint32_t height)
{
	uint32_t levels = 1;
	for (uint32_t size = std::max(width, height); size > 1; size >>= 1)
		++levels;
	return levels;
}

void setError(std::string* error, const std::string& text)
{
	if (error)
		*error = text;
}

} // namespace

std::unique_ptr<TextureResource> TextureResource::create(rhi::Device& device, const TextureCreateInfo& info,
	const TextureFormatSupport& support, std::string* error)
{
	const TextureFormatInfo* formatInfo = textureFormatInfo(info.format);
	if (!formatInfo || info.width == 0 || info.height == 0)
	{
		setError(error, "TextureResource: unknown format or empty size");
		return nullptr;
	}
	std::unique_ptr<TextureResource> t(new TextureResource(device, info));
	t->m_storage = chooseTextureStorage(info.format, info.width, info.height, support);
	if (t->m_storage.format == rhi::Format::Unknown)
	{
		setError(error, std::string("TextureResource: no Direct3D 11 storage for ") + formatInfo->name);
		return nullptr;
	}
	if (info.renderTarget)
	{
		// The GPU writes render targets, so their storage must be the Direct3D 8 layout itself.
		if (t->m_storage.conversion != TextureConversion::None && t->m_storage.conversion != TextureConversion::SetAlpha)
		{
			setError(error, std::string("TextureResource: format cannot be a render target: ") + formatInfo->name);
			return nullptr;
		}
		if (!device.isFormatSupported(t->m_storage.format, rhi::BindFlags::RenderTarget))
		{
			setError(error, std::string("TextureResource: render target format not supported: ") + formatInfo->name);
			return nullptr;
		}
	}
	if (formatInfo->paletted)
		t->m_palette.assign(info.palette ? info.palette : nullptr, info.palette ? info.palette + 256 : nullptr);
	if (formatInfo->paletted && t->m_palette.empty())
		t->m_palette.assign(256, 0xFF000000u);

	const uint32_t levelCount = info.mipLevels == 0 ? fullChainLength(info.width, info.height)
		: std::min(info.mipLevels, fullChainLength(info.width, info.height));
	t->m_levels.resize(levelCount);
	for (uint32_t i = 0; i < levelCount; ++i)
	{
		Level& l = t->m_levels[i];
		l.width = std::max(1u, info.width >> i);
		l.height = std::max(1u, info.height >> i);
		l.pitch = sourceRowPitch(info.format, l.width);
		l.rows = sourceRowCount(info.format, l.height);
		if (!info.renderTarget)
			l.copy.assign(size_t(l.pitch) * l.rows, 0);
	}

	rhi::TextureDesc td;
	td.width = info.width;
	td.height = info.height;
	td.mipLevels = levelCount;
	td.format = t->m_storage.format;
	td.bind = info.renderTarget ? (rhi::BindFlags::ShaderResource | rhi::BindFlags::RenderTarget) : rhi::BindFlags::ShaderResource;
	td.usage = rhi::ResourceUsage::Default;
	td.debugName = info.debugName;

	// Ordinary textures start with defined content: the (zeroed) copy, converted.
	std::vector<std::vector<uint8_t>> initial;
	std::vector<rhi::SubresourceData> init;
	if (!info.renderTarget)
	{
		initial.resize(levelCount);
		for (uint32_t i = 0; i < levelCount; ++i)
		{
			const Level& l = t->m_levels[i];
			const uint32_t pitch = rhi::rowPitch(td.format, l.width);
			initial[i].resize(size_t(pitch) * rhi::rowCount(td.format, l.height));
			convertTextureLevel(info.format, t->m_storage, l.copy.data(), l.pitch, initial[i].data(), pitch, l.width, l.height,
				t->m_palette.empty() ? nullptr : t->m_palette.data());
			init.push_back({ initial[i].data(), pitch });
		}
	}
	if (info.systemMemory)
		return t;
	t->m_texture = device.createTexture(td, init);
	if (!t->m_texture)
	{
		setError(error, "TextureResource: " + device.lastError());
		return nullptr;
	}
	return t;
}

LockedRect TextureResource::lock(uint32_t level, const rhi::Rect* rect, uint32_t flags)
{
	if (level >= m_levels.size() || m_levels[level].locked)
		return {};
	Level& l = m_levels[level];
	const TextureFormatInfo* info = textureFormatInfo(m_info.format);
	const uint32_t block = info->compressed ? 4 : 1;

	rhi::Rect r = { 0, 0, int32_t(l.width), int32_t(l.height) };
	if (rect)
	{
		r = *rect;
		const bool aligned = r.left % block == 0 && r.top % block == 0
			&& (r.right % block == 0 || r.right == int32_t(l.width)) && (r.bottom % block == 0 || r.bottom == int32_t(l.height));
		if (r.left < 0 || r.top < 0 || r.right > int32_t(l.width) || r.bottom > int32_t(l.height)
			|| r.left >= r.right || r.top >= r.bottom || !aligned)
			return {};
	}

	if (m_info.renderTarget)
	{
		// Whole-level discard needs no read; anything else sees what the GPU drew.
		const bool wholeLevel = r.left == 0 && r.top == 0 && r.right == int32_t(l.width) && r.bottom == int32_t(l.height);
		if (!((flags & lock::Discard) && wholeLevel) && !readBack(level))
			return {};
		if (l.copy.empty())
			l.copy.assign(size_t(l.pitch) * l.rows, 0);
	}

	l.locked = true;
	l.readOnly = (flags & lock::ReadOnly) != 0;
	l.lockRect = r;
	const size_t offset = size_t(r.top / block) * l.pitch + size_t(r.left / block) * info->bytes;
	return { l.copy.data() + offset, l.pitch };
}

bool TextureResource::unlock(uint32_t level)
{
	if (level >= m_levels.size() || !m_levels[level].locked)
		return false;
	Level& l = m_levels[level];
	l.locked = false;
	if (!l.readOnly && m_texture)
		upload(level, l.lockRect);
	return true;
}

void TextureResource::setPalette(const uint32_t* palette)
{
	if (!textureFormatInfo(m_info.format)->paletted || !palette)
		return;
	m_palette.assign(palette, palette + 256);
	for (uint32_t i = 0; i < m_levels.size(); ++i)
		if (!m_levels[i].copy.empty() && m_texture)
			upload(i, { 0, 0, int32_t(m_levels[i].width), int32_t(m_levels[i].height) });
}

bool TextureResource::readBack(uint32_t level)
{
	Level& l = m_levels[level];
	std::vector<uint8_t> data;
	if (!m_device.readTexture(m_texture.get(), level, data))
		return false;
	// Render target storage has the Direct3D 8 layout (checked in create), so the bytes are the texels.
	l.copy.resize(size_t(l.pitch) * l.rows);
	const uint32_t storagePitch = rhi::rowPitch(m_storage.format, l.width);
	for (uint32_t y = 0; y < l.rows; ++y)
		std::memcpy(l.copy.data() + size_t(y) * l.pitch, data.data() + size_t(y) * storagePitch, l.pitch);
	return true;
}

void TextureResource::upload(uint32_t level, const rhi::Rect& rect)
{
	Level& l = m_levels[level];
	const TextureFormatInfo* info = textureFormatInfo(m_info.format);
	// Compressed storage takes whole blocks; a level smaller than one block is replaced whole.
	const bool compressedStorage = m_storage.format == rhi::Format::BC1_UNorm || m_storage.format == rhi::Format::BC2_UNorm
		|| m_storage.format == rhi::Format::BC3_UNorm;
	rhi::Rect r = rect;
	if (compressedStorage && (l.width % 4 != 0 || l.height % 4 != 0))
		r = { 0, 0, int32_t(l.width), int32_t(l.height) };

	const uint32_t width = uint32_t(r.right - r.left);
	const uint32_t height = uint32_t(r.bottom - r.top);
	const uint32_t block = info->compressed ? 4 : 1;
	const uint8_t* src = l.copy.data() + size_t(r.top / block) * l.pitch + size_t(r.left / block) * info->bytes;

	const uint32_t dstPitch = rhi::rowPitch(m_storage.format, width);
	m_scratch.resize(size_t(dstPitch) * rhi::rowCount(m_storage.format, height));
	convertTextureLevel(m_info.format, m_storage, src, l.pitch, m_scratch.data(), dstPitch, width, height,
		m_palette.empty() ? nullptr : m_palette.data());

	const bool whole = r.left == 0 && r.top == 0 && width == l.width && height == l.height;
	m_device.context().updateTexture(m_texture.get(), level, whole ? nullptr : &r, m_scratch.data(), dstPitch);
}

} // namespace render
