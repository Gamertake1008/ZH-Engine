// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: the window. Finds Steam, checks our files, starts the game and closes.
//
// At start it looks for an update (addresses from the build, see BuildConfig.h, or launcher.ini
// "channel_url", "release_url", "channel") and installs it in the background.
//
// Command line:
//   ZHLauncher.exe --install <release-folder>   installs a local release made by zhrelease

#include "../core/Game.h"
#include "../core/Install.h"
#include "../core/Lan.h"
#include "../core/Steam.h"
#include "../core/Text.h"
#include "../core/Update.h"
#include "../core/WinCommon.h"

#include "BuildConfig.h"
#include "PublicKey.h"
#include "Strings.h"
#include "Updater.h"
#include "Images.h"

#include "imgui.h"
#include "imgui_impl_dx11.h"
#include "imgui_impl_win32.h"

#include <d3d11.h>
#include <shellapi.h>
#include <shobjidl.h>

#include <chrono>
#include <cmath>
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
	int frameRate = zhl::kFrameRateMonitor;	///< choice from zhl::kFrameRateChoices, saved in launcher.ini
	int monitorHz = 0;
	bool vsync = true;	///< saved in launcher.ini
	zhl::InstalledVersion version;
	std::vector<zhl::FileCheck> fileProblems;

	std::vector<std::wstring> missingRuntime;

	fs::path exePath;
	zhl::UpdateSource source;
	Updater updater;
	bool haveLastUpdate = false;
	Updater::Snapshot lastUpdate;

	// The games of the local network (LAN, Radmin VPN)
	zhl::LanBrowser lan;
	std::string lanError;
	char joinAddress[64] = {};

	std::string message;
	bool startGameAndClose = false;
	bool restartLauncher = false;

	bool readyToPlay() const
	{
		return !zeroHour.empty() && gameData.ok() && hasVersion && fileProblems.empty() && missingRuntime.empty()
			&& !updater.running();
	}
};

zhl::UpdateSource loadUpdateSource(const fs::path &root)
{
	// launcher.ini may point somewhere else (local tests, the test channel). Whatever it points to,
	// releases must still be signed with the built-in key.
	zhl::UpdateSource source;
	source.channelUrl = zhl::readSetting(root, "channel_url");
	if (source.channelUrl.empty())
		source.channelUrl = zhl::buildconfig::channelUrl;
	source.releaseUrl = zhl::readSetting(root, "release_url");
	if (source.releaseUrl.empty())
		source.releaseUrl = zhl::buildconfig::releaseUrl;
	source.channel = zhl::readSetting(root, "channel");
	if (source.channel.empty())
		source.channel = zhl::buildconfig::defaultChannel;
	return source;
}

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

struct Fonts
{
	ImFont *body = nullptr;    // Segoe UI
	ImFont *bold = nullptr;    // Segoe UI Bold
	ImFont *display = nullptr; // Bahnschrift: titles and the big button
};
Fonts g_fonts;
std::vector<LoadedImage> g_backgrounds;

namespace colour
{
const ImVec4 text(0.92f, 0.93f, 0.94f, 1.0f);
const ImVec4 dim(0.62f, 0.66f, 0.71f, 1.0f);
const ImVec4 accent(0.96f, 0.69f, 0.20f, 1.0f);
const ImVec4 accentHover(1.00f, 0.78f, 0.32f, 1.0f);
const ImVec4 accentActive(0.86f, 0.58f, 0.14f, 1.0f);
const ImVec4 good(0.45f, 0.85f, 0.45f, 1.0f);
const ImVec4 bad(0.95f, 0.45f, 0.40f, 1.0f);
const ImVec4 busy(0.55f, 0.72f, 0.95f, 1.0f);
const ImVec4 panel(0.045f, 0.055f, 0.068f, 0.82f);
const ImVec4 panelBorder(1.0f, 1.0f, 1.0f, 0.07f);
} // namespace colour

// The backgrounds change every kShowSeconds and fade into each other over kFadeSeconds.
constexpr double kShowSeconds = 10.0;
constexpr double kFadeSeconds = 1.6;

bool backgroundIsFading(double now)
{
	if (g_backgrounds.size() < 2)
		return false;
	return std::fmod(now, kShowSeconds) > kShowSeconds - kFadeSeconds;
}

void drawCover(ImDrawList *list, const LoadedImage &image, ImVec2 size, float alpha)
{
	if (image.view == nullptr || alpha <= 0.0f)
		return;
	// Fill the whole window and cut off what sticks out, keeping the picture's proportions.
	const float windowAspect = size.x / size.y;
	const float imageAspect = static_cast<float>(image.width) / static_cast<float>(image.height);
	ImVec2 uv0(0.0f, 0.0f), uv1(1.0f, 1.0f);
	if (imageAspect > windowAspect)
	{
		const float keep = windowAspect / imageAspect;
		uv0.x = 0.5f - keep * 0.5f;
		uv1.x = 0.5f + keep * 0.5f;
	}
	else
	{
		const float keep = imageAspect / windowAspect;
		uv0.y = 0.5f - keep * 0.5f;
		uv1.y = 0.5f + keep * 0.5f;
	}
	list->AddImage(ImTextureRef(reinterpret_cast<ImTextureID>(image.view)), ImVec2(0, 0), size, uv0, uv1,
		ImGui::GetColorU32(ImVec4(1, 1, 1, alpha)));
}

