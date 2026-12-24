# Connection to the online lobby. Depends only on the Windows SDK.

add_library(core_lobbyconnection STATIC
    Include/LobbyConnection/HmacSha256.h
    Include/LobbyConnection/LobbyConnection.h
    HmacSha256.cpp
    LobbyConnection.cpp
)

target_include_directories(core_lobbyconnection PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/Include)
target_link_libraries(core_lobbyconnection PRIVATE core_config)
target_link_libraries(core_lobbyconnection PUBLIC bcrypt winhttp)
