# ZH-Engine launcher

Work in progress. The launcher keeps every player on exactly the same build of the game:
it finds the Steam copy of Zero Hour, installs our files into their own folder (the Steam
folder is never written to), checks every file against a signed manifest before each start,
updates from signed releases and starts the game with `-setCwd <Steam folder>`, so the game
reads its data from Steam while its own exe and DLLs come from our folder.

## Parts

- `core/`: SHA-256, ECDSA P-256 signatures (Windows CNG, no third-party code), the manifest
  format and the check of an installed version. The manifest format is described in
  `core/Manifest.h`.
- `tools/zhrelease.cpp`: makes and checks releases (`keygen`, `make`, `verify`, `check`).
- `tests/core_tests.cpp`: tests, mostly that every kind of tampering is rejected.

## Build

```
cmake -S Launcher -B build/launcher -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/launcher
ctest --test-dir build/launcher --output-on-failure
```

From a Visual Studio x64 developer prompt. The launcher links the C++ runtime statically, so it
runs on a PC without the Visual C++ redistributable.

## Keys

`zhrelease keygen` writes a private and a public key. Only the public key goes into the
launcher. Whoever holds the private key can publish a version every launcher accepts, so it
never goes into the repository, a release or a shared folder.
