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


#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/ArchiveFileSystem.h"
#include "Common/CommandLine.h"
#include "Common/ParallelFor.h"
#include "Common/CRCDebug.h"
#include "Common/FrameCapture.h"
#include "Common/LocalFileSystem.h"
#include "Common/version.h"
#include "Common/WorkingDirectory.h"
#include "GameClient/ClientInstance.h"
#include "GameClient/TerrainVisual.h" // for TERRAIN_LOD_MIN definition
#include "GameClient/GameText.h"
#include "GameNetwork/NetRelay.h"
#include "GameNetwork/NetworkDefs.h"
#include "GameNetwork/OnlineLobby.h"
#include "Common/FrameRateLimit.h"
#include "WW3D2/texturefilter.h"

#include <algorithm>




Bool TheDebugIgnoreSyncErrors = FALSE;
Bool TheDebugIgnoreReplaySyncErrors = FALSE;
extern Int Render_Preserve_FPU;

#ifdef DEBUG_CRC
Int TheCRCFirstFrameToLog = -1;
UnsignedInt TheCRCLastFrameToLog = 0xffffffff;
Bool g_keepCRCSaves = FALSE;
Bool g_saveDebugCRCPerFrame = FALSE;
AsciiString g_saveDebugCRCPerFrameDir;
Bool g_crcModuleDataFromLogic = FALSE;
Bool g_crcModuleDataFromClient = FALSE;
Bool g_verifyClientCRC = FALSE; // verify that GameLogic CRC doesn't change from client
Bool g_clientDeepCRC = FALSE;
Bool g_logObjectCRCs = FALSE;
#endif

#if defined(RTS_DEBUG)
extern Bool g_useStringFile;
#endif

// Retval is number of cmd-line args eaten
typedef Int (*FuncPtr)( char *args[], int num );

static const UnsignedByte F_NOCASE = 1; // Case-insensitive

struct CommandLineParam
{
	const char *name;
	FuncPtr func;
};

static void ConvertShortMapPathToLongMapPath(AsciiString &mapName)
{
	AsciiString path = mapName;
	AsciiString token;
	AsciiString actualpath;

	if (getFirstPathSeparator(path.str()) == nullptr)
	{
		DEBUG_CRASH(("Invalid map name %s", mapName.str()));
		return;
	}
	path.nextToken(&token, "\\/");
	while (!token.endsWithNoCase(".map") && (!token.isEmpty()))
	{
		actualpath.concat(token);
		actualpath.concat('\\');
		path.nextToken(&token, "\\/");
	}

	if (!token.endsWithNoCase(".map"))
	{
		DEBUG_CRASH(("Invalid map name %s", mapName.str()));
		return;
	}
	// remove the .map from the end.
	token.truncateBy(4);

	actualpath.concat(token);
	actualpath.concat('\\');
	actualpath.concat(token);
	actualpath.concat(".map");

	mapName = actualpath;
}

//=============================================================================
//=============================================================================
Int parseNoLogOrCrash(char *args[], int)
{
	DEBUG_CRASH(("-NoLogOrCrash not supported in this build"));
	return 1;
}

//=============================================================================
//=============================================================================
Int parseWin(char *args[], int)
{
	TheWritableGlobalData->m_windowed = true;

	return 1;
}

//=============================================================================
// TheSuperHackers @feature Kollege 15/12/2026 Post effects (Etappe 3b): override Options.ini.
//=============================================================================
Int parseBloom(char *args[], int)
{
	TheWritableGlobalData->m_useBloom = TRUE;
	return 1;
}

Int parseNoBloom(char *args[], int)
{
	TheWritableGlobalData->m_useBloom = FALSE;
	return 1;
}

Int parseSoftParticles(char *args[], int)
{
	TheWritableGlobalData->m_useSoftParticles = TRUE;
	return 1;
}

Int parseNoSoftParticles(char *args[], int)
{
	TheWritableGlobalData->m_useSoftParticles = FALSE;
	return 1;
}

Int parseSoftParticleDistance(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_softParticleDistance = (Real)clamp(1, atoi(args[1]), 100);
	}
	return 2;
}

Int parseTextureFilter(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_textureFilterOverride = TextureFilterClass::getTextureFilterMode(args[1]);
	}
	return 2;
}

Int parseAnisotropy(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_anisotropyOverride = clamp(2, atoi(args[1]), 16);
	}
	return 2;
}

Int parseHdTerrain(char *args[], int)
{
	TheWritableGlobalData->m_useHdTerrain = TRUE;
	return 1;
}

Int parseNoHdTerrain(char *args[], int)
{
	TheWritableGlobalData->m_useHdTerrain = FALSE;
	return 1;
}

Int parseHdInterface(char *args[], int)
{
	TheWritableGlobalData->m_useHdInterface = TRUE;
	return 1;
}

Int parseNoHdInterface(char *args[], int)
{
	TheWritableGlobalData->m_useHdInterface = FALSE;
	return 1;
}

Int parseHdEffects(char *args[], int)
{
	TheWritableGlobalData->m_useHdEffects = TRUE;
	return 1;
}

Int parseNoHdEffects(char *args[], int)
{
	TheWritableGlobalData->m_useHdEffects = FALSE;
	return 1;
}

Int parseSharpParticles(char *args[], int)
{
	TheWritableGlobalData->m_useSharpParticles = TRUE;
	return 1;
}

Int parseNoSharpParticles(char *args[], int)
{
	TheWritableGlobalData->m_useSharpParticles = FALSE;
	return 1;
}

// -particleMipBias <hundredths of a mip level>, e.g. -100 = one level sharper (for trying values)
Int parseParticleMipBias(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_particleMipBias = (Real)clamp(-200, atoi(args[1]), 0) / 100.0f;
	}
	return 2;
}

Int parseSharpModels(char *args[], int)
{
	TheWritableGlobalData->m_useSharpModels = TRUE;
	return 1;
}

Int parseNoSharpModels(char *args[], int)
{
	TheWritableGlobalData->m_useSharpModels = FALSE;
	return 1;
}

// -modelMipBias <hundredths of a mip level>, e.g. -100 = one level sharper (for trying values)
Int parseModelMipBias(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_modelMipBias = (Real)clamp(-200, atoi(args[1]), 0) / 100.0f;
	}
	return 2;
}

Int parseShockwaves(char *args[], int)
{
	TheWritableGlobalData->m_useShockwaves = TRUE;
	return 1;
}

Int parseNoShockwaves(char *args[], int)
{
	TheWritableGlobalData->m_useShockwaves = FALSE;
	return 1;
}

Int parseHeatShimmer(char *args[], int)
{
	TheWritableGlobalData->m_useHeatShimmer = TRUE;
	return 1;
}

Int parseNoHeatShimmer(char *args[], int)
{
	TheWritableGlobalData->m_useHeatShimmer = FALSE;
	return 1;
}

Int parseDamageMarks(char *args[], int)
{
	TheWritableGlobalData->m_useDamageMarks = TRUE;
	return 1;
}

Int parseNoDamageMarks(char *args[], int)
{
	TheWritableGlobalData->m_useDamageMarks = FALSE;
	return 1;
}

Int parseDamageDebris(char *args[], int)
{
	TheWritableGlobalData->m_useDamageDebris = TRUE;
	return 1;
}

Int parseNoDamageDebris(char *args[], int)
{
	TheWritableGlobalData->m_useDamageDebris = FALSE;
	return 1;
}

Int parseSmolder(char *args[], int)
{
	TheWritableGlobalData->m_useSmolder = TRUE;
	return 1;
}

Int parseNoSmolder(char *args[], int)
{
	TheWritableGlobalData->m_useSmolder = FALSE;
	return 1;
}

Int parseExplosionLights(char *args[], int)
{
	TheWritableGlobalData->m_useExplosionLights = TRUE;
	return 1;
}

