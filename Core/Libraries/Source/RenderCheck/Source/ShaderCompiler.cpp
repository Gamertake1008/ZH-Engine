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


// ShaderCompiler.cpp

#include "RenderCheck/ShaderCompiler.h"

#include <windows.h>
#include <d3dcompiler.h>

namespace render
{

bool compileHlsl(std::string_view source, const char* entry, const char* profile, const char* name, std::vector<uint8_t>& bytecode,
	std::string* error)
{
	ID3DBlob* code = nullptr;
	ID3DBlob* messages = nullptr;
	const UINT flags = D3DCOMPILE_OPTIMIZATION_LEVEL3 | D3DCOMPILE_PACK_MATRIX_ROW_MAJOR;
	const HRESULT hr = D3DCompile(source.data(), source.size(), name, nullptr, nullptr, entry, profile, flags, 0, &code, &messages);
	if (FAILED(hr) || !code)
	{
		if (error)
		{
			*error = "D3DCompile " + std::string(name ? name : "") + ": ";
			if (messages)
				error->append(static_cast<const char*>(messages->GetBufferPointer()), messages->GetBufferSize());
			else
				error->append("HRESULT " + std::to_string(hr));
		}
		if (messages)
			messages->Release();
		if (code)
			code->Release();
		return false;
	}
	const uint8_t* p = static_cast<const uint8_t*>(code->GetBufferPointer());
	bytecode.assign(p, p + code->GetBufferSize());
	code->Release();
	if (messages)
		messages->Release();
	return true;
}

} // namespace render
