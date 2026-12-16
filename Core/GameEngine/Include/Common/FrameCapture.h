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

// FrameCapture.h
// Command line request to save the rendered picture at given logic frames and quit
// after the last one:  -captureFrames 300,900,1800 -captureDir C:\shots
// Used with -replay to compare the picture of two builds (renderer changes,
// Direct3D 8 against Direct3D 11) frame by frame.

#pragma once

#include "Common/AsciiString.h"

#include <vector>

struct FrameCaptureRequest
{
	std::vector<UnsignedInt> frames; ///< ascending logic frames still to capture
	AsciiString directory;           ///< where frame_NNNNNN.bmp files go (default: working directory)
	Bool fastForward = FALSE;        ///< -captureFastForward: replay fast forward until FastForwardLead frames before the first capture
	Bool isActive() const { return !frames.empty(); }
	/// Lead of normal play before the first capture: effects seen in it build up as without fast forward.
	enum { FastForwardLead = 300 };
	/// Whether the replay fast forward (the F key, TiVO mode) is to be on at this logic frame.
	Bool wantsFastForward(UnsignedInt frame) const { return fastForward && isActive() && frame + FastForwardLead < frames.front(); }
};

extern FrameCaptureRequest TheFrameCapture;