Int parseNoExplosionLights(char *args[], int)
{
	TheWritableGlobalData->m_useExplosionLights = FALSE;
	return 1;
}

Int parseCraters(char *args[], int)
{
	TheWritableGlobalData->m_useCraters = TRUE;
	return 1;
}

Int parseNoCraters(char *args[], int)
{
	TheWritableGlobalData->m_useCraters = FALSE;
	return 1;
}

Int parseVehicleDust(char *args[], int)
{
	TheWritableGlobalData->m_useVehicleDust = TRUE;
	return 1;
}

Int parseNoVehicleDust(char *args[], int)
{
	TheWritableGlobalData->m_useVehicleDust = FALSE;
	return 1;
}

Int parseRicochetSparks(char *args[], int)
{
	TheWritableGlobalData->m_useRicochetSparks = TRUE;
	return 1;
}

Int parseNoRicochetSparks(char *args[], int)
{
	TheWritableGlobalData->m_useRicochetSparks = FALSE;
	return 1;
}

Int parseExplosionSparks(char *args[], int)
{
	TheWritableGlobalData->m_useExplosionSparks = TRUE;
	return 1;
}

Int parseNoExplosionSparks(char *args[], int)
{
	TheWritableGlobalData->m_useExplosionSparks = FALSE;
	return 1;
}

Int parseMuzzleLights(char *args[], int)
{
	TheWritableGlobalData->m_useMuzzleLights = TRUE;
	return 1;
}

Int parseNoMuzzleLights(char *args[], int)
{
	TheWritableGlobalData->m_useMuzzleLights = FALSE;
	return 1;
}

Int parseCollapseFX(char *args[], int)
{
	TheWritableGlobalData->m_useCollapseFX = TRUE;
	return 1;
}

Int parseNoCollapseFX(char *args[], int)
{
	TheWritableGlobalData->m_useCollapseFX = FALSE;
	return 1;
}

Int parseTracerGlow(char *args[], int)
{
	TheWritableGlobalData->m_useTracerGlow = TRUE;
	return 1;
}

Int parseNoTracerGlow(char *args[], int)
{
	TheWritableGlobalData->m_useTracerGlow = FALSE;
	return 1;
}

Int parseGroundGlow(char *args[], int)
{
	TheWritableGlobalData->m_useGroundGlow = TRUE;
	return 1;
}

Int parseNoGroundGlow(char *args[], int)
{
	TheWritableGlobalData->m_useGroundGlow = FALSE;
	return 1;
}

Int parseLensFlare(char *args[], int)
{
	TheWritableGlobalData->m_useLensFlare = TRUE;
	return 1;
}

Int parseNoLensFlare(char *args[], int)
{
	TheWritableGlobalData->m_useLensFlare = FALSE;
	return 1;
}

Int parseLensFlareStrength(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_lensFlareStrength = clamp(0, atoi(args[1]), 1000) / 100.0f;
	}
	return 2;
}

Int parseGroundDetail(char *args[], int)
{
	TheWritableGlobalData->m_useGroundDetail = TRUE;
	return 1;
}

Int parseNoGroundDetail(char *args[], int)
{
	TheWritableGlobalData->m_useGroundDetail = FALSE;
	return 1;
}

// TheSuperHackers @feature Judgement 17/12/2026 Dynamic lights per pixel on the terrain (Grafik C1).
Int parsePixelLights(char *args[], int)
{
	TheWritableGlobalData->m_usePixelLights = TRUE;
	return 1;
}

Int parseNoPixelLights(char *args[], int)
{
	TheWritableGlobalData->m_usePixelLights = FALSE;
	return 1;
}

// TheSuperHackers @feature Judgement 17/12/2026 Soft shadows from a shadow map of the sun (Grafik C2).
Int parseShadowMaps(char *args[], int)
{
	TheWritableGlobalData->m_useShadowMaps = TRUE;
	return 1;
}

// TheSuperHackers @feature Judgement 30/12/2026 Ambient occlusion (Grafik C3).
Int parseSsao(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_ambientOcclusion = stricmp(args[1], "off") == 0 ? 0 : (stricmp(args[1], "low") == 0 ? 1 : 2);
		return 2;
	}
	return 1;
}

Int parseNoSsao(char *args[], int)
{
	TheWritableGlobalData->m_ambientOcclusion = 0;
	return 1;
}

Int parseSsaoRadius(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_ambientOcclusionRadius = clamp(1.0f, (Real)atof(args[1]), 200.0f);
		return 2;
	}
	return 1;
}

Int parseSsaoStrength(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_ambientOcclusionStrength = clamp(0.0f, (Real)atof(args[1]) / 100.0f, 1.0f);
		return 2;
	}
	return 1;
}

Int parseSsaoDebug(char *args[], int)
{
	TheWritableGlobalData->m_ambientOcclusionDebug = TRUE;
	return 1;
}

// TheSuperHackers @feature Judgement 30/12/2026 Water with depth, mirror and foam (Grafik C4).
Int parseWaterSurface(char *args[], int)
{
	TheWritableGlobalData->m_useWaterSurface = TRUE;
	return 1;
}

Int parseNoWaterSurface(char *args[], int)
{
	TheWritableGlobalData->m_useWaterSurface = FALSE;
	return 1;
}

// TheSuperHackers @feature Judgement 30/12/2026 Lit windows and lamps at night (Grafik A3).
Int parseNightWindows(char *args[], int)
{
	TheWritableGlobalData->m_useNightWindows = TRUE;
	return 1;
}

Int parseNoNightWindows(char *args[], int)
{
	TheWritableGlobalData->m_useNightWindows = FALSE;
	return 1;
}

Int parseNightWindowStrength(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_nightWindowStrength = clamp(0.0f, (Real)atof(args[1]) / 100.0f, 3.0f);
		return 2;
	}
	return 1;
}

// TheSuperHackers @feature Judgement 30/12/2026 Relief and gloss of buildings and vehicles (Grafik A3).
Int parseSurfaceDetail(char *args[], int)
{
	TheWritableGlobalData->m_useSurfaceDetail = TRUE;
	return 1;
}

Int parseNoSurfaceDetail(char *args[], int)
{
	TheWritableGlobalData->m_useSurfaceDetail = FALSE;
	return 1;
}

Int parseSurfaceBump(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_surfaceBump = clamp(0.0f, (Real)atof(args[1]), 5.0f);
		return 2;
	}
	return 1;
}

Int parseSurfaceGloss(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_surfaceGloss = clamp(0.0f, (Real)atof(args[1]) / 100.0f, 4.0f);
		return 2;
	}
	return 1;
}

Int parseSurfaceSky(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_surfaceSky = clamp(0.0f, (Real)atof(args[1]) / 100.0f, 4.0f);
		return 2;
	}
	return 1;
}

// TheSuperHackers @feature Judgement 30/12/2026 Sharpness and colour grading (Grafik C3).
Int parseSharpening(char *args[], int)
{
	TheWritableGlobalData->m_useSharpening = TRUE;
	return 1;
}

Int parseNoSharpening(char *args[], int)
{
	TheWritableGlobalData->m_useSharpening = FALSE;
	return 1;
}

Int parseSharpness(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_sharpness = clamp(0.0f, (Real)atof(args[1]) / 100.0f, 1.0f);
		return 2;
	}
	return 1;
}

Int parseColorGrading(char *args[], int)
{
	TheWritableGlobalData->m_useColorGrading = TRUE;
	return 1;
}

Int parseNoColorGrading(char *args[], int)
{
	TheWritableGlobalData->m_useColorGrading = FALSE;
	return 1;
}

Int parseGradingStrength(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_colorGrading = clamp(0.0f, (Real)atof(args[1]) / 100.0f, 1.0f);
		return 2;
	}
	return 1;
}

Int parseNoPreloadSides(char *args[], int)
{
	TheWritableGlobalData->m_preloadSides = FALSE;
	return 1;
}

