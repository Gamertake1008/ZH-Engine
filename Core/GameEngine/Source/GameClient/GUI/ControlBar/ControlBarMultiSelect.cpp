/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2025 Electronic Arts Inc.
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

////////////////////////////////////////////////////////////////////////////////
//																																						//
//  (c) 2001-2003 Electronic Arts Inc.																				//
//																																						//
////////////////////////////////////////////////////////////////////////////////

// FILE: ControlBarMultiSelect.cpp ////////////////////////////////////////////////////////////////
// Author: Colin Day, March 2002
// Desc:   Context-sensitive GUI for when you select multiple objects.  What we do is show
//				 the commands that you can use between them all
///////////////////////////////////////////////////////////////////////////////////////////////////

// USER INCLUDES //////////////////////////////////////////////////////////////////////////////////
#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/MessageStream.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/ThingTemplate.h"
#include "GameClient/Display.h"
#include "GameClient/GameText.h"
#include "GameClient/GameWindowManager.h"
#include "GameClient/Mouse.h"
#include "GameClient/UIStyle.h"
#include "GameLogic/Module/BodyModule.h"
#include <algorithm>
#include "GameClient/ControlBar.h"
#include "GameClient/Drawable.h"
#include "GameClient/GameClient.h"
#include "GameClient/GadgetPushButton.h"
#include "GameClient/GameWindow.h"
#include "GameClient/InGameUI.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/Squad.h"




//-------------------------------------------------------------------------------------------------
// Judgement 25/12/2026: with several kinds of units selected the portrait panel shows every kind with its picture, how
// many there are and how damaged they are. A click selects only that kind, a shift click takes it out of the selection.
// Only display and the usual selection messages, nothing of the game logic is touched.
//-------------------------------------------------------------------------------------------------
static Bool isShownObject( const Object *obj )
{
	return obj && !obj->isKindOf( KINDOF_IGNORED_IN_GUI ) && !obj->getStatusBits().test( OBJECT_STATUS_SOLD );
}

static Bool compareKinds( const SelectedKind& a, const SelectedKind& b )
{
	// a fixed order, so that a tile does not jump when a unit is lost
	const Int costA = a.thing->friend_getBuildCost(), costB = b.thing->friend_getBuildCost();
	return costA != costB ? costA > costB : a.thing->getTemplateID() < b.thing->getTemplateID();
}

static void addToKinds( std::vector<SelectedKind>& kinds, const Object *obj )
{
	size_t k = 0;
	while (k < kinds.size() && !kinds[k].thing->isEquivalentTo( obj->getTemplate() ))
		++k;
	if (k == kinds.size())
		kinds.push_back( SelectedKind( obj->getTemplate() ) );
	else if (obj->getTemplate()->getTemplateID() < kinds[k].thing->getTemplateID())
		kinds[k].thing = obj->getTemplate();	// the same picture whichever unit comes first
	++kinds[k].count;
	if (const BodyModuleInterface *body = obj->getBodyModule())
	{
		kinds[k].health += body->getHealth();
		kinds[k].maxHealth += body->getMaxHealth();
	}
}

static void collectSelectedKinds( std::vector<SelectedKind>& kinds )
{
	kinds.clear();
	const DrawableList *selected = TheInGameUI->getAllSelectedDrawables();
	for (DrawableListCIt it = selected->begin(); it != selected->end(); ++it)
		if (*it && isShownObject( (*it)->getObject() ))
			addToKinds( kinds, (*it)->getObject() );
	std::sort( kinds.begin(), kinds.end(), compareKinds );
}

void ControlBar::getSelectedKinds( std::vector<SelectedKind>& kinds ) const
{
	kinds.clear();
	if (m_selectedKindsShown && m_currContext == CB_CONTEXT_MULTI_SELECT)
		collectSelectedKinds( kinds );
}

