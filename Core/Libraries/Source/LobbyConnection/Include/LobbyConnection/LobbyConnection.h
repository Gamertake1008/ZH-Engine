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

// LobbyConnection.h //////////////////////////////////////////////////////////////////////////////
// Keeps a WebSocket connection to the online lobby open on a thread of its own: connects, connects
// again after a failure and keeps the connection alive. What the messages mean is the business of
// the caller (GameNetwork/OnlineLobby.cpp).
// A library of its own because winhttp.h and wininet.h (PreRTS.h) cannot be used in one file.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include <deque>
#include <functional>
#include <mutex>
#include <string>
#include <thread>

class LobbyConnection
{
public:
	enum Event
	{
		EVENT_NONE,
		EVENT_CONNECTED,
		EVENT_LOST,				///< Not reachable, or the connection broke. Tries again by itself.
		EVENT_DENIED,			///< The lobby does not accept the authorization. Tries again by itself.
		EVENT_MESSAGE,
	};

	/// Address like "wss://host/path" (or ws:// and a port). The authorization is asked for on the
	/// thread before every attempt, it is the value of the HTTP header of that name.
	LobbyConnection(const std::string &address, std::function<std::string()> authorization);

	/// Sends what is still waiting if the connection is up, then closes. Takes a second at most.
	~LobbyConnection();

	/// The next thing that happened, EVENT_NONE if there is nothing new.
	Event poll(std::string &message);

	/// Messages sent before EVENT_CONNECTED or after EVENT_LOST are dropped.
	void send(const std::string &message);

private:
	LobbyConnection(const LobbyConnection &);
	LobbyConnection &operator=(const LobbyConnection &);

	void run();
	void talk(class WebSocket &socket);
	void report(Event event, const std::string &message = std::string());
	bool takeOutgoing(std::string &message);

	const std::string m_address;
	const std::function<std::string()> m_authorization;

	std::mutex m_mutex;				///< Guards the three members below.
	std::deque<std::pair<Event, std::string>> m_events;
	std::deque<std::string> m_outgoing;
	bool m_connected;

	void *m_stop;							///< Event, set once to end the thread.
	void *m_wake;							///< Event, set for every outgoing message.
	std::thread m_thread;			///< Last member: starts when all the others exist.
};
