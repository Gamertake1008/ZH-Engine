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

#include "LobbyConnection/LobbyConnection.h"

#include <windows.h>
#include <winhttp.h>

static const DWORD PingInterval = 30 * 1000;
static const DWORD SilenceLimit = 75 * 1000;			// two pings without any answer
static const DWORD NetworkTimeout = 10 * 1000;		// for each step of connecting and for sending
static const DWORD FarewellTimeout = 500;					// for sending when the game leaves the lobby
static const DWORD FirstRetry = 2 * 1000;
static const DWORD LongestRetry = 30 * 1000;
static const size_t LargestMessage = 256 * 1024;

///////////////////////////////////////////////////////////////////////////////////////////////////
// WinHTTP in its asynchronous mode, because only there a waiting call can be given up safely by
// closing the handle. All methods run on the thread of the connection, only the callback does not.
///////////////////////////////////////////////////////////////////////////////////////////////////
class WebSocket
{
public:
	enum Result { RESULT_OK, RESULT_FAILED, RESULT_DENIED, RESULT_STOPPED, RESULT_WOKEN, RESULT_TIMEOUT };

	WebSocket(HANDLE stop, HANDLE wake);
	~WebSocket();

	Result connect(const std::string &address, const std::string &authorization);
	Result send(const std::string &message, bool isFarewell = false);	///< A farewell is sent although stop is set.
	Result receive(std::string &message, DWORD timeout);

private:
	/// What the callback gets. Windows uses it until it has reported the handle as closed.
	struct Context
	{
		WebSocket *socket;
		HANDLE closed;
	};

	WebSocket(const WebSocket &);
	WebSocket &operator=(const WebSocket &);

	static void CALLBACK onStatus(HINTERNET handle, DWORD_PTR context, DWORD status, LPVOID info, DWORD infoLength);
	static void closeAndWait(HINTERNET handle, const Context &context);
	Result waitForStep();

	HANDLE m_stop, m_wake;
	HANDLE m_step;						///< A step of connecting is done.
	HANDLE m_sent, m_received;
	Context m_requestContext, m_socketContext;
	HINTERNET m_session, m_connection, m_request, m_socket;
	volatile LONG m_failed;
	bool m_isReceiving;
	WINHTTP_WEB_SOCKET_STATUS m_part;	///< Describes what arrived in m_buffer.
	char m_buffer[8192];
	std::string m_incoming;		///< The parts of a message that arrived so far.
	std::string m_outgoing;		///< Must stay in place until it is sent.
};

WebSocket::WebSocket(HANDLE stop, HANDLE wake)
	: m_stop(stop), m_wake(wake)
	, m_step(CreateEventW(nullptr, FALSE, FALSE, nullptr))
	, m_sent(CreateEventW(nullptr, FALSE, FALSE, nullptr))
	, m_received(CreateEventW(nullptr, FALSE, FALSE, nullptr))
	, m_session(nullptr), m_connection(nullptr), m_request(nullptr), m_socket(nullptr)
	, m_failed(0)
	, m_isReceiving(false)
	, m_part()
{
	m_requestContext.socket = m_socketContext.socket = this;
	m_requestContext.closed = CreateEventW(nullptr, TRUE, FALSE, nullptr);
	m_socketContext.closed = CreateEventW(nullptr, TRUE, FALSE, nullptr);
}

WebSocket::~WebSocket()
{
	closeAndWait(m_socket, m_socketContext);
	closeAndWait(m_request, m_requestContext);
	if (m_connection != nullptr)
		WinHttpCloseHandle(m_connection);
	if (m_session != nullptr)
		WinHttpCloseHandle(m_session);
	const HANDLE events[] = { m_step, m_sent, m_received, m_requestContext.closed, m_socketContext.closed };
	for (HANDLE event : events)
		CloseHandle(event);
}

void WebSocket::closeAndWait(HINTERNET handle, const Context &context)
{
	if (handle != nullptr && WinHttpCloseHandle(handle))
		WaitForSingleObject(context.closed, INFINITE);
}

