# Renderer on top of the RHI: GPU resources in engine terms (textures, surfaces,
# buffers, texture and vertex formats). Used by the Direct3D 11 renderer.
# No Direct3D 8 model lives here: the reproduction of the old fixed-function
# pipeline is a check tool in RenderCheck (core_render_check).

add_library(core_render STATIC
    Include/Render/VertexFormat.h
    Source/VertexFormat.cpp
    Include/Render/TextureFormat.h
    Source/TextureFormat.cpp
    Include/Render/TextureResource.h
    Source/TextureResource.cpp
    Include/Render/SurfaceOps.h
    Source/SurfaceOps.cpp
    Include/Render/DeviceResources.h
    Source/DeviceResources.cpp
    Include/Render/BufferResource.h
    Source/BufferResource.cpp
)

target_include_directories(core_render PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/Include)
target_link_libraries(core_render PUBLIC core_rhi)
