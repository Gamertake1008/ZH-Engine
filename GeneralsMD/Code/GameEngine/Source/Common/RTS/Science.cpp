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

// FILE: Science.cpp /////////////////////////////////////////////////////////
// Created:   Steven Johnson, October 2001
// Desc:      @todo
//-----------------------------------------------------------------------------

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/INI.h"
#include "Common/Player.h"
#include "Common/Science.h"

ScienceStore* TheScienceStore = nullptr;


//-----------------------------------------------------------------------------
void ScienceStore::init()
{
	DEBUG_ASSERTCRASH(m_sciences.empty(), ("Hmm"));
	m_sciences.clear();
}

//-----------------------------------------------------------------------------
ScienceStore::~ScienceStore()
{
	// nope.
	//m_sciences.clear();

	// go through all sciences and delete any overrides
	for (ScienceInfoVec::iterator it = m_sciences.begin(); it != m_sciences.end(); /*++it*/)
	{
		ScienceInfo* si = *it;
		++it;
		deleteInstance(si);
	}
}

//-----------------------------------------------------------------------------
void ScienceStore::reset()
{
	// nope.
	//m_sciences.clear();

	// go through all sciences and delete any overrides
	for (ScienceInfoVec::iterator it = m_sciences.begin(); it != m_sciences.end(); /*++it*/)
	{
		ScienceInfo* si = *it;
		Overridable* temp = si->deleteOverrides();
		if (!temp)
		{
			it = m_sciences.erase(it);
		}
		else
		{
			++it;
		}
	}
}

//-----------------------------------------------------------------------------
ScienceType ScienceStore::getScienceFromInternalName(const AsciiString& name) const
{
	if (name.isEmpty())
		return SCIENCE_INVALID;
	NameKeyType nkt = TheNameKeyGenerator->nameToKey(name);
	ScienceType st = (ScienceType)nkt;
	return st;
}

//-----------------------------------------------------------------------------
AsciiString ScienceStore::getInternalNameForScience(ScienceType science) const
{
	if (science == SCIENCE_INVALID)
		return AsciiString::TheEmptyString;
	NameKeyType nk = (NameKeyType)(science);
	return TheNameKeyGenerator->keyToName(nk);
}

//-----------------------------------------------------------------------------
// return a vector of all the currently-known science names
// NOTE: this is really only for use by WorldBuilder! Please
// do not use it in RTS!
std::vector<AsciiString> ScienceStore::friend_getScienceNames() const
{
	std::vector<AsciiString> v;
	for (ScienceInfoVec::const_iterator it = m_sciences.begin(); it != m_sciences.end(); ++it)
	{
		const ScienceInfo* si = (const ScienceInfo*)(*it)->getFinalOverride();
		NameKeyType nk = (NameKeyType)(si->m_science);
		v.push_back(TheNameKeyGenerator->keyToName(nk));
	}
	return v;
}

//-----------------------------------------------------------------------------
void ScienceInfo::addRootSciences(ScienceVec& v) const
{
	if (m_prereqSciences.empty())
	{
		// we're a root. add ourselves.
		if (std::find(v.begin(), v.end(), m_science) == v.end())
			v.push_back(m_science);
	}
	else
	{
		// we're not a root. add the roots of all our prereqs.
		for (ScienceVec::const_iterator it = m_prereqSciences.begin(); it != m_prereqSciences.end(); ++it)
		{
			const ScienceInfo* si = TheScienceStore->findScienceInfo(*it);
			if (si)
				si->addRootSciences(v);
		}
	}
}

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
const ScienceInfo* ScienceStore::findScienceInfo(ScienceType st) const
{
	for (ScienceInfoVec::const_iterator it = m_sciences.begin(); it != m_sciences.end(); ++it)
	{
		const ScienceInfo* si = (const ScienceInfo*)(*it)->getFinalOverride();
		if (si->m_science == st)
		{
			return si;
		}
	}
	return nullptr;
}

//-----------------------------------------------------------------------------
static Int findName(const char* token, const char* const* names, Int count)
{
	for (Int i = 0; i < count; ++i)
		if (stricmp(token, names[i]) == 0)
			return i;

	DEBUG_CRASH(("Research: unknown name %s", token));
	throw INI_INVALID_DATA;
}

