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

// FILE: JudgementTastenMenu.cpp //////////////////////////////////////////////
// Judgement: the page "Tastenbelegung" of the options menu (Menus/JudgementTasten.wnd, built by
// GameData/Judgement/ui_menue.py). In three steps: choose a general, then one of its workers, buildings or
// units, then a button of its command bar (shown as in the game, with its picture and key) and press the
// new key. Keys are stored by the button's text label (UIStyle::getHotkeyId), so a building or unit that
// several generals share has one key. Accept writes Hotkeys.ini and applies the keys at once; Back drops
// the changes. Only input: a key sends the same window message as a click on the button.
///////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include <algorithm>
#include <map>
#include <set>
#include <vector>

#include "Common/NameKeyGenerator.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/PlayerTemplate.h"
#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "GameClient/ControlBar.h"
#include "GameClient/GadgetComboBox.h"
#include "GameClient/GadgetListBox.h"
#include "GameClient/GadgetPushButton.h"
#include "GameClient/GadgetStaticText.h"
#include "GameClient/GameText.h"
#include "GameClient/GameWindowManager.h"
#include "GameClient/GUICallbacks.h"
#include "GameClient/HotKey.h"
#include "GameClient/Keyboard.h"
#include "GameClient/UIStyle.h"
#include "GameClient/WindowLayout.h"
#include "GameLogic/GameLogic.h"

namespace
{
	enum { GRID = MAX_COMMANDS_PER_SET };	///< buttons of the command bar (ControlBar.wnd ButtonCommand01..27)

	WindowLayout *s_layout = nullptr;
	WindowLayout *s_optionsLayout = nullptr;
	GameWindow *s_root = nullptr;
	GameWindow *s_comboGeneral = nullptr;
	GameWindow *s_listObjects = nullptr;
	GameWindow *s_objectText = nullptr;
	GameWindow *s_chosenText = nullptr;
	GameWindow *s_hint = nullptr;
	GameWindow *s_grid[GRID];
	GameWindow *s_gridKey[GRID];

	std::map<AsciiString, AsciiString> s_keys;			///< hotkey id -> own key (lower case), while the page is open
	std::vector<const PlayerTemplate *> s_generals;	///< in the order of the combo box
	std::vector<const ThingTemplate *> s_objects;		///< of the chosen general; list rows hold their index
	const CommandSet *s_set = nullptr;							///< command set of the chosen object
	const ThingTemplate *s_object = nullptr;
	Int s_slot = -1;																///< chosen button (0..GRID-1), -1 none
	Bool s_waitingForKey = FALSE;

	const Color COLOR_TEXT = GameMakeColor(255, 255, 255, 255);
	const Color COLOR_HEADER = GameMakeColor(200, 170, 90, 255);
	const Color COLOR_OWN = GameMakeColor(255, 210, 90, 255);
	const Color COLOR_CONFLICT = GameMakeColor(255, 80, 70, 255);
	const Color COLOR_FADED = GameMakeColor(150, 150, 150, 255);
	const Color COLOR_CHOSEN = GameMakeColor(255, 255, 255, 255);

	GameWindow *child( const char *name )
	{
		AsciiString full;
		full.format("JudgementTasten.wnd:%s", name);
		return TheWindowManager->winGetWindowFromId(nullptr, TheNameKeyGenerator->nameToKey(full));
	}

	void setText( GameWindow *w, const UnicodeString& text )
	{
		if (w)
			GadgetStaticTextSetText(w, text);
	}

	//-------------------------------------------------------------------------------------------
	// Keys
	Bool canHaveKey( const CommandButton *button )
	{
		return button && button->getTextLabel().isNotEmpty();
	}

	AsciiString keyOf( const CommandButton *button )
	{
		if (!canHaveKey(button))
			return AsciiString::TheEmptyString;
		std::map<AsciiString, AsciiString>::const_iterator it = s_keys.find(UIStyle::getHotkeyId(button));
		AsciiString key = it != s_keys.end() ? it->second
			: (TheHotKeyManager ? TheHotKeyManager->searchHotKey(button->getTextLabel()) : AsciiString::TheEmptyString);
		key.toLower();
		return key;
	}

	Bool isOwn( const CommandButton *button )
	{
		return canHaveKey(button) && s_keys.find(UIStyle::getHotkeyId(button)) != s_keys.end();
	}

	// another button of the shown command bar has the same key (the game would only take the first)
	Bool hasConflict( Int slot )
	{
		if (!s_set)
			return FALSE;
		const CommandButton *button = s_set->getCommandButton(slot);
		const AsciiString key = keyOf(button);
		if (key.isEmpty())
			return FALSE;
		for (Int i = 0; i < GRID; ++i)
		{
			const CommandButton *other = s_set->getCommandButton(i);
			if (i != slot && other && other != button && keyOf(other) == key)
				return TRUE;
		}
		return FALSE;
	}

