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

// Direct3D8.h
// IDirect3D8 of D3D8on11. Adapters, display modes, format checks and caps are those of
// the real Direct3D 8 runtime (d3d8.dll, no device is created there), so the engine
// chooses the same formats and code paths as with Direct3D 8. CreateDevice makes a
// Direct3D 11 device and a Device8 on it.

#pragma once

#include "D3D8on11/D3D8on11.h"

namespace d3d8on11
{

class Direct3D8 final : public IDirect3D8
{
public:
	explicit Direct3D8(IDirect3D8* real) : m_real(real) {}

	IDirect3D8* real() const { return m_real; }

	STDMETHOD(QueryInterface)(REFIID, void** object) override
	{
		if (object)
			*object = nullptr;
		return E_NOINTERFACE;
	}
	STDMETHOD_(ULONG, AddRef)() override { return ++m_refs; }
	STDMETHOD_(ULONG, Release)() override;

	STDMETHOD(RegisterSoftwareDevice)(void*) override { return D3DERR_INVALIDCALL; }
	STDMETHOD_(UINT, GetAdapterCount)() override { return m_real->GetAdapterCount(); }
	STDMETHOD(GetAdapterIdentifier)(UINT adapter, DWORD flags, D3DADAPTER_IDENTIFIER8* identifier) override
	{
		return m_real->GetAdapterIdentifier(adapter, flags, identifier);
	}
	STDMETHOD_(UINT, GetAdapterModeCount)(UINT adapter) override { return m_real->GetAdapterModeCount(adapter); }
	STDMETHOD(EnumAdapterModes)(UINT adapter, UINT mode, D3DDISPLAYMODE* out) override
	{
		return m_real->EnumAdapterModes(adapter, mode, out);
	}
	STDMETHOD(GetAdapterDisplayMode)(UINT adapter, D3DDISPLAYMODE* mode) override
	{
		return m_real->GetAdapterDisplayMode(adapter, mode);
	}
	STDMETHOD(CheckDeviceType)(UINT adapter, D3DDEVTYPE type, D3DFORMAT display, D3DFORMAT backBuffer, BOOL windowed) override
	{
		return m_real->CheckDeviceType(adapter, type, display, backBuffer, windowed);
	}
	STDMETHOD(CheckDeviceFormat)(UINT adapter, D3DDEVTYPE type, D3DFORMAT adapterFormat, DWORD usage, D3DRESOURCETYPE rtype,
		D3DFORMAT format) override
	{
		return m_real->CheckDeviceFormat(adapter, type, adapterFormat, usage, rtype, format);
	}
	STDMETHOD(CheckDeviceMultiSampleType)(UINT adapter, D3DDEVTYPE type, D3DFORMAT format, BOOL windowed,
		D3DMULTISAMPLE_TYPE multiSample) override
	{
		return m_real->CheckDeviceMultiSampleType(adapter, type, format, windowed, multiSample);
	}
	STDMETHOD(CheckDepthStencilMatch)(UINT adapter, D3DDEVTYPE type, D3DFORMAT adapterFormat, D3DFORMAT target,
		D3DFORMAT depth) override
	{
		return m_real->CheckDepthStencilMatch(adapter, type, adapterFormat, target, depth);
	}
	STDMETHOD(GetDeviceCaps)(UINT adapter, D3DDEVTYPE type, D3DCAPS8* caps) override
	{
		return m_real->GetDeviceCaps(adapter, type, caps);
	}
	STDMETHOD_(HMONITOR, GetAdapterMonitor)(UINT adapter) override { return m_real->GetAdapterMonitor(adapter); }
	STDMETHOD(CreateDevice)(UINT adapter, D3DDEVTYPE type, HWND focus, DWORD behavior, D3DPRESENT_PARAMETERS* pp,
		IDirect3DDevice8** device) override;

private:
	~Direct3D8() { m_real->Release(); }
	ULONG m_refs = 1;
	IDirect3D8* m_real;
};

} // namespace d3d8on11
