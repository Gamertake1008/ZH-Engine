// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: runs updateToLatest on a worker thread so that the window stays responsive.

#pragma once

#include "../core/Update.h"
#include "../core/WinCommon.h"

#include <atomic>
#include <mutex>
#include <thread>

class Updater
{
public:
	enum class Phase
	{
		Idle,
		Running,
		Done,
	};

	struct Snapshot
	{
		Phase phase = Phase::Idle;
		zhl::UpdateProgress progress;
		zhl::UpdateResult result = zhl::UpdateResult::NoSource;
		std::uint64_t installedBuild = 0;
		std::string error;
	};

	~Updater() { cancelAndWait(); }

	// Starts a check (and install) unless one is running. The window gets WM_NULL on every change.
	void start(const std::filesystem::path &root, const zhl::KeyBlob &publicKey, const zhl::UpdateSource &source, HWND window)
	{
		if (running())
			return;
		if (m_thread.joinable())
			m_thread.join();
		m_cancel = false;
		{
			std::lock_guard<std::mutex> lock(m_mutex);
			m_snapshot = Snapshot();
			m_snapshot.phase = Phase::Running;
		}
		m_thread = std::thread([this, root, publicKey, source, window]() {
			zhl::WinHttpFetcher fetcher(&m_cancel);
			std::uint64_t installed = 0;
			std::string error;
			const zhl::UpdateResult result = zhl::updateToLatest(fetcher, root, publicKey, source,
				[this, window](const zhl::UpdateProgress &progress) {
					{
						std::lock_guard<std::mutex> lock(m_mutex);
						m_snapshot.progress = progress;
					}
					PostMessageW(window, WM_NULL, 0, 0);
				},
				&m_cancel, installed, error);
			{
				std::lock_guard<std::mutex> lock(m_mutex);
				m_snapshot.phase = Phase::Done;
				m_snapshot.result = result;
				m_snapshot.installedBuild = installed;
				m_snapshot.error = error;
			}
			PostMessageW(window, WM_NULL, 0, 0);
		});
	}

	bool running() const
	{
		std::lock_guard<std::mutex> lock(m_mutex);
		return m_snapshot.phase == Phase::Running;
	}

	Snapshot snapshot() const
	{
		std::lock_guard<std::mutex> lock(m_mutex);
		return m_snapshot;
	}

	// Takes the finished result once (Done -> Idle), so the window reacts to it only one time.
	bool takeFinished(Snapshot &finished)
	{
		std::lock_guard<std::mutex> lock(m_mutex);
		if (m_snapshot.phase != Phase::Done)
			return false;
		finished = m_snapshot;
		m_snapshot.phase = Phase::Idle;
		return true;
	}

	void cancelAndWait()
	{
		m_cancel = true;
		if (m_thread.joinable())
			m_thread.join();
	}

private:
	mutable std::mutex m_mutex;
	Snapshot m_snapshot;
	std::atomic<bool> m_cancel{false};
	std::thread m_thread;
};
