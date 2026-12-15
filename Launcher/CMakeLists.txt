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
    add_compile_options(/W4 /permissive- /utf-8 /sdl /guard:cf)
    add_link_options(/guard:cf /DYNAMICBASE /HIGHENTROPYVA /NXCOMPAT)
endif()

add_library(zhlauncher_core STATIC
    core/Hash.cpp
    core/Hash.h
    core/Manifest.cpp
    core/Manifest.h
    core/Signature.cpp
    core/Signature.h
    core/WinCommon.h
)
target_link_libraries(zhlauncher_core PUBLIC bcrypt)

add_executable(zhrelease tools/zhrelease.cpp)
target_link_libraries(zhrelease PRIVATE zhlauncher_core)

enable_testing()
add_executable(zhlauncher_core_tests tests/core_tests.cpp)
target_link_libraries(zhlauncher_core_tests PRIVATE zhlauncher_core)
add_test(NAME core COMMAND zhlauncher_core_tests)
