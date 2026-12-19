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

/***********************************************************************************************
 ***              C O N F I D E N T I A L  ---  W E S T W O O D  S T U D I O S               ***
 ***********************************************************************************************
 *                                                                                             *
 *                 Project Name : ww3d                                                         *
 *                                                                                             *
 *                     $Archive:: /Commando/Code/ww3d2/sortingrenderer.cpp                    $*
 *                                                                                             *
 *              Original Author:: Greg Hjelstrom                                               *
 *                                                                                             *
 *                       Author : Kenny Mitchell                                               *
 *                                                                                             *
 *                     $Modtime:: 06/27/02 1:27p                                              $*
 *                                                                                             *
 *                    $Revision:: 2                                                           $*
 *                                                                                             *
 * 06/26/02 KM Matrix name change to avoid MAX conflicts                                       *
 * 06/27/02 KM Changes to max texture stage caps																*
 * - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - */

#include "sortingrenderer.h"
#include "vertexbuffer.h"
#include "indexbuffer.h"
#include "Renderer.h"
#include "renderstate.h"
#include "vertmaterial.h"
#include "texture.h"
#include "statistics.h"
#include <WWDebug/wwprofile.h>
#include <Utility/cmath_adapter.h>
#include <algorithm>
#include <list>


bool SortingRendererClass::_EnableTriangleDraw=true;
static unsigned DEFAULT_SORTING_POLY_COUNT = 16384;	// (count * 3) must be less than 65536
static unsigned DEFAULT_SORTING_VERTEX_COUNT = 32768;	// count must be less than 65536

void SortingRendererClass::SetMinVertexBufferSize( unsigned val )
{
	DEFAULT_SORTING_VERTEX_COUNT = val;
	DEFAULT_SORTING_POLY_COUNT = val/2;	//typically have 2:1 vertex:triangle ratio.
}

struct ShortVectorIStruct
{
	unsigned short i;
	unsigned short j;
	unsigned short k;
};

struct TempIndexStruct
{
	ShortVectorIStruct tri;
	unsigned short idx;
	float z;
};

bool operator <(const TempIndexStruct &l, const TempIndexStruct &r) { return l.z < r.z; }
bool operator <=(const TempIndexStruct &l, const TempIndexStruct &r) { return l.z <= r.z; }
bool operator >(const TempIndexStruct &l, const TempIndexStruct &r) { return l.z > r.z; }
bool operator >=(const TempIndexStruct &l, const TempIndexStruct &r) { return l.z >= r.z; }
bool operator ==(const TempIndexStruct &l, const TempIndexStruct &r) { return l.z == r.z; }
// ----------------------------------------------------------------------------
static
void InsertionSort(TempIndexStruct *begin, TempIndexStruct *end)
{
	for (TempIndexStruct *iter = begin + 1; iter < end; ++iter) {
		TempIndexStruct val = iter[0];
		TempIndexStruct *insert = iter;
		while (insert != begin && insert[-1] > val) {
			insert[0] = insert[-1];
			insert -= 1;
		}
		insert[0] = val;
	}
}

// ----------------------------------------------------------------------------
// Partitions [begin, end) (more than 16 elements) around a median of three and returns the place of the
// partitioning element: everything before it is <= it, everything after it >= it.
static
TempIndexStruct* Partition(TempIndexStruct *begin, TempIndexStruct *end)
{
	const int diff = end - begin;
	{
		// Choose the median of begin, mid, and (end - 1) as the partitioning element.
		// Rearrange so that *(begin + 1) <= *begin <= *(end - 1).  These will be guard
		// elements.
		TempIndexStruct *mid = begin + diff/2;
		std::swap(mid[0], begin[1]);
		if (begin[1] > end[-1]) {
			std::swap(begin[1], end[-1]);
		}
		if (begin[0] > end[-1]) {
			std::swap(begin[0], end[-1]);
		}
		if (begin[1] > begin[0]) {
			std::swap(begin[1], begin[0]);
		}

		// *begin is now the partitioning element
		TempIndexStruct *begin1 = begin + 1;	// TODO: Temp fix until I find out who is passing me NaN
		TempIndexStruct *end1 = end - 1;			// TODO: Temp fix until I find out who is passing me NaN
		TempIndexStruct *left = begin + 1;
		TempIndexStruct *right = end - 1;
		for (;;) {
#if 0		// TODO: Temp fix until I find out who is passing me NaN.
			do ++left; while (left[0] < begin[0]);		// Scan up to find element >= than partition
			do --right; while (right[0] > begin[0]);	// Scan down to find element <= than partition
#else
			do ++left; while (left < end1 && left[0] < begin[0]);		// Scan up to find element >= than partition
			do --right; while (right > begin1 && right[0] > begin[0]);	// Scan down to find element <= than partition
#endif
			if (right < left) break;									// Pointers crossed.  Partitioning completed.
			std::swap(left[0], right[0]);							// Exchange elements.
		}
		std::swap(begin[0], right[0]);							// Insert partition element
		return right;
	}
}

