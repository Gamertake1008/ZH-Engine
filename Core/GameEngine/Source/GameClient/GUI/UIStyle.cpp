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

// FILE: UIStyle.cpp //////////////////////////////////////////////////////////
// Judgement: style, colour and own hotkeys of the in-game control bar (see UIStyle.h).
///////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "GameClient/UIStyle.h"

#include "Common/OptionPreferences.h"
#include "Common/UserPreferences.h"
#include "GameClient/Color.h"
#include "GameClient/ControlBar.h"
#include "GameClient/DisplayString.h"
#include "GameClient/DisplayStringManager.h"
#include "GameClient/GameFont.h"
#include "GameClient/Image.h"

#include <map>

namespace
{
	struct Settings
	{
		Bool loaded;
		Int style;
		Int extras;
		Bool ownColor;
		Color color;
		UserPreferences hotkeys;
		Settings() : loaded(FALSE), style(UI_STYLE_ORIGINAL), extras(UI_EXTRA_ALL), ownColor(FALSE), color(0) {}
	};

	Settings& settings()
	{
		static Settings s;
		if (!s.loaded)
		{
			s.loaded = TRUE;
			OptionPreferences prefs;
			s.style = prefs.getInt("UIStil", UI_STYLE_ORIGINAL);
			if (s.style < UI_STYLE_ORIGINAL || s.style >= UI_STYLE_COUNT)
				s.style = UI_STYLE_ORIGINAL;
			s.extras = prefs.getInt("UIZusatz", UI_EXTRA_ALL) & UI_EXTRA_ALL;
			Int r, g, b;
			AsciiString farbe = prefs.getAsciiString("UIFarbe", AsciiString::TheEmptyString);
			s.ownColor = farbe.isNotEmpty() && sscanf(farbe.str(), "%d %d %d", &r, &g, &b) == 3;
			if (s.ownColor)
				s.color = GameMakeColor((UnsignedByte)clamp(0, r, 255), (UnsignedByte)clamp(0, g, 255), (UnsignedByte)clamp(0, b, 255), 255);
			s.hotkeys.clear();
			s.hotkeys.load("Hotkeys.ini");
		}
		return s;
	}

	Color mix( Color a, Color b, Int percentB )
	{
		UnsignedByte ar, ag, ab, aa, br, bg, bb, ba;
		GameGetColorComponents(a, &ar, &ag, &ab, &aa);
		GameGetColorComponents(b, &br, &bg, &bb, &ba);
		return GameMakeColor(
			(UnsignedByte)((ar * (100 - percentB) + br * percentB) / 100),
			(UnsignedByte)((ag * (100 - percentB) + bg * percentB) / 100),
			(UnsignedByte)((ab * (100 - percentB) + bb * percentB) / 100),
			255);
	}

	const Color WHITE = 0xFFFFFFFF;
	const Color BLACK = 0xFF000000;

	std::map<UnicodeString, DisplayString *> s_texts;
}

//-----------------------------------------------------------------------------
Int UIStyle::getExtras()
{
	return settings().extras;
}

//-----------------------------------------------------------------------------
void UIStyle::setExtras( Int extras )
{
	settings().extras = extras & UI_EXTRA_ALL;
	OptionPreferences prefs;
	prefs.setInt("UIZusatz", settings().extras);
	prefs.write();
}

//-----------------------------------------------------------------------------
void UIStyle::freeTexts()
{
	for (std::map<UnicodeString, DisplayString *>::iterator it = s_texts.begin(); it != s_texts.end(); ++it)
		if (TheDisplayStringManager)
			TheDisplayStringManager->freeDisplayString(it->second);
	s_texts.clear();
}

//-----------------------------------------------------------------------------
void UIStyle::drawText( const AsciiString& text, Int x, Int y, Int points, Color color, Int align )
{
	UnicodeString wide;
	wide.translate(text);
	drawText(wide, x, y, points, color, align);
}

