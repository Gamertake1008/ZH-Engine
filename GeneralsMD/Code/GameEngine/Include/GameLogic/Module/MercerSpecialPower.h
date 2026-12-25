// FILE: MercerSpecialPower.h /////////////////////////////////////////////////////////////////////
// Judgement 25/12/2026: the powers of General Mercer's research that nothing else can do: charge the
// shields of an area, call units home, shut enemy structures down, harden all his own structures, put
// out the radar of an enemy, drop a turret from the sky (only where it may stand).
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameLogic/Module/SpecialPowerModule.h"

class FXList;
class Object;
class ObjectCreationList;

enum MercerAction CPP_11(: Int)
{
	MERCER_CHARGE_SHIELDS,		///< Value: this part of the full strength
	MERCER_RECALL,						///< Value: so many units
	MERCER_SHUTDOWN,					///< Value: seconds
	MERCER_FORTRESS,					///< Value: so much less damage, for Duration
	MERCER_RADIO_SILENCE,			///< Value: seconds
	MERCER_TURRET,						///< OCL at the place, ReferenceObject has to fit there

	MERCER_ACTION_COUNT
};

//-------------------------------------------------------------------------------------------------
class MercerSpecialPowerModuleData : public SpecialPowerModuleData
{
public:

	/// Level = <science or NONE> <value> <radius>: the last one the player has counts.
	struct Level
	{
		ScienceType science;
		Real value;
		Real radius;
	};

	MercerSpecialPowerModuleData();

	static void buildFieldParse( MultiIniFieldParse& p );

	Int m_action;
	std::vector<Level> m_levels;
	UnsignedInt m_frames;
	const FXList *m_fx;							///< once, at the place
	const FXList *m_targetFX;				///< at every object it works on
	const ObjectCreationList *m_ocl;
	AsciiString m_referenceName;

};

//-------------------------------------------------------------------------------------------------
class MercerSpecialPower : public SpecialPowerModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( MercerSpecialPower, "MercerSpecialPower" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( MercerSpecialPower, MercerSpecialPowerModuleData )

public:

	MercerSpecialPower( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool object

	virtual void doSpecialPower( UnsignedInt commandOptions ) override;
	virtual void doSpecialPowerAtObject( Object *obj, UnsignedInt commandOptions ) override;
	virtual void doSpecialPowerAtLocation( const Coord3D *loc, Real angle, UnsignedInt commandOptions ) override;
	virtual Bool isLocationAllowed( const Coord3D *loc ) const override;
	virtual const ThingTemplate* getReferenceThingTemplate() const override;

private:

	const MercerSpecialPowerModuleData::Level& getLevel() const;
	Bool isTarget( const Object *obj ) const;
	void findTargets( const Coord3D *loc, std::vector<Object *>& targets ) const;
	void callHome( Object *obj ) const;

};
