# RHITest: bring-up and regression test for the RHI / D3D11 backend.
# Renders a known scene (textured, depth-tested, alpha-blended quads) and can
# save a screenshot for automated image comparison.

add_executable(core_rhitest RHITest.cpp)
target_link_libraries(core_rhitest PRIVATE core_rhi)
set_target_properties(core_rhitest PROPERTIES OUTPUT_NAME rhitest)

rhi_add_shader(core_rhitest RHITest.hlsl vsMain vs_5_0 g_RHITest_VS)
rhi_add_shader(core_rhitest RHITest.hlsl psMain ps_5_0 g_RHITest_PS)
