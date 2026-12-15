// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: the versions folder next to the launcher.
//
//   <root>/ZHLauncher.exe
//   <root>/versions/<build>/            one complete version: its files, manifest.txt, manifest.sig
//   <root>/current                      the build number that is played, as text
//   <root>/download/<build>/            an update being downloaded (may be resumed)
//   <root>/launcher.ini                 settings (Steam folder chosen by hand, update channel)
//
// A version folder is filled under versions/<build>.new and renamed when every file is in place
// and checked; "current" is replaced in one step afterwards. A crash at any point leaves the
// previous version playable.

#pragma once

#include "Manifest.h"

#include <filesystem>
#include <string>

namespace zhl
{

struct InstalledVersion
{
	Manifest manifest;
	std::filesystem::path folder;
};

// The build number in <root>/current, or 0 if there is none.
std::uint64_t readCurrentBuild(const std::filesystem::path &root);

// Loads the version "current" points to and checks its signature. Does not check the files.
bool loadCurrentVersion(const std::filesystem::path &root, const KeyBlob &publicKey, InstalledVersion &version,
	std::string &error);

// Installs a release folder (manifest.txt, manifest.sig, objects/<sha256>) as a new version and
// makes it current. Refuses a build lower than the current one, so that an old signed release
// cannot be played back to the player.
bool installRelease(const std::filesystem::path &releaseDir, const std::filesystem::path &root,
	const KeyBlob &publicKey, std::string &error);

// Keeps the current version and the one before it (to fall back to), removes older version
// folders and leftovers of interrupted installs (*.new).
void pruneVersions(const std::filesystem::path &root);

// launcher.ini: "key=value" lines, UTF-8. Unknown keys are kept when writing.
std::string readSetting(const std::filesystem::path &root, const std::string &key);
bool writeSetting(const std::filesystem::path &root, const std::string &key, const std::string &value);

// The Steam folder chosen by hand ("steam"), or empty.
std::filesystem::path readSteamOverride(const std::filesystem::path &root);
bool writeSteamOverride(const std::filesystem::path &root, const std::filesystem::path &zeroHourDir);

} // namespace zhl
