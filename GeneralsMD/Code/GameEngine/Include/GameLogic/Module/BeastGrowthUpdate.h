// FILE: BeastGrowthUpdate.h ////////////////////////////////////////////////////////////////////////
// Judgement 29/12/2026: a beast of Genesis eats the soldiers it kills and heals from that. It grows
// with every rank, and the alpha beast (heroic) roars: its own beasts nearby attack faster for a
// while and enemy soldiers run away.
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameLogic/Module/UpdateModule.h"

class FXList;

//-------------------------------------------------------------------------------------------------
class BeastGrowthUpdateModuleData : public UpdateModuleData
{
public:

	BeastGrowthUpdateModuleData();

	static void buildFieldParse( MultiIniFieldParse& p );

	Real m_growthPerLevel;				///< part of its size it gains with every rank
	Real m_healPerSoldier;				///< part of its health it gains from a soldier it killed
	const FXList *m_eatFX;
	Real m_roarRadius;						///< 0: this one never roars
	UnsignedInt m_roarDelay;			///< frames from roar to roar
	UnsignedInt m_roarDuration;		///< frames the others attack faster
	Real m_fleeDistance;					///< how far enemy soldiers run
	const FXList *m_roarFX;

};

//-------------------------------------------------------------------------------------------------
class BeastGrowthUpdate : public UpdateModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( BeastGrowthUpdate, "BeastGrowthUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( BeastGrowthUpdate, BeastGrowthUpdateModuleData )

public:

	BeastGrowthUpdate( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual UpdateSleepTime update() override;

	void onKill( const Object *victim );

protected:

	Real getWantedScale() const;
	Bool roar();

	UnsignedInt m_nextRoarFrame;

};
