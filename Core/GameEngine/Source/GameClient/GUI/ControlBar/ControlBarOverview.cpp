/*
**	Judgement: everything the player is building, at the top of the screen.
*/

// FILE: ControlBarOverview.cpp ///////////////////////////////////////////////////////////////////
// Judgement 25/12/2026: one tile for every building that produces something and for every building under construction, with
// picture, time left and the length of its queue. A click selects the building, a second click shows it.
// Only display and the usual selection messages, nothing of the game logic is touched.
///////////////////////////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include <algorithm>

#include "Common/BuildAssistant.h"
#include "Common/MessageStream.h"
#include "Common/NameKeyGenerator.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/ThingTemplate.h"
#include "Common/Upgrade.h"
#include "GameClient/ControlBar.h"
#include "GameClient/Display.h"
#include "GameClient/Drawable.h"
#include "GameClient/GameText.h"
#include "GameClient/GameWindow.h"
#include "GameClient/GameWindowManager.h"
#include "GameClient/InGameUI.h"
#include "GameClient/Mouse.h"
#include "GameClient/UIStyle.h"
#include "GameClient/View.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include "GameLogic/Object.h"

namespace
{
	enum { MAX_BUILDS = 8, REFRESH_FRAMES = LOGICFRAMES_PER_SECOND / 6 };

	struct Build
	{
		ObjectID building;
		const Image *picture;
		UnicodeString name;
		Int percent;
		Int seconds;		///< 0: unknown (a building site)
		Int queue;			///< how many wait or are built here
	};

	std::vector<Build> s_builds;
	Int s_more = 0;					///< how many did not get a tile
	UnsignedInt s_nextRefresh = 0;

	void addBuild( Object *obj, void *userData )
	{
		std::vector<Build>& builds = *(std::vector<Build> *)userData;
		if (obj == nullptr || obj->isEffectivelyDead() || obj->getStatusBits().test( OBJECT_STATUS_SOLD ))
			return;
		Build b;
		b.building = obj->getID();
		b.seconds = 0;
		b.queue = 1;
		if (obj->getStatusBits().test( OBJECT_STATUS_UNDER_CONSTRUCTION ))
		{
			b.picture = obj->getTemplate()->getButtonImage();
			b.name = obj->getTemplate()->getDisplayName();
			b.percent = REAL_TO_INT( obj->getConstructionPercent() );
			builds.push_back( b );
			return;
		}
		const ProductionUpdateInterface *factory = obj->getProductionUpdateInterface();
		const ProductionEntry *entry = factory ? factory->firstProduction() : nullptr;
		if (entry == nullptr)
			return;
		Player *owner = obj->getControllingPlayer();
		Int frames = 0;
		if (entry->getProductionType() == PRODUCTION_UNIT && entry->getProductionObject())
		{
			b.picture = entry->getProductionObject()->getButtonImage();
			b.name = entry->getProductionObject()->getDisplayName();
			frames = entry->getProductionObject()->calcTimeToBuild( owner );
		}
		else if (entry->getProductionUpgrade())
		{
			b.picture = entry->getProductionUpgrade()->getButtonImage();
			b.name = TheGameText->fetch( entry->getProductionUpgrade()->getDisplayNameLabel() );
			frames = entry->getProductionUpgrade()->calcTimeToBuild( owner );
		}
		else
			return;
		b.percent = REAL_TO_INT( entry->getPercentComplete() );
		b.seconds = MAX( 1, REAL_TO_INT_CEIL( frames * (1.0f - entry->getPercentComplete() / 100.0f) / LOGICFRAMES_PER_SECOND ) );
		b.queue = factory->getProductionCount();
		builds.push_back( b );
	}

	/// the oldest building first, so that the tiles keep their places
	Bool olderBuilding( const Build& a, const Build& b )
	{
		return a.building < b.building;
	}

	Int tileHeight()
	{
		return TheDisplay->getHeight() * 28 / 600;
	}

	Int tileWidth()
	{
		return tileHeight() * 4 / 3;
	}

	const Build *findBuildAt( GameWindow *window, UnsignedInt mouse )
	{
		ICoord2D pos;
		window->winGetScreenPosition( &pos.x, &pos.y );
		const Int x = (Int)LOLONGTOSHORT( mouse ) - pos.x, i = x < 0 ? -1 : x / tileWidth();
		return i >= 0 && i < (Int)s_builds.size() ? &s_builds[i] : nullptr;
	}
}

//-------------------------------------------------------------------------------------------------
void ControlBar::createBuildWindow()
{
	s_builds.clear();
	m_buildWindow = TheWindowManager->winCreate( nullptr, WIN_STATUS_ENABLED | WIN_STATUS_BELOW | WIN_STATUS_HIDDEN | WIN_STATUS_NO_FOCUS, 0, 0, 10, 10, GameWinDefaultSystem );
	if (m_buildWindow == nullptr)
		return;
	m_buildWindow->winSetDrawFunc( drawBuilds );
	m_buildWindow->winSetInputFunc( buildsInput );
	m_buildWindow->winSetTooltipFunc( buildsTooltip );
	m_buildWindow->winHide( TRUE );
}

