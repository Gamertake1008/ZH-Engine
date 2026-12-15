// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: updates.
//
// Where updates come from (two address patterns):
//   channel URL, with {channel}:  a tiny text file with the newest build of that channel: "<build>\n"
//   release URL, with {build}:    the folder of one release; it holds manifest.txt, manifest.sig and
//                                 every file under its SHA-256 as name (flat, as release assets are)
// For GitHub, for example:
//   https://raw.githubusercontent.com/<owner>/<repo>/main/channels/{channel}
//   https://github.com/<owner>/<repo>/releases/download/build-{build}/
//
// The channel file is not signed and needs not be: it only says which release to look at. The
// release's manifest is checked against the built-in key, its build must match and may never be
// lower than the installed one, and every file is checked against its hash before it is used.
//
// Only files whose content changed are downloaded; the rest is copied from the current version.
// The download goes to <root>/download/<build>/ and survives an interruption: the next attempt
// keeps every file that is already complete and correct. The current version is not touched
// until installRelease switches over in one step.

#pragma once

#include "Http.h"
#include "Manifest.h"

#include <atomic>
#include <cstdint>
#include <filesystem>
#include <functional>
#include <string>

namespace zhl
{

struct UpdateSource
{
	std::string channelUrl; // with {channel}
	std::string releaseUrl; // with {build}, ends with "/"
	std::string channel;    // "stable" or "test"

	bool configured() const { return !channelUrl.empty() && !releaseUrl.empty() && isValidChannel(channel); }
};

enum class UpdateResult
{
	NoSource,  // no update addresses configured
	UpToDate,  // nothing newer (or the server is behind us)
	Installed, // a new version (or a repaired one) is now current
	Failed,
	Cancelled,
};

struct UpdateProgress
{
	std::uint64_t build = 0;        // the build being installed
	std::size_t filesToFetch = 0;   // files that must be downloaded
	std::size_t filesFetched = 0;
	std::uint64_t bytesToFetch = 0; // their total size
	std::uint64_t bytesFetched = 0;
};

using UpdateProgressFn = std::function<void(const UpdateProgress &)>;

// Fills in the address patterns.
std::string channelUrlFor(const UpdateSource &source);
std::string releaseUrlFor(const UpdateSource &source, std::uint64_t build);

// Parses the channel file: one decimal build number and a newline.
bool parseChannelFile(const std::string &text, std::uint64_t &build);

// Checks for a newer build and installs it. Also repairs the current build if its files are damaged.
UpdateResult updateToLatest(Fetcher &fetcher, const std::filesystem::path &root, const KeyBlob &publicKey,
	const UpdateSource &source, const UpdateProgressFn &progress, const std::atomic<bool> *cancel,
	std::uint64_t &installedBuild, std::string &error);

// Replaces the running launcher with newExe. The running file is renamed to ZHLauncher.old.exe
// (Windows allows renaming a running exe), the new one is copied in its place. On failure the old
// one is put back.
bool replaceRunningLauncher(const std::filesystem::path &runningExe, const std::filesystem::path &newExe,
	std::string &error);

// Removes ZHLauncher.old.exe left by a self-update, if it is no longer in use.
void removeOldLauncher(const std::filesystem::path &runningExe);

} // namespace zhl
