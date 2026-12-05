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


// ShaderCompiler.h
// HLSL compilation at run time (d3dcompiler_47, part of Windows 8.1 and later).
// Used for shaders that only exist at run time: the game's Direct3D 8 shaders,
// translated by RenderCheck/LegacyShader. The renderer's own shaders are compiled at
// build time (rhi_add_shader).

#pragma once

#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

namespace render
{

/// Compiles HLSL with the same settings as rhi_add_shader (/O3, row-major matrices).
/// profile: vs_5_0 or ps_5_0. On failure the compiler output is in `error`.
bool compileHlsl(std::string_view source, const char* entry, const char* profile, const char* name, std::vector<uint8_t>& bytecode,
	std::string* error);

} // namespace render
