# Base headers and debug utilities shared by all libraries
add_subdirectory(Source/Lib)

# WW common libraries decended from earliest C&C games
add_subdirectory(Source/WWVegas)

# profiling library
add_subdirectory(Source/profile)

# debugging library
add_subdirectory(Source/debug)

# crash dump library
add_subdirectory(Source/MiniDumper)

add_subdirectory(Source/Compression)

# Render Hardware Interface (Direct3D 11)
add_subdirectory(Source/RHI)

# Renderer on top of the RHI (material system)
add_subdirectory(Source/Render)

# Direct3D 8 interfaces on Direct3D 11 (renderer of the DX11 build)
add_subdirectory(Source/D3D8on11)
