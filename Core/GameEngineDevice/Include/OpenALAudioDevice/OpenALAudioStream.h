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

// FILE: OpenALAudioStream.h
// The sound of a video (FFmpegVideoPlayer): decoded blocks are queued on one OpenAL source and
// played in order. OpenALAudioManager::getHandleForBink hands it out.

#pragma once

#include <AL/al.h>

#include <cstddef>
#include <vector>

namespace OpenALDevice
{

class OpenALAudioStream
{
public:
	OpenALAudioStream();
	~OpenALAudioStream();

	// Stops and drops everything queued, for the next video.
	void reset();
	// Starts playing what is queued, or goes on after running dry. Does nothing while it plays.
	void play();
	// Takes back the blocks that have been played.
	void update();
	// Queues one block of interleaved samples; format from OpenALAudioManager::getALFormat.
	void bufferData(const void *data, size_t bytes, ALenum format, int sampleRate);
	// 0 to 1. -mute sets 0.
	void setVolume(float volume);

private:
	ALuint m_source;
	std::vector<ALuint> m_freeBuffers;
	std::vector<ALuint> m_allBuffers;
};

} // namespace OpenALDevice
