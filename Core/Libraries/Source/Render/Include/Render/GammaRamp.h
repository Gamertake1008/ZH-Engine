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

// GammaRamp.h
// The gamma ramp of the display (IDirect3DDevice8::SetGammaRamp, DX8Wrapper::Set_Gamma).
// Direct3D 8 gave the ramp to the display hardware in full screen: it changed what the
// monitor showed, not the back buffer, so screenshots and the game's frame captures never
// had it. The Direct3D 11 renderer draws the picture through the ramp at the last moment,
// into the swap chain's back buffer, from a copy of the picture the game reads from.

#pragma once

#include "RHI/RHI.h"

#include <cstdint>
#include <memory>
#include <string>

namespace render
{

class GammaRamp
{
public:
	static std::unique_ptr<GammaRamp> create(rhi::Device& device, std::string* error = nullptr);

	/// The ramp as D3DGAMMARAMP: 256 values per channel, 0..65535.
	bool setRamp(rhi::Device& device, const uint16_t red[256], const uint16_t green[256], const uint16_t blue[256]);

	/// Draws source (B8G8R8A8, the back buffer's size) through the ramp into the swap chain's
	/// back buffer. Changes the render targets, pipeline, viewport and pixel shader textures
	/// 0 and 1; the caller binds its own again.
	void apply(rhi::CommandContext& context, const rhi::Texture& source, uint32_t width, uint32_t height) const;

private:
	GammaRamp() = default;

	std::unique_ptr<rhi::Shader> m_vertexShader;
	std::unique_ptr<rhi::Shader> m_pixelShader;
	std::unique_ptr<rhi::Pipeline> m_pipeline;
	std::unique_ptr<rhi::Texture> m_ramp;
};

} // namespace render
