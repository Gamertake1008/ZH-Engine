// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: downloading with WinHTTP.

#include "Http.h"

#include "Text.h"
#include "WinCommon.h"

#include <winhttp.h>

#include <vector>

namespace zhl
{

namespace
{

bool startsWith(const std::string &text, const char *prefix)
{
	return text.compare(0, std::char_traits<char>::length(prefix), prefix) == 0;
}

class Handle
{
public:
	explicit Handle(HINTERNET handle = nullptr) : m_handle(handle) {}
	~Handle()
	{
		if (m_handle)
			WinHttpCloseHandle(m_handle);
	}
	Handle(const Handle &) = delete;
	Handle &operator=(const Handle &) = delete;
	HINTERNET get() const { return m_handle; }
	explicit operator bool() const { return m_handle != nullptr; }

private:
	HINTERNET m_handle;
};

} // namespace

bool isAllowedUrl(const std::string &url)
{
	if (startsWith(url, "https://"))
		return url.size() > 8;
	return startsWith(url, "http://127.0.0.1:") || startsWith(url, "http://127.0.0.1/")
		|| startsWith(url, "http://localhost:") || startsWith(url, "http://localhost/");
}

WinHttpFetcher::WinHttpFetcher(const std::atomic<bool> *cancel) : m_cancel(cancel)
{
	// No identifying user agent: the same text for everybody.
	m_session = WinHttpOpen(L"ZHLauncher", WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY, WINHTTP_NO_PROXY_NAME,
		WINHTTP_NO_PROXY_BYPASS, 0);
	if (m_session)
	{
		DWORD protocols = WINHTTP_FLAG_SECURE_PROTOCOL_TLS1_2 | WINHTTP_FLAG_SECURE_PROTOCOL_TLS1_3;
		if (!WinHttpSetOption(m_session, WINHTTP_OPTION_SECURE_PROTOCOLS, &protocols, sizeof(protocols)))
		{
			// Windows 10 before 1903 knows no TLS 1.3 flag.
			protocols = WINHTTP_FLAG_SECURE_PROTOCOL_TLS1_2;
			WinHttpSetOption(m_session, WINHTTP_OPTION_SECURE_PROTOCOLS, &protocols, sizeof(protocols));
		}
		DWORD redirect = WINHTTP_OPTION_REDIRECT_POLICY_DISALLOW_HTTPS_TO_HTTP;
		WinHttpSetOption(m_session, WINHTTP_OPTION_REDIRECT_POLICY, &redirect, sizeof(redirect));
		DWORD noCookies = WINHTTP_DISABLE_COOKIES;
		WinHttpSetOption(m_session, WINHTTP_OPTION_DISABLE_FEATURE, &noCookies, sizeof(noCookies));
		WinHttpSetTimeouts(m_session, 15000, 15000, 30000, 30000);
	}
}

WinHttpFetcher::~WinHttpFetcher()
{
	if (m_session)
		WinHttpCloseHandle(m_session);
}

bool WinHttpFetcher::fetch(const std::string &url, std::uint64_t maxBytes,
	const std::function<bool(const char *, std::size_t)> &sink, const ProgressFn &progress, std::string &error)
{
	if (!m_session)
	{
		error = "WinHTTP is not available";
		return false;
	}
	if (!isAllowedUrl(url))
	{
		error = "address not allowed (only https): " + url;
		return false;
	}
	std::wstring wideUrl = fromUtf8(url);
	URL_COMPONENTS parts{};
	parts.dwStructSize = sizeof(parts);
	wchar_t host[256] = {};
	std::vector<wchar_t> path(wideUrl.size() + 1);
	parts.lpszHostName = host;
	parts.dwHostNameLength = static_cast<DWORD>(std::size(host));
	parts.lpszUrlPath = path.data();
	parts.dwUrlPathLength = static_cast<DWORD>(path.size());
	if (!WinHttpCrackUrl(wideUrl.c_str(), 0, 0, &parts))
	{
		error = "invalid address: " + url;
		return false;
	}

	// The prefix check above can be fooled ("http://127.0.0.1:1@elsewhere"): check what WinHTTP parsed.
	const bool plainHttp = parts.nScheme != INTERNET_SCHEME_HTTPS;
	if (plainHttp && _wcsicmp(host, L"127.0.0.1") != 0 && _wcsicmp(host, L"localhost") != 0)
	{
		error = "address not allowed (only https): " + url;
		return false;
	}

	Handle connection(WinHttpConnect(static_cast<HINTERNET>(m_session), host, parts.nPort, 0));
	if (!connection)
	{
		error = "cannot connect (" + std::to_string(GetLastError()) + ")";
		return false;
	}
	const DWORD flags = parts.nScheme == INTERNET_SCHEME_HTTPS ? WINHTTP_FLAG_SECURE : 0;
	Handle request(WinHttpOpenRequest(connection.get(), L"GET", path.data(), nullptr, WINHTTP_NO_REFERER,
		WINHTTP_DEFAULT_ACCEPT_TYPES, flags));
	if (!request)
	{
		error = "cannot open the request (" + std::to_string(GetLastError()) + ")";
		return false;
	}
	if (plainHttp)
	{
		// A local test server has no reason to send us anywhere else.
		DWORD never = WINHTTP_OPTION_REDIRECT_POLICY_NEVER;
		WinHttpSetOption(request.get(), WINHTTP_OPTION_REDIRECT_POLICY, &never, sizeof(never));
	}
	if (!WinHttpSendRequest(request.get(), WINHTTP_NO_ADDITIONAL_HEADERS, 0, WINHTTP_NO_REQUEST_DATA, 0, 0, 0)
		|| !WinHttpReceiveResponse(request.get(), nullptr))
	{
		error = "no answer from the server (" + std::to_string(GetLastError()) + ")";
		return false;
	}
	DWORD status = 0;
	DWORD size = sizeof(status);
	WinHttpQueryHeaders(request.get(), WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER, WINHTTP_HEADER_NAME_BY_INDEX,
		&status, &size, WINHTTP_NO_HEADER_INDEX);
	if (status != 200)
	{
		error = "server answered " + std::to_string(status) + " for " + url;
		return false;
	}

	std::vector<char> buffer(64 * 1024);
	std::uint64_t total = 0;
	for (;;)
	{
		if (m_cancel && m_cancel->load())
		{
			error = "cancelled";
			return false;
		}
		DWORD read = 0;
		if (!WinHttpReadData(request.get(), buffer.data(), static_cast<DWORD>(buffer.size()), &read))
		{
			error = "connection lost (" + std::to_string(GetLastError()) + ")";
			return false;
		}
		if (read == 0)
			return true;
		total += read;
		if (total > maxBytes)
		{
			error = "the server sent more than expected";
			return false;
		}
		if (!sink(buffer.data(), read))
		{
			error = "cannot write the download";
			return false;
		}
		if (progress)
			progress(total);
	}
}

bool WinHttpFetcher::fetchText(const std::string &url, std::size_t maxBytes, std::string &text, std::string &error)
{
	std::string result;
	if (!fetch(url, maxBytes, [&](const char *data, std::size_t size) {
			result.append(data, size);
			return true;
		}, nullptr, error))
		return false;
	text = std::move(result);
	return true;
}

bool WinHttpFetcher::fetchFile(const std::string &url, const std::filesystem::path &file, std::uint64_t maxBytes,
	const ProgressFn &progress, std::string &error)
{
	HANDLE handle = CreateFileW(file.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
	if (handle == INVALID_HANDLE_VALUE)
	{
		error = "cannot create " + toUtf8(file.wstring());
		return false;
	}
	const bool ok = fetch(url, maxBytes, [&](const char *data, std::size_t size) {
		DWORD written = 0;
		return WriteFile(handle, data, static_cast<DWORD>(size), &written, nullptr) && written == size;
	}, progress, error);
	const bool flushed = FlushFileBuffers(handle) != 0;
	CloseHandle(handle);
	if (ok && !flushed)
	{
		error = "cannot write " + toUtf8(file.wstring());
		return false;
	}
	return ok;
}

} // namespace zhl
