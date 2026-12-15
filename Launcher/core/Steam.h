// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: finding the player's own Steam copy of Zero Hour and checking it is complete.
// Nothing here writes to the Steam folder.

#pragma once

#include <filesystem>
#include <string>
#include <string_view>
#include <vector>

namespace zhl
{

// Steam app id of "Command & Conquer Generals Zero Hour" (The Ultimate Collection).
constexpr const wchar_t *kZeroHourAppId = L"2732960";

// Steam's install folder from HKCU\Software\Valve\Steam\SteamPath, or empty.
std::filesystem::path steamInstallPath();

// The "path" entries of steamapps/libraryfolders.vdf. The Steam folder itself is always first.
std::vector<std::filesystem::path> steamLibraries(const std::filesystem::path &steamPath);

// Parses the "path" values out of the text of a libraryfolders.vdf (UTF-8). Exposed for tests.
std::vector<std::wstring> parseLibraryFolders(std::string_view vdf);

// Reads "installdir" out of the text of an appmanifest_<id>.acf (UTF-8). Empty if absent.
std::wstring parseInstallDir(std::string_view acf);

// The Zero Hour folder of the first library that has it, or empty.
std::filesystem::path findZeroHour();

// The files our game needs in the Zero Hour folder (language-independent part).
struct GameDataCheck
{
	std::vector<std::wstring> missing; // relative paths
	bool ok() const { return missing.empty(); }
};

GameDataCheck checkGameData(const std::filesystem::path &zeroHourDir);

} // namespace zhl
