// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: finding the player's own Steam copy of Zero Hour and checking it is complete.

#include "Steam.h"

#include "Manifest.h"
#include "Text.h"
#include "WinCommon.h"

#include <algorithm>

namespace zhl
{

namespace
{

// Reads the quoted value that follows a quoted key on the same line, as in:   "path"		"D:\\SteamLibrary"
// VDF escapes backslash and quote with a backslash.
std::vector<std::string> quotedValuesOf(std::string_view text, std::string_view key)
{
	std::vector<std::string> values;
	const std::string quotedKey = "\"" + std::string(key) + "\"";
	std::size_t pos = 0;
	while ((pos = text.find(quotedKey, pos)) != std::string_view::npos)
	{
		pos += quotedKey.size();
		std::size_t open = pos;
		while (open < text.size() && (text[open] == ' ' || text[open] == '\t'))
			++open;
		if (open >= text.size() || text[open] != '"')
			continue; // a key that opens a block, not a value
		std::string value;
		std::size_t i = open + 1;
		for (; i < text.size() && text[i] != '"' && text[i] != '\n'; ++i)
		{
			if (text[i] == '\\' && i + 1 < text.size())
				++i;
			value.push_back(text[i]);
		}
		if (i < text.size() && text[i] == '"')
			values.push_back(value);
		pos = i;
	}
	return values;
}

bool isDirectory(const std::filesystem::path &path)
{
	const DWORD attributes = GetFileAttributesW(path.c_str());
	return attributes != INVALID_FILE_ATTRIBUTES && (attributes & FILE_ATTRIBUTE_DIRECTORY) != 0;
}

bool isFile(const std::filesystem::path &path)
{
	const DWORD attributes = GetFileAttributesW(path.c_str());
	return attributes != INVALID_FILE_ATTRIBUTES && (attributes & FILE_ATTRIBUTE_DIRECTORY) == 0;
}

} // namespace

std::filesystem::path steamInstallPath()
{
	wchar_t buffer[MAX_PATH * 2] = {};
	DWORD size = sizeof(buffer);
	if (RegGetValueW(HKEY_CURRENT_USER, L"Software\\Valve\\Steam", L"SteamPath", RRF_RT_REG_SZ, nullptr, buffer, &size)
		!= ERROR_SUCCESS)
		return {};
	std::wstring path(buffer);
	std::replace(path.begin(), path.end(), L'/', L'\\');
	return std::filesystem::path(path);
}

std::vector<std::wstring> parseLibraryFolders(std::string_view vdf)
{
	std::vector<std::wstring> folders;
	for (const std::string &value : quotedValuesOf(vdf, "path"))
		folders.push_back(fromUtf8(value));
	return folders;
}

std::wstring parseInstallDir(std::string_view acf)
{
	const std::vector<std::string> values = quotedValuesOf(acf, "installdir");
	return values.empty() ? std::wstring() : fromUtf8(values.front());
}

std::vector<std::filesystem::path> steamLibraries(const std::filesystem::path &steamPath)
{
	std::vector<std::filesystem::path> libraries;
	if (steamPath.empty())
		return libraries;
	libraries.push_back(steamPath);
	std::string vdf;
	if (readSmallFile(steamPath / L"steamapps" / L"libraryfolders.vdf", 1 << 20, vdf))
	{
		for (const std::wstring &folder : parseLibraryFolders(vdf))
		{
			const std::filesystem::path library(folder);
			const bool known = std::any_of(libraries.begin(), libraries.end(), [&](const std::filesystem::path &p) {
				return _wcsicmp(p.c_str(), library.c_str()) == 0;
			});
			if (!known)
				libraries.push_back(library);
		}
	}
	return libraries;
}

std::filesystem::path findZeroHour()
{
	for (const std::filesystem::path &library : steamLibraries(steamInstallPath()))
	{
		const std::filesystem::path steamapps = library / L"steamapps";
		std::string acf;
		if (!readSmallFile(steamapps / (std::wstring(L"appmanifest_") + kZeroHourAppId + L".acf"), 1 << 20, acf))
			continue;
		const std::wstring installDir = parseInstallDir(acf);
		// The folder name comes from a file on disk: keep it to one plain folder name.
		if (installDir.empty() || installDir.find_first_of(L"\\/:") != std::wstring::npos || installDir == L".."
			|| installDir == L".")
			continue;
		const std::filesystem::path folder = steamapps / L"common" / installDir;
		if (isDirectory(folder))
			return folder;
	}
	return {};
}

GameDataCheck checkGameData(const std::filesystem::path &zeroHourDir)
{
	static const wchar_t *const required[] = {
		L"INIZH.big",
		L"MapsZH.big",
		L"TerrainZH.big",
		L"TexturesZH.big",
		L"W3DZH.big",
		L"WindowZH.big",
		L"ZH_Generals\\INI.big",
		L"ZH_Generals\\maps.big",
		L"ZH_Generals\\Terrain.big",
		L"ZH_Generals\\Textures.big",
		L"ZH_Generals\\W3D.big",
		L"ZH_Generals\\Window.big",
	};
	GameDataCheck check;
	for (const wchar_t *file : required)
		if (zeroHourDir.empty() || !isFile(zeroHourDir / file))
			check.missing.push_back(file);
	return check;
}

} // namespace zhl