// ----------------------------------------------------------------------------
static
void Sort(TempIndexStruct *begin, TempIndexStruct *end)
{
	const int diff = end - begin;
	if (diff <= 16) {
		// Insertion sort has less overhead for small arrays
		InsertionSort(begin, end);
	} else {
		TempIndexStruct *right = Partition(begin, end);

		// Sort the smaller subarray first then the larger
		if (right - begin > end - (right + 1)) {
			Sort(right + 1, end);
			Sort(begin, right);
		} else {
			Sort(begin, right);
			Sort(right + 1, end);
		}
	}
}

// ----------------------------------------------------------------------------
// TheSuperHackers @performance Judgement 19/12/2026 Sorts a big pool on several threads with the very same
// result as Sort: the first partitions are done here exactly as Sort does them, then the parts, which no longer
// touch each other, are sorted by Sort on the threads. The order of equal elements stays the same, so the picture
// stays the same to the pixel.
static SortingRendererClass::ParallelRunFunction parallel_run = nullptr;

void SortingRendererClass::Set_Parallel_Run(ParallelRunFunction run)
{
	parallel_run = run;
}

struct SortRange
{
	TempIndexStruct *begin;
	TempIndexStruct *end;
};

static void Sort_Range(unsigned index, void* context)
{
	const SortRange& range = static_cast<const SortRange*>(context)[index];
	Sort(range.begin, range.end);
}

static
void Parallel_Sort(TempIndexStruct *begin, TempIndexStruct *end)
{
	constexpr const int MIN_PARALLEL_COUNT = 8192;
	constexpr const int MIN_RANGE_COUNT = 2048;
	constexpr const unsigned MAX_RANGES = 64;
	if (parallel_run == nullptr || end - begin < MIN_PARALLEL_COUNT) {
		Sort(begin, end);
		return;
	}

	// Split the biggest part until there are enough parts. Each split is the partition Sort would do.
	SortRange ranges[MAX_RANGES];
	unsigned range_count = 1;
	ranges[0].begin = begin;
	ranges[0].end = end;
	while (range_count + 1 < MAX_RANGES) {
		unsigned biggest = 0;
		for (unsigned r = 1; r < range_count; ++r) {
			if (ranges[r].end - ranges[r].begin > ranges[biggest].end - ranges[biggest].begin)
				biggest = r;
		}
		SortRange& range = ranges[biggest];
		if (range.end - range.begin < MIN_RANGE_COUNT || range_count >= 32)
			break;
		TempIndexStruct *right = Partition(range.begin, range.end);
		ranges[range_count].begin = right + 1;
		ranges[range_count].end = range.end;
		++range_count;
		range.end = right;
	}

	parallel_run(range_count, &Sort_Range, ranges);
}

// ----------------------------------------------------------------------------

class SortingNodeStruct
{
	W3DMPO_CODE(SortingNodeStruct)

public:
	RenderStateStruct sorting_state;

	Vector3 transformed_center;
	unsigned short start_index;			// First index used in the ib
	unsigned short polygon_count;			// Polygon count to process (3 indices = one polygon)
	unsigned short min_vertex_index;		// First index used in the vb
	unsigned short vertex_count;			// Number of vertices used in vb
};

typedef std::list<SortingNodeStruct*> SortingNodeStructList;
static SortingNodeStructList sorted_list;
static SortingNodeStructList unsorted_list;
static SortingNodeStructList clean_list;
static unsigned total_sorting_vertices;

static SortingNodeStruct* Get_Sorting_Struct()
{
	if (!clean_list.empty()) {
		SortingNodeStruct* state = clean_list.front();
		clean_list.pop_front();
		return state;
	}
	return W3DNEW SortingNodeStruct();
}

// ----------------------------------------------------------------------------
//
// Temporary arrays for the sorting system
//
// ----------------------------------------------------------------------------

static TempIndexStruct* temp_index_array;
static unsigned temp_index_array_count;

static TempIndexStruct* Get_Temp_Index_Array(unsigned count)
{
	if (count < DEFAULT_SORTING_POLY_COUNT)
		count = DEFAULT_SORTING_POLY_COUNT;
	if (count>temp_index_array_count) {
		delete[] temp_index_array;
		temp_index_array=W3DNEWARRAY TempIndexStruct[count];
		temp_index_array_count=count;
	}
	return temp_index_array;
}

// ----------------------------------------------------------------------------
//
// Insert triangles to the sorting system.
//
// ----------------------------------------------------------------------------

