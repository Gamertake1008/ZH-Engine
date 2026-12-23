/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2025 Electronic Arts Inc.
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

////////////////////////////////////////////////////////////////////////////////
//																																						//
//  (c) 2001-2003 Electronic Arts Inc.																				//
//																																						//
////////////////////////////////////////////////////////////////////////////////

// NetRelay.h /////////////////////////////////////////////////////////////////////////////////////
// Sends the traffic of a network game through a relay server, so that players behind routers can
// play without opening ports and without a VPN.
//
// The game keeps thinking in IPv4 addresses. Inside a relay room every player has the made up
// address 100.64.77.<slot + 1>. UDP translates between these addresses and the slots of the room, so
// the LAN lobby and the running game work unchanged on top of it.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Lib/BaseType.h"
#include "GameNetwork/NetworkDefs.h"
#include <map>
#include <string>
#include <vector>

struct sockaddr_in;

namespace NetRelay
{
	/// Address is "a.b.c.d:port", ticket the hex text issued for one slot of one room. Returns false
	/// and changes nothing if either is malformed.
	Bool configure(const char *address, const char *ticket);
	void deactivate();							///< For sockets opened from now on.

	Bool isActive();								///< Does the game play through a relay?
	UnsignedInt getLocalIP();				///< Our made up address in the room, host byte order.
	UnsignedInt getSlotIP(Int slot);	///< The address of the player on this slot.

	/// One UDP socket of the game that talks to the relay instead of the other players.
	class Channel
	{
	public:
		Channel();

		void open(Int socket, UnsignedShort port);	///< port is the one the game wanted to bind.
		Bool isOpen() const { return m_open; }

		/// Same meaning as the calls of the sockets library: number of bytes of the message or -1.
		Int write(const unsigned char *msg, UnsignedInt len, UnsignedInt ip, UnsignedShort port);
		/// Also returns -1 with WSAEWOULDBLOCK if there is nothing to read.
		Int read(unsigned char *msg, UnsignedInt len, sockaddr_in *from);

		/// Sends the copies that are due. Returns false once every message went out as often as it should.
		Bool repeat();

	private:
		void join();
		Int unpack(unsigned char *msg, UnsignedInt len, Int &slot);
		void store(Int slot, const unsigned char *msg, Int size);
		Int takeStored(unsigned char *msg, UnsignedInt len, Int &slot);
		Int sendToRelay(const void *packet, Int size) const;

		enum { MaxDatagram = 1472, StreamsPerSlot = 2 };

		/// A message of the lobby that is sent some more times.
		struct Repeat
		{
			std::string packet;
			UnsignedInt firstSent;
			Int sendCount;
		};

		/// What arrives from one player, either for us alone or for everyone.
		struct Stream
		{
			Stream() : id(0), next(0), gapSince(0) {}
			UnsignedInt id;									///< Changes when the player opens a new socket.
			UnsignedInt next;								///< Number of the message to hand out next.
			UnsignedInt gapSince;						///< When we began to wait for that message.
			std::map<UnsignedInt, std::string> messages;	///< Arrived, but not handed out yet.
		};

		Bool m_open;
		Int m_socket;
		UnsignedShort m_port;
		UnsignedInt m_lastJoin;
		Bool m_hasJoined;
		Bool m_isRepeating;							///< The lobby does not notice lost messages, the running game does.
		UnsignedInt m_streamId;
		UnsignedInt m_nextNumber[MAX_SLOTS + 1];	///< For each destination, the last one is everyone.
		std::vector<Repeat> m_repeats;
		Stream m_streams[MAX_SLOTS][StreamsPerSlot];
		Int m_bundleLength;							///< Size of the received bundle in m_buffer, 0 if none is pending.
		Int m_bundleOffset;							///< Next message in the bundle.
		unsigned char m_buffer[MaxDatagram];
	};
}
