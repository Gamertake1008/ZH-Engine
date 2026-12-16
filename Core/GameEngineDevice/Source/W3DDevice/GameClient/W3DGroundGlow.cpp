/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2026 TheSuperHackers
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

#include "W3DDevice/GameClient/W3DGroundGlow.h"

#include <math.h>

#include "Common/GameMemory.h"
#include "Common/GlobalData.h"
#include "Common/MapObject.h"
#include "GameLogic/GameLogic.h"
#include "W3DDevice/GameClient/WorldHeightMap.h"
#include "WW3D2/indexbuffer.h"
#include "WW3D2/packedcolor.h"
#include "WW3D2/Renderer.h"
#include "WW3D2/shader.h"
#include "WW3D2/surfaceclass.h"
#include "WW3D2/texture.h"
#include "WW3D2/vertexbuffer.h"
#include "WW3D2/vertexformat.h"
#include "WW3D2/vertmaterial.h"

namespace
{

// Integer hash to 0..1 (texture pattern and flicker phases; no random generator is touched).
Real glowHash(UnsignedInt x, UnsignedInt y, UnsignedInt salt)
{
	UnsignedInt h = x * 0x8da6b343U ^ y * 0xd8163841U ^ salt * 0xcb1ab31fU;
	h ^= h >> 16;
	h *= 0x7feb352dU;
	h ^= h >> 15;
	h *= 0x846ca68bU;
	h ^= h >> 16;
	return (Real)(h & 0xffffU) / 65535.0f;
}

Real smoothStep(Real edge0, Real edge1, Real x)
{
	Real t = (x - edge0) / (edge1 - edge0);
	t = t < 0.0f ? 0.0f : (t > 1.0f ? 1.0f : t);
	return t * t * (3.0f - 2.0f * t);
}

// Value noise on a torus of period cells, so the texture tiles.
Real tiledNoise(Real x, Real y, Int period, UnsignedInt salt)
{
	const Int ix = (Int)floorf(x);
	const Int iy = (Int)floorf(y);
	const Real fx = x - ix;
	const Real fy = y - iy;
	const Real ux = fx * fx * (3.0f - 2.0f * fx);
	const Real uy = fy * fy * (3.0f - 2.0f * fy);
	const UnsignedInt x0 = (UnsignedInt)(((ix % period) + period) % period);
	const UnsignedInt y0 = (UnsignedInt)(((iy % period) + period) % period);
	const UnsignedInt x1 = (x0 + 1) % period;
	const UnsignedInt y1 = (y0 + 1) % period;
	const Real a = glowHash(x0, y0, salt);
	const Real b = glowHash(x1, y0, salt);
	const Real c = glowHash(x0, y1, salt);
	const Real d = glowHash(x1, y1, salt);
	return (a + (b - a) * ux) + ((c + (d - c) * ux) - (a + (b - a) * ux)) * uy;
}

// Distance to the nearest point minus distance to the second nearest one, cells on a torus:
// about zero on the border between two cells (the cracks).
Real tiledCellEdge(Real x, Real y, Int period)
{
	const Int ix = (Int)floorf(x);
	const Int iy = (Int)floorf(y);
	Real f1 = 1.0e9f;
	Real f2 = 1.0e9f;
	for (Int dy = -1; dy <= 1; ++dy)
	{
		for (Int dx = -1; dx <= 1; ++dx)
		{
			const Int cx = ix + dx;
			const Int cy = iy + dy;
			const UnsignedInt wx = (UnsignedInt)(((cx % period) + period) % period);
			const UnsignedInt wy = (UnsignedInt)(((cy % period) + period) % period);
			const Real px = cx + 0.15f + 0.7f * glowHash(wx, wy, 11);
			const Real py = cy + 0.15f + 0.7f * glowHash(wx, wy, 23);
			const Real d = sqrtf((px - x) * (px - x) + (py - y) * (py - y));
			if (d < f1)
			{
				f2 = f1;
				f1 = d;
			}
			else if (d < f2)
			{
				f2 = d;
			}
		}
	}
	return f2 - f1;
}

Real terrainHeight(WorldHeightMap &map, Int x, Int y)
{
	x += map.getBorderSizeInline();
	y += map.getBorderSizeInline();
	return map.getDataPtr()[x + y * map.getXExtent()] * MAP_HEIGHT_SCALE;
}

}

