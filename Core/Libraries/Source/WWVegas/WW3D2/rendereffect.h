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

class Matrix3D;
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
// Screen filters (W3DShaderManager, Renderer::Draw_Monochrome ...): the 3D view was drawn
// into the screen copy (Renderer::Start_Rendering_To_Screen_Copy), the filter draws the
// copy back over the view as one rectangle. Neither depth tested nor written, unlit;
// the copy clamps at its edges and is filtered linearly without mip levels (cross-fade:
// with the filter the draw before left on stage 0, the game set none).
//
//   Monochrome (black and white, tinted):
//     grey   = dot(copy.rgb, (0.3, 0.59, 0.11))
//     colour = lerp(copy.rgb, grey * tint, fade)   (fade 0 = the copy as it is)
//     alpha  = grey; not blended.
//
//   Cross-fade: the copy holds the old picture, the screen the new one. The old picture
//   is blended over the screen by its weight, which the scene's mask pass wrote into the
//   copy's alpha (SCENE_PASS_ALPHA_MASK):
//     colour = copy.rgb * mask.rgb,  weight = copy.a * mask.a   (mask: with a mask texture,
//     its uv set given apart, clamped, no mip levels; else 1) * vertex colour (white)
//     screen = colour * weight + screen * (1 - weight)
//
//   Motion blur: the copy drawn as it is (not blended, alpha = the vertex alpha), then the
//   layers over it, each a slightly larger part of the copy (the caller gives their uv),
//   blended by the layer colour's alpha:
//     alpha:    screen = copy * a + screen * (1 - a)
//     additive: screen = copy * a + screen
//   no_setup is a quirk of the game: with a negative filter mode (only from a map script,
//   CAMERA_MOTION_BLUR_FOLLOW) it set up nothing before the draws (material, shader, the
//   textures, depth off), so they used what the draw before left. The Direct3D 8 renderer
//   keeps that; a renderer that sets its whole state per draw sets up as usual.
//
//   Screen alpha fill (soft water edges): only the alpha of the rectangle is written, with
//   the alpha of the quad's colour; colour stays. Afterwards the renderer writes colour
//   without alpha (red, green, blue), the game's usual state. The Direct3D 8 renderer
//   draws it with the states left by the draw before: the game set its shader (opaque,
//   untextured, depth not tested or written) and the prelit material without applying them.
//
// ----------------------------------------------------------------------------

// The rectangle of the view on the screen (pixels) and its texture coordinates.
struct RenderScreenQuad
{
	int x, y, width, height;
	float uv[4];                      // left, top, right, bottom
	unsigned colour;                  // vertex colour, ARGB
};

struct RenderMonochromeDesc
{
	TextureClass * copy;
	RenderScreenQuad quad;
	float tint[3];
	float fade;
};

struct RenderCrossFadeDesc
{
	TextureClass * copy;
	TextureClass * mask;              // nullptr = no mask texture
	RenderScreenQuad quad;
	float mask_uv[4];                 // left, top, right, bottom
};

enum { RenderMotionBlur_MaxLayers = 30 };

struct RenderMotionBlurDesc
{
	TextureClass * copy;
	bool additive;
	bool no_setup;                    // see above
	RenderScreenQuad quad;            // drawn first, not blended
	unsigned layer_count;             // up to RenderMotionBlur_MaxLayers
	unsigned layer_colour;            // ARGB, the same for every layer
	float layer_uv[RenderMotionBlur_MaxLayers][4];  // left, top, right, bottom
};

// ----------------------------------------------------------------------------
//
// Script fade (W3DStatusCircle, map scripts FADE_ADD ...): a rectangle over the screen in
// a grey colour (the fade value), drawn with the buffers, transform, material and the
// shader the caller set (SC_ADD: blended screen + colour, untextured) and applied, only
// the blending differs:
//
//   add:      screen = screen + colour
//   subtract: screen = screen - colour
//   saturate: screen = screen * colour * 2, drawn twice (the game's "4x multiply")
//   multiply: screen = screen * colour
//
// Afterwards the blending is the caller's shader's again (add) or the caller invalidates
// the shader (ShaderClass::Invalidate) so the next draw sets its own.
//
// ----------------------------------------------------------------------------