void SortingRendererClass::Insert_Triangles(
	const SphereClass& bounding_sphere,
	unsigned short start_index,
	unsigned short polygon_count,
	unsigned short min_vertex_index,
	unsigned short vertex_count)
{
	if (!WW3D::Is_Sorting_Enabled()) {
		Renderer::Draw_Triangles(start_index,polygon_count,min_vertex_index,vertex_count);
		return;
	}

	SNAPSHOT_SAY(("SortingRenderer::Insert(start_i: %d, polygons : %d, min_vi: %d, vertex_count: %d)",
		start_index,polygon_count,min_vertex_index,vertex_count));


	DX8_RECORD_SORTING_RENDER(polygon_count,vertex_count);

	SortingNodeStruct* state=Get_Sorting_Struct();

	Renderer::Get_Render_State(state->sorting_state);

 	WWASSERT(
		((state->sorting_state.index_buffer_type==BUFFER_TYPE_SORTING || state->sorting_state.index_buffer_type==BUFFER_TYPE_DYNAMIC_SORTING) &&
		(state->sorting_state.vertex_buffer_types[0]==BUFFER_TYPE_SORTING || state->sorting_state.vertex_buffer_types[0]==BUFFER_TYPE_DYNAMIC_SORTING)));


	state->start_index=start_index;
	state->polygon_count=polygon_count;
	state->min_vertex_index=min_vertex_index;
	state->vertex_count=vertex_count;

	if (bounding_sphere.Is_Valid())
	{
		const Matrix4x4 mtx=state->sorting_state.view*state->sorting_state.world;
		Matrix4x4::Transform_Vector(mtx,bounding_sphere.Center,&state->transformed_center);

		Insert_To_Sorted_List(state);
	}
	else
	{
		// TheSuperHackers @perf stephanmeesters 04/07/2026 Nodes without bounding information do not require sorting.
		state->transformed_center = Vector3(0.0f, 0.0f, 0.0f);
		unsorted_list.push_back(state);
	}

#ifdef DEBUG_CRASHING
	SortingVertexBufferClass* vertex_buffer=static_cast<SortingVertexBufferClass*>(state->sorting_state.vertex_buffers[0]);
	WWASSERT(vertex_buffer);
	WWASSERT(state->vertex_count<=vertex_buffer->Get_Vertex_Count());

	unsigned short* indices=nullptr;
	SortingIndexBufferClass* index_buffer=static_cast<SortingIndexBufferClass*>(state->sorting_state.index_buffer);
	WWASSERT(index_buffer);
	indices=index_buffer->index_buffer;
	WWASSERT(indices);
	indices+=state->start_index;
	indices+=state->sorting_state.iba_offset;

	for (int i=0;i<state->polygon_count;++i) {
		unsigned short idx1=indices[i*3]-state->min_vertex_index;
		unsigned short idx2=indices[i*3+1]-state->min_vertex_index;
		unsigned short idx3=indices[i*3+2]-state->min_vertex_index;
		WWASSERT(idx1<state->vertex_count);
		WWASSERT(idx2<state->vertex_count);
		WWASSERT(idx3<state->vertex_count);
	}
#endif // DEBUG_CRASHING
}

// ----------------------------------------------------------------------------
//
// Insert triangles to the sorting system, with no bounding information.
//
// ----------------------------------------------------------------------------

void SortingRendererClass::Insert_Triangles(
	unsigned short start_index,
	unsigned short polygon_count,
	unsigned short min_vertex_index,
	unsigned short vertex_count)
{
	Insert_Triangles(SphereClass(),start_index,polygon_count,min_vertex_index,vertex_count);
}

// ----------------------------------------------------------------------------
//
// Flush all sorting polygons.
//
// ----------------------------------------------------------------------------

void Release_Refs(SortingNodeStruct* state)
{
	int i;
	for (i=0;i<MAX_VERTEX_STREAMS;++i) {
		REF_PTR_RELEASE(state->sorting_state.vertex_buffers[i]);
	}
	REF_PTR_RELEASE(state->sorting_state.index_buffer);
	REF_PTR_RELEASE(state->sorting_state.material);
	for (i=0;i<Renderer::Get_Max_Textures_Per_Pass();++i)
	{
		REF_PTR_RELEASE(state->sorting_state.Textures[i]);
	}
}

static unsigned overlapping_node_count;
static unsigned overlapping_polygon_count;
static unsigned overlapping_vertex_count;
static const unsigned MAX_OVERLAPPING_NODES=4096;
static SortingNodeStruct* overlapping_nodes[MAX_OVERLAPPING_NODES];

// ----------------------------------------------------------------------------

void SortingRendererClass::Insert_To_Sorted_List(SortingNodeStruct *state)
{
	/// @todo lorenzen sez use a bucket sort here... and stop copying so much data so many times

	for (SortingNodeStructList::iterator node = sorted_list.begin(); node != sorted_list.end(); ++node)
	{
		if (state->transformed_center.Z > (*node)->transformed_center.Z) {
			sorted_list.insert(node, state);
			return;
		}
	}

	sorted_list.push_back(state);
}

// ----------------------------------------------------------------------------

void SortingRendererClass::Insert_To_Sorting_Pool(SortingNodeStruct* state)
{
	if (overlapping_node_count>=MAX_OVERLAPPING_NODES) {
		Release_Refs(state);
		delete state;
		WWASSERT(0);
		return;
	}

	overlapping_nodes[overlapping_node_count]=state;
	overlapping_vertex_count+=state->vertex_count;
	overlapping_polygon_count+=state->polygon_count;
	overlapping_node_count++;
}

