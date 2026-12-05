# MaterialTest: draws every W3D material setting once with the original Direct3D 8
# fixed-function pipeline and once with the new Direct3D 11 material system, so
# the two pictures can be compared with imagediff.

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
endif()