//-----------------------------------------------------------------------------
/** The rest of the line: KINDOF names, "-NAME" excludes, "Only:Name" is one object or upgrade. */
static void parseResearchKinds(INI* ini, KindOfMaskType& kindOf, KindOfMaskType* kindOfNot, std::vector<AsciiString>* names = nullptr)
{
	for (const char* token = ini->getNextTokenOrNull(); token; token = ini->getNextTokenOrNull())
	{
		if (names && strncmp(token, "Only:", 5) == 0)
		{
			names->push_back(token + 5);
			continue;
		}
		const Bool exclude = *token == '-' && kindOfNot != nullptr;
		const Int bit = KindOfMaskType::getSingleBitFromName(exclude ? token + 1 : token);
		if (bit < 0)
		{
			DEBUG_CRASH(("Research: unknown KindOf %s", token));
			throw INI_INVALID_DATA;
		}
		if (exclude)
			kindOfNot->set(bit);
		else
			kindOf.set(bit);
	}
}

//-----------------------------------------------------------------------------
/** Like INI::parseScienceVector, but the sciences may be defined further down: doctrines exclude each other. */
static void parseScienceForwardVector(INI* ini, void* /*instance*/, void* store, const void* /*userData*/)
{
	ScienceVec* sciences = (ScienceVec*)store;
	sciences->clear();
	for (const char* token = ini->getNextTokenOrNull(); token; token = ini->getNextTokenOrNull())
		sciences->push_back(TheScienceStore->getScienceFromInternalName(token));
}

//-----------------------------------------------------------------------------
/** ResearchEffect = <type> <value> [KindOf ...] [-KindOf ...] */
static void parseResearchEffect(INI* ini, void* /*instance*/, void* store, const void* /*userData*/)
{
	static const char* const names[RESEARCH_EFFECT_COUNT] =
	{
		"INCOME", "PASSIVE_INCOME", "COST", "BUILD_TIME", "UPGRADE_COST", "DAMAGE", "RANGE", "RATE_OF_FIRE", "ARMOR", "HEAL",
		"VETERAN", "SALVAGE_RADAR", "POINT_SPEED", "SHIELD", "SHIELD_RECHARGE",
		"PIERCE", "DAMAGE_STRUCTURE", "KILL_HEAL", "SHIELD_BUILT_IN", "SHIELD_RESERVE", "SHIELD_EMP", "SHIELD_DELAY", "SHIELD_BURST",
		"STEALTH_DELAY", "DOME_TIME", "LATCH_TIME", "TAKEOVER_TIME", "TAKEOVER_TARGETS", "POWER_INCOME", "SCAN_TIME", "BOUNTY",
		"REBUILD_COST", "STOMP"
	};
	ResearchEffect effect;
	effect.m_type = (ResearchEffectType)findName(ini->getNextToken(), names, RESEARCH_EFFECT_COUNT);
	const char* value = ini->getNextToken();
	effect.m_value = strchr(value, '%') ? INI::scanPercentToReal(value) : INI::scanReal(value);
	parseResearchKinds(ini, effect.m_kindOf, &effect.m_kindOfNot, &effect.m_names);
	((ResearchEffectVec*)store)->push_back(effect);
}

//-----------------------------------------------------------------------------
/** Milestone = <type> <count> <points> <label> [KindOf ...] */
static void parseResearchMilestone(INI* ini, void* /*instance*/, void* store, const void* /*userData*/)
{
	static const char* const names[MILESTONE_TYPE_COUNT] =
	{
		"MONEY_EARNED", "UNITS_DESTROYED", "BUILDINGS_DESTROYED", "UNITS_BUILT", "BUILDINGS_CAPTURED", "OWNS"
	};
	ResearchMilestone milestone;
	milestone.m_type = (ResearchMilestoneType)findName(ini->getNextToken(), names, MILESTONE_TYPE_COUNT);
	milestone.m_count = INI::scanInt(ini->getNextToken());
	milestone.m_points = INI::scanInt(ini->getNextToken());
	milestone.m_label = ini->getNextToken();
	parseResearchKinds(ini, milestone.m_kindOf, nullptr);
	std::vector<ResearchMilestone>* milestones = (std::vector<ResearchMilestone>*)store;
	if (milestones->size() >= MAX_RESEARCH_MILESTONES)
		throw INI_INVALID_DATA;
	milestones->push_back(milestone);
}

