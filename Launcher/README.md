# ZH-Engine launcher

Work in progress. The launcher keeps every player on exactly the same build of the game:
it finds the Steam copy of Zero Hour, installs our files into their own folder (the Steam
folder is never written to), checks every file against a signed manifest before each start,
updates from signed releases and starts the game with `-setCwd <Steam folder>`, so the game
reads its data from Steam while its own exe and DLLs come from our folder.

## Parts

- `app/`: the window (Win32, Direct3D 11, Dear ImGui). Shows the Steam folder, our version and
  the Visual C++ runtime, looks for an update in the background and installs it (the launcher
  replaces itself when a release brings a new one), and starts the game.
  `ZHLauncher.exe --install <release-folder>` installs a local release by hand.
- `core/`: SHA-256, ECDSA P-256 signatures (Windows CNG, no third-party code), the manifest
  format (described in `core/Manifest.h`), the check of an installed version, the versions
  folder (`core/Install.h`), updates (`core/Update.h`, where the server layout is described),
  downloads (`core/Http.h`, HTTPS only), finding Steam and starting the game.
- `third_party/imgui/`: Dear ImGui v1.93.1, unchanged, see `SOURCE.md`.
- `tools/zhrelease.cpp`: makes and checks releases (`keygen`, `make`, `verify`, `check`).
- `tests/core_tests.cpp`: tests, mostly that every kind of tampering is rejected.

## Build

```
cmake -S Launcher -B build/launcher -G Ninja -DCMAKE_BUILD_TYPE=Release -DZHL_PUBLIC_KEY=<public.key>
cmake --build build/launcher
ctest --test-dir build/launcher --output-on-failure
```

From a Visual Studio x64 developer prompt. The launcher links the C++ runtime statically, so it
runs on a PC without the Visual C++ redistributable.

Update addresses are set at configure time with `ZHL_CHANNEL_URL`, `ZHL_RELEASE_URL` and
`ZHL_DEFAULT_CHANNEL`, or per installation in `launcher.ini` (`channel_url`, `release_url`,
`channel`). Releases are only accepted with the built-in key, wherever they come from.

## Keys

`zhrelease keygen` writes a private and a public key. Only the public key goes into the
launcher. Whoever holds the private key can publish a version every launcher accepts, so it
never goes into the repository, a release or a shared folder.

## Look

The window uses fonts that come with Windows (Segoe UI, Bahnschrift) and four background
pictures that are built into the exe (`app/Launcher.rc`). Right now these are four promotional pictures from the
Steam store page of the game (EA, not GPL; see `assets/steam/SOURCE.md`). The pictures are made by
`assets/make_backgrounds.py` from noise and simple shapes, so they contain nothing from the game;
`assets/to_jpeg.ps1` turns them into the JPEG files that go into the exe. They are decoded with
the Windows Imaging Component (no picture library).

## Network games

The right side of the window lists the network games of the local network: a LAN, or a
virtual LAN such as Radmin VPN. The game announces a game hosted from its network lobby every
10 seconds with a broadcast to UDP port 8086; the launcher only listens (`core/Lan.cpp`), so it
never shows up in anybody's lobby. "Beitreten" starts the game with `-joinLAN <address>`, which
needs a game built from branch `kollege/joinlan`. Games made with the direct connect screen are
not announced; for them, and for networks that do not pass broadcasts on, the address can be
typed in. `zhlan [seconds]` prints what the list would show.
