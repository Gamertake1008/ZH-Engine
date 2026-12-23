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
static const UnsignedInt JoinRetryInterval = 100;	// until the relay has answered

// The lobby sends each message once and never asks whether it arrived. On a local network that is enough. On the
// internet a lost "the game starts" left a player behind in the room. So the relay channel of the lobby sends every
// message several times, and the receiver hands out each one once and in the order they were sent.
// The running game has its own acks (Connection.cpp).
static const UnsignedInt RepeatTimes[] = { 100, 200, 400 };	// after the first time
static const UnsignedInt GapTimeout = 1000;			// Go on without a message of which no copy arrived.
static const UnsignedInt FirstNumbers = 16;			// A stream that begins with one of these may have lost its start.
static const size_t MostStored = 256;						// for each stream
static const Int TrailerSize = 4 + 4 + 1;				// stream id, number, meant for everyone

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

void deactivate()
{
	s_active = FALSE;
}

Bool isActive()
{
	return s_active;
}

UnsignedInt getLocalIP()
{
	return getSlotIP(s_ticket[TicketSlotOffset]);
}

UnsignedInt getSlotIP(Int slot)
{
	return BaseIP + slot + 1;
}

Channel::Channel()
	: m_open(FALSE)
	, m_socket(0)
	, m_port(0)
	, m_lastJoin(0)
	, m_hasJoined(FALSE)
	, m_isRepeating(FALSE)
	, m_streamId(0)
	, m_nextNumber()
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
	m_isRepeating = port != NETWORK_BASE_PORT_NUMBER;
	LARGE_INTEGER counter;
	QueryPerformanceCounter(&counter);
	m_streamId = counter.LowPart;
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

	sendToRelay(packet, sizeof(packet));
}

Int Channel::sendToRelay(const void *packet, Int size) const
{
	struct sockaddr_in to;
	memset(&to, 0, sizeof(to));
	to.sin_family = AF_INET;
	to.sin_port = htons(s_relayPort);
	to.sin_addr.s_addr = htonl(s_relayIP);
	return sendto(m_socket, (const char *)packet, size, 0, (struct sockaddr *)&to, sizeof(to));
}

Bool Channel::repeat()
{
	const UnsignedInt now = timeGetTime();
	for (size_t i = 0; i < m_repeats.size();)
	{
		Repeat &message = m_repeats[i];
		if (now - message.firstSent >= RepeatTimes[message.sendCount - 1])
		{
			sendToRelay(message.packet.data(), (Int)message.packet.size());
			if (++message.sendCount > ARRAY_SIZE(RepeatTimes))
			{
				m_repeats.erase(m_repeats.begin() + i);
				continue;
			}
		}
		++i;
	}
	return !m_repeats.empty();
}

Int Channel::write(const unsigned char *msg, UnsignedInt len, UnsignedInt ip, UnsignedShort port)
{
	join();
	repeat();

	UnsignedByte slot;
	if (ip == INADDR_BROADCAST)
		slot = SlotEveryone;
	else if (ip > BaseIP && ip <= BaseIP + MAX_SLOTS)
		slot = (UnsignedByte)(ip - BaseIP - 1);
	else
		return (Int)len;	// Not in our room. Lost like any packet to an address that does not exist.

	// The other players only listen on the same port. What goes to another one is the copy of the game
	// announcement for the launcher, and its list is for games on the local network.
	if (port != m_port)
		return (Int)len;

	unsigned char packet[MaxDatagram];
	if (len > sizeof(packet) - DataHeaderSize - TrailerSize)
	{
		DEBUG_CRASH(("NetRelay: message of %u bytes is too large", len));
		return (Int)len;
	}
	writeHeader(packet, PACKET_DATA);
	packet[HeaderSize] = slot;
	memcpy(packet + DataHeaderSize, msg, len);
	Int size = DataHeaderSize + len;

	if (m_isRepeating)
	{
		const Bool isForEveryone = slot == SlotEveryone;
		const UnsignedInt number = m_nextNumber[isForEveryone ? MAX_SLOTS : slot];
		memcpy(packet + size, &m_streamId, 4);
		memcpy(packet + size + 4, &number, 4);
		packet[size + 8] = isForEveryone ? 1 : 0;
		size += TrailerSize;
	}

	if (sendToRelay(packet, size) == SOCKET_ERROR)
		return SOCKET_ERROR;	// The caller tries again.

	if (m_isRepeating)
	{
		++m_nextNumber[slot == SlotEveryone ? MAX_SLOTS : slot];
		Repeat message;
		message.packet.assign((const char *)packet, size);
		message.firstSent = timeGetTime();
		message.sendCount = 1;
		m_repeats.push_back(message);
	}
	return (Int)len;
}