W3DGroundGlow::W3DGroundGlow() : m_vertices(nullptr), m_indices(nullptr), m_texture(nullptr)
{
}

W3DGroundGlow::~W3DGroundGlow()
{
	freeBuffers();
}

void W3DGroundGlow::allocateBuffers()
{
	freeBuffers();
	if (!TheGlobalData->m_useGroundGlow || TheGlobalData->m_headless)
	{
		return;
	}
	m_vertices = NEW_REF(DX8VertexBufferClass, (RenderVertex_XYZDUV1, MAX_VERTICES, DX8VertexBufferClass::USAGE_DYNAMIC));
	m_indices = NEW_REF(DX8IndexBufferClass, (MAX_INDICES));
	makeTexture();
}

void W3DGroundGlow::freeBuffers()
{
	REF_PTR_RELEASE(m_vertices);
	REF_PTR_RELEASE(m_indices);
	REF_PTR_RELEASE(m_texture);
}

void W3DGroundGlow::clearAll()
{
	m_points.clear();
}

void W3DGroundGlow::add(const Vector3 &location, Real radius, const Vector3 &color)
{
	if (radius <= 0.0f || TheGameLogic == nullptr)
	{
		return;
	}
	const UnsignedInt now = TheGameLogic->getFrame();
	if (!m_points.empty())
	{
		// A new point only when the beam moved a quarter of its radius or a few frames passed:
		// the trail stays continuous without thousands of points.
		const GlowPoint &last = m_points.back();
		const Real dx = location.X - last.location.X;
		const Real dy = location.Y - last.location.Y;
		if (dx * dx + dy * dy < radius * radius * 0.0625f && now - last.birthFrame < 4)
		{
			return;
		}
	}
	GlowPoint p;
	p.location = location;
	p.radius = radius;
	p.birthFrame = now;
	p.seed = glowHash((UnsignedInt)(Int)location.X, (UnsignedInt)(Int)location.Y, now);
	// The plasma in the beam's colour, a quarter white (blue cannon: blue white, superweapon general: pink).
	p.plasma = color * 0.75f + Vector3(0.25f, 0.25f, 0.25f);
	if ((Int)m_points.size() >= MAX_POINTS)
	{
		m_points.pop_front();
	}
	m_points.push_back(p);
}

// A grey pattern that tiles: dark plates with bright, branching cracks between them and some
// soft noise. The vertex colour gives it plasma blue or ember orange.
bool W3DGroundGlow::makeTexture()
{
	SurfaceClass *surface = NEW_REF(SurfaceClass, (TEXTURE_SIZE, TEXTURE_SIZE, WW3D_FORMAT_A8R8G8B8));
	int pitch = 0;
	unsigned char *bits = (unsigned char *)surface->Lock(&pitch);
	if (bits == nullptr)
	{
		REF_PTR_RELEASE(surface);
		return false;
	}
	const Int cells = 6;
	for (Int y = 0; y < TEXTURE_SIZE; ++y)
	{
		UnsignedInt *row = (UnsignedInt *)(bits + y * pitch);
		for (Int x = 0; x < TEXTURE_SIZE; ++x)
		{
			const Real u = (Real)x / TEXTURE_SIZE;
			const Real v = (Real)y / TEXTURE_SIZE;
			const Real edge = tiledCellEdge(u * cells, v * cells, cells);
			const Real fineEdge = tiledCellEdge(u * cells * 3.0f, v * cells * 3.0f, cells * 3);
			const Real crack = 1.0f - smoothStep(0.0f, 0.09f, edge);
			const Real fineCrack = 1.0f - smoothStep(0.0f, 0.07f, fineEdge);
			const Real noise = tiledNoise(u * 16.0f, v * 16.0f, 16, 5) * 0.6f + tiledNoise(u * 32.0f, v * 32.0f, 32, 7) * 0.4f;
			Real value = 0.22f + 0.38f * noise + 0.85f * crack + 0.35f * fineCrack * noise;
			value = value > 1.0f ? 1.0f : value;
			const UnsignedInt g = (UnsignedInt)(value * 255.0f + 0.5f);
			row[x] = 0xff000000U | g << 16 | g << 8 | g;
		}
	}
	surface->Unlock();
	m_texture = NEW_REF(TextureClass, (surface, MIP_LEVELS_ALL));
	REF_PTR_RELEASE(surface);
	if (m_texture == nullptr)
	{
		return false;
	}
	m_texture->Get_Filter().Set_U_Addr_Mode(TextureFilterClass::TEXTURE_ADDRESS_REPEAT);
	m_texture->Get_Filter().Set_V_Addr_Mode(TextureFilterClass::TEXTURE_ADDRESS_REPEAT);
	return true;
}

