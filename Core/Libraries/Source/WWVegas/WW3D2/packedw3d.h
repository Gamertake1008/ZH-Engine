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

// packedw3d.h
// Packed W3D files (scripts/models/w3dpack.py writes them): detailed models take an eighth of the
// space. The game makes the ordinary W3D file of them in memory when it loads the model
// (WW3DAssetManager::Load_3D_Assets), so nothing behind that knows of them.
//
// File: "JGW1", unsigned size of the W3D file, unsigned size of the records, then the records
// as one zlib stream. The records make the W3D file from its start to its end:
//   0 raw        unsigned n, n bytes as they are (chunk headers and everything small)
//   1 positions  unsigned n, 3 floats low, 3 floats high, 3 columns: 16 bits between low and high
//   2 normals    unsigned n, 2 columns: octahedral coordinates, 0..65534
//   3 triangles  unsigned n, 3 columns: the corners. Attributes are 0; the plane is computed from
//                the positions record before it
//   4 uvs        unsigned n, 2 floats low, 2 floats high, 2 columns
//   5 counting   unsigned n: the unsigneds 0 .. n - 1
// A column is n 16 bit values: each the difference to the one before, its sign in the lowest
// bit, first the low bytes of all, then the high bytes.

#pragma once

#include <vector>

// True if the file starts like a packed W3D file.
bool Is_Packed_W3D(const void * data, unsigned size);

// Makes the W3D file. False if the data is damaged.
bool Unpack_W3D(const void * data, unsigned size, std::vector<unsigned char> & out);