enum RenderScreenFade
{
	RenderScreenFade_Add,
	RenderScreenFade_Subtract,
	RenderScreenFade_Saturate,
	RenderScreenFade_Multiply,
};

// ----------------------------------------------------------------------------
//
// Grey 2D images (Render2DClass with Enable_Grayscale: disabled buttons,
// Renderer::Draw_Grayscale_2D) with the opaque preset: not blended, depth tested less or
// equal and written, back faces culled; the vertex colour is not used:
//
//   grey = 0.29527 r + 0.58661 g + 0.11417 b + 0.00389   (r, g, b of the texture)
//
// That is how Direct3D 8 computes it: stage 0 makes c = a + tex * a with a = 128/255
// (MULTIPLYADD, texture factor alpha), stage 1 the dot product 4 * sum((c - 0.5) *
// (f - 0.5)) with the texture factor f = (165, 202, 142) / 255, i.e. the brightness
// weights 0.299, 0.587, 0.114 squeezed into the stages; the result is clamped to 0..1.
// Direct3D 8 devices without DOT3 (VMware's, dx8caps.cpp turns it off there) get
// colour = texture * 96/255 instead, darker but not grey; the Direct3D 11 renderer always
// draws the grey.
//
// ----------------------------------------------------------------------------

// ----------------------------------------------------------------------------
//
// Point sprites (W3DSnow, Renderer::Begin_Point_Sprites ... End_Point_Sprites): each point
// drawn with Renderer::Draw_Points becomes a square facing the screen, centred on the
// point, with the whole texture of stage 0 on it (u, v 0..1 from its top left corner),
// drawn with the material and shader the caller set. Its edge in pixels shrinks with the
// distance d of the point from the eye (view space):
//
//   edge = clamp(viewport height * size / d, min_size, max_size)
//
// (Direct3D 8: point scaling on with the factors A = 0, B = 0, C = 1.)
//
// ----------------------------------------------------------------------------

struct RenderPointSpriteDesc
{
	float size;
	float min_size;
	float max_size;
};

// ----------------------------------------------------------------------------
//
// Trees (W3DTreeBuffer, Renderer::Begin_Trees, Draw_Trees ... End_Trees): the trees, bushes
// and grass of the map, all types in one texture atlas, drawn with the shader and the
// atlas (stage 0) the caller set; stage 1 holds the shroud as a colour layer (colour times
// the shroud), when there is a shroud. The vertices (RenderVertex_XYZNDUV1) misuse the
// normal: x = the sway type (0 = none, 1.. = sway[x - 1]), y = colour scale, z = the
// height of the tree's base. With the tree shader (Trees.vso, Renderer::Create_Tree_Shader):
//
//   h        = position.z - base
//   position = position + h * sway          (x, y and z; the top moves most)
//   colour   = vertex.rgb * colour scale,  alpha = vertex.a
//   uv0      = the vertex uv
//   shroud   = ((position.xy before the sway) + shroud_offset) * shroud_scale
//
// Without the tree shader (0) the trees are drawn by the fixed pipeline with the states the
// draws before left (material, lighting): no sway, no colour scale, the shroud layer as
// projected (Set_Shroud_Colour_Layer). Only when the device cannot make the shader.
//
// ----------------------------------------------------------------------------

enum { RenderTrees_MaxSwayTypes = 10 };

struct RenderTreeDesc
{
	bool has_shroud;
	RenderProjectedLayer shroud;                  // the shroud's layer (has_shroud)
	float shroud_offset[2];                       // tree shader: shroud uv, see above
	float shroud_scale[2];
	float sway[RenderTrees_MaxSwayTypes][3];      // per sway type: x, y, z per unit of height
};

