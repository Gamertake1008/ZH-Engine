/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2025 Electronic Arts Inc.
**
**	This program is free software: you can redistribute it and/or modify
**	it under the terms of the GNU General Public License as published by
**	the Free Software Foundation, either version 3 of the License, or
**	(at your option) any later version.
**
**	This program is distributed in the hope that it will be useful,
**	but WITHOUT ANY WARRANTY; without even the implied warranty of
**	MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
**	GNU General Public License for more details.
**
**	You should have received a copy of the GNU General Public License
**	along with this program.  If not, see <http://www.gnu.org/licenses/>.
*/

// rendereffect.h
// Effects: things the game draws with a shader of their own instead of a W3D material
// (water, terrain, screen filters ...). An effect is drawn by one Renderer call that
// sets everything the effect needs for that draw; the caller only describes what to
// draw with one of the structures below. Each renderer implements the effect once:
// the Direct3D 8 renderer as the game drew it before, the Direct3D 11 renderer with
// a hand written HLSL shader.

#pragma once

class TextureClass;

// A texture laid over the world from above. Its coordinates come from the world
// position of each pixel (z does not count):
//   u = (x + origin[0]) * scale[0] + offset[0]
//   v = (y + origin[1]) * scale[1] + offset[1]
// The effect decides what the layer does (multiply, add ...) and how it is filtered.
// use_origin and use_offset say which of the two additions the game made: false = the
// value is 0 and was left out. The Direct3D 8 renderer builds the layer's texture matrix
// step by step as the game did, and adding a 0 can turn a -0 into +0 there.
struct RenderProjectedLayer
{
	TextureClass * texture;   // nullptr = no layer
	float origin[2];
	float scale[2];
	float offset[2];
	bool use_origin;
	bool use_offset;
};

// ----------------------------------------------------------------------------
//
// Layers on W3D materials (Renderer::Begin_Shroud_Pass ...): the game lays the shroud,
// the clouds and the cross-fade mask over things drawn with a W3D material. A layer sits
// on one texture stage of the material: that stage takes the layer's texture and its
// coordinates from the world position, everything else of the material stays.
//
//   Shroud pass (stage 0): the draws are made once more over what they drew before
//     (depth compared for equal), unlit, the screen colour multiplied by the shroud.
//     Debug builds with fog of war: the shroud blended over by its alpha instead.
//   Shroud layer (shore waves): colour and alpha times the shroud.
//   Shroud colour layer (trees): colour times the shroud, alpha as before.
//   Cloud layer (bridges): colour and alpha times the clouds; linear, repeating.
//   Mask pass (cross-fade): the colour is the mask, opaque and unlit.
//
// The shroud and the mask use the filter and address settings of their textures.
//
// ----------------------------------------------------------------------------

// ----------------------------------------------------------------------------
//
// Terrain (HeightMap, Renderer::Begin_Terrain ... End_Terrain): the tiles of the map,
// drawn with the W3D material and shader the caller set (lighting, depth, blending)
// and a pixel shader for the colour. The vertices carry the colour (light, alpha =
// weight of the second texture) and two uv sets into the same tile atlas:
//
//   colour = lerp(tile0, tile1, vertex.a) * vertex.rgba * clouds * light map
//
//   tile0 uses uv set 0, tile1 uv set 1; both clamp at the edges. Filter: point, or
//   linear (bilinear and trilinear); mip levels linear with trilinear, else tile0 point
//   and tile1 linear (as the game set it). The clouds and the light map are projected
//   layers (only the ones in use): the clouds linear, the light map point when made
//   smaller and linear when made larger; both repeat (wrap).
//
// ----------------------------------------------------------------------------

enum RenderTerrainFilter
{
	RenderTerrainFilter_Point,
	RenderTerrainFilter_Bilinear,
	RenderTerrainFilter_Trilinear,
};

struct RenderTerrainDesc
{
	TextureClass * tiles[2];          // the atlas for uv set 0 and 1 (the terrain passes the same twice)
	RenderTerrainFilter filter;
	bool use_clouds;                  // the layers in use; their textures are bound as they are
	RenderProjectedLayer clouds;
	bool use_light_map;
	RenderProjectedLayer light_map;
};

// ----------------------------------------------------------------------------
//
// Flat terrain (FlatHeightMap / W3DTerrainBackground, Renderer::Begin_Flat_Terrain ...
// End_Terrain): the terrain of the lower terrain detail levels and of WorldBuilder. One
// texture per tile, which the caller sets on stage 1 for each tile (Renderer::Set_Texture),
// with uv set 0. Over the material and shader the caller set, not blended:
//
//   colour = tile * shroud * vertex.rgba * clouds * light map   (the layers in use)
//
//   The tile clamps; filter as the terrain's (mip levels linear with trilinear, else
//   point). The shroud is filtered linearly and clamps, the clouds and the light map
//   are filtered linearly and repeat (wrap).
//
// ----------------------------------------------------------------------------

