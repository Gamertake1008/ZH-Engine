# SPDX-License-Identifier: GPL-3.0-or-later
# ZH-Engine launcher. Its own project, not part of the game build:
#   cmake -S Launcher -B build/launcher -G Ninja -DCMAKE_BUILD_TYPE=Release
#   cmake --build build/launcher
#   ctest --test-dir build/launcher

cmake_minimum_required(VERSION 3.25)
project(zhlauncher LANGUAGES CXX)

if(NOT WIN32 OR NOT CMAKE_SIZEOF_VOID_P EQUAL 8)
    message(FATAL_ERROR "The launcher is built for 64-bit Windows only.")
endif()

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Static runtime: the launcher must start on a PC without the Visual C++ runtime, because one of
# its jobs is to tell the player that the game needs it.
set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")

add_compile_definitions(UNICODE _UNICODE)
if(MSVC)
    add_compile_options(/permissive- /utf-8 /sdl /guard:cf)
    add_link_options(/guard:cf /DYNAMICBASE /HIGHENTROPYVA /NXCOMPAT)
endif()

add_library(zhlauncher_core STATIC
    core/Game.cpp
    core/Game.h
    core/Hash.cpp
    core/Hash.h
    core/Install.cpp
    core/Install.h
    core/Manifest.cpp
    core/Manifest.h
    core/Signature.cpp
    core/Signature.h
    core/Steam.cpp
    core/Steam.h
    core/Text.cpp
    core/Text.h
    core/WinCommon.h
)
target_link_libraries(zhlauncher_core PUBLIC bcrypt advapi32)

add_executable(zhrelease tools/zhrelease.cpp)
target_link_libraries(zhrelease PRIVATE zhlauncher_core)

enable_testing()
add_executable(zhlauncher_core_tests tests/core_tests.cpp)
target_link_libraries(zhlauncher_core_tests PRIVATE zhlauncher_core)
add_test(NAME core COMMAND zhlauncher_core_tests)

# Dear ImGui, unchanged (see third_party/imgui/SOURCE.md).
add_library(zhlauncher_imgui STATIC
    third_party/imgui/imgui.cpp
    third_party/imgui/imgui_draw.cpp
    third_party/imgui/imgui_tables.cpp
    third_party/imgui/imgui_widgets.cpp
    third_party/imgui/backends/imgui_impl_dx11.cpp
    third_party/imgui/backends/imgui_impl_win32.cpp
)
target_include_directories(zhlauncher_imgui PUBLIC third_party/imgui third_party/imgui/backends)
target_link_libraries(zhlauncher_imgui PUBLIC d3d11 dxgi d3dcompiler dwmapi)
if(MSVC)
    target_compile_options(zhlauncher_imgui PRIVATE /W3)
    foreach(target zhlauncher_core zhrelease zhlauncher_core_tests)
        target_compile_options(${target} PRIVATE /W4)
    endforeach()
endif()

# The public key every release must be signed with. Only the public half: the private key stays
# with whoever publishes releases.
set(ZHL_PUBLIC_KEY "" CACHE FILEPATH "Public key (zhrelease keygen) the launcher accepts releases from")
if(NOT EXISTS "${ZHL_PUBLIC_KEY}")
    message(FATAL_ERROR "Set ZHL_PUBLIC_KEY to the public key file the launcher trusts.")
endif()
file(READ "${ZHL_PUBLIC_KEY}" ZHL_KEY_HEX HEX)
string(LENGTH "${ZHL_KEY_HEX}" ZHL_KEY_HEX_LENGTH)
if(NOT ZHL_KEY_HEX_LENGTH EQUAL 144 OR NOT ZHL_KEY_HEX MATCHES "^45435331")
    message(FATAL_ERROR "${ZHL_PUBLIC_KEY} is not a P-256 public key from zhrelease keygen.")
endif()
string(REGEX REPLACE "([0-9a-f][0-9a-f])" "0x\\1," ZHL_KEY_BYTES "${ZHL_KEY_HEX}")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${ZHL_PUBLIC_KEY}")
file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/generated/PublicKey.h.in"
    "// Generated from ZHL_PUBLIC_KEY by CMake.\n#pragma once\n#include <cstdint>\nnamespace zhl { inline constexpr std::uint8_t kReleasePublicKey[] = { @ZHL_KEY_BYTES@ }; }\n")
configure_file("${CMAKE_CURRENT_BINARY_DIR}/generated/PublicKey.h.in" "${CMAKE_CURRENT_BINARY_DIR}/generated/PublicKey.h" @ONLY)

add_executable(ZHLauncher WIN32 app/Main.cpp app/Strings.h)
target_include_directories(ZHLauncher PRIVATE "${CMAKE_CURRENT_BINARY_DIR}/generated")
target_link_libraries(ZHLauncher PRIVATE zhlauncher_core zhlauncher_imgui shell32 ole32)
if(MSVC)
    target_compile_options(ZHLauncher PRIVATE /W4)
endif()
