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

// FILE: OpenALMiles.cpp
// The Miles functions of OpenALMiles.h, played with OpenAL Soft. WAV and MP3 are decoded with dr_wav and dr_mp3.

#include "Lib/BaseType.h"
#include "OpenALAudioDevice/OpenALMiles.h"

#include "Common/file.h"
#include "Common/FileSystem.h"

#include <windows.h>
#include <mmsystem.h>
#include <dsound.h>
#undef min
#undef max

#include <AL/al.h>
#include <AL/alc.h>
#include <AL/efx.h>

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <mutex>
#include <thread>
#include <vector>

#define DR_WAV_IMPLEMENTATION
#define DR_WAV_NO_STDIO
#define DR_WAV_NO_WCHAR
#include "dr_wav.h"
#define DR_MP3_IMPLEMENTATION
#define DR_MP3_NO_STDIO
#include "dr_mp3.h"

extern HWND ApplicationHWnd; ///< the game window, for DirectSound (Bink)

namespace OpenALDevice
{

//-------------------------------------------------------------------------------------------------
// The length rule of Miles (AIL_stream_ms_position), checked against all sound files of the game.
//   WAV: bytes of the data chunk (as declared, but not past the end of the file) * 1000 / nAvgBytesPerSec
//   MP3: size of the whole file * 8000 / bit rate of the first valid Layer III frame header
// Both rounded to the nearest millisecond, a half to the even one.
//-------------------------------------------------------------------------------------------------
static long roundHalfEven(unsigned long long num, unsigned long long den)
{
	unsigned long long q = num / den;
	unsigned long long r = num % den;
	if (2 * r > den || (2 * r == den && (q & 1) != 0)) {
		++q;
	}
	return (long)q;
}

static U32 readLE32(const unsigned char *p) { return p[0] | (p[1] << 8) | (p[2] << 16) | ((U32)p[3] << 24); }
static U32 readLE16(const unsigned char *p) { return p[0] | (p[1] << 8); }

struct WavLayout
{
	U32 formatTag;
	U32 channels;
	U32 rate;
	U32 avgBytesPerSec;
	U32 blockAlign;
	U32 bits;
	U32 dataOffset;
	U32 dataBytes;
};

// Finds the fmt and data chunks of a RIFF WAVE image. The data chunk is cut at the end of the image.
static bool parseWav(const unsigned char *b, U32 size, WavLayout &out)
{
	if (size < 12 || memcmp(b, "RIFF", 4) != 0 || memcmp(b + 8, "WAVE", 4) != 0) {
		return false;
	}
	bool haveFmt = false;
	U32 p = 12;
	while (p + 8 <= size) {
		U32 chunkSize = readLE32(b + p + 4);
		if (memcmp(b + p, "fmt ", 4) == 0 && p + 8 + 16 <= size) {
			const unsigned char *f = b + p + 8;
			out.formatTag = readLE16(f);
			out.channels = readLE16(f + 2);
			out.rate = readLE32(f + 4);
			out.avgBytesPerSec = readLE32(f + 8);
			out.blockAlign = readLE16(f + 12);
			out.bits = readLE16(f + 14);
			haveFmt = true;
		} else if (memcmp(b + p, "data", 4) == 0) {
			out.dataOffset = p + 8;
			U32 left = size - out.dataOffset;
			out.dataBytes = chunkSize <= left ? chunkSize : left;
			return haveFmt;
		}
		unsigned long long next = (unsigned long long)p + 8 + chunkSize + (chunkSize & 1);
		if (next > size) {
			break;
		}
		p = (U32)next;
	}
	return false;
}

// Bit rate in bit/s of the first valid MP3 Layer III frame header at or after start, or 0.
static U32 firstMp3Bitrate(const unsigned char *b, U32 size)
{
	static const U32 bitrateV1[15] = { 0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320 };
	static const U32 bitrateV2[15] = { 0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160 };
	for (U32 p = 0; p + 4 <= size; ++p) {
		U32 h = ((U32)b[p] << 24) | (b[p + 1] << 16) | (b[p + 2] << 8) | b[p + 3];
		if (((h >> 21) & 0x7ff) != 0x7ff) continue;
		U32 version = (h >> 19) & 3;
		U32 layer = (h >> 17) & 3;
		U32 bitrateIndex = (h >> 12) & 15;
		U32 rateIndex = (h >> 10) & 3;
		if (version == 1 || layer != 1 || bitrateIndex == 0 || bitrateIndex == 15 || rateIndex == 3) continue;
		return (version == 3 ? bitrateV1[bitrateIndex] : bitrateV2[bitrateIndex]) * 1000;
	}
	return 0;
}

static U32 id3TagSize(const unsigned char *b, U32 size)
{
	if (size >= 10 && memcmp(b, "ID3", 3) == 0) {
		return 10 + (((b[6] & 0x7f) << 21) | ((b[7] & 0x7f) << 14) | ((b[8] & 0x7f) << 7) | (b[9] & 0x7f));
	}
	return 0;
}

long OAL_file_length_ms(const void *data, U32 size)
{
	const unsigned char *b = (const unsigned char *)data;
	WavLayout wav;
	if (parseWav(b, size, wav)) {
		if (wav.avgBytesPerSec == 0) {
			return -1;
		}
		return roundHalfEven((unsigned long long)wav.dataBytes * 1000, wav.avgBytesPerSec);
	}
	U32 skip = id3TagSize(b, size);
	if (skip >= size) {
		return -1;
	}
	U32 bitrate = firstMp3Bitrate(b + skip, size - skip);
	if (bitrate == 0) {
		return -1;
	}
	return roundHalfEven((unsigned long long)size * 8000, bitrate);
}

//-------------------------------------------------------------------------------------------------
// Objects behind the handles
//-------------------------------------------------------------------------------------------------
enum ObjectKind { KIND_LISTENER, KIND_SAMPLE, KIND_STREAM };

struct OalObject
{
	ObjectKind kind;
	explicit OalObject(ObjectKind k) : kind(k) {}
};

struct OalDriver
{
};

enum PlayState { STATE_IDLE, STATE_PLAYING, STATE_PAUSED, STATE_DONE };

struct OalSample : OalObject
{
	bool is3D;
	ALuint source;
	ALuint buffer;
	ALuint filter;
	S32 userData[8];
	AILSAMPLECB eosCallback;
	F32 volume;
	F32 pan;
	S32 rate;
	S32 fileRate;
	F32 occlusion;
	F32 pos[3];
	PlayState state;
	U32 generation;