void CALLBACK WebSocket::onStatus(HINTERNET, DWORD_PTR contextValue, DWORD status, LPVOID info, DWORD)
{
	const Context *context = reinterpret_cast<const Context *>(contextValue);
	if (context == nullptr)
		return;
	WebSocket *socket = context->socket;

	switch (status)
	{
	case WINHTTP_CALLBACK_STATUS_SENDREQUEST_COMPLETE:
	case WINHTTP_CALLBACK_STATUS_HEADERS_AVAILABLE:
		SetEvent(socket->m_step);
		break;
	case WINHTTP_CALLBACK_STATUS_WRITE_COMPLETE:
		SetEvent(socket->m_sent);
		break;
	case WINHTTP_CALLBACK_STATUS_READ_COMPLETE:
		socket->m_part = *static_cast<const WINHTTP_WEB_SOCKET_STATUS *>(info);
		SetEvent(socket->m_received);
		break;
	case WINHTTP_CALLBACK_STATUS_REQUEST_ERROR:
		InterlockedExchange(&socket->m_failed, 1);
		SetEvent(socket->m_step);
		SetEvent(socket->m_sent);
		SetEvent(socket->m_received);
		break;
	case WINHTTP_CALLBACK_STATUS_HANDLE_CLOSING:
		SetEvent(context->closed);	// The last call for this handle, the object may be gone right after.
		break;
	}
}

WebSocket::Result WebSocket::waitForStep()
{
	const HANDLE handles[] = { m_stop, m_step };
	const DWORD result = WaitForMultipleObjects(2, handles, FALSE, 3 * NetworkTimeout);	// Windows gives up earlier
	if (result == WAIT_OBJECT_0)
		return RESULT_STOPPED;
	return result == WAIT_OBJECT_0 + 1 && !m_failed ? RESULT_OK : RESULT_FAILED;
}

WebSocket::Result WebSocket::connect(const std::string &address, const std::string &authorization)
{
	// WinHTTP only knows the addresses of web pages, ws:// becomes http:// and wss:// becomes https://.
	if (address.compare(0, 2, "ws") != 0)
		return RESULT_FAILED;
	const std::string url = "http" + address.substr(2);
	const std::wstring wideUrl(url.begin(), url.end());
	wchar_t host[256], path[1024];
	URL_COMPONENTS parts = {};
	parts.dwStructSize = sizeof(parts);
	parts.lpszHostName = host;
	parts.dwHostNameLength = 256;
	parts.lpszUrlPath = path;
	parts.dwUrlPathLength = 1024;
	if (!WinHttpCrackUrl(wideUrl.c_str(), 0, 0, &parts))
		return RESULT_FAILED;

	m_session = WinHttpOpen(L"Judgement", WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY, WINHTTP_NO_PROXY_NAME, WINHTTP_NO_PROXY_BYPASS, WINHTTP_FLAG_ASYNC);
	if (m_session == nullptr
		|| !WinHttpSetTimeouts(m_session, NetworkTimeout, NetworkTimeout, NetworkTimeout, NetworkTimeout))
	{
		return RESULT_FAILED;
	}
	m_connection = WinHttpConnect(m_session, host, parts.nPort, 0);
	if (m_connection == nullptr)
		return RESULT_FAILED;
	m_request = WinHttpOpenRequest(m_connection, L"GET", path, nullptr, WINHTTP_NO_REFERER, WINHTTP_DEFAULT_ACCEPT_TYPES,
		parts.nScheme == INTERNET_SCHEME_HTTPS ? WINHTTP_FLAG_SECURE : 0);
	if (m_request == nullptr)
		return RESULT_FAILED;

	// Before the callback has its context nobody would report the handle as closed.
	DWORD_PTR context = reinterpret_cast<DWORD_PTR>(&m_requestContext);
	const DWORD wanted = WINHTTP_CALLBACK_FLAG_ALL_COMPLETIONS | WINHTTP_CALLBACK_FLAG_HANDLES;
	if (!WinHttpSetOption(m_request, WINHTTP_OPTION_CONTEXT_VALUE, &context, sizeof(context))
		|| WinHttpSetStatusCallback(m_request, onStatus, wanted, 0) == WINHTTP_INVALID_STATUS_CALLBACK)
	{
		SetEvent(m_requestContext.closed);
		return RESULT_FAILED;
	}

	const std::wstring header = L"Authorization: " + std::wstring(authorization.begin(), authorization.end());
	if (!WinHttpSetOption(m_request, WINHTTP_OPTION_UPGRADE_TO_WEB_SOCKET, nullptr, 0)
		|| !WinHttpAddRequestHeaders(m_request, header.c_str(), static_cast<DWORD>(-1), WINHTTP_ADDREQ_FLAG_ADD)
		|| !WinHttpSendRequest(m_request, WINHTTP_NO_ADDITIONAL_HEADERS, 0, WINHTTP_NO_REQUEST_DATA, 0, 0, context))
	{
		return RESULT_FAILED;
	}
	Result result = waitForStep();
	if (result != RESULT_OK)
		return result;
	if (!WinHttpReceiveResponse(m_request, nullptr))
		return RESULT_FAILED;
	result = waitForStep();
	if (result != RESULT_OK)
		return result;

	DWORD code = 0, size = sizeof(code);
	WinHttpQueryHeaders(m_request, WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER, WINHTTP_HEADER_NAME_BY_INDEX, &code, &size, WINHTTP_NO_HEADER_INDEX);
	if (code == HTTP_STATUS_FORBIDDEN)
		return RESULT_DENIED;
	if (code != HTTP_STATUS_SWITCH_PROTOCOLS)
		return RESULT_FAILED;

	m_socket = WinHttpWebSocketCompleteUpgrade(m_request, reinterpret_cast<DWORD_PTR>(&m_socketContext));
	if (m_socket == nullptr)
		return RESULT_FAILED;
	// Nothing arrives for as long as nothing happens in the lobby. LobbyConnection::talk notices a dead connection.
	DWORD forever = 0;
	WinHttpSetOption(m_socket, WINHTTP_OPTION_RECEIVE_TIMEOUT, &forever, sizeof(forever));
	return RESULT_OK;
}

