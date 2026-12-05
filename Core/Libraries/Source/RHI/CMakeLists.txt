# Render Hardware Interface (RHI) with Direct3D 11 backend.
# Self-contained: depends only on the Windows SDK, not on the old WW3D2/D3D8 code.

add_library(core_rhi STATIC
    Include/RHI/RHI.h
    Source/D3D11Device.cpp
    Include/RHI/ShaderCompiler.h
    Source/ShaderCompiler.cpp
)

target_include_directories(core_rhi PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/Include)
target_compile_features(core_rhi PUBLIC cxx_std_20)
target_link_libraries(core_rhi PUBLIC d3d11 dxgi d3dcompiler)

#------------------------------------------------------------------------------
# HLSL shaders are compiled at build time with fxc into C headers containing
# the bytecode, so no shader compiler is needed at run time.
#
# rhi_add_shader(<target> <file.hlsl> <entry> <profile> <variable>)
#   profile: vs_5_0 or ps_5_0
#   Generates ${CMAKE_CURRENT_BINARY_DIR}/shaders/<variable>.h with
#   `const BYTE <variable>[]`.
#   Convention: matrices are row-major (/Zpr) and multiplied as mul(vector, matrix),
#   the same convention the engine's math and the old D3D8 renderer use.
#------------------------------------------------------------------------------

file(GLOB _rhi_fxc_hints LIST_DIRECTORIES true "$ENV{ProgramFiles\(x86\)}/Windows Kits/10/bin/*/x64")
list(SORT _rhi_fxc_hints ORDER DESCENDING)
find_program(RHI_FXC fxc HINTS ${_rhi_fxc_hints} REQUIRED)

function(rhi_add_shader target file entry profile variable)
    set(_out_dir ${CMAKE_CURRENT_BINARY_DIR}/shaders)
    set(_out ${_out_dir}/${variable}.h)
    get_filename_component(_abs ${file} ABSOLUTE)
    add_custom_command(
        OUTPUT ${_out}
        COMMAND ${CMAKE_COMMAND} -E make_directory ${_out_dir}
        COMMAND ${RHI_FXC} /nologo /O3 /WX /Zpr /Qstrip_debug /T ${profile} /E ${entry} /Vn ${variable} /Fh ${_out} ${_abs}
        DEPENDS ${_abs}
        COMMENT "HLSL ${variable} (${profile})"
        VERBATIM
    )
    target_sources(${target} PRIVATE ${_out})
    target_include_directories(${target} PRIVATE ${_out_dir})
endfunction()
