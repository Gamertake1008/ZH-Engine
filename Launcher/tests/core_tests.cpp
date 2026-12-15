// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: tests for hashing, signatures, the manifest and the installed-file check.
// The point of most of them: every kind of tampering must be rejected.

#include "../core/Hash.h"
#include "../core/Game.h"
#include "../core/Install.h"
#include "../core/Lan.h"
#include "../core/Steam.h"
#include "../core/Update.h"
#include "../core/Manifest.h"
#include "../core/Signature.h"

#include "../core/WinCommon.h"

#include <cstdio>
#include <filesystem>
#include <atomic>
#include <fstream>
#include <string>
#include <utility>
#include <vector>

namespace fs = std::filesystem;

namespace
{

int g_failures = 0;
int g_checks = 0;

void expect(bool condition, const char *what, int line)
{
	++g_checks;
	if (!condition)
	{
		++g_failures;
		std::printf("FAILED line %d: %s\n", line, what);
	}
}

#define EXPECT(x) expect((x), #x, __LINE__)

void writeFile(const fs::path &file, const std::string &contents)
{
	fs::create_directories(file.parent_path());
	std::ofstream out(file, std::ios::binary | std::ios::trunc);
	out << contents;
}

zhl::ManifestFile entry(const std::string &path, const std::string &contents)
{
	zhl::ManifestFile file;
	file.path = path;
	file.size = contents.size();
	file.sha256 = zhl::sha256(contents);
	return file;
}

zhl::Manifest sampleManifest()
{
	zhl::Manifest manifest;
	manifest.version = "0.1.0";
	manifest.build = 7;
	manifest.channel = "test";
	manifest.files = {entry("generalszh.exe", "exe bytes"), entry("OpenAL32.dll", "dll bytes"),
		entry("shaders/terrain.cso", "")};
	return manifest;
}

void testHash()
{
	// FIPS 180-2 test vector.
	EXPECT(zhl::toHex(zhl::sha256("abc")) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
	EXPECT(zhl::toHex(zhl::sha256("")) == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
	zhl::Sha256Digest digest{};
	EXPECT(zhl::fromHex("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", digest));
	EXPECT(digest == zhl::sha256("abc"));
	EXPECT(!zhl::fromHex("BA7816BF8F01CFEA414140DE5DAE2223B00361A396177A9CB410FF61F20015AD", digest));
	EXPECT(!zhl::fromHex("ba7816bf", digest));
	EXPECT(!zhl::fromHex("ga7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", digest));
}

void testSignature()
{
	const zhl::KeyPair pair = zhl::generateKeyPair();
	const zhl::KeyPair other = zhl::generateKeyPair();
	EXPECT(pair.publicBlob.size() == 72);
	EXPECT(pair.privateBlob.size() == 104);

	zhl::KeyBlob derived;
	EXPECT(zhl::publicFromPrivate(pair.privateBlob, derived));
	EXPECT(derived == pair.publicBlob);
	EXPECT(!zhl::publicFromPrivate(pair.publicBlob, derived));

	const zhl::Sha256Digest digest = zhl::sha256("release");
	zhl::Signature signature{};
	EXPECT(zhl::signDigest(pair.privateBlob, digest, signature));
	EXPECT(zhl::verifyDigest(pair.publicBlob, digest, signature));
	EXPECT(!zhl::verifyDigest(other.publicBlob, digest, signature));
	EXPECT(!zhl::verifyDigest(pair.publicBlob, zhl::sha256("releasE"), signature));
	EXPECT(!zhl::signDigest(pair.publicBlob, digest, signature)); // a public key cannot sign

	zhl::Signature flipped = signature;
	flipped[10] ^= 1;
	EXPECT(!zhl::verifyDigest(pair.publicBlob, digest, flipped));
	zhl::Signature zero{};
	EXPECT(!zhl::verifyDigest(pair.publicBlob, digest, zero));

	zhl::KeyBlob broken = pair.publicBlob;
	broken[40] ^= 1; // a point that is not on the curve
	EXPECT(!zhl::verifyDigest(broken, digest, signature));
	EXPECT(!zhl::verifyDigest(zhl::KeyBlob(), digest, signature));

	zhl::Signature parsed{};
	EXPECT(zhl::signatureFromHex(zhl::signatureToHex(signature), parsed));
	EXPECT(parsed == signature);
}

void testPaths()
{
	EXPECT(zhl::isValidManifestPath("generalszh.exe"));
	EXPECT(zhl::isValidManifestPath("Data/INI/x-y_z.ini"));
	EXPECT(!zhl::isValidManifestPath(""));
	EXPECT(!zhl::isValidManifestPath("../evil.exe"));
	EXPECT(!zhl::isValidManifestPath("a/../evil.exe"));
	EXPECT(!zhl::isValidManifestPath("./a"));
	EXPECT(!zhl::isValidManifestPath("/a"));
	EXPECT(!zhl::isValidManifestPath("a/"));
	EXPECT(!zhl::isValidManifestPath("a//b"));
	EXPECT(!zhl::isValidManifestPath("C:/Windows/evil.dll"));
	EXPECT(!zhl::isValidManifestPath("a\\b"));
	EXPECT(!zhl::isValidManifestPath("a b"));
	EXPECT(!zhl::isValidManifestPath("trailingdot."));
	EXPECT(!zhl::isValidManifestPath("nul"));
	EXPECT(!zhl::isValidManifestPath("dir/CON.txt"));
	EXPECT(!zhl::isValidManifestPath("com1.dll"));
	EXPECT(zhl::isValidManifestPath("com10.dll"));
	EXPECT(zhl::isValidManifestPath("console.dll"));
	EXPECT(!zhl::isValidManifestPath("file:stream"));
}

void testManifestText()
{
	std::string text, error;
	EXPECT(zhl::writeManifest(sampleManifest(), text, error));

	zhl::Manifest parsed;
	EXPECT(zhl::parseManifest(text, parsed, error));
	EXPECT(parsed.version == "0.1.0" && parsed.build == 7 && parsed.channel == "test");
	EXPECT(parsed.files.size() == 3);
	EXPECT(parsed.files[0].path == "OpenAL32.dll"); // sorted by byte value: upper case first
	std::string again;
	EXPECT(zhl::writeManifest(parsed, again, error) && again == text);

	auto rejects = [](const std::string &bad) {
		zhl::Manifest m;
		std::string e;
		return !zhl::parseManifest(bad, m, e) && !e.empty();
	};
	const std::string header = "ZH-LAUNCHER-MANIFEST 1\nversion 1.0\nbuild 3\nchannel stable\n";
	const std::string hashA = zhl::toHex(zhl::sha256("a"));
	EXPECT(!rejects(header + "file " + hashA + " 1 a.exe\n"));
	EXPECT(rejects(header));                                                  // no files
	EXPECT(rejects(header + "file " + hashA + " 1 a.exe"));                    // no final newline
	EXPECT(rejects(header + "file " + hashA + " 1 a.exe\r\n"));                // CR
	EXPECT(rejects(header + "file " + hashA + " 01 a.exe\n"));                 // leading zero
	EXPECT(rejects(header + "file " + hashA + " -1 a.exe\n"));
	EXPECT(rejects(header + "file " + hashA + " 1 ../a.exe\n"));
	EXPECT(rejects(header + "file " + hashA + " 1 a.exe\nfile " + hashA + " 1 a.exe\n"));  // twice
	EXPECT(rejects(header + "file " + hashA + " 1 b.exe\nfile " + hashA + " 1 a.exe\n"));  // order
	EXPECT(rejects(header + "file " + hashA + " 1 A.exe\nfile " + hashA + " 1 a.exe\n"));  // case
	EXPECT(rejects(header + "file " + hashA + " 1 a\nfile " + hashA + " 1 a/b\n"));       // file vs folder
	EXPECT(rejects(header + "file " + hashA + " 1 a.exe\nextra line\n"));
	EXPECT(rejects(header + "file " + hashA + "  1 a.exe\n"));
	EXPECT(rejects("ZH-LAUNCHER-MANIFEST 2\nversion 1.0\nbuild 3\nchannel stable\nfile " + hashA + " 1 a.exe\n"));
	EXPECT(rejects("ZH-LAUNCHER-MANIFEST 1\nversion 1.0\nbuild 0\nchannel stable\nfile " + hashA + " 1 a.exe\n"));
	EXPECT(rejects("ZH-LAUNCHER-MANIFEST 1\nversion 1.0\nbuild 3\nchannel beta\nfile " + hashA + " 1 a.exe\n"));
	EXPECT(rejects("ZH-LAUNCHER-MANIFEST 1\nbuild 3\nversion 1.0\nchannel stable\nfile " + hashA + " 1 a.exe\n"));
	EXPECT(rejects(std::string("ZH-LAUNCHER-MANIFEST 1\nversion 1.0\0\nbuild 3\n", 44)));

	zhl::Manifest bad = sampleManifest();
	bad.files.push_back(entry("Generalszh.exe", "x"));
	EXPECT(!zhl::writeManifest(bad, text, error)); // case twin
}

void testSignedRelease(const fs::path &temp)
{
	const zhl::KeyPair pair = zhl::generateKeyPair();
	const zhl::KeyPair other = zhl::generateKeyPair();

	std::string text, error, signature;
	EXPECT(zhl::writeManifest(sampleManifest(), text, error));
	EXPECT(zhl::signManifest(text, pair.privateBlob, signature));
	EXPECT(zhl::verifyManifestSignature(text, signature, pair.publicBlob));
	EXPECT(!zhl::verifyManifestSignature(text, signature, other.publicBlob));

	// One changed byte anywhere in the manifest breaks the signature.
	for (std::size_t i = 0; i < text.size(); i += 7)
	{
		std::string changed = text;
		changed[i] ^= 0x20;
		if (!zhl::verifyManifestSignature(changed, signature, pair.publicBlob))
			continue;
		EXPECT(!"changed manifest byte accepted");
	}
	EXPECT(!zhl::verifyManifestSignature(text + "\n", signature, pair.publicBlob));
	EXPECT(!zhl::verifyManifestSignature(text, signature.substr(0, 128), pair.publicBlob)); // no newline
	EXPECT(!zhl::verifyManifestSignature(text, signature + "\n", pair.publicBlob));
	std::string upper = signature;
	for (char &c : upper)
		if (c >= 'a' && c <= 'f')
			c = static_cast<char>(c - 'a' + 'A');
	EXPECT(!zhl::verifyManifestSignature(text, upper, pair.publicBlob));

	// The same through files.
	const fs::path release = temp / "release";
	writeFile(release / "manifest.txt", text);
	writeFile(release / "manifest.sig", signature);
	zhl::Manifest loaded;
	EXPECT(zhl::loadSignedManifest(release, pair.publicBlob, loaded, error));
	EXPECT(!zhl::loadSignedManifest(release, other.publicBlob, loaded, error));
	writeFile(release / "manifest.txt", text + "file " + zhl::toHex(zhl::sha256("x")) + " 1 zz.dll\n");
	EXPECT(!zhl::loadSignedManifest(release, pair.publicBlob, loaded, error));
	fs::remove(release / "manifest.sig");
	EXPECT(!zhl::loadSignedManifest(release, pair.publicBlob, loaded, error));
}

void testInstalledFiles(const fs::path &temp)
{
	const fs::path root = temp / "install";
	writeFile(root / "generalszh.exe", "exe bytes");
	writeFile(root / "OpenAL32.dll", "dll bytes");
	writeFile(root / "shaders" / "terrain.cso", "");
	writeFile(root / "Options.ini", "not in the manifest");

	const zhl::Manifest manifest = sampleManifest();
	EXPECT(zhl::checkInstalledFiles(root, manifest).empty());

	// Same size, other content.
	writeFile(root / "generalszh.exe", "exe bytez");
	auto problems = zhl::checkInstalledFiles(root, manifest);
	EXPECT(problems.size() == 1 && problems[0].path == "generalszh.exe" && problems[0].problem == zhl::FileProblem::WrongHash);

	// Two files swapped.
	writeFile(root / "generalszh.exe", "dll bytes");
	writeFile(root / "OpenAL32.dll", "exe bytes");
	EXPECT(zhl::checkInstalledFiles(root, manifest).size() == 2);

	writeFile(root / "generalszh.exe", "exe bytes!");
	writeFile(root / "OpenAL32.dll", "dll bytes");
	problems = zhl::checkInstalledFiles(root, manifest);
	EXPECT(problems.size() == 1 && problems[0].problem == zhl::FileProblem::WrongSize);

	fs::remove(root / "generalszh.exe");
	fs::create_directory(root / "generalszh.exe"); // a folder where a file belongs
	problems = zhl::checkInstalledFiles(root, manifest);
	EXPECT(problems.size() == 1 && problems[0].problem == zhl::FileProblem::Missing);
}

void testSteamFiles()
{
	const std::string vdf = "\"libraryfolders\"\n{\n\t\"0\"\n\t{\n\t\t\"path\"\t\t\"C:\\\\Program Files (x86)\\\\Steam\"\n"
		"\t\t\"apps\"\n\t\t{\n\t\t}\n\t}\n\t\"1\"\n\t{\n\t\t\"path\"\t\t\"D:\\\\SteamLibrary\"\n\t}\n}\n";
	const std::vector<std::wstring> folders = zhl::parseLibraryFolders(vdf);
	EXPECT(folders.size() == 2);
	EXPECT(folders.size() == 2 && folders[0] == L"C:\\Program Files (x86)\\Steam" && folders[1] == L"D:\\SteamLibrary");
	const std::string acf = "\"AppState\"\n{\n\t\"appid\"\t\t\"2732960\"\n\t\"installdir\"\t\t\"Command & Conquer Generals - Zero Hour\"\n}\n";
	EXPECT(zhl::parseInstallDir(acf) == L"Command & Conquer Generals - Zero Hour");
	EXPECT(zhl::parseInstallDir("\"AppState\"\n{\n}\n").empty());
}

void testCommandLine()
{
	EXPECT(zhl::gameCommandLine(L"C:\\a b\\generalszh.exe", L"D:\\Steam Lib\\Zero Hour")
		== L"\"C:\\a b\\generalszh.exe\" -setCwd \"D:\\Steam Lib\\Zero Hour\"");
	// A trailing backslash must not escape the closing quote.
	EXPECT(zhl::gameCommandLine(L"x.exe", L"D:\\Z\\") == L"\"x.exe\" -setCwd \"D:\\Z\\\\\"");
	EXPECT(zhl::gameCommandLine(L"x.exe", L"D:\\Z", 0x1A565B51u) == L"\"x.exe\" -setCwd \"D:\\Z\" -joinLAN 26.86.91.81");
	EXPECT(zhl::gameCommandLine(L"x.exe", L"D:\\Z", 0, 144) == L"\"x.exe\" -setCwd \"D:\\Z\" -fps 144");
	EXPECT(zhl::gameCommandLine(L"x.exe", L"D:\\Z", 0, zhl::kFrameRateUnlimited) == L"\"x.exe\" -setCwd \"D:\\Z\" -noFPSLimit");
	EXPECT(zhl::gameCommandLine(L"x.exe", L"D:\\Z", 0x1A565B51u, 60) == L"\"x.exe\" -setCwd \"D:\\Z\" -fps 60 -joinLAN 26.86.91.81");
	EXPECT(zhl::gameCommandLine(L"x.exe", L"D:\\Z", 0, 144, false) == L"\"x.exe\" -setCwd \"D:\\Z\" -fps 144 -noVSync");
	EXPECT(zhl::gameCommandLine(L"x.exe", L"D:\\Z", 0, 144, true) == L"\"x.exe\" -setCwd \"D:\\Z\" -fps 144");
	EXPECT(zhl::frameRateFromSetting("") == zhl::kFrameRateMonitor);
	EXPECT(zhl::frameRateFromSetting("monitor") == zhl::kFrameRateMonitor);
	EXPECT(zhl::frameRateFromSetting("144") == 144);
	EXPECT(zhl::frameRateFromSetting("unlimited") == zhl::kFrameRateUnlimited);
	EXPECT(zhl::frameRateFromSetting("145") == zhl::kFrameRateMonitor);
	EXPECT(zhl::frameRateFromSetting("0") == zhl::kFrameRateMonitor);
	for (int choice : zhl::kFrameRateChoices)
		EXPECT(zhl::frameRateFromSetting(zhl::frameRateToSetting(choice)) == choice);
	EXPECT(zhl::resolveFrameRate(zhl::kFrameRateMonitor, 144) == 144);
	EXPECT(zhl::resolveFrameRate(zhl::kFrameRateMonitor, 0) == 60);
	EXPECT(zhl::resolveFrameRate(zhl::kFrameRateMonitor, 1) == 60);
	EXPECT(zhl::resolveFrameRate(240, 60) == 240);
	EXPECT(zhl::resolveFrameRate(zhl::kFrameRateUnlimited, 60) == zhl::kFrameRateUnlimited);
}

void testLan()
{
	const std::string options = "US=1;M=00maps/tournament desert;MC=1A2B3C;MS=123;SD=42;C=100;SR=0;SC=10000;O=N;"
		"S=HLeon,C0A8B232,8088,TT,-1,-1,-1,-1,1:CE,-1,-1,-1,-1:O:O:X:X:X:X:;";
	const std::vector<std::uint8_t> message = zhl::makeGameAnnouncement(L"Leon", L"Leon", options, false);
	const std::vector<std::uint8_t> packet = zhl::encodeLanPacket(message);
	EXPECT(packet.size() == 477);

	std::vector<std::uint8_t> decoded;
	EXPECT(zhl::decodeLanPacket(packet.data(), packet.size(), decoded) && decoded == message);
	zhl::LanGame game;
	EXPECT(zhl::parseGameAnnouncement(decoded, 0xC0A8B232u, game));
	EXPECT(game.name == L"Leon" && game.hostPlayer == L"Leon" && game.map == "tournament desert");
	EXPECT(game.players.size() == 1 && game.players[0] == "Leon" && game.computers == 1 && game.openSlots == 2);
	EXPECT(!game.inProgress && game.hostAddress == 0xC0A8B232u && zhl::formatIPv4(game.hostAddress) == "192.168.178.50");

	// Every changed byte and every cut must be noticed.
	for (std::size_t i = 0; i < packet.size(); i += 7)
	{
		std::vector<std::uint8_t> bad = packet;
		bad[i] ^= 0x10;
		EXPECT(!zhl::decodeLanPacket(bad.data(), bad.size(), decoded) || decoded != message);
	}
	EXPECT(!zhl::decodeLanPacket(packet.data(), 6, decoded));
	EXPECT(!zhl::decodeLanPacket(nullptr, 0, decoded));

	// Other messages and broken options are no game.
	std::vector<std::uint8_t> other = message;
	other[0] = 2;
	EXPECT(!zhl::parseGameAnnouncement(other, 1, game));
	EXPECT(!zhl::parseGameAnnouncement(std::vector<std::uint8_t>(100, 0), 1, game));
	EXPECT(!zhl::parseGameAnnouncement(zhl::makeGameAnnouncement(L"x", L"x", "M=00maps/a;", false), 1, game));
	EXPECT(!zhl::parseGameAnnouncement(zhl::makeGameAnnouncement(L"x", L"x", "S=HA,1:O:;", false), 1, game));
	EXPECT(!zhl::parseGameAnnouncement(zhl::makeGameAnnouncement(L"", L"x", options, false), 1, game));
	std::vector<std::uint8_t> unterminated = message;
	std::fill(unterminated.begin() + 69, unterminated.begin() + 470, static_cast<std::uint8_t>('A'));
	EXPECT(!zhl::parseGameAnnouncement(unterminated, 1, game));

	std::uint32_t address = 0;
	EXPECT(zhl::parseIPv4(" 26.86.91.81 ", address) && address == 0x1A565B51u);
	EXPECT(zhl::parseIPv4("127.0.0.1", address) && address == 0x7F000001u);
	for (const char *bad : {"", "1.2.3", "1.2.3.4.5", "256.1.1.1", "1.2.3.4x", "1..3.4", "a.b.c.d", "1.2.3.0004", "0.0.0.0",
			 "255.255.255.255", "-1.2.3.4", "1.2.3.4 5"})
		EXPECT(!zhl::parseIPv4(bad, address));
	EXPECT(zhl::mapDisplayName("tournament desert") == "Tournament Desert");
	EXPECT(zhl::mapDisplayName("bombardment beach (2)") == "Bombardment Beach (2)");

	// A started game.
	EXPECT(zhl::parseGameAnnouncement(zhl::makeGameAnnouncement(L"G", L"H", options, true), 5, game) && game.inProgress);
}

// Makes a release folder like zhrelease does.
void makeRelease(const fs::path &dir, const zhl::KeyBlob &privateKey, std::uint64_t build,
	const std::vector<std::pair<std::string, std::string>> &files)
{
	zhl::Manifest manifest;
	manifest.version = "0." + std::to_string(build);
	manifest.build = build;
	manifest.channel = "test";
	for (const auto &file : files)
	{
		manifest.files.push_back(entry(file.first, file.second));
		writeFile(dir / "objects" / zhl::toHex(zhl::sha256(file.second)), file.second);
	}
	std::string text, error, signature;
	EXPECT(zhl::writeManifest(manifest, text, error));
	EXPECT(zhl::signManifest(text, privateKey, signature));
	writeFile(dir / "manifest.txt", text);
	writeFile(dir / "manifest.sig", signature);
}

void testInstall(const fs::path &temp)
{
	const zhl::KeyPair pair = zhl::generateKeyPair();
	const zhl::KeyPair other = zhl::generateKeyPair();
	const fs::path root = temp / "launcher";
	fs::create_directories(root);
	std::string error;

	makeRelease(temp / "r2", pair.privateBlob, 2, {{"generalszh.exe", "exe 2"}, {"sub/a.dll", "dll 2"}});
	makeRelease(temp / "r1", pair.privateBlob, 1, {{"generalszh.exe", "exe 1"}});
	makeRelease(temp / "r3", pair.privateBlob, 3, {{"generalszh.exe", "exe 3"}});
	makeRelease(temp / "rx", other.privateBlob, 9, {{"generalszh.exe", "evil"}});

	zhl::InstalledVersion version;
	EXPECT(!zhl::loadCurrentVersion(root, pair.publicBlob, version, error));

	EXPECT(zhl::installRelease(temp / "r2", root, pair.publicBlob, error));
	EXPECT(zhl::readCurrentBuild(root) == 2);
	EXPECT(zhl::loadCurrentVersion(root, pair.publicBlob, version, error));
	EXPECT(zhl::checkInstalledFiles(version.folder, version.manifest).empty());
	EXPECT(fs::exists(root / "versions" / "2" / "sub" / "a.dll"));

	// Older build, foreign key: refused, current version unchanged.
	EXPECT(!zhl::installRelease(temp / "r1", root, pair.publicBlob, error));
	EXPECT(!zhl::installRelease(temp / "rx", root, pair.publicBlob, error));
	EXPECT(zhl::readCurrentBuild(root) == 2);

	// A changed object in the release: refused, nothing switched, no half version left as final.
	writeFile(temp / "r3" / "objects" / zhl::toHex(zhl::sha256("exe 3")), "exe X");
	EXPECT(!zhl::installRelease(temp / "r3", root, pair.publicBlob, error));
	EXPECT(zhl::readCurrentBuild(root) == 2);
	EXPECT(!fs::exists(root / "versions" / "3"));
	writeFile(temp / "r3" / "objects" / zhl::toHex(zhl::sha256("exe 3")), "exe 3");
	EXPECT(zhl::installRelease(temp / "r3", root, pair.publicBlob, error));
	EXPECT(zhl::readCurrentBuild(root) == 3);
	EXPECT(!fs::exists(root / "versions" / "3.new"));

	// The same build again repairs a damaged version folder.
	writeFile(root / "versions" / "3" / "generalszh.exe", "broken");
	EXPECT(zhl::loadCurrentVersion(root, pair.publicBlob, version, error));
	EXPECT(zhl::checkInstalledFiles(version.folder, version.manifest).size() == 1);
	EXPECT(zhl::installRelease(temp / "r3", root, pair.publicBlob, error));
	EXPECT(zhl::loadCurrentVersion(root, pair.publicBlob, version, error));
	EXPECT(zhl::checkInstalledFiles(version.folder, version.manifest).empty());

	// A changed manifest inside the installed version is caught by its signature.
	writeFile(root / "versions" / "3" / "manifest.txt", "ZH-LAUNCHER-MANIFEST 1\n");
	EXPECT(!zhl::loadCurrentVersion(root, pair.publicBlob, version, error));

	// Settings.
	EXPECT(zhl::readSteamOverride(root).empty());
	EXPECT(zhl::writeSteamOverride(root, L"D:\\Spiele\\Zero H\u00f6ur"));
	EXPECT(zhl::readSteamOverride(root) == fs::path(L"D:\\Spiele\\Zero H\u00f6ur"));
}

// Serves "http://test/<path>" from a folder; can fail a chosen download and counts downloads.
class FolderFetcher : public zhl::Fetcher
{
public:
	explicit FolderFetcher(fs::path folder) : m_folder(std::move(folder)) {}

	int fileFetches = 0;
	int failFileFetch = -1; // index of the fetchFile call that breaks off halfway

	bool fetchText(const std::string &url, std::size_t maxBytes, std::string &text, std::string &error) override
	{
		std::string contents;
		if (!zhl::readSmallFile(map(url), maxBytes, contents))
		{
			error = "404 " + url;
			return false;
		}
		text = contents;
		return true;
	}

	bool fetchFile(const std::string &url, const fs::path &file, std::uint64_t maxBytes, const zhl::ProgressFn &progress,
		std::string &error) override
	{
		const int index = fileFetches++;
		std::string contents;
		if (!zhl::readSmallFile(map(url), 1 << 20, contents))
		{
			error = "404 " + url;
			return false;
		}
		if (contents.size() > maxBytes)
		{
			error = "too large";
			return false;
		}
		if (index == failFileFetch)
		{
			writeFile(file, contents.substr(0, contents.size() / 2));
			error = "connection lost";
			return false;
		}
		writeFile(file, contents);
		if (progress)
			progress(contents.size());
		return true;
	}

private:
	fs::path map(const std::string &url) const
	{
		const std::string prefix = "http://test/";
		return url.compare(0, prefix.size(), prefix) == 0 ? zhl::resolveManifestPath(m_folder, url.substr(prefix.size()))
														   : fs::path();
	}

	fs::path m_folder;
};

// Publishes a release the way the server will hold it: releases/<build>/ with flat objects.
void publish(const fs::path &server, const zhl::KeyBlob &privateKey, std::uint64_t build, const std::string &channel,
	const std::vector<std::pair<std::string, std::string>> &files)
{
	const fs::path dir = server / "releases" / std::to_string(build);
	zhl::Manifest manifest;
	manifest.version = "1." + std::to_string(build);
	manifest.build = build;
	manifest.channel = channel;
	for (const auto &file : files)
	{
		manifest.files.push_back(entry(file.first, file.second));
		writeFile(dir / zhl::toHex(zhl::sha256(file.second)), file.second);
	}
	std::string text, error, signature;
	EXPECT(zhl::writeManifest(manifest, text, error));
	EXPECT(zhl::signManifest(text, privateKey, signature));
	writeFile(dir / "manifest.txt", text);
	writeFile(dir / "manifest.sig", signature);
}

void setChannel(const fs::path &server, const std::string &channel, std::uint64_t build)
{
	writeFile(server / "channels" / channel, std::to_string(build) + "\n");
}

void testUpdateHelpers()
{
	std::uint64_t build = 0;
	EXPECT(zhl::parseChannelFile("12\n", build) && build == 12);
	EXPECT(!zhl::parseChannelFile("12", build));
	EXPECT(!zhl::parseChannelFile("012\n", build));
	EXPECT(!zhl::parseChannelFile("0\n", build));
	EXPECT(!zhl::parseChannelFile("1 2\n", build));
	EXPECT(!zhl::parseChannelFile("\n", build));

	EXPECT(zhl::isAllowedUrl("https://github.com/a/b/releases/download/build-1/"));
	EXPECT(zhl::isAllowedUrl("http://127.0.0.1:8765/channels/test"));
	EXPECT(zhl::isAllowedUrl("http://localhost/x"));
	EXPECT(!zhl::isAllowedUrl("http://github.com/x"));
	EXPECT(!zhl::isAllowedUrl("http://127.0.0.1.evil.com/x"));
	EXPECT(!zhl::isAllowedUrl("file:///C:/x"));
	EXPECT(!zhl::isAllowedUrl("https://"));

	zhl::UpdateSource source{"http://test/channels/{channel}", "http://test/releases/{build}/", "test"};
	EXPECT(zhl::channelUrlFor(source) == "http://test/channels/test");
	EXPECT(zhl::releaseUrlFor(source, 42) == "http://test/releases/42/");
	EXPECT(source.configured());
	source.channel = "beta";
	EXPECT(!source.configured());
}

void testUpdates(const fs::path &temp)
{
	const zhl::KeyPair pair = zhl::generateKeyPair();
	const zhl::KeyPair other = zhl::generateKeyPair();
	const fs::path server = temp / "server";
	const fs::path root = temp / "updated";
	fs::create_directories(root);
	FolderFetcher fetcher(server);
	const zhl::UpdateSource source{"http://test/channels/{channel}", "http://test/releases/{build}/", "test"};
	std::uint64_t installed = 0;
	std::string error;
	auto update = [&]() {
		error.clear();
		return zhl::updateToLatest(fetcher, root, pair.publicBlob, source, nullptr, nullptr, installed, error);
	};
	auto intact = [&]() {
		zhl::InstalledVersion version;
		std::string e;
		return zhl::loadCurrentVersion(root, pair.publicBlob, version, e)
			&& zhl::checkInstalledFiles(version.folder, version.manifest).empty();
	};

	EXPECT(zhl::updateToLatest(fetcher, root, pair.publicBlob, zhl::UpdateSource{}, nullptr, nullptr, installed, error)
		== zhl::UpdateResult::NoSource);
	EXPECT(update() == zhl::UpdateResult::Failed); // no channel file yet

	// First installation: everything is downloaded; the same content twice only once.
	publish(server, pair.privateBlob, 1, "test", {{"generalszh.exe", "exe 1"}, {"a.dll", "dll"}, {"b.dll", "dll"}});
	setChannel(server, "test", 1);
	EXPECT(update() == zhl::UpdateResult::Installed && installed == 1);
	EXPECT(fetcher.fileFetches == 2);
	EXPECT(intact());
	EXPECT(!fs::exists(root / "download"));

	fetcher.fileFetches = 0;
	EXPECT(update() == zhl::UpdateResult::UpToDate);
	EXPECT(fetcher.fileFetches == 0);

	// One changed file: only it is downloaded; the previous version stays as fallback.
	publish(server, pair.privateBlob, 2, "test", {{"generalszh.exe", "exe 2"}, {"a.dll", "dll"}, {"b.dll", "dll"}});
	setChannel(server, "test", 2);
	EXPECT(update() == zhl::UpdateResult::Installed && installed == 2);
	EXPECT(fetcher.fileFetches == 1);
	EXPECT(fs::exists(root / "versions" / "1") && fs::exists(root / "versions" / "2"));

	// Interrupted in the middle of the second download: current stays 2 and intact; the next try
	// downloads only what is missing.
	publish(server, pair.privateBlob, 3, "test", {{"generalszh.exe", "exe 3"}, {"c.dll", "new c"}, {"d.dll", "new d"}});
	setChannel(server, "test", 3);
	fetcher.fileFetches = 0;
	fetcher.failFileFetch = 1;
	EXPECT(update() == zhl::UpdateResult::Failed);
	EXPECT(zhl::readCurrentBuild(root) == 2 && intact());
	EXPECT(fs::exists(root / "download" / "3"));
	fetcher.failFileFetch = -1;
	fetcher.fileFetches = 0;
	EXPECT(update() == zhl::UpdateResult::Installed && installed == 3);
	EXPECT(fetcher.fileFetches == 2); // the first file was kept from the broken attempt
	EXPECT(intact());
	EXPECT(!fs::exists(root / "versions" / "1")); // only current and fallback remain
	EXPECT(fs::exists(root / "versions" / "2"));

	// A file on the server that does not match the manifest.
	publish(server, pair.privateBlob, 4, "test", {{"generalszh.exe", "exe 4"}});
	writeFile(server / "releases" / "4" / zhl::toHex(zhl::sha256("exe 4")), "exe X");
	setChannel(server, "test", 4);
	EXPECT(update() == zhl::UpdateResult::Failed);
	EXPECT(zhl::readCurrentBuild(root) == 3 && intact());

	// A release signed with another key.
	publish(server, other.privateBlob, 5, "test", {{"generalszh.exe", "exe 5"}});
	setChannel(server, "test", 5);
	EXPECT(update() == zhl::UpdateResult::Failed);
	EXPECT(zhl::readCurrentBuild(root) == 3);

	// A stable release offered in the test channel.
	publish(server, pair.privateBlob, 6, "stable", {{"generalszh.exe", "exe 6"}});
	setChannel(server, "test", 6);
	EXPECT(update() == zhl::UpdateResult::Failed);

	// The channel file points to a build that does not exist / is older.
	setChannel(server, "test", 7);
	EXPECT(update() == zhl::UpdateResult::Failed);
	setChannel(server, "test", 2);
	EXPECT(update() == zhl::UpdateResult::UpToDate);
	EXPECT(zhl::readCurrentBuild(root) == 3);

	// A damaged installed file is repaired from the server.
	setChannel(server, "test", 3);
	writeFile(root / "versions" / "3" / "c.dll", "bad c");
	EXPECT(!intact());
	fetcher.fileFetches = 0;
	EXPECT(update() == zhl::UpdateResult::Installed && installed == 3);
	EXPECT(fetcher.fileFetches == 1);
	EXPECT(intact());

	// Cancelled before downloading.
	publish(server, pair.privateBlob, 8, "test", {{"generalszh.exe", "exe 8"}});
	setChannel(server, "test", 8);
	std::atomic<bool> cancel{true};
	EXPECT(zhl::updateToLatest(fetcher, root, pair.publicBlob, source, nullptr, &cancel, installed, error)
		== zhl::UpdateResult::Cancelled);
	EXPECT(zhl::readCurrentBuild(root) == 3 && intact());
}

void testReplaceLauncher(const fs::path &temp)
{
	const fs::path dir = temp / "self";
	writeFile(dir / "ZHLauncher.exe", "old launcher");
	writeFile(dir / "new.exe", "new launcher");
	std::string error, contents;
	EXPECT(zhl::replaceRunningLauncher(dir / "ZHLauncher.exe", dir / "new.exe", error));
	EXPECT(zhl::readSmallFile(dir / "ZHLauncher.exe", 100, contents) && contents == "new launcher");
	EXPECT(zhl::readSmallFile(dir / "ZHLauncher.old.exe", 100, contents) && contents == "old launcher");
	zhl::removeOldLauncher(dir / "ZHLauncher.exe");
	EXPECT(!fs::exists(dir / "ZHLauncher.old.exe"));
	// A missing new file puts the old one back.
	EXPECT(!zhl::replaceRunningLauncher(dir / "ZHLauncher.exe", dir / "missing.exe", error));
	EXPECT(zhl::readSmallFile(dir / "ZHLauncher.exe", 100, contents) && contents == "new launcher");
}

} // namespace

int main()
{
	wchar_t tempBuffer[MAX_PATH + 1];
	GetTempPathW(MAX_PATH + 1, tempBuffer);
	const fs::path temp = fs::path(tempBuffer) / ("zhlauncher-tests-" + std::to_string(GetCurrentProcessId()));
	fs::remove_all(temp);
	fs::create_directories(temp);

	try
	{
		testHash();
		testSignature();
		testPaths();
		testManifestText();
		testSignedRelease(temp);
		testInstalledFiles(temp);
		testSteamFiles();
		testCommandLine();
		testLan();
		testInstall(temp);
		testUpdateHelpers();
		testUpdates(temp);
		testReplaceLauncher(temp);
	}
	catch (const std::exception &e)
	{
		std::printf("FAILED with exception: %s\n", e.what());
		++g_failures;
	}

	std::error_code ec;
	fs::remove_all(temp, ec);
	std::printf("%d checks, %d failed\n", g_checks, g_failures);
	return g_failures == 0 ? 0 : 1;
}
