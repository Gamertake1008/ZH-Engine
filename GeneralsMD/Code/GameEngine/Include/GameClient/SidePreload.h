/*
**	Judgement: everything the player is building, at the top of the screen.
*/

#pragma once

#include <set>
#include <vector>

class CommandSet;
class Player;
class ThingTemplate;

// TheSuperHackers @performance Judgement 25/12/2026 Loads the models of everything that the players of a match
// can build, on the load screen, instead of when the first one of a kind appears. It follows the
// command bars: from the first building and the first units to all that they can make, and on from there.
// Only assets are loaded; no object is made and nothing of the game logic changes.
class SidePreload
{
public:
	SidePreload();
	Bool loadNext();	///< loads the next thing; FALSE if there is none

private:
	void addPlayer( const Player *player );
	void addThing( const ThingTemplate *thing );
	void addThing( const AsciiString& name );
	void addCommandSet( const AsciiString& name );

	std::vector<const ThingTemplate *> m_things;	///< all found so far, own side first
	std::set<const ThingTemplate *> m_known;
	std::set<const CommandSet *> m_knownSets;
	size_t m_next;
	Bool m_night;
	Bool m_snowy;
};
