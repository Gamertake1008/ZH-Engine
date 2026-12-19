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

// TheSuperHackers @performance Judgement 19/12/2026 A small pool of worker threads for client work that
// splits into independent pieces, such as updating particles. The pieces must not touch the game logic,
// the memory pools or anything another piece writes. The calling thread works on the pieces too and
// returns once all pieces are done, so the work keeps its place in the frame.

#pragma once

namespace ParallelFor
{
	typedef void (*Function)(unsigned index, void* context);

	/// Sets the number of worker threads besides the calling thread: 0 runs everything on the
	/// calling thread, a negative number takes one less than the number of processor cores (at most 7).
	void setWorkerCount(int count);

	/// The number of worker threads besides the calling thread.
	int getWorkerCount();

	/// Calls function(index, context) for every index in [0, count), spread over the worker threads and
	/// the calling thread. Returns when all calls are done. Below minParallelCount, all calls run on the calling thread.
	void run(unsigned count, Function function, void* context, unsigned minParallelCount = 2);

	/// Stops the worker threads.
	void shutdown();

	template <typename Callable>
	void forEach(unsigned count, Callable& callable, unsigned minParallelCount = 2)
	{
		struct Call
		{
			static void invoke(unsigned index, void* context) { (*static_cast<Callable*>(context))(index); }
		};
		run(count, &Call::invoke, &callable, minParallelCount);
	}
}
