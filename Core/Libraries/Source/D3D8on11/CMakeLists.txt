# D3D8on11: the Direct3D 8 interfaces the WW3D2 renderer calls, implemented on Direct3D 11
# (RHI + Render). The game built with RTS_RENDERER=DX11 uses it instead of d3d8.dll.
# Only the Direct3D 8 headers are used (types and interfaces), not d3d8.lib.

add_library(core_d3d8on11 STATIC
    Include/D3D8on11/D3D8on11.h
    Source/Objects8.h
    Source/Objects8.cpp
    Source/Device8.h
    Source/Device8.cpp
    Source/D3DX8Tex.cpp
    Source/Direct3D8.h
    Source/Direct3D8.cpp
)

target_include_directories(core_d3d8on11 PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/Include)
target_link_libraries(core_d3d8on11 PUBLIC core_render)
# The Direct3D 8 headers of the SDK package, without linking its libraries.
target_include_directories(core_d3d8on11 PUBLIC $<TARGET_PROPERTY:d3d8lib,INTERFACE_INCLUDE_DIRECTORIES>)
# windows.h (via d3d8.h) must not define min/max.
target_compile_definitions(core_d3d8on11 PRIVATE NOMINMAX)
