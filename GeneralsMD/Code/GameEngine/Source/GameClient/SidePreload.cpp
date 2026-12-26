/*
**	Judgement: everything the player is building, at the top of the screen.
*/

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/GlobalData.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/PlayerTemplate.h"
#include "Common/ThingFactory.h"
#include "Common/ThingTemplate.h"
#include "GameClient/ControlBar.h"
#include "GameClient/SidePreload.h"
#include "GameLogic/AodWaves.h"
#include "GameLogic/Module/CommandSetUpgrade.h"

//-------------------------------------------------------------------------------------------------
SidePreload::SidePreload()
	: m_next(0)
	, m_night(TheGlobalData->m_timeOfDay == TIME_OF_DAY_NIGHT)
	, m_snowy(TheGlobalData->m_weather == WEATHER_SNOWY)
{
	const Player *local = ThePlayerList->getLocalPlayer();
	addPlayer( local );
	for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
	{
		const Player *player = ThePlayerList->getNthPlayer( i );
		if (player != local)
			addPlayer( player );
	}
	for (const AsciiString& name : TheAodWaves->getThingNames())
		addThing( name );
}

//-------------------------------------------------------------------------------------------------
void SidePreload::addPlayer( const Player *player )
{
	const PlayerTemplate *side = player ? player->getPlayerTemplate() : nullptr;
	if (!side || !side->isPlayableSide())
		return;
	addThing( side->getStartingBuilding() );
	for (Int i = 0; i < MAX_MP_STARTING_UNITS; ++i)
		addThing( side->getStartingUnit( i ) );
}

//-------------------------------------------------------------------------------------------------
void SidePreload::addThing( const AsciiString& name )
{
	if (name.isNotEmpty())
		addThing( TheThingFactory->findTemplate( name, FALSE ) );
}

//-------------------------------------------------------------------------------------------------
void SidePreload::addThing( const ThingTemplate *thing )
{
	if (thing)
		thing = static_cast<const ThingTemplate *>( thing->getFinalOverride() );
	if (thing && m_known.insert( thing ).second)
		m_things.push_back( thing );
}

//-------------------------------------------------------------------------------------------------
void SidePreload::addCommandSet( const AsciiString& name )
{
	const CommandSet *set = name.isNotEmpty() ? TheControlBar->findCommandSet( name ) : nullptr;
	if (!set || !m_knownSets.insert( set ).second)
		return;
	for (Int i = 0; i < MAX_COMMANDS_PER_SET; ++i)
	{
		if (const CommandButton *button = set->getCommandButton( i ))
			addThing( button->getThingTemplate() );
	}
}

//-------------------------------------------------------------------------------------------------
Bool SidePreload::loadNext()
{
	if (m_next >= m_things.size())
		return FALSE;
	const ThingTemplate *thing = m_things[m_next++];

	const ModuleInfo& draws = thing->getDrawModuleInfo();
	for (Int i = 0; i < draws.getCount(); ++i)
	{
		if (const ModuleData *data = draws.getNthData( i ))
			data->preloadModels( m_night, m_snowy );
	}

	for (const AsciiString& variation : thing->getBuildVariations())
		addThing( variation );
	addCommandSet( thing->friend_getCommandSetString() );
	// and the bars that an upgrade brings
	const ModuleInfo& behaviors = thing->getBehaviorModuleInfo();
	for (Int i = 0; i < behaviors.getCount(); ++i)
	{
		if (behaviors.getNthName( i ) != "CommandSetUpgrade" || !behaviors.getNthData( i ))
			continue;
		const CommandSetUpgradeModuleData *bar = static_cast<const CommandSetUpgradeModuleData *>( behaviors.getNthData( i ) );
		addCommandSet( bar->m_newCommandSet );
		addCommandSet( bar->m_newCommandSetAlt );
	}
	return TRUE;
}
