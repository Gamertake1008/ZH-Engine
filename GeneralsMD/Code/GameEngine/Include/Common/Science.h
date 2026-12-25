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

// FILE: Science.h ////////////////////////////////////////////////////////////////////////////////
// Author: Steven Johnson, Colin Day November 2001
// Desc:   Science descriptions
///////////////////////////////////////////////////////////////////////////////////////////////////

#pragma once

// INCLUDES ///////////////////////////////////////////////////////////////////////////////////////
#include "Common/Overridable.h"
#include "Common/KindOf.h"
#include "Common/NameKeyGenerator.h"
#include "Common/UnicodeString.h"

class Player;

//-------------------------------------------------------------------------------------------------
enum ScienceType CPP_11(: Int)
{
	SCIENCE_INVALID = -1
};

//-------------------------------------------------------------------------------------------------
typedef std::vector<ScienceType> ScienceVec;

//-------------------------------------------------------------------------------------------------
// Judgement: research. Players of a side with a ResearchTree get their points from milestones instead of ranks
// and spend them in a tree of sciences. All of it is data: without a ResearchTree nothing changes. A science of the
// ranks can have a ResearchEffect as well; only what comes every second (passive income, heal) needs a tree.
enum ResearchEffectType CPP_11(: Int)
{
	RESEARCH_INCOME,				///< more money from every delivery (percent)
	RESEARCH_PASSIVE_INCOME,		///< money every 10 seconds (dollars)
	RESEARCH_COST,					///< cheaper objects (percent)
	RESEARCH_BUILD_TIME,			///< objects are built faster (percent)
	RESEARCH_UPGRADE_COST,			///< cheaper upgrades (percent)
	RESEARCH_DAMAGE,				///< more weapon damage (percent)
	RESEARCH_RANGE,					///< more weapon range (percent)
	RESEARCH_RATE_OF_FIRE,			///< faster fire (percent)
	RESEARCH_ARMOR,					///< less damage taken (percent)
	RESEARCH_HEAL,					///< self repair every second (percent of the maximum health)
	RESEARCH_VETERAN,				///< new units start as veterans (1) or elites (2)
	RESEARCH_SALVAGE_RADAR,			///< salvage crates show up on the radar
	RESEARCH_POINT_SPEED,			///< the points that come by themselves come faster (percent)
	RESEARCH_SHIELD,				///< stronger energy shields (percent)
	RESEARCH_SHIELD_RECHARGE,		///< energy shields recharge faster (percent)
	RESEARCH_PIERCE,				///< railguns go through so many targets more
	RESEARCH_DAMAGE_STRUCTURE,		///< more weapon damage to structures (percent)
	RESEARCH_KILL_HEAL,				///< whoever kills an enemy is repaired (percent of the maximum health)
	RESEARCH_SHIELD_BUILT_IN,		///< new units come with their shield (1)
	RESEARCH_SHIELD_RESERVE,		///< energy shields hold on without power (seconds)
	RESEARCH_SHIELD_EMP,			///< an EMP leaves this part of an energy shield (percent)
	RESEARCH_SHIELD_DELAY,			///< energy shields begin to recharge earlier (percent)
	RESEARCH_SHIELD_BURST,			///< a shield that breaks fires ShieldBurstWeapon of its body (1)
	RESEARCH_STEALTH_DELAY,			///< goes back into stealth earlier (percent)
	RESEARCH_DOME_TIME,				///< a called dome stands longer (seconds)
	RESEARCH_LATCH_TIME,			///< what clings to a vehicle paralyses it longer (seconds)
	RESEARCH_TAKEOVER_TIME,			///< what is taken over stays longer (seconds)
	RESEARCH_TAKEOVER_TARGETS,		///< the virus takes so many vehicles more
	RESEARCH_POWER_INCOME,			///< more money from spare power (percent)
	RESEARCH_SCAN_TIME,				///< a system scan lasts longer (seconds)
	RESEARCH_BOUNTY,				///< money for every enemy destroyed (percent of its price)
	RESEARCH_REBUILD_COST,			///< structures the enemy destroyed are cheaper to build again (percent)
	RESEARCH_STOMP,					///< StompUpdate shakes the ground (1)
	RESEARCH_EFFECT_COUNT
};

struct ResearchEffect
{
	ResearchEffectType	m_type;
	Real				m_value;
	KindOfMaskType		m_kindOf;		///< any of these; empty means everything
	KindOfMaskType		m_kindOfNot;	///< none of these
	std::vector<AsciiString>	m_names;	///< "Only:Name": these objects or upgrades and nothing else
};

typedef std::vector<ResearchEffect> ResearchEffectVec;

enum ResearchMilestoneType CPP_11(: Int)
{
	MILESTONE_MONEY_EARNED,
	MILESTONE_UNITS_DESTROYED,
	MILESTONE_BUILDINGS_DESTROYED,
	MILESTONE_UNITS_BUILT,
	MILESTONE_BUILDINGS_CAPTURED,
	MILESTONE_OWNS,						///< owns a finished object of the kind
	MILESTONE_TYPE_COUNT
};

struct ResearchMilestone
{
	ResearchMilestoneType	m_type;
	Int						m_count;
	Int						m_points;
	KindOfMaskType			m_kindOf;	///< for MILESTONE_OWNS
	AsciiString				m_label;
};

