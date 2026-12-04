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

// RHITest.cpp
// Bring-up test for the RHI: window, device, swap chain, buffers, mipmapped
// texture, depth buffer, blending, constant buffers and back buffer capture.
//
// Usage: rhitest [--frames N] [--screenshot file.bmp] [--width W] [--height H] [--debug]
// Without --frames it runs until the window is closed.

#include "RHI/RHI.h"

#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdlib>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

#include "g_RHITest_VS.h"
#include "g_RHITest_PS.h"

namespace
{

struct Vertex
{
	float position[3];
	uint32_t color; // BGRA, like D3DCOLOR
	float uv[2];
};

struct Mat4
{
	float m[4][4];
};

Mat4 multiply(const Mat4& a, const Mat4& b)
{
	Mat4 r = {};
	for (int i = 0; i < 4; ++i)
		for (int j = 0; j < 4; ++j)
			for (int k = 0; k < 4; ++k)
				r.m[i][j] += a.m[i][k] * b.m[k][j];
	return r;
}

Mat4 rotationY(float angle)
{
	const float c = std::cos(angle), s = std::sin(angle);
	return { { { c, 0, -s, 0 }, { 0, 1, 0, 0 }, { s, 0, c, 0 }, { 0, 0, 0, 1 } } };
}

Mat4 translation(float x, float y, float z)
{
	return { { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 }, { x, y, z, 1 } } };
}

/// Left-handed perspective projection, row-vector convention (like D3DXMatrixPerspectiveFovLH).
Mat4 perspective(float fovY, float aspect, float zNear, float zFar)
{
	const float yScale = 1.0f / std::tan(fovY * 0.5f);
	const float xScale = yScale / aspect;
	const float q = zFar / (zFar - zNear);
	return { { { xScale, 0, 0, 0 }, { 0, yScale, 0, 0 }, { 0, 0, q, 1 }, { 0, 0, -q * zNear, 0 } } };
}

struct FrameConstants
{
	Mat4 worldViewProj;
	float tint[4];
};

bool writeBmp(const char* path, const rhi::Image& image)
{
	FILE* f = std::fopen(path, "wb");
	if (!f)
		return false;
	const uint32_t rowSize = (image.width * 3 + 3) & ~3u;
	const uint32_t dataSize = rowSize * image.height;
	BITMAPFILEHEADER fh = {};
	BITMAPINFOHEADER ih = {};
	fh.bfType = 0x4D42;
	fh.bfOffBits = sizeof(fh) + sizeof(ih);
	fh.bfSize = fh.bfOffBits + dataSize;
	ih.biSize = sizeof(ih);
	ih.biWidth = static_cast<LONG>(image.width);
	ih.biHeight = static_cast<LONG>(image.height);
	ih.biPlanes = 1;
	ih.biBitCount = 24;
	ih.biSizeImage = dataSize;
	std::fwrite(&fh, sizeof(fh), 1, f);
	std::fwrite(&ih, sizeof(ih), 1, f);
	std::vector<uint8_t> row(rowSize, 0);
	for (int32_t y = static_cast<int32_t>(image.height) - 1; y >= 0; --y)
	{
		const uint8_t* src = image.rgba.data() + static_cast<size_t>(y) * image.width * 4;
		for (uint32_t x = 0; x < image.width; ++x)
		{
			row[x * 3 + 0] = src[x * 4 + 2];
			row[x * 3 + 1] = src[x * 4 + 1];
			row[x * 3 + 2] = src[x * 4 + 0];
		}
		std::fwrite(row.data(), 1, rowSize, f);
	}
	std::fclose(f);
	return true;
}

/// Checkerboard with a distinct colour per mip level, so wrong mip selection is visible.
std::vector<std::vector<uint8_t>> makeCheckerMips(uint32_t size)
{
	static const uint8_t mipColors[][3] = {
		{ 230, 200, 60 }, { 60, 200, 230 }, { 230, 60, 200 }, { 60, 230, 90 },
		{ 230, 120, 40 }, { 120, 60, 230 }, { 200, 200, 200 }, { 90, 90, 90 }, { 255, 255, 255 },
	};
	std::vector<std::vector<uint8_t>> mips;
	for (uint32_t level = 0, s = size; s >= 1; ++level, s /= 2)
	{
		std::vector<uint8_t> pixels(static_cast<size_t>(s) * s * 4);
		const uint8_t* c = mipColors[level % std::size(mipColors)];
		const uint32_t cell = std::max(1u, s / 8);
		for (uint32_t y = 0; y < s; ++y)
			for (uint32_t x = 0; x < s; ++x)
			{
				const bool dark = ((x / cell) + (y / cell)) & 1;
				uint8_t* p = &pixels[(static_cast<size_t>(y) * s + x) * 4];
				p[0] = dark ? c[0] / 3 : c[0];
				p[1] = dark ? c[1] / 3 : c[1];
				p[2] = dark ? c[2] / 3 : c[2];
				p[3] = 255;
			}
		mips.push_back(std::move(pixels));
		if (s == 1)
			break;
	}
	return mips;
}

