/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2025 TheSuperHackers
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

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/ParallelFor.h"

#include <atomic>
#include <condition_variable>
#include <mutex>
#include <thread>
#include <vector>

namespace
{
	const int MaxWorkers = 7;

	struct Pool
	{
		std::mutex mutex;
		std::condition_variable wake;
		std::vector<std::thread> threads;
		bool quit = false;

		// the current job
		unsigned generation = 0;
		ParallelFor::Function function = nullptr;
		void* context = nullptr;
		unsigned count = 0;
		std::atomic<unsigned> next{ 0 };
		std::atomic<int> busy{ 0 };

		~Pool() { stop(); }

		void work()
		{
			for (;;)
			{
				const unsigned index = next.fetch_add(1, std::memory_order_relaxed);
				if (index >= count)
					break;
				function(index, context);
			}
		}

		void loop()
		{
			unsigned seen = 0;
			for (;;)
			{
				{
					std::unique_lock<std::mutex> lock(mutex);
					wake.wait(lock, [&] { return quit || generation != seen; });
					if (quit)
						return;
					seen = generation;
				}
				work();
				busy.fetch_sub(1, std::memory_order_acq_rel);
			}
		}

		void start(int workers)
		{
			for (int i = 0; i < workers; ++i)
				threads.emplace_back([this] { loop(); });
		}

		void stop()
		{
			{
				std::lock_guard<std::mutex> lock(mutex);
				quit = true;
			}
			wake.notify_all();
			for (std::thread& thread : threads)
				thread.join();
			threads.clear();
			quit = false;
		}
	};

	Pool* s_pool = nullptr;
	int s_workerCount = -1; // not yet decided

	int defaultWorkerCount()
	{
		const unsigned cores = std::thread::hardware_concurrency();
		int workers = cores > 1 ? (int)cores - 1 : 0;
		return workers < MaxWorkers ? workers : MaxWorkers;
	}
}

void ParallelFor::setWorkerCount(int count)
{
	shutdown();
	if (count < 0)
		count = defaultWorkerCount();
	s_workerCount = count < MaxWorkers ? count : MaxWorkers;
}

int ParallelFor::getWorkerCount()
{
	if (s_workerCount < 0)
		s_workerCount = defaultWorkerCount();
	return s_workerCount;
}

void ParallelFor::run(unsigned count, Function function, void* context, unsigned minParallelCount)
{
	const int workers = getWorkerCount();
	if (workers == 0 || count < minParallelCount || count < 2)
	{
		for (unsigned i = 0; i < count; ++i)
			function(i, context);
		return;
	}

	if (s_pool == nullptr)
	{
		s_pool = new Pool;
		s_pool->start(workers);
	}

	Pool& pool = *s_pool;
	{
		std::lock_guard<std::mutex> lock(pool.mutex);
		pool.function = function;
		pool.context = context;
		pool.count = count;
		pool.next.store(0, std::memory_order_relaxed);
		pool.busy.store(workers, std::memory_order_relaxed);
		++pool.generation;
	}
	pool.wake.notify_all();

	pool.work();

	// wait for the workers to leave the job: they may still be on their last piece
	while (pool.busy.load(std::memory_order_acquire) != 0)
		std::this_thread::yield();
}

void ParallelFor::shutdown()
{
	if (s_pool != nullptr)
	{
		s_pool->stop();
		delete s_pool;
		s_pool = nullptr;
	}
}
