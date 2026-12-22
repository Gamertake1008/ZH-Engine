// Judgement: the research window. Shows the ResearchTree of the local player (Common/Science.h): milestones on the left,
// one tab for the start page and one for each doctrine, the tree in the middle and the description below.
#pragma once

namespace ResearchWindow
{
	Bool isAvailable();		///< the local player researches, so this window replaces the one with the ranks
	void show();
	void hide();
	Bool isVisible();
	void destroy();			///< at the end of a game
	Int getProgress();		///< percent to the closest milestone, for the bar next to the star
}
