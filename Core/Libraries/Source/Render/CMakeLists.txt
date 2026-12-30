# Renderer on top of the RHI: GPU resources in engine terms (textures, surfaces,
# buffers, texture and vertex formats) and the material shader in W3D terms
# (W3DMaterial). Used by the Direct3D 11 renderer.
# No Direct3D 8 model lives here: the reproduction of the old fixed-function
# pipeline is a check tool in RenderCheck (core_render_check).

add_library(core_render STATIC
    Include/Render/VertexFormat.h
    Source/VertexFormat.cpp
    Include/Render/TextureFormat.h
    Source/TextureFormat.cpp
    Include/Render/TextureResource.h
    Source/TextureResource.cpp
    Include/Render/SurfaceOps.h
    Source/SurfaceOps.cpp
    Include/Render/DeviceResources.h
    Source/DeviceResources.cpp
    Include/Render/BufferResource.h
    Source/BufferResource.cpp
    Include/Render/W3DMaterial.h
    Source/W3DMaterial.cpp
    Shaders/W3DMaterial.hlsl
    Shaders/W3DVertex.hlsli
    Shaders/W3DPixel.hlsli
    Shaders/EnergyColour.hlsli
    Include/Render/W3DEffects.h
    Source/W3DEffects.cpp
    Shaders/Layers.hlsli
    Shaders/PixelLights.hlsli
    Shaders/Terrain.hlsl
    Shaders/FlatTerrain.hlsl
    Shaders/Road.hlsl
    Shaders/Scorch.hlsl
    Shaders/Trees.hlsl
    Shaders/Screen.hlsl
    Shaders/Smudge.hlsl
    Shaders/Shield.hlsl
    Shaders/Rail.hlsl
    Shaders/Lightning.hlsl
    Shaders/Dome.hlsl
    Shaders/Ground.hlsl
    Shaders/PointSprite.hlsl
    Shaders/Grayscale.hlsl
    Shaders/Water.hlsl
    Shaders/Monochrome.hlsl
    Include/Render/GammaRamp.h
    Source/GammaRamp.cpp
    Shaders/GammaRamp.hlsl
    Include/Render/ScaledCopy.h
    Source/ScaledCopy.cpp
    Shaders/ScaledCopy.hlsl
    Include/Render/PostEffects.h
    Source/PostEffects.cpp
    Shaders/PostEffects.hlsl
    Include/Render/ShadowMap.h
    Source/ShadowMap.cpp
    Shaders/ShadowMap.hlsl
    Include/Render/AmbientOcclusion.h
    Source/AmbientOcclusion.cpp
    Shaders/AmbientOcclusion.hlsl
)
set_source_files_properties(Shaders/W3DMaterial.hlsl Shaders/W3DVertex.hlsli Shaders/W3DPixel.hlsli Shaders/EnergyColour.hlsli Shaders/Layers.hlsli Shaders/PixelLights.hlsli
    Shaders/Terrain.hlsl Shaders/FlatTerrain.hlsl Shaders/Road.hlsl Shaders/Scorch.hlsl Shaders/Screen.hlsl Shaders/Smudge.hlsl Shaders/Shield.hlsl Shaders/Rail.hlsl Shaders/Dome.hlsl Shaders/Ground.hlsl Shaders/Lightning.hlsl Shaders/PointSprite.hlsl Shaders/Grayscale.hlsl Shaders/Monochrome.hlsl Shaders/Trees.hlsl Shaders/Water.hlsl Shaders/GammaRamp.hlsl Shaders/ScaledCopy.hlsl Shaders/PostEffects.hlsl Shaders/ShadowMap.hlsl Shaders/AmbientOcclusion.hlsl PROPERTIES HEADER_FILE_ONLY TRUE)

target_include_directories(core_render PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/Include)
target_link_libraries(core_render PUBLIC core_rhi)

