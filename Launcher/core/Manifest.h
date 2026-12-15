// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: the version manifest, its signature and the check of an installed version.
//
// A release is a folder with three parts:
//   manifest.txt   the text below, byte for byte what was signed
//   manifest.sig   128 lowercase hex digits: ECDSA P-256 over SHA-256 of manifest.txt, then "\n"
//   objects/<sha256>  every file of the version, named by its hash (flat, so it fits release assets)
//
// manifest.txt, lines end with "\n" only, nothing else is allowed:
//   ZH-LAUNCHER-MANIFEST 1
//   version <text of [0-9A-Za-z.+-], 1..32 chars>
//   build <decimal 1..2^53>          grows with every release; the launcher never goes back
//   channel <stable|test>
//   file <sha256 hex> <size decimal> <relative path>   one per file, sorted by path, at least one
//
// Paths use "/" and only the characters [0-9A-Za-z._-]. No empty, "." or ".." part, no part that
// ends in "." or a space, no Windows device names, and no two paths that differ only in case.

#pragma once

#include "Hash.h"
#include "Signature.h"

#include <cstdint>
#include <filesystem>
#include <string>
#include <string_view>
#include <vector>

namespace zhl
{

struct ManifestFile
{
	std::string path; // relative, "/" separated
	std::uint64_t size = 0;
	Sha256Digest sha256{};
};

struct Manifest
{
	std::string version;
	std::uint64_t build = 0;
	std::string channel;
	std::vector<ManifestFile> files;
};

constexpr std::size_t kMaxManifestBytes = 1u << 20;
constexpr std::size_t kMaxManifestFiles = 10000;

// The checks the parser applies to every path, usable on their own.
bool isValidManifestPath(std::string_view path);
bool isValidVersionText(std::string_view version);
bool isValidChannel(std::string_view channel);

// Writes the canonical text. Sorts the files by path first. Fails (returns false, error set) on
// anything the parser would reject, so that what is written can always be read back.
bool writeManifest(Manifest manifest, std::string &text, std::string &error);

// Strict parser. Returns false with a reason in error on the first problem.
bool parseManifest(std::string_view text, Manifest &manifest, std::string &error);

// Signature file contents for a manifest text, and the check against a public key.
bool signManifest(std::string_view manifestText, const KeyBlob &privateBlob, std::string &signatureText);
bool verifyManifestSignature(std::string_view manifestText, std::string_view signatureText, const KeyBlob &publicBlob);

// Reads manifest.txt and manifest.sig from a release folder, checks the signature and parses.
// The order matters: nothing of the text is interpreted before the signature has been checked.
bool loadSignedManifest(const std::filesystem::path &releaseDir, const KeyBlob &publicBlob, Manifest &manifest,
	std::string &error);

enum class FileProblem
{
	Missing,
	WrongSize,
	WrongHash,
	Unreadable,
};

struct FileCheck
{
	std::string path;
	FileProblem problem;
};

// Checks every manifest file below root (size first, then the hash). Files that are not in the
// manifest are ignored: the game folder also holds Options, logs and the like.
std::vector<FileCheck> checkInstalledFiles(const std::filesystem::path &root, const Manifest &manifest);

const char *describe(FileProblem problem);

// Reads a whole file, at most maxBytes. Returns false if it is missing, unreadable or too large.
bool readSmallFile(const std::filesystem::path &file, std::size_t maxBytes, std::string &contents);

// The filesystem path of a manifest path below root.
std::filesystem::path resolveManifestPath(const std::filesystem::path &root, std::string_view manifestPath);

} // namespace zhl
