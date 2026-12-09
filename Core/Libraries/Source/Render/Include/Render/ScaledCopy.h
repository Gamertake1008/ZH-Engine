/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2026 TheSuperHackers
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

// ScaledCopy.h
// The profiler's frame images (W3DProfilerFrameCapture, Renderer::Copy_Back_Buffer_Scaled):
// the picture drawn scaled down into a small target and read back. The Direct3D 8 renderer
// drew the back buffer's copy with a quad (bilinear, one level) through a pixel shader that
// swapped red and blue, into an A8R8G8B8 target, so that the bytes in memory were R, G, B, A.
// Here the target is R8G8B8A8: the format stores the bytes in that order, no swap is drawn.

#pragma once

#include "RHI/RHI.h"

#include <cstdint>
#include <memory>
#include <string>
#include <vector>

namespace render
{

class ScaledCopy
{
public:
	static std::unique_ptr<ScaledCopy> create(rhi::Device& device, std::string* error = nullptr);

	/// Draws source (any colour format) scaled to width x height, bilinear, and reads it back:
	/// height rows of width * 4 bytes, R, G, B, A. Changes the render targets, pipeline,
	/// viewport and pixel shader texture and sampler 0; the caller binds its own again.
	bool read(rhi::Device& device, const rhi::Texture& source, uint32_t width, uint32_t height, std::vector<uint8_t>& pixels);

private:
	ScaledCopy() = default;

	std::unique_ptr<rhi::Shader> m_vertexShader;
	std::unique_ptr<rhi::Shader> m_pixelShader;
	std::unique_ptr<rhi::Pipeline> m_pipeline;
	std::unique_ptr<rhi::Sampler> m_sampler;
	std::unique_ptr<rhi::Texture> m_target; // kept for the next image of the same size
};

} // namespace render
