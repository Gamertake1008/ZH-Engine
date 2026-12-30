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

///////////////////////////////////////////////////////////////////////////////////////
// FILE: OptionPreferences.h
// Author: Matthew D. Campbell, April 2002
// Description: Saving/Loading of option preferences
///////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "WW3D2/ww3d.h"
#include "WW3D2/texturefilter.h"

#include "Common/UserPreferences.h"

typedef UnsignedInt CursorCaptureMode;
typedef UnsignedInt ScreenEdgeScrollMode;

//-----------------------------------------------------------------------------
// OptionsPreferences options menu class
//-----------------------------------------------------------------------------
class OptionPreferences : public UserPreferences
{
public:
	OptionPreferences();
	virtual ~OptionPreferences() override;

	enum AntiAliasingMode CPP_11(: Int)
	{
		AntiAliasingMode_OFF = 0,
		AntiAliasingMode_MSAA_2X,
		AntiAliasingMode_MSAA_4X,
		AntiAliasingMode_MSAA_8X,
		AntiAliasingMode_Count
	};

	Bool loadFromIniFile();

	WW3D::MultiSampleModeEnum getAntiAliasing() const;
	TextureFilterClass::TextureFilterMode getTextureFilterMode() const;
	TextureFilterClass::AnisotropicFilterMode getTextureAnisotropyLevel() const;
	Bool isTextureFilterChosen() const; ///< TextureFilterChosen = yes: TextureFilter and AnisotropyLevel as written, even the old defaults
	UnsignedInt getLANIPAddress();
	UnsignedInt getOnlineIPAddress();
	void setLANIPAddress(AsciiString IP);
	void setOnlineIPAddress(AsciiString IP);
	void setLANIPAddress(UnsignedInt IP);
	void setOnlineIPAddress(UnsignedInt IP);
	Bool getArchiveReplaysEnabled() const;
	Bool getAlternateMouseModeEnabled();
	Bool getRightMouseScrollWithAlternateMouseEnabled() const;
	Bool getRetaliationModeEnabled();
	Bool getDoubleClickAttackMoveEnabled();
	Int getJpegQuality() const;
	Real getScrollFactor();
	Real getMaxCameraHeight();
	Bool getDrawScrollAnchor();
	Bool getMoveScrollAnchor();
	Bool getCursorCaptureEnabledInWindowedGame() const;
	Bool getCursorCaptureEnabledInWindowedMenu() const;
	Bool getCursorCaptureEnabledInFullscreenGame() const;
	Bool getCursorCaptureEnabledInFullscreenMenu() const;
	CursorCaptureMode getCursorCaptureMode() const;
	Bool getScreenEdgeScrollEnabledInWindowedApp() const;
	Bool getScreenEdgeScrollEnabledInFullscreenApp() const;
	ScreenEdgeScrollMode getScreenEdgeScrollMode() const;
	Int getFirewallBehavior();
	Short getFirewallPortAllocationDelta();
	UnsignedShort getFirewallPortOverride();
	Bool getFirewallNeedToRefresh();
	Bool usesSystemMapDir();
	AsciiString getPreferred3DProvider();
	AsciiString getSpeakerType();
	Real getSoundVolume();
	Real get3DSoundVolume();
	Real getSpeechVolume();
	Real getMusicVolume();
	Real getMoneyTransactionVolume() const;
	Bool getPlayAudioInBackground() const;
	Bool saveCameraInReplays();
	Bool useCameraInReplays();
	Bool getPlayerObserverEnabled() const;
	Int getStaticGameDetail();
	Int getIdealStaticGameDetail();
	Real getGammaValue();
	Int getTextureReduction();
	void getResolution(Int *xres, Int *yres);
	Bool get3DShadowsEnabled();
	Bool get2DShadowsEnabled();
	Bool getCloudShadowsEnabled();
	Bool getLightmapEnabled();
	Bool getSmoothWaterEnabled();
	Bool getTreesEnabled();
	Bool getExtraAnimationsDisabled();
	Bool getUseHeatEffects();
	Bool getDynamicLODEnabled();
	Bool getFPSLimitEnabled();
	Bool getBuildingOcclusionEnabled();
	Int getParticleCap();

