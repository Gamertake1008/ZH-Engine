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

// BufferResource.cpp

#include "Render/BufferResource.h"

#include <cstring>

namespace render
{

std::unique_ptr<BufferResource> BufferResource::create(rhi::Device& device, const BufferCreateInfo& info, std::string* error)
{
	if (info.sizeBytes == 0)
	{
		if (error)
			*error = "BufferResource: size 0";
		return nullptr;
	}
	std::unique_ptr<BufferResource> b(new BufferResource(device, info));
	b->m_mirror.assign(info.sizeBytes, 0);
	rhi::BufferDesc desc;
	desc.sizeBytes = info.sizeBytes;
	desc.bind = info.kind == BufferKind::Vertex ? rhi::BindFlags::VertexBuffer : rhi::BindFlags::IndexBuffer;
	desc.usage = info.dynamic ? rhi::ResourceUsage::Dynamic : rhi::ResourceUsage::Default;
	desc.debugName = info.debugName;
	b->m_buffer = device.createBuffer(desc, b->m_mirror.data());
	if (!b->m_buffer)
	{
		if (error)
			*error = "BufferResource: " + device.lastError();
		return nullptr;
	}
	return b;
}

void* BufferResource::lock(uint32_t offset, uint32_t sizeBytes, uint32_t flags)
{
	if (m_locked || offset >= m_info.sizeBytes)
		return nullptr;
	if (sizeBytes == 0)
		sizeBytes = m_info.sizeBytes - offset;
	if (sizeBytes > m_info.sizeBytes - offset)
		return nullptr;
	m_locked = true;
	m_lockOffset = offset;
	m_lockSize = sizeBytes;
	m_lockFlags = flags;
	return m_mirror.data() + offset;
}

bool BufferResource::unlock()
{
	if (!m_locked)
		return false;
	m_locked = false;
	if (m_lockFlags & bufferLock::ReadOnly)
		return true;

	rhi::CommandContext& ctx = m_device.context();
	if (!m_info.dynamic)
	{
		ctx.updateBuffer(m_buffer.get(), m_mirror.data() + m_lockOffset, m_lockSize, m_lockOffset);
		return true;
	}

	const bool discard = (m_lockFlags & bufferLock::Discard) != 0;
	const bool noOverwrite = !discard && (m_lockFlags & bufferLock::NoOverwrite) != 0;
	uint8_t* gpu = static_cast<uint8_t*>(ctx.map(m_buffer.get(), noOverwrite ? rhi::MapMode::WriteNoOverwrite : rhi::MapMode::WriteDiscard));
	if (!gpu)
		return false;
	if (discard || noOverwrite)
		std::memcpy(gpu + m_lockOffset, m_mirror.data() + m_lockOffset, m_lockSize);
	else
		std::memcpy(gpu, m_mirror.data(), m_info.sizeBytes); // keep everything: the new copy gets all of it
	ctx.unmap(m_buffer.get());
	return true;
}

} // namespace render