// ----------------------------------------------------------------------------
//static unsigned prevLight = 0xffffffff;

// Same_Render_State compares the lights byte by byte: no padding may hide in them.
static_assert(sizeof(RenderLightDesc) == sizeof(RenderLightType) + 19 * sizeof(float),
	"RenderLightDesc must not contain padding");

static bool Same_Render_State(const RenderStateStruct& a, const RenderStateStruct& b)
{
	if (a.shader.Get_Bits() != b.shader.Get_Bits() || a.material != b.material || a.soft_particles != b.soft_particles
		|| a.particle_billboard != b.particle_billboard)
	{
		return false;
	}

	for (int i = 0; i < Renderer::Get_Max_Textures_Per_Pass(); ++i)
	{
		if (a.Textures[i] != b.Textures[i])
		{
			return false;
		}
	}

	if (memcmp(&a.world, &b.world, sizeof(a.world)) != 0 ||
	    memcmp(&a.view, &b.view, sizeof(a.view)) != 0)
	{
		return false;
	}

	if (a.material->Get_Lighting() &&
	    (memcmp(a.LightEnable, b.LightEnable, sizeof(a.LightEnable)) != 0 ||
	     memcmp(a.Lights, b.Lights, sizeof(a.Lights)) != 0))
	{
		return false;
	}

	return true;
}

static void Apply_Render_State(RenderStateStruct& render_state)
{
	Renderer::Set_Shader(render_state.shader);

	Renderer::Set_Material(render_state.material);
	Renderer::Set_Soft_Particles(render_state.soft_particles);
	Renderer::Set_Particle_Billboard(render_state.particle_billboard);

	for (int i=0;i<Renderer::Get_Max_Textures_Per_Pass();++i)
	{
		Renderer::Set_Texture(i,render_state.Textures[i]);
	}

	Renderer::Set_Transform_Now(RenderTransform_World,render_state.world);
	Renderer::Set_Transform_Now(RenderTransform_View,render_state.view);


	if (!render_state.material->Get_Lighting())
		return;	//no point changing lights if they are ignored.
  //prevLight = render_state.lightsHash;

	// The lights take effect with the draw that follows. Only up to the first light that
	// is off: the lights after it keep what was set before.
	if (render_state.LightEnable[0]) {
		Renderer::Set_Light(0,render_state.Lights[0]);
		if (render_state.LightEnable[1]) {
			Renderer::Set_Light(1,render_state.Lights[1]);
			if (render_state.LightEnable[2]) {
				Renderer::Set_Light(2,render_state.Lights[2]);
				if (render_state.LightEnable[3]) {
					Renderer::Set_Light(3,render_state.Lights[3]);
				}
				else {
					Renderer::Clear_Light(3);
				}
			}
			else {
				Renderer::Clear_Light(2);
			}
		}
		else {
			Renderer::Clear_Light(1);
		}
	}
	else {
		Renderer::Clear_Light(0);
	}


}

// ----------------------------------------------------------------------------

// TheSuperHackers @bugfix Judgement 19/12/2026 A pool of more than 65535 vertices (many particles, since the particle
// limit is unlimited) overflowed the 16-bit vertex count of the dynamic vertex buffer and the 16-bit vertex indices of
// the sorted triangles: the copy wrote past the end of the buffer (crash in Flush_Sorting_Pool). Such a pool keeps one
// sorted order of all its triangles, but draws them in chunks that copy the three vertices of each triangle into a
// vertex buffer of their own. A pool that fits is drawn as before.
static const unsigned MAX_SORTING_POOL_VERTICES = 65535;

const VertexFormatXYZNDUV2* SortingRendererClass::Get_Pool_Vertices(const SortingNodeStruct* state)
{
	const SortingVertexBufferClass* vertex_buffer=static_cast<const SortingVertexBufferClass*>(state->sorting_state.vertex_buffers[0]);
	WWASSERT(vertex_buffer && vertex_buffer->VertexBuffer);
	return vertex_buffer->VertexBuffer + state->sorting_state.vba_offset + state->sorting_state.index_base_offset + state->min_vertex_index;
}

const unsigned short* SortingRendererClass::Get_Pool_Indices(const SortingNodeStruct* state)
{
	const SortingIndexBufferClass* index_buffer=static_cast<const SortingIndexBufferClass*>(state->sorting_state.index_buffer);
	WWASSERT(index_buffer && index_buffer->index_buffer);
	return index_buffer->index_buffer + state->start_index + state->sorting_state.iba_offset;
}

static void Draw_Sorting_Pool_Chunk(const TempIndexStruct* tis, unsigned chunkOffset, unsigned chunkEnd, unsigned short vertex_count)
{
	// Batch consecutive triangles of different nodes when they share the same render state.
	unsigned start = chunkOffset;
	while (start < chunkEnd)
	{
		SortingNodeStruct* start_node = overlapping_nodes[tis[start].idx];

		unsigned end;
		for (end = start + 1; end < chunkEnd; ++end)
		{
			SortingNodeStruct* node = overlapping_nodes[tis[end].idx];
			if (node != start_node && !Same_Render_State(start_node->sorting_state, node->sorting_state))
			{
				break;
			}
		}

		Apply_Render_State(start_node->sorting_state);
		Renderer::Draw_Triangles((start - chunkOffset) * 3, end - start, 0, vertex_count);
		start = end;
	}
}

