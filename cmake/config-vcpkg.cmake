# Contains options for VCPKG features

option(RTS_BUILD_OPTION_FFMPEG "Enable FFmpeg support" OFF)
if(RTS_BUILD_OPTION_FFMPEG)
    list(APPEND VCPKG_MANIFEST_FEATURES "ffmpeg")
    # A smaller FFmpeg: only what the video player needs to read Bink files (cmake/vcpkg-ports/README.md).
    list(APPEND VCPKG_OVERLAY_PORTS "${CMAKE_CURRENT_LIST_DIR}/vcpkg-ports")
    # vcpkg keeps the list in the cache: without this it grows with every configure until the command line is too long.
    list(REMOVE_DUPLICATES VCPKG_OVERLAY_PORTS)
endif()

# Windows games load the OS icu.dll at runtime. Only the unit tests link ICU from vcpkg.
if(RTS_BUILD_OPTION_TESTS)
    list(APPEND VCPKG_MANIFEST_FEATURES "tests")
endif()
