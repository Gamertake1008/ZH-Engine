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

// BufferResource.h
// A vertex or index buffer with the behaviour of a Direct3D 8 buffer, on Direct3D 11.
//
// The engine uses two kinds (WW3D2/dx8vertexbuffer.cpp, dx8indexbuffer.cpp):
//  - static buffers (managed pool): written once or now and then through
//    WriteLock (whole buffer) or AppendLock (a range);
//  - dynamic buffers (DynamicVBAccessClass / DynamicIBAccessClass and the water,
//    snow and shadow code): a ring that is locked with DISCARD when it starts over
//    and NOOVERWRITE for every following range, every frame.
//
// Both keep a system memory mirror of the whole buffer and lock() returns a pointer
// into it, so locked memory is ordinary memory (no Direct3D call is held open while
// game code writes). unlock() moves the locked range to the GPU:
//  - static:  UpdateSubresource of the range (default-usage buffer);
//  - dynamic: Map with DISCARD or NO_OVERWRITE as the lock asked, copy the range;
//             a lock without either flag must keep the old content in sync with
//             the GPU, so it maps with DISCARD and copies the whole mirror.

#pragma once

#include "RHI/RHI.h"

#include <memory>
#include <string>
#include <vector>

namespace render
{

enum class BufferKind : uint8_t
{
	Vertex,
	Index16,
	Index32,
};

struct BufferCreateInfo
{
	BufferKind kind = BufferKind::Vertex;
	uint32_t sizeBytes = 0;
	bool dynamic = false;          ///< D3DUSAGE_DYNAMIC
	const char* debugName = nullptr;
};

/// Lock flags (D3DLOCK_*) that matter for buffers.
namespace bufferLock
{
constexpr uint32_t ReadOnly = 0x10;
constexpr uint32_t NoOverwrite = 0x1000;
constexpr uint32_t Discard = 0x2000;
}

class BufferResource
{
public:
	static std::unique_ptr<BufferResource> create(rhi::Device& device, const BufferCreateInfo& info, std::string* error = nullptr);

	uint32_t sizeBytes() const { return m_info.sizeBytes; }
	BufferKind kind() const { return m_info.kind; }
	bool isDynamic() const { return m_info.dynamic; }
	rhi::Buffer* gpuBuffer() const { return m_buffer.get(); }
	rhi::Format indexFormat() const { return m_info.kind == BufferKind::Index32 ? rhi::Format::R32_UInt : rhi::Format::R16_UInt; }

	/// Locks sizeBytes bytes from offset (sizeBytes 0 = to the end), like IDirect3DVertexBuffer8::Lock.
	/// Returns nullptr if already locked or the range is outside the buffer.
	void* lock(uint32_t offset, uint32_t sizeBytes, uint32_t flags = 0);
	/// Sends the locked range to the GPU. Returns false if the buffer was not locked.
	bool unlock();
	bool isLocked() const { return m_locked; }

private:
	BufferResource(rhi::Device& device, const BufferCreateInfo& info) : m_device(device), m_info(info) {}

	rhi::Device& m_device;
	BufferCreateInfo m_info;
	std::unique_ptr<rhi::Buffer> m_buffer;
	std::vector<uint8_t> m_mirror;
	bool m_locked = false;
	uint32_t m_lockOffset = 0, m_lockSize = 0, m_lockFlags = 0;
};

} // namespace render
