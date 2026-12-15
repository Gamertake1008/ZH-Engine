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

// FILE: OpenALAudioStream.cpp

#include "Lib/BaseType.h"
#include "OpenALAudioDevice/OpenALAudioStream.h"

#include <algorithm>

namespace OpenALDevice
{

OpenALAudioStream::OpenALAudioStream() : m_source(0)
{
	alGenSources(1, &m_source);
	if (alGetError() != AL_NO_ERROR) {
		m_source = 0;
		return;
	}
	// Plays in the middle, at full level: no position, no distance.
	alSourcei(m_source, AL_SOURCE_RELATIVE, AL_TRUE);
	alSource3f(m_source, AL_POSITION, 0.0f, 0.0f, 0.0f);
	alSourcef(m_source, AL_ROLLOFF_FACTOR, 0.0f);
}

OpenALAudioStream::~OpenALAudioStream()
{
	reset();
	if (m_source) {
		alDeleteSources(1, &m_source);
	}
	if (!m_allBuffers.empty()) {
		alDeleteBuffers((ALsizei)m_allBuffers.size(), m_allBuffers.data());
	}
}

void OpenALAudioStream::reset()
{
	if (!m_source) return;
	alSourceStop(m_source);
	alSourcei(m_source, AL_BUFFER, 0);
	m_freeBuffers = m_allBuffers;
}

void OpenALAudioStream::play()
{
	if (!m_source) return;
	ALint state = AL_STOPPED;
	ALint queued = 0;
	alGetSourcei(m_source, AL_SOURCE_STATE, &state);
	alGetSourcei(m_source, AL_BUFFERS_QUEUED, &queued);
	if (state != AL_PLAYING && queued > 0) {
		alSourcePlay(m_source);
	}
}

void OpenALAudioStream::update()
{
	if (!m_source) return;
	ALint processed = 0;
	alGetSourcei(m_source, AL_BUFFERS_PROCESSED, &processed);
	while (processed-- > 0) {
		ALuint buffer = 0;
		alSourceUnqueueBuffers(m_source, 1, &buffer);
		if (alGetError() != AL_NO_ERROR) break;
		m_freeBuffers.push_back(buffer);
	}
}

void OpenALAudioStream::bufferData(const void *data, size_t bytes, ALenum format, int sampleRate)
{
	if (!m_source || !data || bytes == 0 || format == AL_NONE || sampleRate <= 0) return;
	ALuint buffer;
	if (m_freeBuffers.empty()) {
		alGenBuffers(1, &buffer);
		if (alGetError() != AL_NO_ERROR) return;
		m_allBuffers.push_back(buffer);
	} else {
		buffer = m_freeBuffers.back();
		m_freeBuffers.pop_back();
	}
	alBufferData(buffer, format, data, (ALsizei)bytes, sampleRate);
	if (alGetError() != AL_NO_ERROR) {
		m_freeBuffers.push_back(buffer);
		return;
	}
	alSourceQueueBuffers(m_source, 1, &buffer);
	// A source that ran out of data stops; start it again once new data is
	// there. A source that was never started stays AL_INITIAL until play().
	ALint state = AL_INITIAL;
	alGetSourcei(m_source, AL_SOURCE_STATE, &state);
	if (state == AL_STOPPED) {
		alSourcePlay(m_source);
	}
}

void OpenALAudioStream::setVolume(float volume)
{
	if (m_source) alSourcef(m_source, AL_GAIN, std::max(0.0f, volume));
}

} // namespace OpenALDevice