void ControlBar::showSelectedKinds()
{
	if ((UIStyle::getExtras() & UI_EXTRA_SELECTION) == 0)
		return;
	std::vector<SelectedKind> kinds;
	collectSelectedKinds( kinds );
	if (kinds.size() > 1)
	{
		setPortraitByObject( nullptr );
		m_selectedKindsShown = TRUE;
	}
}

/// Tiles of the panel: 2 x 2 for up to four kinds, else 3 x 3. The rest of more than nine kinds is not shown.
Int ControlBar::getSelectedKindTiles( GameWindow *window, Int kinds, IRegion2D tiles[MAX_SELECTED_KINDS] )
{
	ICoord2D pos, size;
	window->winGetScreenPosition( &pos.x, &pos.y );
	window->winGetSize( &size.x, &size.y );
	const Int side = kinds <= 4 ? 2 : 3, count = MIN( kinds, side * side );
	for (Int i = 0; i < count; ++i)
	{
		const Int column = i % side, row = i / side;
		tiles[i].lo.x = pos.x + size.x * column / side + 1;
		tiles[i].hi.x = pos.x + size.x * (column + 1) / side - 1;
		tiles[i].lo.y = pos.y + size.y * row / side + 1;
		tiles[i].hi.y = pos.y + size.y * (row + 1) / side - 1;
	}
	return count;
}

static const ThingTemplate *findKindAt( GameWindow *window, UnsignedInt mouse )
{
	std::vector<SelectedKind> kinds;
	TheControlBar->getSelectedKinds( kinds );
	IRegion2D tiles[MAX_SELECTED_KINDS];
	const Int x = LOLONGTOSHORT( mouse ), y = HILONGTOSHORT( mouse );
	const Int count = ControlBar::getSelectedKindTiles( window, (Int)kinds.size(), tiles );
	for (Int i = 0; i < count; ++i)
		if (x >= tiles[i].lo.x && x < tiles[i].hi.x && y >= tiles[i].lo.y && y < tiles[i].hi.y)
			return kinds[i].thing;
	return nullptr;
}

void ControlBar::selectedKindsTooltip( GameWindow *window, WinInstanceData *instData, UnsignedInt mouse )
{
	const ThingTemplate *kind = findKindAt( window, mouse );
	if (kind == nullptr)
		return;
	UnicodeString text = kind->getDisplayName();
	text.concat( L"\n" );
	text.concat( TheGameText->FETCH_OR_SUBSTITUTE( "GUI:JudgementUIAuswahlTipp", L"Click: only these units\nShift + click: take them out" ) );
	TheMouse->setCursorTooltip( text );
}

WindowMsgHandledType ControlBar::selectedKindsInput( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 )
{
	const ThingTemplate *kind = msg == GWM_LEFT_UP ? findKindAt( window, (UnsignedInt)mData1 ) : nullptr;
	if (kind == nullptr)
		return GameWinBlockInput( window, msg, mData1, mData2 );

	const Bool takeOut = TheInGameUI->isInPreferSelectionMode();
	std::vector<Drawable *> units;
	const DrawableList *selected = TheInGameUI->getAllSelectedDrawables();
	for (DrawableListCIt it = selected->begin(); it != selected->end(); ++it)
		if (*it && isShownObject( (*it)->getObject() ) && kind->isEquivalentTo( (*it)->getObject()->getTemplate() ))
			units.push_back( *it );
	if (units.empty())
		return MSG_HANDLED;

	GameMessage *message = nullptr;
	if (takeOut)
		message = TheMessageStream->appendMessage( GameMessage::MSG_REMOVE_FROM_SELECTED_GROUP );
	else
	{
		TheInGameUI->deselectAllDrawables();
		message = TheMessageStream->appendMessage( GameMessage::MSG_CREATE_SELECTED_GROUP );
		message->appendBooleanArgument( TRUE );
	}
	for (size_t i = 0; i < units.size(); ++i)
	{
		message->appendObjectIDArgument( units[i]->getObject()->getID() );
		if (takeOut)
			TheInGameUI->deselectDrawable( units[i] );
		else
			TheInGameUI->selectDrawable( units[i] );
	}
	return MSG_HANDLED;
}

