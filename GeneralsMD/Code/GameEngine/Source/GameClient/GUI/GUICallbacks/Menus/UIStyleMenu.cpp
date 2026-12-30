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
// GameData/Judgement/ui_menue.py). Style and colour of the command bar (the keys have their own page,
// JudgementTastenMenu.cpp). Opened from the options menu (in the shell and in a game) on top of it; Accept
// saves Options.ini and applies everything at once, Back throws the changes away.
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
	WindowLayout *s_layout = nullptr;
	WindowLayout *s_optionsLayout = nullptr;
	GameWindow *s_root = nullptr;
	GameWindow *s_comboStyle = nullptr;
	GameWindow *s_checkOwnColor = nullptr;
	GameWindow *s_wheel = nullptr;
	GameWindow *s_preview = nullptr;
	GameWindow *s_sliderBrightness = nullptr;
	GameWindow *s_checkExtra[8] = {};	///< one per bit of UI_EXTRA_*

	// The settings while the page is open; written only on Accept.
	Int s_style = 0;
	Bool s_ownColor = FALSE;
	Real s_hue = 0.0f, s_saturation = 0.0f, s_value = 1.0f;

	const Color COLOR_TEXT = GameMakeColor(255, 255, 255, 255);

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

	void showExtras( Int extras )
	{
		for (Int i = 0; i < ARRAY_SIZE(s_checkExtra); ++i)
			if (s_checkExtra[i])
				GadgetCheckBoxSetChecked(s_checkExtra[i], (extras >> i) & 1);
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
	void loadSettings()
	{
		UIStyle::reload();
		s_style = UIStyle::getStyle();
		s_ownColor = UIStyle::hasOwnColor();
		colorToHsv(UIStyle::getAccentColor(), &s_hue, &s_saturation, &s_value);
	}

	void applySettings()
	{
		UIStyle::set(s_style, s_ownColor, chosenColor());
		Int extras = UIStyle::getExtras();
		for (Int i = 0; i < ARRAY_SIZE(s_checkExtra); ++i)
			if (s_checkExtra[i])
				extras = GadgetCheckBoxIsChecked(s_checkExtra[i]) ? extras | (1 << i) : extras & ~(1 << i);
		UIStyle::setExtras(extras);

		// a running game shows the new bar and keys at once
		if (TheControlBar && TheGameLogic && TheGameLogic->isInGame() && !TheGameLogic->isInShellGame())
		{
			if (ThePlayerList && ThePlayerList->getLocalPlayer())
				TheControlBar->setControlBarSchemeByPlayer(ThePlayerList->getLocalPlayer());
			TheControlBar->setScaledViewportHeight();
			TheControlBar->markUIDirty();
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
	// The frame copied from OptionsMenu.wnd keeps its input callback OptionsMenuInput, whose Esc sends a click
	// of the options menu's Back button, which this page does not have (a null control): the frame takes the
	// page's own keys instead.
	if (frame)
	{
		frame->winSetSystemFunc(JudgementOberflaecheSystem);
		frame->winSetInputFunc(JudgementOberflaecheInput);
	}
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
	for (Int i = 0; i < ARRAY_SIZE(s_checkExtra); ++i)
	{
		AsciiString name;
		name.format("CheckZusatz%d", i + 1);
		s_checkExtra[i] = child(name.str());
	}

	loadSettings();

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
	showExtras(UIStyle::getExtras());
}

//-------------------------------------------------------------------------------------------------
/** Esc works as Back. */
//-------------------------------------------------------------------------------------------------
static WindowMsgHandledType JudgementOberflaecheInput( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 )
{
	if (msg != GWM_CHAR)
		return MSG_IGNORED;
	const UnsignedByte key = (UnsignedByte)mData1;
	const UnsignedByte state = (UnsignedByte)mData2;
	if (!BitIsSet(state, KEY_STATE_UP))
		return MSG_HANDLED;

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

		case GBM_SELECTED:
		{
			GameWindow *control = (GameWindow *)mData1;
			if (!control)
				return MSG_HANDLED;
			const Int id = control->winGetWindowId();
			if (control == s_checkOwnColor)
			{
				s_ownColor = GadgetCheckBoxIsChecked(control);
				showColor();
			}
			else if (id == TheNameKeyGenerator->nameToKey("JudgementOberflaeche.wnd:ButtonStandard"))
			{
				showExtras(UI_EXTRA_ALL);
				s_style = UI_STYLE_ORIGINAL;
				s_ownColor = FALSE;
				colorToHsv(UIStyle::getDefaultColor(s_style), &s_hue, &s_saturation, &s_value);
				if (s_comboStyle)
					GadgetComboBoxSetSelectedPos(s_comboStyle, s_style);
				if (s_checkOwnColor)
					GadgetCheckBoxSetChecked(s_checkOwnColor, FALSE);
				setBrightnessSlider();
				showColor();
			}
			else if (id == TheNameKeyGenerator->nameToKey("JudgementOberflaeche.wnd:ButtonAccept"))
			{
				applySettings();
				OptionsMenuRereadPreferences();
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
