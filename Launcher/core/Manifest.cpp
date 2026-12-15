// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: the version manifest, its signature and the check of an installed version.

#include "Manifest.h"

#include "WinCommon.h"

#include <algorithm>
#include <set>

namespace zhl
{

namespace
{

constexpr std::string_view kMagicLine = "ZH-LAUNCHER-MANIFEST 1";
constexpr std::uint64_t kMaxBuild = std::uint64_t(1) << 53;
constexpr std::uint64_t kMaxFileSize = std::uint64_t(1) << 40;

bool isPathChar(char c)
{
	return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '.' || c == '_'
		|| c == '-';
}

std::string toLower(std::string_view text)
{
	std::string lower(text);
	for (char &c : lower)
		if (c >= 'A' && c <= 'Z')
			c = static_cast<char>(c - 'A' + 'a');
	return lower;
}

bool isDeviceName(std::string_view part)
{
	// Windows treats these as devices with any extension: "nul.txt" is NUL.
	const std::string stem = toLower(part.substr(0, part.find('.')));
	static const char *const names[] = {"con", "prn", "aux", "nul", "conin$", "conout$"};
	for (const char *name : names)
		if (stem == name)
			return true;
	if (stem.size() == 4 && (stem.compare(0, 3, "com") == 0 || stem.compare(0, 3, "lpt") == 0) && stem[3] >= '0'
		&& stem[3] <= '9')
		return true;
	return false;
}

// Decimal without sign and without leading zeros, at most max.
bool parseDecimal(std::string_view text, std::uint64_t max, std::uint64_t &value)
{
	if (text.empty() || text.size() > 16 || (text.size() > 1 && text[0] == '0'))
		return false;
	std::uint64_t result = 0;
	for (char c : text)
	{
		if (c < '0' || c > '9')
			return false;
		result = result * 10 + static_cast<std::uint64_t>(c - '0');
	}
	if (result > max)
		return false;
	value = result;
	return true;
}

// Splits off the next line. Lines must end in "\n"; a missing final newline is an error.
bool nextLine(std::string_view &rest, std::string_view &line)
{
	const std::size_t end = rest.find('\n');
	if (end == std::string_view::npos)
		return false;
	line = rest.substr(0, end);
	rest.remove_prefix(end + 1);
	return true;
}

bool takeKeyValue(std::string_view line, std::string_view key, std::string_view &value)
{
	if (line.size() <= key.size() + 1 || line.compare(0, key.size(), key) != 0 || line[key.size()] != ' ')
		return false;
	value = line.substr(key.size() + 1);
	return true;
}

// Checks the rules that involve more than one path: order, case-insensitive uniqueness and that no
// file sits where another path needs a directory.
bool checkPathSet(const std::vector<ManifestFile> &files, std::string &error)
{
	std::set<std::string> lowerFiles;
	std::set<std::string> lowerDirs;
	for (std::size_t i = 0; i < files.size(); ++i)
	{
		if (i > 0 && !(files[i - 1].path < files[i].path))
		{
			error = "files are not sorted by path or a path repeats: " + files[i].path;
			return false;
		}
		const std::string lower = toLower(files[i].path);
		if (!lowerFiles.insert(lower).second)
		{
			error = "two paths differ only in case: " + files[i].path;
			return false;
		}
		for (std::size_t slash = lower.find('/'); slash != std::string::npos; slash = lower.find('/', slash + 1))
			lowerDirs.insert(lower.substr(0, slash));
	}
	for (const std::string &dir : lowerDirs)
	{
		if (lowerFiles.count(dir) != 0)
		{
			error = "a file has the same name as a folder: " + dir;
			return false;
		}
	}
	return true;
}

} // namespace

bool isValidManifestPath(std::string_view path)
{
	if (path.empty() || path.size() > 200)
		return false;
	std::size_t start = 0;
	for (;;)
	{
		const std::size_t end = path.find('/', start);
		const std::string_view part = path.substr(start, end == std::string_view::npos ? std::string_view::npos : end - start);
		if (part.empty() || part == "." || part == ".." || part.back() == '.')
			return false;
		for (char c : part)
			if (!isPathChar(c))
				return false;
		if (isDeviceName(part))
			return false;
		if (end == std::string_view::npos)
			return true;
		start = end + 1;
	}
}

bool isValidVersionText(std::string_view version)
{
	if (version.empty() || version.size() > 32)
		return false;
	for (char c : version)
		if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '.' || c == '+'
				|| c == '-'))
			return false;
	return true;
}

