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

// FILE: JudgementGrafikMenu.cpp /////////////////////////////////////////////
// Judgement: the page "Grafik" of the options menu (Menus/JudgementGrafik.wnd, built by
// GameData/Judgement/ui_menue.py): a preset and a switch for every effect. Opened from the options menu (in the
// shell and in a game) on top of it; Accept saves Options.ini and applies what can change at once, the rest
// (marked with a star) counts from the next start. Drawing only, every player may choose their own.
///////////////////////////////////////////////////////////////////////////////

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/GlobalData.h"
#include "Common/NameKeyGenerator.h"
#include "Common/OptionPreferences.h"
#include "GameClient/GadgetCheckBox.h"
#include "GameClient/GadgetComboBox.h"
#include "GameClient/GameText.h"
#include "GameClient/GameWindowManager.h"
#include "GameClient/GUICallbacks.h"
#include "GameClient/Keyboard.h"
#include "GameClient/WindowLayout.h"

namespace
{
	enum { PRESET_LOW, PRESET_MEDIUM, PRESET_HIGH, PRESET_ULTRA, PRESET_OWN, PRESET_COUNT };

	struct GraphicsSwitch
	{
		const char *key;	///< in Options.ini; the check box is Check<key>
		Bool GlobalData::*field;
		Int preset;				///< on from this preset upwards
		Bool restart;			///< counts from the next start: what it changes is built while loading
	};
	const GraphicsSwitch SWITCHES[] =
	{
		{ "Bloom", &GlobalData::m_useBloom, 1, FALSE },
		{ "ColorGrading", &GlobalData::m_useColorGrading, 1, FALSE },
		{ "Sharpening", &GlobalData::m_useSharpening, 1, FALSE },
		{ "HeatShimmer", &GlobalData::m_useHeatShimmer, 1, FALSE },
		{ "Shockwaves", &GlobalData::m_useShockwaves, 1, FALSE },
		{ "LensFlare", &GlobalData::m_useLensFlare, 1, FALSE },
		{ "ShadowMaps", &GlobalData::m_useShadowMaps, 1, FALSE },
		{ "PixelLights", &GlobalData::m_usePixelLights, 2, TRUE },
		{ "SurfaceDetail", &GlobalData::m_useSurfaceDetail, 2, FALSE },
		{ "WaterSurface", &GlobalData::m_useWaterSurface, 2, FALSE },
		{ "NightWindows", &GlobalData::m_useNightWindows, 1, FALSE },
		{ "ExplosionLights", &GlobalData::m_useExplosionLights, 1, FALSE },
		{ "MuzzleLights", &GlobalData::m_useMuzzleLights, 1, FALSE },
		{ "GroundGlow", &GlobalData::m_useGroundGlow, 1, FALSE },
		{ "SoftParticles", &GlobalData::m_useSoftParticles, 1, FALSE },
		{ "DamageMarks", &GlobalData::m_useDamageMarks, 0, FALSE },
		{ "DamageDebris", &GlobalData::m_useDamageDebris, 1, FALSE },
		{ "Smolder", &GlobalData::m_useSmolder, 1, FALSE },
		{ "Craters", &GlobalData::m_useCraters, 0, FALSE },
		{ "CollapseFX", &GlobalData::m_useCollapseFX, 0, FALSE },
		{ "VehicleDust", &GlobalData::m_useVehicleDust, 1, FALSE },
		{ "ExplosionSparks", &GlobalData::m_useExplosionSparks, 1, FALSE },
		{ "RicochetSparks", &GlobalData::m_useRicochetSparks, 1, FALSE },
		{ "TracerGlow", &GlobalData::m_useTracerGlow, 0, FALSE },
		{ "HdTerrain", &GlobalData::m_useHdTerrain, 2, TRUE },
		{ "HdEffects", &GlobalData::m_useHdEffects, 1, TRUE },
		{ "HdInterface", &GlobalData::m_useHdInterface, 1, TRUE },
		{ "GroundDetail", &GlobalData::m_useGroundDetail, 0, FALSE },
		{ "SharpModels", &GlobalData::m_useSharpModels, 1, FALSE },
		{ "SharpParticles", &GlobalData::m_useSharpParticles, 1, FALSE },
	};