// ----------------------------------------------------------------------------
//
// Smudges (W3DSmudge, heat shimmer, Renderer::Begin_Smudges ... End_Smudges): the back
// buffer was copied into a texture of its size; each smudge is a quad of 4 triangles
// around a centre vertex, its uv pointing into the copy (the centre's moved a little),
// so the picture behind it looks bent. Over the buffers and transforms the caller set,
// with the prelit material, depth tested (less or equal) but not written, unlit:
//
//   colour = copy.rgb * vertex.rgb
//   screen = colour * vertex.a + screen * (1 - vertex.a)   (the copy's alpha is not read)
//
// The copy is filtered linearly without mip levels and repeats (wrap) at its edges:
// the game set clamp before, but applying the copy overwrote that with the copy's own
// settings (measured with every particle a smudge, smudge-test.patch). A second stage
// left on by the draw before (no texture) changes nothing.
//
// ----------------------------------------------------------------------------

// ----------------------------------------------------------------------------
//
// Effects of energy (Renderer::Begin_Energy ... End_Energy): the shields of units (W3DShieldFx,
// Shaders/Shield.hlsl), the beams of railguns (W3DRailFx, Rail.hlsl), domes (W3DDomeFx, Dome.hlsl)
// neon pictures on the ground (W3DGroundFx, Ground.hlsl) and lightning (W3DLightningFx, Lightning.hlsl). In world space with the camera's
// view set, depth tested but not written, both sides drawn, no texture; the picture is made in the
// shader, which also says what the vertices hold. Blended premultiplied (ONE / INV_SRC_ALPHA),
// glowing when the glow is on.
//
// ----------------------------------------------------------------------------
//
// Terrain particles (W3DTerrainParticles, particles with IsGroundAligned = Conforming
// in ParticleSystem.ini; no INI of the game uses it, mods can): the particle's texture
// laid over the terrain cells under it, uv outside 0..1 where the cells stick out over
// the particle. Renderer::Begin_Terrain_Particles ... End_Terrain_Particles, only when
// the particle has a texture: stage 0 keeps its filter, but outside 0..1 the texture
// is transparent black (border address, border colour 0) instead of repeating, so the
// cells around the particle add nothing. Everything else (shader, prelit material)
// is set by the caller. End_Terrain_Particles sets the texture's own filter and
// address settings again.
//
// ----------------------------------------------------------------------------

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

// ----------------------------------------------------------------------------
// Scene passes (W3DScene): settings for every draw of a whole pass of the 3D scene,
// over the materials of its objects. Renderer::Begin_Scene_Pass sets them,
// End_Scene_Pass sets the normal ones again.
//
//   alpha_only: only the alpha of the render target is written (the mask pass of the
//               cross-fade filter and of the wireframe view). Also sets the depth bias
//               to 0, as the game did; End_Scene_Pass writes colour again and leaves the
//               depth bias at 0.
//   wireframe:  only the edges of the triangles are drawn (wireframe view, debug builds).
// ----------------------------------------------------------------------------

struct RenderScenePassDesc
{
	bool alpha_only;
	bool wireframe;
};

// ----------------------------------------------------------------------------
// Colours of the wireframe view (debug builds). W3DScene turns coloring on
// (WW3D::Enable_Coloring) for the wireframe pass: every draw then takes its colour from
// the coloring colour, not from vertex colours, lighting or textures. The colour given
// to Enable_Coloring is not used; the coloring colour is the one set last.
//
//   Renderer::Begin_Wireframe_Terrain: the terrain (HeightMap) draws itself in grey
//               (0x808080, opaque) until End_Wireframe_Terrain.
//   Renderer::End_Wireframe_Terrain: sets green (0x008000, opaque), the colour of
//               everything drawn after the terrain, and stays until set again.
//
// Draws of the pass before the terrain take whatever colour was set last.
// ----------------------------------------------------------------------------

// ----------------------------------------------------------------------------
// Stencil test (Renderer::Set_Stencil): for the draws until the next Set_Stencil or
// Disable_Stencil. A pixel passes when (ref & read_mask) <compare> (stencil & read_mask);
// then pass, else fail, or depth_fail when the stencil test passed and the depth test
// failed. Only the bits of write_mask are written. Disable_Stencil turns the test off and
// keeps the other settings (the Direct3D 8 renderer keeps them as its render states).
// ----------------------------------------------------------------------------

