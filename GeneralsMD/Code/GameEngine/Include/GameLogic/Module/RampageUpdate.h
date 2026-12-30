// FILE: RampageUpdate.h ////////////////////////////////////////////////////////////////////////
// Judgement 29/12/2026: the Behemoth of Genesis digs its way out of the ground (UNPACKING), then it
// attacks whatever enemy is closest, on its own, and after a while it digs itself in again (PACKING).
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameLogic/Module/UpdateModule.h"

class FXList;

//-------------------------------------------------------------------------------------------------
class RampageUpdateModuleData : public UpdateModuleData
{
public:

	RampageUpdateModuleData();

	static void buildFieldParse( MultiIniFieldParse& p );

	UnsignedInt m_emergeFrames;		///< it digs its way out, nobody can move it
	UnsignedInt m_rampageFrames;	///< how long it rages
	UnsignedInt m_burrowFrames;		///< it digs itself in
	Real m_range;									///< how far it looks for a victim
	const FXList *m_digFX;				///< again and again while it digs
	UnsignedInt m_digFXFrames;
	const FXList *m_emergeFX;			///< the moment it stands

};

//-------------------------------------------------------------------------------------------------
class RampageUpdate : public UpdateModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( RampageUpdate, "RampageUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( RampageUpdate, RampageUpdateModuleData )

public:

	RampageUpdate( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual UpdateSleepTime update() override;
	virtual DisabledMaskType getDisabledTypesToProcess() const override { return MAKE_DISABLED_MASK( DISABLED_HELD ); }

protected:

	enum State CPP_11(: Int)
	{
		STATE_EMERGE,
		STATE_RAMPAGE,
		STATE_BURROW
	};
	void setState( State state );
	void attackClosest();

	State m_state;
	UnsignedInt m_stateFrame;
	ObjectID m_victimID;

};
