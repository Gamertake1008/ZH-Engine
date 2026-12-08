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

// The game window around the picture, the same for every backend.

#pragma once

// Gives the window a client area of width x height (Renderer::Set_Render_Device and
// Set_Device_Resolution with resize_window). Full screen: at the top left, on top of the
// others. In a window: centred in the work area of its monitor, moved to fit if it can.
// Does nothing when the client area already has that size.
void Fit_Render_Window(void * window, int width, int height, bool windowed);