// The sort keys of the triangles of one node of a large pool (see Flush_Large_Sorting_Pool).
struct LargePoolContext
{
	TempIndexStruct* tis;
	const unsigned* node_offsets;
	VertexFormatXYZNDUV2* dest_verts;
	unsigned chunk_offset;
	unsigned chunk_end;
};
static unsigned* large_pool_node_offsets = nullptr;
static unsigned large_pool_node_offsets_count = 0;

void SortingRendererClass::Fill_Large_Pool_Node(unsigned node_id, void* context)
{
	const LargePoolContext& ctx = *static_cast<const LargePoolContext*>(context);
	TempIndexStruct* tis = ctx.tis;
	const unsigned polygon_array_offset = ctx.node_offsets[node_id];
	{
		const SortingNodeStruct* state=overlapping_nodes[node_id];
		const VertexFormatXYZNDUV2* src_verts=SortingRendererClass::Get_Pool_Vertices(state);
		const unsigned short* indices=SortingRendererClass::Get_Pool_Indices(state);
		const Matrix4x4 mtx=state->sorting_state.view*state->sorting_state.world;
		const bool identity_z = mtx[2][0] == 0.0f && mtx[2][1] == 0.0f && mtx[2][3] == 0.0f && mtx[2][2] == 1.0f;

		for (int i=0;i<state->polygon_count;++i) {
			const unsigned short idx1=indices[i*3]-state->min_vertex_index;
			const unsigned short idx2=indices[i*3+1]-state->min_vertex_index;
			const unsigned short idx3=indices[i*3+2]-state->min_vertex_index;
			WWASSERT(idx1<state->vertex_count && idx2<state->vertex_count && idx3<state->vertex_count);
			const VertexFormatXYZNDUV2 *v1 = src_verts + idx1;
			const VertexFormatXYZNDUV2 *v2 = src_verts + idx2;
			const VertexFormatXYZNDUV2 *v3 = src_verts + idx3;

			TempIndexStruct *tis_ptr = tis + polygon_array_offset + i;
			tis_ptr->tri.i = idx1;
			tis_ptr->tri.j = idx2;
			tis_ptr->tri.k = idx3;
			tis_ptr->idx = node_id;
			if (identity_z) {
				tis_ptr->z = (v1->z + v2->z + v3->z)/3.0f;
			} else {
				tis_ptr->z = (mtx[2][0]*(v1->x + v2->x + v3->x) +
											mtx[2][1]*(v1->y + v2->y + v3->y) +
											mtx[2][2]*(v1->z + v2->z + v3->z))/3.0f + mtx[2][3];
			}
		}
	}
}

// Copies the three vertices of the sorted triangles [chunk_offset + 4096 * part, ...) of a large pool chunk.
void SortingRendererClass::Copy_Large_Pool_Part(unsigned part, void* context)
{
	const LargePoolContext& ctx = *static_cast<const LargePoolContext*>(context);
	const TempIndexStruct* tis = ctx.tis;
	const unsigned begin = ctx.chunk_offset + part * 4096;
	const unsigned end = begin + 4096 < ctx.chunk_end ? begin + 4096 : ctx.chunk_end;
	VertexFormatXYZNDUV2* dest_verts = ctx.dest_verts + (begin - ctx.chunk_offset) * 3;
	for (unsigned a=begin;a<end;++a) {
		const VertexFormatXYZNDUV2* src_verts=SortingRendererClass::Get_Pool_Vertices(overlapping_nodes[tis[a].idx]);
		*dest_verts++ = src_verts[tis[a].tri.i];
		*dest_verts++ = src_verts[tis[a].tri.j];
		*dest_verts++ = src_verts[tis[a].tri.k];
	}
}

