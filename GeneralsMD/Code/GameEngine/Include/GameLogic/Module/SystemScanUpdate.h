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


// FILE: SystemScanUpdate.h ///////////////////////////////////////////////////////////////////////////
// Judgement 23/12/2026: the scan of an area (General Mercer: System-Scan). As long as it lasts, its owner and
// his allies see what the enemy buildings in it produce (Drawable::drawScannedProduction).
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameLogic/Module/UpdateModule.h"

class Player;

//-------------------------------------------------------------------------------------------------
class SystemScanUpdateModuleData : public UpdateModuleData
{
public:

	SystemScanUpdateModuleData() : m_scanFrames(20 * LOGICFRAMES_PER_SECOND) { }

	static void buildFieldParse( MultiIniFieldParse& p );

	UnsignedInt m_scanFrames;			///< then the object goes away

};

//-------------------------------------------------------------------------------------------------
/** It reaches as far as the object sees (VisionRange). Clearing the fog and finding what is hidden is done by
	* DynamicShroudClearingRangeUpdate and StealthDetectorUpdate of the same object. */
//-------------------------------------------------------------------------------------------------
class SystemScanUpdate : public UpdateModule
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( SystemScanUpdate, "SystemScanUpdate" )
	MAKE_STANDARD_MODULE_MACRO_WITH_MODULE_DATA( SystemScanUpdate, SystemScanUpdateModuleData )

public:

	SystemScanUpdate( Thing *thing, const ModuleData *moduleData );
	// virtual destructor prototype provided by memory pool declaration

	virtual UpdateSleepTime update() override;

	ObjectID getID() const { return getObject()->getID(); }
	const Coord3D *getMiddle() const { return getObject()->getPosition(); }
	UnsignedInt getStartFrame() const { return m_startFrame; }
	UnsignedInt getEndFrame() const { return m_endFrame; }
	Bool m_extended;							///< RESEARCH_SCAN_TIME is used up
	Real getRadius() const { return getObject()->getVisionRange(); }
	Color getColour() const { return getObject()->getIndicatorColor(); }	///< of its player

	/// Does he see it? The owner and his allies.
	Bool isFor( const Player *viewer ) const;

	/// Only for the drawing: the scans there are now, in no order the logic may rely on.
	static const std::vector<const SystemScanUpdate *>& getScans() { return s_scans; }
	static Bool isScannedFor( const Object *obj, const Player *viewer );

private:

	UnsignedInt m_startFrame;
	UnsignedInt m_endFrame;

	static std::vector<const SystemScanUpdate *> s_scans;

};
