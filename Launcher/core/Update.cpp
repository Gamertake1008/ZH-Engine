// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: updates.

#include "Update.h"

#include "Install.h"
#include "Text.h"
#include "WinCommon.h"

#include <map>
#include <system_error>
#include <vector>

namespace zhl
{

namespace fs = std::filesystem;

namespace
{

std::string replaceAll(std::string text, const std::string &what, const std::string &with)
{
	for (std::size_t pos = text.find(what); pos != std::string::npos; pos = text.find(what, pos + with.size()))
		text.replace(pos, what.size(), with);
	return text;
}

bool writeWholeFile(const fs::path &file, const std::string &contents)
{
	HANDLE handle = CreateFileW(file.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
	if (handle == INVALID_HANDLE_VALUE)
		return false;
	DWORD written = 0;
	const bool ok = WriteFile(handle, contents.data(), static_cast<DWORD>(contents.size()), &written, nullptr)
		&& written == contents.size() && FlushFileBuffers(handle);
	CloseHandle(handle);
	return ok;
}

bool hasContent(const fs::path &file, const ManifestFile &expected)
{
	Sha256Digest digest{};
	std::uint64_t size = 0;
	return sha256File(file, digest, size) && size == expected.size && digest == expected.sha256;
}

bool cancelled(const std::atomic<bool> *cancel)
{
	return cancel != nullptr && cancel->load();
}

} // namespace

std::string channelUrlFor(const UpdateSource &source)
{
	return replaceAll(source.channelUrl, "{channel}", source.channel);
}

std::string releaseUrlFor(const UpdateSource &source, std::uint64_t build)
{
	return replaceAll(source.releaseUrl, "{build}", std::to_string(build));
}

bool parseChannelFile(const std::string &text, std::uint64_t &build)
{
	if (text.size() < 2 || text.size() > 17 || text.back() != '\n' || text[0] == '0')
		return false;
	std::uint64_t value = 0;
	for (std::size_t i = 0; i + 1 < text.size(); ++i)
	{
		if (text[i] < '0' || text[i] > '9')
			return false;
		value = value * 10 + static_cast<std::uint64_t>(text[i] - '0');
	}
	build = value;
	return value > 0;
}

UpdateResult updateToLatest(Fetcher &fetcher, const fs::path &root, const KeyBlob &publicKey,
	const UpdateSource &source, const UpdateProgressFn &progress, const std::atomic<bool> *cancel,
	std::uint64_t &installedBuild, std::string &error)
{
	installedBuild = 0;
	if (!source.configured())
		return UpdateResult::NoSource;

	// 1. Which build is newest in our channel?
	std::string channelText;
	if (!fetcher.fetchText(channelUrlFor(source), 64, channelText, error))
		return cancelled(cancel) ? UpdateResult::Cancelled : UpdateResult::Failed;
	std::uint64_t latest = 0;
	if (!parseChannelFile(channelText, latest))
	{
		error = "the channel file is not a build number";
		return UpdateResult::Failed;
	}

	// 2. Compare with what is installed. Never go back; repair the same build if it is damaged.
	const std::uint64_t current = readCurrentBuild(root);
	InstalledVersion installed;
	std::string installedError;
	const bool haveCurrent = current != 0 && loadCurrentVersion(root, publicKey, installed, installedError);
	const bool currentIntact = haveCurrent && checkInstalledFiles(installed.folder, installed.manifest).empty();
	if (latest < current || (latest == current && currentIntact))
		return UpdateResult::UpToDate;

	// 3. The release's manifest: signature, build and channel.
	const std::string releaseUrl = releaseUrlFor(source, latest);
	std::string manifestText, signatureText;
	if (!fetcher.fetchText(releaseUrl + "manifest.txt", kMaxManifestBytes, manifestText, error)
		|| !fetcher.fetchText(releaseUrl + "manifest.sig", 256, signatureText, error))
		return cancelled(cancel) ? UpdateResult::Cancelled : UpdateResult::Failed;
	if (!verifyManifestSignature(manifestText, signatureText, publicKey))
	{
		error = "the manifest signature of build " + std::to_string(latest) + " is not valid";
		return UpdateResult::Failed;
	}
	Manifest manifest;
	if (!parseManifest(manifestText, manifest, error))
		return UpdateResult::Failed;
	if (manifest.build != latest || manifest.channel != source.channel)
	{
		error = "the release does not match the channel file (build or channel)";
		return UpdateResult::Failed;
	}

	// 4. Collect the files in the download folder, named by hash.
	const fs::path staging = root / L"download" / std::to_wstring(latest);
	const fs::path objects = staging / L"objects";
	std::error_code ec;
	fs::create_directories(objects, ec);
	if (ec)
	{
		error = "cannot create " + toUtf8(objects.wstring());
		return UpdateResult::Failed;
	}

	// Files of the current version, by hash, to copy instead of downloading.
	std::map<Sha256Digest, fs::path> local;
	if (haveCurrent)
		for (const ManifestFile &file : installed.manifest.files)
			local.emplace(file.sha256, resolveManifestPath(installed.folder, file.path));

	std::map<Sha256Digest, const ManifestFile *> needed;
	for (const ManifestFile &file : manifest.files)
		needed.emplace(file.sha256, &file);

	UpdateProgress state;
	state.build = latest;
	std::vector<const ManifestFile *> toFetch;
	for (const auto &entry : needed)
	{
		const ManifestFile &file = *entry.second;
		const fs::path object = objects / fromUtf8(toHex(file.sha256));
		if (hasContent(object, file))
			continue; // complete from an earlier, interrupted attempt
		const auto own = local.find(file.sha256);
		if (own != local.end() && hasContent(own->second, file))
		{
			const fs::path part = fs::path(object).concat(L".part");
			if (fs::copy_file(own->second, part, fs::copy_options::overwrite_existing, ec) && !ec && hasContent(part, file)
				&& MoveFileExW(part.c_str(), object.c_str(), MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH))
				continue;
			fs::remove(part, ec);
		}
		toFetch.push_back(&file);
		state.bytesToFetch += file.size;
	}
	state.filesToFetch = toFetch.size();
	if (progress)
		progress(state);

	// 5. Download what is left, each file checked before it gets its final name.
	for (const ManifestFile *file : toFetch)
	{
		if (cancelled(cancel))
			return UpdateResult::Cancelled;
		const std::string hash = toHex(file->sha256);
		const fs::path object = objects / fromUtf8(hash);
		const fs::path part = fs::path(object).concat(L".part");
		const std::uint64_t before = state.bytesFetched;
		const bool fetched = fetcher.fetchFile(releaseUrl + hash, part, file->size,
			[&](std::uint64_t received) {
				state.bytesFetched = before + received;
				if (progress)
					progress(state);
			},
			error);
		if (!fetched)
		{
			fs::remove(part, ec);
			return cancelled(cancel) ? UpdateResult::Cancelled : UpdateResult::Failed;
		}
		if (!hasContent(part, *file))
		{
			fs::remove(part, ec);
			error = "downloaded file " + file->path + " does not match the manifest";
			return UpdateResult::Failed;
		}
		if (!MoveFileExW(part.c_str(), object.c_str(), MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH))
		{
			error = "cannot store " + file->path;
			return UpdateResult::Failed;
		}
		state.bytesFetched = before + file->size;
		++state.filesFetched;
		if (progress)
			progress(state);
	}

	// 6. The manifest as downloaded, then the switch.
	if (!writeWholeFile(staging / L"manifest.txt", manifestText) || !writeWholeFile(staging / L"manifest.sig", signatureText))
	{
		error = "cannot write the manifest";
		return UpdateResult::Failed;
	}
	if (!installRelease(staging, root, publicKey, error))
		return UpdateResult::Failed;
	installedBuild = latest;

	// 7. Tidy up: the download folder and versions older than the fallback.
	fs::remove_all(root / L"download", ec);
	pruneVersions(root);
	return UpdateResult::Installed;
}

bool replaceRunningLauncher(const fs::path &runningExe, const fs::path &newExe, std::string &error)
{
	const fs::path old = runningExe.parent_path() / L"ZHLauncher.old.exe";
	DeleteFileW(old.c_str());
	if (!MoveFileExW(runningExe.c_str(), old.c_str(), MOVEFILE_REPLACE_EXISTING))
	{
		error = "cannot move the running launcher aside (" + std::to_string(GetLastError()) + ")";
		return false;
	}
	if (!CopyFileW(newExe.c_str(), runningExe.c_str(), FALSE))
	{
		error = "cannot copy the new launcher (" + std::to_string(GetLastError()) + ")";
		MoveFileExW(old.c_str(), runningExe.c_str(), MOVEFILE_REPLACE_EXISTING);
		return false;
	}
	return true;
}

void removeOldLauncher(const fs::path &runningExe)
{
	const fs::path old = runningExe.parent_path() / L"ZHLauncher.old.exe";
	DeleteFileW(old.c_str());
}

} // namespace zhl
