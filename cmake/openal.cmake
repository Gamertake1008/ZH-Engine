# OpenAL Soft and the dr_libs decoders for the OpenAL audio device (RTS_BUILD_OPTION_OPENAL).
# Both downloads are pinned: a release archive or a fixed commit, checked with SHA256.

FetchContent_Declare(
    openal_soft
    URL      https://github.com/kcat/openal-soft/archive/refs/tags/1.24.3.tar.gz
    URL_HASH SHA256=7e1fecdeb45e7f78722b776c5cf30bd33934b961d7fd2a11e0494e064cc631ce
)

FetchContent_Declare(
    dr_libs
    URL      https://github.com/mackron/dr_libs/archive/dfbebc36e7a17a0f9511798c1bd77d96f0e74413.tar.gz
    URL_HASH SHA256=3b985f8c14fd34718ba209f8df265f49bdbd0800e51b6fec559e4ecfd98d2261
)

# OpenAL Soft is LGPL, so it is built as OpenAL32.dll next to the game executable.
set(LIBTYPE SHARED CACHE STRING "" FORCE)
set(ALSOFT_UTILS OFF CACHE BOOL "" FORCE)
set(ALSOFT_EXAMPLES OFF CACHE BOOL "" FORCE)
set(ALSOFT_TESTS OFF CACHE BOOL "" FORCE)
set(ALSOFT_INSTALL OFF CACHE BOOL "" FORCE)
set(ALSOFT_INSTALL_CONFIG OFF CACHE BOOL "" FORCE)
set(ALSOFT_INSTALL_HRTF_DATA OFF CACHE BOOL "" FORCE)
set(ALSOFT_INSTALL_AMBDEC_PRESETS OFF CACHE BOOL "" FORCE)
set(ALSOFT_INSTALL_EXAMPLES OFF CACHE BOOL "" FORCE)
set(ALSOFT_INSTALL_UTILS OFF CACHE BOOL "" FORCE)

FetchContent_MakeAvailable(openal_soft)

FetchContent_GetProperties(dr_libs)
if(NOT dr_libs_POPULATED)
    FetchContent_Populate(dr_libs)
endif()

# Put the DLL where the game executables are built.
set_target_properties(OpenAL PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/GeneralsMD"
)

add_library(deps_dr_libs INTERFACE)
target_include_directories(deps_dr_libs INTERFACE ${dr_libs_SOURCE_DIR})
