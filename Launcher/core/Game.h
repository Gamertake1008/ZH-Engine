// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: what the game needs from Windows, and starting it.

#pragma once

#include <cstdint>
#include <filesystem>
#include <string>
#include <vector>

namespace zhl
{

// The Visual C++ 2015-2022 x64 runtime DLLs our game imports that Windows does not ship.
// Returns the ones that cannot be found in the system folder.
std::vector<std::wstring> missingVcRuntime();

// Microsoft's own download of the runtime.
constexpr const wchar_t *kVcRuntimeUrl = L"https://aka.ms/vs/17/release/vc_redist.x64.exe";

// Frame rate limits the launcher offers, in the order of its list. kFrameRateMonitor follows the
// screen's refresh rate, kFrameRateUnlimited removes the limit, kFrameRateGame leaves the game's own
// setting (30 frames per second from its data files).
constexpr int kFrameRateGame = -1;
constexpr int kFrameRateMonitor = -2;
constexpr int kFrameRateUnlimited = 0;
constexpr int kFrameRateChoices[] = { kFrameRateMonitor, 30, 60, 120, 144, 165, 240, kFrameRateUnlimited };

// launcher.ini value <-> choice. Unknown or missing values mean kFrameRateMonitor.
int frameRateFromSetting(const std::string &setting);
std::string frameRateToSetting(int choice);

// The frame rate to give the game for a choice: kFrameRateMonitor becomes the refresh rate (60 if it
// is unknown or below 30).
int resolveFrameRate(int choice, int monitorHz);

// The game's command line: our exe, and the Steam folder as its working folder for the data.
// With a host address (IPv4, first part in the top byte) the game joins that network game.
// frameRate (resolved) adds -fps <n>, or -noFPSLimit for kFrameRateUnlimited; vsync false adds -noVSync
// (full screen then does not wait for the screen).
std::wstring gameCommandLine(const std::filesystem::path &exe, const std::filesystem::path &zeroHourDir,
	std::uint32_t joinAddress = 0, int frameRate = kFrameRateGame, bool vsync = true);

// Starts generalszh.exe from the version folder. Does not wait for it.
bool startGame(const std::filesystem::path &versionFolder, const std::filesystem::path &zeroHourDir, std::string &error,
	std::uint32_t joinAddress = 0, int frameRate = kFrameRateGame, bool vsync = true);

} // namespace zhl