Int parseNoShadowMaps(char *args[], int)
{
	TheWritableGlobalData->m_useShadowMaps = FALSE;
	return 1;
}

// TheSuperHackers @performance Judgement 24/12/2026 Deform the figures on the CPU as before (to compare).
Int parseNoGpuSkins(char *args[], int)
{
	TheWritableGlobalData->m_useGpuSkins = FALSE;
	return 1;
}

Int parseBloomDebug(char *args[], int)
{
	TheWritableGlobalData->m_bloomDebug = TRUE;
	return 1;
}

Int parseBloomThreshold(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_bloomThreshold = clamp(0, atoi(args[1]), 100) / 100.0f;
	}
	return 2;
}

Int parseBloomSourceLimit(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_bloomSourceLimit = clamp(0, atoi(args[1]), 1000) / 100.0f;
	}
	return 2;
}

Int parseBloomLimit(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_bloomLimit = clamp(0, atoi(args[1]), 1000) / 100.0f;
	}
	return 2;
}

Int parseBloomStrength(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_bloomStrength = clamp(0, atoi(args[1]), 300) / 100.0f;
	}
	return 2;
}

//=============================================================================
//=============================================================================
Int parseNoMusic(char *args[], int)
{
	TheWritableGlobalData->m_musicOn = false;

	return 1;
}


//=============================================================================
//=============================================================================
Int parseNoVideo(char *args[], int)
{
	TheWritableGlobalData->m_videoOn = false;

	return 1;
}

//=============================================================================
//=============================================================================
Int parseFPUPreserve(char *args[], int argc)
{
	if (argc > 1)
	{
		Render_Preserve_FPU = atoi(args[1]);
	}
	return 2;
}

//=============================================================================
//=============================================================================
Int parseUseWaveEditor(char *args[], int num)
{
	TheWritableGlobalData->m_usingWaterTrackEditor = TRUE;

	return 1;
}

//=============================================================================
//=============================================================================
Int parseFullViewport(char *args[], int num)
{
	TheWritableGlobalData->m_viewportHeightScale = 1.0f;

	return 1;
}

#if defined(RTS_DEBUG)

//=============================================================================
//=============================================================================
Int parseUseCSF(char *args[], int)
{
	g_useStringFile = FALSE;
	return 1;
}

//=============================================================================
//=============================================================================
Int parseNoInputDisable(char *args[], int)
{
	TheWritableGlobalData->m_disableScriptedInputDisabling = true;

	return 1;
}

//=============================================================================
//=============================================================================
Int parseNoFade(char *args[], int)
{
	TheWritableGlobalData->m_disableCameraFade = true;

	return 1;
}

//=============================================================================
//=============================================================================
Int parseNoMilCap(char *args[], int)
{
	TheWritableGlobalData->m_disableMilitaryCaption = true;

	return 1;
}
#endif // RTS_DEBUG

//=============================================================================
//=============================================================================
Int parseDebugCRCFromFrame(char *args[], int argc)
{
#ifdef DEBUG_CRC
	if (argc > 1)
	{
		TheCRCFirstFrameToLog = atoi(args[1]);
	}
#endif
	return 2;
}

//=============================================================================
//=============================================================================
Int parseDebugCRCUntilFrame(char *args[], int argc)
{
#ifdef DEBUG_CRC
	if (argc > 1)
	{
		TheCRCLastFrameToLog = atoi(args[1]);
	}
#endif
	return 2;
}

//=============================================================================
//=============================================================================
Int parseKeepCRCSave(char *args[], int argc)
{
#ifdef DEBUG_CRC
	g_keepCRCSaves = TRUE;
#endif
	return 1;
}

//=============================================================================
//=============================================================================
Int parseSaveDebugCRCPerFrame(char* args[], int argc)
{
#ifdef DEBUG_CRC
	if (argc > 1)
	{
		g_saveDebugCRCPerFrame = TRUE;
		g_saveDebugCRCPerFrameDir = args[1];
		if (TheCRCFirstFrameToLog == -1)
			TheCRCFirstFrameToLog = 0;
	}
#endif
	return 2;
}

//=============================================================================
//=============================================================================
Int parseCRCLogicModuleData(char *args[], int argc)
{
#ifdef DEBUG_CRC
	g_crcModuleDataFromLogic = TRUE;
#endif
	return 1;
}

//=============================================================================
//=============================================================================
Int parseCRCClientModuleData(char *args[], int argc)
{
#ifdef DEBUG_CRC
	g_crcModuleDataFromClient = TRUE;
#endif
	return 1;
}

//=============================================================================
//=============================================================================
Int parseClientDeepCRC(char *args[], int argc)
{
#ifdef DEBUG_CRC
	g_clientDeepCRC = TRUE;
#endif
	return 1;
}

//=============================================================================
//=============================================================================
Int parseVerifyClientCRC(char *args[], int argc)
{
#ifdef DEBUG_CRC
	g_verifyClientCRC = TRUE;
#endif
	return 1;
}

//=============================================================================
//=============================================================================
Int parseLogObjectCRCs(char *args[], int argc)
{
#ifdef DEBUG_CRC
	g_logObjectCRCs = TRUE;
#endif
	return 1;
}

//=============================================================================
//=============================================================================
Int parseNetCRCInterval(char *args[], int argc)
{
#if defined(DEBUG_CRC) && !RETAIL_COMPATIBLE_NETWORKING
	if (argc > 1)
	{
		NET_CRC_INTERVAL = atoi(args[1]);
	}
#endif
	return 2;
}

//=============================================================================
//=============================================================================
Int parseReplayCRCInterval(char *args[], int argc)
{
#ifdef DEBUG_CRC
	if (argc > 1)
	{
		REPLAY_CRC_INTERVAL = atoi(args[1]);
	}
#endif
	return 2;
}

//=============================================================================
//=============================================================================
Int parseNoDraw(char *args[], int argc)
{
#ifdef DEBUG_CRC
	TheWritableGlobalData->m_noDraw = TRUE;
#endif
	return 1;
}

#if defined(RTS_DEBUG)

//=============================================================================
//=============================================================================
Int parseLogToConsole(char *args[], int)
{
#ifdef ALLOW_DEBUG_UTILS
	DebugSetFlags(DebugGetFlags() | DEBUG_FLAG_LOG_TO_CONSOLE);
#endif
	return 1;
}

#endif // RTS_DEBUG

//=============================================================================
//=============================================================================
Int parseNoAudio(char *args[], int)
{
	TheWritableGlobalData->m_audioOn = false;
	TheWritableGlobalData->m_speechOn = false;
	TheWritableGlobalData->m_soundsOn = false;
	TheWritableGlobalData->m_musicOn = false;

	return 1;
}

//=============================================================================
//=============================================================================
// Silence through volume 0 only. Audio stays on, so every audio event takes the same
// path as with sound, including the draws from the logic random generator that
// AudioEventRTS::generateFilename makes for scripted sounds in retail compatible builds.
// -noaudio returns before those draws and therefore breaks replays.
Int parseMute(char *args[], int)
{
	TheWritableGlobalData->m_muteAudio = TRUE;

	return 1;
}

//=============================================================================
//=============================================================================
Int parseNoWin(char *args[], int)
{
	TheWritableGlobalData->m_windowed = false;

	return 1;
}

Int parseFullVersion(char *args[], int num)
{
	if (TheVersion && num > 1)
	{
		TheVersion->setShowFullVersion(atoi(args[1]) != 0);
	}
	return 1;
}

Int parseNoShadows(char *args[], int)
{
	TheWritableGlobalData->m_useShadowVolumes = false;
	TheWritableGlobalData->m_useShadowDecals = false;

	return 1;
}

Int parseMapName(char *args[], int num)
{
	if (num == 2)
	{
		TheWritableGlobalData->m_mapName.set( args[ 1 ] );
		ConvertShortMapPathToLongMapPath(TheWritableGlobalData->m_mapName);
	}
	return 1;
}

