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

// FILE: FXList.h /////////////////////////////////////////////////////////////////////////////////
// Author: Steven Johnson, December 2001
// Desc:   General Effects Descriptions
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

// INCLUDES ///////////////////////////////////////////////////////////////////////////////////////
#include "Common/GameMemory.h"
#include "Common/NameKeyGenerator.h"
#include "Common/STLTypedefs.h"
#include "GameClient/Color.h"

// FORWARD REFERENCES /////////////////////////////////////////////////////////////////////////////
class FXNugget;
class FXList;
class FXListStore;
class INI;
class Object;
class Matrix3D;

//-------------------------------------------------------------------------------------------------
/**
	An FXNugget encapsulates a particular type of audio/video effect. FXNuggets are virtually
	never used on their own, but rather, as a component of an FXList (see below).

	Important notes:

	-- FXNugget is an ABC; all the implementations are (currently) located in FXList.cpp,
	thought they will probably be spread out more as we add more implementations.

	-- As part of an FXList, an FXNugget is shared between multiple units. The implication is that
	an FXNugget should not require private data storage to do what it needs to do, aside from stuff
	initialized at FXNugget instantiation time (eg, parameters from an INI file). To help
	enforce this, all it's methods are declared 'const'. If you can't implement what you
	need within this framework, please *don't* simply de-const things, because it could lead to very
	strange side-effects. Instead, the system will have to be enhanced to allow for multiple instances
	of each FXNugget.

	-- an individual FXNugget is generally not directly accessible to anyone outside of the
	FXList system; in fact, it could probably be a private class, but isn't, mainly for coding convenience.

	-- Unlike most other game systems, FXNuggets can't be overridden by subsequent INI file
	loads. This isn't really a problem, because all you really need to do to "override" one is to
	specify a different one.
*/
// TheSuperHackers @feature Judgement 18/12/2026 Explosion lights (Grafik B6): what the nuggets of an FXList
// tell about light, gathered once (FXList::prepareExplosionLight).
struct FXLightInfo
{
	Bool hasLightPulse;      ///< the list has its own LightPulse
	Bool hasScorch;          ///< it leaves a scorch mark
	Real scorchRadius;       ///< the biggest of its scorch marks
	Int shake;               ///< strongest View::CameraShakeType of the list, -1 none
	Bool playerColored;      ///< a system of the list takes the colour of the player
	Int additiveSystems;     ///< additive particle systems (fire, flashes)
	Real saturation;         ///< of the most colourful of them
	Real red, green, blue;   ///< its colour, normalised to the brightest channel
};

// TheSuperHackers @feature Judgement 23/12/2026 Effects in the colour of a player: as long as one of these lives,
// what is marked PlayerColored (particle systems, tracers, light pulses) glows in the colour of the object's
// player (EnergyColour.h). Drawing only.
class FXPlayerColour
{
public:
	explicit FXPlayerColour(const Object *object);
	~FXPlayerColour() { s_current = m_before; }

	static const RGBColor *get() { return s_current; }	///< nullptr: no player, the colours of the data

private:
	FXPlayerColour(const FXPlayerColour&);
	FXPlayerColour& operator=(const FXPlayerColour&);

	RGBColor m_colour;
	const RGBColor *m_before;
	static const RGBColor *s_current;
};

class FXNugget : public MemoryPoolObject
{
	MEMORY_POOL_GLUE_ABC(FXNugget)
public:

	FXNugget() { }
	//virtual ~FXNugget() { }

	/**
		The main guts of the system: actually perform the sound and/or video effects
		needed. Note that primary and/or secondary can be null, so you must check for this.
	*/
	virtual void doFXPos(const Coord3D *primary, const Matrix3D* primaryMtx = nullptr, const Real primarySpeed = 0.0f, const Coord3D *secondary = nullptr, const Real overrideRadius = 0.0f) const = 0;

	/**
		the object-based version... by default, just call the location-based implementation.
		Note that primary and/or secondary can be null, so you must check for this.
	*/
	virtual void doFXObj(const Object* primary, const Object* secondary = nullptr) const;

	/// Explosion lights (Grafik B6): add what this nugget means for the list's light. Drawing only.
	virtual void addToLightInfo(FXLightInfo & /*info*/) const { }

private:

};
EMPTY_DTOR(FXNugget)