enum RenderCompare
{
	RenderCompare_Never,
	RenderCompare_Less,
	RenderCompare_Equal,
	RenderCompare_LessEqual,
	RenderCompare_Greater,
	RenderCompare_NotEqual,
	RenderCompare_GreaterEqual,
	RenderCompare_Always,
};

enum RenderStencilOp
{
	RenderStencil_Keep,
	RenderStencil_Zero,
	RenderStencil_Replace,
	RenderStencil_IncrementSaturate,
	RenderStencil_DecrementSaturate,
	RenderStencil_Invert,
	RenderStencil_Increment,
	RenderStencil_Decrement,
};

struct RenderStencilDesc
{
	RenderCompare compare;
	unsigned ref;
	unsigned read_mask;
	unsigned write_mask;
	RenderStencilOp fail;
	RenderStencilOp depth_fail;
	RenderStencilOp pass;
};

// ----------------------------------------------------------------------------
// Units behind buildings (Renderer::Draw_Occluded_Colour, W3DScene): a rectangle over
// the 3D view drawn where the stencil holds a player's colour index, after the shader
// and material set before (W3DScene's player colour shader, prelit material).
//
//   Normal: drawn in colour (ARGB, blended by its alpha) where stencil == stencil_ref.
//   clear:  instead clears the stencil without drawing colour: pixels whose stencil, read
//           with clear_read_mask, is above 0x80 get 0x80, all others 0 (the volume shadows
//           then have all bits below the top one).
//
// The rectangle covers view_x .. view_x + view_width, from the top of the screen (not of
// the view: the game set its top corners to 0) to view_y + view_height. Nothing is drawn
// without a device. Afterwards blending is off (one, zero), the stencil test off and the
// depth test ALWAYS, as the game left them.
// ----------------------------------------------------------------------------

struct RenderOccludedColourDesc
{
	int view_x, view_y, view_width, view_height;
	unsigned colour;
	unsigned stencil_ref;
	bool clear;
	unsigned clear_read_mask;
};

// ----------------------------------------------------------------------------
// Volume shadows (W3DVolumetricShadowManager::renderShadows): the shadow volumes are
// counted in the stencil, then one rectangle darkens every pixel with a count.
//
// Begin_Shadow_Volumes: for the volume draws until End_Shadow_Volumes, after the shader,
// material and textures set before (the game's opaque shader, prelit material, no
// textures). Draws only into the stencil: no colour, no depth writes, depth test less or
// equal, flat shading, no lighting, no fog, no alpha test. A volume pixel counts where
// the stencil test (ref & read_mask) <compare> (stencil & read_mask) passes - the game
// keeps units behind buildings free of shadows with it - and its depth test passes.
// Front faces first (counted up, wrapping as the game had it); after
// Set_Shadow_Volume_Back_Faces the back faces (counted down, stopping at 0).
// End_Shadow_Volumes restores the colour writes and front face culling. The stencil test
// stays on with the volume settings.
// ----------------------------------------------------------------------------

struct RenderShadowVolumeDesc
{
	RenderCompare compare;
	unsigned ref;
	unsigned read_mask;
};

// ----------------------------------------------------------------------------
// The shadow rectangle (Renderer::Draw_Shadow_Fill, after the shader and material set
// before): multiplies the colour (ARGB) into every pixel whose stencil, read with
// count_read_mask, is 1 or more. Covers the view like RenderOccludedColourDesc (top
// corners at 0). Sets only the stencil test, reference, read mask and the pass operation
// (keep); the write mask and the fail operations stay as they were. Nothing is drawn
// without a device. Afterwards blending and the stencil test are off, shading is smooth
// and the depth test ALWAYS.
// ----------------------------------------------------------------------------

struct RenderShadowFillDesc
{
	int view_x, view_y, view_width, view_height;
	unsigned colour;
	unsigned count_read_mask;
};