Int parseHeadless(char *args[], int num)
{
	TheWritableGlobalData->m_headless = TRUE;
	TheWritableGlobalData->m_playIntro = FALSE;
	TheWritableGlobalData->m_playSizzle = FALSE;

	// TheSuperHackers @fix bobtista 03/02/2026 Set Render_Is_Windowed to false in headless
	// mode so that ignoringAsserts() works correctly throughout the entire process lifetime,
	// including during shutdown after TheGlobalData has been destroyed.
	extern bool Render_Is_Windowed;
	Render_Is_Windowed = false;

	return 1;
}

Int parseReplay(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_simulateReplays.push_back(args[1]);

		TheWritableGlobalData->m_playIntro = FALSE;
		TheWritableGlobalData->m_playSizzle = FALSE;
		TheWritableGlobalData->m_shellMapOn = FALSE;

		// Make replay playback possible while other clients (possible retail) are running
		rts::ClientInstance::setMultiInstance(TRUE);
		rts::ClientInstance::skipPrimaryInstance();

		return 2;
	}
	return 1;
}

// -captureFrames 300,900,1800 : save the picture at these logic frames, quit after the last
Int parseCaptureFrames(char *args[], int num)
{
	if (num > 1)
	{
		TheFrameCapture.frames.clear();
		for (const char* p = args[1]; *p; )
		{
			char* end = nullptr;
			const unsigned long frame = strtoul(p, &end, 10);
			if (end == p)
				break;
			TheFrameCapture.frames.push_back(static_cast<UnsignedInt>(frame));
			p = (*end == ',') ? end + 1 : end;
		}
		std::sort(TheFrameCapture.frames.begin(), TheFrameCapture.frames.end());

		// The same replay must give the same picture on every run: the recorded camera
		// (deterministic, since the frame pacer runs on a fixed clock while capturing)
		// and no wall clock, frame rate or latency text. Parsed after the user
		// preferences, so this wins.
		TheWritableGlobalData->m_useCameraInReplay = TRUE;
		TheWritableGlobalData->m_renderFpsFontSize = 0;
		TheWritableGlobalData->m_systemTimeFontSize = 0;
		TheWritableGlobalData->m_networkLatencyFontSize = 0;
		return 2;
	}
	return 1;
}

// -captureFastForward : with -captureFrames and -replay, play the replay with its fast forward (the
// F key) until 10 seconds before the first capture, so captures late in a replay take less time.
Int parseCaptureFastForward(char *args[], int num)
{
	TheFrameCapture.fastForward = TRUE;
	return 1;
}

// -captureDir C:\shots : folder for the pictures of -captureFrames
Int parseCaptureDir(char *args[], int num)
{
	if (num > 1)
	{
		TheFrameCapture.directory = args[1];
		return 2;
	}
	return 1;
}

Int parseJobs(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_simulateReplayJobs = atoi(args[1]);
		if (TheGlobalData->m_simulateReplayJobs < SIMULATE_REPLAYS_SEQUENTIAL || TheGlobalData->m_simulateReplayJobs == 0)
		{
			printf("Invalid number of jobs: %d\n", TheGlobalData->m_simulateReplayJobs);
			exit(1);
		}
		return 2;
	}
	return 1;
}

Int parseUseCwd(char *[], int)
{
	// -useCwd restores the startup working directory.
	rts::WorkingDirectory::setStartupWorkingDirectory();
	return 1;
}

Int parseSetCwd(char *args[], int num)
{
	// -setCwd <path> overrides the working directory.
	if (num > 1)
	{
		rts::WorkingDirectory::setCustomWorkingDirectory(args[1]);
		return 2;
	}
	return 1;
}

Int parseXRes(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_xResolution = atoi(args[1]);
		return 2;
	}
	return 1;
}

Int parseYRes(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_yResolution = atoi(args[1]);
		return 2;
	}
	return 1;
}

#if defined(RTS_DEBUG)
//=============================================================================
//=============================================================================
Int parseLatencyAverage(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_latencyAverage = atoi(args[1]);
	}
	return 2;
}

//=============================================================================
//=============================================================================
Int parseLatencyAmplitude(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_latencyAmplitude = atoi(args[1]);
	}
	return 2;
}

//=============================================================================
//=============================================================================
Int parseLatencyPeriod(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_latencyPeriod = atoi(args[1]);
	}
	return 2;
}

//=============================================================================
//=============================================================================
Int parseLatencyNoise(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_latencyNoise = atoi(args[1]);
	}
	return 2;
}

//=============================================================================
//=============================================================================
Int parsePacketLoss(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_packetLoss = atoi(args[1]);
	}
	return 2;
}

//=============================================================================
//=============================================================================
Int parseLowDetail(char *args[], int num)
{
	TheWritableGlobalData->m_terrainLOD = TERRAIN_LOD_MIN;

	return 1;
}

//=============================================================================
//=============================================================================
Int parseNoDynamicLOD(char *args[], int num)
{
	TheWritableGlobalData->m_enableDynamicLOD = FALSE;

	return 1;
}

//=============================================================================
//=============================================================================
Int parseNoStaticLOD(char *args[], int num)
{
	TheWritableGlobalData->m_enableStaticLOD = FALSE;

	return 1;
}

//=============================================================================
Int parseNoViewLimit(char *args[], int)
{
	TheWritableGlobalData->m_useCameraConstraints = FALSE;

	return 1;
}

Int parseWireframe(char *args[], int)
{
	TheWritableGlobalData->m_wireframe = TRUE;

	return 1;
}

Int parseShowCollision(char *args[], int)
{
	TheWritableGlobalData->m_showCollisionExtents = TRUE;

	return 1;
}

Int parseNoShowClientPhysics(char *args[], int)
{
	TheWritableGlobalData->m_showClientPhysics = FALSE;

	return 1;
}

Int parseShowTerrainNormals(char *args[], int)
{
	TheWritableGlobalData->m_showTerrainNormals = TRUE;

	return 1;
}

Int parseStateMachineDebug(char *args[], int)
{
	TheWritableGlobalData->m_stateMachineDebug = TRUE;

	return 1;
}

Int parseJabber(char *args[], int)
{
	TheWritableGlobalData->m_jabberOn = TRUE;

	return 1;
}

Int parseMunkee(char *args[], int)
{
	TheWritableGlobalData->m_munkeeOn = TRUE;

	return 1;
}
#endif // defined(RTS_DEBUG)

Int parseScriptDebug(char *args[], int)
{
	TheWritableGlobalData->m_scriptDebug = TRUE;
	TheWritableGlobalData->m_winCursors = TRUE;

	return 1;
}

Int parseParticleEdit(char *args[], int)
{
	TheWritableGlobalData->m_particleEdit = TRUE;
	TheWritableGlobalData->m_winCursors = TRUE;
	TheWritableGlobalData->m_windowed = TRUE;

	return 1;
}


Int parseBuildMapCache(char *args[], int)
{
	TheWritableGlobalData->m_buildMapCache = true;

	return 1;
}


#if defined(RTS_DEBUG) || defined(_ALLOW_DEBUG_CHEATS_IN_RELEASE)
Int parsePreload( char *args[], int num )
{
	TheWritableGlobalData->m_preloadAssets = TRUE;

	return 1;
}
#endif


#if defined(RTS_DEBUG)
Int parseDisplayDebug(char *args[], int)
{
	TheWritableGlobalData->m_displayDebug = TRUE;

	return 1;
}

Int parseFile(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_initialFile = args[1];
		ConvertShortMapPathToLongMapPath(TheWritableGlobalData->m_initialFile);
	}
	return 2;
}


Int parsePreloadEverything( char *args[], int num )
{
	TheWritableGlobalData->m_preloadAssets = TRUE;
	TheWritableGlobalData->m_preloadEverything = TRUE;

	return 1;
}

