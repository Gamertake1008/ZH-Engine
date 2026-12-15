# ZH-Engine releases

This branch holds only the releases the ZH-Engine launcher downloads; the source code is on the
other branches of this repository.

- `channels/<channel>`: the newest build number of a channel (`stable` or `test`), one line.
- `builds/<build>/manifest.txt`: version, build, channel and SHA-256, size and name of every file.
- `builds/<build>/manifest.sig`: ECDSA P-256 signature of the manifest. The launcher accepts a
  release only if the signature matches the key built into it, and checks every file against
  its SHA-256 before it uses it.
- `builds/<build>/<sha256>`: the files, named after their SHA-256.

Releases are made with `zhrelease make` (Launcher/tools) and copied here; a new build is live
once `channels/<channel>` names it.
