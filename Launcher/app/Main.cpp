// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: the window. Finds Steam, checks our files, starts the game and closes.
//
// Command line (until updates come from the internet, LA3):
//   ZHLauncher.exe --install <release-folder>   installs a local release made by zhrelease

#include "../core/Game.h"
#include "../core/Install.h"
#include "../core/Steam.h"
#include "../core/Text.h"
#include "../core/WinCommon.h"

#include "PublicKey.h"
#include "Strings.h"

#include "imgui.h"
#include "imgui_impl_dx11.h"
#include "imgui_impl_win32.h"

#include <d3d11.h>
#include <shellapi.h>
#include <shobjidl.h>

#include <string>
#include <vector>

extern IMGUI_IMPL_API LRESULT ImGui_ImplWin32_WndProcHandler(HWND hWnd, UINT msg, WPARAM wParam, LPARAM lParam);

namespace fs = std::filesystem;

namespace
{

// ---------------------------------------------------------------------------------------------
// State shown in the window

struct LauncherState
{
	fs::path root;
	zhl::KeyBlob publicKey;

	fs::path zeroHour;
	bool zeroHourByHand = false;
	zhl::GameDataCheck gameData;

	bool hasVersion = false;
	std::string versionError;
	zhl::InstalledVersion version;
	std::vector<zhl::FileCheck> fileProblems;

	std::vector<std::wstring> missingRuntime;

	std::string message;
	bool startGameAndClose = false;