Int parseLogAssets( char *args[], int num )
{
	FILE *logfile=fopen("PreloadedAssets.txt","w");
	if (logfile)	//clear the file
		fclose(logfile);
	TheWritableGlobalData->m_preloadReport = TRUE;

	return 1;
}

/// begin stuff for VTUNE
Int parseVTune ( char *args[], int num )
{
	TheWritableGlobalData->m_vTune = TRUE;

	return 1;
}
/// end stuff for VTUNE

#endif // defined(RTS_DEBUG)

Int parseLoadSave(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_loadSaveGame = args[1];
		TheWritableGlobalData->m_shellMapOn = FALSE;
		TheWritableGlobalData->m_playIntro = FALSE;
		TheWritableGlobalData->m_playSizzle = FALSE;

		return 2;
	}
	return 1;
}

Int parseLoadReplay(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_loadReplayGame = args[1];
		TheWritableGlobalData->m_shellMapOn = FALSE;
		TheWritableGlobalData->m_playIntro = FALSE;
		TheWritableGlobalData->m_playSizzle = FALSE;

		return 2;
	}
	return 1;
}

Int parseJoinLAN(char *args[], int num)
{
	if (num > 1)
	{
		// Only take a complete IPv4 address, so the direct connect screen gets nothing it cannot parse.
		Int ip1, ip2, ip3, ip4;
		char rest;
		if (sscanf(args[1], "%d.%d.%d.%d%c", &ip1, &ip2, &ip3, &ip4, &rest) == 4
			&& ip1 >= 0 && ip1 <= 255 && ip2 >= 0 && ip2 <= 255 && ip3 >= 0 && ip3 <= 255 && ip4 >= 0 && ip4 <= 255)
		{
			TheWritableGlobalData->m_joinLANAddress.format("%d.%d.%d.%d", ip1, ip2, ip3, ip4);
			TheWritableGlobalData->m_playIntro = FALSE;
			TheWritableGlobalData->m_playSizzle = FALSE;
		}
		return 2;
	}
	return 1;
}

Int parseLobby(char *args[], int num)
{
	if (num > 1)
	{
		if (!OnlineLobby::setAddress(args[1]))
		{
			DEBUG_LOG(("-lobby: the address is too long, the game uses the usual server"));
		}
		return 2;
	}
	return 1;
}

Int parseRelay(char *args[], int num)
{
	if (num > 2)
	{
		if (!NetRelay::configure(args[1], args[2]))
		{
			DEBUG_LOG(("-relay: malformed address or ticket, the game stays on the local network"));
		}
		return 3;
	}
	return 1;
}

Int parseIgnoreReplaySyncErrors(char *args[], int)
{
	TheDebugIgnoreReplaySyncErrors = true;

	return 1;
}

//=============================================================================
//=============================================================================

Int parseNoFX(char *args[], int)
{
	TheWritableGlobalData->m_useFX = FALSE;

	return 1;
}

#if defined(RTS_DEBUG) && ENABLE_CONFIGURABLE_SHROUD
Int parseNoShroud(char *args[], int)
{
	TheWritableGlobalData->m_shroudOn = FALSE;

	return 1;
}
#endif

Int parseForceBenchmark(char *args[], int)
{
	TheWritableGlobalData->m_forceBenchmark = TRUE;

	return 1;
}

Int parseNoMoveCamera(char *args[], int)
{
	TheWritableGlobalData->m_disableCameraMovement = true;

	return 1;
}

#if defined(RTS_DEBUG)
Int parseNoCinematic(char *args[], int)
{
	TheWritableGlobalData->m_disableCameraMovement = true;
	TheWritableGlobalData->m_disableMilitaryCaption = true;
	TheWritableGlobalData->m_disableCameraFade = true;
	TheWritableGlobalData->m_disableScriptedInputDisabling = true;

	return 1;
}
#endif

Int parseSync(char *args[], int)
{
	TheDebugIgnoreSyncErrors = true;

	return 1;
}

Int parseNoShellMap(char *args[], int)
{
	TheWritableGlobalData->m_shellMapOn = FALSE;

	return 1;
}

Int parseNoLogo(char *args[], int)
{
	TheWritableGlobalData->m_playIntro = FALSE;
	TheWritableGlobalData->m_playSizzle = FALSE;

	return 1;
}

Int parseShellMap(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_shellMapName = args[1];
	}
	return 2;
}

Int parseNoWindowAnimation(char *args[], int num)
{
	TheWritableGlobalData->m_animateWindows = FALSE;

	return 1;
}

Int parseWinCursors(char *args[], int num)
{
	TheWritableGlobalData->m_winCursors = TRUE;

	return 1;
}

Int parseQuickStart( char *args[], int num )
{
	parseNoLogo( args, num );
	parseNoShellMap( args, num );
	parseNoWindowAnimation( args, num );
	return 1;
}

Int parseConstantDebug( char *args[], int num )
{
	TheWritableGlobalData->m_constantDebugUpdate = TRUE;

	return 1;
}

#if defined(RTS_DEBUG)
Int parseExtraLogging( char *args[], int num )
{
	TheWritableGlobalData->m_extraLogging = TRUE;

	return 1;
}
#endif

//-allAdvice feature
/*
Int parseAllAdvice( char *args[], int num )
{
	TheWritableGlobalData->m_allAdvice = TRUE;

	return 1;
}
*/

Int parseShowTeamDot( char *args[], int num )
{
	TheWritableGlobalData->m_showTeamDot = TRUE;

	return 1;
}


#if defined(RTS_DEBUG)
Int parseSelectAll( char *args[], int num )
{
	TheWritableGlobalData->m_allowUnselectableSelection = TRUE;

	return 1;
}
#endif


Int parseSeed(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_fixedSeed = atoi(args[1]);
	}
	return 2;
}

Int parseIncrAGPBuf(char *args[], int num)
{
	TheWritableGlobalData->m_incrementalAGPBuf = TRUE;

	return 1;
}

Int parseNetMinPlayers(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_netMinPlayers = atoi(args[1]);
	}
	return 2;
}

Int parsePlayStats(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_playStats  = atoi(args[1]);
	}
	return 2;
}

Int parseDemoLoadScreen(char *args[], int num)
{
	TheWritableGlobalData->m_loadScreenDemo = TRUE;

	return 1;
}

#if defined(RTS_DEBUG)
Int parseSaveStats(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_saveStats = TRUE;
		TheWritableGlobalData->m_baseStatsDir = args[1];
	}
	return 2;
}
#endif

#if defined(RTS_DEBUG)
Int parseSaveAllStats(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_saveStats = TRUE;
		TheWritableGlobalData->m_baseStatsDir = args[1];
		TheWritableGlobalData->m_saveAllStats = TRUE;
	}
	return 2;
}
#endif

#if defined(RTS_DEBUG)
Int parseLocalMOTD(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_useLocalMOTD = TRUE;
		TheWritableGlobalData->m_MOTDPath = args[1];
	}
	return 2;
}
#endif

#if defined(RTS_DEBUG)
Int parseCameraDebug(char *args[], int num)
{
	TheWritableGlobalData->m_debugCamera = TRUE;

	return 1;
}
#endif

#if defined(RTS_DEBUG)
Int parseBenchmark(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_benchmarkTimer = atoi(args[1]);
		TheWritableGlobalData->m_playStats  = atoi(args[1]);
	}
	return 2;
}
#endif

#if defined(RTS_DEBUG)
#ifdef DUMP_PERF_STATS
Int parseStats(char *args[], int num)
{
	if (num > 1)
	{
		TheWritableGlobalData->m_dumpStatsAtInterval = TRUE;
		TheWritableGlobalData->m_statsInterval  = atoi(args[1]);
	}
	return 2;
}
#endif
#endif

