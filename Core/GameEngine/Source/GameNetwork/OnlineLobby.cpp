/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2026 TheSuperHackers
**
**	This program is free software: you can redistribute it and/or modify
**	it under the terms of the GNU General Public License as published by
**	the Free Software Foundation, either version 3 of the License, or
**	(at your option) any later version.
**
**	This program is distributed in the hope that it will be useful,
**	but WITHOUT ANY WARRANTY; without even the implied warranty of
**	MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
**	GNU General Public License for more details.
**
**	You should have received a copy of the GNU General Public License
**	along with this program.  If not, see <http://www.gnu.org/licenses/>.
*/

// OnlineLobby.cpp ////////////////////////////////////////////////////////////////////////////////
// See OnlineLobby.h. The server and the description of the messages are in the repository of the
// launcher, lobby/worker.js. A message is UTF-8 text, its fields are separated by tabs.
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "GameNetwork/OnlineLobby.h"

#include "GameClient/MapUtil.h"
#include "GameNetwork/LANAPICallbacks.h"
#include "GameNetwork/NetRelay.h"
#include "LobbyConnection/HmacSha256.h"
#include "LobbyConnection/LobbyConnection.h"

namespace OnlineLobby
{

typedef std::vector<std::string> Fields;

static const char ServerPath[] = "/v1/lobby";
static const UnsignedInt ReportInterval = 1000;	// the server cuts off who talks too much

static char s_address[256] = "wss://judgement-lobby.orbit-launcher.workers.dev/v1/lobby";
static UnsignedByte s_secret[32];
static Bool s_hasSecret = FALSE;

static LobbyConnection *s_connection = nullptr;
static Status s_status = STATUS_CONNECTING;
static std::vector<Game> s_games;
static UnsignedInt s_gamesRevision = 0;

static Bool s_isWaiting = FALSE;								// for the answer to a request
static Answer s_answer = ANSWER_NONE;
static AsciiString s_reason;
static UnsignedInt s_hostIP = 0;

static Bool s_hasSeat = FALSE;
static std::string s_seatToken;									// gets the same seat back after the connection broke
static std::string s_report;										// what the lobby knows about our game
static UnsignedInt s_lastReport = 0;

static Fields split(const std::string &text, char separator)
{
	Fields fields;
	size_t start = 0;
	while (true)
	{
		const size_t end = text.find(separator, start);
		fields.push_back(text.substr(start, end - start));
		if (end == std::string::npos)
			return fields;
		start = end + 1;
	}
}

static std::string toUtf8(const UnicodeString &text)
{
	char buffer[512];
	const Int size = WideCharToMultiByte(CP_UTF8, 0, text.str(), text.getLength(), buffer, sizeof(buffer), nullptr, nullptr);
	std::string result(buffer, size);
	std::replace(result.begin(), result.end(), '\t', ' ');
	return result;
}

static UnicodeString fromUtf8(const std::string &text)
{
	WideChar buffer[128];
	const Int size = MultiByteToWideChar(CP_UTF8, 0, text.data(), (Int)text.size(), buffer, ARRAY_SIZE(buffer) - 1);
	buffer[size] = L'\0';
	return UnicodeString(buffer);
}

static std::string getVersion()
{
	char version[32];
	snprintf(version, sizeof(version), "%08X-%08X", TheGlobalData->m_exeCRC, TheGlobalData->m_iniCRC);
	return version;
}

// Runs on the thread of the connection.
static std::string authorize()
{
	if (!s_hasSecret)
		return std::string();

	const Int64 now = (Int64)time(nullptr);
	char message[64];
	const Int length = snprintf(message, sizeof(message), "%lld\n%s", now, ServerPath);
	unsigned char mac[32];
	if (!HmacSha256(s_secret, message, length, mac))
		return std::string();

	char result[128];
	Int end = snprintf(result, sizeof(result), "Judgement %lld.", now);
	for (Int i = 0; i < ARRAY_SIZE(mac); ++i)
		end += snprintf(result + end, sizeof(result) - end, "%02x", mac[i]);
	return result;
}

void setSecret(const UnsignedByte secret[32])
{
	memcpy(s_secret, secret, sizeof(s_secret));
	s_hasSecret = TRUE;
}

Bool setAddress(const char *address)
{
	if (strlen(address) >= sizeof(s_address))
		return FALSE;
	strcpy(s_address, address);
	return TRUE;
}

static void answer(Answer answer, const char *reason = "")
{
	s_isWaiting = FALSE;
	s_answer = answer;
	s_reason = reason;
}

void open()
{
	if (s_connection != nullptr)
		return;
	s_status = STATUS_CONNECTING;
	s_answer = ANSWER_NONE;
	s_connection = new LobbyConnection(s_address, authorize);
}

void close()
{
	if (s_connection == nullptr)
		return;
	leaveSeat();
	delete s_connection;
	s_connection = nullptr;
	s_games.clear();
	++s_gamesRevision;
}

Bool isOpen()
{
	return s_connection != nullptr;
}

Status getStatus()
{
	return s_status;
}

const std::vector<Game> &getGames()
{
	return s_games;
}

UnsignedInt getGamesRevision()
{
	return s_gamesRevision;
}

Bool hasSeat()
{
	return s_hasSeat;
}

static void request(const std::string &message)
{
	if (s_status != STATUS_CONNECTED)
	{
		answer(ANSWER_REFUSED, "offline");
		return;
	}
	if (s_isWaiting || s_hasSeat)
		return;
	s_isWaiting = TRUE;
	s_answer = ANSWER_NONE;
	s_connection->send(message);
}

void requestHost()
{
	request("create\t" + getVersion());
}

void requestJoin(const AsciiString &room)
{
	request("join\t" + getVersion() + "\t" + room.str());
}

Answer takeAnswer(UnsignedInt &hostIP, AsciiString &reason)
{
	const Answer result = s_answer;
	hostIP = s_hostIP;
	reason = s_reason;
	s_answer = ANSWER_NONE;
	return result;
}

void leaveSeat()
{
	// A seat we are still waiting for is given back when it arrives.
	s_isWaiting = FALSE;
	s_answer = ANSWER_NONE;
	if (!s_hasSeat)
		return;
	s_hasSeat = FALSE;
	s_seatToken.clear();
	s_connection->send("leave");
	NetRelay::deactivate();
}

static void handleRooms(const std::string &message)
{
	s_games.clear();
	const Fields lines = split(message, '\n');
	for (size_t i = 1; i < lines.size(); ++i)
	{
		const Fields fields = split(lines[i], '\t');
		if (fields.size() < 7)
			continue;
		Game game;
		game.m_room = fields[0].c_str();
		game.m_isSameVersion = fields[1] == getVersion();
		game.m_isRunning = fields[2] == "1";
		game.m_openSlots = atoi(fields[3].c_str());
		game.m_computers = atoi(fields[4].c_str());
		game.m_map = fromUtf8(fields[5]);
		for (size_t player = 6; player < fields.size(); ++player)
			game.m_players.push_back(fromUtf8(fields[player]));
		s_games.push_back(game);
	}
	++s_gamesRevision;
}

static void handleSeat(const Fields &fields)
{
	if (fields.size() < 6)
		return;
	if (s_hasSeat)
	{
		s_seatToken = fields[5];	// the seat we had before the connection broke
		return;
	}
	if (!s_isWaiting)
	{
		s_connection->send("leave");
		return;
	}
	const Int slot = atoi(fields[1].c_str());
	const Int hostSlot = atoi(fields[2].c_str());
	if (!NetRelay::configure(fields[3].c_str(), fields[4].c_str()))
	{
		s_connection->send("leave");
		answer(ANSWER_REFUSED, "bad");
		return;
	}
	s_hasSeat = TRUE;
	s_seatToken = fields[5];
	s_report.clear();
	s_hostIP = NetRelay::getSlotIP(hostSlot);
	answer(slot == hostSlot ? ANSWER_HOST : ANSWER_GUEST);
}

static void handleMessage(const std::string &message)
{
	if (message.compare(0, 5, "rooms") == 0)
	{
		handleRooms(message);
		return;
	}
	const Fields fields = split(message, '\t');
	if (fields[0] == "seat")
		handleSeat(fields);
	else if (fields[0] == "error" && fields.size() > 1 && s_isWaiting)
		answer(ANSWER_REFUSED, fields[1].c_str());
}

// Tells the lobby what the list shows about the game we host. Says nothing while nothing changes.
static void reportGame()
{
	const UnsignedInt now = timeGetTime();
	if (!s_hasSeat || TheLAN == nullptr || !TheLAN->AmIHost() || now - s_lastReport < ReportInterval)
		return;
	s_lastReport = now;

	LANGameInfo *game = TheLAN->GetMyGame();
	Int open = 0, computers = 0, humans = 0;
	std::string players;
	for (Int i = 0; i < MAX_SLOTS; ++i)
	{
		const GameSlot *slot = game->getConstSlot(i);
		if (slot->isHuman())
		{
			players += "\t" + toUtf8(slot->getName());
			++humans;
		}
		else if (slot->isAI())
			++computers;
		else if (slot->isOpen())
			++open;
	}
	UnicodeString map;
	if (const MapMetaData *metaData = TheMapCache->findMap(game->getMap()))
		map = metaData->m_displayName;
	else
		return;	// The host has just opened the game and its map is not chosen yet.
	if (s_report.empty() && !game->isGameInProgress() && humans == 1 && open == 0 && computers == 0)
		return;	// LanGameOptionsMenuInit opens the slots for the map. Until then the list would show a full game.

	char numbers[32];
	snprintf(numbers, sizeof(numbers), "%d\t%d\t%d\t", (Int)game->isGameInProgress(), open, computers);
	const std::string report = std::string("game\t") + numbers + toUtf8(map) + players;
	if (report == s_report)
		return;
	s_report = report;
	s_connection->send(report);
}

void update()
{
	if (s_connection == nullptr)
		return;

	std::string message;
	while (true)
	{
		const LobbyConnection::Event event = s_connection->poll(message);
		switch (event)
		{
		case LobbyConnection::EVENT_NONE:
			if (s_status == STATUS_CONNECTED)
				reportGame();
			return;
		case LobbyConnection::EVENT_CONNECTED:
			s_status = STATUS_CONNECTED;
			s_report.clear();
			if (s_hasSeat)
				s_connection->send("resume\t" + s_seatToken);
			break;
		case LobbyConnection::EVENT_LOST:
		case LobbyConnection::EVENT_DENIED:
			s_status = event == LobbyConnection::EVENT_DENIED ? STATUS_DENIED : STATUS_UNREACHABLE;
			if (!s_games.empty())
			{
				s_games.clear();
				++s_gamesRevision;
			}
			if (s_isWaiting)
				answer(ANSWER_REFUSED, "offline");
			break;
		case LobbyConnection::EVENT_MESSAGE:
			handleMessage(message);
			break;
		}
	}
}

} // namespace OnlineLobby