void W3DGroundGlow::draw(WorldHeightMap &map)
{
	if (TheGameLogic == nullptr || !TheGlobalData->m_useGroundGlow)
	{
		return;
	}
	const UnsignedInt now = TheGameLogic->getFrame();
	while (!m_points.empty() && (now < m_points.front().birthFrame || now - m_points.front().birthFrame >= LIFE_FRAMES))
	{
		m_points.pop_front();
	}
	if (m_points.empty() || !Renderer::Has_Device())
	{
		return;
	}
	if (m_vertices == nullptr)
	{
		m_vertices = NEW_REF(DX8VertexBufferClass, (RenderVertex_XYZDUV1, MAX_VERTICES, DX8VertexBufferClass::USAGE_DYNAMIC));
		m_indices = NEW_REF(DX8IndexBufferClass, (MAX_INDICES));
	}
	if (m_texture == nullptr && !makeTexture())
	{
		return;
	}

	Int numVertices = 0;
	Int numIndices = 0;
	{
		DX8VertexBufferClass::WriteLockClass lockVertices(m_vertices);
		DX8IndexBufferClass::WriteLockClass lockIndices(m_indices);
		VertexFormatXYZDUV1 *vb = (VertexFormatXYZDUV1 *)lockVertices.Get_Vertex_Array();
		UnsignedShort *ib = lockIndices.Get_Index_Array();
		const Real lift = MAP_HEIGHT_SCALE / 8.0f;
		const Real seconds = (Real)now / LOGICFRAMES_PER_SECOND;

		// Newest first: when the buffers are full the oldest, dimmest points are left out.
		for (std::deque<GlowPoint>::reverse_iterator it = m_points.rbegin(); it != m_points.rend(); ++it)
		{
			const GlowPoint &p = *it;
			const Real age = (Real)(now - p.birthFrame) / LOGICFRAMES_PER_SECOND;

			// Colour by age: a white flash, blue plasma for about a second, then the heat turns
			// orange and fades as embers; the last seconds fade to nothing.
			const Real flash = expf(-age / 0.25f);
			const Real plasma = expf(-age / 1.1f);
			const Real heatIn = smoothStep(0.4f, 2.5f, age);
			const Real heat = heatIn * (age < 3.0f ? 1.0f : expf(-(age - 3.0f) / 8.0f));
			const Real flicker = 0.82f + 0.18f * sinf(seconds * 7.0f + p.seed * 6.2832f) * sinf(seconds * 2.3f + p.seed * 17.0f);
			const Real fadeOut = 1.0f - smoothStep(20.0f, 30.0f, age);
			const Real weight = 0.4f * fadeOut;
			const Real r = (0.6f * flash + p.plasma.X * plasma + 1.0f * heat * flicker) * weight;
			const Real g = (0.6f * flash + p.plasma.Y * plasma + 0.36f * heat * flicker) * weight;
			const Real b = (0.6f * flash + p.plasma.Z * plasma + 0.07f * heat * flicker) * weight;
			if (r + g + b < 0.004f)
			{
				continue;
			}

			// The ground under the point, on the height map grid as the scorch marks.
			const Real radius = p.radius;
			Int minX = REAL_TO_INT_FLOOR((p.location.X - radius) / MAP_XY_FACTOR);
			Int minY = REAL_TO_INT_FLOOR((p.location.Y - radius) / MAP_XY_FACTOR);
			Int maxX = REAL_TO_INT_CEIL((p.location.X + radius) / MAP_XY_FACTOR) + 1;
			Int maxY = REAL_TO_INT_CEIL((p.location.Y + radius) / MAP_XY_FACTOR) + 1;
			const Int border = map.getBorderSizeInline();
			minX = minX < -border ? -border : minX;
			minY = minY < -border ? -border : minY;
			maxX = maxX > map.getXExtent() - border ? map.getXExtent() - border : maxX;
			maxY = maxY > map.getYExtent() - border ? map.getYExtent() - border : maxY;
			const Int countX = maxX - minX;
			const Int countY = maxY - minY;
			if (countX < 2 || countY < 2)
			{
				continue;
			}
			if (numVertices + countX * countY > MAX_VERTICES || numIndices + 6 * (countX - 1) * (countY - 1) > MAX_INDICES)
			{
				break;
			}

			const Int start = numVertices;
			for (Int j = minY; j < maxY; ++j)
			{
				for (Int i = minX; i < maxX; ++i)
				{
					const Real X = i * MAP_XY_FACTOR;
					const Real Y = j * MAP_XY_FACTOR;
					const Real dx = X - p.location.X;
					const Real dy = Y - p.location.Y;
					Real falloff = 1.0f - sqrtf(dx * dx + dy * dy) / radius;
					falloff = falloff < 0.0f ? 0.0f : falloff;
					falloff = falloff * sqrtf(falloff);
					vb->x = X;
					vb->y = Y;
					vb->z = terrainHeight(map, i, j) + lift;
					vb->diffuse = Pack_Color_Clamp(Vector4(r * falloff, g * falloff, b * falloff, 1.0f));
					// The pattern in world space: about 13 world units per crack cell.
					vb->u1 = X / 80.0f;
					vb->v1 = Y / 80.0f;
					++vb;
					++numVertices;
				}
			}
			for (Int j = 0; j < countY - 1; ++j)
			{
				for (Int i = 0; i < countX - 1; ++i)
				{
					const UnsignedShort v0 = (UnsignedShort)(start + j * countX + i);
					const Bool flip = map.getFlipState(i + minX + border, j + minY + border);
					if (flip)
					{
						*ib++ = v0 + 1;
						*ib++ = v0 + countX;
						*ib++ = v0;
						*ib++ = v0 + 1;
						*ib++ = v0 + 1 + countX;
						*ib++ = v0 + countX;
					}
					else
					{
						*ib++ = v0;
						*ib++ = v0 + 1 + countX;
						*ib++ = v0 + countX;
						*ib++ = v0;
						*ib++ = v0 + 1;
						*ib++ = v0 + 1 + countX;
					}
					numIndices += 6;
				}
			}
		}
	}
	if (numIndices == 0)
	{
		return;
	}

	// Drawn like the game's additive terrain decals (W3DProjectedShadowManager::flushDecals): unlit
	// vertex colour times the texture, added to the picture. The glow collects it like particles.
	static Matrix4x4 identity(true);
	ShaderClass::Invalidate();
	VertexMaterialClass *material = VertexMaterialClass::Get_Preset(VertexMaterialClass::PRELIT_DIFFUSE);
	Renderer::Set_Material(material);
	REF_PTR_RELEASE(material);
	Renderer::Set_Texture(0, m_texture);
	Renderer::Set_Shader(ShaderClass::_PresetAdditiveShader);
	Renderer::Apply_Render_State_Changes();
	Renderer::Set_Index_Buffer(m_indices, 0);
	Renderer::Set_Transform(RenderTransform_World, identity);
	Renderer::Set_Vertex_Buffer(m_vertices);
	Renderer::Draw_Triangles(0, numIndices / 3, 0, numVertices);
	ShaderClass::Invalidate();
}
