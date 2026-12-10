# MaterialTest: draws every W3D material setting once with the original Direct3D 8
# fixed-function pipeline and once with Direct3D 11 (the check library, or the
# material shader W3DMaterial), so the two pictures can be compared with imagediff.

add_executable(core_materialtest MaterialTest.cpp)
target_link_libraries(core_materialtest PRIVATE core_render core_render_check d3d8lib)
set_target_properties(core_materialtest PROPERTIES OUTPUT_NAME materialtest)

if(RTS_BUILD_OPTION_TESTS)
    foreach(scene material lighting texcoord vertexformat textureformat resources drawstates shaders)
        add_test(NAME ${scene}_d3d8_vs_d3d11
            COMMAND ${CMAKE_COMMAND}
                -DMATERIALTEST=$<TARGET_FILE:core_materialtest>
                -DIMAGEDIFF=$<TARGET_FILE:core_imagediff>
                -DOUTDIR=${CMAKE_CURRENT_BINARY_DIR}/test-output
                -DSCENE=${scene}
                -P ${CMAKE_CURRENT_SOURCE_DIR}/RunCompare.cmake)
        set_tests_properties(${scene}_d3d8_vs_d3d11 PROPERTIES LABELS "rhi;gpu" TIMEOUT 120)
    endforeach()
    # The material shader of the renderer (W3DMaterial) against real Direct3D 8. mipfilter
    # only here: the check library filters trilinear with the hardware, which mixes the mip
    # levels differently under Direct3D 11 (W3DPixel.hlsli, sampleStage). sixteenbit keeps
    # the 16-bit texture formats (R5G6B5, A1R5G5B5, A4R4G4B4) read between two texels
    # and multiplied with the vertex colour. mipaniso and mippoint keep the level of detail
    # of stretched and turned surfaces, nanuv the texture coordinates that are not numbers
    # (ZBValvStat.W3D).
    foreach(scene material lighting texcoord w3d mipfilter sixteenbit mipaniso mippoint nanuvpoint)
        add_test(NAME ${scene}_d3d8_vs_w3d
            COMMAND ${CMAKE_COMMAND}
                -DMATERIALTEST=$<TARGET_FILE:core_materialtest>
                -DIMAGEDIFF=$<TARGET_FILE:core_imagediff>
                -DOUTDIR=${CMAKE_CURRENT_BINARY_DIR}/test-output
                -DSCENE=${scene}
                -DTEST_API=w3d
                -P ${CMAKE_CURRENT_SOURCE_DIR}/RunCompare.cmake)
        set_tests_properties(${scene}_d3d8_vs_w3d PROPERTIES LABELS "rhi;gpu" TIMEOUT 120)
    endforeach()
endif()
