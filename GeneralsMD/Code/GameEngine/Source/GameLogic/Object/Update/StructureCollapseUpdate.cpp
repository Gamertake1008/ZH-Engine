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

////////////////////////////////////////////////////////////////////////////////
//																																						//
//  (c) 2001-2003 Electronic Arts Inc.																				//
//																																						//
////////////////////////////////////////////////////////////////////////////////

// FILE: StructureCollapseUpdate.cpp ///////////////////////////////////////////////////////////////////////
// Author:
// Desc:
///////////////////////////////////////////////////////////////////////////////////////////////////

// INCLUDES ///////////////////////////////////////////////////////////////////////////////////////
#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/Thing.h"
#include "Common/ThingTemplate.h"
#include "Common/INI.h"
#include "Common/RandomValue.h"
#include "Common/GlobalData.h"
#include "Common/Xfer.h"
#include "GameClient/FXList.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/Module/BoneFXUpdate.h"
#include "GameLogic/Module/StructureCollapseUpdate.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Object.h"
#include "GameLogic/ObjectCreationList.h"
#include "GameClient/Drawable.h"
#include "GameClient/InGameUI.h"
#include "GameClient/GameClient.h"
#include "Common/ThingFactory.h"
#include "GameClient/ParticleSys.h"
#include "GameLogic/TerrainLogic.h"

const Int MAX_IDX = 32;

//-------------------------------------------------------------------------------------------------
// TheSuperHackers @feature Judgement 17/12/2026 Nicer collapse (Plan/Grafik-Gesamtplan D4), drawing only:
// while it sinks the building leans over a little (4 to 8 degrees, the side from a hash of its ID,
// not a logic random number), a wall of dust rolls out from its foot when it starts to fall and a
// cloud settles when it is down. The lean goes into the Drawable's instance matrix, which the
// collapse already uses for its shudder and sinking; the logic never reads it. The dust is client
// particles (ParticleSystem/Gebaeudeschaden.ini). Switch CollapseFX / -collapseFX / -noCollapseFX.
//-------------------------------------------------------------------------------------------------
static void collapseInstanceMatrix(const Object *building, const Vector3& shudder, Real progress, Matrix3D *out)
{
	UnsignedInt h = (UnsignedInt)building->getID() * 2654435761U;
	h ^= h >> 16; h *= 0x7feb352dU; h ^= h >> 15; h *= 0x846ca68bU; h ^= h >> 16;
	const Real side = (Real)(h & 0xffffU) / 65535.0f * 2.0f * PI;
	const Real maxLean = (4.0f + 4.0f * (Real)((h >> 16) & 0xffU) / 255.0f) * PI / 180.0f;
	// Most of the lean comes early, as the lower floors give way.
	const Real t = clamp(0.0f, progress * 1.5f, 1.0f);
	const Real lean = maxLean * t * (2.0f - t);
	out->Make_Identity();
	if (lean > 0.0f)
		out->Set(Vector3(Cos(side), Sin(side), 0.0f), lean);
	out->Set_Translation(shudder);
}

static void spawnCollapseDust(const Object *building, const char *name, Real scaleBySize, UnsignedInt delay = 0)
{
	if (TheParticleSystemManager == nullptr || building->getDrawable() == nullptr)
		return;
	const ParticleSystemTemplate *tmpl = TheParticleSystemManager->findTemplate(name);
	if (tmpl == nullptr)
		return;
	ParticleSystem *sys = TheParticleSystemManager->createParticleSystem(tmpl);
	if (sys == nullptr)
		return;
	const GeometryInfo& geom = building->getTemplate()->getTemplateGeometryInfo();
	const Real radius = max(geom.getMajorRadius(), geom.getGeomType() == GEOMETRY_BOX ? geom.getMinorRadius() : 0.0f);
	const Real size = clamp(0.6f, radius / 25.0f, 2.5f);
	Coord3D pos = *building->getPosition();
	if (TheTerrainLogic)
		pos.z = TheTerrainLogic->getGroundHeight(pos.x, pos.y);
	sys->setPosition(&pos);
	sys->setEmissionVolumeCylinderRadius(max(radius * 0.8f, 6.0f));
	sys->setBurstCountMultiplier(size);
	sys->setSizeMultiplier(1.0f + (size - 1.0f) * scaleBySize);
	if (delay > 0)
		sys->setInitialDelay(delay);
}

