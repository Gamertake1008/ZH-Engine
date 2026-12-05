# CHECK TOOL ONLY: a reproduction of the Direct3D 8 renderer on Direct3D 11.
#  - FixedFunction / FixedFunctionRenderer: raw Direct3D 8 render and texture stage
#    states turned into Direct3D 11 state (FixedFunction.hlsl)
#  - ShaderBits / Lighting / TexCoords: ShaderClass, D3DLIGHT8/D3DMATERIAL8 and the
#    texture coordinate states of Direct3D 8 as constants of FixedFunction.hlsl
#  - LegacyShader + ShaderCompiler: Direct3D 8 shader bytecode translated to HLSL
#    and compiled at run time
# It shows exactly what the old picture looked like (materialtest compares it with
# real Direct3D 8). The game and the Direct3D 11 renderer must never link it: real
# Direct3D 11 means hand-written shaders in engine terms, no translation of Direct3D 8.

add_library(core_render_check STATIC
    Include/RenderCheck/ShaderBits.h
    Source/ShaderBits.cpp
    Include/RenderCheck/Lighting.h
    Source/Lighting.cpp
    Include/RenderCheck/TexCoords.h
    Source/TexCoords.cpp
    Include/RenderCheck/FixedFunction.h
    Source/FixedFunction.cpp
    Include/RenderCheck/FixedFunctionRenderer.h
    Source/FixedFunctionRenderer.cpp
    Include/RenderCheck/LegacyShader.h
    Source/LegacyShader.cpp
    Include/RenderCheck/ShaderCompiler.h
    Source/ShaderCompiler.cpp
    Shaders/FixedFunction.hlsl
)
set_source_files_properties(Shaders/FixedFunction.hlsl PROPERTIES HEADER_FILE_ONLY TRUE)

target_include_directories(core_render_check PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/Include)
target_link_libraries(core_render_check PUBLIC core_render core_rhi PRIVATE d3dcompiler)

rhi_add_shader(core_render_check Shaders/FixedFunction.hlsl vsMain vs_5_0 g_FixedFunction_VS)
rhi_add_shader(core_render_check Shaders/FixedFunction.hlsl psMain ps_5_0 g_FixedFunction_PS)
rhi_add_shader(core_render_check Shaders/FixedFunction.hlsl psMainFlat ps_5_0 g_FixedFunction_PS_Flat)
