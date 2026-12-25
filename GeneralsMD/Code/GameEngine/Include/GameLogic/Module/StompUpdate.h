// FILE: StompUpdate.h ////////////////////////////////////////////////////////////////////////////
// Judgement 25/12/2026: a walker fires a weapon at its own feet while it walks, once its owner has
// researched that (RESEARCH_STOMP, General Mercer: Bebenschritt).
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameLogic/Module/UpdateModule.h"

class WeaponTemplate;

//-------------------------------------------------------------------------------------------------
class StompUpdateModuleData : public UpdateModuleData
{
public:

	StompUpdateModuleData();

	static void buildFieldParse( MultiIniFieldParse& p );

	const WeaponTemplate *m_weapon;
	UnsignedInt m_delay;					///< frames from step to step

};

//-------------------------------------------------------------------------------------------------
class StompUpdate : public UpdateModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( StompUpdate, "StompUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( StompUpdate, StompUpdateModuleData )

public:

	StompUpdate( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual UpdateSleepTime update() override;

};
