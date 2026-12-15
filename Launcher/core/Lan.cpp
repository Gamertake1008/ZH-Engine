// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: the network games of the local network. See Lan.h.

#include "Lan.h"

#include "Text.h"

#ifndef NOMINMAX
#define NOMINMAX
#endif
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#include <winsock2.h>
#include <ws2tcpip.h>

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstring>
#include <map>
#include <mutex>
#include <thread>
#include <utility>

namespace zhl
{

namespace
{

constexpr std::uint16_t kMagic = 0xF00D;
constexpr std::size_t kHeaderSize = 6;

// The layout of the game's LANMessage (LANAPI.h, packed): names are UTF-16.
constexpr std::uint32_t kGameAnnounce = 1;
constexpr std::size_t kPlayerNameChars = 13;  // g_lanPlayerNameLength + 1
constexpr std::size_t kGameNameChars = 17;    // g_lanGameNameLength + 1
constexpr std::size_t kOptionsBytes = 401;    // m_lanMaxOptionsLength + 1
constexpr std::size_t kNameOffset = 4;
constexpr std::size_t kUnionOffset = kNameOffset + kPlayerNameChars * 2 + 2 + 2;
constexpr std::size_t kGameNameOffset = kUnionOffset;
constexpr std::size_t kInProgressOffset = kGameNameOffset + kGameNameChars * 2;
constexpr std::size_t kOptionsOffset = kInProgressOffset + 1;
constexpr std::size_t kDirectConnectOffset = kOptionsOffset + kOptionsBytes;
constexpr std::size_t kAnnouncementSize = kDirectConnectOffset + 1;
static_assert(kAnnouncementSize == 471, "the game's LANMessage is 471 bytes");

constexpr auto kForgetAfter = std::chrono::seconds(25);

std::uint32_t checksum(const std::uint8_t *data, std::size_t size)
{
	std::uint32_t crc = 0;
	for (std::size_t i = 0; i < size; ++i)
	{
		const std::uint32_t topBit = crc >> 31;
		crc = (crc << 1) + data[i] + topBit;
	}
	return crc;
}

std::uint32_t readU32(const std::uint8_t *p)
{
	return static_cast<std::uint32_t>(p[0]) | (static_cast<std::uint32_t>(p[1]) << 8)
		| (static_cast<std::uint32_t>(p[2]) << 16) | (static_cast<std::uint32_t>(p[3]) << 24);
}

void writeU32(std::uint8_t *p, std::uint32_t value)
{
	p[0] = static_cast<std::uint8_t>(value);
	p[1] = static_cast<std::uint8_t>(value >> 8);
	p[2] = static_cast<std::uint8_t>(value >> 16);
	p[3] = static_cast<std::uint8_t>(value >> 24);
}

std::uint32_t byteSwap(std::uint32_t v)
{
	return (v >> 24) | ((v >> 8) & 0xFF00u) | ((v << 8) & 0xFF0000u) | (v << 24);
}

// A fixed-size UTF-16 field, cut at its first 0.
std::wstring readWide(const std::uint8_t *p, std::size_t chars)
{
	std::wstring text;
	for (std::size_t i = 0; i < chars; ++i)
	{
		const wchar_t c = static_cast<wchar_t>(p[i * 2] | (p[i * 2 + 1] << 8));
		if (c == 0)
			break;
		text.push_back(c);
	}
	return text;
}

void writeWide(std::uint8_t *p, std::size_t chars, std::wstring_view text)
{
	const std::size_t n = std::min(text.size(), chars - 1);
	for (std::size_t i = 0; i < n; ++i)
	{
		p[i * 2] = static_cast<std::uint8_t>(text[i]);
		p[i * 2 + 1] = static_cast<std::uint8_t>(text[i] >> 8);
	}
}

bool isPrintable(std::string_view text)
{
	for (unsigned char c : text)
		if (c < 0x20)
			return false;
	return true;
}

} // namespace

bool decodeLanPacket(const std::uint8_t *data, std::size_t size, std::vector<std::uint8_t> &message)
{
	if (data == nullptr || size <= kHeaderSize || size > 2048)
		return false;
	std::vector<std::uint8_t> packet(data, data + size);
	std::uint32_t mask = 0xFADE;
	for (std::size_t i = 0; i + 4 <= packet.size(); i += 4)
	{
		writeU32(&packet[i], byteSwap(readU32(&packet[i])) ^ mask);
		mask += 0x321;
	}
	const std::uint16_t magic = static_cast<std::uint16_t>(packet[4] | (packet[5] << 8));
	if (magic != kMagic || readU32(&packet[0]) != checksum(&packet[4], packet.size() - 4))
		return false;
	message.assign(packet.begin() + kHeaderSize, packet.end());
	return true;
}

std::vector<std::uint8_t> encodeLanPacket(const std::vector<std::uint8_t> &message)
{
	std::vector<std::uint8_t> packet(kHeaderSize + message.size());
	packet[4] = static_cast<std::uint8_t>(kMagic);
	packet[5] = static_cast<std::uint8_t>(kMagic >> 8);
	std::copy(message.begin(), message.end(), packet.begin() + kHeaderSize);
	writeU32(&packet[0], checksum(&packet[4], packet.size() - 4));
	std::uint32_t mask = 0xFADE;
	for (std::size_t i = 0; i + 4 <= packet.size(); i += 4)
	{
		writeU32(&packet[i], byteSwap(readU32(&packet[i]) ^ mask));
		mask += 0x321;
	}
	return packet;
}

bool parseLanGameOptions(std::string_view options, LanGame &game)
{
	bool sawMap = false;
	bool sawSlots = false;
	std::size_t start = 0;
	while (start < options.size())
	{
		std::size_t end = options.find(';', start);
		if (end == std::string_view::npos)
			end = options.size();
		const std::string_view pair = options.substr(start, end - start);
		start = end + 1;
		const std::size_t equals = pair.find('=');
		if (equals == std::string_view::npos)
			continue;
		const std::string_view key = pair.substr(0, equals);
		const std::string_view value = pair.substr(equals + 1);
		if (key == "M")
		{
			// Two hex digits of map contents, then the map's folder ("maps/Tournament Desert").
			if (value.size() < 3)
				return false;
			std::string_view path = value.substr(2);
			const std::size_t slash = path.find_last_of("/\\");
			if (slash != std::string_view::npos)
				path = path.substr(slash + 1);
			if (path.empty() || !isPrintable(path))
				return false;
			game.map = std::string(path);
			sawMap = true;
		}
		else if (key == "S")
		{
			// Eight slots, each ending in ':'. H = human, C = computer, O = open, X = closed.
			game.players.clear();
			game.computers = 0;
			game.openSlots = 0;
			int slots = 0;
			std::size_t from = 0;
			while (from < value.size())
			{
				std::size_t to = value.find(':', from);
				if (to == std::string_view::npos)
					to = value.size();
				const std::string_view slot = value.substr(from, to - from);
				from = to + 1;
				if (slot.empty())
					continue;
				++slots;
				if (slot[0] == 'H')
				{
					const std::string_view name = slot.substr(1, slot.find(',') - 1);
					if (!isPrintable(name))
						return false;
					game.players.emplace_back(name);
				}
				else if (slot[0] == 'C')
					++game.computers;
				else if (slot[0] == 'O')
					++game.openSlots;
			}
			if (slots == 0 || slots > 8 || game.players.empty())
				return false;
			sawSlots = true;
		}
	}
	return sawMap && sawSlots;
}

bool parseGameAnnouncement(const std::vector<std::uint8_t> &message, std::uint32_t senderAddress, LanGame &game)
{
	if (message.size() < kAnnouncementSize || readU32(message.data()) != kGameAnnounce)
		return false;
	LanGame parsed;
	parsed.hostAddress = senderAddress;
	parsed.hostPlayer = readWide(&message[kNameOffset], kPlayerNameChars);
	parsed.name = readWide(&message[kGameNameOffset], kGameNameChars);
	parsed.inProgress = message[kInProgressOffset] != 0;
	parsed.directConnect = message[kDirectConnectOffset] != 0;
	const char *options = reinterpret_cast<const char *>(&message[kOptionsOffset]);
	const std::size_t length = strnlen(options, kOptionsBytes);
	if (length == kOptionsBytes || parsed.name.empty())
		return false;
	if (!parseLanGameOptions(std::string_view(options, length), parsed))
		return false;
	game = std::move(parsed);
	return true;
}

std::vector<std::uint8_t> makeGameAnnouncement(std::wstring_view gameName, std::wstring_view hostPlayer,
	std::string_view options, bool inProgress)
{
	std::vector<std::uint8_t> message(kAnnouncementSize, 0);
	writeU32(message.data(), kGameAnnounce);
	writeWide(&message[kNameOffset], kPlayerNameChars, hostPlayer);
	writeWide(&message[kGameNameOffset], kGameNameChars, gameName);
	message[kInProgressOffset] = inProgress ? 1 : 0;
	std::memcpy(&message[kOptionsOffset], options.data(), std::min(options.size(), kOptionsBytes - 1));
	return message;
}

std::string formatIPv4(std::uint32_t address)
{
	return std::to_string(address >> 24) + "." + std::to_string((address >> 16) & 0xFF) + "."
		+ std::to_string((address >> 8) & 0xFF) + "." + std::to_string(address & 0xFF);
}

bool parseIPv4(std::string_view text, std::uint32_t &address)
{
	while (!text.empty() && text.front() == ' ')
		text.remove_prefix(1);
	while (!text.empty() && text.back() == ' ')
		text.remove_suffix(1);
	std::uint32_t result = 0;
	int parts = 0;
	std::size_t i = 0;
	while (parts < 4)
	{
		if (i >= text.size() || text[i] < '0' || text[i] > '9')
			return false;
		std::uint32_t part = 0;
		std::size_t digits = 0;
		while (i < text.size() && text[i] >= '0' && text[i] <= '9')
		{
			part = part * 10 + static_cast<std::uint32_t>(text[i] - '0');
			if (++digits > 3 || part > 255)
				return false;
			++i;
		}
		result = (result << 8) | part;
		++parts;
		if (parts < 4)
		{
			if (i >= text.size() || text[i] != '.')
				return false;
			++i;
		}
	}
	if (i != text.size() || result == 0 || result == 0xFFFFFFFFu)
		return false;
	address = result;
	return true;
}

std::string mapDisplayName(std::string_view map)
{
	std::string name(map);
	bool wordStart = true;
	for (char &c : name)
	{
		if (wordStart && c >= 'a' && c <= 'z')
			c = static_cast<char>(c - 'a' + 'A');
		wordStart = c == ' ' || c == '-' || c == '_' || c == '(';
	}
	return name;
}

// ---------------------------------------------------------------------------------------------

struct LanBrowser::State
{
	struct Heard
	{
		LanGame game;
		std::chrono::steady_clock::time_point when;
	};