set(_w3d_includes Shaders/W3DVertex.hlsli Shaders/W3DPixel.hlsli)
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl vsMain vs_5_0 g_W3DMaterial_VS INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_AlphaTest DEFINES ALPHA_TEST INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowEmit DEFINES GLOW_EMIT INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowEmit_AlphaTest DEFINES GLOW_EMIT ALPHA_TEST INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowBlock DEFINES GLOW_BLOCK INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowBlock_AlphaTest DEFINES GLOW_BLOCK ALPHA_TEST INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowPremultiplied DEFINES GLOW_PREMULTIPLIED INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowEmissiveMap DEFINES GLOW_EMISSIVE_MAP INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowEmissiveMap_AlphaTest DEFINES GLOW_EMISSIVE_MAP ALPHA_TEST INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowPremultiplied_AlphaTest DEFINES GLOW_PREMULTIPLIED ALPHA_TEST INCLUDES ${_w3d_includes})
# Dynamic lights per pixel (PixelLights.hlsli): the lit vertex part and the lit pixel variants.
set(_lit_includes ${_w3d_includes} Shaders/PixelLights.hlsli)
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl vsMain vs_5_0 g_W3DMaterial_VS_Lit DEFINES PIXEL_LIGHTS INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_Lit DEFINES PIXEL_LIGHTS INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_AlphaTest_Lit DEFINES ALPHA_TEST PIXEL_LIGHTS INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_Detail DEFINES PIXEL_LIGHTS SURFACE_DETAIL INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_AlphaTest_Detail DEFINES ALPHA_TEST PIXEL_LIGHTS SURFACE_DETAIL INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_NightLamps DEFINES GLOW_EMISSIVE_MAP NIGHT_LAMPS INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_NightLamps_AlphaTest DEFINES GLOW_EMISSIVE_MAP NIGHT_LAMPS ALPHA_TEST INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_NightLamps_Lit DEFINES GLOW_EMISSIVE_MAP NIGHT_LAMPS PIXEL_LIGHTS INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_NightLamps_AlphaTest_Lit DEFINES GLOW_EMISSIVE_MAP NIGHT_LAMPS ALPHA_TEST PIXEL_LIGHTS INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_Windows DEFINES PIXEL_LIGHTS SURFACE_DETAIL GLOW_WINDOWS INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_AlphaTest_Windows DEFINES ALPHA_TEST PIXEL_LIGHTS SURFACE_DETAIL GLOW_WINDOWS INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowBlock_Lit DEFINES GLOW_BLOCK PIXEL_LIGHTS INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowBlock_AlphaTest_Lit DEFINES GLOW_BLOCK ALPHA_TEST PIXEL_LIGHTS INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowEmissiveMap_Lit DEFINES GLOW_EMISSIVE_MAP PIXEL_LIGHTS INCLUDES ${_lit_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_W3DMaterial_PS_GlowEmissiveMap_AlphaTest_Lit DEFINES GLOW_EMISSIVE_MAP ALPHA_TEST PIXEL_LIGHTS INCLUDES ${_lit_includes})

# Effects (Render/W3DEffects.h): the vertex shaders and the pixel shader variants of each.
# Terrain and roads share the vertex part with the projected layers (Layers.hlsli).
set(_layer_includes ${_w3d_includes} Shaders/Layers.hlsli Shaders/PixelLights.hlsli)
rhi_add_shader(core_render Shaders/Terrain.hlsl vsMain vs_5_0 g_Layers_VS INCLUDES ${_layer_includes})
foreach(_layers 0 1 2)
    rhi_add_shader(core_render Shaders/Terrain.hlsl psMain ps_5_0 g_Terrain_PS_${_layers} DEFINES LAYERS=${_layers} INCLUDES ${_layer_includes})
    rhi_add_shader(core_render Shaders/Terrain.hlsl psMain ps_5_0 g_Terrain_PS_${_layers}_AlphaTest DEFINES LAYERS=${_layers} ALPHA_TEST INCLUDES ${_layer_includes})
    rhi_add_shader(core_render Shaders/Road.hlsl psMain ps_5_0 g_Road_PS_${_layers} DEFINES LAYERS=${_layers} INCLUDES ${_layer_includes})
    rhi_add_shader(core_render Shaders/Road.hlsl psMain ps_5_0 g_Road_PS_${_layers}_AlphaTest DEFINES LAYERS=${_layers} ALPHA_TEST INCLUDES ${_layer_includes})
    # Dynamic lights per pixel (Grafik C1)
    rhi_add_shader(core_render Shaders/Terrain.hlsl psMain ps_5_0 g_Terrain_PS_${_layers}_Lit DEFINES LAYERS=${_layers} PIXEL_LIGHTS INCLUDES ${_layer_includes})
    rhi_add_shader(core_render Shaders/Terrain.hlsl psMain ps_5_0 g_Terrain_PS_${_layers}_AlphaTest_Lit DEFINES LAYERS=${_layers} ALPHA_TEST PIXEL_LIGHTS INCLUDES ${_layer_includes})
    rhi_add_shader(core_render Shaders/Road.hlsl psMain ps_5_0 g_Road_PS_${_layers}_Lit DEFINES LAYERS=${_layers} PIXEL_LIGHTS INCLUDES ${_layer_includes})
    rhi_add_shader(core_render Shaders/Road.hlsl psMain ps_5_0 g_Road_PS_${_layers}_AlphaTest_Lit DEFINES LAYERS=${_layers} ALPHA_TEST PIXEL_LIGHTS INCLUDES ${_layer_includes})