void drawBackground(ImVec2 size, double now)
{
	ImDrawList *list = ImGui::GetBackgroundDrawList();
	list->AddRectFilled(ImVec2(0, 0), size, ImGui::GetColorU32(ImVec4(0.035f, 0.043f, 0.055f, 1.0f)));
	if (!g_backgrounds.empty())
	{
		const size_t count = g_backgrounds.size();
		const size_t shown = static_cast<size_t>(now / kShowSeconds) % count;
		const double into = std::fmod(now, kShowSeconds);
		drawCover(list, g_backgrounds[shown], size, 1.0f);
		if (count > 1 && into > kShowSeconds - kFadeSeconds)
		{
			const float t = static_cast<float>((into - (kShowSeconds - kFadeSeconds)) / kFadeSeconds);
			drawCover(list, g_backgrounds[(shown + 1) % count], size, t * t * (3.0f - 2.0f * t));
		}
	}
	// Darken where the text is: the left side, the top and the bottom.
	const ImU32 dark = ImGui::GetColorU32(ImVec4(0.02f, 0.025f, 0.03f, 0.88f));
	const ImU32 clear = ImGui::GetColorU32(ImVec4(0.02f, 0.025f, 0.03f, 0.0f));
	list->AddRectFilledMultiColor(ImVec2(0, 0), ImVec2(size.x * 0.62f, size.y), dark, clear, clear, dark);
	list->AddRectFilledMultiColor(ImVec2(0, size.y * 0.62f), size, clear, clear, dark, dark);
	list->AddRectFilledMultiColor(ImVec2(0, 0), ImVec2(size.x, size.y * 0.22f), dark, dark, clear, clear);
	// A thin accent line along the top edge.
	list->AddRectFilled(ImVec2(0, 0), ImVec2(size.x, 3.0f * ImGui::GetStyle().FontScaleDpi),
		ImGui::GetColorU32(colour::accent));
}

// One line of the status card: a coloured mark and a text.
void checkLine(const ImVec4 &mark, const char *text)
{
	const float scale = ImGui::GetStyle().FontScaleDpi;
	const ImVec2 at = ImGui::GetCursorScreenPos();
	const float lineHeight = ImGui::GetTextLineHeight();
	ImGui::GetWindowDrawList()->AddCircleFilled(ImVec2(at.x + 5.0f * scale, at.y + lineHeight * 0.5f), 4.0f * scale,
		ImGui::GetColorU32(mark));
	ImGui::SetCursorScreenPos(ImVec2(at.x + 18.0f * scale, at.y));
	ImGui::PushStyleColor(ImGuiCol_Text, colour::text);
	ImGui::TextWrapped("%s", text);
	ImGui::PopStyleColor();
}

void detailLine(const char *text)
{
	const float scale = ImGui::GetStyle().FontScaleDpi;
	ImGui::SetCursorPosX(ImGui::GetCursorPosX() + 18.0f * scale);
	ImGui::PushStyleColor(ImGuiCol_Text, colour::dim);
	ImGui::TextWrapped("%s", text);
	ImGui::PopStyleColor();
}

bool secondaryButton(const char *label, ImVec2 size = ImVec2(0, 0))
{
	// Dark enough to stay readable on a bright background picture.
	ImGui::PushStyleColor(ImGuiCol_Button, ImVec4(0.06f, 0.07f, 0.09f, 0.82f));
	ImGui::PushStyleColor(ImGuiCol_ButtonHovered, ImVec4(0.14f, 0.16f, 0.19f, 0.90f));
	ImGui::PushStyleColor(ImGuiCol_ButtonActive, ImVec4(0.20f, 0.22f, 0.26f, 0.95f));
	const bool pressed = ImGui::Button(label, size);
	ImGui::PopStyleColor(3);
	return pressed;
}

// After a finished update: look at the new state, and replace the launcher itself if the new
// version brings another one.
void afterUpdate(LauncherState &state)
{
	Updater::Snapshot finished;
	if (!state.updater.takeFinished(finished))
		return;
	state.lastUpdate = finished;
	state.haveLastUpdate = true;
	if (finished.result != zhl::UpdateResult::Installed)
		return;
	checkEverything(state);
	if (!state.hasVersion)
		return;
	const fs::path newLauncher = state.version.folder / L"ZHLauncher.exe";
	if (GetFileAttributesW(newLauncher.c_str()) == INVALID_FILE_ATTRIBUTES)
		return;
	zhl::Sha256Digest running{}, shipped{};
	std::uint64_t size = 0;
	if (!zhl::sha256File(state.exePath, running, size) || !zhl::sha256File(newLauncher, shipped, size) || running == shipped)
		return;
	std::string error;
	if (zhl::replaceRunningLauncher(state.exePath, newLauncher, error))
		state.restartLauncher = true;
	else
		state.message = std::string(zhl::text::selfUpdateFailed) + " " + error;
}

