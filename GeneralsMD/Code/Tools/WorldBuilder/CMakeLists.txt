set(WORLDBUILDER_SRC
    "src/addplayerdialog.cpp"
    "src/AutoEdgeOutTool.cpp"
    "src/BaseBuildProps.cpp"
    "src/BlendEdgeTool.cpp"
    "src/BlendMaterial.cpp"
    "src/BorderTool.cpp"
    "src/brushoptions.cpp"
    "src/BrushTool.cpp"
    "src/BuildList.cpp"
    "src/BuildListTool.cpp"
    "src/CameraOptions.cpp"
    "src/CButtonShowColor.cpp"
    "src/CellWidth.cpp"
    "src/CFixTeamOwnerDialog.cpp"
    "src/ContourOptions.cpp"
    "src/CUndoable.cpp"
    "src/DrawObject.cpp"
    "src/EditAction.cpp"
    "src/EditCondition.cpp"
    "src/EditCoordParameter.cpp"
    "src/EditGroup.cpp"
    "src/EditObjectParameter.cpp"
    "src/EditParameter.cpp"
    "src/ExportScriptsOptions.cpp"
    "src/EyedropperTool.cpp"
    "src/FeatherOptions.cpp"
    "src/FeatherTool.cpp"
    "src/FenceOptions.cpp"
    "src/FenceTool.cpp"
    "src/FloodFillTool.cpp"
    "src/GlobalLightOptions.cpp"
    "src/GroveOptions.cpp"
    "src/GroveTool.cpp"
    "src/HandScrollTool.cpp"
    "src/ImpassableOptions.cpp"
    "src/LayersList.cpp"
    "src/LightOptions.cpp"
    "src/MainFrm.cpp"
    "src/mapobjectprops.cpp"
    "src/MapPreview.cpp"
    "src/MapSettings.cpp"
    "src/MeshMoldOptions.cpp"
    "src/MeshMoldTool.cpp"
    "src/MoundOptions.cpp"
    "src/MoundTool.cpp"
    "src/MyToolbar.cpp"
    "src/NewHeightMap.cpp"
    "src/ObjectOptions.cpp"
    "src/ObjectPreview.cpp"
    "src/ObjectTool.cpp"
    "src/OpenMap.cpp"
    "src/OptionsPanel.cpp"
    "src/PickUnitDialog.cpp"
    "src/playerlistdlg.cpp"
    "src/PointerTool.cpp"
    "src/PolygonTool.cpp"
    "src/propedit.cpp"
    "src/RampOptions.cpp"
    "src/RampTool.cpp"
    "src/RoadOptions.cpp"
    "src/RoadTool.cpp"
    "src/RulerOptions.cpp"
    "src/RulerTool.cpp"
    "src/SaveMap.cpp"
    "src/ScorchOptions.cpp"
    "src/ScorchTool.cpp"
    "src/ScriptActionsFalse.cpp"
    "src/ScriptActionsTrue.cpp"
    "src/ScriptConditions.cpp"
    "src/ScriptDialog.cpp"
    "src/ScriptProperties.cpp"
    "src/SelectMacrotexture.cpp"
    "src/ShadowOptions.cpp"
    "src/SplashScreen.cpp"
    "src/StdAfx.cpp"
    "src/TeamBehavior.cpp"
    "src/TeamGeneric.cpp"
    "src/TeamIdentity.cpp"
    "src/TeamObjectProperties.cpp"
    "src/TeamReinforcement.cpp"
    "src/teamsdialog.cpp"
    "src/TerrainMaterial.cpp"
    "src/TerrainModal.cpp"
    "src/TerrainSwatches.cpp"
    "src/TileTool.cpp"
    "src/Tool.cpp"
    "src/WaterOptions.cpp"
    "src/WaterTool.cpp"
    "src/WaypointOptions.cpp"
    "src/WaypointTool.cpp"
    "src/WBFrameWnd.cpp"
    "src/WBHeightMap.cpp"
    "src/WBPopupSlider.cpp"
    "src/wbview.cpp"
    "src/wbview3d.cpp"
    "src/WHeightMapEdit.cpp"
    "src/WorldBuilder.cpp"
    "src/WorldBuilderDoc.cpp"
    "src/WorldBuilderView.cpp"
    "include/addplayerdialog.h"
    "include/AutoEdgeOutTool.h"
    "include/BaseBuildProps.h"
    "include/BlendEdgeTool.h"
    "include/BlendMaterial.h"
    "include/BorderTool.h"
    "include/brushoptions.h"
    "include/BrushTool.h"
    "include/BuildList.h"
    "include/BuildListTool.h"
    "include/CameraOptions.h"
    "include/CButtonShowColor.h"
    "include/CellWidth.h"
    "include/CFixTeamOwnerDialog.h"
    "include/ContourOptions.h"
    "include/CUndoable.h"
    "include/DrawObject.h"
    "include/EditAction.h"
    "include/EditCondition.h"
    "include/EditCoordParameter.h"
    "include/EditGroup.h"
    "include/EditObjectParameter.h"
    "include/EditParameter.h"
    "include/ExportScriptsOptions.h"
    "include/EyedropperTool.h"
    "include/FeatherOptions.h"
    "include/FeatherTool.h"
    "include/FenceOptions.h"
    "include/FenceTool.h"
    "include/FloodFillTool.h"
    "include/GlobalLightOptions.h"
    "include/GroveOptions.h"
    "include/GroveTool.h"
    "include/HandScrollTool.h"
    "include/ImpassableOptions.h"
    "include/LayersList.h"
    "include/LightOptions.h"
    "include/MainFrm.h"
    "include/mapobjectprops.h"
    "include/MapPreview.h"
    "include/MapSettings.h"
    "include/MeshMoldOptions.h"
    "include/MeshMoldTool.h"
    "include/MoundOptions.h"
    "include/MoundTool.h"
    "include/MyToolbar.h"
    "include/NewHeightMap.h"
    "include/ObjectOptions.h"
    "include/ObjectPreview.h"
    "include/ObjectTool.h"
    "include/OpenMap.h"
    "include/OptionsPanel.h"
    "include/PickUnitDialog.h"
    "include/playerlistdlg.h"
    "include/PointerTool.h"
    "include/PolygonTool.h"
    "include/propedit.h"
    "include/RampOptions.h"
    "include/RampTool.h"
    "include/RoadOptions.h"
    "include/RoadTool.h"
    "include/RulerOptions.h"
    "include/RulerTool.h"
    "include/SaveMap.h"
    "include/ScorchOptions.h"
    "include/ScorchTool.h"
    "include/ScriptActionsFalse.h"
    "include/ScriptActionsTrue.h"
    "include/ScriptConditions.h"
    "include/ScriptDialog.h"
    "include/ScriptProperties.h"
    "include/SelectMacrotexture.h"
    "include/ShadowOptions.h"
    "include/SplashScreen.h"
    "include/StdAfx.h"
    "include/TeamBehavior.h"
    "include/TeamGeneric.h"
    "include/TeamIdentity.h"
    "include/TeamReinforcement.h"
    "include/teamsdialog.h"
    "include/TerrainMaterial.h"
    "include/TerrainModal.h"
    "include/TerrainSwatches.h"
    "include/TileTool.h"
    "include/Tool.h"
    "include/WaterOptions.h"
    "include/WaterTool.h"
    "include/WaypointOptions.h"
    "include/WaypointTool.h"
    "include/WBFrameWnd.h"
    "include/WBHeightMap.h"
    "include/wbview.h"
    "include/wbview3d.h"
    "include/WHeightMapEdit.h"
    "include/WorldBuilder.h"
    "include/WorldBuilderDoc.h"
    "include/WorldBuilderView.h"
)