//-------------------------------------------------------------------------------------------------
/**
	An FXList is a way of encapsulating a particular set of audio/video effect(s).
	Lots of other game systems (eg, DamageFX) use FXLists to abstract AV effects into data files
	(rather than hardcoding them, which would be suboptimal).

	Important notes:

	-- an FXList is specified solely by name, and the only parameters it receives when performing
	its AV effects are a primary (and optional secondary) object position.

	-- There is no inheritance or overriding of FXLists; if you need an FXList that is nearly-but-not-quite
	identical to an existing one, you must simply make an entirely new FXList. Realistically, this shouldn't
	be a problem, since they are pretty simple to specify, and don't consume a lot of memory.

	-- an FXList is shared between multiple units. To help
	enforce this, all it's methods are declared 'const'. If you can't implement the stuff you
	need within this framework, please *don't* simply de-const things, because it could lead to very
	strange side-effects. Instead, the system will have to be enhanced to allow for multiple instances
	of each FXNugget.

	-- Unlike most other game systems, FXList can't be overridden by subsequent INI file
	loads. This isn't really a problem, because all you really need to do to "override" one is to
	specify a different one.
*/
class FXList
{

public:

	FXList();
	virtual ~FXList();

	/**
		Toss the contents.
	*/
	void clear();

	/**
		add a nugget to the list. It belongs to the FXList, who is responsible for freeing it.
	*/
	void addFXNugget(FXNugget *fxn)
	{
		m_nuggets.push_back(fxn);
	}

	/// Explosion lights (Grafik B6): the list's name says detonation, explosion, death or impact.
	void setExplosionName(Bool explosionName) { m_explosionName = explosionName; }
	/// Craters (Grafik B12): the list's name says napalm, molotov or mine disarming: fire or a small pop, no crater.
	void setNoCraterName(Bool noCraterName) { m_noCraterName = noCraterName; }

	/// Muzzle lights (Grafik B9): FALSE when this list already lights up as an explosion (B6); else the
	/// colour of its fire (fire orange when it has none or it is warm or white).
	Bool getMuzzleLightColor(RGBColor *color) const;

	/// inline convenience method to avoid having to check for null.
	inline static void doFXPos(const FXList* fx, const Coord3D *primary, const Matrix3D* primaryMtx = nullptr, const Real primarySpeed = 0.0f, const Coord3D *secondary = nullptr, const Real overrideRadius = 0.0f)
	{
		if (fx) fx->doFXPos(primary, primaryMtx, primarySpeed, secondary, overrideRadius);
	}

	/// inline convenience method to avoid having to check for null.
	inline static void doFXObj(const FXList* fx, const Object* primary, const Object* secondary = nullptr)
	{
		if (fx)
		{
			fx->doFXObj(primary, secondary);

			//if (fx->)				// here we need to cal doFXRicochet, if fx calls for it

		}

	}



protected:


	/**
		The main guts of the system: actually perform the sound and/or video effects
		needed. Note that primary and/or secondary can be null, so you must check for this.
	*/
	void doFXPos(const Coord3D *primary, const Matrix3D* primaryMtx = nullptr, const Real primarySpeed = 0.0f, const Coord3D *secondary = nullptr, const Real overrideRadius = 0.0f) const;

	/**
		the object-based version... by default, just call the location-based implementation.
		Note that primary and/or secondary can be null, so you must check for this.
	*/
	void doFXObj(const Object* primary, const Object* secondary = nullptr) const;

private:

	void prepareExplosionLight() const;
	void doExplosionLight(const Coord3D *pos) const;
	void doExplosionSparks(const Coord3D *pos) const;
	void doCrater(const Coord3D *pos) const;

	typedef std::list< FXNugget* > FXNuggetList;

	FXNuggetList m_nuggets;

	// Explosion lights (Grafik B6), worked out on the first play from the nuggets (they are only read).
	Bool m_explosionName;
	Bool m_noCraterName;
	mutable Real m_craterRadius;    ///< Grafik B12: radius of its crater, 0 none
	mutable Bool m_lightReady;
	mutable Bool m_autoLight;
	mutable Bool m_playerColored;   ///< muzzle light in the colour of the player
	mutable Bool m_sparks;          ///< Grafik B7: throws glowing sparks and leaves embers
	mutable Real m_sparkScale;
	mutable Real m_autoLightRadius;
	mutable UnsignedInt m_autoLightFrames;
	mutable Real m_autoLightRed, m_autoLightGreen, m_autoLightBlue;

};

//-------------------------------------------------------------------------------------------------
/**
	The "store" used to hold all the FXLists in existence.
*/
class FXListStore : public SubsystemInterface
{

public:

	FXListStore();
	virtual ~FXListStore() override;

	virtual void init() override { }
	virtual void reset() override { }
	virtual void update() override { }

	/**
		return the FXList with the given namekey.
		return nullptr if no such FXList exists.
	*/
	const FXList *findFXList( const char* name ) const;

	static void parseFXListDefinition(INI* ini);

private:

	// use the hashing function for Ints.
	typedef std::hash_map< NameKeyType, FXList, rts::hash<NameKeyType>, rts::equal_to<NameKeyType>/**/> FXListMap;

	FXListMap m_fxmap;

};

// EXTERNALS //////////////////////////////////////////////////////////////////////////////////////
extern FXListStore *TheFXListStore;