// ----------------------------------------------------------------------------
// Texture shadows on the terrain (W3DProjectedShadowManager::renderProjectedTerrainShadow,
// SHADOW_PROJECTION; no original object has one, mods can): Begin_Projected_Shadow, the
// terrain draws, End_Projected_Shadow. The projector's material pass and the render state
// changes are applied before Begin. The draws only mark the shadow in the stencil, after
// the opaque objects (they hide the terrain behind them by the depth test of the
// projector's material pass). The colour comes from the shadow rectangle of the volume
// shadows (RenderShadowFillDesc), which the game draws after them, also without volume
// shadows; so a texture shadow is as dark as a volume shadow, and where shadows overlap
// it is not darker. No colour is
// written. Alpha test: shadow texture alpha >= 0x60 (the outline is opaque, its empty
// background has alpha 0). Every pixel that passes increments the stencil (test ALWAYS,
// ref 1, masks all bits). End turns the alpha test and the stencil test off and writes
// the colours that were written before Begin.
// ----------------------------------------------------------------------------

// ----------------------------------------------------------------------------
// Post effects (Etappe 3b, Render/PostEffects.h): Renderer::Apply_Post_Effects draws them on
// the finished picture of the 3D world, after the world and before the user interface. With
// every effect off it draws nothing and the picture stays as it was. Only into the back
// buffer: while the game draws into a texture nothing is drawn.
//   bloom: what is drawn additively (fire, flashes, lasers, sparks) glows; smoke drawn over
//          it covers the glow as it covers the picture. Collected between
//          Begin_Post_Effects and Apply_Post_Effects. bloom_strength scales the glow
//          (1 = as designed, 0 = none).
// ----------------------------------------------------------------------------

// TheSuperHackers @feature Judgement 17/12/2026 Soft shadows from a shadow map of the sun (Grafik C2,
// vault Plan/Schattenkarten.md), in place of the volume shadows' silhouettes:
// Begin_Shadow_Map; for each layer Begin_Shadow_Map_Layer and Draw_Shadow_Caster for each mesh of
// that layer that would cast a volume shadow; End_Shadow_Map.
// A layer is one sun position: the game raises the sun for some casters (ShadowSizeX), each
// layer is a map of the casters that take that sun. Each map covers the receivers (the box of
// the visible terrain) seen from its sun; casters may stand up to caster_reach world units
// nearer to the sun than the box. End_Shadow_Map darkens the picture where a map shadows it, as
// the volume shadows' rectangle darkens it: the colour multiplied into the picture once (the
// strongest shadow of the maps), only where the stencil test of the volume shadows
// (RenderShadowVolumeDesc) passes; over the receivers drawn so far (the depth buffer).
static const int RenderShadowMapLayers = 4;

struct RenderShadowMapDesc
{
	int layer_count;                          // 1 .. RenderShadowMapLayers
	float sun[RenderShadowMapLayers][3];      // world position of each layer's sun
	float box_center[3];                      // the receivers: world box
	float box_extent[3];
	float caster_reach;
};

// One mesh that casts a shadow: positions (3 floats each, the mesh's own space) and a 16-bit
// triangle list. key: the same for the same geometry while it lives (the renderer keeps it in
// GPU memory; Forget_Shadow_Caster when the geometry goes away). transform: the mesh to world.
// center, radius: a world sphere around the object, to leave out casters outside the map.
struct RenderShadowCaster
{
	const void * key;
	const float * positions;
	int vertex_count;
	const unsigned short * indices;
	int index_count;
	const Matrix3D * transform;
	float center[3];
	float radius;
};

struct RenderShadowMapResolveDesc
{
	RenderShadowVolumeDesc where; // the stencil test of the volume shadows
	unsigned colour;              // ARGB, the volume shadows' colour
};

// TheSuperHackers @feature Judgement 17/12/2026 A point light for the lights per pixel (Renderer::Set_Pixel_Lights):
// the game's dynamic light (W3DDynamicLight) as the terrain lights it (doTheDynamicLight).
struct RenderPixelLight
{
	float position[3];   // world
	float inner;         // the far attenuation range: full light up to inner,
	float outer;         // none from outer on
	float diffuse[3];    // the light's colours as the terrain takes them: without the intensity
	float ambient[3];    // (doTheDynamicLight reads Get_Diffuse and Get_Ambient alone)
	bool farAttenuation; // LightClass::FAR_ATTENUATION: the meshes take the far attenuation range
	                     // for the light's ambient part only with it (the terrain always)
};

