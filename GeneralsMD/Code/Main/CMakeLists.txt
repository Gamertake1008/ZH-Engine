# The game executable (generalszh) with the Direct3D 11 renderer. Until the Direct3D 8
# renderer was deleted (engine dx11 8ae035f9b) the game was built once per renderer, hence
# the renderer parameter.
function(add_game_executable target output_name renderer)
    add_executable(${target} WIN32)

    # Use a binary name that doesn't conflict with original game.
    set_target_properties(${target} PROPERTIES OUTPUT_NAME "${output_name}${RTS_BUILD_OUTPUT_SUFFIX}")

    target_link_libraries(${target} PRIVATE
        comctl32
        imm32
        vfw32
        winmm
        z_gameenginedevice
        ${renderer}
        zi_always
    )

    if(MSVC)
        target_link_options(${target} PRIVATE "/NODEFAULTLIB:libci.lib")
    endif()

    target_include_directories(${target} PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}
        ${CMAKE_CURRENT_BINARY_DIR}
    )

    target_sources(${target} PRIVATE
        WinMain.cpp
        WinMain.h
    )

    # RC files optional for MinGW builds
    # Icon: LoadIcon() handles missing resource gracefully (uses default system icon)
    # Manifest: DPI awareness metadata (nice to have but not essential)
    if(MSVC)
        # VS2005 and later adds default manifest, we need to turn it off to prevent conflict with custom manifest
        if(NOT IS_VS6_BUILD)
            target_link_options(${target} PRIVATE
                "/MANIFEST:NO"
            )
        endif()

        target_sources(${target} PRIVATE
            RTS.RC
        )
    endif()

    # Strip debug symbols to separate file for MinGW Release builds
    # This creates <name>${RTS_BUILD_OUTPUT_SUFFIX}.exe.debug (similar to MSVC .pdb files)
    if(MINGW AND COMMAND add_debug_strip_target)
        add_debug_strip_target(${target})
    endif()
endfunction()

add_game_executable(z_generals generalszh z_ww3d2_d3d11)

# Builds for distribution start only through the Judgement launcher (WinMain.cpp, isLauncherTicketValid).
# The secret is the launcher's game.secret and never goes into the repository. Empty = starts without launcher.
set(RTS_LAUNCHER_SECRET_FILE "" CACHE FILEPATH "File with the 64 hex digit game secret of the Judgement launcher")
if(RTS_LAUNCHER_SECRET_FILE)
    file(READ "${RTS_LAUNCHER_SECRET_FILE}" launcher_secret)
    string(STRIP "${launcher_secret}" launcher_secret)
    string(TOLOWER "${launcher_secret}" launcher_secret)
    string(LENGTH "${launcher_secret}" launcher_secret_length)
    if(NOT launcher_secret_length EQUAL 64 OR NOT launcher_secret MATCHES "^[0-9a-f]+$")
        message(FATAL_ERROR "${RTS_LAUNCHER_SECRET_FILE} must contain exactly 64 hex digits")
    endif()
    target_compile_definitions(z_generals PRIVATE RTS_LAUNCHER_SECRET="${launcher_secret}")
    target_link_libraries(z_generals PRIVATE bcrypt)
    message(STATUS "generalszh starts only through the Judgement launcher")
endif()

# TODO Originally referred to build host and user, replace with git info perhaps?
file(WRITE ${CMAKE_CURRENT_BINARY_DIR}/GeneratedVersion.h
"#pragma once

#define VERSION_LOCALBUILDNUM 0
#define VERSION_BUILDUSER \"\"
#define VERSION_BUILDLOC \"\"
"
)

# Based on original binary values for these variables.
file(WRITE ${CMAKE_CURRENT_BINARY_DIR}/BuildVersion.h
"#pragma once

#define VERSION_MAJOR 1
#define VERSION_MINOR 4
#define VERSION_BUILDNUM 601
"
)