	mutable std::mutex mutex;
	std::map<std::pair<std::uint32_t, std::wstring>, Heard> games;
	std::atomic<std::uint64_t> changes{0};
	std::atomic<bool> stopping{false};
	SOCKET socket = INVALID_SOCKET;
	std::thread thread;
	bool winsock = false;

	void run()
	{
		std::uint8_t buffer[2048];
		while (!stopping)
		{
			fd_set readable;
			FD_ZERO(&readable);
			FD_SET(socket, &readable);
			timeval wait{0, 250000};
			const int ready = select(0, &readable, nullptr, nullptr, &wait);
			if (ready == SOCKET_ERROR)
				break;
			if (ready > 0)
			{
				sockaddr_in from{};
				int fromSize = sizeof(from);
				const int got = recvfrom(socket, reinterpret_cast<char *>(buffer), sizeof(buffer), 0,
					reinterpret_cast<sockaddr *>(&from), &fromSize);
				std::vector<std::uint8_t> message;
				LanGame game;
				if (got > 0 && from.sin_family == AF_INET
					&& decodeLanPacket(buffer, static_cast<std::size_t>(got), message)
					&& parseGameAnnouncement(message, ntohl(from.sin_addr.s_addr), game))
				{
					std::lock_guard<std::mutex> lock(mutex);
					auto key = std::make_pair(game.hostAddress, game.name);
					Heard &heard = games[key];
					heard.game = std::move(game);
					heard.when = std::chrono::steady_clock::now();
					++changes;
				}
			}
			forgetOld();
		}
	}

