// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: zhrelease, the tool that turns a build folder into a signed release.
//
//   zhrelease keygen <private.key> <public.key>
//       New ECDSA P-256 key pair. Keep private.key off every shared place: whoever has it can
//       publish versions that every launcher accepts. public.key goes into the launcher.
//   zhrelease make <build-dir> <version> <build> <stable|test> <private.key> <release-dir>
//       Hashes every file below build-dir, writes release-dir/manifest.txt and manifest.sig and
//       copies each file to release-dir/objects/<sha256>. release-dir must not exist yet.
//   zhrelease verify <release-dir> <public.key>
//       Checks the signature, then every object against the manifest.
//   zhrelease check <install-dir> <release-dir> <public.key>
//       Checks an installed version (for example the folder the launcher fills) against a release.

#include "../core/Hash.h"
#include "../core/Manifest.h"
#include "../core/Signature.h"

#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <string>
#include <system_error>
#include <vector>

namespace fs = std::filesystem;

namespace
{

int fail(const std::string &message)
{
	std::fprintf(stderr, "zhrelease: %s\n", message.c_str());
	return 1;
}

bool writeFileNew(const fs::path &file, const void *data, std::size_t size)
{
	if (fs::exists(file))
		return false;
	std::ofstream out(file, std::ios::binary);
	out.write(static_cast<const char *>(data), static_cast<std::streamsize>(size));
	out.close();
	return static_cast<bool>(out);
}

bool readKey(const fs::path &file, zhl::KeyBlob &blob)
{
	std::string contents;
	if (!zhl::readSmallFile(file, 4096, contents))
		return false;
	blob.assign(contents.begin(), contents.end());
	return true;
}

// The manifest path of a file below root, or empty if it is not representable.
std::string manifestPathOf(const fs::path &root, const fs::path &file)
{
	const fs::path relative = fs::relative(file, root);
	std::string path;
	for (const fs::path &part : relative)
	{
		const std::wstring wide = part.wstring();
		std::string narrow;
		for (wchar_t c : wide)
		{
			if (c > 0x7f)
				return {};
			narrow.push_back(static_cast<char>(c));
		}
		if (!path.empty())
			path += '/';
		path += narrow;
	}
	return path;
}

int keygen(const fs::path &privateFile, const fs::path &publicFile)
{
	const zhl::KeyPair pair = zhl::generateKeyPair();
	if (!writeFileNew(privateFile, pair.privateBlob.data(), pair.privateBlob.size()))
		return fail("cannot write " + privateFile.string() + " (does it exist already?)");
	if (!writeFileNew(publicFile, pair.publicBlob.data(), pair.publicBlob.size()))
		return fail("cannot write " + publicFile.string() + " (does it exist already?)");
	std::printf("public key sha256 %s\n", zhl::toHex(zhl::sha256(pair.publicBlob.data(), pair.publicBlob.size())).c_str());
	return 0;
}

int make(const fs::path &buildDir, const std::string &version, const std::string &buildText,
	const std::string &channel, const fs::path &privateFile, const fs::path &releaseDir)
{
	zhl::KeyBlob privateBlob;
	if (!readKey(privateFile, privateBlob))
		return fail("cannot read the private key");
	zhl::KeyBlob publicBlob;
	if (!zhl::publicFromPrivate(privateBlob, publicBlob))
		return fail("the private key file is not a P-256 private key");
	if (fs::exists(releaseDir))
		return fail("release folder exists already: " + releaseDir.string());

	zhl::Manifest manifest;
	manifest.version = version;
	manifest.channel = channel;
	char *end = nullptr;
	manifest.build = std::strtoull(buildText.c_str(), &end, 10);
	if (end == buildText.c_str() || *end != '\0')
		return fail("build must be a number");

	std::vector<fs::path> sources;
	for (const fs::directory_entry &entry : fs::recursive_directory_iterator(buildDir))
	{
		if (!entry.is_regular_file())
			continue;
		zhl::ManifestFile file;
		file.path = manifestPathOf(buildDir, entry.path());
		if (!zhl::isValidManifestPath(file.path))
			return fail("file name not allowed in a release: " + entry.path().string());
		if (!zhl::sha256File(entry.path(), file.sha256, file.size))
			return fail("cannot read " + entry.path().string());
		manifest.files.push_back(file);
		sources.push_back(entry.path());
	}

	std::string text, error;
	if (!zhl::writeManifest(manifest, text, error))
		return fail(error);
	std::string signature;
	if (!zhl::signManifest(text, privateBlob, signature))
		return fail("signing failed");
	if (!zhl::verifyManifestSignature(text, signature, publicBlob))
		return fail("the new signature does not verify");

	std::error_code ec;
	fs::create_directories(releaseDir / L"objects", ec);
	if (ec)
		return fail("cannot create " + releaseDir.string());
	for (std::size_t i = 0; i < sources.size(); ++i)
	{
		const fs::path object = releaseDir / L"objects" / zhl::toHex(manifest.files[i].sha256);
		if (fs::exists(object))
			continue; // the same content twice in one version
		if (!fs::copy_file(sources[i], object, ec) || ec)
			return fail("cannot copy " + sources[i].string());
	}
	if (!writeFileNew(releaseDir / L"manifest.txt", text.data(), text.size())
		|| !writeFileNew(releaseDir / L"manifest.sig", signature.data(), signature.size()))
		return fail("cannot write the manifest");

	std::printf("release %s build %llu (%s): %zu files\n", manifest.version.c_str(),
		static_cast<unsigned long long>(manifest.build), manifest.channel.c_str(), manifest.files.size());
	return 0;
}

int report(const std::vector<zhl::FileCheck> &problems, std::size_t total)
{
	for (const zhl::FileCheck &check : problems)
		std::printf("  %s: %s\n", check.path.c_str(), zhl::describe(check.problem));
	std::printf("%zu of %zu files ok\n", total - problems.size(), total);
	return problems.empty() ? 0 : 2;
}

int verify(const fs::path &releaseDir, const fs::path &publicFile)
{
	zhl::KeyBlob publicBlob;
	if (!readKey(publicFile, publicBlob))
		return fail("cannot read the public key");
	zhl::Manifest manifest;
	std::string error;
	if (!zhl::loadSignedManifest(releaseDir, publicBlob, manifest, error))
		return fail(error);
	std::printf("release %s build %llu (%s), signature ok\n", manifest.version.c_str(),
		static_cast<unsigned long long>(manifest.build), manifest.channel.c_str());

	// Objects are named by hash: check them as if they were installed under that name.
	zhl::Manifest objects = manifest;
	for (zhl::ManifestFile &file : objects.files)
		file.path = "objects/" + zhl::toHex(file.sha256);
	std::vector<zhl::FileCheck> problems = zhl::checkInstalledFiles(releaseDir, objects);
	return report(problems, objects.files.size());
}

int check(const fs::path &installDir, const fs::path &releaseDir, const fs::path &publicFile)
{
	zhl::KeyBlob publicBlob;
	if (!readKey(publicFile, publicBlob))
		return fail("cannot read the public key");
	zhl::Manifest manifest;
	std::string error;
	if (!zhl::loadSignedManifest(releaseDir, publicBlob, manifest, error))
		return fail(error);
	return report(zhl::checkInstalledFiles(installDir, manifest), manifest.files.size());
}

} // namespace

int wmain(int argc, wchar_t **argv)
{
	std::vector<std::wstring> args(argv + 1, argv + argc);
	auto narrow = [](const std::wstring &w) {
		std::string s;
		for (wchar_t c : w)
			s.push_back(c < 0x80 ? static_cast<char>(c) : '?');
		return s;
	};
	try
	{
		if (args.size() == 3 && args[0] == L"keygen")
			return keygen(args[1], args[2]);
		if (args.size() == 7 && args[0] == L"make")
			return make(args[1], narrow(args[2]), narrow(args[3]), narrow(args[4]), args[5], args[6]);
		if (args.size() == 3 && args[0] == L"verify")
			return verify(args[1], args[2]);
		if (args.size() == 4 && args[0] == L"check")
			return check(args[1], args[2], args[3]);
	}
	catch (const std::exception &e)
	{
		return fail(e.what());
	}
	std::fprintf(stderr,
		"usage:\n"
		"  zhrelease keygen <private.key> <public.key>\n"
		"  zhrelease make <build-dir> <version> <build> <stable|test> <private.key> <release-dir>\n"
		"  zhrelease verify <release-dir> <public.key>\n"
		"  zhrelease check <install-dir> <release-dir> <public.key>\n");
	return 1;
}