void SortingRendererClass::Flush_Large_Sorting_Pool()
{
	// The triangles keep the vertex indices of their node (each node has at most 65535 vertices).
	TempIndexStruct* tis=Get_Temp_Index_Array(overlapping_polygon_count);
	if (large_pool_node_offsets_count < overlapping_node_count) {
		delete[] large_pool_node_offsets;
		large_pool_node_offsets = W3DNEWARRAY unsigned[overlapping_node_count];
		large_pool_node_offsets_count = overlapping_node_count;
	}
	unsigned polygon_array_offset=0;
	for (unsigned node_id=0;node_id<overlapping_node_count;++node_id) {
		large_pool_node_offsets[node_id] = polygon_array_offset;
		polygon_array_offset += overlapping_nodes[node_id]->polygon_count;
	}

	// TheSuperHackers @performance Judgement 19/12/2026 The nodes, the sort and the copy run on several threads
	// when the game gave a way to do so. Every piece writes only its own place, the result is the same.
	LargePoolContext ctx;
	ctx.tis = tis;
	ctx.node_offsets = large_pool_node_offsets;
	ctx.dest_verts = nullptr;
	ctx.chunk_offset = 0;
	ctx.chunk_end = 0;
	if (parallel_run != nullptr && overlapping_node_count >= 64) {
		parallel_run(overlapping_node_count, &Fill_Large_Pool_Node, &ctx);
	} else {
		for (unsigned node_id=0;node_id<overlapping_node_count;++node_id)
			Fill_Large_Pool_Node(node_id, &ctx);
	}

	Parallel_Sort(tis, tis + overlapping_polygon_count);

	const unsigned MAX_TRIANGLE_CHUNK = MAX_SORTING_POOL_VERTICES / 3;
	unsigned chunkOffset = 0;
	while (chunkOffset < overlapping_polygon_count)
	{
		unsigned chunkCount = overlapping_polygon_count - chunkOffset;
		if (chunkCount > MAX_TRIANGLE_CHUNK) {
			chunkCount = MAX_TRIANGLE_CHUNK;
		}
		const unsigned chunkEnd = chunkOffset + chunkCount;
		const unsigned short vertex_count = (unsigned short)(chunkCount * 3);

		DynamicVBAccessClass dyn_vb_access(BUFFER_TYPE_DYNAMIC_DX8,dynamic_vertex_format,vertex_count);
		{
			DynamicVBAccessClass::WriteLockClass lock(&dyn_vb_access);
			ctx.dest_verts=(VertexFormatXYZNDUV2 *)lock.Get_Formatted_Vertex_Array();
			ctx.chunk_offset = chunkOffset;
			ctx.chunk_end = chunkEnd;
			const unsigned part_count = (chunkCount + 4095) / 4096;
			if (parallel_run != nullptr && part_count > 1) {
				parallel_run(part_count, &Copy_Large_Pool_Part, &ctx);
			} else {
				for (unsigned part=0;part<part_count;++part)
					Copy_Large_Pool_Part(part, &ctx);
			}
		}

		DynamicIBAccessClass dyn_ib_access(BUFFER_TYPE_DYNAMIC_DX8,vertex_count);
		{
			DynamicIBAccessClass::WriteLockClass lock(&dyn_ib_access);
			unsigned short* index_array=lock.Get_Index_Array();
			for (unsigned short v=0;v<vertex_count;++v) {
				index_array[v]=v;
			}
		}

		Renderer::Set_Index_Buffer(dyn_ib_access,0);
		Renderer::Set_Vertex_Buffer(dyn_vb_access);
		Renderer::Apply_Render_State_Changes();

		Draw_Sorting_Pool_Chunk(tis, chunkOffset, chunkEnd, vertex_count);

		chunkOffset += chunkCount;
	}
}

static void Release_Sorting_Pool()
{
	// Release all references and return nodes back to the clean list for the frame...
	for (unsigned node_id=0;node_id<overlapping_node_count;++node_id) {
		SortingNodeStruct* state=overlapping_nodes[node_id];
		Release_Refs(state);
		clean_list.push_front(state);
	}
	overlapping_node_count=0;
	overlapping_polygon_count=0;
	overlapping_vertex_count=0;
}