	WindowLayout *s_layout = nullptr;
	WindowLayout *s_optionsLayout = nullptr;
	GameWindow *s_root = nullptr;
	GameWindow *s_comboPreset = nullptr;
	GameWindow *s_comboOcclusion = nullptr;
	GameWindow *s_checks[ARRAY_SIZE(SWITCHES)] = {};

	NameKeyType key( const char *name )
	{
		AsciiString full;
		full.format("JudgementGrafik.wnd:%s", name);
		return TheNameKeyGenerator->nameToKey(full);
	}

	GameWindow *child( const char *name )
	{
		return TheWindowManager->winGetWindowFromId(nullptr, key(name));
	}

	Int occlusionOfPreset( Int preset )
	{
		return preset == PRESET_ULTRA ? 2 : (preset == PRESET_HIGH ? 1 : 0);
	}

	Int selected( GameWindow *combo )
	{
		Int pos = 0;
		if (combo)
			GadgetComboBoxGetSelectedPos(combo, &pos);
		return pos;
	}

	/// The preset that fits what is chosen, else PRESET_OWN.
	Int fittingPreset()
	{
		for (Int p = PRESET_LOW; p < PRESET_OWN; ++p)
		{
			Bool fits = selected(s_comboOcclusion) == occlusionOfPreset(p);
			for (Int i = 0; fits && i < ARRAY_SIZE(SWITCHES); ++i)
				fits = !s_checks[i] || GadgetCheckBoxIsChecked(s_checks[i]) == (p >= SWITCHES[i].preset);
			if (fits)
				return p;
		}
		return PRESET_OWN;
	}

	void showFittingPreset()
	{
		const Int preset = fittingPreset();
		if (s_comboPreset && selected(s_comboPreset) != preset)
			GadgetComboBoxSetSelectedPos(s_comboPreset, preset);
	}

	void choosePreset( Int preset )
	{
		if (preset < PRESET_LOW || preset >= PRESET_OWN)
			return;
		for (Int i = 0; i < ARRAY_SIZE(SWITCHES); ++i)
			if (s_checks[i])
				GadgetCheckBoxSetChecked(s_checks[i], preset >= SWITCHES[i].preset);
		if (s_comboOcclusion && selected(s_comboOcclusion) != occlusionOfPreset(preset))
			GadgetComboBoxSetSelectedPos(s_comboOcclusion, occlusionOfPreset(preset));
	}

	void fillCombo( GameWindow *combo, const char *label, Int count )
	{
		if (!combo)
			return;
		GadgetComboBoxReset(combo);
		for (Int i = 0; i < count; ++i)
		{
			AsciiString name;
			name.format("%s%d", label, i);
			GadgetComboBoxAddEntry(combo, TheGameText->fetch(name), GameMakeColor(255, 255, 255, 255));
		}
	}

	/// What Options.ini says, not GlobalData: a switch that waits for the next start shows its new state.
	void loadSettings()
	{
		OptionPreferences prefs;
		for (Int i = 0; i < ARRAY_SIZE(SWITCHES); ++i)
		{
			if (!s_checks[i])
				continue;
			OptionPreferences::const_iterator it = prefs.find(SWITCHES[i].key);
			GadgetCheckBoxSetChecked(s_checks[i], it == prefs.end() ? TheGlobalData->*SWITCHES[i].field : stricmp(it->second.str(), "yes") == 0);
		}
		if (s_comboOcclusion)
			GadgetComboBoxSetSelectedPos(s_comboOcclusion, clamp(0, prefs.getAmbientOcclusion(), 2));
	}

