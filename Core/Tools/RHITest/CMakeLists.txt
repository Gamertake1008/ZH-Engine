# RHITest: bring-up and regression test for the RHI / D3D11 backend.
# Renders a known scene (textured, depth-tested, alpha-blended quads) and can
# save a screenshot for automated image comparison.

add_executable(core_rhitest RHITest.cpp)
target_link_libraries(core_rhitest PRIVATE core_rhi)
set_target_properties(core_rhitest PROPERTIES OUTPUT_NAME rhitest)

rhi_add_shader(core_rhitest RHITest.hlsl vsMain vs_5_0 g_RHITest_VS)
rhi_add_shader(core_rhitest RHITest.hlsl psMain ps_5_0 g_RHITest_PS)

# Image regression tests: every variant must produce the same picture as the
# reference (rendered once on a known-good build). Tolerance allows the small
# rasterisation differences between GPU vendors; MSAA only changes edge pixels.
if(RTS_BUILD_OPTION_TESTS)
    set(RHITEST_REFERENCE "${CMAKE_CURRENT_SOURCE_DIR}/reference/rhitest_base.bmp")
    set(RHITEST_OUT "${CMAKE_CURRENT_BINARY_DIR}/test-output")

    function(rhitest_add_image_test name args)
        add_test(NAME rhi_${name}
            COMMAND ${CMAKE_COMMAND}
                -DRHITEST=$<TARGET_FILE:core_rhitest>
                -DIMAGEDIFF=$<TARGET_FILE:core_imagediff>
                -DREFERENCE=${RHITEST_REFERENCE}
                -DOUTPUT=${RHITEST_OUT}/${name}.bmp
                "-DARGS=${args}"
                -P ${CMAKE_CURRENT_SOURCE_DIR}/RunImageTest.cmake)
        set_tests_properties(rhi_${name} PROPERTIES LABELS "rhi;gpu" TIMEOUT 120)
    endfunction()

    rhitest_add_image_test(base "")
    rhitest_add_image_test(msaa4 "--msaa;4")
    rhitest_add_image_test(resize "--resize-test")
    rhitest_add_image_test(fullscreen "--fullscreen-test")
endif()
