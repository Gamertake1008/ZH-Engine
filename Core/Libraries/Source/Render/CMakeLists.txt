# Renderer on top of the RHI: translation of the W3D material system
# (ShaderClass bits, texture stages, fog, alpha test) into Direct3D 11.

add_library(core_render STATIC
    Include/Render/ShaderBits.h
    Include/Render/FixedFunction.h
    Source/FixedFunction.cpp
    Include/Render/LegacyShader.h
    Source/LegacyShader.cpp
    Include/Render/FixedFunctionRenderer.h
    Source/FixedFunctionRenderer.cpp
    Source/ShaderBits.cpp
    Include/Render/Lighting.h
    Source/Lighting.cpp
    Include/Render/TexCoords.h
    Source/TexCoords.cpp
    Include/Render/VertexFormat.h
    Source/VertexFormat.cpp
    Include/Render/TextureFormat.h
    Source/TextureFormat.cpp
    Include/Render/TextureResource.h
    Include/Render/SurfaceOps.h
    Source/SurfaceOps.cpp
    Include/Render/DeviceResources.h
    Source/DeviceResources.cpp
    Source/TextureResource.cpp
    Include/Render/BufferResource.h
    Source/BufferResource.cpp
    Shaders/Material.hlsl
)
set_source_files_properties(Shaders/Material.hlsl PROPERTIES HEADER_FILE_ONLY TRUE)

target_include_directories(core_render PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/Include)
target_link_libraries(core_render PUBLIC core_rhi)

rhi_add_shader(core_render Shaders/Material.hlsl vsMain vs_5_0 g_Material_VS)
rhi_add_shader(core_render Shaders/Material.hlsl psMain ps_5_0 g_Material_PS)
rhi_add_shader(core_render Shaders/Material.hlsl psMainFlat ps_5_0 g_Material_PS_Flat)
