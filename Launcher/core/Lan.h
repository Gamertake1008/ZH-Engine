// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: the network games of the local network (LAN, or a virtual LAN such as Radmin).
//
// A game that hosts a network game from the game's own network lobby announces it every 10
// seconds with a broadcast to UDP port 8086. The launcher only listens: it sends nothing, so it
// never shows up in anybody's lobby. Games made with the direct connect screen are not announced
// by the game and cannot be found this way.
//
// The packet, as the game builds it (Transport.cpp, LANAPI.h):
//   4 bytes  checksum over everything after it: for each byte, crc = (crc << 1) + byte + old top bit
//   2 bytes  0xF00D
//   then     the LANMessage struct, packed, 471 bytes for this game
// and the first (size / 4) * 4 bytes are scrambled in steps of four: each little-endian 32-bit
// word w becomes byteswap(w ^ mask), with mask starting at 0xFADE and growing by 0x321.

#pragma once

#include <cstddef>
#include <cstdint>
#include <memory>
#include <string>
#include <string_view>
#include <vector>

namespace zhl
{

constexpr std::uint16_t kLanPort = 8086;

struct LanGame
{
	std::uint32_t hostAddress = 0; // IPv4, first part in the top byte; where the packet came from
	std::wstring name;             // the game's name (in the lobby: the host's player name)
	std::wstring hostPlayer;       // the player name the host uses
	std::string map;               // the map's folder name, e.g. "Tournament Desert"
	std::vector<std::string> players; // the human players' names
	int computers = 0;             // computer players
	int openSlots = 0;             // places still free
	bool inProgress = false;       // already started: nobody can join
	bool directConnect = false;
};

// Undoes the scrambling and checks the checksum and the magic number. On success, message
// holds what follows the 6-byte header.
bool decodeLanPacket(const std::uint8_t *data, std::size_t size, std::vector<std::uint8_t> &message);

// The opposite, as the game does it. For tests.
std::vector<std::uint8_t> encodeLanPacket(const std::vector<std::uint8_t> &message);

// Reads a game announcement. False for any other message and for anything malformed.
bool parseGameAnnouncement(const std::vector<std::uint8_t> &message, std::uint32_t senderAddress, LanGame &game);

// Reads the game's options text ("US=1;M=00maps/tournament desert;...;S=HName,...:O:X:...;").
bool parseLanGameOptions(std::string_view options, LanGame &game);

// Builds an announcement like the game. For tests.
std::vector<std::uint8_t> makeGameAnnouncement(std::wstring_view gameName, std::wstring_view hostPlayer,
	std::string_view options, bool inProgress);

std::string formatIPv4(std::uint32_t address);

// Reads "a.b.c.d" as typed by a player (spaces around it allowed). False for anything else,
// and for 0.0.0.0 and 255.255.255.255, which no game can be hosted at.
bool parseIPv4(std::string_view text, std::uint32_t &address);

// "tournament desert" -> "Tournament Desert": the map names in announcements are lower case.
std::string mapDisplayName(std::string_view map);

// Listens for announcements on a thread of its own. Games not heard from for 25 seconds drop out.
class LanBrowser
{
public:
	LanBrowser();
	~LanBrowser();
	LanBrowser(const LanBrowser &) = delete;
	LanBrowser &operator=(const LanBrowser &) = delete;

	// Starts listening. False, with error set, when the port cannot be opened.
	bool start(std::string &error);
	void stop();
	bool listening() const;
	// The games heard from recently, sorted: open ones first, then by name.
	std::vector<LanGame> games() const;
	// Increases each time the list changes, so the window knows when to redraw.
	std::uint64_t changes() const;

private:
	struct State;
	std::shared_ptr<State> m_state;
};

} // namespace zhl
