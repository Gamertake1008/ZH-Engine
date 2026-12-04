# imagediff: compares two screenshots and writes a difference image.
add_executable(core_imagediff ImageDiff.cpp)
target_compile_features(core_imagediff PRIVATE cxx_std_20)
set_target_properties(core_imagediff PROPERTIES OUTPUT_NAME imagediff)