static void setSender(sockaddr_in *from, Int slot, UnsignedShort port)
{
	if (from == nullptr)
		return;
	memset(from, 0, sizeof(*from));
	from->sin_family = AF_INET;
	from->sin_port = htons(port);
	from->sin_addr.s_addr = htonl(getSlotIP(slot));
}

// Keeps a message of the lobby until its turn, unless it is a copy of one we already had.
void Channel::store(Int slot, const unsigned char *msg, Int size)
{
	size -= TrailerSize;
	if (size <= 0)
		return;
	UnsignedInt id, number;
	memcpy(&id, msg + size, 4);
	memcpy(&number, msg + size + 4, 4);
	Stream &stream = m_streams[slot][msg[size + 8] != 0 ? 1 : 0];
	if (stream.id != id)
	{
		stream.messages.clear();
		stream.id = id;
		stream.next = number < FirstNumbers ? 0 : number;	// We may have come into the room long after the player.
	}
	if (number < stream.next || stream.messages.size() >= MostStored)
		return;
	if (stream.messages.empty())
		stream.gapSince = timeGetTime();
	stream.messages.insert(std::make_pair(number, std::string((const char *)msg, size)));
}

// Hands out the next message of the lobby whose turn it is. Returns 0 if there is none.
Int Channel::takeStored(unsigned char *msg, UnsignedInt len, Int &slot)
{
	const UnsignedInt now = timeGetTime();
	for (slot = 0; slot < MAX_SLOTS; ++slot)
	{
		for (Int i = 0; i < StreamsPerSlot; ++i)
		{
			Stream &stream = m_streams[slot][i];
			while (!stream.messages.empty())
			{
				std::map<UnsignedInt, std::string>::iterator first = stream.messages.begin();
				if (first->first != stream.next && now - stream.gapSince < GapTimeout)
					break;
				const std::string message = first->second;
				stream.next = first->first + 1;
				stream.gapSince = now;
				stream.messages.erase(first);
				if (message.size() > len)
					continue;
				memcpy(msg, message.data(), message.size());
				return (Int)message.size();
			}
		}
	}
	return 0;
}

// Takes the next message out of the pending bundle. Returns 0 if there is none left.
Int Channel::unpack(unsigned char *msg, UnsignedInt len, Int &slot)
{
	while (m_bundleOffset + BundleEntrySize <= m_bundleLength)
	{
		const unsigned char *entry = m_buffer + m_bundleOffset;
		slot = entry[0];
		const Int size = (entry[1] << 8) | entry[2];
		m_bundleOffset += BundleEntrySize + size;
		if (m_bundleOffset > m_bundleLength)
			break;
		if (slot >= MAX_SLOTS || size == 0 || (!m_isRepeating && (UnsignedInt)size > len))
			continue;

		if (m_isRepeating)
		{
			store(slot, entry + BundleEntrySize, size);
			continue;
		}
		memcpy(msg, entry + BundleEntrySize, size);
		return size;
	}
	m_bundleLength = 0;
	return 0;
}

Int Channel::read(unsigned char *msg, UnsignedInt len, sockaddr_in *from)
{
	join();
	repeat();

	while (true)
	{
		Int slot = 0;
		Int size = 0;
		if (m_bundleLength > 0)
			size = unpack(msg, len, slot);
		if (size == 0 && m_isRepeating)
			size = takeStored(msg, len, slot);
		if (size > 0)
		{
			setSender(from, slot, m_port);
			return size;
		}

		struct sockaddr_in sender;
		int senderSize = sizeof(sender);
		const Int received = recvfrom(m_socket, (char *)m_buffer, sizeof(m_buffer), 0, (struct sockaddr *)&sender, &senderSize);
		if (received == SOCKET_ERROR)
		{
			// Windows reports here that nobody listened to an earlier packet, for example because the relay
			// restarts. That does not concern the messages that wait behind it.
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