WebSocket::Result WebSocket::send(const std::string &message, bool isFarewell)
{
	m_outgoing = message;
	if (WinHttpWebSocketSend(m_socket, WINHTTP_WEB_SOCKET_UTF8_MESSAGE_BUFFER_TYPE, &m_outgoing[0], static_cast<DWORD>(m_outgoing.size())) != NO_ERROR)
		return RESULT_FAILED;

	const HANDLE handles[] = { m_sent, m_stop };
	const DWORD result = WaitForMultipleObjects(isFarewell ? 1 : 2, handles, FALSE, isFarewell ? FarewellTimeout : NetworkTimeout);
	if (result == WAIT_OBJECT_0 + 1)
		return WaitForSingleObject(m_sent, FarewellTimeout) == WAIT_OBJECT_0 && !m_failed ? RESULT_OK : RESULT_STOPPED;
	return result == WAIT_OBJECT_0 && !m_failed ? RESULT_OK : RESULT_FAILED;
}

WebSocket::Result WebSocket::receive(std::string &message, DWORD timeout)
{
	while (true)
	{
		// One call stays open for as long as nothing arrives, over any number of calls of this method.
		if (!m_isReceiving)
		{
			if (WinHttpWebSocketReceive(m_socket, m_buffer, sizeof(m_buffer), nullptr, nullptr) != NO_ERROR)
				return RESULT_FAILED;
			m_isReceiving = true;
		}

		const HANDLE handles[] = { m_stop, m_received, m_wake };
		const DWORD result = WaitForMultipleObjects(3, handles, FALSE, timeout);
		if (result == WAIT_OBJECT_0)
			return RESULT_STOPPED;
		if (result == WAIT_OBJECT_0 + 2)
			return RESULT_WOKEN;
		if (result == WAIT_TIMEOUT)
			return RESULT_TIMEOUT;
		if (result != WAIT_OBJECT_0 + 1 || m_failed || m_part.eBufferType == WINHTTP_WEB_SOCKET_CLOSE_BUFFER_TYPE)
			return RESULT_FAILED;

		m_isReceiving = false;
		m_incoming.append(m_buffer, m_part.dwBytesTransferred);
		if (m_incoming.size() > LargestMessage)
			return RESULT_FAILED;
		if (m_part.eBufferType == WINHTTP_WEB_SOCKET_UTF8_MESSAGE_BUFFER_TYPE || m_part.eBufferType == WINHTTP_WEB_SOCKET_BINARY_MESSAGE_BUFFER_TYPE)
		{
			message.swap(m_incoming);
			m_incoming.clear();
			return RESULT_OK;
		}
	}
}

