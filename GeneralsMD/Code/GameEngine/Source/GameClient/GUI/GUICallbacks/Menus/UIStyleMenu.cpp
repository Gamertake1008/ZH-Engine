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

// FILE: UIStyleMenu.cpp //////////////////////////////////////////////////////
// Judgement: the page "Oberfläche" of the options menu (Menus/JudgementOberflaeche.wnd, built by
// GameData/Judgement/ui_menue.py). Style and colour of the command bar, own keys for its buttons.
// Opened from the options menu (in the shell and in a game) on top of it; Accept saves Options.ini
// and Hotkeys.ini and applies everything at once, Back throws the changes away.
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
#include "GameClient/Display.h"
#include "GameClient/GadgetCheckBox.h"
#include "GameClient/GadgetComboBox.h"
#include "GameClient/GadgetListBox.h"
#include "GameClient/GadgetSlider.h"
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
	// One row of the key list: a command button of the chosen faction and where it is used.
	struct KeyRow
	{
		const CommandButton *button;
		UnicodeString where;		///< the first object of the faction that has the button
		std::vector<const CommandSet *> sets;	///< the faction's command sets that hold it
	};

	WindowLayout *s_layout = nullptr;
	WindowLayout *s_optionsLayout = nullptr;
	GameWindow *s_root = nullptr;
	GameWindow *s_comboStyle = nullptr;
	GameWindow *s_checkOwnColor = nullptr;
	GameWindow *s_wheel = nullptr;
	GameWindow *s_preview = nullptr;
	GameWindow *s_sliderBrightness = nullptr;
	GameWindow *s_comboFaction = nullptr;
	GameWindow *s_listKeys = nullptr;
	GameWindow *s_hint = nullptr;

	// The settings while the page is open; written only on Accept.
	Int s_style = 0;
	Bool s_ownColor = FALSE;
	Real s_hue = 0.0f, s_saturation = 0.0f, s_value = 1.0f;
	std::map<AsciiString, AsciiString> s_keys;		///< button name -> own key (lower case); empty = the text's '&'
	std::vector<AsciiString> s_sides;							///< faction sides in the order of the combo box
	std::vector<KeyRow> s_rows;
	Bool s_waitingForKey = FALSE;

	const Color COLOR_TEXT = GameMakeColor(255, 255, 255, 255);
	const Color COLOR_OWN = GameMakeColor(255, 210, 90, 255);
	const Color COLOR_CONFLICT = GameMakeColor(255, 80, 70, 255);
	const Color COLOR_FADED = GameMakeColor(170, 170, 170, 255);

	GameWindow *child( const char *name )
	{
		AsciiString full;
		full.format("JudgementOberflaeche.wnd:%s", name);
		return TheWindowManager->winGetWindowFromId(nullptr, TheNameKeyGenerator->nameToKey(full));
	}

	//-------------------------------------------------------------------------------------------
	// Colour <-> hue, saturation, value (all 0..1)
	Color hsvColor( Real h, Real s, Real v )
	{
		const Real hh = (h - (Int)h) * 6.0f;
		const Int i = (Int)hh;
		const Real f = hh - i;
		const Real p = v * (1 - s), q = v * (1 - s * f), t = v * (1 - s * (1 - f));
		Real r, g, b;
		switch (i % 6)
		{
			case 0: r = v; g = t; b = p; break;
			case 1: r = q; g = v; b = p; break;
			case 2: r = p; g = v; b = t; break;
			case 3: r = p; g = q; b = v; break;
			case 4: r = t; g = p; b = v; break;
			default: r = v; g = p; b = q; break;
		}
		return GameMakeColor((UnsignedByte)REAL_TO_INT(r * 255), (UnsignedByte)REAL_TO_INT(g * 255), (UnsignedByte)REAL_TO_INT(b * 255), 255);
	}

	void colorToHsv( Color c, Real *h, Real *s, Real *v )
	{
		UnsignedByte rb, gb, bb, ab;
		GameGetColorComponents(c, &rb, &gb, &bb, &ab);
		const Real r = rb / 255.0f, g = gb / 255.0f, b = bb / 255.0f;
		const Real mx = std::max(r, std::max(g, b)), mn = std::min(r, std::min(g, b)), d = mx - mn;
		*v = mx;
		*s = mx > 0 ? d / mx : 0;
		Real hue = 0;
		if (d > 0)
		{
			if (mx == r)				hue = (g - b) / d;
			else if (mx == g)		hue = 2 + (b - r) / d;
			else								hue = 4 + (r - g) / d;
			hue /= 6.0f;
			if (hue < 0) hue += 1.0f;
		}
		*h = hue;
	}

	Color chosenColor()
	{
		return hsvColor(s_hue, s_saturation, s_value);
	}

	void showColor()
	{
		const Color c = s_ownColor ? chosenColor() : UIStyle::getDefaultColor(s_style);
		if (s_preview)
		{
			s_preview->winSetEnabledColor(0, c);
			s_preview->winSetEnabledBorderColor(0, GameMakeColor(255, 255, 255, 255));
		}
		if (s_wheel)
			s_wheel->winEnable(s_ownColor);
		if (s_sliderBrightness)
			s_sliderBrightness->winEnable(s_ownColor);
	}

	void setBrightnessSlider()
	{
		if (!s_sliderBrightness)
			return;
		Int mn, mx;
		GadgetSliderGetMinMax(s_sliderBrightness, &mn, &mx);
		GadgetSliderSetPosition(s_sliderBrightness, mn + REAL_TO_INT(s_value * (mx - mn)));
	}

	//-------------------------------------------------------------------------------------------
	// Keys
	AsciiString keyOf( const CommandButton *button )
	{
		std::map<AsciiString, AsciiString>::const_iterator it = s_keys.find(button->getName());
		if (it != s_keys.end())
			return it->second;
		return TheHotKeyManager ? TheHotKeyManager->searchHotKey(button->getTextLabel()) : AsciiString::TheEmptyString;
	}

	Bool hasConflict( const KeyRow& row )
	{
		AsciiString key = keyOf(row.button);
		key.toLower();
		if (key.isEmpty())
			return FALSE;
		for (size_t s = 0; s < row.sets.size(); ++s)
		{
			for (Int i = 0; i < MAX_COMMANDS_PER_SET; ++i)
			{
				const CommandButton *other = row.sets[s]->getCommandButton(i);
				if (!other || other == row.button)
					continue;
				AsciiString otherKey = keyOf(other);
				otherKey.toLower();
				if (otherKey == key)
					return TRUE;
			}
		}
		return FALSE;
	}

	UnicodeString buttonName( const CommandButton *button )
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

	void fillKeyList( Bool keepSelection )
	{
		if (!s_listKeys)
			return;
		Int selected = -1, top = 0;
		if (keepSelection)
		{
			GadgetListBoxGetSelected(s_listKeys, &selected);
			top = GadgetListBoxGetTopVisibleEntry(s_listKeys);
		}
		GadgetListBoxReset(s_listKeys);
		Bool anyConflict = FALSE;
		for (size_t r = 0; r < s_rows.size(); ++r)
		{
			const KeyRow& row = s_rows[r];
			UnicodeString name;
			name.format(L"%s: %s", row.where.str(), buttonName(row.button).str());
			AsciiString key = keyOf(row.button);
			key.toUpper();
			UnicodeString keyText;
			keyText.translate(key);
			const Bool conflict = hasConflict(row);
			anyConflict = anyConflict || conflict;
			const Bool own = s_keys.find(row.button->getName()) != s_keys.end();
			const Color color = conflict ? COLOR_CONFLICT : (own ? COLOR_OWN : COLOR_TEXT);
			Int line = GadgetListBoxAddEntryText(s_listKeys, name, color, -1, 0);
			GadgetListBoxAddEntryText(s_listKeys, keyText.isEmpty() ? UnicodeString(L"-") : keyText, key.isEmpty() ? COLOR_FADED : color, line, 1);
			GadgetListBoxSetItemData(s_listKeys, (void *)(intptr_t)r, line, 0);
		}
		if (keepSelection && selected >= 0)
		{
			GadgetListBoxSetSelected(s_listKeys, selected);
			GadgetListBoxSetTopVisibleEntry(s_listKeys, top);
		}
		if (s_hint && !s_waitingForKey)
			GadgetStaticTextSetText(s_hint, anyConflict ? TheGameText->fetch("GUI:JudgementUIDoppelt") : UnicodeString::TheEmptyString);
	}

	// All command buttons with a text that the objects of one faction side have, sorted by object and position.
	void collectRows( const AsciiString& side )
	{
		s_rows.clear();
		if (!TheThingFactory || !TheControlBar)
			return;
		std::map<const CommandButton *, size_t> index;
		std::vector<const ThingTemplate *> things;
		for (const ThingTemplate *t = TheThingFactory->firstTemplate(); t; t = t->friend_getNextTemplate())
		{
			if (t->getDefaultOwningSide() == side && t->friend_getCommandSetString().isNotEmpty())
				things.push_back(t);
		}
		// buildings first, then the rest, each by display name
		struct Order
		{
			bool operator()( const ThingTemplate *a, const ThingTemplate *b ) const
			{
				const Bool sa = a->isKindOf(KINDOF_STRUCTURE), sb = b->isKindOf(KINDOF_STRUCTURE);
				if (sa != sb)
					return sa;
				return a->getDisplayName().compare(b->getDisplayName()) < 0;
			}
		};
		std::stable_sort(things.begin(), things.end(), Order());
		for (size_t n = 0; n < things.size(); ++n)
		{
			const CommandSet *set = TheControlBar->findCommandSet(things[n]->friend_getCommandSetString());
			if (!set)
				continue;
			for (Int i = 0; i < MAX_COMMANDS_PER_SET; ++i)
			{
				const CommandButton *button = set->getCommandButton(i);
				if (!button || button->getTextLabel().isEmpty())
					continue;
				std::map<const CommandButton *, size_t>::iterator it = index.find(button);
				if (it == index.end())
				{
					KeyRow row;
					row.button = button;
					row.where = things[n]->getDisplayName();
					if (row.where.isEmpty())
						row.where.translate(things[n]->getName());
					index[button] = s_rows.size();
					s_rows.push_back(row);
					it = index.find(button);
				}
				std::vector<const CommandSet *>& sets = s_rows[it->second].sets;
				if (std::find(sets.begin(), sets.end(), set) == sets.end())
					sets.push_back(set);
			}
		}
	}

	void fillFactions()
	{
		s_sides.clear();
		if (!s_comboFaction || !ThePlayerTemplateStore)
			return;
		GadgetComboBoxReset(s_comboFaction);
		Int mine = 0;
		AsciiString localSide;
		if (TheGameLogic && TheGameLogic->isInGame() && !TheGameLogic->isInShellGame() && ThePlayerList && ThePlayerList->getLocalPlayer())
			localSide = ThePlayerList->getLocalPlayer()->getSide();
		for (Int i = 0; i < ThePlayerTemplateStore->getPlayerTemplateCount(); ++i)
		{
			const PlayerTemplate *pt = ThePlayerTemplateStore->getNthPlayerTemplate(i);
			if (!pt || !pt->isPlayableSide() || pt->isObserver())
				continue;
			if (std::find(s_sides.begin(), s_sides.end(), pt->getSide()) != s_sides.end())
				continue;
			if (pt->getSide() == localSide)
				mine = (Int)s_sides.size();
			s_sides.push_back(pt->getSide());
			GadgetComboBoxAddEntry(s_comboFaction, pt->getDisplayName(), COLOR_TEXT);
		}
		GadgetComboBoxSetSelectedPos(s_comboFaction, mine);
		if (!s_sides.empty())
			collectRows(s_sides[mine]);
	}

	const KeyRow *selectedRow()
	{
		if (!s_listKeys)
			return nullptr;
		Int line = -1;
		GadgetListBoxGetSelected(s_listKeys, &line);
		if (line < 0)
			return nullptr;
		const size_t r = (size_t)(intptr_t)GadgetListBoxGetItemData(s_listKeys, line, 0);
		return r < s_rows.size() ? &s_rows[r] : nullptr;
	}

	//-------------------------------------------------------------------------------------------
	void loadSettings()
	{
		UIStyle::reload();
		s_style = UIStyle::getStyle();
		s_ownColor = UIStyle::hasOwnColor();
		colorToHsv(UIStyle::getAccentColor(), &s_hue, &s_saturation, &s_value);
		s_keys.clear();
		s_waitingForKey = FALSE;
	}

	void applySettings()
	{
		UIStyle::set(s_style, s_ownColor, chosenColor());
		UIStyle::clearHotkeys();
		for (std::map<AsciiString, AsciiString>::const_iterator it = s_keys.begin(); it != s_keys.end(); ++it)
			UIStyle::setHotkey(it->first, it->second);
		UIStyle::saveHotkeys();

		// a running game shows the new bar and keys at once
		if (TheControlBar && TheGameLogic && TheGameLogic->isInGame() && !TheGameLogic->isInShellGame())
		{
			if (ThePlayerList && ThePlayerList->getLocalPlayer())
				TheControlBar->setControlBarSchemeByPlayer(ThePlayerList->getLocalPlayer());
			TheControlBar->setScaledViewportHeight();
			TheControlBar->markUIDirty();
		}
	}

	void loadKeysFromStyle()
	{
		// every button of every set the game knows that has an own key
		s_keys.clear();
		if (!TheControlBar)
			return;
		for (const CommandButton *b = TheControlBar->getCommandButtons(); b; b = b->getNext())
		{
			AsciiString key = UIStyle::getHotkey(b->getName());
			if (key.isNotEmpty())
				s_keys[b->getName()] = key;
		}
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
		if (s_optionsLayout)
		{
			s_optionsLayout->hide(FALSE);
			s_optionsLayout = nullptr;
		}
	}

	// Mouse on the colour wheel: hue from the angle, saturation from the distance to the middle.
	WindowMsgHandledType wheelInput( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 )
	{
		if (msg != GWM_LEFT_DOWN && msg != GWM_LEFT_DRAG && msg != GWM_LEFT_UP)
			return MSG_IGNORED;
		if (!s_ownColor)
			return MSG_HANDLED;
		Int x, y, w, h;
		window->winGetScreenPosition(&x, &y);
		window->winGetSize(&w, &h);
		const Real dx = ((Int)(mData1 & 0xFFFF) - x) / (Real)w * 2.0f - 1.0f;
		const Real dy = ((Int)(mData1 >> 16) - y) / (Real)h * 2.0f - 1.0f;
		Real hue = atan2f(-dy, dx) / (2.0f * PI);
		if (hue < 0)
			hue += 1.0f;
		s_hue = hue;
		s_saturation = std::min(1.0f, sqrtf(dx * dx + dy * dy));
		showColor();
		return MSG_HANDLED;
	}
}