void drawSteamLines(LauncherState &state, HWND hwnd, bool details)
{
	if (state.zeroHour.empty())
		checkLine(colour::bad, zhl::text::steamNotFound);
	else if (!state.gameData.ok())
	{
		checkLine(colour::bad, zhl::text::notAZeroHourFolder);
		for (const std::wstring &missing : state.gameData.missing)
			detailLine((std::string(zhl::text::missingFile) + " " + zhl::toUtf8(missing)).c_str());
	}
	else
		checkLine(colour::good, zhl::text::steamFound);
	if (details && !state.zeroHour.empty())
	{
		detailLine(zhl::toUtf8(state.zeroHour.wstring()).c_str());
		if (state.zeroHourByHand)
			detailLine(zhl::text::steamByHand);
	}
	if (details || state.zeroHour.empty() || !state.gameData.ok())
	{
		ImGui::SetCursorPosX(ImGui::GetCursorPosX() + 18.0f * ImGui::GetStyle().FontScaleDpi);
		if (secondaryButton(zhl::text::pickFolder))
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
	}
}

void drawVersionLines(LauncherState &state, bool details)
{
	char line[256];
	if (!state.hasVersion)
	{
		// No "current" yet is the normal first start; anything else is a damaged installation.
		const bool nothingInstalled = zhl::readCurrentBuild(state.root) == 0;
		checkLine(colour::bad, nothingInstalled ? zhl::text::noVersion : zhl::text::brokenVersion);
		if (!nothingInstalled && details)
			detailLine(state.versionError.c_str());
		return;
	}
	const zhl::Manifest &manifest = state.version.manifest;
	snprintf(line, sizeof(line), zhl::text::filesOk, manifest.files.size() - state.fileProblems.size(),
		manifest.files.size());
	checkLine(state.fileProblems.empty() ? colour::good : colour::bad, line);
	for (const zhl::FileCheck &problem : state.fileProblems)
		detailLine((problem.path + ": " + zhl::text::describe(problem.problem)).c_str());
}

void drawUpdateLines(LauncherState &state, HWND hwnd, bool details)
{
	char line[256];
	if (!state.source.configured())
	{
		if (details)
			checkLine(colour::dim, zhl::text::updatesOff);
		return;
	}
	if (state.updater.running())
	{
		const Updater::Snapshot now = state.updater.snapshot();
		if (now.progress.build == 0)
		{
			checkLine(colour::busy, zhl::text::updateChecking);
			return;
		}
		snprintf(line, sizeof(line), zhl::text::updateLoading, static_cast<unsigned long long>(now.progress.build),
			now.progress.filesFetched, now.progress.filesToFetch, now.progress.bytesFetched / 1048576.0,
			now.progress.bytesToFetch / 1048576.0);
		checkLine(colour::busy, line);
		const float fraction = now.progress.bytesToFetch == 0
			? 1.0f
			: static_cast<float>(static_cast<double>(now.progress.bytesFetched) / now.progress.bytesToFetch);
		ImGui::SetCursorPosX(ImGui::GetCursorPosX() + 18.0f * ImGui::GetStyle().FontScaleDpi);
		ImGui::PushStyleColor(ImGuiCol_PlotHistogram, colour::accent);
		ImGui::ProgressBar(fraction, ImVec2(-1.0f, 6.0f * ImGui::GetStyle().FontScaleDpi), "");
		ImGui::PopStyleColor();
		return;
	}
	if (state.haveLastUpdate)
	{
		const Updater::Snapshot &last = state.lastUpdate;
		switch (last.result)
		{
		case zhl::UpdateResult::UpToDate:
			checkLine(colour::good, zhl::text::updateUpToDate);
			break;
		case zhl::UpdateResult::Installed:
			snprintf(line, sizeof(line), zhl::text::updateInstalled, static_cast<unsigned long long>(last.installedBuild));
			checkLine(colour::good, line);
			break;
		case zhl::UpdateResult::Cancelled:
		case zhl::UpdateResult::Failed:
			checkLine(colour::bad, zhl::text::updateFailed);
			if (details)
				detailLine(last.error.c_str());
			break;
		case zhl::UpdateResult::NoSource:
			break;
		}
	}
	if (details)
	{
		ImGui::SetCursorPosX(ImGui::GetCursorPosX() + 18.0f * ImGui::GetStyle().FontScaleDpi);
		if (secondaryButton(zhl::text::updateCheck))
			state.updater.start(state.root, state.publicKey, state.source, hwnd);
	}
}

void drawRuntimeLines(LauncherState &state, HWND hwnd)
{
	if (state.missingRuntime.empty())
	{
		checkLine(colour::good, zhl::text::runtimeOk);
		return;
	}
	checkLine(colour::bad, zhl::text::runtimeMissing);
	ImGui::SetCursorPosX(ImGui::GetCursorPosX() + 18.0f * ImGui::GetStyle().FontScaleDpi);
	if (secondaryButton(zhl::text::runtimeDownload))
		ShellExecuteW(hwnd, L"open", zhl::kVcRuntimeUrl, nullptr, nullptr, SW_SHOWNORMAL);
}