	void forgetOld()
	{
		std::lock_guard<std::mutex> lock(mutex);
		const auto now = std::chrono::steady_clock::now();
		for (auto it = games.begin(); it != games.end();)
		{
			if (now - it->second.when > kForgetAfter)
			{
				it = games.erase(it);
				++changes;
			}
			else
				++it;
		}
	}
};

LanBrowser::LanBrowser() : m_state(std::make_shared<State>())
{
}

LanBrowser::~LanBrowser()
{
	stop();
}

bool LanBrowser::start(std::string &error)
{
	if (listening())
		return true;
	State &s = *m_state;
	WSADATA data;
	if (!s.winsock)
	{
		if (WSAStartup(MAKEWORD(2, 2), &data) != 0)
		{
			error = "WSAStartup failed";
			return false;
		}
		s.winsock = true;
	}
	s.socket = ::socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
	if (s.socket == INVALID_SOCKET)
	{
		error = "socket failed with error " + std::to_string(WSAGetLastError());
		return false;
	}
	// A game on this PC may already listen on the port for its own address. Sharing it lets
	// both hear the broadcasts; Windows still gives the game the packets meant for it alone.
	BOOL yes = TRUE;
	setsockopt(s.socket, SOL_SOCKET, SO_REUSEADDR, reinterpret_cast<const char *>(&yes), sizeof(yes));
	sockaddr_in any{};
	any.sin_family = AF_INET;
	any.sin_port = htons(kLanPort);
	any.sin_addr.s_addr = htonl(INADDR_ANY);
	if (bind(s.socket, reinterpret_cast<const sockaddr *>(&any), sizeof(any)) == SOCKET_ERROR)
	{
		error = "UDP port " + std::to_string(kLanPort) + ": error " + std::to_string(WSAGetLastError());
		closesocket(s.socket);
		s.socket = INVALID_SOCKET;
		return false;
	}
	s.stopping = false;
	s.thread = std::thread([state = m_state]() { state->run(); });
	return true;
}

void LanBrowser::stop()
{
	State &s = *m_state;
	if (s.thread.joinable())
	{
		s.stopping = true;
		s.thread.join();
	}
	if (s.socket != INVALID_SOCKET)
	{
		closesocket(s.socket);
		s.socket = INVALID_SOCKET;
	}
	if (s.winsock)
	{
		WSACleanup();
		s.winsock = false;
	}
}

bool LanBrowser::listening() const
{
	return m_state->thread.joinable();
}

std::vector<LanGame> LanBrowser::games() const
{
	m_state->forgetOld();
	std::vector<LanGame> list;
	{
		std::lock_guard<std::mutex> lock(m_state->mutex);
		for (const auto &entry : m_state->games)
			list.push_back(entry.second.game);
	}
	std::sort(list.begin(), list.end(), [](const LanGame &a, const LanGame &b) {
		const bool aOpen = !a.inProgress && a.openSlots > 0;
		const bool bOpen = !b.inProgress && b.openSlots > 0;
		if (aOpen != bOpen)
			return aOpen;
		return a.name < b.name;
	});
	return list;
}

std::uint64_t LanBrowser::changes() const
{
	return m_state->changes;
}

} // namespace zhl