	bool readyToPlay() const
	{
		return !zeroHour.empty() && gameData.ok() && hasVersion && fileProblems.empty() && missingRuntime.empty();
	}
};

void checkEverything(LauncherState &state)
{
	state.zeroHour = zhl::readSteamOverride(state.root);
	state.zeroHourByHand = !state.zeroHour.empty();
	if (state.zeroHour.empty())
		state.zeroHour = zhl::findZeroHour();
	state.gameData = zhl::checkGameData(state.zeroHour);

	state.versionError.clear();
	state.hasVersion = zhl::loadCurrentVersion(state.root, state.publicKey, state.version, state.versionError);
	state.fileProblems.clear();
	if (state.hasVersion)
		state.fileProblems = zhl::checkInstalledFiles(state.version.folder, state.version.manifest);

	state.missingRuntime = zhl::missingVcRuntime();
}

fs::path launcherFolder()
{
	std::wstring buffer(MAX_PATH, L'\0');
	for (;;)
	{
		const DWORD length = GetModuleFileNameW(nullptr, buffer.data(), static_cast<DWORD>(buffer.size()));
		if (length < buffer.size())
		{
			buffer.resize(length);
			break;
		}
		buffer.resize(buffer.size() * 2);
	}
	return fs::path(buffer).parent_path();
}

bool pickFolder(HWND owner, fs::path &folder)
{
	IFileOpenDialog *dialog = nullptr;
	if (FAILED(CoCreateInstance(CLSID_FileOpenDialog, nullptr, CLSCTX_INPROC_SERVER, IID_PPV_ARGS(&dialog))))
		return false;
	DWORD options = 0;
	dialog->GetOptions(&options);
	dialog->SetOptions(options | FOS_PICKFOLDERS | FOS_FORCEFILESYSTEM | FOS_PATHMUSTEXIST);
	dialog->SetTitle(zhl::fromUtf8(zhl::text::pickFolderTitle).c_str());
	bool picked = false;
	if (SUCCEEDED(dialog->Show(owner)))
	{
		IShellItem *item = nullptr;
		if (SUCCEEDED(dialog->GetResult(&item)))
		{
			PWSTR path = nullptr;
			if (SUCCEEDED(item->GetDisplayName(SIGDN_FILESYSPATH, &path)))
			{
				folder = path;
				CoTaskMemFree(path);
				picked = true;
			}
			item->Release();
		}
	}
	dialog->Release();
	return picked;
}

// ---------------------------------------------------------------------------------------------
// The user interface

void statusLine(bool ok, const char *text)
{
	const ImVec4 green(0.45f, 0.85f, 0.45f, 1.0f);
	const ImVec4 red(0.95f, 0.45f, 0.40f, 1.0f);
	ImGui::TextColored(ok ? green : red, "%s", ok ? zhl::text::ok : zhl::text::problem);
	ImGui::SameLine();
	ImGui::TextWrapped("%s", text);
}

void drawUi(LauncherState &state, HWND hwnd)
{
	const ImGuiViewport *viewport = ImGui::GetMainViewport();
	ImGui::SetNextWindowPos(viewport->WorkPos);
	ImGui::SetNextWindowSize(viewport->WorkSize);
	ImGui::Begin("##launcher", nullptr,
		ImGuiWindowFlags_NoDecoration | ImGuiWindowFlags_NoMove | ImGuiWindowFlags_NoSavedSettings
			| ImGuiWindowFlags_NoBringToFrontOnFocus);

	ImGui::TextUnformatted(zhl::text::title);
	ImGui::Separator();
	ImGui::Spacing();

	// The game data (Steam)
	ImGui::SeparatorText(zhl::text::sectionSteam);
	if (state.zeroHour.empty())
		statusLine(false, zhl::text::steamNotFound);
	else
	{
		const std::string folder = zhl::toUtf8(state.zeroHour.wstring());
		statusLine(state.gameData.ok(), folder.c_str());
		if (state.zeroHourByHand)
			ImGui::TextDisabled("%s", zhl::text::steamByHand);
		for (const std::wstring &missing : state.gameData.missing)
			ImGui::BulletText("%s %s", zhl::text::missingFile, zhl::toUtf8(missing).c_str());
	}
	if (ImGui::Button(zhl::text::pickFolder))
	{
		fs::path folder;
		if (pickFolder(hwnd, folder))
		{
			if (zhl::checkGameData(folder).ok())
			{
				zhl::writeSteamOverride(state.root, folder);
				state.message.clear();
			}
			else
				state.message = zhl::text::notAZeroHourFolder;
			checkEverything(state);
		}
	}

	// Our version
	ImGui::SeparatorText(zhl::text::sectionVersion);
	if (!state.hasVersion)
	{
		// No "current" yet is the normal first start; anything else is a damaged installation.
		const bool nothingInstalled = zhl::readCurrentBuild(state.root) == 0;
		statusLine(false, nothingInstalled ? zhl::text::noVersion : zhl::text::brokenVersion);
		if (!nothingInstalled)
			ImGui::TextDisabled("%s", state.versionError.c_str());
	}
	else
	{
		const zhl::Manifest &manifest = state.version.manifest;
		char line[256];
		snprintf(line, sizeof(line), zhl::text::versionLine, manifest.version.c_str(),
			static_cast<unsigned long long>(manifest.build), manifest.channel.c_str());
		ImGui::TextUnformatted(line);
		snprintf(line, sizeof(line), zhl::text::filesOk, manifest.files.size() - state.fileProblems.size(),
			manifest.files.size());
		statusLine(state.fileProblems.empty(), line);
		for (const zhl::FileCheck &problem : state.fileProblems)
			ImGui::BulletText("%s: %s", problem.path.c_str(), zhl::text::describe(problem.problem));
	}

	// Windows
	ImGui::SeparatorText(zhl::text::sectionWindows);
	if (state.missingRuntime.empty())
		statusLine(true, zhl::text::runtimeOk);
	else
	{
		statusLine(false, zhl::text::runtimeMissing);
		if (ImGui::Button(zhl::text::runtimeDownload))
			ShellExecuteW(hwnd, L"open", zhl::kVcRuntimeUrl, nullptr, nullptr, SW_SHOWNORMAL);
	}

	ImGui::Spacing();
	ImGui::Separator();
	ImGui::Spacing();
	if (ImGui::Button(zhl::text::recheck))
	{
		state.message.clear();
		checkEverything(state);
	}
	ImGui::SameLine();
	ImGui::BeginDisabled(!state.readyToPlay());
	if (ImGui::Button(zhl::text::play, ImVec2(160.0f * ImGui::GetStyle().FontScaleDpi, 0.0f)))
	{
		// Check again right before the start: files can change while the window is open.
		checkEverything(state);
		if (state.readyToPlay())
		{
			std::string error;
			if (zhl::startGame(state.version.folder, state.zeroHour, error))
				state.startGameAndClose = true;
			else
				state.message = std::string(zhl::text::startFailed) + " " + error;
		}
	}
	ImGui::EndDisabled();
	if (!state.message.empty())
		ImGui::TextColored(ImVec4(0.95f, 0.45f, 0.40f, 1.0f), "%s", state.message.c_str());

	ImGui::End();
}

// ---------------------------------------------------------------------------------------------
// Direct3D 11 and the window (after the Dear ImGui Win32 + DirectX 11 example)

ID3D11Device *g_device = nullptr;
ID3D11DeviceContext *g_context = nullptr;
IDXGISwapChain *g_swapChain = nullptr;
ID3D11RenderTargetView *g_renderTarget = nullptr;
UINT g_resizeWidth = 0;
UINT g_resizeHeight = 0;

void createRenderTarget()
{
	ID3D11Texture2D *backBuffer = nullptr;
	if (SUCCEEDED(g_swapChain->GetBuffer(0, IID_PPV_ARGS(&backBuffer))))
	{
		g_device->CreateRenderTargetView(backBuffer, nullptr, &g_renderTarget);
		backBuffer->Release();
	}
}

void releaseRenderTarget()
{
	if (g_renderTarget)
	{
		g_renderTarget->Release();
		g_renderTarget = nullptr;
	}
}

bool createDevice(HWND hwnd)
{
	DXGI_SWAP_CHAIN_DESC desc{};
	desc.BufferCount = 2;
	desc.BufferDesc.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
	desc.BufferUsage = DXGI_USAGE_RENDER_TARGET_OUTPUT;
	desc.OutputWindow = hwnd;
	desc.SampleDesc.Count = 1;
	desc.Windowed = TRUE;
	desc.SwapEffect = DXGI_SWAP_EFFECT_DISCARD;

	const D3D_FEATURE_LEVEL levels[] = {D3D_FEATURE_LEVEL_11_0, D3D_FEATURE_LEVEL_10_0};
	D3D_FEATURE_LEVEL level;
	HRESULT result = D3D11CreateDeviceAndSwapChain(nullptr, D3D_DRIVER_TYPE_HARDWARE, nullptr, 0, levels, 2,
		D3D11_SDK_VERSION, &desc, &g_swapChain, &g_device, &level, &g_context);
	if (result == DXGI_ERROR_UNSUPPORTED)
		result = D3D11CreateDeviceAndSwapChain(nullptr, D3D_DRIVER_TYPE_WARP, nullptr, 0, levels, 2, D3D11_SDK_VERSION,
			&desc, &g_swapChain, &g_device, &level, &g_context);
	if (result != S_OK)
		return false;
	createRenderTarget();
	return true;
}

void releaseDevice()
{
	releaseRenderTarget();
	if (g_swapChain)
		g_swapChain->Release();
	if (g_context)
		g_context->Release();
	if (g_device)
		g_device->Release();
	g_swapChain = nullptr;
	g_context = nullptr;
	g_device = nullptr;
}

LRESULT WINAPI windowProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam)
{
	if (ImGui_ImplWin32_WndProcHandler(hwnd, msg, wParam, lParam))
		return TRUE;
	switch (msg)
	{
	case WM_SIZE:
		if (wParam != SIZE_MINIMIZED)
		{
			g_resizeWidth = LOWORD(lParam);
			g_resizeHeight = HIWORD(lParam);
		}
		return 0;
	case WM_SYSCOMMAND:
		if ((wParam & 0xfff0) == SC_KEYMENU)
			return 0;
		break;
	case WM_DESTROY:
		PostQuitMessage(0);
		return 0;
	}
	return DefWindowProcW(hwnd, msg, wParam, lParam);
}

