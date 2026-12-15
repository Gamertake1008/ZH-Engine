// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: the versions folder next to the launcher.

#include "Install.h"

#include "Text.h"
#include "WinCommon.h"

#include <system_error>
#include <utility>
#include <vector>

namespace zhl
{

namespace fs = std::filesystem;

namespace
{

bool parseBuild(const std::string &text, std::uint64_t &build)
{
	std::string trimmed = text;
	while (!trimmed.empty() && (trimmed.back() == '\n' || trimmed.back() == '\r'))
		trimmed.pop_back();
	if (trimmed.empty() || trimmed.size() > 16 || (trimmed.size() > 1 && trimmed[0] == '0'))
		return false;
	std::uint64_t value = 0;
	for (char c : trimmed)
	{
		if (c < '0' || c > '9')
			return false;
		value = value * 10 + static_cast<std::uint64_t>(c - '0');
	}
	build = value;
	return value > 0;
}

// Writes a small file next to its target and moves it over the target in one step.
bool replaceFile(const fs::path &target, const std::string &contents)
{
	const fs::path temp = fs::path(target).concat(L".tmp");
	HANDLE handle = CreateFileW(temp.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
	if (handle == INVALID_HANDLE_VALUE)
		return false;
	DWORD written = 0;
	const bool ok = WriteFile(handle, contents.data(), static_cast<DWORD>(contents.size()), &written, nullptr)
		&& written == contents.size() && FlushFileBuffers(handle);
	CloseHandle(handle);
	if (!ok)
	{
		DeleteFileW(temp.c_str());
		return false;
	}
	return MoveFileExW(temp.c_str(), target.c_str(), MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH) != 0;
}

fs::path versionFolder(const fs::path &root, std::uint64_t build)
{
	return root / L"versions" / std::to_wstring(build);
}

} // namespace

std::uint64_t readCurrentBuild(const fs::path &root)
{
	std::string text;
	std::uint64_t build = 0;
	if (!readSmallFile(root / L"current", 64, text) || !parseBuild(text, build))
		return 0;
	return build;
}

bool loadCurrentVersion(const fs::path &root, const KeyBlob &publicKey, InstalledVersion &version, std::string &error)
{
	const std::uint64_t build = readCurrentBuild(root);
	if (build == 0)
	{
		error = "no version installed";
		return false;
	}
	InstalledVersion result;
	result.folder = versionFolder(root, build);
	if (!loadSignedManifest(result.folder, publicKey, result.manifest, error))
		return false;
	if (result.manifest.build != build)
	{
		error = "the version folder holds another build";
		return false;
	}
	version = std::move(result);
	return true;
}

bool installRelease(const fs::path &releaseDir, const fs::path &root, const KeyBlob &publicKey, std::string &error)
{
	Manifest manifest;
	if (!loadSignedManifest(releaseDir, publicKey, manifest, error))
		return false;

	const std::uint64_t current = readCurrentBuild(root);
	if (manifest.build < current)
	{
		error = "the release is older than the installed version";
		return false;
	}

	std::error_code ec;
	const fs::path finalFolder = versionFolder(root, manifest.build);
	const bool alreadyThere = fs::is_directory(finalFolder, ec);
	if (alreadyThere)
	{
		// Same build again (for example a repair): accept it only if it is complete and signed.
		Manifest existing;
		std::string existingError;
		if (!loadSignedManifest(finalFolder, publicKey, existing, existingError) || existing.build != manifest.build
			|| !checkInstalledFiles(finalFolder, existing).empty())
		{
			fs::remove_all(finalFolder, ec);
			if (ec)
			{
				error = "cannot remove the broken version folder";
				return false;
			}
		}
	}

	if (!fs::is_directory(finalFolder, ec))
	{
		const fs::path newFolder = fs::path(finalFolder).concat(L".new");
		fs::remove_all(newFolder, ec);
		fs::create_directories(newFolder, ec);
		if (ec)
		{
			error = "cannot create " + toUtf8(newFolder.wstring());
			return false;
		}
		for (const ManifestFile &file : manifest.files)
		{
			const fs::path object = releaseDir / L"objects" / fromUtf8(toHex(file.sha256));
			const fs::path target = resolveManifestPath(newFolder, file.path);
			fs::create_directories(target.parent_path(), ec);
			if (ec || !fs::copy_file(object, target, fs::copy_options::overwrite_existing, ec) || ec)
			{
				error = "cannot copy " + file.path;
				return false;
			}
		}
		// Check what actually landed on disk, not what was read.
		const std::vector<FileCheck> problems = checkInstalledFiles(newFolder, manifest);
		if (!problems.empty())
		{
			error = "file " + problems.front().path + " is " + describe(problems.front().problem) + " after copying";
			return false;
		}
		if (!fs::copy_file(releaseDir / L"manifest.txt", newFolder / L"manifest.txt", ec) || ec
			|| !fs::copy_file(releaseDir / L"manifest.sig", newFolder / L"manifest.sig", ec) || ec)
		{
			error = "cannot copy the manifest";
			return false;
		}
		// The copied manifest must be the one that was checked.
		Manifest copied;
		if (!loadSignedManifest(newFolder, publicKey, copied, error) || copied.build != manifest.build)
		{
			error = "the copied manifest does not verify";
			return false;
		}
		if (!MoveFileExW(newFolder.c_str(), finalFolder.c_str(), MOVEFILE_WRITE_THROUGH))
		{
			error = "cannot rename the new version folder";
			return false;
		}
	}

	if (!replaceFile(root / L"current", std::to_string(manifest.build) + "\n"))
	{
		error = "cannot switch to the new version";
		return false;
	}
	return true;
}

namespace
{

std::vector<std::pair<std::string, std::string>> readSettings(const fs::path &root)
{
	std::vector<std::pair<std::string, std::string>> settings;
	std::string text;
	if (!readSmallFile(root / L"launcher.ini", 64 * 1024, text))
		return settings;
	std::size_t pos = 0;
	while (pos < text.size())
	{
		std::size_t end = text.find('\n', pos);
		if (end == std::string::npos)
			end = text.size();
		std::string line = text.substr(pos, end - pos);
		if (!line.empty() && line.back() == '\r')
			line.pop_back();
		const std::size_t equals = line.find('=');
		if (equals != std::string::npos && equals > 0)
			settings.emplace_back(line.substr(0, equals), line.substr(equals + 1));
		pos = end + 1;
	}
	return settings;
}

} // namespace

std::string readSetting(const fs::path &root, const std::string &key)
{
	for (const auto &setting : readSettings(root))
		if (setting.first == key)
			return setting.second;
	return {};
}

bool writeSetting(const fs::path &root, const std::string &key, const std::string &value)
{
	if (key.empty() || key.find_first_of("=\r\n") != std::string::npos || value.find_first_of("\r\n") != std::string::npos)
		return false;
	std::vector<std::pair<std::string, std::string>> settings = readSettings(root);
	bool found = false;
	for (auto &setting : settings)
	{
		if (setting.first == key)
		{
			setting.second = value;
			found = true;
		}
	}
	if (!found)
		settings.emplace_back(key, value);
	std::string text;
	for (const auto &setting : settings)
		text += setting.first + "=" + setting.second + "\n";
	return replaceFile(root / L"launcher.ini", text);
}

fs::path readSteamOverride(const fs::path &root)
{
	return fs::path(fromUtf8(readSetting(root, "steam")));
}

bool writeSteamOverride(const fs::path &root, const fs::path &zeroHourDir)
{
	return writeSetting(root, "steam", toUtf8(zeroHourDir.wstring()));
}

void pruneVersions(const fs::path &root)
{
	const std::uint64_t current = readCurrentBuild(root);
	std::error_code ec;
	std::vector<std::uint64_t> builds;
	std::vector<fs::path> leftovers;
	for (fs::directory_iterator it(root / L"versions", ec), end; !ec && it != end; it.increment(ec))
	{
		const std::wstring name = it->path().filename().wstring();
		std::uint64_t build = 0;
		if (name.size() > 4 && name.compare(name.size() - 4, 4, L".new") == 0)
			leftovers.push_back(it->path());
		else if (parseBuild(toUtf8(name), build))
			builds.push_back(build);
	}
	// The newest build below the current one stays as the fallback.
	std::uint64_t previous = 0;
	for (std::uint64_t build : builds)
		if (build < current && build > previous)
			previous = build;
	for (std::uint64_t build : builds)
		if (current != 0 && build != current && build != previous)
			fs::remove_all(versionFolder(root, build), ec);
	for (const fs::path &leftover : leftovers)
		fs::remove_all(leftover, ec);
}

} // namespace zhl
