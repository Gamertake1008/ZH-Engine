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

# Connection to the online lobby
add_subdirectory(Source/LobbyConnection)

# Render Hardware Interface (Direct3D 11)
add_subdirectory(Source/RHI)

# Renderer on top of the RHI (material system)
add_subdirectory(Source/Render)

# Check tool only: reproduction of the Direct3D 8 renderer, for materialtest
add_subdirectory(Source/RenderCheck)
