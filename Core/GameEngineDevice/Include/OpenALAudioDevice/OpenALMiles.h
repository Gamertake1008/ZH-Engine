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

// FILE: OpenALMiles.h
// The part of the Miles Sound System that MilesAudioManager uses, rebuilt on OpenAL Soft.
//
// OpenALAudioManager is MilesAudioManager with this layer below it instead of mss32.dll, so the game
// side (priorities, limits, loops, volumes, the file cache) stays the same. Each function here does
// what the Miles function of the same name does for the way the game calls it, including these Miles
// behaviours the game depends on:
//   - AIL_set_sample_file sets the playback rate to the rate of the file. A rate set before it (the
//     2-D pitch shift in initFilters) is lost, as with Miles.
//   - AIL_stream_ms_position gives the total length the way Miles computes it, which scripts turn into
//     logic frames (ScriptEngine::isSpeechComplete). See computeFileLengthMS.
//   - AIL_stream_loop_count counts down once per finished pass of a looping stream
//     (MilesAudioManager::hasMusicTrackCompleted).
//   - End of sample and end of stream callbacks come from a worker thread, like the Miles timer thread.
// Everything lives in namespace OpenALDevice, so it does not clash with the real Miles declarations.

#pragma once

#include "Lib/BaseType.h"

namespace OpenALDevice
{

typedef Int S32;
typedef UnsignedInt U32;
typedef Real F32;

struct OalObject;
struct OalSample;
struct OalStream;
struct OalDriver;
struct OalQuick;

typedef OalSample *HSAMPLE;
typedef OalSample *H3DSAMPLE;
typedef OalStream *HSTREAM;
typedef OalDriver *HDIGDRIVER;
typedef OalQuick *HAUDIO;
typedef void *HPROVIDER;
typedef void *H3DPOBJECT;
typedef U32 HPROENUM;
typedef void *HMDIDRIVER;
typedef void *HDLSDEVICE;
typedef void *AILLPDIRECTSOUND;
typedef void *AILLPDIRECTSOUNDBUFFER;

enum { HPROENUM_FIRST = 0 };
enum SAMPLESTAGE { DP_FILTER = 1 };

enum
{
	OAL_WAVE_FORMAT_PCM = 1,
	OAL_WAVE_FORMAT_IMA_ADPCM = 0x11,
};

enum
{
	AIL_3D_2_SPEAKER = 0,
	AIL_3D_HEADPHONE = 1,
	AIL_3D_SURROUND = 2,
	AIL_3D_4_SPEAKER = 3,
	AIL_3D_51_SPEAKER = 4,
	AIL_3D_71_SPEAKER = 5,
};

struct AILSOUNDINFO
{
	S32 format;
	const void *data_ptr;
	U32 data_len;
	U32 rate;
	S32 bits;
	S32 channels;
	U32 samples;
	U32 block_size;
	const void *initial_ptr;
};

#ifndef AILCALLBACK
#define AILCALLBACK __stdcall
#endif
typedef void (AILCALLBACK *AILSAMPLECB)(HSAMPLE);
typedef void (AILCALLBACK *AIL3DSAMPLECB)(H3DSAMPLE);
typedef void (AILCALLBACK *AILSTREAMCB)(HSTREAM);

// Driver, providers, listener
S32 AIL_startup();
void AIL_shutdown();
void AIL_set_redist_directory(const char *dir);
S32 AIL_quick_startup(S32 useDigital, S32 useMidi, U32 outputRate, S32 outputBits, S32 outputChannels);
void AIL_quick_handles(HDIGDRIVER *pdig, HMDIDRIVER *pmdi, HDLSDEVICE *pdls);
S32 AIL_enumerate_3D_providers(HPROENUM *next, HPROVIDER *dest, char **name);
S32 AIL_open_3D_provider(HPROVIDER provider); // 0 = success, like M3D_NOERR
void AIL_close_3D_provider(HPROVIDER provider);
H3DPOBJECT AIL_open_3D_listener(HPROVIDER provider);
void AIL_close_3D_listener(H3DPOBJECT listener);
void AIL_set_3D_speaker_type(HPROVIDER provider, S32 speakerType);
S32 AIL_enumerate_filters(HPROENUM *next, HPROVIDER *dest, char **name);
void AIL_get_DirectSound_info(HSAMPLE sample, AILLPDIRECTSOUND *lplpDS, AILLPDIRECTSOUNDBUFFER *lplpDSB);
void AIL_MSS_version(char *buffer, U32 length);
S32 AIL_get_timer_highest_delay();

// 2-D samples
HSAMPLE AIL_allocate_sample_handle(HDIGDRIVER dig);
void AIL_release_sample_handle(HSAMPLE sample);
void AIL_init_sample(HSAMPLE sample);
void AIL_set_sample_user_data(HSAMPLE sample, U32 index, S32 value);
S32 AIL_sample_user_data(HSAMPLE sample, U32 index);
void AIL_register_EOS_callback(HSAMPLE sample, AILSAMPLECB cb);
void AIL_set_sample_volume_pan(HSAMPLE sample, F32 volume, F32 pan);
void AIL_sample_volume_pan(HSAMPLE sample, F32 *volume, F32 *pan);
S32 AIL_sample_playback_rate(HSAMPLE sample);
void AIL_set_sample_playback_rate(HSAMPLE sample, S32 rate);
HPROVIDER AIL_set_sample_processor(HSAMPLE sample, SAMPLESTAGE stage, HPROVIDER provider);
void AIL_set_filter_sample_preference(HSAMPLE sample, const char *name, const void *value);
S32 AIL_set_sample_file(HSAMPLE sample, const void *fileImage, S32 block);
void AIL_start_sample(HSAMPLE sample);
void AIL_stop_sample(HSAMPLE sample);
void AIL_resume_sample(HSAMPLE sample);

// 3-D samples
H3DSAMPLE AIL_allocate_3D_sample_handle(HPROVIDER provider);
void AIL_release_3D_sample_handle(H3DSAMPLE sample);
void AIL_set_3D_user_data(H3DSAMPLE sample, U32 index, S32 value);
S32 AIL_3D_user_data(H3DSAMPLE sample, U32 index);
S32 AIL_set_3D_sample_file(H3DSAMPLE sample, const void *fileImage);
void AIL_register_3D_EOS_callback(H3DSAMPLE sample, AIL3DSAMPLECB cb);
void AIL_set_3D_sample_distances(H3DSAMPLE sample, F32 maxDist, F32 minDist);
void AIL_set_3D_position(H3DPOBJECT obj, F32 x, F32 y, F32 z);
void AIL_set_3D_orientation(H3DPOBJECT obj, F32 xFace, F32 yFace, F32 zFace, F32 xUp, F32 yUp, F32 zUp);
void AIL_set_3D_sample_volume(H3DSAMPLE sample, F32 volume);
S32 AIL_3D_sample_playback_rate(H3DSAMPLE sample);
void AIL_set_3D_sample_playback_rate(H3DSAMPLE sample, S32 rate);
void AIL_set_3D_sample_occlusion(H3DSAMPLE sample, F32 occlusion);
void AIL_start_3D_sample(H3DSAMPLE sample);
void AIL_stop_3D_sample(H3DSAMPLE sample);
void AIL_resume_3D_sample(H3DSAMPLE sample);

// Streams (music and speech)
HSTREAM AIL_open_stream(HDIGDRIVER dig, const char *filename, S32 streamMem);
void AIL_close_stream(HSTREAM stream);
void AIL_start_stream(HSTREAM stream);
void AIL_pause_stream(HSTREAM stream, S32 onoff);
void AIL_set_stream_volume_pan(HSTREAM stream, F32 volume, F32 pan);
void AIL_stream_volume_pan(HSTREAM stream, F32 *volume, F32 *pan);
void AIL_set_stream_loop_count(HSTREAM stream, S32 count);
S32 AIL_stream_loop_count(HSTREAM stream);
void AIL_register_stream_callback(HSTREAM stream, AILSTREAMCB cb);
void AIL_stream_ms_position(HSTREAM stream, long *totalMilliseconds, long *currentMilliseconds);

// Forced 2-D playback (mission briefings)
HAUDIO AIL_quick_load_and_play(const char *filename, U32 loopCount, S32 waitRequest);
void AIL_quick_set_volume(HAUDIO audio, F32 volume, F32 extravol);
void AIL_quick_unload(HAUDIO audio);

// In-memory WAV images (AudioFileCache)
S32 AIL_WAV_info(const void *data, AILSOUNDINFO *info);
S32 AIL_decompress_ADPCM(const AILSOUNDINFO *info, void **outdata, U32 *outsize);
void AIL_mem_free_lock(void *ptr);

// Not in Miles: AIL_WAV_info for a file of known size, read in whole by the file cache. Some files of
// the game declare more data than they hold; the RIFF and data sizes in the image are cut to the file
// so that the image can be read without its size later on.
S32 OAL_WAV_info_of_file(void *data, U32 size, AILSOUNDINFO *info);

// Not in Miles: the length rule of AIL_stream_ms_position for a whole file in memory, for tools and tests.
// Returns -1 if the file is neither a WAV nor an MP3 with a valid first frame.
long OAL_file_length_ms(const void *data, U32 size);

// Not in Miles: calls the end callbacks of the samples and streams that finished since the last call,
// on the calling thread. Miles calls them on its own thread; the game's audio update calls this once
// per frame, so the callbacks never run beside the game changing the same audio events.
void OAL_dispatch_callbacks();

} // namespace OpenALDevice