# The WorldBuilder, once per renderer, like the game (GeneralsMD/Code/Main): the same sources,
# only the renderer library (and the name) differs.
#   WorldBuilderZH       Direct3D 8 (the reference until the old renderer is deleted)
#   WorldBuilderZH-dx11  Direct3D 11
function(add_worldbuilder_executable target output_name renderer)
    add_executable(${target} WIN32)

    target_sources(${target} PRIVATE ${WORLDBUILDER_SRC})

    target_include_directories(${target} PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}
        include
        res
    )

    target_precompile_headers(${target} PRIVATE
        [["Precompiled/BasePrecomp.h"]] # Must be first
        [["WWLib/always.h"]]
        [["Common/STLTypedefs.h"]]
        [["StdAfx.h"]]
        [["WWLib/WWCommon.h"]]
    )

    target_link_libraries(${target} PRIVATE
        imm32
        vfw32
        winmm
        z_gameenginedevice
        ${renderer}
        zi_always
    )

    if(WIN32 OR "${CMAKE_SYSTEM}" MATCHES "Windows")
        target_link_options(${target} PRIVATE /NODEFAULTLIB:libci.lib /NODEFAULTLIB:libc.lib)
        target_compile_definitions(${target} PRIVATE _AFXDLL)
        target_sources(${target} PRIVATE res/WorldBuilder.rc)
        set_target_properties(${target} PROPERTIES OUTPUT_NAME "${output_name}${RTS_BUILD_OUTPUT_SUFFIX}")
    else()
        string(TOLOWER "${output_name}" lower_name)
        set_target_properties(${target} PROPERTIES OUTPUT_NAME "${lower_name}${RTS_BUILD_OUTPUT_SUFFIX}")
    endif()
endfunction()

add_worldbuilder_executable(z_worldbuilder WorldBuilderZH z_ww3d2_dx8)
add_worldbuilder_executable(z_worldbuilder_dx11 WorldBuilderZH-dx11 z_ww3d2_d3d11)