static Color healthColor( Real part )
{
	return part > 0.6f ? GameMakeColor( 60, 220, 60, 255 ) : part > 0.3f ? GameMakeColor( 240, 210, 40, 255 ) : GameMakeColor( 240, 60, 40, 255 );
}

static void drawHealthBar( const IRegion2D& t, Real part )
{
	const Int height = t.hi.y - t.lo.y, bar = MAX( 3, height / 12 ), inner = t.hi.x - t.lo.x - 4;
	TheDisplay->drawFillRect( t.lo.x + 2, t.hi.y - bar - 2, inner, bar, GameMakeColor( 0, 0, 0, 200 ) );
	TheDisplay->drawFillRect( t.lo.x + 2, t.hi.y - bar - 2, MAX( 1, REAL_TO_INT( inner * part ) ), bar, healthColor( part ) );
}

static Real healthPart( Real health, Real maxHealth )
{
	return maxHealth > 0.0f ? MAX( 0.0f, MIN( 1.0f, health / maxHealth ) ) : 1.0f;
}

void ControlBar::drawSelectedKind( const IRegion2D& t, const SelectedKind& kind, Int number )
{
	const Int width = t.hi.x - t.lo.x, height = t.hi.y - t.lo.y, gap = MAX( 3, width / 20 );
	const Int points = MAX( 8, height * 26 / 100 );
	TheDisplay->drawFillRect( t.lo.x, t.lo.y, width, height, GameMakeColor( 0, 0, 0, 255 ) );
	const Image *picture = kind.thing->getSelectedPortraitImage();
	if (picture == nullptr)
		picture = kind.thing->getButtonImage();
	if (picture)
		TheDisplay->drawImage( picture, t.lo.x, t.lo.y, t.hi.x, t.hi.y );
	TheDisplay->drawOpenRect( t.lo.x, t.lo.y, width, height, 1.0f, TheControlBar->getBorderColor() );
	AsciiString text;
	text.format( "%d", kind.count );
	UIStyle::drawText( text, t.hi.x - gap, t.lo.y + height * 72 / 100, points, GameMakeColor( 255, 255, 255, 255 ), 2 );
	if (number >= 0)
	{
		text.format( "%d", number );
		UIStyle::drawText( text, t.lo.x + gap, t.lo.y + height * 24 / 100, points, GameMakeColor( 255, 220, 120, 255 ), 0 );
	}
	drawHealthBar( t, healthPart( kind.health, kind.maxHealth ) );
}