void drawStatusCard(LauncherState &state, HWND hwnd, ImVec2 at, float width, float maxHeight)
{
	static bool showDetails = false;
	const float scale = ImGui::GetStyle().FontScaleDpi;
	ImGui::SetCursorScreenPos(at);
	ImGui::PushStyleColor(ImGuiCol_ChildBg, colour::panel);
	ImGui::PushStyleColor(ImGuiCol_Border, colour::panelBorder);
	ImGui::PushStyleVar(ImGuiStyleVar_ChildRounding, 6.0f * scale);
	ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(20.0f * scale, 18.0f * scale));
	ImGui::PushStyleVar(ImGuiStyleVar_ItemSpacing, ImVec2(8.0f * scale, 7.0f * scale));
	ImGui::SetNextWindowSizeConstraints(ImVec2(width, 0.0f), ImVec2(width, maxHeight));
	ImGui::BeginChild("##status", ImVec2(width, 0.0f),
		ImGuiChildFlags_Borders | ImGuiChildFlags_AlwaysUseWindowPadding | ImGuiChildFlags_AutoResizeY);

	const bool ready = state.readyToPlay();
	const bool updating = state.updater.running();
	const ImVec4 headColour = ready ? colour::good : (updating ? colour::busy : colour::bad);
	const char *head = ready ? zhl::text::readyTitle : (updating ? zhl::text::updatingTitle : zhl::text::notReadyTitle);
	ImGui::PushFont(g_fonts.display, 26.0f);
	ImGui::PushStyleColor(ImGuiCol_Text, headColour);
	ImGui::TextUnformatted(head);
	ImGui::PopStyleColor();
	ImGui::PopFont();
	ImGui::Dummy(ImVec2(0.0f, 2.0f * scale));

	drawSteamLines(state, hwnd, showDetails);
	drawVersionLines(state, showDetails);
	drawUpdateLines(state, hwnd, showDetails);
	drawRuntimeLines(state, hwnd);

	ImGui::Dummy(ImVec2(0.0f, 2.0f * scale));
	ImGui::PushStyleColor(ImGuiCol_Text, colour::accent);
	ImGui::PushStyleColor(ImGuiCol_Button, ImVec4(0, 0, 0, 0));
	ImGui::PushStyleColor(ImGuiCol_ButtonHovered, ImVec4(1, 1, 1, 0.06f));
	ImGui::PushStyleColor(ImGuiCol_ButtonActive, ImVec4(1, 1, 1, 0.10f));
	if (ImGui::SmallButton(showDetails ? zhl::text::hideDetails : zhl::text::showDetails))
		showDetails = !showDetails;
	ImGui::PopStyleColor(4);

	ImGui::EndChild();
	ImGui::PopStyleVar(3);
	ImGui::PopStyleColor(2);
}

// Starts the game, joining the network game at joinAddress when it is not 0.
void startPlaying(LauncherState &state, std::uint32_t joinAddress)
{
	// Check again right before the start: files can change while the window is open.
	checkEverything(state);
	if (!state.readyToPlay())
		return;
	// The game needs the network port the list listens on.
	state.lan.stop();
	std::string error;
	if (zhl::startGame(state.version.folder, state.zeroHour, error, joinAddress,
			zhl::resolveFrameRate(state.frameRate, state.monitorHz), state.vsync))
	{
		state.startGameAndClose = true;
		return;
	}
	state.message = std::string(zhl::text::startFailed) + " " + error;
	state.lanError.clear();
	if (!state.lan.start(state.lanError))
		state.lanError = std::string(zhl::text::lanFailed) + " " + state.lanError;
}

int monitorRefreshRate(HWND hwnd)
{
	MONITORINFOEXW info{};
	info.cbSize = sizeof(info);
	if (!GetMonitorInfoW(MonitorFromWindow(hwnd, MONITOR_DEFAULTTOPRIMARY), &info))
		return 0;
	DEVMODEW mode{};
	mode.dmSize = sizeof(mode);
	if (!EnumDisplaySettingsW(info.szDevice, ENUM_CURRENT_SETTINGS, &mode))
		return 0;
	return static_cast<int>(mode.dmDisplayFrequency);
}

std::string frameRateLabel(int choice, int monitorHz)
{
	char text[64];
	if (choice == zhl::kFrameRateMonitor)
		std::snprintf(text, sizeof(text), zhl::text::frameRateMonitor, zhl::resolveFrameRate(choice, monitorHz));
	else if (choice == zhl::kFrameRateUnlimited)
		std::snprintf(text, sizeof(text), "%s", zhl::text::frameRateUnlimited);
	else if (choice == 30)
		std::snprintf(text, sizeof(text), "%s", zhl::text::frameRateOriginal);
	else
		std::snprintf(text, sizeof(text), zhl::text::frameRateFixed, choice);
	return text;
}

