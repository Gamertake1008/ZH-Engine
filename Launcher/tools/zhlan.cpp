// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: lists the network games of the local network for a while, like the
// launcher's list does. For checking the network search without the window.
//   zhlan [seconds]

#include "../core/Lan.h"
#include "../core/Text.h"

#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <thread>

int main(int argc, char **argv)
{
	const int seconds = argc > 1 ? std::atoi(argv[1]) : 25;
	zhl::LanBrowser browser;
	std::string error;
	if (!browser.start(error))
	{
		std::printf("cannot listen: %s\n", error.c_str());
		return 1;
	}
	std::uint64_t seen = 0;
	const auto end = std::chrono::steady_clock::now() + std::chrono::seconds(seconds);
	while (std::chrono::steady_clock::now() < end)
	{
		if (browser.changes() != seen)
		{
			seen = browser.changes();
			for (const zhl::LanGame &game : browser.games())
			{
				std::string players;
				for (const std::string &player : game.players)
					players += (players.empty() ? "" : ", ") + player;
				std::printf("%s  \"%s\" (host %s)  map \"%s\"  players [%s]  computers %d  open %d%s%s\n",
					zhl::formatIPv4(game.hostAddress).c_str(), zhl::toUtf8(game.name).c_str(),
					zhl::toUtf8(game.hostPlayer).c_str(), game.map.c_str(), players.c_str(), game.computers,
					game.openSlots, game.inProgress ? "  started" : "", game.directConnect ? "  direct" : "");
			}
			std::fflush(stdout);
		}
		std::this_thread::sleep_for(std::chrono::milliseconds(200));
	}
	return 0;
}