endforeach()
# Flat terrain: up to three projected layers (stage 0 through the material's mapping).
foreach(_layers 0 1 2 3)
    rhi_add_shader(core_render Shaders/FlatTerrain.hlsl psMain ps_5_0 g_FlatTerrain_PS_${_layers} DEFINES LAYERS=${_layers} INCLUDES ${_layer_includes})
    rhi_add_shader(core_render Shaders/FlatTerrain.hlsl psMain ps_5_0 g_FlatTerrain_PS_${_layers}_AlphaTest DEFINES LAYERS=${_layers} ALPHA_TEST INCLUDES ${_layer_includes})
endforeach()
rhi_add_shader(core_render Shaders/Scorch.hlsl vsMain vs_5_0 g_Scorch_VS INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Scorch.hlsl psMain ps_5_0 g_Scorch_PS INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Scorch.hlsl psMain ps_5_0 g_Scorch_PS_AlphaTest DEFINES ALPHA_TEST INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Smudge.hlsl psMain ps_5_0 g_Smudge_PS INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Smudge.hlsl psMain ps_5_0 g_Smudge_PS_AlphaTest DEFINES ALPHA_TEST INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Smudge.hlsl psMain ps_5_0 g_Smudge_PS_Screen DEFINES SCREEN INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Smudge.hlsl psMain ps_5_0 g_Smudge_PS_Screen_AlphaTest DEFINES SCREEN ALPHA_TEST INCLUDES ${_w3d_includes})
# The effects of energy (Renderer::EnergyEffect): with GLOW into the glow target too.
foreach(_energy Shield Rail Dome Ground Lightning)
    rhi_add_shader(core_render Shaders/${_energy}.hlsl vsMain vs_5_0 g_${_energy}_VS INCLUDES ${_w3d_includes} Shaders/EnergyColour.hlsli)
    rhi_add_shader(core_render Shaders/${_energy}.hlsl psMain ps_5_0 g_${_energy}_PS INCLUDES ${_w3d_includes} Shaders/EnergyColour.hlsli)
    rhi_add_shader(core_render Shaders/${_energy}.hlsl psMain ps_5_0 g_${_energy}_PS_Glow DEFINES GLOW INCLUDES ${_w3d_includes} Shaders/EnergyColour.hlsli)
