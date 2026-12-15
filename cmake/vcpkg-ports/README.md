# vcpkg overlay ports

`ffmpeg`: the vcpkg port `ffmpeg` 8.1.2 (port version 3) from the vcpkg baseline in `vcpkg.json`
(`9e593bb18ea69cc5095e012465dcd675a822ed0d`), changed only in `portfile.cmake`: FFmpeg is built with
what the game's video player needs (Bink demuxer, Bink video and Bink audio decoders, swscale,
swresample) and nothing else: no encoders, muxers, protocols, network, filters, devices or
hardware decoding. Used only with `RTS_BUILD_OPTION_FFMPEG` (see `cmake/config-vcpkg.cmake`).
The FFmpeg source download is still pinned by the port's SHA512.