//-----------------------------------------------------------------------------
/*static*/ void ScienceStore::friend_parseResearchTreeDefinition( INI* ini )
{
	static const FieldParse myFieldParse[] =
	{
		{ "Sides", INI::parseAsciiStringVector, nullptr, offsetof( ResearchTree, m_sides ) },
		{ "StartPoints", INI::parseInt, nullptr, offsetof( ResearchTree, m_startPoints ) },
		{ "PointInterval", INI::parseInt, nullptr, offsetof( ResearchTree, m_pointInterval ) },
		{ "GrantedSciences", INI::parseScienceVector, nullptr, offsetof( ResearchTree, m_grantedSciences ) },
		{ "FallbackSciences", INI::parseScienceVector, nullptr, offsetof( ResearchTree, m_fallbackSciences ) },
		{ "Milestone", parseResearchMilestone, nullptr, offsetof( ResearchTree, m_milestones ) },
		{ "Background", INI::parseAsciiString, nullptr, offsetof( ResearchTree, m_background ) },
		{ "IconPrefix", INI::parseAsciiString, nullptr, offsetof( ResearchTree, m_iconPrefix ) },
		{ "BarColor", INI::parseRGBColor, nullptr, offsetof( ResearchTree, m_barColor ) },
		{ "FrameColor", INI::parseRGBColor, nullptr, offsetof( ResearchTree, m_frameColor ) },
		{ nullptr, nullptr, nullptr, 0 }
	};
	ResearchTree tree;
	tree.m_name = ini->getNextToken();
	ini->initFromINI(&tree, myFieldParse);
	if (TheScienceStore)
		TheScienceStore->m_researchTrees.push_back(tree);
}

//-----------------------------------------------------------------------------
const ScienceResearch* ScienceStore::getResearch(ScienceType st) const
{
	const ScienceInfo* si = findScienceInfo(st);
	return si && si->m_research.m_page >= 0 ? &si->m_research : nullptr;
}

//-----------------------------------------------------------------------------
const ResearchEffectVec* ScienceStore::getEffects(ScienceType st) const
{
	const ScienceInfo* si = findScienceInfo(st);
	return si ? &si->m_research.m_effects : nullptr;
}

//-----------------------------------------------------------------------------
const ScienceVec* ScienceStore::getSciencePrereqs(ScienceType st) const
{
	const ScienceInfo* si = findScienceInfo(st);
	return si ? &si->m_prereqSciences : nullptr;
}

//-----------------------------------------------------------------------------
const ResearchTree* ScienceStore::findResearchTree(const AsciiString& side) const
{
	for (std::list<ResearchTree>::const_iterator it = m_researchTrees.begin(); it != m_researchTrees.end(); ++it)
		if (std::find(it->m_sides.begin(), it->m_sides.end(), side) != it->m_sides.end())
			return &*it;

	return nullptr;
}

//-----------------------------------------------------------------------------
/** All sciences of the tree that this side can get, in the order of the INI file. */
void ScienceStore::getResearchSciences(const ResearchTree* tree, const AsciiString& side, ScienceVec& sciences) const
{
	sciences.clear();
	for (ScienceInfoVec::const_iterator it = m_sciences.begin(); it != m_sciences.end(); ++it)
	{
		const ScienceInfo* si = (const ScienceInfo*)(*it)->getFinalOverride();
		const ScienceResearch& research = si->m_research;
		if (research.m_page < 0 || research.m_tree != tree->m_name)
			continue;
		if (research.m_sides.empty() || std::find(research.m_sides.begin(), research.m_sides.end(), side) != research.m_sides.end())
			sciences.push_back(si->m_science);
	}
}