///////////////////////////////////////////////////////////////////////////////////////////////////

LobbyConnection::LobbyConnection(const std::string &address, std::function<std::string()> authorization)
	: m_address(address)
	, m_authorization(authorization)
	, m_connected(false)
	, m_stop(CreateEventW(nullptr, TRUE, FALSE, nullptr))
	, m_wake(CreateEventW(nullptr, FALSE, FALSE, nullptr))
	, m_thread(&LobbyConnection::run, this)
{
}

LobbyConnection::~LobbyConnection()
{
	SetEvent(m_stop);
	m_thread.join();
	CloseHandle(m_stop);
	CloseHandle(m_wake);
}

LobbyConnection::Event LobbyConnection::poll(std::string &message)
{
	std::lock_guard<std::mutex> lock(m_mutex);
	if (m_events.empty())
		return EVENT_NONE;
	const Event event = m_events.front().first;
	message.swap(m_events.front().second);
	m_events.pop_front();
	return event;
}

void LobbyConnection::send(const std::string &message)
{
	{
		std::lock_guard<std::mutex> lock(m_mutex);
		if (!m_connected)
			return;
		m_outgoing.push_back(message);
	}
	SetEvent(m_wake);
}

void LobbyConnection::report(Event event, const std::string &message)
{
	std::lock_guard<std::mutex> lock(m_mutex);
	if (event != EVENT_MESSAGE)
	{
		m_connected = event == EVENT_CONNECTED;
		m_outgoing.clear();
	}
	m_events.push_back(std::make_pair(event, message));
}

bool LobbyConnection::takeOutgoing(std::string &message)
{
	std::lock_guard<std::mutex> lock(m_mutex);
	if (m_outgoing.empty())
		return false;
	message.swap(m_outgoing.front());
	m_outgoing.pop_front();
	return true;
}

// Returns when the connection broke or the game wants to end it.
void LobbyConnection::talk(WebSocket &socket)
{
	DWORD lastPing = GetTickCount();
	DWORD lastHeard = lastPing;
	std::string message;
	while (GetTickCount() - lastHeard < SilenceLimit)
	{
		while (takeOutgoing(message))
		{
			if (socket.send(message) == WebSocket::RESULT_FAILED)
				return;
		}

		const DWORD sincePing = GetTickCount() - lastPing;
		if (sincePing >= PingInterval)
		{
			lastPing = GetTickCount();
			if (socket.send("ping") != WebSocket::RESULT_OK)
				return;
			continue;
		}

		switch (socket.receive(message, PingInterval - sincePing))
		{
		case WebSocket::RESULT_OK:
			lastHeard = GetTickCount();
			if (message != "pong")
				report(EVENT_MESSAGE, message);
			break;
		case WebSocket::RESULT_STOPPED:
			while (takeOutgoing(message) && socket.send(message, true) == WebSocket::RESULT_OK) {}
			return;
		case WebSocket::RESULT_FAILED:
			return;
		default:
			break;
		}
	}
}

void LobbyConnection::run()
{
	DWORD retry = FirstRetry;
	while (true)
	{
		{
			WebSocket socket(m_stop, m_wake);
			const WebSocket::Result result = socket.connect(m_address, m_authorization());
			if (result == WebSocket::RESULT_OK)
			{
				report(EVENT_CONNECTED);
				talk(socket);
				retry = FirstRetry;
			}
			report(result == WebSocket::RESULT_DENIED ? EVENT_DENIED : EVENT_LOST);
		}
		if (WaitForSingleObject(m_stop, retry) != WAIT_TIMEOUT)
			return;
		retry = retry < LongestRetry / 2 ? retry * 2 : LongestRetry;
	}
}