LRESULT CALLBACK windowProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam)
{
	if (msg == WM_DESTROY)
	{
		PostQuitMessage(0);
		return 0;
	}
	return DefWindowProcA(hwnd, msg, wParam, lParam);
}

int fail(const char* what, const std::string& detail)
{
	std::fprintf(stderr, "FEHLER: %s: %s\n", what, detail.c_str());
	return 1;
}

} // namespace

int main(int argc, char** argv)
{
	int maxFrames = -1;
	const char* screenshot = nullptr;
	uint32_t width = 1280, height = 720;
	bool debugLayer = false;
	uint32_t msaa = 1;
	bool resizeTest = false;
	bool fullscreenTest = false;
	for (int i = 1; i < argc; ++i)
	{
		if (!std::strcmp(argv[i], "--frames") && i + 1 < argc) maxFrames = std::atoi(argv[++i]);
		else if (!std::strcmp(argv[i], "--screenshot") && i + 1 < argc) screenshot = argv[++i];
		else if (!std::strcmp(argv[i], "--width") && i + 1 < argc) width = static_cast<uint32_t>(std::atoi(argv[++i]));
		else if (!std::strcmp(argv[i], "--height") && i + 1 < argc) height = static_cast<uint32_t>(std::atoi(argv[++i]));
		else if (!std::strcmp(argv[i], "--debug")) debugLayer = true;
		else if (!std::strcmp(argv[i], "--msaa") && i + 1 < argc) msaa = static_cast<uint32_t>(std::atoi(argv[++i]));
		else if (!std::strcmp(argv[i], "--resize-test")) resizeTest = true;
		else if (!std::strcmp(argv[i], "--fullscreen-test")) fullscreenTest = true;
	}

	WNDCLASSA wc = {};
	wc.lpfnWndProc = windowProc;
	wc.hInstance = GetModuleHandleA(nullptr);
	wc.hCursor = LoadCursor(nullptr, IDC_ARROW);
	wc.lpszClassName = "RHITest";
	RegisterClassA(&wc);

	RECT rect = { 0, 0, static_cast<LONG>(width), static_cast<LONG>(height) };
	AdjustWindowRect(&rect, WS_OVERLAPPEDWINDOW, FALSE);
	HWND hwnd = CreateWindowA("RHITest", "RHI Test (Direct3D 11)", WS_OVERLAPPEDWINDOW | WS_VISIBLE,
		CW_USEDEFAULT, CW_USEDEFAULT, rect.right - rect.left, rect.bottom - rect.top, nullptr, nullptr, wc.hInstance, nullptr);
	if (!hwnd)
		return fail("CreateWindow", "");

	rhi::DeviceDesc dd;
	dd.windowHandle = hwnd;
	dd.width = width;
	dd.height = height;
	dd.vsync = true;
	dd.debugLayer = debugLayer;
	std::string error;
	std::unique_ptr<rhi::Device> device = rhi::createD3D11Device(dd, &error);
	if (!device)
		return fail("Geraet", error);

	const rhi::AdapterInfo& adapter = device->adapter();
	std::printf("Grafikkarte: %s (%llu MB, Hersteller 0x%04X)\n", adapter.name.c_str(),
		static_cast<unsigned long long>(adapter.dedicatedVideoMemory / (1024 * 1024)), adapter.vendorId);

	// Shaders and pipelines
	auto vs = device->createShader({ rhi::ShaderStage::Vertex, { g_RHITest_VS, sizeof(g_RHITest_VS) }, "RHITest_VS" });
	auto ps = device->createShader({ rhi::ShaderStage::Pixel, { g_RHITest_PS, sizeof(g_RHITest_PS) }, "RHITest_PS" });
	if (!vs || !ps)
		return fail("Shader", device->lastError());

	const rhi::VertexElement layout[] = {
		{ "POSITION", 0, rhi::Format::R32G32B32_Float, 0, offsetof(Vertex, position) },
		{ "COLOR", 0, rhi::Format::B8G8R8A8_UNorm_Vertex, 0, offsetof(Vertex, color) },
		{ "TEXCOORD", 0, rhi::Format::R32G32_Float, 0, offsetof(Vertex, uv) },
	};

	rhi::PipelineDesc opaqueDesc;
	opaqueDesc.vertexShader = vs.get();
	opaqueDesc.pixelShader = ps.get();
	opaqueDesc.vertexLayout = layout;
	opaqueDesc.raster.cull = rhi::CullMode::None;
	opaqueDesc.debugName = "Opaque";
	auto opaque = device->createPipeline(opaqueDesc);

	rhi::PipelineDesc blendDesc = opaqueDesc;
	blendDesc.blend.enable = true;
	blendDesc.blend.srcColor = rhi::BlendFactor::SrcAlpha;
	blendDesc.blend.dstColor = rhi::BlendFactor::InvSrcAlpha;
	blendDesc.depthStencil.depthWrite = false;
	blendDesc.debugName = "AlphaBlend";
	auto blended = device->createPipeline(blendDesc);
	if (!opaque || !blended)
		return fail("Pipeline", device->lastError());

	// Geometry: one quad, drawn twice with different transforms.
	const Vertex quad[] = {
		{ { -1, -1, 0 }, 0xFFFFFFFFu, { 0, 4 } },
		{ { -1,  1, 0 }, 0xFFFFFFFFu, { 0, 0 } },
		{ {  1,  1, 0 }, 0xFFFFFFFFu, { 4, 0 } },
		{ {  1, -1, 0 }, 0xFFFFFFFFu, { 4, 4 } },
	};
	const uint16_t indices[] = { 0, 1, 2, 0, 2, 3 };
	auto vb = device->createBuffer({ sizeof(quad), rhi::BindFlags::VertexBuffer, rhi::ResourceUsage::Immutable, "QuadVB" }, quad);
	auto ib = device->createBuffer({ sizeof(indices), rhi::BindFlags::IndexBuffer, rhi::ResourceUsage::Immutable, "QuadIB" }, indices);
	auto cb = device->createBuffer({ sizeof(FrameConstants), rhi::BindFlags::ConstantBuffer, rhi::ResourceUsage::Dynamic, "FrameCB" });
	if (!vb || !ib || !cb)
		return fail("Puffer", device->lastError());

	// Texture with full mip chain
	const uint32_t texSize = 256;
	auto mips = makeCheckerMips(texSize);
	std::vector<rhi::SubresourceData> init;
	for (size_t i = 0; i < mips.size(); ++i)
		init.push_back({ mips[i].data(), rhi::rowPitch(rhi::Format::R8G8B8A8_UNorm, texSize >> i) });
	rhi::TextureDesc td;
	td.width = td.height = texSize;
	td.mipLevels = static_cast<uint32_t>(mips.size());
	td.format = rhi::Format::R8G8B8A8_UNorm;
	td.usage = rhi::ResourceUsage::Immutable;
	td.debugName = "Checker";
	auto texture = device->createTexture(td, init);

	rhi::SamplerDesc sd;
	sd.filter = rhi::Filter::Anisotropic;
	sd.maxAnisotropy = 8;
	auto sampler = device->createSampler(sd);
	if (!texture || !sampler)
		return fail("Textur/Sampler", device->lastError());

	msaa = std::min(device->maxSampleCount(rhi::Format::B8G8R8A8_UNorm, msaa), device->maxSampleCount(rhi::Format::D24_UNorm_S8_UInt, msaa));
	std::printf("Kantenglaettung: %ux MSAA\n", msaa);

	// Render targets: with MSAA the scene goes into a multisampled target that is resolved into the back buffer.
	std::unique_ptr<rhi::Texture> depth;
	std::unique_ptr<rhi::Texture> msaaColor;
	auto makeTargets = [&]() -> bool {
		rhi::TextureDesc dsd;
		dsd.width = device->backBufferWidth();
		dsd.height = device->backBufferHeight();
		dsd.format = rhi::Format::D24_UNorm_S8_UInt;
		dsd.bind = rhi::BindFlags::DepthStencil;
		dsd.sampleCount = msaa;
		dsd.debugName = "Depth";
		depth = device->createTexture(dsd);
		msaaColor.reset();
		if (msaa > 1)
		{
			rhi::TextureDesc cd = dsd;
			cd.format = rhi::Format::B8G8R8A8_UNorm;
			cd.bind = rhi::BindFlags::RenderTarget;
			cd.debugName = "SceneMSAA";
			msaaColor = device->createTexture(cd);
		}
		return depth && (msaa == 1 || msaaColor);
	};
	if (!makeTargets())
		return fail("Render-Ziele", device->lastError());

	rhi::CommandContext& ctx = device->context();
	int frame = 0;
	bool running = true;
	while (running && (maxFrames < 0 || frame < maxFrames))
	{
		MSG msg;
		while (PeekMessageA(&msg, nullptr, 0, 0, PM_REMOVE))
		{
			if (msg.message == WM_QUIT)
				running = false;
			TranslateMessage(&msg);
			DispatchMessageA(&msg);
		}
		if (!running)
			break;

		RECT client;
		GetClientRect(hwnd, &client);
		const uint32_t cw = static_cast<uint32_t>(std::max<LONG>(1, client.right));
		const uint32_t ch = static_cast<uint32_t>(std::max<LONG>(1, client.bottom));
		if (cw != device->backBufferWidth() || ch != device->backBufferHeight())
		{
			if (!device->resize(cw, ch, device->isFullscreen()))
				return fail("Groesse aendern", device->lastError());
			if (!makeTargets())
				return fail("Render-Ziele", device->lastError());
		}

		const float clear[4] = { 0.08f, 0.10f, 0.14f, 1.0f };
		// Scripted window tests: the final image must be identical to a run without them.
		if (resizeTest && frame == 20)
			SetWindowPos(hwnd, nullptr, 0, 0, 800, 600, SWP_NOMOVE | SWP_NOZORDER);
		if (resizeTest && frame == 40)
		{
			RECT r = { 0, 0, static_cast<LONG>(width), static_cast<LONG>(height) };
			AdjustWindowRect(&r, WS_OVERLAPPEDWINDOW, FALSE);
			SetWindowPos(hwnd, nullptr, 0, 0, r.right - r.left, r.bottom - r.top, SWP_NOMOVE | SWP_NOZORDER);
		}
		if (fullscreenTest && (frame == 20 || frame == 50))
		{
			const bool toFullscreen = frame == 20;
			if (!device->resize(device->backBufferWidth(), device->backBufferHeight(), toFullscreen))
				return fail("Vollbild", device->lastError());
			if (!makeTargets())
				return fail("Render-Ziele", device->lastError());
			std::printf("Vollbild %s bei Bild %d\n", toFullscreen ? "an" : "aus", frame);
		}

		rhi::Texture* sceneColor = msaaColor.get(); // nullptr = back buffer
		ctx.setRenderTargets(sceneColor, depth.get());
		ctx.clearColor(sceneColor, clear);
		ctx.clearDepthStencil(depth.get(), rhi::ClearFlags::DepthStencil, 1.0f, 0);
		ctx.setViewport({ 0, 0, static_cast<float>(cw), static_cast<float>(ch), 0, 1 });

		ctx.setVertexBuffer(0, vb.get(), sizeof(Vertex), 0);
		ctx.setIndexBuffer(ib.get(), rhi::Format::R16_UInt, 0);
		ctx.setConstantBuffer(rhi::ShaderStage::Vertex, 0, cb.get());
		ctx.setTexture(rhi::ShaderStage::Pixel, 0, texture.get());
		ctx.setSampler(rhi::ShaderStage::Pixel, 0, sampler.get());

		// Deterministic animation: derived from the frame number, not wall time.
		const float angle = 0.6f + frame * 0.01f;
		const Mat4 proj = perspective(1.0f, static_cast<float>(cw) / ch, 0.1f, 100.0f);

		auto drawQuad = [&](const rhi::Pipeline* pipeline, const Mat4& world, const float tint[4]) {
			auto* constants = static_cast<FrameConstants*>(ctx.map(cb.get(), rhi::MapMode::WriteDiscard));
			constants->worldViewProj = multiply(world, proj);
			std::memcpy(constants->tint, tint, sizeof(constants->tint));
			ctx.unmap(cb.get());
			ctx.setPipeline(pipeline);
			ctx.drawIndexed(6, 0, 0);
		};

		const float white[4] = { 1, 1, 1, 1 };
		const float redGlass[4] = { 1.0f, 0.3f, 0.3f, 0.5f };
		drawQuad(opaque.get(), multiply(multiply(rotationY(angle), translation(0, 0, 0)), translation(0, -0.2f, 4.0f)), white);
		drawQuad(blended.get(), multiply(rotationY(-angle * 0.5f), translation(0.8f, 0.3f, 3.0f)), redGlass);

		if (sceneColor)
		{
			ctx.setRenderTargets(nullptr, nullptr);
			ctx.copyTexture(nullptr, sceneColor); // MSAA resolve into the back buffer
		}

		const bool last = maxFrames >= 0 && frame == maxFrames - 1;
		if (last && screenshot)
		{
			rhi::Image image;
			if (!device->captureBackBuffer(image) || !writeBmp(screenshot, image))
				return fail("Screenshot", screenshot);
			std::printf("Screenshot: %s (%ux%u)\n", screenshot, image.width, image.height);
		}
		device->present();
		++frame;
	}

	std::printf("OK: %d Bilder gerendert\n", frame);
	return 0;
}
