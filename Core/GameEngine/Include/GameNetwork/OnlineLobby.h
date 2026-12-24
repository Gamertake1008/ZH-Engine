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

// OnlineLobby.h //////////////////////////////////////////////////////////////////////////////////
// The list of games on the internet, behind the online button of the main menu.
//
// The lobby server only knows who offers which game and hands out seats in a room of the relay
// (NetRelay.h). Everything after that is a LAN game whose packets go through the relay: LANAPI and
// the menus of the LAN game do the rest. All functions are for the main thread.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/AsciiString.h"
#include "Common/UnicodeString.h"

namespace OnlineLobby
{
	struct Game
	{
		AsciiString m_room;
		Bool m_isSameVersion;									///< Only players with the same exe and the same rules can play together.
		Bool m_isRunning;
		Int m_openSlots;
		Int m_computers;
		UnicodeString m_map;
		std::vector<UnicodeString> m_players;	///< The first one is the host.
	};

	enum Status CPP_11(: Int)
	{
		STATUS_CONNECTING,
		STATUS_CONNECTED,
		STATUS_UNREACHABLE,		///< Keeps trying.
		STATUS_DENIED,				///< The server does not accept this game or the clock of this computer. Keeps trying.
	};

	enum Answer CPP_11(: Int)
	{
		ANSWER_NONE,
		ANSWER_HOST,					///< We have a seat and the relay is active: create the game.
		ANSWER_GUEST,					///< We have a seat and the relay is active: join the host.
		ANSWER_REFUSED,
	};

	void setSecret(const UnsignedByte secret[32]);	///< Known to builds for distribution only (WinMain.cpp).
	Bool setAddress(const char *address);						///< Another server than the usual one, for tests.

	void open();
	void close();					///< Also gives up the seat.
	Bool isOpen();
	void update();				///< Also tells the lobby about the game we host.

	Status getStatus();
	const std::vector<Game> &getGames();
	UnsignedInt getGamesRevision();					///< Changes with every change of the list.

	void requestHost();
	void requestJoin(const AsciiString &room);
	/// The answer to the last request, once. hostIP is set for a guest, reason if refused.
	Answer takeAnswer(UnsignedInt &hostIP, AsciiString &reason);

	Bool hasSeat();
	void leaveSeat();			///< Also switches the relay off. Sockets that are open keep using it.
}