endforeach()
rhi_add_shader(core_render Shaders/Monochrome.hlsl psMain ps_5_0 g_Monochrome_PS INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/PointSprite.hlsl vsMain vs_5_0 g_PointSprite_VS INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Grayscale.hlsl psMain ps_5_0 g_Grayscale_PS INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Screen.hlsl vsMain vs_5_0 g_Screen_VS INCLUDES ${_w3d_includes})
# Trees: their own vertex part (Trees.vso), the colour from the material's pixel shader.
rhi_add_shader(core_render Shaders/Trees.hlsl vsMain vs_5_0 g_Trees_VS INCLUDES Shaders/W3DVertex.hlsli)
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_Trees_PS DEFINES DEPTH_OUT INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/W3DMaterial.hlsl psMain ps_5_0 g_Trees_PS_AlphaTest DEFINES ALPHA_TEST DEPTH_OUT INCLUDES ${_w3d_includes})
# Water: rivers (RIVER) and areas (the grid too), the two ps.1.1 shaders of the game.
rhi_add_shader(core_render Shaders/Water.hlsl vsMain vs_5_0 g_Water_VS_River DEFINES RIVER INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Water.hlsl vsMain vs_5_0 g_Water_VS_Area INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Water.hlsl psMain ps_5_0 g_Water_PS_River DEFINES RIVER INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Water.hlsl psMain ps_5_0 g_Water_PS_River_AlphaTest DEFINES RIVER ALPHA_TEST INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Water.hlsl psMain ps_5_0 g_Water_PS_Area INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Water.hlsl psMain ps_5_0 g_Water_PS_Area_AlphaTest DEFINES ALPHA_TEST INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Water.hlsl vsMain vs_5_0 g_Water_VS_River_Surface DEFINES RIVER WATER_SURFACE INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Water.hlsl vsMain vs_5_0 g_Water_VS_Area_Surface DEFINES WATER_SURFACE INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Water.hlsl psSurface ps_5_0 g_Water_PS_River_Surface DEFINES RIVER WATER_SURFACE INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/Water.hlsl psSurface ps_5_0 g_Water_PS_Area_Surface DEFINES WATER_SURFACE INCLUDES ${_w3d_includes})
rhi_add_shader(core_render Shaders/GammaRamp.hlsl vsMain vs_5_0 g_GammaRamp_VS)
rhi_add_shader(core_render Shaders/GammaRamp.hlsl psMain ps_5_0 g_GammaRamp_PS)
rhi_add_shader(core_render Shaders/ScaledCopy.hlsl vsMain vs_5_0 g_ScaledCopy_VS)
rhi_add_shader(core_render Shaders/ScaledCopy.hlsl psMain ps_5_0 g_ScaledCopy_PS)
rhi_add_shader(core_render Shaders/PostEffects.hlsl vsMain vs_5_0 g_PostEffects_VS)
rhi_add_shader(core_render Shaders/PostEffects.hlsl psPrefilter ps_5_0 g_PostEffects_Prefilter_PS)
rhi_add_shader(core_render Shaders/PostEffects.hlsl psDownsample ps_5_0 g_PostEffects_Downsample_PS)
rhi_add_shader(core_render Shaders/PostEffects.hlsl psUpsample ps_5_0 g_PostEffects_Upsample_PS)
rhi_add_shader(core_render Shaders/PostEffects.hlsl psComposite ps_5_0 g_PostEffects_Composite_PS)
# Shadow maps (Grafik C2, Render/ShadowMap.h)
rhi_add_shader(core_render Shaders/ShadowMap.hlsl vsCaster vs_5_0 g_ShadowMap_Caster_VS)
rhi_add_shader(core_render Shaders/ShadowMap.hlsl vsScreen vs_5_0 g_ShadowMap_Screen_VS)
rhi_add_shader(core_render Shaders/ShadowMap.hlsl psResolve ps_5_0 g_ShadowMap_Resolve_PS)
rhi_add_shader(core_render Shaders/ShadowMap.hlsl psResolveMS ps_5_0 g_ShadowMap_ResolveMS_PS)
# Ambient occlusion (Grafik C3, Render/AmbientOcclusion.h)
rhi_add_shader(core_render Shaders/AmbientOcclusion.hlsl vsScreen vs_5_0 g_AmbientOcclusion_Screen_VS)
rhi_add_shader(core_render Shaders/AmbientOcclusion.hlsl psDistance ps_5_0 g_AmbientOcclusion_Distance_PS)
rhi_add_shader(core_render Shaders/AmbientOcclusion.hlsl psDistanceMS ps_5_0 g_AmbientOcclusion_DistanceMS_PS)
rhi_add_shader(core_render Shaders/AmbientOcclusion.hlsl psOcclusion ps_5_0 g_AmbientOcclusion_Occlusion_PS)
rhi_add_shader(core_render Shaders/AmbientOcclusion.hlsl psBlur ps_5_0 g_AmbientOcclusion_Blur_PS)
rhi_add_shader(core_render Shaders/AmbientOcclusion.hlsl psApply ps_5_0 g_AmbientOcclusion_Apply_PS)
rhi_add_shader(core_render Shaders/AmbientOcclusion.hlsl psApplyMS ps_5_0 g_AmbientOcclusion_ApplyMS_PS)