void ControlBar::drawPortrait( GameWindow *window, WinInstanceData *instData )
{
	if (TheControlBar->m_portraitDraw)
		TheControlBar->m_portraitDraw( window, instData );
	const Object *obj = TheGameLogic->findObjectByID( TheControlBar->m_portraitObject );
	const BodyModuleInterface *body = obj ? obj->getBodyModule() : nullptr;
	if (body == nullptr || body->getMaxHealth() <= 0.0f)
		return;
	// the numbers would give away what an enemy in disguise really is
	const Drawable *draw = obj->getDrawable();
	if (draw && draw->getStealthLook() == STEALTHLOOK_DISGUISED_ENEMY)
		return;

	IRegion2D t;
	ICoord2D size;
	window->winGetScreenPosition( &t.lo.x, &t.lo.y );
	window->winGetSize( &size.x, &size.y );
	t.hi.x = t.lo.x + size.x;
	t.hi.y = t.lo.y + size.y;
	const Color white = GameMakeColor( 255, 255, 255, 255 );
	const Int gap = MAX( 3, size.x / 30 ), low = t.lo.y + size.y * 80 / 100;
	AsciiString text;
	std::vector<SelectedKind> kinds;
	if (TheControlBar->m_currContext == CB_CONTEXT_MULTI_SELECT)
		collectSelectedKinds( kinds );
	if (kinds.size() == 1 && kinds[0].count > 1)
	{
		if ((UIStyle::getExtras() & UI_EXTRA_SELECTION) == 0)
			return;
		text.format( "x%d", kinds[0].count );
		UIStyle::drawText( text, t.hi.x - gap, low - size.y / 20, size.y * 22 / 100, white, 2 );
		drawHealthBar( t, healthPart( kinds[0].health, kinds[0].maxHealth ) );
		return;
	}
	if ((UIStyle::getExtras() & UI_EXTRA_HEALTH) == 0 || !kinds.empty())
		return;
	// at least 1 as long as it lives
	const Int points = size.y * 14 / 100;
	text.format( "%d / %d", MAX( obj->isEffectivelyDead() ? 0 : 1, REAL_TO_INT( body->getHealth() ) ), REAL_TO_INT( body->getMaxHealth() ) );
	UIStyle::drawText( text, t.lo.x + gap, low, points, white, 0 );
	if (body->getMaxShield() > 0.0f && obj->getControllingPlayer())
	{
		text.format( "+%d", REAL_TO_INT( body->getShield() ) );
		UIStyle::drawText( text, t.hi.x - gap, low, points, obj->getControllingPlayer()->getPlayerColor() | 0xFF000000, 2 );
	}
	drawHealthBar( t, healthPart( body->getHealth(), body->getMaxHealth() ) );
}

//-------------------------------------------------------------------------------------------------
// Judgement 25/12/2026: the groups made with Ctrl + number stand at the left edge above the map, each with its number, the
// most frequent unit, the count and the health. A click is the same as the number key, a second click shows the group.
//-------------------------------------------------------------------------------------------------
struct GroupTile
{
	GroupTile() : number(0), kind(nullptr) {}
	Int number;
	SelectedKind kind;		///< picture of the most frequent kind, count and health of all
};

static void collectGroups( std::vector<GroupTile>& groups )
{
	groups.clear();
	Player *player = ThePlayerList->getLocalPlayer();
	if (player == nullptr)
		return;
	for (Int i = 1; i <= NUM_HOTKEY_SQUADS; ++i)
	{
		const Int number = i % NUM_HOTKEY_SQUADS;		// 1 to 9, then 0 like on the keyboard
		const Squad *squad = player->getHotkeySquad( number );
		if (squad == nullptr)
			continue;
		std::vector<SelectedKind> kinds;
		const VecObjectID& ids = squad->getObjectIDs();
		for (size_t k = 0; k < ids.size(); ++k)
		{
			const Object *obj = TheGameLogic->findObjectByID( ids[k] );
			if (isShownObject( obj ) && !obj->isEffectivelyDead() && obj->getControllingPlayer() == player)
				addToKinds( kinds, obj );
		}
		if (kinds.empty())
			continue;
		std::sort( kinds.begin(), kinds.end(), compareKinds );
		GroupTile tile;
		tile.number = number;
		Int most = 0;
		for (size_t k = 0; k < kinds.size(); ++k)
		{
			if (kinds[k].count > most)
			{
				most = kinds[k].count;
				tile.kind.thing = kinds[k].thing;
			}
			tile.kind.count += kinds[k].count;
			tile.kind.health += kinds[k].health;
			tile.kind.maxHealth += kinds[k].maxHealth;
		}
		groups.push_back( tile );
	}
}

static Int groupTileHeight()
{
	return TheDisplay->getHeight() * 28 / 600;
}