enum { MAX_RESEARCH_MILESTONES = 64, MAX_RESEARCH_PAGES = 4 };

struct ResearchTree
{
	AsciiString						m_name;
	std::vector<AsciiString>		m_sides;
	Int								m_startPoints;
	Int								m_pointInterval;	///< seconds until a point comes by itself, 0 = never
	ScienceVec						m_grantedSciences;	///< for players with research
	ScienceVec						m_fallbackSciences;	///< in campaign and challenge, where the ranks stay
	std::vector<ResearchMilestone>	m_milestones;
	AsciiString						m_background;
	AsciiString						m_iconPrefix;		///< of the images <prefix>Punkt, <prefix>Haken and <prefix>Doktrin-1..3
	RGBColor						m_barColor;			///< of the bars above and below the tree
	RGBColor						m_frameColor;		///< of lines and frames
	ResearchTree() : m_startPoints(0), m_pointInterval(0), m_iconPrefix("JGF")
	{
		m_barColor.setFromInt(0x15110B);
		m_frameColor.setFromInt(0x8E6D38);
	}
};

struct ScienceResearch
{
	Int						m_page;				///< 0 = start page, 1..3 = doctrines, -1 = not a research science
	Int						m_column;
	Int						m_row;
	Bool					m_isFree;
	Int						m_pointsSpentRequired;
	std::vector<AsciiString>	m_sides;		///< empty: every side of the tree
	AsciiString				m_tree;
	ScienceVec				m_excludes;
	ScienceVec				m_grantsSciences;
	std::vector<AsciiString>	m_grantsUpgrades;
	ResearchEffectVec		m_effects;
	AsciiString				m_image;
	ScienceResearch() : m_page(-1), m_column(0), m_row(0), m_isFree(FALSE), m_pointsSpentRequired(0) { }
};

class ScienceInfo : public Overridable
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE( ScienceInfo, "ScienceInfo"  )

	friend class ScienceStore;

private:
	ScienceType						m_science;
	UnicodeString					m_name;
	UnicodeString					m_description;
	ScienceVec						m_rootSciences;			// this is calced at runtime, NOT read from INI
	ScienceVec						m_prereqSciences;
	Int										m_sciencePurchasePointCost;
	Bool									m_grantable;
	ScienceResearch				m_research;

	ScienceInfo() :
		m_science(SCIENCE_INVALID),
		m_sciencePurchasePointCost(0),	// 0 means "cannot be purchased"
		m_grantable(true)
	{
	}

	void addRootSciences(ScienceVec& v) const;
};
EMPTY_DTOR(ScienceInfo);

//-------------------------------------------------------------------------------------------------
class ScienceStore : public SubsystemInterface
{
	friend class ScienceInfo;

public:
	virtual ~ScienceStore() override;

	virtual void init() override;
	virtual void reset() override;
	virtual void update() override { }

	Bool isValidScience(ScienceType st) const;

	Bool isScienceGrantable(ScienceType st) const;

	Bool getNameAndDescription(ScienceType st, UnicodeString& name, UnicodeString& description) const;

	Bool playerHasPrereqsForScience(const Player* player, ScienceType st) const;

	/**
		this is a subtle call, and should ALMOST NEVER be called by external code...
		this is used to determine if you have the "root" requirements for a given science,
		and thus could *potentially* obtain it if you got extra prereqs.

		Generally, you should call getPurchasableSciences() instead of this!
	*/
	Bool playerHasRootPrereqsForScience(const Player* player, ScienceType st) const;

	Int getSciencePurchaseCost(ScienceType science) const;

	const ScienceResearch* getResearch(ScienceType science) const;	///< null if this is not a research science
	const ResearchEffectVec* getEffects(ScienceType science) const;	///< of any science, null if it does not exist
	const ScienceVec* getSciencePrereqs(ScienceType science) const;
	const ResearchTree* findResearchTree(const AsciiString& side) const;	///< null if the side has none
	void getResearchSciences(const ResearchTree* tree, const AsciiString& side, ScienceVec& sciences) const;
	static void friend_parseResearchTreeDefinition(INI* ini);

	ScienceType getScienceFromInternalName(const AsciiString& name) const;
	AsciiString getInternalNameForScience(ScienceType science) const;

	/** return a list of the sciences the given player can purchase now, and a list he might be able to purchase in the future,
		but currently lacks prereqs or points for. (either might be an empty list) */
	void getPurchasableSciences(const Player* player, ScienceVec& purchasable, ScienceVec& potentiallyPurchasable) const;

	// this is intended ONLY for use by INI::scanScience.
	// Don't use it anywhere else. In particular, never, ever, ever
	// call this with a hardcoded science name. (srj)
	ScienceType friend_lookupScience(const char* scienceName) const;
	static void friend_parseScienceDefinition(INI* ini);

	// return a vector of all the currently-known science names
	// NOTE: this is really only for use by WorldBuilder! Please
	// do not use it in RTS!
	std::vector<AsciiString> friend_getScienceNames() const;


private:

	const ScienceInfo* findScienceInfo(ScienceType st) const;

	typedef std::vector<ScienceInfo*> ScienceInfoVec;
	ScienceInfoVec m_sciences;
	std::list<ResearchTree> m_researchTrees;
};

extern ScienceStore* TheScienceStore;