void SortingRendererClass::Flush_Sorting_Pool()
{
	if (!overlapping_node_count) return;

	SNAPSHOT_SAY(("SortingSystem - Flush"));

	if (overlapping_vertex_count > MAX_SORTING_POOL_VERTICES) {
		Flush_Large_Sorting_Pool();
		Release_Sorting_Pool();
		SNAPSHOT_SAY(("SortingSystem - Done flushing"));
		return;
	}

	// Fill dynamic index buffer with sorting index buffer vertices
	TempIndexStruct* tis=Get_Temp_Index_Array(overlapping_polygon_count);

	unsigned vertexAllocCount = overlapping_vertex_count;
	if (DynamicVBAccessClass::Get_Default_Vertex_Count() < DEFAULT_SORTING_VERTEX_COUNT)
		vertexAllocCount = DEFAULT_SORTING_VERTEX_COUNT;	//make sure that we force the DX8 dynamic vertex buffer to maximum size
	if (overlapping_vertex_count > vertexAllocCount)
		vertexAllocCount = overlapping_vertex_count;
	WWASSERT(DEFAULT_SORTING_VERTEX_COUNT == 1 || vertexAllocCount <= DEFAULT_SORTING_VERTEX_COUNT);
	DynamicVBAccessClass dyn_vb_access(BUFFER_TYPE_DYNAMIC_DX8,dynamic_vertex_format,vertexAllocCount/*overlapping_vertex_count*/);
	{
		DynamicVBAccessClass::WriteLockClass lock(&dyn_vb_access);
		VertexFormatXYZNDUV2* dest_verts=(VertexFormatXYZNDUV2 *)lock.Get_Formatted_Vertex_Array();

		unsigned polygon_array_offset=0;
		unsigned vertex_array_offset=0;
		for (unsigned node_id=0;node_id<overlapping_node_count;++node_id) {
			SortingNodeStruct* state=overlapping_nodes[node_id];
			VertexFormatXYZNDUV2* src_verts=nullptr;
			SortingVertexBufferClass* vertex_buffer=static_cast<SortingVertexBufferClass*>(state->sorting_state.vertex_buffers[0]);
			WWASSERT(vertex_buffer);
			src_verts=vertex_buffer->VertexBuffer;
			WWASSERT(src_verts);
			src_verts+=state->sorting_state.vba_offset;
			src_verts+=state->sorting_state.index_base_offset;
			src_verts+=state->min_vertex_index;

			// If you have a crash in here and "dest_verts" points to illegal memory area,
			// it is because D3D is in illegal state, and the only known cure is rebooting.
			// This illegal state is usually caused by Quake3-engine powered games such as MOHAA.
			memcpy(dest_verts, src_verts, sizeof(VertexFormatXYZNDUV2)*state->vertex_count);
			dest_verts += state->vertex_count;

			const Matrix4x4 mtx=state->sorting_state.view*state->sorting_state.world;

			unsigned short* indices=nullptr;
			SortingIndexBufferClass* index_buffer=static_cast<SortingIndexBufferClass*>(state->sorting_state.index_buffer);
			WWASSERT(index_buffer);
			indices=index_buffer->index_buffer;
			WWASSERT(indices);
			indices+=state->start_index;
			indices+=state->sorting_state.iba_offset;

			if (mtx[2][0] == 0.0f && mtx[2][1] == 0.0f && mtx[2][3] == 0.0f && mtx[2][2] == 1.0f) {
				// The common case for particle systems.
				for (int i=0;i<state->polygon_count;++i) {
					unsigned short idx1=indices[i*3]-state->min_vertex_index;
					unsigned short idx2=indices[i*3+1]-state->min_vertex_index;
					unsigned short idx3=indices[i*3+2]-state->min_vertex_index;
					WWASSERT(idx1<state->vertex_count);
					WWASSERT(idx2<state->vertex_count);
					WWASSERT(idx3<state->vertex_count);
					const VertexFormatXYZNDUV2 *v1 = src_verts + idx1;
					const VertexFormatXYZNDUV2 *v2 = src_verts + idx2;
					const VertexFormatXYZNDUV2 *v3 = src_verts + idx3;
					unsigned array_index=i+polygon_array_offset;
					WWASSERT(array_index<overlapping_polygon_count);
					TempIndexStruct *tis_ptr = tis + array_index;
					tis_ptr->tri.i = idx1 + vertex_array_offset;
					tis_ptr->tri.j = idx2 + vertex_array_offset;
					tis_ptr->tri.k = idx3 + vertex_array_offset;
					tis_ptr->idx = node_id;
					tis_ptr->z = (v1->z + v2->z + v3->z)/3.0f;
					DEBUG_ASSERTCRASH((! std::isnan(tis_ptr->z) && std::isfinite(tis_ptr->z)), ("Triangle has invalid center"));
				}
			} else {
				for (int i=0;i<state->polygon_count;++i) {
					unsigned short idx1=indices[i*3]-state->min_vertex_index;
					unsigned short idx2=indices[i*3+1]-state->min_vertex_index;
					unsigned short idx3=indices[i*3+2]-state->min_vertex_index;
					WWASSERT(idx1<state->vertex_count);
					WWASSERT(idx2<state->vertex_count);
					WWASSERT(idx3<state->vertex_count);
					const VertexFormatXYZNDUV2 *v1 = src_verts + idx1;
					const VertexFormatXYZNDUV2 *v2 = src_verts + idx2;
					const VertexFormatXYZNDUV2 *v3 = src_verts + idx3;
					unsigned array_index=i+polygon_array_offset;
					WWASSERT(array_index<overlapping_polygon_count);
					TempIndexStruct *tis_ptr = tis + array_index;
					tis_ptr->tri.i = idx1 + vertex_array_offset;
					tis_ptr->tri.j = idx2 + vertex_array_offset;
					tis_ptr->tri.k = idx3 + vertex_array_offset;
					tis_ptr->idx = node_id;
					tis_ptr->z = (mtx[2][0]*(v1->x + v2->x + v3->x) +
												mtx[2][1]*(v1->y + v2->y + v3->y) +
												mtx[2][2]*(v1->z + v2->z + v3->z))/3.0f + mtx[2][3];
					DEBUG_ASSERTCRASH((! std::isnan(tis_ptr->z) && std::isfinite(tis_ptr->z)), ("Triangle has invalid center"));
				}
			}

			polygon_array_offset+=state->polygon_count;
			vertex_array_offset+=state->vertex_count;
		}
	}

	Parallel_Sort(tis, tis + overlapping_polygon_count);

	// TheSuperHackers @fix stephanmeesters 10/06/2026
	// Split rendering into chunks to prevent a crash when exceeding the 16-bit index buffer limit.
	constexpr const unsigned MAX_INDEX_CHUNK = 65535;
	unsigned chunkOffset = 0;
	while (chunkOffset < overlapping_polygon_count)
	{
		unsigned chunkCount = overlapping_polygon_count - chunkOffset;
		if (chunkCount * 3 > MAX_INDEX_CHUNK) {
			chunkCount = MAX_INDEX_CHUNK / 3;
		}
		const unsigned chunkEnd = chunkOffset + chunkCount;

		DynamicIBAccessClass dyn_ib_access(BUFFER_TYPE_DYNAMIC_DX8,chunkCount*3);
		{
			DynamicIBAccessClass::WriteLockClass lock(&dyn_ib_access);
			ShortVectorIStruct* sorted_polygon_index_array=(ShortVectorIStruct*)lock.Get_Index_Array();

			for (unsigned a=0;a<chunkCount;++a) {
				sorted_polygon_index_array[a]=tis[chunkOffset + a].tri;
			}
		}

		// Set index buffer and render!

		Renderer::Set_Index_Buffer(dyn_ib_access,0); // Override with this buffer (do something to prevent need for this!)
		Renderer::Set_Vertex_Buffer(dyn_vb_access); // Override with this buffer (do something to prevent need for this!)

		Renderer::Apply_Render_State_Changes();

		// TheSuperHackers @performance stephanmeesters 21/11/2026 Batch consecutive triangles of different nodes when they share the same render state.
		Draw_Sorting_Pool_Chunk(tis, chunkOffset, chunkEnd, (unsigned short)overlapping_vertex_count);

		chunkOffset += chunkCount;
	}

	Release_Sorting_Pool();

	SNAPSHOT_SAY(("SortingSystem - Done flushing"));

}