void ControlBar::createGroupWindow()
{
	// below the other windows, so that the menus cover it
	m_groupWindow = TheWindowManager->winCreate( nullptr, WIN_STATUS_ENABLED | WIN_STATUS_BELOW | WIN_STATUS_HIDDEN | WIN_STATUS_NO_FOCUS, 0, 0, 10, 10, GameWinDefaultSystem );
	if (m_groupWindow == nullptr)
		return;
	m_groupWindow->winSetDrawFunc( drawGroups );
	m_groupWindow->winSetInputFunc( groupsInput );
	m_groupWindow->winSetTooltipFunc( groupsTooltip );
	m_groupWindow->winHide( TRUE );
}

void ControlBar::updateGroupWindow()
{
	if (m_groupWindow == nullptr)
		return;
	std::vector<GroupTile> groups;
	static const NameKeyType barKey = TheNameKeyGenerator->nameToKey( "ControlBar.wnd:ControlBarParent" );
	const GameWindow *bar = TheWindowManager->winGetWindowFromId( nullptr, barKey );
	if ((UIStyle::getExtras() & UI_EXTRA_GROUPS) && !m_isObserverCommandBar && bar && !const_cast<GameWindow *>( bar )->winIsHidden() && TheGameLogic->isInGame() && !TheGameLogic->isInShellGame())
		collectGroups( groups );
	if (groups.empty())
	{
		if (!m_groupWindow->winIsHidden())
			m_groupWindow->winHide( TRUE );
		return;
	}
	const Int height = groupTileHeight(), width = height * 4 / 3, all = height * (Int)groups.size();
	m_groupWindow->winSetSize( width, all );
	m_groupWindow->winSetPosition( 2, TheDisplay->getHeight() * 404 / 600 - all );
	if (m_groupWindow->winIsHidden())
		m_groupWindow->winHide( FALSE );
}

void ControlBar::drawGroups( GameWindow *window, WinInstanceData *instData )
{
	std::vector<GroupTile> groups;
	collectGroups( groups );
	ICoord2D pos, size;
	window->winGetScreenPosition( &pos.x, &pos.y );
	window->winGetSize( &size.x, &size.y );
	const Int height = groupTileHeight();
	for (size_t i = 0; i < groups.size() && (Int)(i + 1) * height <= size.y; ++i)
	{
		IRegion2D t;
		t.lo.x = pos.x;
		t.hi.x = pos.x + size.x;
		t.lo.y = pos.y + (Int)i * height + 1;
		t.hi.y = t.lo.y + height - 2;
		drawSelectedKind( t, groups[i].kind, groups[i].number );
	}
}

static Int findGroupAt( GameWindow *window, UnsignedInt mouse )
{
	std::vector<GroupTile> groups;
	collectGroups( groups );
	ICoord2D pos;
	window->winGetScreenPosition( &pos.x, &pos.y );
	const Int y = (Int)HILONGTOSHORT( mouse ) - pos.y, i = y < 0 ? -1 : y / groupTileHeight();
	return i >= 0 && i < (Int)groups.size() ? groups[i].number : -1;
}

WindowMsgHandledType ControlBar::groupsInput( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 )
{
	const Int number = msg == GWM_LEFT_UP ? findGroupAt( window, (UnsignedInt)mData1 ) : -1;
	if (number < 0)
		return GameWinBlockInput( window, msg, mData1, mData2 );
	// the same as the number key: the selection code looks after the second press
	TheMessageStream->appendMessage( (GameMessage::Type)(GameMessage::MSG_META_SELECT_TEAM0 + number) );
	return MSG_HANDLED;
}

void ControlBar::groupsTooltip( GameWindow *window, WinInstanceData *instData, UnsignedInt mouse )
{
	const Int number = findGroupAt( window, mouse );
	if (number >= 0)
		TheMouse->setCursorTooltip( TheGameText->FETCH_OR_SUBSTITUTE_FORMAT( "GUI:JudgementUIGruppeTipp", L"Group %d\nClick: select, twice: show", number ) );
}