	UnicodeString plainText( const CommandButton *button )
	{
		UnicodeString text = TheGameText->fetch(button->getTextLabel());
		UnicodeString plain;
		for (const WideChar *c = text.str(); *c; ++c)
		{
			if (*c == L'&')
				continue;
			if (*c == L'\n')
				break;
			plain.concat(*c);
		}
		plain.trim();
		return plain;
	}

	UnicodeString keyText( const AsciiString& key )
	{
		AsciiString upper = key;
		upper.toUpper();
		UnicodeString text;
		text.translate(upper);
		return text.isEmpty() ? UnicodeString(L"-") : text;
	}

	UnicodeString thingName( const ThingTemplate *t )
	{
		UnicodeString name = t->getDisplayName();
		if (name.isEmpty())
			name.translate(t->getName());
		return name;
	}

	//-------------------------------------------------------------------------------------------
	// Step 3: the command bar of the chosen object
	void showChosen()
	{
		const CommandButton *button = (s_set && s_slot >= 0) ? s_set->getCommandButton(s_slot) : nullptr;
		if (!button)
		{
			setText(s_chosenText, TheGameText->fetch(s_set ? "GUI:JudgementTastenWaehleKnopf" : "GUI:JudgementTastenWaehleObjekt"));
			return;
		}
		UnicodeString text;
		text.format(TheGameText->fetch("GUI:JudgementTastenGewaehlt").str(), plainText(button).str(), keyText(keyOf(button)).str());
		setText(s_chosenText, text);
	}

	void showGrid()
	{
		Bool anyConflict = FALSE;
		for (Int i = 0; i < GRID; ++i)
		{
			GameWindow *w = s_grid[i];
			GameWindow *k = s_gridKey[i];
			if (!w)
				continue;
			const CommandButton *button = s_set ? s_set->getCommandButton(i) : nullptr;
			if (!button || !button->getButtonImage())
			{
				w->winHide(TRUE);
				if (k)
					k->winHide(TRUE);
				continue;
			}
			w->winHide(FALSE);
			GadgetButtonSetEnabledImage(w, button->getButtonImage());
			GadgetButtonSetHiliteImage(w, button->getButtonImage());
			GadgetButtonSetHiliteSelectedImage(w, button->getButtonImage());
			GadgetButtonSetText(w, UnicodeString::TheEmptyString);
			const Bool conflict = hasConflict(i);
			anyConflict = anyConflict || conflict;
			// the chosen button gets a white frame, the others the colour of their kind as in the bar
			if (i == s_slot)
				GadgetButtonSetBorder(w, COLOR_CHOSEN);
			else
				GadgetButtonSetBorder(w, conflict ? COLOR_CONFLICT : GameMakeColor(90, 90, 90, 255));
			if (k)
			{
				k->winHide(FALSE);
				const AsciiString key = keyOf(button);
				const Color color = !canHaveKey(button) || key.isEmpty() ? COLOR_FADED
					: (conflict ? COLOR_CONFLICT : (isOwn(button) ? COLOR_OWN : COLOR_TEXT));
				GadgetStaticTextSetText(k, keyText(key));
				k->winSetEnabledTextColors(color, GameMakeColor(0, 0, 0, 255));
			}
		}
		if (!s_waitingForKey)
			setText(s_hint, anyConflict ? TheGameText->fetch("GUI:JudgementUIDoppelt") : UnicodeString::TheEmptyString);
		showChosen();
	}

	void chooseObject( const ThingTemplate *t )
	{
		s_object = t;
		s_set = (t && TheControlBar) ? TheControlBar->findCommandSet(t->friend_getCommandSetString()) : nullptr;
		s_slot = -1;
		s_waitingForKey = FALSE;
		setText(s_objectText, t ? thingName(t) : TheGameText->fetch("GUI:JudgementTastenWaehleObjekt"));
		showGrid();
	}

	//-------------------------------------------------------------------------------------------
	// Step 2: workers, buildings and units of the chosen general, as far as its command sets reach
	Bool hasKeyButtons( const ThingTemplate *t )
	{
		const CommandSet *set = TheControlBar ? TheControlBar->findCommandSet(t->friend_getCommandSetString()) : nullptr;
		if (!set)
			return FALSE;
		for (Int i = 0; i < GRID; ++i)
			if (canHaveKey(set->getCommandButton(i)))
				return TRUE;
		return FALSE;
	}