//-------------------------------------------------------------------------------------------------
void ControlBar::updateBuildWindow()
{
	if (m_buildWindow == nullptr)
		return;
	static const NameKeyType barKey = TheNameKeyGenerator->nameToKey( "ControlBar.wnd:ControlBarParent" );
	GameWindow *bar = TheWindowManager->winGetWindowFromId( nullptr, barKey );
	const Player *player = ThePlayerList->getLocalPlayer();
	const Bool shown = (UIStyle::getExtras() & UI_EXTRA_BUILDS) && player && !m_isObserverCommandBar && bar && !bar->winIsHidden()
		&& TheGameLogic->isInGame() && !TheGameLogic->isInShellGame();
	const UnsignedInt now = TheGameLogic->getFrame();
	if (!shown)
	{
		s_builds.clear();
		s_nextRefresh = 0;
	}
	else if (now >= s_nextRefresh || now + REFRESH_FRAMES < s_nextRefresh)
	{
		// going through all objects of the player: a few times per second is enough
		s_nextRefresh = now + REFRESH_FRAMES;
		s_builds.clear();
		player->iterateObjects( addBuild, &s_builds );
		std::sort( s_builds.begin(), s_builds.end(), olderBuilding );
		s_more = MAX( 0, (Int)s_builds.size() - MAX_BUILDS );
		if (s_more > 0)
			s_builds.erase( s_builds.begin() + MAX_BUILDS, s_builds.end() );
	}
	if (s_builds.empty())
	{
		if (!m_buildWindow->winIsHidden())
			m_buildWindow->winHide( TRUE );
		return;
	}
	const Int width = tileWidth() * (Int)s_builds.size();
	m_buildWindow->winSetSize( width, tileHeight() );
	m_buildWindow->winSetPosition( (TheDisplay->getWidth() - width) / 2, 2 );
	if (m_buildWindow->winIsHidden())
		m_buildWindow->winHide( FALSE );
}

//-------------------------------------------------------------------------------------------------
void ControlBar::drawBuilds( GameWindow *window, WinInstanceData *instData )
{
	ICoord2D pos;
	window->winGetScreenPosition( &pos.x, &pos.y );
	const Int height = tileHeight(), width = tileWidth() - 2, gap = MAX( 3, width / 20 ), points = MAX( 8, height * 26 / 100 );
	const Color white = GameMakeColor( 255, 255, 255, 255 );
	for (size_t i = 0; i < s_builds.size(); ++i)
	{
		const Build& b = s_builds[i];
		const Int x = pos.x + (Int)i * tileWidth() + 1, y = pos.y;
		TheDisplay->drawFillRect( x, y, width, height, GameMakeColor( 0, 0, 0, 255 ) );
		if (b.picture)
			TheDisplay->drawImage( b.picture, x, y, x + width, y + height );
		TheDisplay->drawRemainingRectClock( x, y, width, height, b.percent, TheControlBar->m_buildUpClockColor );
		TheDisplay->drawOpenRect( x, y, width, height, 1.0f, TheControlBar->getBorderColor() );
		AsciiString text;
		if (b.seconds >= 60)
			text.format( "%d:%02d", b.seconds / 60, b.seconds % 60 );
		else if (b.seconds > 0)
			text.format( "%d", b.seconds );
		else
			text.format( "%d%%", b.percent );
		UIStyle::drawText( text, x + width / 2, y + height * 42 / 100, points, white, 1 );
		if (b.queue > 1)
		{
			text.format( "x%d", b.queue );
			UIStyle::drawText( text, x + width - gap, y + height * 80 / 100, points, GameMakeColor( 255, 220, 120, 255 ), 2 );
		}
	}
	if (s_more > 0)
	{
		AsciiString text;
		text.format( "+%d", s_more );
		UIStyle::drawText( text, pos.x + (Int)s_builds.size() * tileWidth() + gap, pos.y + height / 2, points * 5 / 4, white, 0 );
	}
}

//-------------------------------------------------------------------------------------------------
WindowMsgHandledType ControlBar::buildsInput( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 )
{
	const Build *build = msg == GWM_LEFT_UP ? findBuildAt( window, (UnsignedInt)mData1 ) : nullptr;
	Object *obj = build ? TheGameLogic->findObjectByID( build->building ) : nullptr;
	Drawable *draw = obj ? obj->getDrawable() : nullptr;
	if (draw == nullptr || !obj->isSelectable())
		return GameWinBlockInput( window, msg, mData1, mData2 );
	if (draw->isSelected() && TheInGameUI->getSelectCount() == 1)
	{
		TheTacticalView->userLookAt( obj->getPosition() );
		return MSG_HANDLED;
	}
	TheInGameUI->deselectAllDrawables();
	GameMessage *message = TheMessageStream->appendMessage( GameMessage::MSG_CREATE_SELECTED_GROUP );
	message->appendBooleanArgument( TRUE );
	message->appendObjectIDArgument( obj->getID() );
	TheInGameUI->selectDrawable( draw );
	return MSG_HANDLED;
}

//-------------------------------------------------------------------------------------------------
void ControlBar::buildsTooltip( GameWindow *window, WinInstanceData *instData, UnsignedInt mouse )
{
	const Build *build = findBuildAt( window, mouse );
	if (build == nullptr)
		return;
	UnicodeString text = build->name;
	text.concat( L"\n" );
	text.concat( TheGameText->FETCH_OR_SUBSTITUTE( "GUI:JudgementUIBauTipp", L"Click: select the building, twice: show it" ) );
	TheMouse->setCursorTooltip( text );
}