bool isValidChannel(std::string_view channel)
{
	return channel == "stable" || channel == "test";
}

bool writeManifest(Manifest manifest, std::string &text, std::string &error)
{
	std::sort(manifest.files.begin(), manifest.files.end(),
		[](const ManifestFile &a, const ManifestFile &b) { return a.path < b.path; });

	if (!isValidVersionText(manifest.version))
	{
		error = "invalid version text: " + manifest.version;
		return false;
	}
	if (manifest.build < 1 || manifest.build > kMaxBuild)
	{
		error = "build number out of range";
		return false;
	}
	if (!isValidChannel(manifest.channel))
	{
		error = "invalid channel: " + manifest.channel;
		return false;
	}
	if (manifest.files.empty() || manifest.files.size() > kMaxManifestFiles)
	{
		error = "a manifest needs 1 to 10000 files";
		return false;
	}
	for (const ManifestFile &file : manifest.files)
	{
		if (!isValidManifestPath(file.path))
		{
			error = "invalid path: " + file.path;
			return false;
		}
		if (file.size > kMaxFileSize)
		{
			error = "file too large: " + file.path;
			return false;
		}
	}
	if (!checkPathSet(manifest.files, error))
		return false;

	text.clear();
	text += kMagicLine;
	text += "\nversion " + manifest.version;
	text += "\nbuild " + std::to_string(manifest.build);
	text += "\nchannel " + manifest.channel + "\n";
	for (const ManifestFile &file : manifest.files)
		text += "file " + toHex(file.sha256) + " " + std::to_string(file.size) + " " + file.path + "\n";

	if (text.size() > kMaxManifestBytes)
	{
		error = "manifest text too large";
		return false;
	}
	return true;
}

bool parseManifest(std::string_view text, Manifest &manifest, std::string &error)
{
	if (text.size() > kMaxManifestBytes)
	{
		error = "manifest too large";
		return false;
	}
	if (text.find('\r') != std::string_view::npos || text.find('\0') != std::string_view::npos)
	{
		error = "manifest contains CR or NUL";
		return false;
	}

	Manifest result;
	std::string_view rest = text;
	std::string_view line, value;

	if (!nextLine(rest, line) || line != kMagicLine)
	{
		error = "not a launcher manifest (first line)";
		return false;
	}
	if (!nextLine(rest, line) || !takeKeyValue(line, "version", value) || !isValidVersionText(value))
	{
		error = "missing or invalid version line";
		return false;
	}
	result.version = std::string(value);
	if (!nextLine(rest, line) || !takeKeyValue(line, "build", value) || !parseDecimal(value, kMaxBuild, result.build)
		|| result.build < 1)
	{
		error = "missing or invalid build line";
		return false;
	}
	if (!nextLine(rest, line) || !takeKeyValue(line, "channel", value) || !isValidChannel(value))
	{
		error = "missing or invalid channel line";
		return false;
	}
	result.channel = std::string(value);

	while (!rest.empty())
	{
		if (!nextLine(rest, line))
		{
			error = "last line does not end with a newline";
			return false;
		}
		if (!takeKeyValue(line, "file", value))
		{
			error = "unexpected line: " + std::string(line.substr(0, 60));
			return false;
		}
		const std::size_t space1 = value.find(' ');
		const std::size_t space2 = space1 == std::string_view::npos ? space1 : value.find(' ', space1 + 1);
		if (space2 == std::string_view::npos)
		{
			error = "file line needs hash, size and path: " + std::string(line.substr(0, 60));
			return false;
		}
		ManifestFile file;
		if (!fromHex(value.substr(0, space1), file.sha256))
		{
			error = "invalid hash: " + std::string(line.substr(0, 80));
			return false;
		}
		if (!parseDecimal(value.substr(space1 + 1, space2 - space1 - 1), kMaxFileSize, file.size))
		{
			error = "invalid size: " + std::string(line.substr(0, 100));
			return false;
		}
		file.path = std::string(value.substr(space2 + 1));
		if (!isValidManifestPath(file.path))
		{
			error = "invalid path: " + file.path.substr(0, 100);
			return false;
		}
		if (result.files.size() >= kMaxManifestFiles)
		{
			error = "too many files";
			return false;
		}
		result.files.push_back(std::move(file));
	}
	if (result.files.empty())
	{
		error = "manifest lists no files";
		return false;
	}
	if (!checkPathSet(result.files, error))
		return false;

	manifest = std::move(result);
	return true;
}