	OalSample() : OalObject(KIND_SAMPLE), is3D(false), source(0), buffer(0), filter(0), eosCallback(nullptr),
		volume(1.0f), pan(0.5f), rate(22050), fileRate(22050), occlusion(0.0f), state(STATE_IDLE), generation(0)
	{
		memset(userData, 0, sizeof(userData));
		pos[0] = pos[1] = pos[2] = 0.0f;
	}
};

enum { STREAM_BUFFERS = 4, STREAM_BUFFER_FRAMES = 4096 };

struct OalStream : OalObject
{
	ALuint source;
	ALuint buffers[STREAM_BUFFERS];
	std::deque<ALuint> freeBuffers;
	std::deque<bool> queuedPassEnds;	// for each queued buffer: does a pass of the file end with it
	File *file;
	bool isMp3;
	drwav wav;
	drmp3 mp3;
	U32 channels;
	U32 rate;
	long totalMs;
	S32 loopCount;			// as set; 0 = forever
	S32 remaining;			// passes not yet heard to the end; what AIL_stream_loop_count gives
	S32 decodePassesLeft;	// passes the decoder has still to start after this one; -1 = forever
	bool decoderDone;
	AILSTREAMCB callback;
	F32 volume;
	F32 pan;
	PlayState state;
	U32 generation;
	bool isQuick;