// ----------------------------------------------------------------------------

void SortingRendererClass::Flush()
{
	WWPROFILE("SortingRenderer::Flush");
	Matrix4x4 old_view;
	Matrix4x4 old_world;
	Renderer::Get_Transform(RenderTransform_View,old_view);
	Renderer::Get_Transform(RenderTransform_World,old_world);

	// TheSuperHackers @perf stephanmeesters 04/07/2026
	// Splice nodes that have no bounding information (Z=0.0) at the correct location into the sorted list.
	SortingNodeStructList::iterator node = sorted_list.begin();
	while (node != sorted_list.end() && (*node)->transformed_center.Z > 0.0f) {
		++node;
	}
	sorted_list.splice(node, unsorted_list);

	while (!sorted_list.empty()) {
		SortingNodeStruct* state = sorted_list.front();
		sorted_list.pop_front();

		if ((state->sorting_state.index_buffer_type==BUFFER_TYPE_SORTING || state->sorting_state.index_buffer_type==BUFFER_TYPE_DYNAMIC_SORTING) &&
			(state->sorting_state.vertex_buffer_types[0]==BUFFER_TYPE_SORTING || state->sorting_state.vertex_buffer_types[0]==BUFFER_TYPE_DYNAMIC_SORTING)) {
			Insert_To_Sorting_Pool(state);
		}
		else {
			Renderer::Set_Render_State(state->sorting_state);
			Renderer::Draw_Triangles(state->start_index,state->polygon_count,state->min_vertex_index,state->vertex_count);
			Renderer::Release_Render_State();
			Release_Refs(state);
			clean_list.push_front(state);
		}
	}

	bool old_enable=Renderer::Is_Triangle_Draw_Enabled();
	Renderer::Enable_Triangle_Draw(_EnableTriangleDraw);
	Flush_Sorting_Pool();
	Renderer::Enable_Triangle_Draw(old_enable);

	Renderer::Set_Index_Buffer(nullptr,0);
	Renderer::Set_Vertex_Buffer(nullptr);
	total_sorting_vertices=0;

	DynamicIBAccessClass::_Reset(false);
	DynamicVBAccessClass::_Reset(false);


	// The state of the last sorted draw stays: it must not make the next draws soft.
	Renderer::Set_Soft_Particles(0.0f);
	Renderer::Set_Particle_Billboard(false);
	Renderer::Set_Transform(RenderTransform_View,old_view);
	Renderer::Set_Transform(RenderTransform_World,old_world);

}

// ----------------------------------------------------------------------------

void SortingRendererClass::Deinit()
{
	//
	//	Flush the sorted list
	//
	while (!sorted_list.empty()) {
		delete sorted_list.front();
		sorted_list.pop_front();
	}

	//
	//	Flush the unsorted list
	//
	while (!unsorted_list.empty()) {
		delete unsorted_list.front();
		unsorted_list.pop_front();
	}

	//
	//	Flush the clean list
	//
	while (!clean_list.empty()) {
		delete clean_list.front();
		clean_list.pop_front();
	}

	delete[] temp_index_array;
	temp_index_array=nullptr;
	temp_index_array_count=0;

	delete[] large_pool_node_offsets;
	large_pool_node_offsets=nullptr;
	large_pool_node_offsets_count=0;
}
