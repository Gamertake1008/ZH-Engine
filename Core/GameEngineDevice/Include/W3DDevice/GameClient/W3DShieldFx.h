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

// FILE: W3DShieldFx.h ////////////////////////////////////////////////////////////////////////////

#pragma once

#include "GameClient/ShieldEffects.h"
#include "Lib/BaseType.h"
#include "Common/GameType.h"
#include "WWMath/matrix3d.h"

#include <vector>

class RenderInfoClass;
class DX8IndexBufferClass;

/** Draws the hits on energy shields: for a moment a bent wall of honeycombs in front of the unit, whatever
	* side the hit came from. The picture on it comes from Shaders/Shield.hlsl. */
class W3DShieldFx final : public ShieldEffects
{
public:
	W3DShieldFx();
	virtual ~W3DShieldFx() override;

	virtual void init() override;
	virtual void reset() override;
	virtual void ReleaseResources() override;
	virtual void ReAcquireResources() override;

	virtual void reportHit( const Object *obj, const Object *attacker, Real strength ) override;
	virtual void reportBreak( const Object *obj, const Object *attacker ) override;
	virtual void reportCollapse( const Object *obj ) override;

	void render( RenderInfoClass &rinfo );

private:
	enum Kind CPP_11(: Int) { KIND_HIT, KIND_BREAK, KIND_COLLAPSE };

	struct Effect
	{
		ObjectID object;
		Kind kind;
		UnsignedInt startFrame;	///< logic frame, the age goes by the game's time: it stands still in a pause
		Real strength;					///< 0..1
		Real colour;						///< of its player, packed (EnergyColour.h)
		Bool newest;						///< the last hit of this object: only it draws the whole wall
		Bool heard;							///< had a sound: not every bullet of a machine gun has one
		Real reach;							///< of the wall in front of the object's middle
		Real halfWidth;
		Real height;
		Real foot;							///< its lower edge above the object's position
		Real hitAcross;					///< where the hit landed: -1..1 across the wall
		Real hitUp;							///< 0..1 from its foot to its top
		Matrix3D transform;			///< the object's, kept for when the object is gone
	};

	Bool isSeen( const Object *obj ) const;
	void add( const Object *obj, const Object *attacker, Kind kind, Real strength );

	std::vector<Effect> m_effects;
	DX8IndexBufferClass *m_indices;
};