// TheSuperHackers @feature Judgement 30/12/2026 Ambient occlusion (Grafik C3, Renderer::Draw_Ambient_Occlusion):
// corners, the ground under vehicles and the foot of buildings get darker, taken from the depth buffer.
struct RenderAmbientOcclusionDesc
{
	RenderShadowVolumeDesc where; // the stencil test of the volume shadows
	int quality;                  // 1 = half size, 2 = full size
	float radius;                 // world units: how far away something can still take light
	float strength;               // 0..1
	float exponent;               // above 1: darker corners
	bool debug;                   // diagnosis: the occlusion alone
};

struct RenderPostEffectsDesc
{
	bool bloom;
	float bloom_strength;
	float bloom_threshold; // brightness of what glows (linear, 0..1) where the glow starts
	float bloom_limit;     // the added glow eases towards this brightness (linear); 0 = no limit
	float bloom_source_limit; // a pixel of what glows counts at most this much (1 = one white draw); 0 = no limit
	bool bloom_debug;      // show what glows instead of the picture (diagnosis)
	// Soft particles: billboard particles (PointGroupClass) fade out over soft_particle_distance
	// world units in front of what is behind them, instead of cutting hard into the ground,
	// buildings and units. Off: no draw changes.
	bool soft_particles;
	float soft_particle_distance;
	// Sharp particles: billboard particle textures are sampled with this mip bias (negative = sharper,
	// 0 = off), so the HD levels of the effect textures show even when the sprites are small.
	float particle_mip_bias;
	// Sharp models: textures of opaque models (buildings, units) are sampled with this mip bias.
	float model_mip_bias;
	// Relief and gloss of opaque models, from their own textures (W3DMaterial.hlsl SURFACE_DETAIL):
	// height of white over black in world units (0 = off), gloss of the sun and of the sky.
	float surface_bump;
	float surface_gloss;
	float surface_sky;
	float night_windows; // lit windows and lamps at night (LightEnvironmentClass::Set_Night_Lights), 0 = off
	float water_surface = 0.0f; // the water of Grafik C4 (depth, mirror, foam), 0 = off
	float water_seconds = 0.0f; // the time of its waves
	float water_sun[4] = { 0.0f, 0.0f, 1.0f, 0.0f }; // direction to the sun, its strength
	// Ground detail: a large-scale variation of the brightness on the terrain (Terrain.hlsl).
	bool ground_detail;
	// Shockwaves: refraction rings drawn with the glow (only while bloom is on). Each: screen
	// x, y, radius and strength in pixels of the back buffer.
	enum { MAX_SHOCKWAVES = 8 };
	int shockwave_count;
	float shockwaves[MAX_SHOCKWAVES][4];
	// Heat shimmer: the hot air above what glows (fire, explosions, exhaust flames) wavers,
	// drawn with the glow (only while bloom is on). Strength in pixels at 1080 lines, 0 = off;
	// time_seconds moves the waves (any running clock of the client, never the logic).
	float heat_shimmer;
	float time_seconds;
	// Lens flares: where a very bright light is reported (the particle cannon's beam on the
	// ground), long thin bluish streaks of light across the picture, a halo and faint ghosts,
	// as in a camera lens (only while bloom is on). Each: screen x, y in pixels of the back
	// buffer, strength (0..1) and the size of the light in pixels.
	enum { MAX_LENS_FLARES = 4 };
	int lens_flare_count;
	float lens_flares[MAX_LENS_FLARES][4];
	float lens_flare_colors[MAX_LENS_FLARES][4]; // the light's colour: red, green, blue (0..1), unused
	// Sharpness of the finished picture and colour grading, also without bloom: 0..1, 0 = off.
	float sharpness;
	float grading;
};