//-----------------------------------------------------------------------------
void UIStyle::drawText( const UnicodeString& text, Int x, Int y, Int points, Color color, Int align )
{
	if (text.isEmpty() || !TheDisplayStringManager || !TheFontLibrary)
		return;
	// every text keeps its picture, so nothing is laid out anew per frame; a long game does not collect them forever
	if (s_texts.size() > 400)
		freeTexts();
	UnicodeString key;
	key.format(L"%d|", points);
	key.concat(text);
	DisplayString *&string = s_texts[key];
	if (!string)
	{
		string = TheDisplayStringManager->newDisplayString();
		string->setFont(TheFontLibrary->getFont("Arial", max(6, points), TRUE));
		string->setText(text);
	}
	Int w = 0, h = 0;
	string->getSize(&w, &h);
	string->draw(x - (align == 1 ? w / 2 : align == 2 ? w : 0), y - h / 2, color, BLACK);
}

//-----------------------------------------------------------------------------
void UIStyle::drawButtonTexts( Int x, Int y, Int width, Int height, const AsciiString& key, Int seconds )
{
	if (seconds > 0 && (getExtras() & UI_EXTRA_TIME))
	{
		AsciiString time;
		if (seconds >= 60)
			time.format("%d:%02d", seconds / 60, seconds % 60);
		else
			time.format("%d", seconds);
		drawText(time, x + width / 2, y + height / 2, height * 28 / 100, WHITE, 1);
	}
	if (key.getLength() == 1 && (getExtras() & UI_EXTRA_KEYS))
	{
		AsciiString upper = key;
		upper.toUpper();
		drawText(upper, x + width - max(2, width / 20), y + height * 82 / 100, height * 20 / 100, GameMakeColor(255, 220, 120, 255), 2);
	}
}

//-----------------------------------------------------------------------------
Int UIStyle::getStyle()
{
	return settings().style;
}

//-----------------------------------------------------------------------------
Bool UIStyle::hasOwnColor()
{
	return settings().ownColor;
}

//-----------------------------------------------------------------------------
Color UIStyle::getDefaultColor( Int style )
{
	switch (style)
	{
		case UI_STYLE_COMMAND_CENTER:	return GameMakeColor(59, 143, 217, 255);	// Blau
		case UI_STYLE_NIGHT_VISION:		return GameMakeColor(96, 224, 112, 255);	// Restlicht-Grün
		case UI_STYLE_ARCTIC:					return GameMakeColor(47, 127, 192, 255);	// Eisblau
		case UI_STYLE_CARBON:					return GameMakeColor(224, 48, 48, 255);		// Rot
		case UI_STYLE_CRT:						return GameMakeColor(80, 255, 110, 255);	// Phosphor-Grün
		case UI_STYLE_HOLOGRAM:				return GameMakeColor(64, 208, 255, 255);	// Cyan
		default:											return GameMakeColor(67, 108, 190, 255);	// Original: Blau der USA
	}
}

//-----------------------------------------------------------------------------
Color UIStyle::getAccentColor()
{
	const Settings& s = settings();
	return s.ownColor ? s.color : getDefaultColor(s.style);
}

//-----------------------------------------------------------------------------
Color UIStyle::getTextColor()
{
	Color accent = getAccentColor();
	switch (getStyle())
	{
		case UI_STYLE_ARCTIC:	return mix(accent, BLACK, 60);	// dunkel auf dem hellen Grund
		case UI_STYLE_NIGHT_VISION:
		case UI_STYLE_CRT:		return mix(accent, WHITE, 25);
		default:							return mix(accent, WHITE, 55);
	}
}

//-----------------------------------------------------------------------------
// The four kinds of command buttons keep apart by brightness of the one colour.
void UIStyle::getBorderColors( Color *build, Color *action, Color *upgrade, Color *system, Color *bar )
{
	Color accent = getAccentColor();
	*build = accent;
	*action = mix(accent, WHITE, 45);
	*upgrade = mix(accent, BLACK, 40);
	*system = mix(accent, WHITE, 75);
	*bar = accent;
}

