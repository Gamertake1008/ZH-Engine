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

// Draw state log: which fixed-function states the game really draws with.
//
// The Direct3D 11 renderer has to reproduce every combination of render states,
// texture stage states, texture formats and shaders the game draws with. With the
// environment variable ZH_DRAWSTATE_LOG=<file> set, every draw call reads the state
// the Direct3D 8 device really uses (not the wrapper's shadow copy), counts equal
// combinations, and writes them to <file> (most used first) every 300 frames and at
// shutdown. Costs a lot of time per draw: for measuring runs only.

#pragma once

namespace DrawStateLog
{
	// Reads ZH_DRAWSTATE_LOG; false (and every call below does nothing) when not set.
	bool Init();
	// kind: what draws ("indexed", "up", "points"); primitive: the D3DPRIMITIVETYPE.
	void Record(const char * kind, unsigned primitive);
	// Names a shader handle in the log (the name the Direct3D 11 renderer uses).
	void Name_Shader(bool pixel_shader, unsigned long handle, const char * name);
	void End_Frame();
	void Shutdown();
	bool Is_Enabled();
}
