/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2025 TheSuperHackers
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

// TheSuperHackers @feature Judgement 16/12/2026 Damage marks (Plan/Grafik-Gesamtplan D1): where a
// building was hit, so the material shader darkens and cracks its walls there. Drawing only:
// the logic reports the hits (Weapon.cpp) and never reads anything back.

#pragma once

#include "WWMath/vector3.h"

struct RenderDamageMarks
{
	enum { MAX_MARKS = 16 };

	int count = 0;
	unsigned version = 0;            ///< counts every change, so the renderer uploads only after one
	float marks[MAX_MARKS][4] = {};  ///< x, y, z in world space, radius in world units
	float params[MAX_MARKS][4] = {}; ///< strength 0..1, seed 0..1, unused, unused

	/// A hit at a point of the building. A hit close to a mark makes that mark stronger
	/// instead of adding one; when all marks are used, the nearest one takes it.
	void add(const Vector3 & point, float radius, float strength, float seed)
	{
		int nearest = -1;
		float nearestDistSqr = 0.0f;
		for (int i = 0; i < count; ++i)
		{
			const float dx = marks[i][0] - point.X;
			const float dy = marks[i][1] - point.Y;
			const float dz = marks[i][2] - point.Z;
			const float distSqr = dx * dx + dy * dy + dz * dz;
			if (nearest < 0 || distSqr < nearestDistSqr)
			{
				nearest = i;
				nearestDistSqr = distSqr;
			}
		}
		const float mergeDist = 0.5f * (nearest >= 0 && marks[nearest][3] < radius ? marks[nearest][3] : radius);
		if (nearest >= 0 && (count == MAX_MARKS || nearestDistSqr < mergeDist * mergeDist))
		{
			// Stronger and a little larger, the centre moves a bit towards the new hit.
			float * m = marks[nearest];
			float * p = params[nearest];
			const float w = strength / (p[0] + strength);
			m[0] += (point.X - m[0]) * w * 0.5f;
			m[1] += (point.Y - m[1]) * w * 0.5f;
			m[2] += (point.Z - m[2]) * w * 0.5f;
			const float grown = m[3] + radius * 0.15f;
			const float largest = (m[3] > radius ? m[3] : radius) * 1.6f;
			m[3] = grown < largest ? grown : largest;
			const float sum = p[0] + strength * 0.6f;
			p[0] = sum < 1.0f ? sum : 1.0f;
		}
		else
		{
			marks[count][0] = point.X;
			marks[count][1] = point.Y;
			marks[count][2] = point.Z;
			marks[count][3] = radius;
			params[count][0] = strength < 1.0f ? strength : 1.0f;
			params[count][1] = seed;
			params[count][2] = 0.0f;
			params[count][3] = 0.0f;
			++count;
		}
		++version;
	}
};