//-------------------------------------------------------------------------------------------------
// Civilian buildings without a collapse of their own (user 2026-12-17: only civilian ones, not the
// factions') switch to their rubble model at once when they die. A client only copy of the building
// (a Drawable without an Object, not saved, never seen by the logic) stays in its place, shudders,
// leans and sinks into the dust, uncovering the rubble.
//-------------------------------------------------------------------------------------------------
namespace
{
	enum { CollapseGhostFrames = 75, CollapseGhostHoldFrames = 8 };
	struct CollapseGhost
	{
		DrawableID drawable;
		ObjectID building;
		UnsignedInt startFrame;
		Real height;
	};
	std::vector<CollapseGhost> s_collapseGhosts;

	Bool isCivilianTemplate(const ThingTemplate *tmpl)
	{
		const AsciiString& side = tmpl->getDefaultOwningSide();
		return side.isEmpty() || side.compareNoCase("Civilian") == 0;
	}
}

static Bool spawnCollapseGhost(const Object *building)
{
	Drawable *draw = building->getDrawable();
	if (TheThingFactory == nullptr || TheGameClient == nullptr || draw->isDrawableEffectivelyHidden() || draw->getFullyObscuredByShroud())
		return FALSE;
	static const NameKeyType topple = NAMEKEY("StructureToppleUpdate");
	if (building->isKindOf(KINDOF_BRIDGE) || building->isKindOf(KINDOF_BRIDGE_TOWER) || building->findUpdateModule(topple) != nullptr)
		return FALSE;
	Drawable *ghost = TheThingFactory->newDrawable(building->getTemplate(), (DrawableStatusBits)(DRAWABLE_STATUS_NO_SAVE | DRAWABLE_STATUS_NO_STATE_PARTICLES));
	if (ghost == nullptr)
		return FALSE;
	ModelConditionFlags clr, set;
	clr.set(MODELCONDITION_RUBBLE); clr.set(MODELCONDITION_DAMAGED); clr.set(MODELCONDITION_POST_COLLAPSE);
	set.set(MODELCONDITION_REALLY_DAMAGED);
	ModelConditionFlags flags = draw->getModelConditionFlags();
	flags.clearAndSet(clr, set);
	ghost->replaceModelConditionFlags(flags, TRUE);
	ghost->setTransformMatrix(building->getTransformMatrix());
	CollapseGhost g;
	g.drawable = ghost->getID();
	g.building = building->getID();
	g.startFrame = TheGameLogic->getFrame();
	g.height = max(building->getTemplate()->getTemplateGeometryInfo().getMaxHeightAbovePosition(), 10.0f) * 1.1f;
	s_collapseGhosts.push_back(g);
	return TRUE;
}

// Called by GameClient::update every frame.
void updateCollapseGhosts()
{
	// Once per logic frame like the real collapse, not per drawn frame (or it shakes at 999 FPS).
	static UnsignedInt lastFrame = 0xffffffffU;
	const UnsignedInt now = TheGameLogic->getFrame();
	if (s_collapseGhosts.empty() || now == lastFrame)
		return;
	lastFrame = now;
	for (size_t i = 0; i < s_collapseGhosts.size(); )
	{
		const CollapseGhost& g = s_collapseGhosts[i];
		Drawable *ghost = TheGameClient->findDrawableByID(g.drawable);
		if (g.startFrame > now)	// an earlier game; GameClient::reset destroyed its drawables already
			ghost = nullptr;
		else if (ghost != nullptr && now - g.startFrame >= CollapseGhostFrames)
		{
			TheGameClient->destroyDrawable(ghost);
			ghost = nullptr;
		}
		if (ghost == nullptr)
		{
			s_collapseGhosts[i] = s_collapseGhosts.back();
			s_collapseGhosts.pop_back();
			continue;
		}
		const UnsignedInt age = now - g.startFrame;
		Real progress = 0.0f;
		if (age > CollapseGhostHoldFrames)
		{
			const Real u = (Real)(age - CollapseGhostHoldFrames) / (Real)(CollapseGhostFrames - CollapseGhostHoldFrames);
			progress = u * u;	// gives way slowly, then falls
		}
		const Real shake = 1.2f * (1.0f - progress * 0.5f);
		Vector3 shudder(GameClientRandomValueReal(-shake, shake), GameClientRandomValueReal(-shake, shake), -g.height * progress);
		const Object *building = TheGameLogic->findObjectByID(g.building);
		Matrix3D inst;
		if (building != nullptr)
			collapseInstanceMatrix(building, shudder, progress, &inst);
		else
		{
			inst.Make_Identity();
			inst.Set_Translation(shudder);
		}
		ghost->setInstanceMatrix(&inst);
		++i;
	}
}

