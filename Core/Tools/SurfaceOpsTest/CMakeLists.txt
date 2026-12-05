# SurfaceOpsTest: runs the D3DX 8 image operations the engine uses (format
# conversion, stretch, mip filter) with real D3DX 8 and with Render/SurfaceOps and
# compares the results byte for byte.

add_executable(core_surfaceopstest SurfaceOpsTest.cpp ResourceCases.cpp Layer8Cases.cpp)
target_link_libraries(core_surfaceopstest PRIVATE core_d3d8on11 d3d8lib)
set_target_properties(core_surfaceopstest PROPERTIES OUTPUT_NAME surfaceopstest)

if(RTS_BUILD_OPTION_TESTS)
    add_test(NAME surfaceops_d3dx8_vs_cpu COMMAND core_surfaceopstest)
    set_tests_properties(surfaceops_d3dx8_vs_cpu PROPERTIES LABELS "rhi;gpu" TIMEOUT 120)
endif()
