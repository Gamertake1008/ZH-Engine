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

// TheSuperHackers @refactor Moved out of DX8Wrapper (Do_Onetime_Device_Dependent_Inits and
// Do_Onetime_Device_Dependent_Shutdowns), in the same order, so every backend starts them.

#include "devicesubsystems.h"

#include "boxrobj.h"
#include "dx8indexbuffer.h"
#include "dx8renderer.h"
#include "dx8vertexbuffer.h"
#include "missingtexture.h"
#include "pointgr.h"
#include "shattersystem.h"
#include "shdlib.h"
#include "sortingrenderer.h"
#include "textureloader.h"
#include "vertmaterial.h"

void DeviceSubsystems::Init()
{
	MissingTexture::_Init();
	TheDX8MeshRenderer.Init();
	SHD_INIT;
	BoxRenderObjClass::Init();
	VertexMaterialClass::Init();
	PointGroupClass::_Init(); // This needs the VertexMaterialClass to be initted
	ShatterSystem::Init();
	TextureLoader::Init();
}

void DeviceSubsystems::Shutdown()
{
	TextureLoader::Deinit();
	SortingRendererClass::Deinit();
	DynamicVBAccessClass::_Deinit();
	DynamicIBAccessClass::_Deinit();
	ShatterSystem::Shutdown();
	PointGroupClass::_Shutdown();
	VertexMaterialClass::Shutdown();
	BoxRenderObjClass::Shutdown();
	SHD_SHUTDOWN;
	TheDX8MeshRenderer.Shutdown();
	MissingTexture::_Deinit();
}
