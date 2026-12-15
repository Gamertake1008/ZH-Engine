// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: what the game needs from Windows, and starting it.

#include "Game.h"

#include "Lan.h"
#include "Text.h"
#include "WinCommon.h"

namespace zhl
{

std::vector<std::wstring> missingVcRuntime()
{
	static const wchar_t *const dlls[] = {
		L"vcruntime140.dll",
		L"vcruntime140_1.dll",
		L"msvcp140.dll",
		L"msvcp140_atomic_wait.dll",
	};
	std::vector<std::wstring> missing;
	for (const wchar_t *dll : dlls)
	{
		// Only the system folder: that is where the Microsoft installer puts them.
		HMODULE module = LoadLibraryExW(dll, nullptr, LOAD_LIBRARY_SEARCH_SYSTEM32 | LOAD_LIBRARY_AS_DATAFILE);
		if (module == nullptr)
			missing.push_back(dll);
		else
			FreeLibrary(module);
	}
	return missing;
}

namespace
{

// Quotes one argument for CommandLineToArgvW / the MSVC runtime: backslashes before a quote and
// at the end are doubled, quotes are escaped.
std::wstring quoteArgument(const std::wstring &argument)
{
	std::wstring quoted = L"\"";
	std::size_t backslashes = 0;
	for (wchar_t c : argument)
	{
		if (c == L'\\')
		{
			++backslashes;
			continue;
		}
		if (c == L'"')
			quoted.append(backslashes * 2 + 1, L'\\');
		else
			quoted.append(backslashes, L'\\');
		backslashes = 0;
		quoted.push_back(c);
	}
	quoted.append(backslashes * 2, L'\\');
	quoted.push_back(L'"');
	return quoted;
}

} // namespace

int frameRateFromSetting(const std::string &setting)
{
	if (setting == "unlimited")
		return kFrameRateUnlimited;
	for (int choice : kFrameRateChoices)
		if (choice > 0 && setting == std::to_string(choice))
			return choice;
	return kFrameRateMonitor;
}

std::string frameRateToSetting(int choice)
{
	if (choice == kFrameRateUnlimited)
		return "unlimited";
	if (choice > 0)
		return std::to_string(choice);
	return "monitor";
}

int resolveFrameRate(int choice, int monitorHz)
{
	if (choice != kFrameRateMonitor)
		return choice;
	return monitorHz >= 30 && monitorHz <= 1000 ? monitorHz : 60;
}

std::wstring gameCommandLine(const std::filesystem::path &exe, const std::filesystem::path &zeroHourDir,
	std::uint32_t joinAddress, int frameRate, bool vsync)
{
	std::wstring line = quoteArgument(exe.wstring()) + L" -setCwd " + quoteArgument(zeroHourDir.wstring());
	if (frameRate == kFrameRateUnlimited)
		line += L" -noFPSLimit";
	else if (frameRate > 0)
		line += L" -fps " + std::to_wstring(frameRate);
	if (!vsync)
		line += L" -noVSync";
	if (joinAddress != 0)
		line += L" -joinLAN " + fromUtf8(formatIPv4(joinAddress));
	return line;
}

bool startGame(const std::filesystem::path &versionFolder, const std::filesystem::path &zeroHourDir, std::string &error,
	std::uint32_t joinAddress, int frameRate, bool vsync)
{
	const std::filesystem::path exe = versionFolder / L"generalszh.exe";
	std::wstring commandLine = gameCommandLine(exe, zeroHourDir, joinAddress, frameRate, vsync);
	STARTUPINFOW startup{};
	startup.cb = sizeof(startup);
	PROCESS_INFORMATION process{};
	// The version folder is the start folder, so the game's DLLs and nothing else are found first;
	// -setCwd then moves the game to the Steam folder for its data.
	if (!CreateProcessW(exe.c_str(), commandLine.data(), nullptr, nullptr, FALSE, 0, nullptr, versionFolder.c_str(),
			&startup, &process))
	{
		error = "CreateProcess failed with error " + std::to_string(GetLastError());
		return false;
	}
	CloseHandle(process.hThread);
	CloseHandle(process.hProcess);
	return true;
}

} // namespace zhl