// Called by GameClient::reset: the drawables are gone with the old game.
void resetCollapseGhosts()
{
	s_collapseGhosts.clear();	// lastFrame may stay: an equal frame only skips one update
}

// Most buildings do not collapse (only some civilian high rises have a StructureCollapseUpdate):
// they explode and turn to rubble at once. For them Object::onDie calls this: the dust wall at
// once, the settling cloud after the explosion; civilian ones also get the sinking copy above.
// Not for small things (fences, small defences).
void spawnStructureDeathDust(const Object *building)
{
	static const NameKeyType key = NAMEKEY("StructureCollapseUpdate");
	if (building->findUpdateModule(key) != nullptr)
		return;	// collapses, gets its dust there
	const GeometryInfo& geom = building->getTemplate()->getTemplateGeometryInfo();
	if (max(geom.getMajorRadius(), geom.getMinorRadius()) < 10.0f)
		return;
	const Bool ghost = isCivilianTemplate(building->getTemplate()) && spawnCollapseGhost(building);
	spawnCollapseDust(building, "JGCollapseDustWall", 1.0f);
	spawnCollapseDust(building, "JGCollapseDustSettle", 0.6f, ghost ? CollapseGhostFrames - 15 : 40);
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
static const char *const TheStructureCollapsePhaseNames[] =
{
	"INITIAL",
	"DELAY",
	"BURST",
	"FINAL",

	nullptr
};
static_assert(ARRAY_SIZE(TheStructureCollapsePhaseNames) == SC_PHASE_COUNT + 1, "Incorrect array size");

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
StructureCollapseUpdate::StructureCollapseUpdate( Thing *thing, const ModuleData* moduleData ) : UpdateModule( thing, moduleData )
{
	m_collapseFrame = 0;
	m_collapseState = COLLAPSESTATE_STANDING;
	m_collapseVelocity = 0.0f;
	m_burstFrame = 0;
	m_currentHeight = 0.0f;
	setWakeFrame(getObject(), UPDATE_SLEEP_FOREVER);
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
StructureCollapseUpdate::~StructureCollapseUpdate()
{
}

//-------------------------------------------------------------------------------------------------
static void parseFX( INI* ini, void *instance, void * /*store*/, const void* /*userData*/ )
{
	StructureCollapseUpdateModuleData* self = (StructureCollapseUpdateModuleData*)instance;
	StructureCollapsePhaseType scphase = (StructureCollapsePhaseType)INI::scanIndexList(ini->getNextToken(), TheStructureCollapsePhaseNames);
	for (const char* token = ini->getNextToken(); token; token = ini->getNextTokenOrNull())
	{
		const FXList *fxl = TheFXListStore->findFXList((token));	// could be null! this is OK!
		self->m_fxs[scphase].push_back(fxl);
	}
}

//-------------------------------------------------------------------------------------------------
static void parseOCL( INI* ini, void *instance, void * /*store*/, const void* /*userData*/ )
{
	StructureCollapseUpdateModuleData* self = (StructureCollapseUpdateModuleData*)instance;
	StructureCollapsePhaseType stphase = (StructureCollapsePhaseType)INI::scanIndexList(ini->getNextToken(), TheStructureCollapsePhaseNames);
	for (const char* token = ini->getNextToken(); token; token = ini->getNextTokenOrNull())
	{
		const ObjectCreationList *ocl = TheObjectCreationListStore->findObjectCreationList(token);	// could be null! this is OK!
		self->m_ocls[stphase].push_back(ocl);
	}
}

//-------------------------------------------------------------------------------------------------
/*static*/ void StructureCollapseUpdateModuleData::buildFieldParse(MultiIniFieldParse& p)
{
  UpdateModuleData::buildFieldParse(p);

	static const FieldParse dataFieldParse[] =
	{
		{ "MinCollapseDelay",						INI::parseDurationUnsignedInt,		nullptr, offsetof( StructureCollapseUpdateModuleData, m_minCollapseDelay ) },
		{ "MaxCollapseDelay",						INI::parseDurationUnsignedInt,		nullptr, offsetof( StructureCollapseUpdateModuleData, m_maxCollapseDelay ) },
		{ "MinBurstDelay",							INI::parseDurationUnsignedInt,		nullptr, offsetof( StructureCollapseUpdateModuleData, m_minBurstDelay ) },
		{ "MaxBurstDelay",							INI::parseDurationUnsignedInt,		nullptr, offsetof( StructureCollapseUpdateModuleData, m_maxBurstDelay ) },
		{ "CollapseDamping",						INI::parseReal,										nullptr, offsetof( StructureCollapseUpdateModuleData, m_collapseDamping ) },
		{ "MaxShudder",									INI::parseReal,										nullptr, offsetof( StructureCollapseUpdateModuleData, m_maxShudder ) },
		{ "BigBurstFrequency",					INI::parseInt,										nullptr, offsetof( StructureCollapseUpdateModuleData, m_bigBurstFrequency ) },
		{ "OCL",												parseOCL,													nullptr, 0 },
		{ "FXList",											parseFX,													nullptr, 0 },
		{ nullptr, nullptr, nullptr, 0 }
	};
  p.add(dataFieldParse);
	p.add(DieMuxData::getFieldParse(), offsetof( StructureCollapseUpdateModuleData, m_dieMuxData ));
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
void StructureCollapseUpdate::beginStructureCollapse(const DamageInfo *damageInfo)
{
	const StructureCollapseUpdateModuleData *d = getStructureCollapseUpdateModuleData();


	Object *building = getObject();
	UnsignedInt now = TheGameLogic->getFrame();
	// This has to use a game logic random value since the bursts can spawn debris, and debris is sync'd.
	m_collapseFrame = now + GameLogicRandomValue(d->m_minCollapseDelay, d->m_maxCollapseDelay);

	doPhaseStuff(SCPHASE_INITIAL, building->getPosition());

	m_collapseState = COLLAPSESTATE_WAITINGFORCOLLAPSESTART;
	m_currentHeight = 0.0f;

	setWakeFrame(getObject(), UPDATE_SLEEP_NONE);
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
void StructureCollapseUpdate::onDie( const DamageInfo *damageInfo )
{
	const StructureCollapseUpdateModuleData* d = getStructureCollapseUpdateModuleData();
	if (!d->m_dieMuxData.isDieApplicable(getObject(), damageInfo))
		return;

	AIUpdateInterface *ai = getObject()->getAIUpdateInterface();
	if (ai)
		ai->markAsDead();

	// deselect this object for all players.
	TheGameLogic->deselectObject(getObject(), PLAYERMASK_ALL, TRUE);

	beginStructureCollapse(damageInfo);
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
UpdateSleepTime StructureCollapseUpdate::update()
{
	static const Real COLLAPSE_ACCELERATION_FACTOR = 0.02f;
	const StructureCollapseUpdateModuleData *d = getStructureCollapseUpdateModuleData();

	if (m_collapseState == COLLAPSESTATE_STANDING)
	{
		DEBUG_CRASH(("hmm, what?"));
		return UPDATE_SLEEP_FOREVER;
	}

	// We are in the dramatic pause between when the building has lost all its hit points and
	// when it starts toppling over.
	if (m_collapseState == COLLAPSESTATE_WAITINGFORCOLLAPSESTART)
	{
		UnsignedInt now = TheGameLogic->getFrame();
		Object *building = getObject();

		const Coord3D *currentPosition = building->getPosition();
		Vector3 shudder;
		shudder.Set(GameClientRandomValueReal(-(d->m_maxShudder), d->m_maxShudder), GameClientRandomValueReal(-(d->m_maxShudder), d->m_maxShudder), 0);

		const Matrix3D *instMatrix = building->getDrawable()->getInstanceMatrix();
		Matrix3D newInstMatrix;
		newInstMatrix = *instMatrix;
		newInstMatrix.Set_Translation(shudder);

		building->getDrawable()->setInstanceMatrix(&newInstMatrix);

		if (now >= m_collapseFrame)
		{
			m_collapseState = COLLAPSESTATE_COLLAPSING;
			if (TheGlobalData->m_useCollapseFX)
				spawnCollapseDust(building, "JGCollapseDustWall", 1.0f);
			doPhaseStuff(SCPHASE_BURST, currentPosition);
			// This has to use a game logic random value since the bursts can spawn debris, and debris is sync'd.
			m_burstFrame = now + GameLogicRandomValue(d->m_minBurstDelay, d->m_maxBurstDelay);
		}
	}

	// The building is in the process of falling over.
	if (m_collapseState == COLLAPSESTATE_COLLAPSING)
	{
		Object *building = getObject();
		UnsignedInt now = TheGameLogic->getFrame();
		m_currentHeight -= m_collapseVelocity;
		m_collapseVelocity -= TheGlobalData->m_gravity * (1.0 - d->m_collapseDamping);

		const Coord3D *currentPosition = building->getPosition();
		Vector3 shudder;
		shudder.Set(GameClientRandomValueReal(-(d->m_maxShudder), d->m_maxShudder), GameClientRandomValueReal(-(d->m_maxShudder), d->m_maxShudder), m_currentHeight);
		const Matrix3D *instMatrix = building->getDrawable()->getInstanceMatrix();
		Matrix3D newInstMatrix;
		if (TheGlobalData->m_useCollapseFX)
		{
			const Real height = max(building->getTemplate()->getTemplateGeometryInfo().getMaxHeightAbovePosition(), 1.0f);
			collapseInstanceMatrix(building, shudder, -m_currentHeight / height, &newInstMatrix);
		}
		else
		{
			newInstMatrix = *instMatrix;
			newInstMatrix.Set_Translation(shudder);
		}

		building->getDrawable()->setInstanceMatrix(&newInstMatrix);

		if (now >= m_burstFrame)
		{
			if (GameLogicRandomValue(1, d->m_bigBurstFrequency) == 1)
			{
				doPhaseStuff(SCPHASE_BURST, currentPosition);
			}
			else
			{
				doPhaseStuff(SCPHASE_DELAY, currentPosition);
			}
			// This has to use a game logic random value since the bursts can spawn debris, and debris is sync'd.
			m_burstFrame += GameLogicRandomValue(d->m_minBurstDelay, d->m_maxBurstDelay);
		}

//		if ((m_currentHeight + building->getGeometryInfo().getMaxHeightAbovePosition()) <= 0)
		if ((m_currentHeight + building->getTemplate()->getTemplateGeometryInfo().getMaxHeightAbovePosition()) <= 0)
		{
			m_collapseState = COLLAPSESTATE_DONE;
			if (TheGlobalData->m_useCollapseFX)
				spawnCollapseDust(building, "JGCollapseDustSettle", 0.6f);
			doPhaseStuff(SCPHASE_FINAL, building->getPosition());
			Drawable *drawable = building->getDrawable();

			doCollapseDoneStuff();

			drawable->clearModelConditionState(MODELCONDITION_RUBBLE);
			drawable->setModelConditionState(MODELCONDITION_POST_COLLAPSE);
			building->setOrientation(building->getOrientation());


			// Need to update body particle systems, now
			BodyModuleInterface *body = building->getBodyModule();
			body->updateBodyParticleSystems();


			Vector3 shudder;
			shudder.Set(0, 0, 0);
			const Matrix3D *instMatrix = building->getDrawable()->getInstanceMatrix();
			Matrix3D newInstMatrix;
			newInstMatrix = *instMatrix;
			if (TheGlobalData->m_useCollapseFX)
				newInstMatrix.Make_Identity();	// the rubble stands straight again (D4 lean)
			newInstMatrix.Set_Translation(shudder);
			building->getDrawable()->setInstanceMatrix(&newInstMatrix);

			return UPDATE_SLEEP_FOREVER;
		}
	}

	return UPDATE_SLEEP_NONE;
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
inline Bool inList(Int value, Int count, const Int idxList[])
{
	for (Int j = 0; j < count; ++j)
	{
		if (idxList[j] == value)
			return true;
	}
	return false;
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
static void buildNonDupRandomIndexList(Int range, Int count, Int idxList[])
{
	for (Int i = 0; i < count; ++i)
	{
		Int idx;
		do
		{
			idx = GameLogicRandomValue(0, range-1);
		}
		while (inList(idx, i, idxList));
		idxList[i] = idx;
	}
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
void StructureCollapseUpdate::doPhaseStuff(StructureCollapsePhaseType scphase, const Coord3D *target)
{
	DEBUG_LOG(("Firing phase %d on frame %d", scphase, TheGameLogic->getFrame()));

	const StructureCollapseUpdateModuleData* d = getStructureCollapseUpdateModuleData();
	Int i, idx, count, listSize;
	Int idxList[MAX_IDX];

	listSize = d->m_fxs[scphase].size();
	if (listSize > 0)
	{
		count = d->m_fxCount[scphase];
		buildNonDupRandomIndexList(listSize, count, idxList);
		for (i = 0; i < count; ++i)
		{
			idx = idxList[i];
			const FXVec& v = d->m_fxs[scphase];
			DEBUG_ASSERTCRASH(idx>=0&&idx<v.size(),("bad idx"));
			const FXList* fxl = v[idx];
			FXList::doFXPos(fxl, target);
		}
	}

	listSize = d->m_ocls[scphase].size();
	if (listSize > 0)
	{
		count = d->m_oclCount[scphase];
		buildNonDupRandomIndexList(listSize, count, idxList);
		for (i = 0; i < count; ++i)
		{
			idx = idxList[i];
			const OCLVec& v = d->m_ocls[scphase];
			DEBUG_ASSERTCRASH(idx>=0&&idx<v.size(),("bad idx"));
			const ObjectCreationList* ocl = v[idx];
			ObjectCreationList::create(ocl, getObject(), target, nullptr, getObject()->getOrientation() );
		}
	}
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
void StructureCollapseUpdate::doCollapseDoneStuff()
{
	static NameKeyType key_BoneFXUpdate = NAMEKEY("BoneFXUpdate");
	BoneFXUpdate *bfxu = (BoneFXUpdate *)getObject()->findUpdateModule(key_BoneFXUpdate);
	if (bfxu != nullptr)
	{
		bfxu->stopAllBoneFX();
	}
}

// ------------------------------------------------------------------------------------------------
/** CRC */
// ------------------------------------------------------------------------------------------------
void StructureCollapseUpdate::crc( Xfer *xfer )
{

	// extend base class
	UpdateModule::crc( xfer );

}

// ------------------------------------------------------------------------------------------------
/** Xfer method
	* Version Info:
	* 1: Initial version */
// ------------------------------------------------------------------------------------------------
void StructureCollapseUpdate::xfer( Xfer *xfer )
{

	// version
	XferVersion currentVersion = 1;
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	// extend base class
	UpdateModule::xfer( xfer );

	// collapse frame
	xfer->xferUnsignedInt( &m_collapseFrame );

	// burst frame
	xfer->xferUnsignedInt( &m_burstFrame );

	// collapse state
	xfer->xferUser( &m_collapseState, sizeof( StructureCollapseStateType ) );

	// collapse velocity
	xfer->xferReal( &m_collapseVelocity );

	// current height
	xfer->xferReal( &m_currentHeight );

}

// ------------------------------------------------------------------------------------------------
/** Load post process */
// ------------------------------------------------------------------------------------------------
void StructureCollapseUpdate::loadPostProcess()
{

	// extend base class
	UpdateModule::loadPostProcess();

}
