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

// FILE: UIStyle.h ////////////////////////////////////////////////////////////
// Judgement: style, colour and own hotkeys of the in-game control bar, chosen per player.
//
// Options.ini:  UIStil  = 0 (original) .. 6
//               UIFarbe = R G B   (missing: the style's own colour, or the faction colours for style 0)
// Hotkeys.ini:  <text label of the CommandButton> = <key>   (missing: the '&' letter of the button text).
//               Keyed by the text label, so a button that does the same for several generals (their own copies of
//               "build power plant") shares one key; older files keyed by the button name are still read.
//
// Only drawing and input: a hotkey sends the same window message as a click on the button,
// so the game logic, network and replays do not depend on any of these settings.
///////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Lib/BaseType.h"
#include "Common/AsciiString.h"
#include "Common/UnicodeString.h"
#include "Common/GameType.h"

class Image;
class CommandButton;

enum
{
	UI_STYLE_ORIGINAL = 0,
	UI_STYLE_COMMAND_CENTER,	///< 1 Kommandozentrale
	UI_STYLE_NIGHT_VISION,		///< 2 Nachtsicht
	UI_STYLE_ARCTIC,					///< 3 Arktis
	UI_STYLE_CARBON,					///< 4 Carbon
	UI_STYLE_CRT,							///< 5 Röhrenmonitor
	UI_STYLE_HOLOGRAM,				///< 6 Hologramm
	UI_STYLE_COUNT
};

/// small helps written on the bar (Options.ini UIZusatz, all of them if missing)
enum
{
	UI_EXTRA_TIME = 1,				///< time left on buttons that recharge or build
	UI_EXTRA_KEYS = 2,				///< the hotkey in the corner of the command buttons
	UI_EXTRA_INCOME = 4,			///< money earned in the last minute
	UI_EXTRA_POWER = 8,				///< power used / made
	UI_EXTRA_SELECTION = 16,		///< which units are selected, how many of each and how damaged they are
	UI_EXTRA_GROUPS = 32,				///< the groups 0-9 at the left edge of the screen
	UI_EXTRA_HEALTH = 64,				///< health (and shield) of the selected unit as numbers
	UI_EXTRA_BUILDS = 128,			///< everything that is being built, at the top of the screen
	UI_EXTRA_ALL = 255
};

class UIStyle
{
public:
	static Int getExtras();
	static void setExtras( Int extras );				///< changes the setting and writes Options.ini
	static void drawText( const AsciiString& text, Int x, Int y, Int points, Color color, Int align );	///< align: 0 left, 1 middle, 2 right of x; y is the middle
	static void drawText( const UnicodeString& text, Int x, Int y, Int points, Color color, Int align );
	static void drawButtonTexts( Int x, Int y, Int width, Int height, const AsciiString& key, Int seconds );	///< seconds 0: none
	static void freeTexts();
	static Int getStyle();											///< 0 = original EA bar
	static Bool hasOwnColor();									///< UIFarbe set by the player
	static Color getAccentColor();							///< UIFarbe, else the style's own colour (opaque)
	static Color getDefaultColor( Int style );	///< the colour a style starts with
	static Color getTextColor();								///< colour for money and other bar texts
	static void getBorderColors( Color *build, Color *action, Color *upgrade, Color *system, Color *bar );

	static const Image *getBaseImage();					///< bar image of the style (null for style 0)
	static const Image *getAccentImage();				///< lines of the style, drawn tinted with getAccentColor()
	static const Image *getButtonImage( const char *name );	///< small bar button "JGStil<N>K<name>" (null for style 0)

	static AsciiString getHotkeyId( const CommandButton *button );	///< the name a key is stored under (text label)
	static AsciiString getHotkey( const CommandButton *button );	///< own key, lower case, or empty
	static void setHotkey( const AsciiString& hotkeyId, const AsciiString& key );	///< empty key: back to the text's '&'
	static void clearHotkeys();

	static void set( Int style, Bool ownColor, Color color );	///< changes the settings and writes Options.ini
	static void saveHotkeys();																///< writes Hotkeys.ini
	static void reload();																			///< reads both files again

	static const char *getStyleLabel( Int style );	///< text label, GUI:JudgementUIStil<N>
};