// The frame rate list next to "check again"; the choice is kept in launcher.ini.
void drawFrameRate(LauncherState &state, HWND hwnd, ImVec2 at, float width, float height)
{
	const float scale = ImGui::GetStyle().FontScaleDpi;
	state.monitorHz = monitorRefreshRate(hwnd);
	ImGui::SetCursorScreenPos(at);
	ImGui::PushStyleColor(ImGuiCol_FrameBg, ImVec4(0.06f, 0.07f, 0.09f, 0.82f));
	ImGui::PushStyleColor(ImGuiCol_FrameBgHovered, ImVec4(0.14f, 0.16f, 0.19f, 0.90f));
	ImGui::PushStyleColor(ImGuiCol_Button, ImVec4(0.06f, 0.07f, 0.09f, 0.82f));
	ImGui::PushStyleColor(ImGuiCol_ButtonHovered, ImVec4(0.14f, 0.16f, 0.19f, 0.90f));
	ImGui::PushStyleVar(ImGuiStyleVar_FramePadding,
		ImVec2(ImGui::GetStyle().FramePadding.x, (height - ImGui::GetFontSize()) * 0.5f));
	ImGui::SetNextItemWidth(width);
	const std::string current = frameRateLabel(state.frameRate, state.monitorHz);
	if (ImGui::BeginCombo("##frameRate", current.c_str()))
	{
		for (int choice : zhl::kFrameRateChoices)
		{
			const bool selected = choice == state.frameRate;
			if (ImGui::Selectable(frameRateLabel(choice, state.monitorHz).c_str(), selected) && !selected)
			{
				state.frameRate = choice;
				zhl::writeSetting(state.root, "fps", zhl::frameRateToSetting(choice));
			}
			if (selected)
				ImGui::SetItemDefaultFocus();
		}
		ImGui::EndCombo();
	}
	ImGui::PopStyleVar();
	ImGui::PopStyleColor(4);
	if (ImGui::IsItemHovered())
		ImGui::SetTooltip("%s", zhl::text::frameRateHint);

	// Its name above it, and the VSync switch at the right end of that line.
	const float labelY = at.y - ImGui::GetFontSize() - 6.0f * scale;
	ImGui::SetCursorScreenPos(ImVec2(at.x + 2.0f * scale, labelY));
	ImGui::PushStyleColor(ImGuiCol_Text, colour::dim);
	ImGui::TextUnformatted(zhl::text::frameRate);
	ImGui::PopStyleColor();

	ImGui::PushStyleVar(ImGuiStyleVar_FramePadding, ImVec2(2.0f * scale, 1.0f * scale));
	const float boxWidth = ImGui::GetFrameHeight() + ImGui::GetStyle().ItemInnerSpacing.x + ImGui::CalcTextSize(zhl::text::vsync).x;
	ImGui::SetCursorScreenPos(ImVec2(at.x + width - boxWidth, labelY - 1.0f * scale));
	ImGui::PushStyleColor(ImGuiCol_FrameBg, ImVec4(0.06f, 0.07f, 0.09f, 0.82f));
	ImGui::PushStyleColor(ImGuiCol_FrameBgHovered, ImVec4(0.14f, 0.16f, 0.19f, 0.90f));
	ImGui::PushStyleColor(ImGuiCol_CheckMark, colour::accent);
	if (ImGui::Checkbox(zhl::text::vsync, &state.vsync))
		zhl::writeSetting(state.root, "vsync", state.vsync ? "on" : "off");
	ImGui::PopStyleColor(3);
	ImGui::PopStyleVar();
	if (ImGui::IsItemHovered())
		ImGui::SetTooltip("%s", zhl::text::vsyncHint);
}