//-------------------------------------------------------------------------------------------------
/** Reset the common command data */
//-------------------------------------------------------------------------------------------------
void ControlBar::resetCommonCommandData()
{
	Int i;

	for( i = 0; i < MAX_COMMANDS_PER_SET; i++ )
	{
		m_commonCommands[ i ] = nullptr;
		//Clear out any remnant overlays.
		GadgetButtonDrawOverlayImage( m_commandWindows[ i ], nullptr );
	}

}

//-------------------------------------------------------------------------------------------------
/** add the common commands of this drawable to the common command set */
//-------------------------------------------------------------------------------------------------
void ControlBar::addCommonCommands( Drawable *draw, Bool firstDrawable )
{
	Int i;
	const CommandButton *command;

	// sanity
	if( draw == nullptr )
		return;

	Object* obj = draw->getObject();
	if (!obj)
		return;

	if (obj->isKindOf(KINDOF_IGNORED_IN_GUI)) // ignore these guys
		return;

	// get the command set of this drawable
	const CommandSet *commandSet = findCommandSet( obj->getCommandSetString() );
	if( commandSet == nullptr )
	{

		//
		// if there is no command set for this drawable, none of the selected drawables
		// can possibly have matching commands so we'll get rid of them all
		//
		for( i = 0; i < MAX_COMMANDS_PER_SET; i++ )
		{

			m_commonCommands[ i ] = nullptr;
			if (m_commandWindows[ i ])
			{
				m_commandWindows[ i ]->winHide( TRUE );
			}
			// After Every change to the m_commandWIndows, we need to show fill in the missing blanks with the images
	// removed from multiplayer branch
			//showCommandMarkers();

		}

		return;

	}


	// the normal size unless all of them have the extra slots
	layoutCommandWindows( commandSet->hasExtraSlots() && (firstDrawable || m_extraSlotsShown) );

	//
	// easy case, if we're adding the first drawable we simply just add any of the commands
	// in its set that can be multi-select commands to the common command set
	//
	if( firstDrawable == TRUE )
	{

		// just add each command that is classified as a common command
		for( i = 0; i < MAX_COMMANDS_PER_SET; i++ )
		{
			// our implementation doesn't necessarily make use of the max possible command buttons
			if (! m_commandWindows[ i ]) continue;

			// get command
			command = commandSet->getCommandButton(i);

			// add if present and can be used in a multi select
			if( i >= NORMAL_COMMANDS_PER_SET && !commandSet->hasExtraSlots() )
				continue;
			if( command && BitIsSet( command->getOptions(), OK_FOR_MULTI_SELECT ) == TRUE )
			{

				// put it in the common command set
				m_commonCommands[ i ] = command;

				// show and enable this control
				m_commandWindows[ i ]->winHide( FALSE );
				m_commandWindows[ i ]->winEnable( TRUE );

				// set the command into the control
				setControlCommand( m_commandWindows[ i ], command );

			}

		}

	}
	else
	{

		// go through each command one by one
		for( i = 0; i < MAX_COMMANDS_PER_SET; i++ )
		{

			// our implementation doesn't necessarily make use of the max possible command buttons
			if (! m_commandWindows[ i ]) continue;

			// get the command
			command = (i < NORMAL_COMMANDS_PER_SET || commandSet->hasExtraSlots()) ? commandSet->getCommandButton(i) : nullptr;

			Bool attackMove = (command && command->getCommandType() == GUI_COMMAND_ATTACK_MOVE) ||
												(m_commonCommands[ i ] && m_commonCommands[ i ]->getCommandType() == GUI_COMMAND_ATTACK_MOVE);

			// Kris: When any units have attack move, they all get it. This is to allow
			// combat units to be selected with the odd dozer or pilot and still retain that ability.
			if( attackMove && !m_commonCommands[ i ] )
			{
				// put it in the common command set
				m_commonCommands[ i ] = command;

				// show and enable this control
				m_commandWindows[ i ]->winHide( FALSE );
				m_commandWindows[ i ]->winEnable( TRUE );

				// set the command into the control
				setControlCommand( m_commandWindows[ i ], command );
			}
			else if( command != m_commonCommands[ i ] && !attackMove )
			{
				//
				// if this command does not match the command that is in the common command set then
				// *neither* this command OR the command in the common command set are really common
				// commands, so we will remove the one that has been stored in the common set
				//

				// remove the common command
				m_commonCommands[ i ] = nullptr;

				//
				// hide the window control cause it should have been made visible from a command
				// that was placed in this common 'slot' earlier
				//
				m_commandWindows[ i ]->winHide( TRUE );
			}

		}

	}

	// After Every change to the m_commandWIndows, we need to show fill in the missing blanks with the images
	// removed from multiplayer branch
	//showCommandMarkers();

}