//-----------------------------------------------------------------------------
/*static*/ void ScienceStore::friend_parseScienceDefinition( INI* ini )
{
	const char* c = ini->getNextToken();
	NameKeyType nkt = NAMEKEY(c);
	ScienceType st = (ScienceType)nkt;

	if (TheScienceStore)
	{

		static const FieldParse myFieldParse[] =
		{
			{ "PrerequisiteSciences", INI::parseScienceVector, nullptr, offsetof( ScienceInfo, m_prereqSciences ) },
			{ "SciencePurchasePointCost", INI::parseInt, nullptr, offsetof( ScienceInfo, m_sciencePurchasePointCost ) },
			{ "IsGrantable", INI::parseBool, nullptr, offsetof( ScienceInfo, m_grantable ) },
			{ "DisplayName", INI::parseAndTranslateLabel, nullptr, offsetof( ScienceInfo, m_name) },
			{ "Description", INI::parseAndTranslateLabel, nullptr, offsetof( ScienceInfo, m_description) },
			{ "ResearchTree", INI::parseAsciiString, nullptr, offsetof( ScienceInfo, m_research.m_tree ) },
			{ "ResearchPage", INI::parseInt, nullptr, offsetof( ScienceInfo, m_research.m_page ) },
			{ "ResearchColumn", INI::parseInt, nullptr, offsetof( ScienceInfo, m_research.m_column ) },
			{ "ResearchRow", INI::parseInt, nullptr, offsetof( ScienceInfo, m_research.m_row ) },
			{ "ResearchSides", INI::parseAsciiStringVector, nullptr, offsetof( ScienceInfo, m_research.m_sides ) },
			{ "ResearchImage", INI::parseAsciiString, nullptr, offsetof( ScienceInfo, m_research.m_image ) },
			{ "ResearchIsFree", INI::parseBool, nullptr, offsetof( ScienceInfo, m_research.m_isFree ) },
			{ "PointsSpentRequired", INI::parseInt, nullptr, offsetof( ScienceInfo, m_research.m_pointsSpentRequired ) },
			{ "ExcludesSciences", parseScienceForwardVector, nullptr, offsetof( ScienceInfo, m_research.m_excludes ) },
			{ "GrantsSciences", INI::parseScienceVector, nullptr, offsetof( ScienceInfo, m_research.m_grantsSciences ) },
			{ "GrantsUpgrades", INI::parseAsciiStringVector, nullptr, offsetof( ScienceInfo, m_research.m_grantsUpgrades ) },
			{ "ResearchEffect", parseResearchEffect, nullptr, offsetof( ScienceInfo, m_research.m_effects ) },
			{ nullptr, nullptr, nullptr, 0 }
		};

		ScienceInfo* info = nullptr;

		// see if the science already exists. (can't use findScienceInfo() since it is const and should remain so.)
		for (ScienceInfoVec::iterator it = TheScienceStore->m_sciences.begin(); it != TheScienceStore->m_sciences.end(); ++it)
		{
			// note that we don't use getFinalOverride here. this is correct and as-desired.
			if ((*it)->m_science == st)
			{
				info = *it;
				break;
			}
		}

		if (ini->getLoadType() == INI_LOAD_CREATE_OVERRIDES)
		{
			ScienceInfo* newInfo = newInstance(ScienceInfo);

			if (info == nullptr)
			{
				// only add if it's not overriding an existing one.
				info = newInfo;
				info->markAsOverride();	// yep, so we will get cleared on reset()
				TheScienceStore->m_sciences.push_back(info);
			}
			else
			{
				// copy data from final override to 'newInfo' as a set of initial default values
				info = (ScienceInfo*)(info->friend_getFinalOverride());

				*newInfo = *info;
				info->setNextOverride(newInfo);
				newInfo->markAsOverride();	// must do AFTER the copy

				// use the newly created override for us to set values with etc
				info = newInfo;
				//TheScienceStore->m_sciences.push_back(info);	// NO, BAD, WRONG -- don't add in this case.
			}
		}
		else
		{
			if (info != nullptr)
			{
				DEBUG_CRASH(("duplicate science %s!",c));
				throw INI_INVALID_DATA;
			}
			info = newInstance(ScienceInfo);
			TheScienceStore->m_sciences.push_back(info);
		}

		ini->initFromINI(info, myFieldParse);
		info->m_science = st;
		info->addRootSciences(info->m_rootSciences);
	}
}

