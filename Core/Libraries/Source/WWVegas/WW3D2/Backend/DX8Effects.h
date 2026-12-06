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

// DX8Effects.h
// What the effects of the Direct3D 8 renderer (DX8Effects.cpp) keep on the device.

#pragma once

// Releases the effects' pixel shaders: before the device is reset (they are made again
// at their next draw).
void DX8Effects_Release_Device_Resources();

// Releases everything the effects keep, before the device goes.
void DX8Effects_Shutdown();
