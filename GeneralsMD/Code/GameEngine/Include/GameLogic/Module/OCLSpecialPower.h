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

// FILE: OCLSpecialPower.h ////////////////////////////////////////////////////////////////////////
// Author: Colin Day, April 2002
// Desc:   Special powers that are driven by object creation lists
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

// USER INCLUDES //////////////////////////////////////////////////////////////////////////////////
#include "GameLogic/Module/SpecialPowerModule.h"
#include "Common/Science.h"

// FORWARD REFERENCES /////////////////////////////////////////////////////////////////////////////
class ObjectCreationList;

enum OCLCreateLocType CPP_11(: Int)
{
	CREATE_AT_EDGE_NEAR_SOURCE,
	CREATE_AT_EDGE_NEAR_TARGET,
	CREATE_AT_LOCATION,
	USE_OWNER_OBJECT,
	CREATE_ABOVE_LOCATION,
	CREATE_AT_EDGE_FARTHEST_FROM_TARGET,

	OCL_CREATE_LOC_COUNT
};

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
class OCLSpecialPowerModuleData : public SpecialPowerModuleData
{

public:

	struct Upgrades
	{
		ScienceType									m_science;
		const ObjectCreationList*		m_ocl;

		Upgrades() : m_science(SCIENCE_INVALID), m_ocl(nullptr)
		{
		}
	};

	std::vector<Upgrades>			m_upgradeOCL;
	const ObjectCreationList*	m_defaultOCL;
	OCLCreateLocType					m_createLoc;
	Bool											m_isOCLAdjustPositionToPassable; ///< Adjust target to nearest Passable cell

	//We need to know what the final product is going to be for script placement calculations
	//for construction sites like the sneak attack.
	AsciiString				m_referenceThingName;

	// TheSuperHackers @feature Kollege 16/12/2026 MIRV: MirvTargets extra warheads with MirvOCL, each at a target the
	// player clicks after the main target (or picked automatically), at most MirvRadius from the main target.
	Int												m_mirvTargets;
	Real											m_mirvRadius;
	const ObjectCreationList*	m_mirvOCL;
	Real											m_mirvMarkRadius;	///< size of the aiming circle of an extra target (its blast), 0 = 0.47 x RadiusCursorRadius
	AsciiString								m_strikeObject;		///< TheSuperHackers @feature Kollege 23/12/2026 no OCL: this object (StrikePathUpdate) travels from the first clicked point to the second (MirvTargets = 1, at most MirvRadius apart)
	std::vector< std::pair<ScienceType, AsciiString> >	m_upgradeStrike;	///< Judgement 25/12/2026: with this science that object, the first one that fits
	Int												m_strikeLines;		///< so many lines side by side
	Real											m_strikeSpacing;
	UnsignedInt								m_strikeDelay;		///< each one starts so much later
	Bool											m_driveToTarget;	///< TheSuperHackers @feature Kollege 23/12/2026 what the OCL creates (at the edge of the map) drives to the target and attacks on its way
	Bool											m_mirvSplit;			///< TheSuperHackers @feature Haupt-PC 17/12/2026: no MirvOCL; the main missile carries the extra targets and splits above its target (NeutronMissileUpdate SplitWarhead)

	OCLSpecialPowerModuleData();
	static void buildFieldParse(MultiIniFieldParse& p);

};

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
class OCLSpecialPower : public SpecialPowerModule
{

	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( OCLSpecialPower, "OCLSpecialPower" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( OCLSpecialPower, OCLSpecialPowerModuleData )

public:

	OCLSpecialPower( Thing *thing, const ModuleData* moduleData );
	// virtual destructor prototype provided by memory pool object

	virtual void doSpecialPower( UnsignedInt commandOptions ) override;
	virtual void doSpecialPowerAtObject( Object *obj, UnsignedInt commandOptions ) override;
	virtual void doSpecialPowerAtLocation( const Coord3D *loc, Real angle, UnsignedInt commandOptions ) override;

	//If the special power launches a construction site, we need to know the final product for placement purposes.
	virtual const ThingTemplate* getReferenceThingTemplate() const override;

	virtual Int getExtraTargetCount() const override;
	virtual Real getExtraTargetRadius() const override;
	virtual Real getExtraTargetMarkRadius() const override;
	virtual void getStrikeLines( const Coord3D &first, const Coord3D &second, std::vector<Coord3D>& ends ) const override;

	/// The extra targets of the special power message being executed (set by GameLogic around the call).
	static void setPendingExtraTargets( const Coord3D *targets, Int count );

protected:

	const ObjectCreationList* findOCL() const;
	void createOCLAt( const ObjectCreationList *ocl, const Coord3D &targetCoord, Real angle );
	void pickExtraTargets( const Coord3D &main, std::vector<Coord3D> &targets ) const;
};