void drawNetworkCard(LauncherState &state, ImVec2 at, float width, float height)
{
	const float scale = ImGui::GetStyle().FontScaleDpi;
	ImGui::SetCursorScreenPos(at);
	ImGui::PushStyleColor(ImGuiCol_ChildBg, colour::panel);
	ImGui::PushStyleColor(ImGuiCol_Border, colour::panelBorder);
	ImGui::PushStyleVar(ImGuiStyleVar_ChildRounding, 6.0f * scale);
	ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(20.0f * scale, 18.0f * scale));
	ImGui::PushStyleVar(ImGuiStyleVar_ItemSpacing, ImVec2(8.0f * scale, 7.0f * scale));
	ImGui::BeginChild("##network", ImVec2(width, height), ImGuiChildFlags_Borders | ImGuiChildFlags_AlwaysUseWindowPadding);

	ImGui::PushFont(g_fonts.display, 26.0f);
	ImGui::TextUnformatted(zhl::text::lanTitle);
	ImGui::PopFont();
	ImGui::Dummy(ImVec2(0.0f, 2.0f * scale));

	const bool ready = state.readyToPlay();
	const float buttonWidth = 120.0f * scale;
	// The list scrolls; the line for typing an address stays at the bottom.
	const float bottomHeight = ImGui::GetFrameHeight() * 2.0f + ImGui::GetTextLineHeightWithSpacing() * 2.0f + 10.0f * scale;
	ImGui::BeginChild("##games", ImVec2(0.0f, -bottomHeight), ImGuiChildFlags_None, ImGuiWindowFlags_NoBackground);
	if (!state.lanError.empty())
	{
		ImGui::PushStyleColor(ImGuiCol_Text, colour::bad);
		ImGui::TextWrapped("%s", state.lanError.c_str());
		ImGui::PopStyleColor();
	}
	const std::vector<zhl::LanGame> games = state.lan.games();
	if (games.empty() && state.lanError.empty())
	{
		// A slowly pulsing dot: the search is running.
		const float pulse = 0.5f + 0.5f * std::sin(static_cast<float>(ImGui::GetTime()) * 3.0f);
		checkLine(ImVec4(colour::accent.x, colour::accent.y, colour::accent.z, 0.35f + 0.65f * pulse), zhl::text::lanSearching);
		ImGui::Dummy(ImVec2(0.0f, 2.0f * scale));
		ImGui::PushStyleColor(ImGuiCol_Text, colour::dim);
		ImGui::TextWrapped("%s", zhl::text::lanHint);
		ImGui::PopStyleColor();
	}
	int row = 0;
	for (const zhl::LanGame &game : games)
	{
		ImGui::PushID(row++);
		const bool canJoin = !game.inProgress && game.openSlots > 0;
		const int places = static_cast<int>(game.players.size()) + game.computers + game.openSlots;
		const ImVec2 rowStart = ImGui::GetCursorScreenPos();
		const float rowWidth = ImGui::GetContentRegionAvail().x;

		char line[256];
		const std::string host = zhl::toUtf8(game.hostPlayer.empty() ? game.name : game.hostPlayer);
		snprintf(line, sizeof(line), zhl::text::lanGameOf, host.c_str());
		ImGui::PushFont(g_fonts.bold, 18.0f);
		ImGui::TextUnformatted(line);
		ImGui::PopFont();
		std::string details;
		snprintf(line, sizeof(line), zhl::text::lanDetails, zhl::mapDisplayName(game.map).c_str(),
			static_cast<int>(game.players.size()) + game.computers, places);
		details = line;
		if (game.inProgress)
			details += std::string(" \xc2\xb7 ") + zhl::text::lanStarted;
		else if (game.openSlots == 0)
			details += std::string(" \xc2\xb7 ") + zhl::text::lanFull;
		details += " \xc2\xb7 " + zhl::formatIPv4(game.hostAddress);
		ImGui::PushStyleColor(ImGuiCol_Text, colour::dim);
		ImGui::TextUnformatted(details.c_str());
		ImGui::PopStyleColor();
		const ImVec2 rowEnd = ImGui::GetCursorScreenPos();

		// The join button sits on the right, in the middle of the two lines.
		const float buttonHeight = ImGui::GetFrameHeight();
		ImGui::SetCursorScreenPos(ImVec2(rowStart.x + rowWidth - buttonWidth,
			rowStart.y + (rowEnd.y - rowStart.y - buttonHeight) * 0.5f - 3.0f * scale));
		ImGui::BeginDisabled(!ready || !canJoin);
		ImGui::PushStyleColor(ImGuiCol_Button, colour::accent);
		ImGui::PushStyleColor(ImGuiCol_ButtonHovered, colour::accentHover);
		ImGui::PushStyleColor(ImGuiCol_ButtonActive, colour::accentActive);
		ImGui::PushStyleColor(ImGuiCol_Text, ImVec4(0.08f, 0.07f, 0.05f, 1.0f));
		if (ImGui::Button(zhl::text::lanJoin, ImVec2(buttonWidth, 0.0f)))
			startPlaying(state, game.hostAddress);
		ImGui::PopStyleColor(4);
		ImGui::EndDisabled();
		ImGui::SetCursorScreenPos(rowEnd);
		ImGui::Separator();
		ImGui::PopID();
	}
	ImGui::EndChild();

	// Joining by address, for games the list cannot see (direct connect, or a network that
	// does not pass broadcasts on).
	ImGui::Separator();
	ImGui::PushStyleColor(ImGuiCol_Text, colour::dim);
	ImGui::TextUnformatted(zhl::text::lanByAddress);
	ImGui::PopStyleColor();
	ImGui::SetNextItemWidth(ImGui::GetContentRegionAvail().x - buttonWidth - 8.0f * scale);
	ImGui::PushStyleColor(ImGuiCol_FrameBg, ImVec4(0.0f, 0.0f, 0.0f, 0.45f));
	const bool entered = ImGui::InputTextWithHint("##address", zhl::text::lanAddressHint, state.joinAddress,
		sizeof(state.joinAddress), ImGuiInputTextFlags_CharsDecimal | ImGuiInputTextFlags_EnterReturnsTrue);
	ImGui::PopStyleColor();
	ImGui::SameLine();
	std::uint32_t typed = 0;
	const bool valid = zhl::parseIPv4(state.joinAddress, typed);
	ImGui::BeginDisabled(!ready || state.joinAddress[0] == 0);
	const bool pressed = secondaryButton(zhl::text::lanJoin, ImVec2(buttonWidth, 0.0f));
	ImGui::EndDisabled();
	if ((pressed || (entered && ready)) && state.joinAddress[0] != 0)
	{
		if (valid)
			startPlaying(state, typed);
		else
			state.message = zhl::text::lanBadAddress;
	}

	ImGui::EndChild();
	ImGui::PopStyleVar(3);
	ImGui::PopStyleColor(2);
}

