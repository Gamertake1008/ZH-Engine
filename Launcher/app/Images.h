// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: the pictures in the background. They are JPEG files built into the exe as
// resources (see Launcher.rc) and decoded with the Windows Imaging Component, so the launcher
// needs no picture library of its own.

#pragma once

#include "../core/WinCommon.h"

#include <d3d11.h>
#include <wincodec.h>

#include <vector>

struct LoadedImage
{
	ID3D11ShaderResourceView *view = nullptr;
	int width = 0;
	int height = 0;
};

namespace images
{

template <typename T>
void release(T *&object)
{
	if (object)
	{
		object->Release();
		object = nullptr;
	}
}

// Decodes the RCDATA resource `id` into a texture. COM must be initialised.
inline bool loadResource(ID3D11Device *device, int id, LoadedImage &out)
{
	HRSRC resource = FindResourceW(nullptr, MAKEINTRESOURCEW(id), MAKEINTRESOURCEW(10)); // RT_RCDATA
	if (resource == nullptr)
		return false;
	HGLOBAL loaded = LoadResource(nullptr, resource);
	const DWORD size = SizeofResource(nullptr, resource);
	const void *bytes = loaded ? LockResource(loaded) : nullptr;
	if (bytes == nullptr || size == 0)
		return false;

	IWICImagingFactory *factory = nullptr;
	IWICStream *stream = nullptr;
	IWICBitmapDecoder *decoder = nullptr;
	IWICBitmapFrameDecode *frame = nullptr;
	IWICFormatConverter *converter = nullptr;
	bool ok = false;
	UINT width = 0, height = 0;
	std::vector<unsigned char> pixels;

	if (SUCCEEDED(CoCreateInstance(CLSID_WICImagingFactory, nullptr, CLSCTX_INPROC_SERVER, IID_PPV_ARGS(&factory)))
		&& SUCCEEDED(factory->CreateStream(&stream))
		&& SUCCEEDED(stream->InitializeFromMemory(static_cast<BYTE *>(const_cast<void *>(bytes)), size))
		&& SUCCEEDED(factory->CreateDecoderFromStream(stream, nullptr, WICDecodeMetadataCacheOnDemand, &decoder))
		&& SUCCEEDED(decoder->GetFrame(0, &frame)) && SUCCEEDED(factory->CreateFormatConverter(&converter))
		&& SUCCEEDED(converter->Initialize(frame, GUID_WICPixelFormat32bppRGBA, WICBitmapDitherTypeNone, nullptr, 0.0,
			WICBitmapPaletteTypeCustom))
		&& SUCCEEDED(converter->GetSize(&width, &height)) && width > 0 && height > 0 && width <= 8192 && height <= 8192)
	{
		pixels.resize(static_cast<size_t>(width) * height * 4);
		ok = SUCCEEDED(converter->CopyPixels(nullptr, width * 4, static_cast<UINT>(pixels.size()), pixels.data()));
	}
	release(converter);
	release(frame);
	release(decoder);
	release(stream);
	release(factory);
	if (!ok)
		return false;

	D3D11_TEXTURE2D_DESC desc{};
	desc.Width = width;
	desc.Height = height;
	desc.MipLevels = 1;
	desc.ArraySize = 1;
	desc.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
	desc.SampleDesc.Count = 1;
	desc.Usage = D3D11_USAGE_IMMUTABLE;
	desc.BindFlags = D3D11_BIND_SHADER_RESOURCE;
	D3D11_SUBRESOURCE_DATA data{};
	data.pSysMem = pixels.data();
	data.SysMemPitch = width * 4;
	ID3D11Texture2D *texture = nullptr;
	if (FAILED(device->CreateTexture2D(&desc, &data, &texture)))
		return false;
	const HRESULT result = device->CreateShaderResourceView(texture, nullptr, &out.view);
	texture->Release();
	if (FAILED(result))
		return false;
	out.width = static_cast<int>(width);
	out.height = static_cast<int>(height);
	return true;
}

inline void releaseAll(std::vector<LoadedImage> &list)
{
	for (LoadedImage &image : list)
		release(image.view);
	list.clear();
}

} // namespace images
