# D3DXMathTest: the matrix math that replaces D3DX 8 in the graphics code (WWMath) against
# real D3DX 8, bit for bit: Matrix4x4::Inverse_SSE against D3DXMatrixInverse and the
# Matrix4x4 product against D3DXMatrixMultiply.

add_executable(core_d3dxmathtest D3DXMathTest.cpp)
target_link_libraries(core_d3dxmathtest PRIVATE core_wwmath core_wwcommon corei_always d3d8lib)
set_target_properties(core_d3dxmathtest PROPERTIES OUTPUT_NAME d3dxmathtest)

if(RTS_BUILD_OPTION_TESTS)
    add_test(NAME d3dxmath_d3dx8_vs_wwmath COMMAND core_d3dxmathtest)
    set_tests_properties(d3dxmath_d3dx8_vs_wwmath PROPERTIES LABELS "rhi" TIMEOUT 300)
endif()