bool signManifest(std::string_view manifestText, const KeyBlob &privateBlob, std::string &signatureText)
{
	Signature signature{};
	if (!signDigest(privateBlob, sha256(manifestText), signature))
		return false;
	signatureText = signatureToHex(signature) + "\n";
	return true;
}

bool verifyManifestSignature(std::string_view manifestText, std::string_view signatureText, const KeyBlob &publicBlob)
{
	// Exactly 128 hex digits and one newline: no other spelling of the same signature is accepted.
	if (signatureText.size() != 129 || signatureText.back() != '\n')
		return false;
	Signature signature{};
	if (!signatureFromHex(signatureText.substr(0, 128), signature))
		return false;
	return verifyDigest(publicBlob, sha256(manifestText), signature);
}

bool readSmallFile(const std::filesystem::path &file, std::size_t maxBytes, std::string &contents)
{
	HANDLE handle = CreateFileW(file.c_str(), GENERIC_READ, FILE_SHARE_READ, nullptr, OPEN_EXISTING,
		FILE_ATTRIBUTE_NORMAL, nullptr);
	if (handle == INVALID_HANDLE_VALUE)
		return false;
	LARGE_INTEGER size{};
	bool ok = GetFileSizeEx(handle, &size) && size.QuadPart >= 0 && static_cast<std::uint64_t>(size.QuadPart) <= maxBytes;
	if (ok)
	{
		contents.assign(static_cast<std::size_t>(size.QuadPart), '\0');
		DWORD read = 0;
		ok = contents.empty()
			|| (ReadFile(handle, contents.data(), static_cast<DWORD>(contents.size()), &read, nullptr)
				&& read == contents.size());
	}
	CloseHandle(handle);
	return ok;
}

bool loadSignedManifest(const std::filesystem::path &releaseDir, const KeyBlob &publicBlob, Manifest &manifest,
	std::string &error)
{
	std::string text, signature;
	if (!readSmallFile(releaseDir / L"manifest.txt", kMaxManifestBytes, text))
	{
		error = "cannot read manifest.txt";
		return false;
	}
	if (!readSmallFile(releaseDir / L"manifest.sig", 256, signature))
	{
		error = "cannot read manifest.sig";
		return false;
	}
	if (!verifyManifestSignature(text, signature, publicBlob))
	{
		error = "the manifest signature is not valid";
		return false;
	}
	return parseManifest(text, manifest, error);
}

std::filesystem::path resolveManifestPath(const std::filesystem::path &root, std::string_view manifestPath)
{
	// Manifest paths are plain ASCII (see isValidManifestPath), so widening each char is exact.
	std::wstring wide(manifestPath.begin(), manifestPath.end());
	std::replace(wide.begin(), wide.end(), L'/', L'\\');
	return root / wide;
}

std::vector<FileCheck> checkInstalledFiles(const std::filesystem::path &root, const Manifest &manifest)
{
	std::vector<FileCheck> problems;
	for (const ManifestFile &file : manifest.files)
	{
		const std::filesystem::path full = resolveManifestPath(root, file.path);
		WIN32_FILE_ATTRIBUTE_DATA attributes{};
		if (!GetFileAttributesExW(full.c_str(), GetFileExInfoStandard, &attributes)
			|| (attributes.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) != 0)
		{
			problems.push_back({file.path, FileProblem::Missing});
			continue;
		}
		const std::uint64_t size = (std::uint64_t(attributes.nFileSizeHigh) << 32) | attributes.nFileSizeLow;
		if (size != file.size)
		{
			problems.push_back({file.path, FileProblem::WrongSize});
			continue;
		}
		Sha256Digest digest{};
		std::uint64_t readSize = 0;
		if (!sha256File(full, digest, readSize))
			problems.push_back({file.path, FileProblem::Unreadable});
		else if (readSize != file.size || digest != file.sha256)
			problems.push_back({file.path, FileProblem::WrongHash});
	}
	return problems;
}

const char *describe(FileProblem problem)
{
	switch (problem)
	{
	case FileProblem::Missing:
		return "missing";
	case FileProblem::WrongSize:
		return "wrong size";
	case FileProblem::WrongHash:
		return "wrong content";
	case FileProblem::Unreadable:
		return "unreadable";
	}
	return "unknown";
}

} // namespace zhl