#ifdef DEBUG_CRASHING
Int parseIgnoreAsserts(char *args[], int num)
{
	if (num > 0)
	{
		TheWritableGlobalData->m_debugIgnoreAsserts = true;
	}
	return 1;
}
#endif

#ifdef DEBUG_STACKTRACE
Int parseIgnoreStackTrace(char *args[], int num)
{
	if (num > 0)
	{
		TheWritableGlobalData->m_debugIgnoreStackTrace = true;
	}
	return 1;
}
#endif

// TheSuperHackers @feature Kollege 15/12/2026 -fps and -noFPSLimit are available in every build now: the
// render frame rate no longer sets the game speed, so the user may choose it.
Int parseFPSLimit(char *args[], int num)
{
	if (num > 1)
	{
		const Int fps = atoi(args[1]);
		if (fps > 0)
		{
			TheWritableGlobalData->m_framesPerSecondLimit = fps;
			TheWritableGlobalData->m_useFpsLimit = true;
		}
	}
	return 2;
}

Int parseNoFPSLimit(char *args[], int num)
{
	TheWritableGlobalData->m_useFpsLimit = false;
	// TheSuperHackers @tweak Kollege 15/12/2026 The uncapped value, so the frame rate display shows no limit.
	TheWritableGlobalData->m_framesPerSecondLimit = RenderFpsPreset::UncappedFpsValue;

	return 1;
}

// TheSuperHackers @performance Judgement 19/12/2026 -particleThreads <n> sets the worker threads for the particles:
// 0 updates them on the main thread only, as before. Without it, one less than the number of processor cores is used.
Int parseParticleThreads(char *args[], int num)
{
	if (num > 1)
	{
		ParallelFor::setWorkerCount(atoi(args[1]));
	}
	return 2;
}

Int parseDumpAssetUsage(char *args[], int num)
{
	TheWritableGlobalData->m_dumpAssetUsage = true;

	return 1;
}

Int parseJumpToFrame(char *args[], int num)
{
	if (num > 1)
	{
		parseNoFPSLimit(args, num);
		TheWritableGlobalData->m_noDraw = atoi(args[1]);
		return 2;
	}
	return 1;
}

Int parseUpdateImages(char *args[], int num)
{
	TheWritableGlobalData->m_shouldUpdateTGAToDDS = TRUE;

	return 1;
}

Int parseMod(char *args[], Int num)
{
	if (num > 1)
	{
		AsciiString modPath = args[1];
		if (strchr(modPath.str(), ':') || modPath.startsWith("/") || modPath.startsWith("\\"))
		{
			// full path passed in.  Don't append base path.
		}
		else
		{
			modPath.format("%s%s", TheGlobalData->getPath_UserData().str(), args[1]);
		}
		DEBUG_LOG(("Looking for mod '%s'", modPath.str()));

		if (!TheLocalFileSystem->doesFileExist(modPath.str()))
		{
			DEBUG_LOG(("Mod does not exist."));
			return 2; // no such file/dir.
		}

		// now check for dir-ness
		struct _stat statBuf;
		if (_stat(modPath.str(), &statBuf) != 0)
		{
			DEBUG_LOG(("Could not _stat() mod."));
			return 2; // could not stat the file/dir.
		}

		if (statBuf.st_mode & _S_IFDIR)
		{
			if (!modPath.endsWith("\\") && !modPath.endsWith("/"))
				modPath.concat('\\');
			DEBUG_LOG(("Mod dir is '%s'.", modPath.str()));
			TheWritableGlobalData->m_modDir = modPath;
		}
		else
		{
			DEBUG_LOG(("Mod file is '%s'.", modPath.str()));
			TheWritableGlobalData->m_modBIG = modPath;
		}

		return 2;
	}
	return 1;
}

#ifdef DEBUG_LOGGING
Int parseSetDebugLevel(char *args[], int num)
{
	if (num > 1)
	{
		AsciiString val = args[1];
		for (Int i=0; i<DEBUG_LEVEL_MAX; ++i)
		{
			if (val == TheDebugLevels[i])
			{
				DebugLevelMask |= 1<<i;
				break;
			}
		}
	}
	return 2;
}

Int parseClearDebugLevel(char *args[], int num)
{
	if (num > 1)
	{
		AsciiString val = args[1];
		for (Int i=0; i<DEBUG_LEVEL_MAX; ++i)
		{
			if (val == TheDebugLevels[i])
			{
				DebugLevelMask &= ~(1<<i);
				break;
			}
		}
	}
	return 2;
}
#endif

// Initial Params are parsed before Windows Creation.
// Note that except for TheGlobalData, no other global objects exist yet when these are parsed.
static CommandLineParam paramsForStartup[] =
{
	{ "-win", parseWin },
	{ "-fullscreen", parseNoWin },

	// TheSuperHackers @feature helmutbuhler 11/04/2025
	// This runs the game without a window, graphics, input and audio. You can combine this with -replay
	{ "-headless", parseHeadless },

	// TheSuperHackers @feature helmutbuhler 13/04/2025
	// Play back a replay. Pass the filename including .rep afterwards.
	// You can pass this multiple times to play back multiple replays.
	// You can also include wildcards. The file must be in the replay folder or in a subfolder.
	{ "-replay", parseReplay },

	// TheSuperHackers @feature helmutbuhler 23/05/2025
	// Simulate each replay in a separate process and use 1..N processes at the same time.
	// (If you have 4 cores, call it with -jobs 4)
	// If you do not call this, all replays will be simulated in sequence in the same process.
	{ "-jobs", parseJobs },

	// TheSuperHackers @feature CryoTheRenegade 14/08/2026
	// Use the current working directory as provided by the OS, or an explicit path.
	// The last successful selection wins; otherwise use the executable directory.
	{ "-setCwd", parseSetCwd },
	{ "-useCwd", parseUseCwd },
};