	Int getCampaignDifficulty();
	void setCampaignDifficulty(Int diff);

	Int getNetworkLatencyFontSize();
	Int getRenderFpsFontSize();
	Int getSystemTimeFontSize();
	Int getGameTimeFontSize();
	Int getPlayerInfoListFontSize();

	Real getResolutionFontAdjustment();

	Bool getShowMoneyPerMinute() const;

	Real getGameWindowTransitionSpeedMultiplier() const;
	Bool getBloomEnabled() const; ///< Bloom = yes/no, default the GlobalData value
	Real getBloomStrength() const; ///< BloomStrength in percent (0..300), returned as a factor
	Bool getSoftParticlesEnabled() const; ///< SoftParticles = yes/no, default the GlobalData value
	Bool getGroundDetailEnabled() const; ///< GroundDetail = yes/no, default the GlobalData value
	Bool getPixelLightsEnabled() const; ///< PixelLights = yes/no, default the GlobalData value
	Int getAmbientOcclusion() const; ///< AmbientOcclusion = off/low/high (0..2), default the GlobalData value
	Bool getWaterSurfaceEnabled() const; ///< WaterSurface = yes/no, default the GlobalData value
	Bool getNightWindowsEnabled() const; ///< NightWindows = yes/no, default the GlobalData value
	Bool getSurfaceDetailEnabled() const; ///< SurfaceDetail = yes/no, default the GlobalData value
	Bool getSharpeningEnabled() const; ///< Sharpening = yes/no, default the GlobalData value
	Bool getColorGradingEnabled() const; ///< ColorGrading = yes/no, default the GlobalData value
	Bool getShadowMapsEnabled() const; ///< ShadowMaps = yes/no, default the GlobalData value
	Bool getShockwavesEnabled() const; ///< Shockwaves = yes/no, default the GlobalData value
	Bool getHeatShimmerEnabled() const; ///< HeatShimmer = yes/no, default the GlobalData value
	Bool getDamageMarksEnabled() const; ///< DamageMarks = yes/no, default the GlobalData value
	Bool getDamageDebrisEnabled() const; ///< DamageDebris = yes/no, default the GlobalData value
	Bool getSmolderEnabled() const; ///< Smolder = yes/no, default the GlobalData value
	Bool getExplosionLightsEnabled() const; ///< ExplosionLights = yes/no, default the GlobalData value
	Bool getCratersEnabled() const; ///< Craters = yes/no, default the GlobalData value
	Bool getVehicleDustEnabled() const; ///< VehicleDust = yes/no, default the GlobalData value
	Bool getRicochetSparksEnabled() const; ///< RicochetSparks = yes/no, default the GlobalData value
	Bool getExplosionSparksEnabled() const; ///< ExplosionSparks = yes/no, default the GlobalData value
	Bool getMuzzleLightsEnabled() const; ///< MuzzleLights = yes/no, default the GlobalData value
	Bool getCollapseFXEnabled() const; ///< CollapseFX = yes/no, default the GlobalData value
	Bool getTracerGlowEnabled() const; ///< TracerGlow = yes/no, default the GlobalData value
	Bool getGroundGlowEnabled() const; ///< GroundGlow = yes/no, default the GlobalData value
	Bool getLensFlareEnabled() const; ///< LensFlare = yes/no, default the GlobalData value
	Bool getHdTerrainEnabled() const; ///< HdTerrain = yes/no, default the GlobalData value
	Bool getHdInterfaceEnabled() const; ///< HdInterface = yes/no, default the GlobalData value
	Bool getHdEffectsEnabled() const; ///< HdEffects = yes/no, default the GlobalData value
	Bool getSharpParticlesEnabled() const; ///< SharpParticles = yes/no, default the GlobalData value
	Bool getSharpModelsEnabled() const; ///< SharpModels = yes/no, default the GlobalData value
};