	void collectObjects( const PlayerTemplate *pt )
	{
		s_objects.clear();
		if (!pt || !TheThingFactory || !TheControlBar)
			return;
		std::vector<const ThingTemplate *> found;
		std::set<const ThingTemplate *> seen;
		std::vector<const ThingTemplate *> queue;
		const ThingTemplate *start = TheThingFactory->findTemplate(pt->getStartingBuilding());
		for (Int i = 0; i < MAX_MP_STARTING_UNITS; ++i)
		{
			const ThingTemplate *t = TheThingFactory->findTemplate(pt->getStartingUnit(i));
			if (t && seen.insert(t).second)
				queue.push_back(t);
		}
		if (start && seen.insert(start).second)
			queue.push_back(start);
		for (size_t q = 0; q < queue.size(); ++q)
		{
			const ThingTemplate *t = queue[q];
			found.push_back(t);
			const CommandSet *set = TheControlBar->findCommandSet(t->friend_getCommandSetString());
			if (!set)
				continue;
			for (Int i = 0; i < MAX_COMMANDS_PER_SET; ++i)
			{
				const CommandButton *b = set->getCommandButton(i);
				if (!b)
					continue;
				const GUICommandType type = b->getCommandType();
				if (type != GUI_COMMAND_DOZER_CONSTRUCT && type != GUI_COMMAND_UNIT_BUILD)
					continue;
				const ThingTemplate *made = b->getThingTemplate();
				if (made && seen.insert(made).second)
					queue.push_back(made);
			}
		}
		// workers (KINDOF_DOZER) first, then buildings, then units; each group in the order the game offers them
		for (Int group = 0; group < 3; ++group)
		{
			for (size_t n = 0; n < found.size(); ++n)
			{
				const ThingTemplate *t = found[n];
				const Int g = t->isKindOf(KINDOF_DOZER) ? 0 : (t->isKindOf(KINDOF_STRUCTURE) ? 1 : 2);
				if (g == group && hasKeyButtons(t))
					s_objects.push_back(t);
			}
		}
	}

	void fillObjects()
	{
		if (!s_listObjects)
			return;
		GadgetListBoxReset(s_listObjects);
		static const char *const headers[3] = { "GUI:JudgementTastenArbeiter", "GUI:JudgementTastenGebaeude", "GUI:JudgementTastenEinheiten" };
		Int lastGroup = -1;
		for (size_t n = 0; n < s_objects.size(); ++n)
		{
			const ThingTemplate *t = s_objects[n];
			const Int g = t->isKindOf(KINDOF_DOZER) ? 0 : (t->isKindOf(KINDOF_STRUCTURE) ? 1 : 2);
			if (g != lastGroup)
			{
				lastGroup = g;
				Int line = GadgetListBoxAddEntryText(s_listObjects, TheGameText->fetch(headers[g]), COLOR_HEADER, -1, 1);
				GadgetListBoxSetItemData(s_listObjects, (void *)(intptr_t)-1, line, 0);
			}
			const Image *image = t->getButtonImage() ? t->getButtonImage() : t->getSelectedPortraitImage();
			Int line = GadgetListBoxAddEntryText(s_listObjects, thingName(t), COLOR_TEXT, -1, 1);
			if (image)
				GadgetListBoxAddEntryImage(s_listObjects, image, line, 0, 22, 28);
			GadgetListBoxSetItemData(s_listObjects, (void *)(intptr_t)n, line, 0);
		}
		chooseObject(nullptr);
	}

	// Step 1
	void fillGenerals()
	{
		s_generals.clear();
		if (!s_comboGeneral || !ThePlayerTemplateStore)
			return;
		GadgetComboBoxReset(s_comboGeneral);
		Int mine = 0;
		const PlayerTemplate *local = nullptr;
		if (TheGameLogic && TheGameLogic->isInGame() && !TheGameLogic->isInShellGame() && ThePlayerList && ThePlayerList->getLocalPlayer())
			local = ThePlayerList->getLocalPlayer()->getPlayerTemplate();
		for (Int i = 0; i < ThePlayerTemplateStore->getPlayerTemplateCount(); ++i)
		{
			const PlayerTemplate *pt = ThePlayerTemplateStore->getNthPlayerTemplate(i);
			if (!pt || !pt->isPlayableSide() || pt->isObserver() || pt->getStartingBuilding().isEmpty())
				continue;
			if (pt == local)
				mine = (Int)s_generals.size();
			s_generals.push_back(pt);
			GadgetComboBoxAddEntry(s_comboGeneral, pt->getDisplayName(), COLOR_TEXT);
		}
		GadgetComboBoxSetSelectedPos(s_comboGeneral, mine);
		collectObjects(s_generals.empty() ? nullptr : s_generals[mine]);
		fillObjects();
	}