// These Params are parsed during Engine Init before INI data is loaded
static CommandLineParam paramsForEngineInit[] =
{
	{ "-captureFrames", parseCaptureFrames },
	{ "-captureFastForward", parseCaptureFastForward },
	{ "-captureDir", parseCaptureDir },
	{ "-nologo", parseNoLogo }, // TheSuperHackers @tweak Is now available in Release builds.
	{ "-noshellmap", parseNoShellMap },
	{ "-noShellAnim", parseNoWindowAnimation }, // TheSuperHackers @tweak Is now available in Release builds.
	{ "-bloom", parseBloom },
	{ "-noBloom", parseNoBloom },
	{ "-bloomStrength", parseBloomStrength },
	{ "-bloomThreshold", parseBloomThreshold },
	{ "-bloomLimit", parseBloomLimit },
	{ "-bloomSourceLimit", parseBloomSourceLimit },
	{ "-bloomDebug", parseBloomDebug },
	{ "-softParticles", parseSoftParticles },
	{ "-noSoftParticles", parseNoSoftParticles },
	{ "-softParticleDistance", parseSoftParticleDistance },
	{ "-textureFilter", parseTextureFilter },
	{ "-anisotropy", parseAnisotropy },
	{ "-groundDetail", parseGroundDetail },
	{ "-noGroundDetail", parseNoGroundDetail },
	{ "-pixelLights", parsePixelLights },
	{ "-noPixelLights", parseNoPixelLights },
	{ "-shadowMaps", parseShadowMaps },
	{ "-waterSurface", parseWaterSurface },
	{ "-noWaterSurface", parseNoWaterSurface },
	{ "-nightWindows", parseNightWindows },
	{ "-noNightWindows", parseNoNightWindows },
	{ "-nightWindowStrength", parseNightWindowStrength },
	{ "-surfaceDetail", parseSurfaceDetail },
	{ "-noSurfaceDetail", parseNoSurfaceDetail },
	{ "-surfaceBump", parseSurfaceBump },
	{ "-surfaceGloss", parseSurfaceGloss },
	{ "-surfaceSky", parseSurfaceSky },
	{ "-sharpening", parseSharpening },
	{ "-noSharpening", parseNoSharpening },
	{ "-sharpness", parseSharpness },
	{ "-colorGrading", parseColorGrading },
	{ "-noColorGrading", parseNoColorGrading },
	{ "-gradingStrength", parseGradingStrength },
	{ "-ssao", parseSsao },
	{ "-noSsao", parseNoSsao },
	{ "-ssaoRadius", parseSsaoRadius },
	{ "-ssaoStrength", parseSsaoStrength },
	{ "-ssaoDebug", parseSsaoDebug },
	{ "-noShadowMaps", parseNoShadowMaps },
	{ "-noPreloadSides", parseNoPreloadSides },
	{ "-noGpuSkins", parseNoGpuSkins },
	{ "-shockwaves", parseShockwaves },
	{ "-noShockwaves", parseNoShockwaves },
	{ "-heatShimmer", parseHeatShimmer },
	{ "-noHeatShimmer", parseNoHeatShimmer },
	{ "-damageMarks", parseDamageMarks },
	{ "-noDamageMarks", parseNoDamageMarks },
	{ "-damageDebris", parseDamageDebris },
	{ "-noDamageDebris", parseNoDamageDebris },
	{ "-smolder", parseSmolder },
	{ "-noSmolder", parseNoSmolder },
	{ "-explosionLights", parseExplosionLights },
	{ "-noExplosionLights", parseNoExplosionLights },
	{ "-craters", parseCraters },
	{ "-noCraters", parseNoCraters },
	{ "-vehicleDust", parseVehicleDust },
	{ "-noVehicleDust", parseNoVehicleDust },
	{ "-ricochetSparks", parseRicochetSparks },
	{ "-noRicochetSparks", parseNoRicochetSparks },
	{ "-explosionSparks", parseExplosionSparks },
	{ "-noExplosionSparks", parseNoExplosionSparks },
	{ "-muzzleLights", parseMuzzleLights },
	{ "-noMuzzleLights", parseNoMuzzleLights },
	{ "-collapseFX", parseCollapseFX },
	{ "-noCollapseFX", parseNoCollapseFX },
	{ "-tracerGlow", parseTracerGlow },
	{ "-noTracerGlow", parseNoTracerGlow },
	{ "-groundGlow", parseGroundGlow },
	{ "-noGroundGlow", parseNoGroundGlow },
	{ "-lensFlare", parseLensFlare },
	{ "-noLensFlare", parseNoLensFlare },
	{ "-lensFlareStrength", parseLensFlareStrength },
	{ "-hdTerrain", parseHdTerrain },
	{ "-noHdTerrain", parseNoHdTerrain },
	{ "-hdInterface", parseHdInterface },
	{ "-noHdInterface", parseNoHdInterface },
	{ "-hdEffects", parseHdEffects },
	{ "-noHdEffects", parseNoHdEffects },
	{ "-sharpParticles", parseSharpParticles },
	{ "-noSharpParticles", parseNoSharpParticles },
	{ "-particleMipBias", parseParticleMipBias },
	{ "-sharpModels", parseSharpModels },
	{ "-noSharpModels", parseNoSharpModels },
	{ "-modelMipBias", parseModelMipBias },
	{ "-xres", parseXRes },
	{ "-yres", parseYRes },
	{ "-fullVersion", parseFullVersion },
	{ "-particleEdit", parseParticleEdit },
	{ "-scriptDebug", parseScriptDebug },
	{ "-playStats", parsePlayStats },
	{ "-mod", parseMod },
	{ "-quickstart", parseQuickStart },
	{ "-useWaveEditor", parseUseWaveEditor },

	// TheSuperHackers @feature bobtista 22/07/2026 Load a save game file from the command line.
	{ "-loadsave", parseLoadSave },

	// TheSuperHackers @feature bobtista 08/08/2026 Play a replay file from the command line.
	{ "-loadreplay", parseLoadReplay },

	// TheSuperHackers @feature bobtista 08/08/2026 Continue replay playback on CRC mismatches and only log them.
	{ "-ignoreReplaySyncErrors", parseIgnoreReplaySyncErrors },

	// TheSuperHackers @feature Join the network game hosted at this IPv4 address, as with the direct
	// connect screen. A launcher that lists the games of the network starts the game with it.
	{ "-joinLAN", parseJoinLAN },

	// TheSuperHackers @feature Another server for the list of online games than the usual one, for tests.
	{ "-lobby", parseLobby },

	// TheSuperHackers @feature Play network games through a relay server: address:port and the ticket
	// for one slot of a room. The LAN lobby then shows the players of the room.
	{ "-relay", parseRelay },

	// TheSuperHackers @feature xezon 03/08/2025 Force full viewport for 'Control Bar Pro' Addons like GenTool did it.
	{ "-forcefullviewport", parseFullViewport },

	// Also in release builds: test runs start many games at once and must be silent.
	// Not -noaudio: that skips audio events that draw from the logic random generator.
	{ "-mute", parseMute },

#if defined(RTS_DEBUG)
	{ "-noaudio", parseNoAudio },
	{ "-map", parseMapName },
	{ "-nomusic", parseNoMusic },
	{ "-novideo", parseNoVideo },
	{ "-noLogOrCrash", parseNoLogOrCrash },
	{ "-FPUPreserve", parseFPUPreserve },
	{ "-benchmark", parseBenchmark },
#ifdef DUMP_PERF_STATS
	{ "-stats", parseStats },
#endif
	{ "-saveStats", parseSaveStats },
	{ "-localMOTD", parseLocalMOTD },
	{ "-UseCSF", parseUseCSF },
	{ "-NoInputDisable", parseNoInputDisable },
#endif
#ifdef DEBUG_CRC
	// TheSuperHackers @info helmutbuhler 04/09/2025
	// The following arguments are useful for CRC debugging.
	// Note that you need to have a debug or internal configuration build in order to use this.
	// Release configuration also works if RELEASE_DEBUG_LOGGING is defined in Debug.h
	// Also note that all players need to play in the same configuration, otherwise mismatch will
	// occur almost immediately.
	// Try this if you want to play the game and have useful debug information in case mismatch occurs:
	// -ignoreAsserts -DebugCRCFromFrame 0 -VerifyClientCRC -LogObjectCRCs -NetCRCInterval 1
	// After mismatch occurs, you can examine the logfile and also reproduce the crc from the replay with this (and diff that with the log):
	// -ignoreAsserts -DebugCRCFromFrame xxx -LogObjectCRCs -SaveDebugCRCPerFrame crc

	// After which frame to log crc logging. Call with 0 to log all frames and with -1 to log none (default).
	{ "-DebugCRCFromFrame", parseDebugCRCFromFrame },

	// Last frame to log
	{ "-DebugCRCUntilFrame", parseDebugCRCUntilFrame },

	// Save data involving CRC calculation to a binary file. (This isn't that useful.)
	{ "-KeepCRCSaves", parseKeepCRCSave },

	// TheSuperHackers @feature helmutbuhler 04/09/2025
	// Store CRC Debug Logging into a separate file for each frame.
	// Pass the foldername after this where those files are to be stored.
	// This is useful for replay analysis.
	// Note that the passed folder is deleted if it already exists for every started game.
	{ "-SaveDebugCRCPerFrame", parseSaveDebugCRCPerFrame },

	{ "-CRCLogicModuleData", parseCRCLogicModuleData },
	{ "-CRCClientModuleData", parseCRCClientModuleData },

	// Verify that Game Logic CRC doesn't change during client update.
	// Client update is only for visuals and not supposed to change the crc.
	// (This is implemented using CRCVerification class in GameEngine::update)
	{ "-VerifyClientCRC", parseVerifyClientCRC },

	// Write out binary crc data pre and post client update to "clientPre.crc" and "clientPost.crc"
	{ "-ClientDeepCRC", parseClientDeepCRC },

	// Log CRC of Objects and Weapons (See Object::crc and Weapon::crc)
	{ "-LogObjectCRCs", parseLogObjectCRCs },

	// Number of frames between each CRC check between all players in multiplayer games
	// (if not all crcs are equal, mismatch occurs).
	{ "-NetCRCInterval", parseNetCRCInterval },

	// Number of frames between each CRC that is written to replay files in singleplayer games.
	{ "-ReplayCRCInterval", parseReplayCRCInterval },
#endif
#if defined(RTS_DEBUG)
	{ "-saveAllStats", parseSaveAllStats },
	{ "-noDraw", parseNoDraw },
	{ "-nomilcap", parseNoMilCap },
	{ "-nofade", parseNoFade },
	{ "-nomovecamera", parseNoMoveCamera },
	{ "-nocinematic", parseNoCinematic },
	{ "-packetloss", parsePacketLoss },
	{ "-latAvg", parseLatencyAverage },
	{ "-latAmp", parseLatencyAmplitude },
	{ "-latPeriod", parseLatencyPeriod },
	{ "-latNoise", parseLatencyNoise },
	{ "-noViewLimit", parseNoViewLimit },
	{ "-lowDetail", parseLowDetail },
	{ "-noDynamicLOD", parseNoDynamicLOD },
	{ "-noStaticLOD", parseNoStaticLOD },
	{ "-wireframe", parseWireframe },
	{ "-showCollision", parseShowCollision },
	{ "-noShowClientPhysics", parseNoShowClientPhysics },
	{ "-showTerrainNormals", parseShowTerrainNormals },
	{ "-stateMachineDebug", parseStateMachineDebug },
	{ "-jabber", parseJabber },
	{ "-munkee", parseMunkee },
	{ "-displayDebug", parseDisplayDebug },
	{ "-file", parseFile },

//	{ "-preload", parsePreload },

	{ "-preloadEverything", parsePreloadEverything },
	{ "-logAssets", parseLogAssets },
	{ "-netMinPlayers", parseNetMinPlayers },
	{ "-DemoLoadScreen", parseDemoLoadScreen },
	{ "-cameraDebug", parseCameraDebug },
	{ "-logToCon", parseLogToConsole },
	{ "-vTune", parseVTune },
	{ "-selectTheUnselectable", parseSelectAll },
#if ENABLE_CONFIGURABLE_SHROUD
	{ "-noshroud", parseNoShroud },
#endif
	{ "-forceBenchmark", parseForceBenchmark },
	{ "-buildmapcache", parseBuildMapCache },
	{ "-noshadowvolumes", parseNoShadows },
	{ "-nofx", parseNoFX },
	{ "-ignoresync", parseSync },
	{ "-shellmap", parseShellMap },
	{ "-winCursors", parseWinCursors },
	{ "-constantDebug", parseConstantDebug },
	{ "-seed", parseSeed },
	{ "-noagpfix", parseIncrAGPBuf },
	{ "-dumpAssetUsage", parseDumpAssetUsage },
	{ "-jumpToFrame", parseJumpToFrame },
	{ "-updateImages", parseUpdateImages },
	{ "-showTeamDot", parseShowTeamDot },
	{ "-extraLogging", parseExtraLogging },
#endif

#ifdef DEBUG_LOGGING
	{ "-setDebugLevel", parseSetDebugLevel },
	{ "-clearDebugLevel", parseClearDebugLevel },
#endif

#ifdef DEBUG_CRASHING
	{ "-ignoreAsserts", parseIgnoreAsserts },
#endif

#ifdef DEBUG_STACKTRACE
	{ "-ignoreStackTrace", parseIgnoreStackTrace },
#endif

	//-allAdvice feature
	//{ "-allAdvice", parseAllAdvice },

	// TheSuperHackers @feature Kollege 15/12/2026 Render frame rate limit, see parseFPSLimit
	{ "-fps", parseFPSLimit },
	{ "-noFPSLimit", parseNoFPSLimit },
	{ "-particleThreads", parseParticleThreads },

#if defined(RTS_DEBUG) || defined(_ALLOW_DEBUG_CHEATS_IN_RELEASE)
	{ "-preload", parsePreload },
#endif


};

