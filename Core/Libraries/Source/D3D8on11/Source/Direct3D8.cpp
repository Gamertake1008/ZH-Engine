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

// Direct3D8.cpp

#include "Direct3D8.h"
#include "Device8.h"

#include "RHI/RHI.h"

namespace d3d8on11
{

ULONG Direct3D8::Release()
{
	const ULONG refs = --m_refs;
	if (refs == 0)
		delete this;
	return refs;
}

HRESULT Direct3D8::CreateDevice(UINT adapter, D3DDEVTYPE type, HWND focus, DWORD behavior, D3DPRESENT_PARAMETERS* pp,
	IDirect3DDevice8** device)
{
	if (!device || !pp || adapter >= m_real->GetAdapterCount())
		return D3DERR_INVALIDCALL;
	*device = nullptr;

	// Only what Direct3D 8 would accept: the engine checks its choice with these first.
	D3DDISPLAYMODE desktop = {};
	m_real->GetAdapterDisplayMode(adapter, &desktop);
	const D3DFORMAT display = pp->Windowed ? desktop.Format : pp->BackBufferFormat;
	if (FAILED(m_real->CheckDeviceType(adapter, type, display, pp->BackBufferFormat, pp->Windowed)))
		return D3DERR_NOTAVAILABLE;
	if (pp->BackBufferFormat != D3DFMT_A8R8G8B8 && pp->BackBufferFormat != D3DFMT_X8R8G8B8)
		return D3DERR_NOTAVAILABLE; // 16-bit back buffers: not supported on Direct3D 11 so far

	HWND window = pp->hDeviceWindow ? pp->hDeviceWindow : focus;
	RECT client = {};
	GetClientRect(window, &client);
	rhi::DeviceDesc desc;
	desc.windowHandle = window;
	desc.width = pp->BackBufferWidth ? pp->BackBufferWidth : UINT(client.right - client.left);
	desc.height = pp->BackBufferHeight ? pp->BackBufferHeight : UINT(client.bottom - client.top);
	desc.fullscreen = !pp->Windowed;
	// Windowed Direct3D 8 presents by copying, without waiting for the vertical blank.
	desc.vsync = !pp->Windowed && pp->FullScreen_PresentationInterval != D3DPRESENT_INTERVAL_IMMEDIATE;
	std::string error;
	std::unique_ptr<rhi::Device> d = rhi::createD3D11Device(desc, &error);
	if (!d)
	{
		OutputDebugStringA(("D3D8on11: Direct3D 11 device: " + error + "\n").c_str());
		return D3DERR_NOTAVAILABLE;
	}

	D3DPRESENT_PARAMETERS used = *pp;
	used.BackBufferWidth = desc.width;
	used.BackBufferHeight = desc.height;
	D3DDEVICE_CREATION_PARAMETERS creation = { adapter, type, focus, behavior };
	Device8* dev = new Device8(this, std::move(d), used, creation);
	if (!dev->valid())
	{
		dev->Release();
		return D3DERR_NOTAVAILABLE;
	}
	*pp = used;
	*device = dev;
	return D3D_OK;
}

IDirect3D8* WINAPI create(UINT sdkVersion)
{
	// The real runtime answers the adapter, mode and caps questions.
	static HMODULE library = LoadLibraryA("d3d8.dll");
	if (!library)
		return nullptr;
	using CreateFn = IDirect3D8*(WINAPI*)(UINT);
	const CreateFn createReal = reinterpret_cast<CreateFn>(GetProcAddress(library, "Direct3DCreate8"));
	IDirect3D8* real = createReal ? createReal(sdkVersion) : nullptr;
	return real ? new Direct3D8(real) : nullptr;
}

} // namespace d3d8on11