struct RenderFlatTerrainDesc
{
	RenderTerrainFilter filter;
	bool use_shroud;                  // the layers in use
	RenderProjectedLayer shroud;
	bool use_clouds;
	RenderProjectedLayer clouds;      // texture also set when not in use (the game set it on two stages first)
	bool use_light_map;
	RenderProjectedLayer light_map;   // texture also set when not in use (the game bound it once more)
};

// ----------------------------------------------------------------------------
//
// Roads (W3DRoadBuffer, Renderer::Begin_Road ... End_Road), also the tiles of the terrain
// that blend three textures (HeightMap::renderExtraBlendTiles): the texture with uv set
// 0 over the terrain, over the material and shader the caller set:
//
//   colour = texture * clouds * light map * vertex.rgba
//
//   Blended over by alpha, depth tested (less or equal) but not written, unlit. The
//   texture uses its own filter and address settings, mip levels linear with trilinear
//   (filter), else point. The clouds and the light map are projected layers (only the
//   ones in use) that repeat (wrap); the light map point when made smaller and linear
//   when made larger, the clouds linear. Their textures may set their own filters when
//   applied.
//
//   terrain_tiles: the texture is the tile atlas of the terrain (the three-way tiles).
//   It then clamps and is filtered as the terrain's tiles (filter: point, or linear), and
//   the stages are first set up as the game's alpha terrain texture did when applied
//   (texture * vertex colour, uv set 1, stage 1 off), which the road then sets over.
//
// ----------------------------------------------------------------------------

struct RenderRoadDesc
{
	TextureClass * texture;
	bool terrain_tiles;
	RenderTerrainFilter filter;
	bool use_clouds;                  // the layers in use
	RenderProjectedLayer clouds;
	bool use_light_map;
	RenderProjectedLayer light_map;
};

// ----------------------------------------------------------------------------
//
// Scorch marks (W3DScorch, Renderer::Begin_Scorches, then the caller draws): the scorch
// texture with uv set 0 over the terrain, with the vertex buffers the caller set and the
// material set before:
//
//   colour = texture * vertex.rgb,  alpha = texture.a
//
//   Blended over by alpha (W3D's alpha shader), stage 1 off. The texture clamps and is
//   filtered as the terrain's tiles. Nothing is reset afterwards (the game did not).
//
// ----------------------------------------------------------------------------

struct RenderScorchDesc
{
	TextureClass * texture;
	RenderTerrainFilter filter;
};

// ----------------------------------------------------------------------------
//
// Water (W3DWater): rivers and water areas of the map, and the water grid of a few
// maps. The vertices carry the world position, the colour (map light times water
// colour, alpha = opacity) and two uv sets. Not culled (seen from both sides), depth
// tested against the scene (less or equal) but not written.
//
//   River (RenderWater_River):
//     colour = vertex.rgb * water.rgb + (sparkles.rgb * noise.rgb + edge.rgb) * vertex.a
//     alpha  = water.a * edge.a
//     water and sparkles use uv set 0, the alpha edge uv set 1. The shroud is already
//     in the vertex colour.
//     Blended over the screen with alpha; additive: colour * alpha added to the screen.
//
//   Area (RenderWater_Area) and grid:
//     colour = (vertex.rgb * water.rgb + sparkles.rgb * noise.rgb) * shroud.rgb
//     alpha  = vertex.a * water.a
//     water and sparkles use uv set 0; without a shroud the shroud factor is 1.
//     Blended over the screen with alpha; additive: colour added to the screen.
//     Soft edge: the weight is the alpha already on the screen instead (the terrain
//     writes how deep the water is there), so the water fades out at the shore.
//
//   The water texture is filtered as its own filter settings say. Sparkles, noise and
//   alpha edge are filtered linearly and repeat (wrap). The shroud layer uses the
//   filter and address settings of the shroud texture.
//
// ----------------------------------------------------------------------------

enum RenderWaterKind
{
	RenderWater_River,
	RenderWater_Area,
};

struct RenderWaterDesc
{
	RenderWaterKind kind;
	TextureClass * water;            // base texture
	TextureClass * sparkles;         // white highlights on black
	RenderProjectedLayer noise;      // multiplies the sparkles
	TextureClass * alpha_edge;       // river only: fades the river out at its banks
	RenderProjectedLayer shroud;     // area only: texture nullptr = no shroud
	bool additive;
	bool soft_edge;                  // area only
};
