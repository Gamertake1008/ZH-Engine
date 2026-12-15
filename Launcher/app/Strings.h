// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: every text of the window in one place (German for now; English follows
// once the languages are decided). UTF-8.

#pragma once

#include "../core/Manifest.h"

namespace zhl::text
{

inline constexpr const char *windowTitle = "ZH-Engine Launcher";
inline constexpr const char *title = "ZH-Engine \xe2\x80\x93 Launcher";

inline constexpr const char *tagline = "F\xc3\xbcr Command & Conquer: Generals \xe2\x80\x93 Zero Hour";
inline constexpr const char *readyTitle = "Bereit zum Spielen";
inline constexpr const char *notReadyTitle = "Noch nicht bereit";
inline constexpr const char *updatingTitle = "Update l\xc3\xa4uft\xe2\x80\xa6";
inline constexpr const char *steamFound = "Spieldaten aus Steam gefunden";
inline constexpr const char *versionShort = "Version %s \xc2\xb7 Build %llu \xc2\xb7 %s";
inline constexpr const char *showDetails = "Details anzeigen";
inline constexpr const char *hideDetails = "Details ausblenden";
inline constexpr const char *playBig = "SPIELEN";

inline constexpr const char *ok = "OK";
inline constexpr const char *problem = "FEHLER";

inline constexpr const char *sectionSteam = "Spieldaten (dein Steam-Spiel)";
inline constexpr const char *steamNotFound =
	"Zero Hour wurde in Steam nicht gefunden. W\xc3\xa4hle den Ordner von Hand.";
inline constexpr const char *steamByHand = "Von Hand gew\xc3\xa4hlt.";
inline constexpr const char *missingFile = "Fehlt:";
inline constexpr const char *pickFolder = "Ordner w\xc3\xa4hlen\xe2\x80\xa6";
inline constexpr const char *pickFolderTitle = "Ordner von Zero Hour w\xc3\xa4hlen";
inline constexpr const char *notAZeroHourFolder =
	"In diesem Ordner fehlen Dateien von Zero Hour. Er wurde nicht \xc3\xbc" "bernommen.";

inline constexpr const char *sectionVersion = "Unsere Version";
inline constexpr const char *noVersion = "Es ist noch keine Version eingerichtet.";
inline constexpr const char *brokenVersion =
	"Die eingerichtete Version ist besch\xc3\xa4" "digt. Bitte neu einrichten.";
inline constexpr const char *versionLine = "Version %s (Build %llu, Kanal %s)";
inline constexpr const char *filesOk = "%zu von %zu Dateien in Ordnung";

inline constexpr const char *sectionUpdates = "Updates";
inline constexpr const char *updatesOff = "Keine Update-Quelle eingestellt.";
inline constexpr const char *updateChecking = "Suche nach einer neuen Version\xe2\x80\xa6";
inline constexpr const char *updateLoading = "Lade Build %llu: %zu von %zu Dateien (%.1f von %.1f MB)";
inline constexpr const char *updateUpToDate = "Du hast die neueste Version.";
inline constexpr const char *updateInstalled = "Build %llu wurde eingerichtet.";
inline constexpr const char *updateFailed =
	"Update fehlgeschlagen. Die bisherige Version bleibt spielbar.";
inline constexpr const char *updateCheck = "Nach Updates suchen";
inline constexpr const char *selfUpdateFailed = "Der Launcher konnte sich nicht selbst erneuern:";

inline constexpr const char *sectionWindows = "Windows";
inline constexpr const char *runtimeOk = "Visual-C++-Laufzeit vorhanden";
inline constexpr const char *runtimeMissing =
	"Die Visual-C++-Laufzeit 2015\xe2\x80\x93" "2022 (x64) von Microsoft fehlt. Das Spiel braucht sie.";
inline constexpr const char *runtimeDownload = "Bei Microsoft herunterladen";

inline constexpr const char *recheck = "Erneut pr\xc3\xbc" "fen";
inline constexpr const char *frameRate = "Bildrate";
inline constexpr const char *vsync = "VSync";
inline constexpr const char *vsyncHint = "Im Vollbild auf den Bildschirm warten: keine Bildrisse, aber h\xc3\xb6" "chstens so viele Bilder, wie der Bildschirm Hz hat. Aus: mehr Bilder, m\xc3\xb6glicherweise mit Bildrissen.";
inline constexpr const char *frameRateMonitor = "Bildschirm (%d Hz)";
inline constexpr const char *frameRateFixed = "%d FPS";
inline constexpr const char *frameRateOriginal = "30 FPS (Original)";
inline constexpr const char *frameRateUnlimited = "Unbegrenzt";
inline constexpr const char *frameRateHint = "Wie viele Bilder pro Sekunde das Spiel h\xc3\xb6" "chstens zeichnet. Das Spieltempo bleibt gleich.";
inline constexpr const char *play = "Spielen";
inline constexpr const char *startFailed = "Das Spiel konnte nicht gestartet werden:";

inline constexpr const char *lanTitle = "Spiele im Netzwerk";
inline constexpr const char *lanSearching = "Suche nach Spielen \xe2\x80\xa6";
inline constexpr const char *lanHint =
	"Spiele erscheinen hier, sobald jemand im Spiel unter Multiplayer \xe2\x86\x92 Netzwerk ein Spiel "
	"er\xc3\xb6" "ffnet \xe2\x80\x93 im selben LAN oder \xc3\xbc" "ber Radmin VPN.";
inline constexpr const char *lanFailed = "Die Suche im Netzwerk l\xc3\xa4uft nicht:";
inline constexpr const char *lanGameOf = "Spiel von %s";
inline constexpr const char *lanDetails = "%s \xc2\xb7 %d/%d Spieler";
inline constexpr const char *lanStarted = "l\xc3\xa4uft bereits";
inline constexpr const char *lanFull = "voll";
inline constexpr const char *lanJoin = "Beitreten";
inline constexpr const char *lanByAddress = "Per IP-Adresse beitreten";
inline constexpr const char *lanAddressHint = "z. B. 26.86.91.81";
inline constexpr const char *lanBadAddress = "Das ist keine IP-Adresse (Beispiel: 26.86.91.81).";

inline constexpr const char *installDone = "Die Version wurde eingerichtet.";
inline constexpr const char *installFailed = "Die Version wurde nicht eingerichtet.";
inline constexpr const char *noDirect3D = "Direct3D 11 ist nicht verf\xc3\xbc" "gbar.";

inline const char *describe(FileProblem fileProblem)
{
	switch (fileProblem)
	{
	case FileProblem::Missing:
		return "fehlt";
	case FileProblem::WrongSize:
		return "falsche Gr\xc3\xb6\xc3\x9f" "e";
	case FileProblem::WrongHash:
		return "ver\xc3\xa4ndert";
	case FileProblem::Unreadable:
		return "nicht lesbar";
	}
	return "?";
}

} // namespace zhl::text