	//-------------------------------------------------------------------------------------------
	void loadKeys()
	{
		UIStyle::reload();
		s_keys.clear();
		if (!TheControlBar)
			return;
		for (const CommandButton *b = TheControlBar->getCommandButtons(); b; b = b->getNext())
		{
			if (!canHaveKey(b))
				continue;
			const AsciiString key = UIStyle::getHotkey(b);
			if (key.isNotEmpty())
				s_keys[UIStyle::getHotkeyId(b)] = key;
		}
	}

	void applyKeys()
	{
		UIStyle::clearHotkeys();
		for (std::map<AsciiString, AsciiString>::const_iterator it = s_keys.begin(); it != s_keys.end(); ++it)
			UIStyle::setHotkey(it->first, it->second);
		UIStyle::saveHotkeys();
		// a running game takes the new keys at once (the bar adds its keys when it fills its buttons)
		if (TheControlBar && TheGameLogic && TheGameLogic->isInGame() && !TheGameLogic->isInShellGame())
			TheControlBar->markUIDirty();
	}

	void close()
	{
		if (s_root)
			TheWindowManager->winUnsetModal(s_root);
		if (s_layout)
		{
			s_layout->destroyWindows();
			deleteInstance(s_layout);
			s_layout = nullptr;
		}
		s_root = nullptr;
		s_set = nullptr;
		s_object = nullptr;
		if (s_optionsLayout)
		{
			s_optionsLayout->hide(FALSE);
			s_optionsLayout = nullptr;
		}
	}

	void waitForKey()
	{
		const Bool ok = s_set && s_slot >= 0 && canHaveKey(s_set->getCommandButton(s_slot));
		s_waitingForKey = ok;
		setText(s_hint, TheGameText->fetch(ok ? "GUI:JudgementUIDrueckeTaste"
			: (s_slot >= 0 ? "GUI:JudgementTastenKeinKnopf" : "GUI:JudgementTastenWaehleKnopf")));
		// the next key press must reach the page, not the clicked gadget
		TheWindowManager->winSetFocus(s_root);
	}
}

static WindowMsgHandledType JudgementTastenInput( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 );
static WindowMsgHandledType JudgementTastenSystem( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 );

//-------------------------------------------------------------------------------------------------
/** Open the page on top of the options menu, which is hidden until the page closes. The .wnd names no
		callbacks (see GUICallbacks.h): they are set here. */
//-------------------------------------------------------------------------------------------------
void JudgementTastenOpen( WindowLayout *optionsLayout )
{
	if (s_layout)
		return;
	s_layout = TheWindowManager->winCreateLayout("Menus/JudgementTasten.wnd");
	if (!s_layout)
		return;	// without JudgementDaten.big the page is missing; the options menu stays
	s_optionsLayout = optionsLayout;
	s_root = child("");
	GameWindow *frame = child("Rahmen");
	if (s_root)
	{
		s_root->winSetSystemFunc(JudgementTastenSystem);
		s_root->winSetInputFunc(JudgementTastenInput);
	}
	// The frame copied from OptionsMenu.wnd keeps its input callback OptionsMenuInput, whose Esc sends a click
	// of the options menu's Back button, which this page does not have (a null control): the frame takes the
	// page's own keys instead.
	if (frame)
	{
		frame->winSetSystemFunc(JudgementTastenSystem);
		frame->winSetInputFunc(JudgementTastenInput);
	}

	s_comboGeneral = child("ComboBoxGeneral");
	s_listObjects = child("ListboxObjekte");
	s_objectText = child("Objekt");
	s_chosenText = child("Gewaehlt");
	s_hint = child("Hinweis");
	for (Int i = 0; i < GRID; ++i)
	{
		AsciiString name;
		name.format("Knopf%02d", i + 1);
		s_grid[i] = child(name.str());
		name.format("Taste%02d", i + 1);
		s_gridKey[i] = child(name.str());
	}
	s_slot = -1;
	s_waitingForKey = FALSE;
	loadKeys();
	fillGenerals();

	if (s_optionsLayout)
		s_optionsLayout->hide(TRUE);
	s_layout->hide(FALSE);
	s_layout->bringForward();
	if (s_root)
	{
		TheWindowManager->winSetModal(s_root);
		TheWindowManager->winSetFocus(s_root);
	}
}

//-------------------------------------------------------------------------------------------------
/** While waiting for a key the next key press goes to the chosen button (Esc cancels); otherwise
		Esc works as Back. Keys are taken when released, like HotKeyTranslator does in the game. */