//-------------------------------------------------------------------------------------------------
/** Populate the visible command bar with commands that are common to all the objects
	* that are selected in the UI */
//-------------------------------------------------------------------------------------------------
void ControlBar::populateMultiSelect()
{
	Drawable *draw;
	Bool firstDrawable = TRUE;
	Bool portraitSet = FALSE;
	const Image *portrait = nullptr;
	Object *portraitObj = nullptr;

	// first reset the common command data
	resetCommonCommandData();

	// by default, hide all the controls in the command section
	for( Int i = 0; i < MAX_COMMANDS_PER_SET; i++ )
	{
		if (m_commandWindows[ i ])
		{
			m_commandWindows[ i ]->winHide( TRUE );
		}
	}

	// sanity
	DEBUG_ASSERTCRASH( TheInGameUI->getSelectCount() > 1,
										 ("populateMultiSelect: Can't populate multiselect context cause there are only '%d' things selected",
										  TheInGameUI->getSelectCount()) );

	// get the list of drawable IDs from the in game UI
	const DrawableList *selectedDrawables = TheInGameUI->getAllSelectedDrawables();

	// sanity
	DEBUG_ASSERTCRASH( selectedDrawables->empty() == FALSE, ("populateMultiSelect: Drawable list is empty") );

	// loop through all the selected drawables
	for( DrawableListCIt it = selectedDrawables->begin();
			 it != selectedDrawables->end(); ++it )
	{

		// get the drawable
		draw = *it;


		if (draw->getObject()->isKindOf(KINDOF_IGNORED_IN_GUI)) // ignore these guys
			continue;


		//
		// add command for this drawable, note that we also sanity check to make sure the
		// drawable has an object as all interesting drawables that we can select should
		// actually have an object underneath it so that we can do interesting things with
		// it ... otherwise we should have never selected it.
		// NOTE that we're not considering objects that are currently in the process of
		// being sold as those objects can't be issued anymore commands
		//
		if( draw && draw->getObject() &&
				!draw->getObject()->getStatusBits().test( OBJECT_STATUS_SOLD ) )
		{

			// add the common commands of this drawable to the common command set
			addCommonCommands( draw, firstDrawable );

			// not adding the first drawable anymore
			firstDrawable = FALSE;

			//
			// keep track of the portrait images, if all units selected have the same portrait
			// we will display it in the right HUD, otherwise we won't
			//
			if( portraitSet == FALSE )
			{

				portrait = draw->getTemplate()->getSelectedPortraitImage();
				portraitObj = draw->getObject();
				portraitSet = TRUE;

			}
			else if( draw->getTemplate()->getSelectedPortraitImage() != portrait )
				portrait = nullptr;

		}

	}

	// set the portrait image
	setPortraitByObject( portraitObj );
	showSelectedKinds();

}