void drawUi(LauncherState &state, HWND hwnd, double now)
{
	const ImGuiViewport *viewport = ImGui::GetMainViewport();
	const ImVec2 size = viewport->WorkSize;
	const float scale = ImGui::GetStyle().FontScaleDpi;
	const float pad = 40.0f * scale;
	drawBackground(size, now);

	ImGui::SetNextWindowPos(viewport->WorkPos);
	ImGui::SetNextWindowSize(size);
	ImGui::Begin("##launcher", nullptr,
		ImGuiWindowFlags_NoDecoration | ImGuiWindowFlags_NoMove | ImGuiWindowFlags_NoSavedSettings
			| ImGuiWindowFlags_NoBringToFrontOnFocus | ImGuiWindowFlags_NoBackground);

	// Header
	ImGui::SetCursorScreenPos(ImVec2(pad, 30.0f * scale));
	ImGui::PushFont(g_fonts.bold, 14.0f);
	ImGui::PushStyleColor(ImGuiCol_Text, colour::accent);
	ImGui::TextUnformatted(zhl::text::tagline);
	ImGui::PopStyleColor();
	ImGui::PopFont();
	ImGui::SetCursorScreenPos(ImVec2(pad - 2.0f * scale, 50.0f * scale));
	ImGui::PushFont(g_fonts.display, 50.0f);
	ImGui::PushStyleColor(ImGuiCol_Text, colour::text);
	ImGui::TextUnformatted(zhl::text::title);
	ImGui::PopStyleColor();
	ImGui::PopFont();
	if (state.hasVersion)
	{
		const zhl::Manifest &manifest = state.version.manifest;
		char line[256];
		snprintf(line, sizeof(line), zhl::text::versionShort, manifest.version.c_str(),
			static_cast<unsigned long long>(manifest.build), manifest.channel.c_str());
		ImGui::SetCursorScreenPos(ImVec2(pad, 112.0f * scale));
		ImGui::PushStyleColor(ImGuiCol_Text, colour::dim);
		ImGui::TextUnformatted(line);
		ImGui::PopStyleColor();
	}

	// Status on the left
	const float playHeight = 64.0f * scale;
	const float cardTop = 150.0f * scale;
	drawStatusCard(state, hwnd, ImVec2(pad, cardTop), 440.0f * scale, size.y - cardTop - playHeight - pad - 24.0f * scale);

	// The games of the network on the right, above the buttons and the message line
	const float networkWidth = 460.0f * scale;
	const float networkBottom = size.y - pad - playHeight - 70.0f * scale;
	drawNetworkCard(state, ImVec2(size.x - pad - networkWidth, cardTop), networkWidth, networkBottom - cardTop);

	// The big button and "check again" at the bottom right
	const float playWidth = 280.0f * scale;
	const ImVec2 playAt(size.x - pad - playWidth, size.y - pad - playHeight);
	const float recheckHeight = 40.0f * scale;
	const float recheckWidth = 170.0f * scale;
	ImGui::SetCursorScreenPos(ImVec2(playAt.x - recheckWidth - 14.0f * scale, playAt.y + (playHeight - recheckHeight) * 0.5f));
	if (secondaryButton(zhl::text::recheck, ImVec2(recheckWidth, recheckHeight)))
	{
		state.message.clear();
		checkEverything(state);
	}
	const float frameRateWidth = 200.0f * scale;
	drawFrameRate(state, hwnd, ImVec2(playAt.x - recheckWidth - 28.0f * scale - frameRateWidth,
		playAt.y + (playHeight - recheckHeight) * 0.5f), frameRateWidth, recheckHeight);

	ImGui::SetCursorScreenPos(playAt);
	ImGui::BeginDisabled(!state.readyToPlay());
	ImGui::PushStyleColor(ImGuiCol_Button, colour::accent);
	ImGui::PushStyleColor(ImGuiCol_ButtonHovered, colour::accentHover);
	ImGui::PushStyleColor(ImGuiCol_ButtonActive, colour::accentActive);
	ImGui::PushStyleColor(ImGuiCol_Text, ImVec4(0.08f, 0.07f, 0.05f, 1.0f));
	ImGui::PushStyleVar(ImGuiStyleVar_FrameRounding, 4.0f * scale);
	ImGui::PushFont(g_fonts.display, 30.0f);
	if (ImGui::Button(zhl::text::playBig, ImVec2(playWidth, playHeight)))
		startPlaying(state, 0);
	ImGui::PopFont();
	ImGui::PopStyleVar();
	ImGui::PopStyleColor(4);
	ImGui::EndDisabled();

	if (!state.message.empty())
	{
		const float width = 520.0f * scale;
		ImGui::SetCursorScreenPos(ImVec2(size.x - pad - width, playAt.y - 54.0f * scale));
		ImGui::PushTextWrapPos(size.x - pad);
		ImGui::PushStyleColor(ImGuiCol_Text, colour::bad);
		ImGui::TextWrapped("%s", state.message.c_str());
		ImGui::PopStyleColor();
		ImGui::PopTextWrapPos();
	}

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

void loadFonts()
{
	// Fonts from Windows itself: Segoe UI has the umlauts, Bahnschrift is for titles. The built-in
	// font stands in for any that is missing.
	ImGuiIO &io = ImGui::GetIO();
	wchar_t windows[MAX_PATH] = {};
	GetWindowsDirectoryW(windows, MAX_PATH);
	auto load = [&](const wchar_t *file) -> ImFont * {
		const fs::path path = fs::path(windows) / L"Fonts" / file;
		if (GetFileAttributesW(path.c_str()) == INVALID_FILE_ATTRIBUTES)
			return nullptr;
		return io.Fonts->AddFontFromFileTTF(zhl::toUtf8(path.wstring()).c_str(), 18.0f);
	};
	g_fonts.body = load(L"segoeui.ttf");
	if (g_fonts.body == nullptr)
		g_fonts.body = io.Fonts->AddFontDefault();
	g_fonts.bold = load(L"segoeuib.ttf");
	if (g_fonts.bold == nullptr)
		g_fonts.bold = g_fonts.body;
	g_fonts.display = load(L"bahnschrift.ttf");
	if (g_fonts.display == nullptr)
		g_fonts.display = g_fonts.bold;
	io.FontDefault = g_fonts.body;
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
	{
		std::wstring self(32768, L'\0');
		self.resize(GetModuleFileNameW(nullptr, self.data(), static_cast<DWORD>(self.size())));
		state.exePath = fs::path(self);
	}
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
	zhl::removeOldLauncher(state.exePath);
	state.source = loadUpdateSource(state.root);
	checkEverything(state);

	ImGui_ImplWin32_EnableDpiAwareness();
	const float scale = ImGui_ImplWin32_GetDpiScaleForMonitor(MonitorFromPoint(POINT{0, 0}, MONITOR_DEFAULTTOPRIMARY));

	WNDCLASSEXW windowClass = {sizeof(windowClass), CS_CLASSDC, windowProc, 0, 0, instance,
		LoadIconW(instance, MAKEINTRESOURCEW(1)), LoadCursorW(nullptr, IDC_ARROW), nullptr, nullptr, L"ZHLauncher",
		nullptr};
	RegisterClassExW(&windowClass);
	const DWORD style = WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX;
	RECT rect = {0, 0, static_cast<LONG>(1100 * scale), static_cast<LONG>(640 * scale)};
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
	imguiStyle.FramePadding = ImVec2(12.0f, 6.0f);
	imguiStyle.Colors[ImGuiCol_Text] = colour::text;
	imguiStyle.ScaleAllSizes(scale);
	imguiStyle.FontScaleDpi = scale;
	loadFonts();
	for (int id = 101; id <= 104; ++id)
	{
		LoadedImage image;
		if (images::loadResource(g_device, id, image))
			g_backgrounds.push_back(image);
	}
	ImGui_ImplWin32_Init(hwnd);
	ImGui_ImplDX11_Init(g_device, g_context);

	state.frameRate = zhl::frameRateFromSetting(zhl::readSetting(state.root, "fps"));
	state.vsync = zhl::readSetting(state.root, "vsync") != "off";
	if (!state.lan.start(state.lanError))
		state.lanError = std::string(zhl::text::lanFailed) + " " + state.lanError;

	// Look for an update right away (Muss 4: updates arrive without handwork).
	if (state.source.configured())
		state.updater.start(state.root, state.publicKey, state.source, hwnd);

	const auto started = std::chrono::steady_clock::now();
	auto secondsSinceStart = [&]() {
		return std::chrono::duration<double>(std::chrono::steady_clock::now() - started).count();
	};
	bool done = false;
	while (!done)
	{
		// Wait for input instead of drawing all the time: the launcher should cost nothing. Only
		// while two backgrounds fade into each other does it draw smoothly.
		MsgWaitForMultipleObjects(0, nullptr, FALSE, backgroundIsFading(secondsSinceStart()) ? 16 : 250, QS_ALLINPUT);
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

		afterUpdate(state);

		ImGui_ImplDX11_NewFrame();
		ImGui_ImplWin32_NewFrame();
		ImGui::NewFrame();
		drawUi(state, hwnd, secondsSinceStart());
		ImGui::Render();
		const float clear[4] = {0.06f, 0.06f, 0.07f, 1.0f};
		g_context->OMSetRenderTargets(1, &g_renderTarget, nullptr);
		g_context->ClearRenderTargetView(g_renderTarget, clear);
		ImGui_ImplDX11_RenderDrawData(ImGui::GetDrawData());
		g_swapChain->Present(1, 0);

		if (state.startGameAndClose || state.restartLauncher)
			done = true;
	}
	state.updater.cancelAndWait();

	images::releaseAll(g_backgrounds);
	ImGui_ImplDX11_Shutdown();
	ImGui_ImplWin32_Shutdown();
	ImGui::DestroyContext();
	releaseDevice();
	DestroyWindow(hwnd);
	UnregisterClassW(windowClass.lpszClassName, instance);
	CoUninitialize();

	if (state.restartLauncher)
	{
		// The new launcher takes over; it removes ZHLauncher.old.exe when it can.
		STARTUPINFOW startup{};
		startup.cb = sizeof(startup);
		PROCESS_INFORMATION process{};
		std::wstring commandLine = L"\"" + state.exePath.wstring() + L"\"";
		if (CreateProcessW(state.exePath.c_str(), commandLine.data(), nullptr, nullptr, FALSE, 0, nullptr,
				state.root.c_str(), &startup, &process))
		{
			CloseHandle(process.hThread);
			CloseHandle(process.hProcess);
		}
	}
	return 0;
}
