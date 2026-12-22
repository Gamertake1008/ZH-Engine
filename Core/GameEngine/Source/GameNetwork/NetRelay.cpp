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

// NetRelay.cpp ///////////////////////////////////////////////////////////////////////////////////
// See NetRelay.h. The relay and the full description of its protocol are in the knowledge vault,
// Werkzeuge/relay/relay.py. Every packet starts with "JR1" and a type.
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "GameNetwork/NetRelay.h"
#include "GameNetwork/NetworkDefs.h"
#include "GameNetwork/udp.h"

namespace NetRelay
{

enum PacketType CPP_11(: UnsignedByte)
{
	PACKET_JOIN = 1,		// to relay: ticket, channel
	PACKET_DATA = 3,		// to relay: destination slot, message. From relay: sender slot, message
	PACKET_BUNDLE = 5,	// from relay: repeated sender slot, length (big endian 16 bit), message
};

static const Int HeaderSize = 4;
static const Int DataHeaderSize = HeaderSize + 1;
static const Int BundleEntrySize = 3;
static const Int TicketSize = 4 + 8 + 1 + 16;	// expiry, room, slot, signature
static const Int TicketSlotOffset = 4 + 8;
static const UnsignedByte SlotEveryone = 255;
static const UnsignedInt BaseIP = (100u << 24) | (64u << 16) | (77u << 8);

// The relay forgets a player after 45 seconds without packets, and a router its port mapping
// often after 30. Joining again is also what recovers the game after the relay was restarted.
static const UnsignedInt JoinInterval = 5000;
static const UnsignedInt JoinRetryInterval = 500;	// until the relay has answered

static Bool s_active = FALSE;
static UnsignedInt s_relayIP = 0;
static UnsignedShort s_relayPort = 0;
static UnsignedByte s_ticket[TicketSize];

static void writeHeader(unsigned char *packet, PacketType type)
{
	packet[0] = 'J';
	packet[1] = 'R';
	packet[2] = '1';
	packet[3] = type;
}

static Int hexDigit(char c)
{
	if (c >= '0' && c <= '9')
		return c - '0';
	if (c >= 'a' && c <= 'f')
		return c - 'a' + 10;
	if (c >= 'A' && c <= 'F')
		return c - 'A' + 10;
	return -1;
}

Bool configure(const char *address, const char *ticket)
{
	Int ip1, ip2, ip3, ip4, port;
	char rest;
	if (sscanf(address, "%d.%d.%d.%d:%d%c", &ip1, &ip2, &ip3, &ip4, &port, &rest) != 5
		|| ip1 < 0 || ip1 > 255 || ip2 < 0 || ip2 > 255 || ip3 < 0 || ip3 > 255 || ip4 < 0 || ip4 > 255
		|| port < 1 || port > 65535)
	{
		return FALSE;
	}

	if (strlen(ticket) != TicketSize * 2)
		return FALSE;

	UnsignedByte bytes[TicketSize];
	for (Int i = 0; i < TicketSize; ++i)
	{
		const Int high = hexDigit(ticket[i * 2]);
		const Int low = hexDigit(ticket[i * 2 + 1]);
		if (high < 0 || low < 0)
			return FALSE;
		bytes[i] = (UnsignedByte)(high * 16 + low);
	}
	if (bytes[TicketSlotOffset] >= MAX_SLOTS)
		return FALSE;

	memcpy(s_ticket, bytes, sizeof(s_ticket));
	s_relayIP = ((UnsignedInt)ip1 << 24) | ((UnsignedInt)ip2 << 16) | ((UnsignedInt)ip3 << 8) | (UnsignedInt)ip4;
	s_relayPort = (UnsignedShort)port;
	s_active = TRUE;
	return TRUE;
}

Bool isActive()
{
	return s_active;
}

UnsignedInt getLocalIP()
{
	return BaseIP + s_ticket[TicketSlotOffset] + 1;
}

Channel::Channel()
	: m_open(FALSE)
	, m_socket(0)
	, m_port(0)
	, m_lastJoin(0)
	, m_hasJoined(FALSE)
	, m_bundleLength(0)
	, m_bundleOffset(0)
{
}

void Channel::open(Int socket, UnsignedShort port)
{
	m_open = TRUE;
	m_socket = socket;
	m_port = port;
	m_hasJoined = FALSE;
	m_bundleLength = 0;
	m_bundleOffset = 0;
	m_lastJoin = timeGetTime() - JoinInterval;
	join();
}

// Called before every read and write, so a pause of any length ends with a join before the first message.
void Channel::join()
{
	const UnsignedInt now = timeGetTime();
	if (now - m_lastJoin < (m_hasJoined ? JoinInterval : JoinRetryInterval))
		return;
	m_lastJoin = now;

	// The lobby and the game each have a socket. The channel keeps them apart in the room, otherwise the
	// relay would take the second socket for the same player with a new address.
	unsigned char packet[HeaderSize + TicketSize + 1];
	writeHeader(packet, PACKET_JOIN);
	memcpy(packet + HeaderSize, s_ticket, TicketSize);
	packet[HeaderSize + TicketSize] = (unsigned char)(m_port & 0xff);

	struct sockaddr_in to;
	memset(&to, 0, sizeof(to));
	to.sin_family = AF_INET;
	to.sin_port = htons(s_relayPort);
	to.sin_addr.s_addr = htonl(s_relayIP);
	sendto(m_socket, (const char *)packet, sizeof(packet), 0, (struct sockaddr *)&to, sizeof(to));
}

Int Channel::write(const unsigned char *msg, UnsignedInt len, UnsignedInt ip, UnsignedShort port)
{
	join();

	UnsignedByte slot;
	if (ip == INADDR_BROADCAST)
		slot = SlotEveryone;
	else if (ip > BaseIP && ip <= BaseIP + MAX_SLOTS)
		slot = (UnsignedByte)(ip - BaseIP - 1);
	else
		return (Int)len;	// Not in our room. Lost like any packet to an address that does not exist.

	// The other players only listen on the same port. What goes to another port of ours is the copy of the
	// game announcement for the launcher on this computer: our made up address does not exist in Windows.
	if (port != m_port)
	{
		if (ip == getLocalIP())
		{
			struct sockaddr_in local;
			memset(&local, 0, sizeof(local));
			local.sin_family = AF_INET;
			local.sin_port = htons(port);
			local.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
			sendto(m_socket, (const char *)msg, len, 0, (struct sockaddr *)&local, sizeof(local));
		}
		return (Int)len;
	}

	unsigned char packet[MaxDatagram];
	if (len > sizeof(packet) - DataHeaderSize)
	{
		DEBUG_CRASH(("NetRelay: message of %u bytes is too large", len));
		return (Int)len;
	}
	writeHeader(packet, PACKET_DATA);
	packet[HeaderSize] = slot;
	memcpy(packet + DataHeaderSize, msg, len);

	struct sockaddr_in to;
	memset(&to, 0, sizeof(to));
	to.sin_family = AF_INET;
	to.sin_port = htons(s_relayPort);
	to.sin_addr.s_addr = htonl(s_relayIP);
	const Int sent = sendto(m_socket, (const char *)packet, len + DataHeaderSize, 0, (struct sockaddr *)&to, sizeof(to));
	return sent == SOCKET_ERROR ? SOCKET_ERROR : (Int)len;
}

// Takes the next message out of the pending bundle. Returns 0 if there is none left.
Int Channel::unpack(unsigned char *msg, UnsignedInt len, sockaddr_in *from)
{
	while (m_bundleOffset + BundleEntrySize <= m_bundleLength)
	{
		const unsigned char *entry = m_buffer + m_bundleOffset;
		const Int slot = entry[0];
		const Int size = (entry[1] << 8) | entry[2];
		m_bundleOffset += BundleEntrySize + size;
		if (m_bundleOffset > m_bundleLength)
			break;
		if (slot >= MAX_SLOTS || size == 0 || (UnsignedInt)size > len)
			continue;

		memcpy(msg, entry + BundleEntrySize, size);
		if (from != nullptr)
		{
			memset(from, 0, sizeof(*from));
			from->sin_family = AF_INET;
			from->sin_port = htons(m_port);
			from->sin_addr.s_addr = htonl(BaseIP + slot + 1);
		}
		return size;
	}
	m_bundleLength = 0;
	return 0;
}

Int Channel::read(unsigned char *msg, UnsignedInt len, sockaddr_in *from)
{
	join();

	while (true)
	{
		if (m_bundleLength > 0)
		{
			const Int size = unpack(msg, len, from);
			if (size > 0)
				return size;
		}

		struct sockaddr_in sender;
		int senderSize = sizeof(sender);
		const Int received = recvfrom(m_socket, (char *)m_buffer, sizeof(m_buffer), 0, (struct sockaddr *)&sender, &senderSize);
		if (received == SOCKET_ERROR)
		{
			// Windows reports here that nobody listened to an earlier packet: no launcher on this computer,
			// or the relay is restarting. Neither concerns the messages that wait behind it.
			if (WSAGetLastError() == WSAECONNRESET)
				continue;
			return SOCKET_ERROR;
		}

		// Only the relay may talk to us, whatever else reaches this port is not from a player.
		if (received < HeaderSize || ntohl(sender.sin_addr.s_addr) != s_relayIP || ntohs(sender.sin_port) != s_relayPort
			|| memcmp(m_buffer, "JR1", 3) != 0)
		{
			continue;
		}
		m_hasJoined = TRUE;

		if (m_buffer[3] == PACKET_DATA && received > DataHeaderSize)
		{
			// Turn it into a bundle of one message, in place: the entry header is two bytes longer than
			// the slot alone and fits into the packet header in front of it.
			const Int size = received - DataHeaderSize;
			const unsigned char slot = m_buffer[HeaderSize];
			m_bundleOffset = DataHeaderSize - BundleEntrySize;
			m_buffer[m_bundleOffset] = slot;
			m_buffer[m_bundleOffset + 1] = (unsigned char)(size >> 8);
			m_buffer[m_bundleOffset + 2] = (unsigned char)(size & 0xff);
			m_bundleLength = received;
		}
		else if (m_buffer[3] == PACKET_BUNDLE)
		{
			m_bundleOffset = HeaderSize;
			m_bundleLength = received;
		}
	}
}

} // namespace NetRelay