	void applySettings()
	{
		OptionPreferences prefs;
		for (Int i = 0; i < ARRAY_SIZE(SWITCHES); ++i)
		{
			if (!s_checks[i])
				continue;
			const Bool on = GadgetCheckBoxIsChecked(s_checks[i]);
			prefs[SWITCHES[i].key] = on ? "yes" : "no";
			if (!SWITCHES[i].restart)
				TheWritableGlobalData->*SWITCHES[i].field = on;
		}
		if (s_comboOcclusion)
		{
			static const char *const names[] = { "off", "low", "high" };
			const Int occlusion = clamp(0, selected(s_comboOcclusion), 2);
			prefs["AmbientOcclusion"] = names[occlusion];
			TheWritableGlobalData->m_ambientOcclusion = occlusion;
		}
		prefs.write();
		OptionsMenuRereadPreferences();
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

	//-------------------------------------------------------------------------------------------
	/** Esc works as Back. */
	WindowMsgHandledType grafikInput( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 )
	{
		if (msg != GWM_CHAR)
			return MSG_IGNORED;
		if (!BitIsSet((UnsignedByte)mData2, KEY_STATE_UP))
			return MSG_HANDLED;
		if ((UnsignedByte)mData1 != KEY_ESC)
			return MSG_IGNORED;
		close();
		return MSG_HANDLED;
	}

	//-------------------------------------------------------------------------------------------
	WindowMsgHandledType grafikSystem( GameWindow *window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2 )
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
				if (control && control == s_comboPreset)
					choosePreset(selected(control));
				else if (control && control == s_comboOcclusion)
					showFittingPreset();
				return MSG_HANDLED;
			}

			case GBM_SELECTED:
			{
				GameWindow *control = (GameWindow *)mData1;
				if (!control)
					return MSG_HANDLED;
				const Int id = control->winGetWindowId();
				if (id == key("ButtonStandard"))
				{
					choosePreset(PRESET_HIGH);
					showFittingPreset();
				}
				else if (id == key("ButtonAccept"))
				{
					applySettings();
					close();
				}
				else if (id == key("ButtonBack"))
				{
					close();
				}
				else
				{
					showFittingPreset();
				}
				return MSG_HANDLED;
			}

			default:
				return MSG_IGNORED;
		}
	}
}

//-------------------------------------------------------------------------------------------------
/** Open the page on top of the options menu, which is hidden until the page closes. */
//-------------------------------------------------------------------------------------------------
void JudgementGrafikOpen( WindowLayout *optionsLayout )
{
	if (s_layout)
		return;
	s_layout = TheWindowManager->winCreateLayout("Menus/JudgementGrafik.wnd");
	if (!s_layout)
		return;	// without JudgementDaten.big the page is missing; the options menu stays
	s_optionsLayout = optionsLayout;
	// The .wnd names no callbacks (see GUICallbacks.h): the root takes keys, the frame the messages of all gadgets.
	s_root = child("");
	GameWindow *const takers[] = { s_root, child("Rahmen") };
	for (GameWindow *taker : takers)
	{
		if (taker)
		{
			taker->winSetSystemFunc(grafikSystem);
			taker->winSetInputFunc(grafikInput);
		}
	}
	s_comboPreset = child("ComboBoxStufe");
	s_comboOcclusion = child("ComboBoxVerdeckung");
	for (Int i = 0; i < ARRAY_SIZE(SWITCHES); ++i)
	{
		AsciiString name;
		name.format("Check%s", SWITCHES[i].key);
		s_checks[i] = child(name.str());
	}
	fillCombo(s_comboPreset, "GUI:JudgementGrafikStufe", PRESET_COUNT);
	fillCombo(s_comboOcclusion, "GUI:JudgementGrafikVerdeckung", 3);
	loadSettings();
	if (s_comboPreset)
		GadgetComboBoxSetSelectedPos(s_comboPreset, fittingPreset());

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
