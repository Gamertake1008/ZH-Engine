# Renderer on top of the RHI: GPU resources in engine terms (textures, surfaces,
# buffers, texture and vertex formats) and the material shader in W3D terms
# (W3DMaterial). Used by the Direct3D 11 renderer.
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
    Include/Render/W3DMaterial.h
    Source/W3DMaterial.cpp
    Shaders/W3DMaterial.hlsl
    Include/Render/GammaRamp.h
    Source/GammaRamp.cpp
    Shaders/GammaRamp.hlsl
)
set_source_files_properties(Shaders/W3DMaterial.hlsl Shaders/GammaRamp.hlsl PROPERTIES HEADER_FILE_ONLY TRUE)

target_include_directories(core_render PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/Include)
target_link_libraries(core_render PUBLIC core_rhi)

rhi_add_shader(core_render Shaders/W3DMaterial.hlsl vsMain vs_5_0 g_W3DMaterial_VS)
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS)
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_AlphaTest DEFINES ALPHA_TEST)
rhi_add_shader(core_render Shaders/GammaRamp.hlsl vsMain vs_5_0 g_GammaRamp_VS)
rhi_add_shader(core_render Shaders/GammaRamp.hlsl psMain ps_5_0 g_GammaRamp_PS)