static void parseCommandLine(const CommandLineParam* params, int numParams, BoolVector &parsedArguments)
{
	// Startup parsing can run from static constructors, before WinMain.
	int argc = __argc;
	char **argv = __argv;
	if (argc > 0)
	{
		// Skip the first argument which is the executable file name.
		argc -= 1;
		argv += 1;
	}
	// Preserve arguments recorded by the earlier parsing phase.
	parsedArguments.resize(argc, FALSE);

#ifdef DEBUG_LOGGING
	DEBUG_LOG(("Command-line args:"));
	int debugFlags = DebugGetFlags();
	DebugSetFlags(debugFlags & ~DEBUG_FLAG_PREPEND_TIME); // turn off timestamps
	for (int debugArg = 0; debugArg < argc; ++debugArg)
	{
		DEBUG_LOG((" %s", argv[debugArg]));
	}
	DEBUG_LOG_RAW(("\n"));
	DebugSetFlags(debugFlags); // turn timestamps back on iff they were on before
#endif // DEBUG_LOGGING

	// Match complete option names without case sensitivity. Each handler returns
	// the number of arguments consumed, including the option itself.
	for (int parsedArgCount, arg = 0; arg < argc; arg += parsedArgCount)
	{
		parsedArgCount = 1;
		// Skip when already parsed by another pass.
		if (parsedArguments[arg])
			continue;

		for (int param = 0; param < numParams; ++param)
		{
			if (stricmp(argv[arg], params[param].name) != 0)
				continue;

			parsedArgCount = params[param].func(argv + arg, argc - arg);
			for (int i = 0; i < parsedArgCount && arg + i < argc; ++i)
				parsedArguments[arg + i] = TRUE;
			break;
		}
	}
}

bool CommandLine::wasCommandLineArgumentParsed(int argIndex)
{
	if (TheGlobalData == nullptr)
		return false;

	const BoolVector &parsedArguments = TheGlobalData->m_commandLineData.m_parsedArguments;
	return argIndex >= 0 && argIndex < static_cast<int>(parsedArguments.size()) && parsedArguments[argIndex];
}

void createGlobalData()
{
	if (TheGlobalData == nullptr)
		TheWritableGlobalData = NEW GlobalData;
}

void CommandLine::parseCommandLineForStartup()
{
	// We need the GlobalData initialized before parsing the command line.
	// Note that this function is potentially called multiple times and only initializes the first time.
	createGlobalData();

	if (TheGlobalData->m_commandLineData.m_hasParsedCommandLineForStartup)
		return;
	TheWritableGlobalData->m_commandLineData.m_hasParsedCommandLineForStartup = true;

	parseCommandLine(paramsForStartup, ARRAY_SIZE(paramsForStartup),
		TheWritableGlobalData->m_commandLineData.m_parsedArguments);

	if (!rts::WorkingDirectory::hasSetWorkingDirectory())
		rts::WorkingDirectory::setExecutableWorkingDirectory();
}

void CommandLine::parseCommandLineForEngineInit()
{
	createGlobalData();

	DEBUG_ASSERTCRASH(TheGlobalData->m_commandLineData.m_hasParsedCommandLineForStartup,
		("parseCommandLineForStartup is expected to be called before parseCommandLineForEngineInit\n"));
	DEBUG_ASSERTCRASH(!TheGlobalData->m_commandLineData.m_hasParsedCommandLineForEngineInit,
		("parseCommandLineForEngineInit is expected to be called once only\n"));
	TheWritableGlobalData->m_commandLineData.m_hasParsedCommandLineForEngineInit = true;

	parseCommandLine(paramsForEngineInit, ARRAY_SIZE(paramsForEngineInit),
		TheWritableGlobalData->m_commandLineData.m_parsedArguments);
}