//-------------------------------------------------------------------------------------------------
/** Open the page on top of the options menu, which is hidden until the page closes. */
//-------------------------------------------------------------------------------------------------
static void JudgementOberflaecheInit( WindowLayout *layout, void *userData );
static WindowMsgHandledType JudgementOberflaecheInput( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 );
static WindowMsgHandledType JudgementOberflaecheSystem( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 );

void JudgementOberflaecheOpen( WindowLayout *optionsLayout )
{
	if (s_layout)
		return;
	s_layout = TheWindowManager->winCreateLayout("Menus/JudgementOberflaeche.wnd");
	if (!s_layout)
		return;	// without JudgementDaten.big the page is missing; the options menu stays
	s_optionsLayout = optionsLayout;
	// The .wnd names no callbacks (see GUICallbacks.h): the root takes keys, the frame the messages of all
	// gadgets (its inner panel passes them on).
	GameWindow *root = child("");
	GameWindow *frame = child("Rahmen");
	if (root)
	{
		root->winSetSystemFunc(JudgementOberflaecheSystem);
		root->winSetInputFunc(JudgementOberflaecheInput);
	}
	if (frame)
		frame->winSetSystemFunc(JudgementOberflaecheSystem);
	JudgementOberflaecheInit(s_layout, nullptr);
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
static void JudgementOberflaecheInit( WindowLayout *layout, void *userData )
{
	s_root = child("");
	s_comboStyle = child("ComboBoxStil");
	s_checkOwnColor = child("CheckEigeneFarbe");
	s_wheel = child("Farbrad");
	s_preview = child("Farbvorschau");
	s_sliderBrightness = child("SliderHelligkeit");
	s_comboFaction = child("ComboBoxFraktion");
	s_listKeys = child("ListboxTasten");
	s_hint = child("Hinweis");

	loadSettings();
	loadKeysFromStyle();

	if (s_comboStyle)
	{
		GadgetComboBoxReset(s_comboStyle);
		for (Int i = 0; i < UI_STYLE_COUNT; ++i)
			GadgetComboBoxAddEntry(s_comboStyle, TheGameText->fetch(UIStyle::getStyleLabel(i)), COLOR_TEXT);
		GadgetComboBoxSetSelectedPos(s_comboStyle, s_style);
	}
	if (s_checkOwnColor)
		GadgetCheckBoxSetChecked(s_checkOwnColor, s_ownColor);
	if (s_wheel)
		s_wheel->winSetInputFunc(wheelInput);
	setBrightnessSlider();
	showColor();
	fillFactions();
	fillKeyList(FALSE);
	if (s_hint)
		GadgetStaticTextSetText(s_hint, UnicodeString::TheEmptyString);
}

//-------------------------------------------------------------------------------------------------
/** Keys: while waiting for a new key the next key press goes to the chosen button; Esc cancels,
		Esc otherwise works as Back. */
//-------------------------------------------------------------------------------------------------
static WindowMsgHandledType JudgementOberflaecheInput( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 )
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
		if (key != KEY_ESC)
		{
			const KeyRow *row = selectedRow();
			const WideChar c = TheKeyboard ? TheKeyboard->getPrintableKey((KeyDefType)key, 0) : 0;
			// the same keys the hotkey manager can see: letters and digits, no modifiers (HotKeyTranslator)
			if (row && ((c >= L'a' && c <= L'z') || (c >= L'A' && c <= L'Z') || (c >= L'0' && c <= L'9')))
			{
				AsciiString k;
				k.format("%c", (char)c);
				k.toLower();
				s_keys[row->button->getName()] = k;
			}
			else if (s_hint)
			{
				GadgetStaticTextSetText(s_hint, TheGameText->fetch("GUI:JudgementUIKeineTaste"));
				return MSG_HANDLED;
			}
		}
		fillKeyList(TRUE);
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
static WindowMsgHandledType JudgementOberflaecheSystem( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 )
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
			if (control == s_comboStyle && pos >= 0 && pos < UI_STYLE_COUNT)
			{
				s_style = pos;
				if (!s_ownColor)
					colorToHsv(UIStyle::getDefaultColor(s_style), &s_hue, &s_saturation, &s_value);
				setBrightnessSlider();
				showColor();
			}
			else if (control == s_comboFaction && pos >= 0 && pos < (Int)s_sides.size())
			{
				collectRows(s_sides[pos]);
				fillKeyList(FALSE);
			}
			return MSG_HANDLED;
		}

		case GSM_SLIDER_TRACK:
		{
			GameWindow *control = (GameWindow *)mData1;
			if (control == s_sliderBrightness)
			{
				Int mn, mx;
				GadgetSliderGetMinMax(control, &mn, &mx);
				s_value = mx > mn ? (GadgetSliderGetPosition(control) - mn) / (Real)(mx - mn) : 1.0f;
				showColor();
			}
			return MSG_HANDLED;
		}

		case GLM_DOUBLE_CLICKED:
		{
			if ((GameWindow *)mData1 == s_listKeys && selectedRow())
			{
				s_waitingForKey = TRUE;
				if (s_hint)
					GadgetStaticTextSetText(s_hint, TheGameText->fetch("GUI:JudgementUIDrueckeTaste"));
				TheWindowManager->winSetFocus(s_root);
			}
			return MSG_HANDLED;
		}

		case GBM_SELECTED:
		{
			GameWindow *control = (GameWindow *)mData1;
			const Int id = control->winGetWindowId();
			if (control == s_checkOwnColor)
			{
				s_ownColor = GadgetCheckBoxIsChecked(control);
				showColor();
			}
			else if (id == TheNameKeyGenerator->nameToKey("JudgementOberflaeche.wnd:ButtonTasteAendern"))
			{
				const Bool any = selectedRow() != nullptr;
				s_waitingForKey = any;
				if (s_hint)
					GadgetStaticTextSetText(s_hint, TheGameText->fetch(any ? "GUI:JudgementUIDrueckeTaste" : "GUI:JudgementUIWaehleKnopf"));
				TheWindowManager->winSetFocus(s_root);
			}
			else if (id == TheNameKeyGenerator->nameToKey("JudgementOberflaeche.wnd:ButtonTasteZurueck"))
			{
				const KeyRow *row = selectedRow();
				if (row)
					s_keys.erase(row->button->getName());
				else if (s_hint)
					GadgetStaticTextSetText(s_hint, TheGameText->fetch("GUI:JudgementUIWaehleKnopf"));
				s_waitingForKey = FALSE;
				fillKeyList(TRUE);
			}
			else if (id == TheNameKeyGenerator->nameToKey("JudgementOberflaeche.wnd:ButtonStandard"))
			{
				s_style = UI_STYLE_ORIGINAL;
				s_ownColor = FALSE;
				colorToHsv(UIStyle::getDefaultColor(s_style), &s_hue, &s_saturation, &s_value);
				s_keys.clear();
				s_waitingForKey = FALSE;
				if (s_comboStyle)
					GadgetComboBoxSetSelectedPos(s_comboStyle, s_style);
				if (s_checkOwnColor)
					GadgetCheckBoxSetChecked(s_checkOwnColor, FALSE);
				setBrightnessSlider();
				showColor();
				fillKeyList(FALSE);
			}
			else if (id == TheNameKeyGenerator->nameToKey("JudgementOberflaeche.wnd:ButtonAccept"))
			{
				applySettings();
				close();
			}
			else if (id == TheNameKeyGenerator->nameToKey("JudgementOberflaeche.wnd:ButtonBack"))
			{
				close();
			}
			return MSG_HANDLED;
		}

		default:
			return MSG_IGNORED;
	}
}