void loadFont(float scale)
{
	ImGuiIO &io = ImGui::GetIO();
	wchar_t windows[MAX_PATH] = {};
	GetWindowsDirectoryW(windows, MAX_PATH);
	const std::string font = zhl::toUtf8((fs::path(windows) / L"Fonts" / L"segoeui.ttf").wstring());
	// Segoe UI has the umlauts; the built-in font is the fallback.
	if (GetFileAttributesW(zhl::fromUtf8(font).c_str()) == INVALID_FILE_ATTRIBUTES
		|| io.Fonts->AddFontFromFileTTF(font.c_str(), 18.0f) == nullptr)
		io.Fonts->AddFontDefault();
	(void)scale;
}

int runInstall(const fs::path &root, const zhl::KeyBlob &publicKey, const fs::path &release)
{
	std::string error;
	if (zhl::installRelease(release, root, publicKey, error))
	{
		MessageBoxW(nullptr, zhl::fromUtf8(zhl::text::installDone).c_str(), L"ZH-Engine", MB_OK | MB_ICONINFORMATION);
		return 0;
	}
	const std::wstring message = zhl::fromUtf8(std::string(zhl::text::installFailed) + "\n\n" + error);
	MessageBoxW(nullptr, message.c_str(), L"ZH-Engine", MB_OK | MB_ICONERROR);
	return 1;
}

} // namespace

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE, PWSTR, int)
{
	LauncherState state;
	state.root = launcherFolder();
	state.publicKey.assign(std::begin(zhl::kReleasePublicKey), std::end(zhl::kReleasePublicKey));

	int argc = 0;
	wchar_t **argv = CommandLineToArgvW(GetCommandLineW(), &argc);
	if (argv != nullptr && argc == 3 && std::wstring(argv[1]) == L"--install")
	{
		const int result = runInstall(state.root, state.publicKey, argv[2]);
		LocalFree(argv);
		return result;
	}
	if (argv != nullptr)
		LocalFree(argv);

	CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED | COINIT_DISABLE_OLE1DDE);
	checkEverything(state);

	ImGui_ImplWin32_EnableDpiAwareness();
	const float scale = ImGui_ImplWin32_GetDpiScaleForMonitor(MonitorFromPoint(POINT{0, 0}, MONITOR_DEFAULTTOPRIMARY));

	WNDCLASSEXW windowClass = {sizeof(windowClass), CS_CLASSDC, windowProc, 0, 0, instance,
		LoadIconW(instance, MAKEINTRESOURCEW(1)), LoadCursorW(nullptr, IDC_ARROW), nullptr, nullptr, L"ZHLauncher",
		nullptr};
	RegisterClassExW(&windowClass);
	const DWORD style = WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX;
	RECT rect = {0, 0, static_cast<LONG>(720 * scale), static_cast<LONG>(500 * scale)};
	AdjustWindowRect(&rect, style, FALSE);
	HWND hwnd = CreateWindowW(windowClass.lpszClassName, zhl::fromUtf8(zhl::text::windowTitle).c_str(), style,
		CW_USEDEFAULT, CW_USEDEFAULT, rect.right - rect.left, rect.bottom - rect.top, nullptr, nullptr, instance, nullptr);

	if (!createDevice(hwnd))
	{
		releaseDevice();
		MessageBoxW(nullptr, zhl::fromUtf8(zhl::text::noDirect3D).c_str(), L"ZH-Engine", MB_OK | MB_ICONERROR);
		return 1;
	}
	ShowWindow(hwnd, SW_SHOWDEFAULT);
	UpdateWindow(hwnd);

	IMGUI_CHECKVERSION();
	ImGui::CreateContext();
	ImGuiIO &io = ImGui::GetIO();
	io.IniFilename = nullptr; // no imgui.ini next to the launcher
	io.ConfigFlags |= ImGuiConfigFlags_NavEnableKeyboard;
	ImGui::StyleColorsDark();
	ImGuiStyle &imguiStyle = ImGui::GetStyle();
	imguiStyle.FrameRounding = 3.0f;
	imguiStyle.ScaleAllSizes(scale);
	imguiStyle.FontScaleDpi = scale;
	loadFont(scale);
	ImGui_ImplWin32_Init(hwnd);
	ImGui_ImplDX11_Init(g_device, g_context);

	bool done = false;
	while (!done)
	{
		// Wait for input instead of drawing all the time: the launcher should cost nothing.
		MsgWaitForMultipleObjects(0, nullptr, FALSE, 250, QS_ALLINPUT);
		MSG msg;
		while (PeekMessageW(&msg, nullptr, 0, 0, PM_REMOVE))
		{
			TranslateMessage(&msg);
			DispatchMessageW(&msg);
			if (msg.message == WM_QUIT)
				done = true;
		}
		if (done)
			break;
		if (g_resizeWidth != 0 && g_resizeHeight != 0)
		{
			releaseRenderTarget();
			g_swapChain->ResizeBuffers(0, g_resizeWidth, g_resizeHeight, DXGI_FORMAT_UNKNOWN, 0);
			g_resizeWidth = g_resizeHeight = 0;
			createRenderTarget();
		}

		ImGui_ImplDX11_NewFrame();
		ImGui_ImplWin32_NewFrame();
		ImGui::NewFrame();
		drawUi(state, hwnd);
		ImGui::Render();
		const float clear[4] = {0.06f, 0.06f, 0.07f, 1.0f};
		g_context->OMSetRenderTargets(1, &g_renderTarget, nullptr);
		g_context->ClearRenderTargetView(g_renderTarget, clear);
		ImGui_ImplDX11_RenderDrawData(ImGui::GetDrawData());
		g_swapChain->Present(1, 0);

		if (state.startGameAndClose)
			done = true;
	}

	ImGui_ImplDX11_Shutdown();
	ImGui_ImplWin32_Shutdown();
	ImGui::DestroyContext();
	releaseDevice();
	DestroyWindow(hwnd);
	UnregisterClassW(windowClass.lpszClassName, instance);
	CoUninitialize();
	return 0;
}