//-------------------------------------------------------------------------------------------------
static WindowMsgHandledType JudgementTastenInput( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 )
{
	if (msg != GWM_CHAR)
		return MSG_IGNORED;
	const UnsignedByte key = (UnsignedByte)mData1;
	const UnsignedByte state = (UnsignedByte)mData2;
	if (!BitIsSet(state, KEY_STATE_UP))
		return MSG_HANDLED;

	if (s_waitingForKey)
	{
		s_waitingForKey = FALSE;
		if (key == KEY_ESC)
		{
			showGrid();
			return MSG_HANDLED;
		}
		const CommandButton *button = (s_set && s_slot >= 0) ? s_set->getCommandButton(s_slot) : nullptr;
		const WideChar c = TheKeyboard ? TheKeyboard->getPrintableKey((KeyDefType)key, 0) : 0;
		// the same keys the hotkey manager can see: letters and digits, no modifiers (HotKeyTranslator)
		if (canHaveKey(button) && ((c >= L'a' && c <= L'z') || (c >= L'A' && c <= L'Z') || (c >= L'0' && c <= L'9')))
		{
			AsciiString k;
			k.format("%c", (char)c);
			k.toLower();
			s_keys[UIStyle::getHotkeyId(button)] = k;
			showGrid();
		}
		else
		{
			s_waitingForKey = TRUE;		// stay ready for a usable key
			setText(s_hint, TheGameText->fetch("GUI:JudgementUIKeineTaste"));
		}
		return MSG_HANDLED;
	}

	if (key == KEY_ESC)
	{
		close();
		return MSG_HANDLED;
	}
	return MSG_IGNORED;
}

//-------------------------------------------------------------------------------------------------
static WindowMsgHandledType JudgementTastenSystem( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 )
{
	switch (msg)
	{
		case GWM_CREATE:
		case GWM_DESTROY:
			return MSG_HANDLED;

		case GWM_INPUT_FOCUS:
			if (mData1 == TRUE)
				*(Bool *)mData2 = TRUE;
			return MSG_HANDLED;

		case GCM_SELECTED:
		{
			GameWindow *control = (GameWindow *)mData1;
			Int pos = 0;
			GadgetComboBoxGetSelectedPos(control, &pos);
			if (control == s_comboGeneral && pos >= 0 && pos < (Int)s_generals.size())
			{
				collectObjects(s_generals[pos]);
				fillObjects();
			}
			return MSG_HANDLED;
		}

		case GLM_SELECTED:
		{
			if ((GameWindow *)mData1 == s_listObjects)
			{
				const Int line = (Int)mData2;
				const Int n = line >= 0 ? (Int)(intptr_t)GadgetListBoxGetItemData(s_listObjects, line, 0) : -1;
				if (n >= 0 && n < (Int)s_objects.size())
					chooseObject(s_objects[n]);
			}
			return MSG_HANDLED;
		}

		case GBM_SELECTED:
		{
			GameWindow *control = (GameWindow *)mData1;
			if (!control)
				return MSG_HANDLED;
			for (Int i = 0; i < GRID; ++i)
			{
				if (control == s_grid[i])
				{
					// a click on a button chooses it and waits for its new key at once
					s_slot = i;
					showGrid();
					waitForKey();
					return MSG_HANDLED;
				}
			}
			const Int id = control->winGetWindowId();
			if (id == TheNameKeyGenerator->nameToKey("JudgementTasten.wnd:ButtonTasteAendern"))
			{
				waitForKey();
			}
			else if (id == TheNameKeyGenerator->nameToKey("JudgementTasten.wnd:ButtonTasteZurueck"))
			{
				const CommandButton *button = (s_set && s_slot >= 0) ? s_set->getCommandButton(s_slot) : nullptr;
				if (canHaveKey(button))
					s_keys.erase(UIStyle::getHotkeyId(button));
				s_waitingForKey = FALSE;
				showGrid();
			}
			else if (id == TheNameKeyGenerator->nameToKey("JudgementTasten.wnd:ButtonStandard"))
			{
				s_keys.clear();
				s_waitingForKey = FALSE;
				showGrid();
			}
			else if (id == TheNameKeyGenerator->nameToKey("JudgementTasten.wnd:ButtonAccept"))
			{
				applyKeys();
				close();
			}
			else if (id == TheNameKeyGenerator->nameToKey("JudgementTasten.wnd:ButtonBack"))
			{
				close();
			}
			return MSG_HANDLED;
		}

		default:
			return MSG_IGNORED;
	}
}