//-----------------------------------------------------------------------------
static const Image *styleImage( const char *part )
{
	Int style = UIStyle::getStyle();
	if (style == UI_STYLE_ORIGINAL || !TheMappedImageCollection)
		return nullptr;
	AsciiString name;
	name.format("JGStil%d%s", style, part);
	return TheMappedImageCollection->findImageByName(name);
}

const Image *UIStyle::getBaseImage()
{
	return styleImage("Basis");
}

const Image *UIStyle::getAccentImage()
{
	return styleImage("Akzent");
}

const Image *UIStyle::getButtonImage( const char *name )
{
	AsciiString part;
	part.format("K%s", name);
	return styleImage(part.str());
}

//-----------------------------------------------------------------------------
AsciiString UIStyle::getHotkeyId( const CommandButton *button )
{
	if (!button)
		return AsciiString::TheEmptyString;
	return button->getTextLabel().isNotEmpty() ? button->getTextLabel() : button->getName();
}

//-----------------------------------------------------------------------------
AsciiString UIStyle::getHotkey( const CommandButton *button )
{
	if (!button)
		return AsciiString::TheEmptyString;
	const UserPreferences& keys = settings().hotkeys;
	AsciiString key = keys.getAsciiString(getHotkeyId(button), AsciiString::TheEmptyString);
	if (key.isEmpty())
		key = keys.getAsciiString(button->getName(), AsciiString::TheEmptyString);	// first files: by button name
	key.toLower();
	return key;
}

//-----------------------------------------------------------------------------
void UIStyle::setHotkey( const AsciiString& hotkeyId, const AsciiString& key )
{
	Settings& s = settings();
	if (key.isEmpty())
		s.hotkeys.erase(hotkeyId);
	else
	{
		AsciiString k = key;
		k.toLower();
		s.hotkeys.setAsciiString(hotkeyId, k);
	}
}

//-----------------------------------------------------------------------------
void UIStyle::clearHotkeys()
{
	settings().hotkeys.clear();
}

//-----------------------------------------------------------------------------
void UIStyle::saveHotkeys()
{
	// a fresh file object: its path is the user data folder as it is now (the cached one was made at the first
	// use of the style, which may be before that folder is known)
	UserPreferences out;
	out.load("Hotkeys.ini");
	out.clear();
	const UserPreferences& keys = settings().hotkeys;
	for (UserPreferences::const_iterator it = keys.begin(); it != keys.end(); ++it)
		out[it->first] = it->second;
	out.write();
}

//-----------------------------------------------------------------------------
void UIStyle::set( Int style, Bool ownColor, Color color )
{
	Settings& s = settings();
	s.style = (style >= UI_STYLE_ORIGINAL && style < UI_STYLE_COUNT) ? style : UI_STYLE_ORIGINAL;
	s.ownColor = ownColor;
	s.color = color | 0xFF000000;

	OptionPreferences prefs;
	prefs.setInt("UIStil", s.style);
	if (ownColor)
	{
		UnsignedByte r, g, b, a;
		GameGetColorComponents(s.color, &r, &g, &b, &a);
		AsciiString farbe;
		farbe.format("%d %d %d", r, g, b);
		prefs.setAsciiString("UIFarbe", farbe);
	}
	else
		prefs.erase("UIFarbe");
	prefs.write();
}

//-----------------------------------------------------------------------------
void UIStyle::reload()
{
	settings().loaded = FALSE;
	settings();
}

//-----------------------------------------------------------------------------
const char *UIStyle::getStyleLabel( Int style )
{
	static const char *const labels[UI_STYLE_COUNT] =
	{
		"GUI:JudgementUIStil0", "GUI:JudgementUIStil1", "GUI:JudgementUIStil2", "GUI:JudgementUIStil3",
		"GUI:JudgementUIStil4", "GUI:JudgementUIStil5", "GUI:JudgementUIStil6",
	};
	return (style >= 0 && style < UI_STYLE_COUNT) ? labels[style] : labels[0];
}