	OalStream() : OalObject(KIND_STREAM), source(0), file(nullptr), isMp3(false), channels(0), rate(0), totalMs(0),
		loopCount(1), remaining(1), decodePassesLeft(0), decoderDone(false), callback(nullptr), volume(1.0f), pan(0.5f),
		state(STATE_IDLE), generation(0), isQuick(false)
	{
		memset(buffers, 0, sizeof(buffers));
		memset(&wav, 0, sizeof(wav));
		memset(&mp3, 0, sizeof(mp3));
	}
};

struct OalQuick
{
	OalStream *stream;
};

struct OalListener : OalObject
{
	OalListener() : OalObject(KIND_LISTENER) {}
};

//-------------------------------------------------------------------------------------------------
// Device state
//-------------------------------------------------------------------------------------------------
static std::recursive_mutex s_lock;
static ALCdevice *s_device = nullptr;
static ALCcontext *s_context = nullptr;
static OalDriver s_driver;
static bool s_driverOpen = false;
static std::vector<OalSample *> s_samples;
static std::vector<OalStream *> s_streams;
static std::thread s_worker;
static std::atomic<bool> s_quitWorker(false);
static char s_providerName[] = "Miles Fast 2D Positional Audio";
static int s_providerToken = 0;
static OalListener s_listener;
static bool s_providerOpen = false;
static IDirectSound *s_directSound = nullptr;

static bool s_haveEfx = false;
static LPALGENFILTERS p_alGenFilters = nullptr;
static LPALDELETEFILTERS p_alDeleteFilters = nullptr;
static LPALFILTERI p_alFilteri = nullptr;
static LPALFILTERF p_alFilterf = nullptr;

typedef std::lock_guard<std::recursive_mutex> Lock;

static void workerMain();

//-------------------------------------------------------------------------------------------------
// Driver, providers, listener
//-------------------------------------------------------------------------------------------------
S32 AIL_startup()
{
	return 1;
}

void AIL_set_redist_directory(const char *)
{
}

S32 AIL_quick_startup(S32 useDigital, S32, U32 outputRate, S32, S32)
{
	Lock lock(s_lock);
	if (!useDigital || s_driverOpen) {
		return s_driverOpen ? 1 : 0;
	}

	s_device = alcOpenDevice(nullptr);
	if (!s_device) {
		return 0;
	}
	ALCint attributes[] = { ALC_FREQUENCY, (ALCint)(outputRate ? outputRate : 44100), 0 };
	s_context = alcCreateContext(s_device, attributes);
	if (!s_context || !alcMakeContextCurrent(s_context)) {
		if (s_context) alcDestroyContext(s_context);
		alcCloseDevice(s_device);
		s_context = nullptr;
		s_device = nullptr;
		return 0;
	}

	// Miles does not lower the volume with distance for the game (it fades sounds itself, see
	// getEffectiveVolume), so there is no distance model, only the direction.
	alDistanceModel(AL_NONE);

	s_haveEfx = alcIsExtensionPresent(s_device, "ALC_EXT_EFX") == ALC_TRUE;
	if (s_haveEfx) {
		p_alGenFilters = (LPALGENFILTERS)alGetProcAddress("alGenFilters");
		p_alDeleteFilters = (LPALDELETEFILTERS)alGetProcAddress("alDeleteFilters");
		p_alFilteri = (LPALFILTERI)alGetProcAddress("alFilteri");
		p_alFilterf = (LPALFILTERF)alGetProcAddress("alFilterf");
		s_haveEfx = p_alGenFilters && p_alDeleteFilters && p_alFilteri && p_alFilterf;
	}

	s_driverOpen = true;
	s_quitWorker = false;
	s_worker = std::thread(workerMain);
	return 1;
}

void AIL_quick_handles(HDIGDRIVER *pdig, HMDIDRIVER *pmdi, HDLSDEVICE *pdls)
{
	if (pdig) *pdig = s_driverOpen ? &s_driver : nullptr;
	if (pmdi) *pmdi = nullptr;
	if (pdls) *pdls = nullptr;
}

static void destroyStream(OalStream *stream);
static void destroySample(OalSample *sample);
static void dropPendingCallbacks(const OalObject *object);

void AIL_shutdown()
{
	if (s_worker.joinable()) {
		s_quitWorker = true;
		s_worker.join();
	}

	Lock lock(s_lock);
	while (!s_streams.empty()) {
		destroyStream(s_streams.back());
	}
	while (!s_samples.empty()) {
		destroySample(s_samples.back());
	}
	if (s_directSound) {
		s_directSound->Release();
		s_directSound = nullptr;
	}
	if (s_context) {
		alcMakeContextCurrent(nullptr);
		alcDestroyContext(s_context);
		s_context = nullptr;
	}
	if (s_device) {
		alcCloseDevice(s_device);
		s_device = nullptr;
	}
	s_driverOpen = false;
	s_providerOpen = false;
}

S32 AIL_enumerate_3D_providers(HPROENUM *next, HPROVIDER *dest, char **name)
{
	if (!s_driverOpen || *next != HPROENUM_FIRST) {
		return 0;
	}
	*next = HPROENUM_FIRST + 1;
	*dest = &s_providerToken;
	*name = s_providerName;
	return 1;
}

S32 AIL_open_3D_provider(HPROVIDER provider)
{
	if (provider != &s_providerToken || !s_driverOpen) {
		return 1;
	}
	s_providerOpen = true;
	return 0;
}

void AIL_close_3D_provider(HPROVIDER)
{
	s_providerOpen = false;
}

H3DPOBJECT AIL_open_3D_listener(HPROVIDER provider)
{
	if (provider != &s_providerToken || !s_providerOpen) {
		return nullptr;
	}
	Lock lock(s_lock);
	alListener3f(AL_POSITION, 0.0f, 0.0f, 0.0f);
	return &s_listener;
}

void AIL_close_3D_listener(H3DPOBJECT)
{
}

void AIL_set_3D_speaker_type(HPROVIDER, S32)
{
	// OpenAL Soft follows the speaker setup of Windows by itself.
}

S32 AIL_enumerate_filters(HPROENUM *, HPROVIDER *, char **)
{
	// No "Mono Delay Filter". The game sets its mix to 0 anyway, so it changes nothing to hear.
	return 0;
}

// Only Bink asks for DirectSound (BinkVideoPlayer, for the mission briefing movies and the other
// videos). It gets a DirectSound object of its own, beside OpenAL; Windows mixes both. This goes
// away with the FFmpeg video player, which plays its sound through OpenAL.
void AIL_get_DirectSound_info(HSAMPLE, AILLPDIRECTSOUND *lplpDS, AILLPDIRECTSOUNDBUFFER *lplpDSB)
{
	if (lplpDSB) *lplpDSB = nullptr;
	if (!lplpDS) return;

	Lock lock(s_lock);
	if (!s_directSound && s_driverOpen) {
		if (SUCCEEDED(DirectSoundCreate(nullptr, &s_directSound, nullptr))) {
			if (FAILED(s_directSound->SetCooperativeLevel(ApplicationHWnd ? ApplicationHWnd : GetDesktopWindow(), DSSCL_PRIORITY))) {
				s_directSound->Release();
				s_directSound = nullptr;
			}
		} else {
			s_directSound = nullptr;
		}
	}
	*lplpDS = s_directSound;
}

void AIL_MSS_version(char *buffer, U32 length)
{
	if (length == 0) return;
	const char *version = "OpenAL Soft";
	Lock lock(s_lock);
	if (s_context) {
		const ALchar *alVersion = alGetString(AL_VERSION);
		if (alVersion) version = alVersion;
	}
	strncpy(buffer, version, length - 1);
	buffer[length - 1] = '\0';
}

S32 AIL_get_timer_highest_delay()
{
	return 0;
}

//-------------------------------------------------------------------------------------------------
// Samples
//-------------------------------------------------------------------------------------------------
static void applyPan(ALuint source, F32 pan)
{
	// pan 0 = left, 0.5 = middle, 1 = right, as in Miles. A mono source is placed on a half circle in
	// front of the listener. A stereo source plays as it is.
	F32 x = std::max(-1.0f, std::min(1.0f, (pan - 0.5f) * 2.0f));
	alSourcei(source, AL_SOURCE_RELATIVE, AL_TRUE);
	alSource3f(source, AL_POSITION, x, 0.0f, -std::sqrt(1.0f - x * x));
}

static void applySampleRate(OalSample *sample)
{
	if (sample->fileRate > 0 && sample->rate > 0) {
		alSourcef(sample->source, AL_PITCH, std::max(0.01f, (F32)sample->rate / (F32)sample->fileRate));
	}
}

static void applyOcclusion(OalSample *sample)
{
	if (!s_haveEfx) {
		return;
	}
	if (sample->occlusion <= 0.0f) {
		alSourcei(sample->source, AL_DIRECT_FILTER, AL_FILTER_NULL);
		return;
	}
	if (sample->filter == 0) {
		p_alGenFilters(1, &sample->filter);
		p_alFilteri(sample->filter, AL_FILTER_TYPE, AL_FILTER_LOWPASS);
	}
	p_alFilterf(sample->filter, AL_LOWPASS_GAIN, 1.0f);
	p_alFilterf(sample->filter, AL_LOWPASS_GAINHF, std::max(0.0f, 1.0f - sample->occlusion));
	alSourcei(sample->source, AL_DIRECT_FILTER, (ALint)sample->filter);
}

static void dropSampleBuffer(OalSample *sample)
{
	alSourceStop(sample->source);
	alSourcei(sample->source, AL_BUFFER, 0);
	if (sample->buffer) {
		alDeleteBuffers(1, &sample->buffer);
		sample->buffer = 0;
	}
}

static OalSample *createSample(bool is3D)
{
	Lock lock(s_lock);
	if (!s_driverOpen) {
		return nullptr;
	}
	OalSample *sample = new OalSample;
	sample->is3D = is3D;
	alGenSources(1, &sample->source);
	if (alGetError() != AL_NO_ERROR) {
		delete sample;
		return nullptr;
	}
	alSourcef(sample->source, AL_ROLLOFF_FACTOR, 0.0f);
	if (is3D) {
		alSourcei(sample->source, AL_SOURCE_RELATIVE, AL_FALSE);
	} else {
		applyPan(sample->source, sample->pan);
	}
	s_samples.push_back(sample);
	return sample;
}

static void destroySample(OalSample *sample)
{
	Lock lock(s_lock);
	dropSampleBuffer(sample);
	alDeleteSources(1, &sample->source);
	if (sample->filter && s_haveEfx) {
		p_alDeleteFilters(1, &sample->filter);
	}
	s_samples.erase(std::remove(s_samples.begin(), s_samples.end(), sample), s_samples.end());
	dropPendingCallbacks(sample);
	delete sample;
}

HSAMPLE AIL_allocate_sample_handle(HDIGDRIVER dig)
{
	return dig ? createSample(false) : nullptr;
}

void AIL_release_sample_handle(HSAMPLE sample)
{
	if (sample) destroySample(sample);
}

H3DSAMPLE AIL_allocate_3D_sample_handle(HPROVIDER provider)
{
	return (provider == &s_providerToken && s_providerOpen) ? createSample(true) : nullptr;
}

void AIL_release_3D_sample_handle(H3DSAMPLE sample)
{
	if (sample) destroySample(sample);
}

void AIL_init_sample(HSAMPLE sample)
{
	if (!sample) return;
	Lock lock(s_lock);
	dropSampleBuffer(sample);
	sample->eosCallback = nullptr;
	sample->volume = 1.0f;
	sample->pan = 0.5f;
	sample->rate = 22050;
	sample->fileRate = 22050;
	sample->occlusion = 0.0f;
	sample->state = STATE_IDLE;
	++sample->generation;
	alSourcef(sample->source, AL_GAIN, 1.0f);
	alSourcef(sample->source, AL_PITCH, 1.0f);
	if (!sample->is3D) {
		applyPan(sample->source, 0.5f);
	}
	applyOcclusion(sample);
}

void AIL_set_sample_user_data(HSAMPLE sample, U32 index, S32 value)
{
	if (sample && index < 8) sample->userData[index] = value;
}

S32 AIL_sample_user_data(HSAMPLE sample, U32 index)
{
	return (sample && index < 8) ? sample->userData[index] : 0;
}

void AIL_set_3D_user_data(H3DSAMPLE sample, U32 index, S32 value)
{
	AIL_set_sample_user_data(sample, index, value);
}

S32 AIL_3D_user_data(H3DSAMPLE sample, U32 index)
{
	return AIL_sample_user_data(sample, index);
}

void AIL_register_EOS_callback(HSAMPLE sample, AILSAMPLECB cb)
{
	if (!sample) return;
	Lock lock(s_lock);
	sample->eosCallback = cb;
}

void AIL_register_3D_EOS_callback(H3DSAMPLE sample, AIL3DSAMPLECB cb)
{
	AIL_register_EOS_callback(sample, cb);
}

void AIL_set_sample_volume_pan(HSAMPLE sample, F32 volume, F32 pan)
{
	if (!sample) return;
	Lock lock(s_lock);
	sample->volume = volume;
	sample->pan = pan;
	alSourcef(sample->source, AL_GAIN, std::max(0.0f, volume));
	if (!sample->is3D) {
		applyPan(sample->source, pan);
	}
}

void AIL_sample_volume_pan(HSAMPLE sample, F32 *volume, F32 *pan)
{
	Lock lock(s_lock);
	if (volume) *volume = sample ? sample->volume : 0.0f;
	if (pan) *pan = sample ? sample->pan : 0.5f;
}

void AIL_set_3D_sample_volume(H3DSAMPLE sample, F32 volume)
{
	if (!sample) return;
	Lock lock(s_lock);
	sample->volume = volume;
	alSourcef(sample->source, AL_GAIN, std::max(0.0f, volume));
}

S32 AIL_sample_playback_rate(HSAMPLE sample)
{
	Lock lock(s_lock);
	return sample ? sample->rate : 0;
}

void AIL_set_sample_playback_rate(HSAMPLE sample, S32 rate)
{
	if (!sample) return;
	Lock lock(s_lock);
	sample->rate = rate;
	applySampleRate(sample);
}

S32 AIL_3D_sample_playback_rate(H3DSAMPLE sample)
{
	return AIL_sample_playback_rate(sample);
}

void AIL_set_3D_sample_playback_rate(H3DSAMPLE sample, S32 rate)
{
	AIL_set_sample_playback_rate(sample, rate);
}

HPROVIDER AIL_set_sample_processor(HSAMPLE, SAMPLESTAGE, HPROVIDER)
{
	return nullptr;
}

void AIL_set_filter_sample_preference(HSAMPLE, const char *, const void *)
{
}

void AIL_set_3D_sample_occlusion(H3DSAMPLE sample, F32 occlusion)
{
	if (!sample) return;
	Lock lock(s_lock);
	sample->occlusion = occlusion;
	applyOcclusion(sample);
}

// Loads a PCM WAV image into the sample. Like Miles, the playback rate becomes the rate of the file.
static S32 setSampleFile(OalSample *sample, const void *fileImage)
{
	Lock lock(s_lock);
	dropSampleBuffer(sample);
	sample->state = STATE_IDLE;
	++sample->generation;

	AILSOUNDINFO info;
	if (!fileImage || !AIL_WAV_info(fileImage, &info) || info.format != OAL_WAVE_FORMAT_PCM) {
		return 0;
	}
	ALenum format;
	if (info.channels == 1) {
		format = info.bits == 8 ? AL_FORMAT_MONO8 : AL_FORMAT_MONO16;
	} else if (info.channels == 2) {
		format = info.bits == 8 ? AL_FORMAT_STEREO8 : AL_FORMAT_STEREO16;
	} else {
		return 0;
	}
	if (info.bits != 8 && info.bits != 16) {
		return 0;
	}
	U32 frameBytes = info.channels * info.bits / 8;
	U32 bytes = info.data_len - info.data_len % frameBytes;

	alGenBuffers(1, &sample->buffer);
	alBufferData(sample->buffer, format, info.data_ptr, (ALsizei)bytes, (ALsizei)info.rate);
	if (alGetError() != AL_NO_ERROR) {
		if (sample->buffer) alDeleteBuffers(1, &sample->buffer);
		sample->buffer = 0;
		return 0;
	}
	alSourcei(sample->source, AL_BUFFER, (ALint)sample->buffer);
	sample->fileRate = (S32)info.rate;
	sample->rate = (S32)info.rate;
	applySampleRate(sample);
	return 1;
}

S32 AIL_set_sample_file(HSAMPLE sample, const void *fileImage, S32)
{
	return sample ? setSampleFile(sample, fileImage) : 0;
}

S32 AIL_set_3D_sample_file(H3DSAMPLE sample, const void *fileImage)
{
	return sample ? setSampleFile(sample, fileImage) : 0;
}

void AIL_set_3D_sample_distances(H3DSAMPLE, F32, F32)
{
	// The game passes minimum and maximum the wrong way round, so Miles never lowered the volume with
	// distance. With AL_NONE as the distance model there is nothing to set either.
}

// Miles has a left-handed system, OpenAL a right-handed one: z changes sign.
void AIL_set_3D_position(H3DPOBJECT obj, F32 x, F32 y, F32 z)
{
	if (!obj) return;
	Lock lock(s_lock);
	OalObject *object = (OalObject *)obj;
	if (object->kind == KIND_LISTENER) {
		alListener3f(AL_POSITION, x, y, -z);
	} else if (object->kind == KIND_SAMPLE) {
		OalSample *sample = (OalSample *)object;
		sample->pos[0] = x;
		sample->pos[1] = y;
		sample->pos[2] = z;
		if (sample->is3D) {
			alSource3f(sample->source, AL_POSITION, x, y, -z);
		}
	}
}

void AIL_set_3D_orientation(H3DPOBJECT obj, F32 xFace, F32 yFace, F32 zFace, F32 xUp, F32 yUp, F32 zUp)
{
	if (!obj) return;
	Lock lock(s_lock);
	if (((OalObject *)obj)->kind == KIND_LISTENER) {
		ALfloat orientation[6] = { xFace, yFace, -zFace, xUp, yUp, -zUp };
		alListenerfv(AL_ORIENTATION, orientation);
	}
}

static void startSample(OalSample *sample)
{
	Lock lock(s_lock);
	alSourceStop(sample->source);
	if (!sample->buffer) {
		sample->state = STATE_IDLE;
		return;
	}
	alSourceRewind(sample->source);
	alSourcePlay(sample->source);
	sample->state = STATE_PLAYING;
	++sample->generation;
}

// Miles stops a sample by pausing it; AIL_resume_sample goes on from there. No end of sample callback.
static void stopSample(OalSample *sample)
{
	Lock lock(s_lock);
	if (sample->state == STATE_PLAYING) {
		alSourcePause(sample->source);
		sample->state = STATE_PAUSED;
	}
}

static void resumeSample(OalSample *sample)
{
	Lock lock(s_lock);
	if (sample->state == STATE_PAUSED) {
		alSourcePlay(sample->source);
		sample->state = STATE_PLAYING;
	}
}

void AIL_start_sample(HSAMPLE sample) { if (sample) startSample(sample); }
void AIL_stop_sample(HSAMPLE sample) { if (sample) stopSample(sample); }
void AIL_resume_sample(HSAMPLE sample) { if (sample) resumeSample(sample); }
void AIL_start_3D_sample(H3DSAMPLE sample) { if (sample) startSample(sample); }
void AIL_stop_3D_sample(H3DSAMPLE sample) { if (sample) stopSample(sample); }
void AIL_resume_3D_sample(H3DSAMPLE sample) { if (sample) resumeSample(sample); }

//-------------------------------------------------------------------------------------------------
// Streams, read through TheFileSystem like the Miles file callbacks of the game did
//-------------------------------------------------------------------------------------------------
static size_t fileRead(void *user, void *out, size_t bytes)
{
	Int got = ((File *)user)->read(out, (Int)bytes);
	return got > 0 ? (size_t)got : 0;
}

static bool fileSeek(File *file, int offset, int origin)
{
	Int target;
	if (origin == 0) target = offset;
	else if (origin == 1) target = file->position() + offset;
	else target = file->size() + offset;
	if (target < 0) return false;
	return file->seek(target, File::START) == target;
}

static drwav_bool32 wavSeek(void *user, int offset, drwav_seek_origin origin)
{
	return fileSeek((File *)user, offset, origin == DRWAV_SEEK_SET ? 0 : origin == DRWAV_SEEK_CUR ? 1 : 2);
}

static drwav_bool32 wavTell(void *user, drwav_int64 *cursor)
{
	*cursor = ((File *)user)->position();
	return DRWAV_TRUE;
}

static drmp3_bool32 mp3Seek(void *user, int offset, drmp3_seek_origin origin)
{
	return fileSeek((File *)user, offset, origin == DRMP3_SEEK_SET ? 0 : origin == DRMP3_SEEK_CUR ? 1 : 2);
}

static drmp3_bool32 mp3Tell(void *user, drmp3_int64 *cursor)
{
	*cursor = ((File *)user)->position();
	return DRMP3_TRUE;
}

// The total length by the Miles rule, from the start of the file. Leaves the file at position 0.
static long streamLengthMS(File *file)
{
	Int size = file->size();
	if (size <= 0) {
		return 0;
	}
	std::vector<unsigned char> head(std::min<Int>(size, 64 * 1024));
	file->seek(0, File::START);
	Int got = file->read(head.data(), (Int)head.size());
	long ms = -1;
	if (got >= 12 && memcmp(head.data(), "RIFF", 4) == 0) {
		// Only the header is read, so tell parseWav the real size; the data chunk is cut there.
		WavLayout wav;
		std::vector<unsigned char> image(head.begin(), head.begin() + got);
		bool ok = false;
		{
			// parseWav needs the chunk headers up to the data chunk, which are in the first 64 KB.
			U32 p = 12;
			bool haveFmt = false;
			while (p + 8 <= (U32)got) {
				U32 chunkSize = readLE32(&image[p + 4]);
				if (memcmp(&image[p], "fmt ", 4) == 0 && p + 8 + 16 <= (U32)got) {
					wav.avgBytesPerSec = readLE32(&image[p + 8 + 8]);
					haveFmt = true;
				} else if (memcmp(&image[p], "data", 4) == 0) {
					U32 left = (U32)size - (p + 8);
					wav.dataBytes = chunkSize <= left ? chunkSize : left;
					ok = haveFmt;
					break;
				}
				unsigned long long next = (unsigned long long)p + 8 + chunkSize + (chunkSize & 1);
				if (next > (U32)got) break;
				p = (U32)next;
			}
		}
		if (ok && wav.avgBytesPerSec) {
			ms = roundHalfEven((unsigned long long)wav.dataBytes * 1000, wav.avgBytesPerSec);
		}
	} else if (got > 0) {
		U32 skip = id3TagSize(head.data(), (U32)got);
		std::vector<unsigned char> frames;
		if (skip < (U32)got) {
			frames.assign(head.begin() + skip, head.begin() + got);
		} else if (skip < (U32)size) {
			frames.resize(std::min<U32>((U32)size - skip, 64 * 1024));
			file->seek((Int)skip, File::START);
			Int n = file->read(frames.data(), (Int)frames.size());
			frames.resize(n > 0 ? n : 0);
		}
		U32 bitrate = frames.empty() ? 0 : firstMp3Bitrate(frames.data(), (U32)frames.size());
		if (bitrate) {
			ms = roundHalfEven((unsigned long long)size * 8000, bitrate);
		}
	}
	file->seek(0, File::START);
	return ms < 0 ? 0 : ms;
}

static void closeDecoder(OalStream *stream)
{
	if (stream->isMp3) {
		drmp3_uninit(&stream->mp3);
	} else {
		drwav_uninit(&stream->wav);
	}
}

static void destroyStream(OalStream *stream)
{
	Lock lock(s_lock);
	alSourceStop(stream->source);
	alSourcei(stream->source, AL_BUFFER, 0);
	alDeleteSources(1, &stream->source);
	alDeleteBuffers(STREAM_BUFFERS, stream->buffers);
	closeDecoder(stream);
	if (stream->file) {
		stream->file->close();
	}
	s_streams.erase(std::remove(s_streams.begin(), s_streams.end(), stream), s_streams.end());
	dropPendingCallbacks(stream);
	delete stream;
}

static OalStream *openStream(const char *filename)
{
	Lock lock(s_lock);
	if (!s_driverOpen || !filename || !TheFileSystem) {
		return nullptr;
	}
	File *file = TheFileSystem->openFile(filename, File::READ | File::STREAMING);
	if (!file) {
		return nullptr;
	}

	OalStream *stream = new OalStream;
	stream->file = file;
	stream->totalMs = streamLengthMS(file);

	unsigned char magic[4] = { 0, 0, 0, 0 };
	file->read(magic, 4);
	file->seek(0, File::START);
	stream->isMp3 = memcmp(magic, "RIFF", 4) != 0;

	bool ok;
	if (stream->isMp3) {
		ok = drmp3_init(&stream->mp3, fileRead, mp3Seek, mp3Tell, nullptr, file, nullptr) == DRMP3_TRUE;
		if (ok) {
			stream->channels = stream->mp3.channels;
			stream->rate = stream->mp3.sampleRate;
		}
	} else {
		ok = drwav_init(&stream->wav, fileRead, wavSeek, wavTell, file, nullptr) == DRWAV_TRUE;
		if (ok) {
			stream->channels = stream->wav.channels;
			stream->rate = stream->wav.sampleRate;
		}
	}
	if (!ok || (stream->channels != 1 && stream->channels != 2) || stream->rate == 0) {
		// Miles opens such a file too and tells its length. The game only asks for the length then.
		if (ok) closeDecoder(stream);
		stream->isMp3 = false;
		memset(&stream->wav, 0, sizeof(stream->wav));
		stream->channels = 0;
	}

	alGenSources(1, &stream->source);
	alGenBuffers(STREAM_BUFFERS, stream->buffers);
	for (int i = 0; i < STREAM_BUFFERS; ++i) {
		stream->freeBuffers.push_back(stream->buffers[i]);
	}
	alSourcef(stream->source, AL_ROLLOFF_FACTOR, 0.0f);
	applyPan(stream->source, 0.5f);
	s_streams.push_back(stream);
	return stream;
}

HSTREAM AIL_open_stream(HDIGDRIVER dig, const char *filename, S32)
{
	if (!dig) {
		return nullptr;
	}
	return openStream(filename);
}

void AIL_close_stream(HSTREAM stream)
{
	if (stream) destroyStream(stream);
}

void AIL_stream_ms_position(HSTREAM stream, long *totalMilliseconds, long *currentMilliseconds)
{
	Lock lock(s_lock);
	if (totalMilliseconds) *totalMilliseconds = stream ? stream->totalMs : 0;
	if (currentMilliseconds) {
		long current = 0;
		if (stream && stream->source && stream->rate) {
			ALint offset = 0;
			alGetSourcei(stream->source, AL_SAMPLE_OFFSET, &offset);
			current = (long)((long long)offset * 1000 / stream->rate);
		}
		*currentMilliseconds = current;
	}
}

static bool rewindDecoder(OalStream *stream)
{
	if (stream->channels == 0) return false;
	return stream->isMp3 ? drmp3_seek_to_pcm_frame(&stream->mp3, 0) == DRMP3_TRUE
		: drwav_seek_to_pcm_frame(&stream->wav, 0) == DRWAV_TRUE;
}

static U32 decodeFrames(OalStream *stream, drwav_int16 *out, U32 frames)
{
	if (stream->channels == 0) return 0;
	return (U32)(stream->isMp3 ? drmp3_read_pcm_frames_s16(&stream->mp3, frames, out)
		: drwav_read_pcm_frames_s16(&stream->wav, frames, out));
}

// Decodes into the free buffers and queues them. A buffer ends where a pass of the file ends.
static void fillStream(OalStream *stream)
{
	static drwav_int16 pcm[STREAM_BUFFER_FRAMES * 2];
	while (!stream->decoderDone && !stream->freeBuffers.empty()) {
		U32 frames = decodeFrames(stream, pcm, STREAM_BUFFER_FRAMES);
		bool passEnd = frames < STREAM_BUFFER_FRAMES;
		if (frames > 0) {
			ALuint buffer = stream->freeBuffers.front();
			stream->freeBuffers.pop_front();
			alBufferData(buffer, stream->channels == 2 ? AL_FORMAT_STEREO16 : AL_FORMAT_MONO16, pcm,
				(ALsizei)(frames * stream->channels * sizeof(drwav_int16)), (ALsizei)stream->rate);
			alSourceQueueBuffers(stream->source, 1, &buffer);
			stream->queuedPassEnds.push_back(passEnd);
		} else if (!stream->queuedPassEnds.empty()) {
			stream->queuedPassEnds.back() = true;
		} else {
			// Nothing at all to play in this pass.
			stream->queuedPassEnds.push_back(true);
			ALuint buffer = stream->freeBuffers.front();
			stream->freeBuffers.pop_front();
			drwav_int16 silence[2] = { 0, 0 };
			alBufferData(buffer, AL_FORMAT_MONO16, silence, sizeof(drwav_int16), 44100);
			alSourceQueueBuffers(stream->source, 1, &buffer);
		}
		if (passEnd) {
			if (stream->decodePassesLeft != 0 && rewindDecoder(stream)) {
				if (stream->decodePassesLeft > 0) --stream->decodePassesLeft;
			} else {
				stream->decoderDone = true;
			}
		}
	}
}

static void startStream(OalStream *stream)
{
	Lock lock(s_lock);
	alSourceStop(stream->source);
	alSourcei(stream->source, AL_BUFFER, 0);
	stream->freeBuffers.clear();
	for (int i = 0; i < STREAM_BUFFERS; ++i) {
		stream->freeBuffers.push_back(stream->buffers[i]);
	}
	stream->queuedPassEnds.clear();
	rewindDecoder(stream);
	if (stream->remaining <= 0 && stream->loopCount != 0) {
		stream->remaining = stream->loopCount;
	}
	stream->decodePassesLeft = stream->loopCount == 0 ? -1 : stream->remaining - 1;
	stream->decoderDone = false;
	fillStream(stream);
	alSourcePlay(stream->source);
	stream->state = STATE_PLAYING;
	++stream->generation;
}

void AIL_start_stream(HSTREAM stream)
{
	if (stream) startStream(stream);
}

void AIL_pause_stream(HSTREAM stream, S32 onoff)
{
	if (!stream) return;
	Lock lock(s_lock);
	if (onoff && stream->state == STATE_PLAYING) {
		alSourcePause(stream->source);
		stream->state = STATE_PAUSED;
	} else if (!onoff && stream->state == STATE_PAUSED) {
		alSourcePlay(stream->source);
		stream->state = STATE_PLAYING;
	}
}

void AIL_set_stream_volume_pan(HSTREAM stream, F32 volume, F32 pan)
{
	if (!stream) return;
	Lock lock(s_lock);
	stream->volume = volume;
	stream->pan = pan;
	alSourcef(stream->source, AL_GAIN, std::max(0.0f, volume));
	applyPan(stream->source, pan);
}

void AIL_stream_volume_pan(HSTREAM stream, F32 *volume, F32 *pan)
{
	Lock lock(s_lock);
	if (volume) *volume = stream ? stream->volume : 0.0f;
	if (pan) *pan = stream ? stream->pan : 0.5f;
}

void AIL_set_stream_loop_count(HSTREAM stream, S32 count)
{
	if (!stream) return;
	Lock lock(s_lock);
	stream->loopCount = count;
	stream->remaining = count;
	if (stream->state == STATE_PLAYING || stream->state == STATE_PAUSED) {
		// Passes already decoded stay queued; the decoder continues with the new count.
		stream->decodePassesLeft = count == 0 ? -1 : std::max(0, count - 1);
	}
}

S32 AIL_stream_loop_count(HSTREAM stream)
{
	Lock lock(s_lock);
	return stream ? stream->remaining : 0;
}

void AIL_register_stream_callback(HSTREAM stream, AILSTREAMCB cb)
{
	if (!stream) return;
	Lock lock(s_lock);
	stream->callback = cb;
}

//-------------------------------------------------------------------------------------------------
// Forced 2-D playback
//-------------------------------------------------------------------------------------------------
HAUDIO AIL_quick_load_and_play(const char *filename, U32 loopCount, S32)
{
	Lock lock(s_lock);
	OalStream *stream = openStream(filename);
	if (!stream) {
		return nullptr;
	}
	stream->isQuick = true;
	stream->loopCount = (S32)loopCount;
	stream->remaining = (S32)loopCount;
	startStream(stream);
	OalQuick *quick = new OalQuick;
	quick->stream = stream;
	return quick;
}

void AIL_quick_set_volume(HAUDIO audio, F32 volume, F32 extravol)
{
	if (audio) AIL_set_stream_volume_pan(audio->stream, volume, extravol);
}

void AIL_quick_unload(HAUDIO audio)
{
	if (!audio) return;
	AIL_close_stream(audio->stream);
	delete audio;
}

//-------------------------------------------------------------------------------------------------
// Worker: refills streams and notices ends. It does not call the end callbacks itself: the game
// changes the audio events of playing sounds on its own thread (a drawable's ambient sound, for
// example), so a callback on the worker raced with it and could find an event half changed.
// The ends wait in s_pendingCallbacks until the game's audio update calls OAL_dispatch_callbacks.
//-------------------------------------------------------------------------------------------------
struct PendingCallback
{
	OalObject *object;
	U32 generation;
};

static std::vector<PendingCallback> s_pendingCallbacks; // guarded by s_lock

static void dropPendingCallbacks(const OalObject *object)
{
	s_pendingCallbacks.erase(std::remove_if(s_pendingCallbacks.begin(), s_pendingCallbacks.end(),
		[object](const PendingCallback &pending) { return pending.object == object; }), s_pendingCallbacks.end());
}

static void serviceStream(OalStream *stream, std::vector<PendingCallback> &done)
{
	if (stream->state != STATE_PLAYING) {
		return;
	}
	ALint processed = 0;
	alGetSourcei(stream->source, AL_BUFFERS_PROCESSED, &processed);
	while (processed-- > 0 && !stream->queuedPassEnds.empty()) {
		ALuint buffer;
		alSourceUnqueueBuffers(stream->source, 1, &buffer);
		stream->freeBuffers.push_back(buffer);
		bool passEnd = stream->queuedPassEnds.front();
		stream->queuedPassEnds.pop_front();
		if (passEnd && stream->remaining > 0) {
			--stream->remaining;
		}
	}
	fillStream(stream);

	ALint sourceState = AL_STOPPED;
	alGetSourcei(stream->source, AL_SOURCE_STATE, &sourceState);
	if (sourceState != AL_PLAYING) {
		if (stream->queuedPassEnds.empty()) {
			stream->state = STATE_DONE;
			if (stream->callback && !stream->isQuick) {
				done.push_back({ stream, stream->generation });
			}
		} else {
			// Ran dry before the worker came round: go on.
			alSourcePlay(stream->source);
		}
	}
}

static void workerMain()
{
	while (!s_quitWorker) {
		std::this_thread::sleep_for(std::chrono::milliseconds(5));
		Lock lock(s_lock);
		for (OalSample *sample : s_samples) {
			if (sample->state != STATE_PLAYING) continue;
			ALint sourceState = AL_STOPPED;
			alGetSourcei(sample->source, AL_SOURCE_STATE, &sourceState);
			if (sourceState == AL_STOPPED) {
				sample->state = STATE_DONE;
				if (sample->eosCallback) {
					s_pendingCallbacks.push_back({ sample, sample->generation });
				}
			}
		}
		for (OalStream *stream : s_streams) {
			serviceStream(stream, s_pendingCallbacks);
		}
	}
}

void OAL_dispatch_callbacks()
{
	std::vector<PendingCallback> pendings;
	{
		Lock lock(s_lock);
		pendings.swap(s_pendingCallbacks);
	}

	for (const PendingCallback &pending : pendings) {
		AILSAMPLECB sampleCallback = nullptr;
		AILSTREAMCB streamCallback = nullptr;
		{
			// An earlier callback of this round may have restarted or released the object.
			Lock lock(s_lock);
			if (pending.object->kind == KIND_SAMPLE) {
				OalSample *sample = (OalSample *)pending.object;
				if (std::find(s_samples.begin(), s_samples.end(), sample) != s_samples.end()
					&& sample->generation == pending.generation && sample->state == STATE_DONE) {
					sampleCallback = sample->eosCallback;
				}
			} else {
				OalStream *stream = (OalStream *)pending.object;
				if (std::find(s_streams.begin(), s_streams.end(), stream) != s_streams.end()
					&& stream->generation == pending.generation && stream->state == STATE_DONE) {
					streamCallback = stream->callback;
				}
			}
		}
		if (sampleCallback) sampleCallback((HSAMPLE)pending.object);
		if (streamCallback) streamCallback((HSTREAM)pending.object);
	}
}

//-------------------------------------------------------------------------------------------------
// WAV images in memory
//-------------------------------------------------------------------------------------------------
S32 AIL_WAV_info(const void *data, AILSOUNDINFO *info)
{
	memset(info, 0, sizeof(*info));
	if (!data) {
		return 0;
	}
	// The image is a whole file read into memory; its size is not passed, as with Miles. The RIFF
	// header gives it.
	const unsigned char *b = (const unsigned char *)data;
	if (memcmp(b, "RIFF", 4) != 0) {
		return 0;
	}
	U32 size = readLE32(b + 4) + 8;
	WavLayout wav;
	if (!parseWav(b, size, wav)) {
		return 0;
	}
	info->format = (S32)wav.formatTag;
	info->data_ptr = b + wav.dataOffset;
	info->data_len = wav.dataBytes;
	info->rate = wav.rate;
	info->bits = (S32)wav.bits;
	info->channels = (S32)wav.channels;
	info->block_size = wav.blockAlign;
	info->initial_ptr = data;
	if (wav.formatTag == OAL_WAVE_FORMAT_PCM && wav.blockAlign) {
		info->samples = wav.dataBytes / wav.blockAlign;
	} else if (wav.formatTag == OAL_WAVE_FORMAT_IMA_ADPCM && wav.channels) {
		U32 samplesPerBlock = wav.blockAlign >= 4 * wav.channels ? (wav.blockAlign - 4 * wav.channels) * 8 / (4 * wav.channels) + 1 : 0;
		info->samples = wav.blockAlign ? (wav.dataBytes / wav.blockAlign) * samplesPerBlock : 0;
	}
	return 1;
}

S32 OAL_WAV_info_of_file(void *data, U32 size, AILSOUNDINFO *info)
{
	unsigned char *b = (unsigned char *)data;
	WavLayout wav;
	if (!data || !parseWav(b, size, wav)) {
		memset(info, 0, sizeof(*info));
		return 0;
	}
	U32 riffSize = size - 8;
	b[4] = riffSize & 0xff; b[5] = (riffSize >> 8) & 0xff; b[6] = (riffSize >> 16) & 0xff; b[7] = riffSize >> 24;
	U32 n = wav.dataBytes;
	unsigned char *dataSize = b + wav.dataOffset - 4;
	dataSize[0] = n & 0xff; dataSize[1] = (n >> 8) & 0xff; dataSize[2] = (n >> 16) & 0xff; dataSize[3] = n >> 24;
	return AIL_WAV_info(data, info);
}

// Decodes an IMA ADPCM WAV image into a new 16 bit PCM WAV image, freed with AIL_mem_free_lock.
S32 AIL_decompress_ADPCM(const AILSOUNDINFO *info, void **outdata, U32 *outsize)
{
	*outdata = nullptr;
	*outsize = 0;
	if (!info || !info->initial_ptr || !info->data_ptr) {
		return 0;
	}
	const unsigned char *image = (const unsigned char *)info->initial_ptr;
	size_t imageSize = (const unsigned char *)info->data_ptr - image + info->data_len;

	drwav wav;
	if (!drwav_init_memory(&wav, image, imageSize, nullptr)) {
		return 0;
	}
	drwav_uint64 frames = wav.totalPCMFrameCount;
	U32 channels = wav.channels;
	U32 rate = wav.sampleRate;
	U32 dataBytes = (U32)(frames * channels * 2);
	unsigned char *out = (unsigned char *)malloc(44 + dataBytes);
	if (!out) {
		drwav_uninit(&wav);
		return 0;
	}
	drwav_uint64 got = drwav_read_pcm_frames_s16(&wav, frames, (drwav_int16 *)(out + 44));
	drwav_uninit(&wav);
	dataBytes = (U32)(got * channels * 2);

	auto put32 = [&](int at, U32 v) { out[at] = v & 0xff; out[at + 1] = (v >> 8) & 0xff; out[at + 2] = (v >> 16) & 0xff; out[at + 3] = v >> 24; };
	auto put16 = [&](int at, U32 v) { out[at] = v & 0xff; out[at + 1] = (v >> 8) & 0xff; };
	memcpy(out, "RIFF", 4);
	put32(4, 36 + dataBytes);
	memcpy(out + 8, "WAVEfmt ", 8);
	put32(16, 16);
	put16(20, OAL_WAVE_FORMAT_PCM);
	put16(22, channels);
	put32(24, rate);
	put32(28, rate * channels * 2);
	put16(32, channels * 2);
	put16(34, 16);
	memcpy(out + 36, "data", 4);
	put32(40, dataBytes);

	*outdata = out;
	*outsize = 44 + dataBytes;
	return 1;
}

void AIL_mem_free_lock(void *ptr)
{
	free(ptr);
}

} // namespace OpenALDevice
