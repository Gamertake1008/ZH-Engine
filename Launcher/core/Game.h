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

// The game's command line: our exe, and the Steam folder as its working folder for the data.
// With a host address (IPv4, first part in the top byte) the game joins that network game.
std::wstring gameCommandLine(const std::filesystem::path &exe, const std::filesystem::path &zeroHourDir,
	std::uint32_t joinAddress = 0);

// Starts generalszh.exe from the version folder. Does not wait for it.
bool startGame(const std::filesystem::path &versionFolder, const std::filesystem::path &zeroHourDir, std::string &error,
	std::uint32_t joinAddress = 0);

} // namespace zhl