//-------------------------------------------------------------------------------------------------
/** Update logic for the multi select context sensitive GUI */
//-------------------------------------------------------------------------------------------------
void ControlBar::updateContextMultiSelect()
{
	Drawable *draw;
	Object *obj;
	const CommandButton *command;
	GameWindow *win;
	Int objectsThatCanDoCommand[ MAX_COMMANDS_PER_SET ];
	Int i;

	// zero the array that counts how many objects can do each command
	memset( objectsThatCanDoCommand, 0, sizeof( objectsThatCanDoCommand ) );

	// sanity
	DEBUG_ASSERTCRASH( TheInGameUI->getSelectCount() > 1,
										 ("updateContextMultiSelect: TheInGameUI only has '%d' things selected",
										  TheInGameUI->getSelectCount()) );

	// get the list of drawable IDs from the in game UI
	const DrawableList *selectedDrawables = TheInGameUI->getAllSelectedDrawables();

	// sanity
	DEBUG_ASSERTCRASH( selectedDrawables->empty() == FALSE, ("populateMultiSelect: Drawable list is empty") );

	// loop through all the selected drawable IDs
	for( DrawableListCIt it = selectedDrawables->begin();
			 it != selectedDrawables->end(); ++it )
	{

		// get the drawable from the ID
		draw = *it;

		if (draw->getObject()->isKindOf(KINDOF_IGNORED_IN_GUI)) // ignore these guys
			continue;


		// get the object
		obj = draw->getObject();

		// sanity
		if( obj == nullptr )
			continue;

		// for each of the visible command windows make sure the object can execute the command
		for( i = 0; i < MAX_COMMANDS_PER_SET; i++ )
		{

			// get the control window
			win = m_commandWindows[ i ];

			// our implementation doesn't necessarily make use of the max possible command buttons
			if (!win) continue;

			// don't consider hidden windows
			if( win->winIsHidden() == TRUE )
				continue;

			// get the command
			command = (const CommandButton *)GadgetButtonGetData(win);
			if( command == nullptr )
				continue;

			// can we do the command
			CommandAvailability availability = getCommandAvailability( command, obj, win );

			win->winClearStatus( WIN_STATUS_NOT_READY );
			win->winClearStatus( WIN_STATUS_ALWAYS_COLOR );

			// enable/disable the window control
			switch( availability )
			{
				case COMMAND_HIDDEN:
					win->winHide( TRUE );
					break;
				case COMMAND_RESTRICTED:
					win->winEnable( FALSE );
					break;
				case COMMAND_NOT_READY:
					win->winEnable( FALSE );
					win->winSetStatus( WIN_STATUS_NOT_READY );
					break;
				case COMMAND_CANT_AFFORD:
					win->winEnable( FALSE );
					win->winSetStatus( WIN_STATUS_ALWAYS_COLOR );
					break;
				default:
					win->winEnable( TRUE );
					break;
			}

			//If button is a CHECK_LIKE, then update it's status now.
			if( BitIsSet( command->getOptions(), CHECK_LIKE ) )
			{
				GadgetCheckLikeButtonSetVisualCheck( win, availability == COMMAND_ACTIVE );
			}

			if( availability == COMMAND_AVAILABLE || availability == COMMAND_ACTIVE )
					objectsThatCanDoCommand[ i ]++;

		}

	}

	//
	// for each command, if any objects can do the command we enable the window, otherwise
	// we disable it
	//
	for( i = 0; i < MAX_COMMANDS_PER_SET; i++ )
	{
		// our implementation doesn't necessarily make use of the max possible command buttons
		if (! m_commandWindows[ i ]) continue;

		// don't consider hidden commands
		if( m_commandWindows[ i ]->winIsHidden() == TRUE )
			continue;

		// don't consider slots that don't have commands
		if( m_commonCommands[ i ] == nullptr )
			continue;

		// check the count of objects that can do the command and enable/disable the control,
		if( objectsThatCanDoCommand[ i ] > 0 )
			m_commandWindows[ i ]->winEnable( TRUE );
		else
			m_commandWindows[ i ]->winEnable( FALSE );

	}

	// After Every change to the m_commandWIndows, we need to show fill in the missing blanks with the images
	// removed from multiplayer branch
	//showCommandMarkers();


}
