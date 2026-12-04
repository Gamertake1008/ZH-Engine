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

// TexCoords.cpp

#include "Render/TexCoords.h"

#include <cstring>

namespace render
{
namespace
{
void storeStage(int32_t out[4], const TextureStageCoords& stage, bool pretransformed)
{
	out[0] = int32_t(stage.source);
	out[1] = int32_t(stage.uvIndex);
	out[2] = int32_t(stage.transform.count);
	// Pre-transformed vertices: Direct3D 8 only projects with COUNT3/COUNT4 (verified).
	out[3] = stage.transform.projected && (!pretransformed || stage.transform.count >= 3);
}
} // namespace

TexCoordConstants texCoordConstants(const TextureStageCoords& stage0, const TextureStageCoords& stage1, bool pretransformed)
{
	TexCoordConstants c = {};
	storeStage(c.stage0, stage0, pretransformed);
	storeStage(c.stage1, stage1, pretransformed);
	std::memcpy(c.matrix0, stage0.matrix, sizeof(c.matrix0));
	std::memcpy(c.matrix1, stage1.matrix, sizeof(c.matrix1));
	return c;
}

} // namespace render
