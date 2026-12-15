// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: downloading. Only HTTPS, except plain HTTP to this PC (127.0.0.1 / localhost)
// for local tests. Nothing is sent but the request for the file: no cookies, no IDs, no telemetry.
// Whatever is downloaded is checked against the signed manifest before it is used.

#pragma once

#include <atomic>
#include <cstdint>
#include <filesystem>
#include <functional>
#include <string>

namespace zhl
{

// Called with the bytes received so far for the current file.
using ProgressFn = std::function<void(std::uint64_t received)>;

class Fetcher
{
public:
	virtual ~Fetcher() = default;

	// Downloads a small text (a pointer or a manifest) into memory, at most maxBytes.
	virtual bool fetchText(const std::string &url, std::size_t maxBytes, std::string &text, std::string &error) = 0;

	// Downloads into a file. Fails if the body is larger than maxBytes. The file may be left
	// incomplete on failure; the caller writes to a temporary name and checks the hash.
	virtual bool fetchFile(const std::string &url, const std::filesystem::path &file, std::uint64_t maxBytes,
		const ProgressFn &progress, std::string &error) = 0;
};

// True for https:// URLs, and for http:// URLs to 127.0.0.1 or localhost.
bool isAllowedUrl(const std::string &url);

class WinHttpFetcher : public Fetcher
{
public:
	explicit WinHttpFetcher(const std::atomic<bool> *cancel = nullptr);
	~WinHttpFetcher() override;
	WinHttpFetcher(const WinHttpFetcher &) = delete;
	WinHttpFetcher &operator=(const WinHttpFetcher &) = delete;

	bool fetchText(const std::string &url, std::size_t maxBytes, std::string &text, std::string &error) override;
	bool fetchFile(const std::string &url, const std::filesystem::path &file, std::uint64_t maxBytes,
		const ProgressFn &progress, std::string &error) override;

private:
	// Streams the body to sink; sink returns false to stop.
	bool fetch(const std::string &url, std::uint64_t maxBytes, const std::function<bool(const char *, std::size_t)> &sink,
		const ProgressFn &progress, std::string &error);

	void *m_session = nullptr;
	const std::atomic<bool> *m_cancel;
};

} // namespace zhl
