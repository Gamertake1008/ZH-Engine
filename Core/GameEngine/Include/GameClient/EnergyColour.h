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

// FILE: EnergyColour.h ///////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: all that glows at General Mercer (shields, domes, beams, lights of the models) glows in
// the colour of its player. Only for the drawing.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "Common/GameType.h"
#include "GameClient/Color.h"

/// The colour of a player as light: as bright as this colour can be. Without a player it is a neon violet.
inline RGBColor getEnergyColour( Int playerColour )
{
	RGBColor rgb;
	rgb.setFromInt(playerColour);
	const Real most = max(rgb.red, max(rgb.green, rgb.blue));
	if (most < 0.1f)
	{
		const RGBColor violet = { 0.455f, 0.102f, 1.0f };
		return violet;
	}
	rgb.red /= most;
	rgb.green /= most;
	rgb.blue /= most;
	return rgb;
}

/// 5, 6 and 5 bits in a whole number below 65536, for a vertex. Shaders/EnergyColour.hlsli takes it apart.
inline Real packEnergyColour( Int playerColour )
{
	const RGBColor rgb = getEnergyColour(playerColour);
	return (Real)((Int)(rgb.red * 31.0f + 0.5f) << 11 | (Int)(rgb.green * 63.0f + 0.5f) << 5 | (Int)(rgb.blue * 31.0f + 0.5f));
}

/// The light it throws on what is around it.
inline RGBColor getEnergyLight( Int playerColour, Real strength, Real white = 0.0f )
{
	RGBColor rgb = getEnergyColour(playerColour);
	rgb.red = (rgb.red + (1.0f - rgb.red) * white) * strength;
	rgb.green = (rgb.green + (1.0f - rgb.green) * white) * strength;
	rgb.blue = (rgb.blue + (1.0f - rgb.blue) * white) * strength;
	return rgb;
}