//-----------------------------------------------------------------------------
Int ScienceStore::getSciencePurchaseCost(ScienceType st) const
{
	const ScienceInfo* si = findScienceInfo(st);
	if (si)
	{
		return si->m_sciencePurchasePointCost;
	}
	else
	{
		return 0;
	}
}

//-----------------------------------------------------------------------------
Bool ScienceStore::isScienceGrantable(ScienceType st) const
{
	const ScienceInfo* si = findScienceInfo(st);
	if (si)
	{
		return si->m_grantable;
	}
	else
	{
		return false;
	}
}

//-----------------------------------------------------------------------------
Bool ScienceStore::getNameAndDescription(ScienceType st, UnicodeString& name, UnicodeString& description) const
{
	const ScienceInfo* si = findScienceInfo(st);
	if (si)
	{
		name = si->m_name;
		description = si->m_description;
		return true;
	}
	else
	{
		return false;
	}
}

//-----------------------------------------------------------------------------
Bool ScienceStore::playerHasPrereqsForScience(const Player* player, ScienceType st) const
{
	const ScienceInfo* si = findScienceInfo(st);
	if (si)
	{
		for (ScienceVec::const_iterator it2 = si->m_prereqSciences.begin(); it2 != si->m_prereqSciences.end(); ++it2)
		{
			if (!player->hasScience(*it2))
			{
				return false;
			}
		}
		return true;
	}
	else
	{
		return false;
	}
}

//-----------------------------------------------------------------------------
Bool ScienceStore::playerHasRootPrereqsForScience(const Player* player, ScienceType st) const
{
	const ScienceInfo* si = findScienceInfo(st);
	if (si)
	{
		for (ScienceVec::const_iterator it2 = si->m_rootSciences.begin(); it2 != si->m_rootSciences.end(); ++it2)
		{
			if (!player->hasScience(*it2))
			{
				return false;
			}
		}
		return true;
	}
	else
	{
		return false;
	}
}

//-----------------------------------------------------------------------------
/** return a list of the sciences the given player can purchase now, and a list he might be able to purchase in the future,
	but currently lacks prereqs or points for. (either might be an empty list) */
void ScienceStore::getPurchasableSciences(const Player* player, ScienceVec& purchasable, ScienceVec& potentiallyPurchasable) const
{
	purchasable.clear();
	potentiallyPurchasable.clear();
	for (ScienceInfoVec::const_iterator it = m_sciences.begin(); it != m_sciences.end(); ++it)
	{
		const ScienceInfo* si = (const ScienceInfo*)(*it)->getFinalOverride();

		if (si->m_sciencePurchasePointCost == 0)
		{
			// 0 means "cannot be purchased"
			continue;
		}

		if (player->hasScience(si->m_science))
		{
			continue;
		}

		if (playerHasPrereqsForScience(player, si->m_science))
		{
			purchasable.push_back(si->m_science);
		}
		else if (playerHasRootPrereqsForScience(player, si->m_science))
		{
			potentiallyPurchasable.push_back(si->m_science);
		}
	}
}

//-----------------------------------------------------------------------------
// this is intended ONLY for use by INI::scanScience.
// Don't use it anywhere else. In particular, never, ever, ever
// call this with a hardcoded science name. (srj)
ScienceType ScienceStore::friend_lookupScience(const char* scienceName) const
{
	NameKeyType nkt = NAMEKEY(scienceName);
	ScienceType st = (ScienceType)nkt;
	if (!isValidScience(st))
	{
		DEBUG_CRASH(("Science name %s not known! (Did you define it in Science.ini?)",scienceName));
		throw INI_INVALID_DATA;
	}
	return st;
}

//-----------------------------------------------------------------------------
Bool ScienceStore::isValidScience(ScienceType st) const
{
	const ScienceInfo* si = findScienceInfo(st);
	return si != nullptr;
}

//-----------------------------------------------------------------------------
void INI::parseResearchTreeDefinition( INI* ini )
{
	ScienceStore::friend_parseResearchTreeDefinition(ini);
}

//-----------------------------------------------------------------------------
void INI::parseScienceDefinition( INI* ini )
{
	ScienceStore::friend_parseScienceDefinition(ini);
}

