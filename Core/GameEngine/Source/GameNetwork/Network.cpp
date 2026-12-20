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

// FILE: Network.cpp ////////////////////////////////////////////////////
// Implementation of Network singleton
// Author: Matthew D. Campbell, July 2001
///////////////////////////////////////////////////////////////////////////////

// SYSTEM INCLUDES ////////////////////////////////////////////////////////////

// USER INCLUDES //////////////////////////////////////////////////////////////
#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/GameDefines.h"

#include "Common/GameEngine.h"
#include "Common/MessageStream.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "GameNetwork/NetworkInterface.h"
#include "GameNetwork/LANAPI.h"
#include "GameNetwork/LANAPICallbacks.h"
#include "GameNetwork/udp.h"
#include "GameNetwork/Transport.h"
#include "WWLib/strtok_r.h"
#include "GameClient/Shell.h"
#include "Common/CRCDebug.h"
#include "GameLogic/GameLogic.h"

#include "Common/RandomValue.h"


#include "GameLogic/ScriptActions.h"
#include "GameLogic/ScriptEngine.h"
#include "Common/Recorder.h"
#include "GameClient/MessageBox.h"
#include "GameClient/InGameUI.h"
#include "GameNetwork/GameInfo.h"


#if defined(DEBUG_CRC) && !RETAIL_COMPATIBLE_NETWORKING
Int NET_CRC_INTERVAL = 1;
#else
Int NET_CRC_INTERVAL = 100;
#endif

// DEFINES ////////////////////////////////////////////////////////////////////

#define RESEND_INTERVAL 1

// PRIVATE TYPES //////////////////////////////////////////////////////////////

/**
 * Connection message - encapsulating info kept by the connection layer about each
 * packet.  These structs make up the in/out buffers at the connection layer.
 */
#pragma pack(push, 1)
struct ConnectionMessage
{
	Int id;
	NetMessageFlags flags;
	UnsignedByte data[MAX_NETWORK_MESSAGE_LEN];
	time_t lastSendTime;
	Int retries;
	Int length;
};
#pragma pack(pop)

static const int CmdMsgLen = 6; //< Minimum size of a command packet (Int + Unsigned Short)

// PRIVATE DATA ///////////////////////////////////////////////////////////////



// PUBLIC DATA ////////////////////////////////////////////////////////////////

/// The Network singleton instance
NetworkInterface *TheNetwork = nullptr;

// PRIVATE PROTOTYPES /////////////////////////////////////////////////////////

/**
 * The Network class is used to instantiate a singleton which
 * implements the interface to all Network operations such as message stream processing and network communications.
 */
class Network : public NetworkInterface
{
public:
	//---------------------------------------------------------------------------------------
	// Setup / Teardown functions
	Network();
	virtual ~Network() override;
	virtual void init() override;																				///< Initialize or re-initialize the instance
	virtual void reset() override;																				///< Reinitialize the network
	virtual void update() override;																			///< Process command list
	virtual void liteupdate() override;																	///< Do a lightweight update to send packets and pass messages.
	Bool deinit();																			///< Shutdown connections, release memory

	virtual void setLocalAddress(UnsignedInt ip, UnsignedInt port) override;
	virtual UnsignedInt getRunAhead() override { return m_runAhead; }
	virtual UnsignedInt getFrameRate() override { return m_frameRate; }
	virtual UnsignedInt getPacketArrivalCushion() override;								///< Returns the smallest packet arrival cushion since this was last called.
	virtual Bool isFrameDataReady() override;
	virtual void startAsRejoin() override { m_rejoinStart = TRUE; m_rejoinStartPending = TRUE; }
	virtual Bool isRejoinStart() override { return m_rejoinStart; }
	virtual Bool isPlayerJustRejoined(Int slot) override;
	virtual void hostPause(UnsignedInt frame) override;
	virtual void hostResume(UnsignedInt pauseFrame) override;
	virtual Bool isHostPaused() override { return m_hostPaused; }
	virtual void toggleHostPause() override;
	virtual Bool isPauseMaster(Int slot) override;
	virtual Bool isRejoinCatchingUp() override { return m_rejoinCatchingUp && (TheGameLogic->getFrame() <= m_rejoinLimitFrame); }
	virtual Bool isStalling() override;
	virtual void parseUserList( const GameInfo *game ) override;
	virtual void startGame() override;																			///< Sets the network game frame counter to -1

	virtual void sendChat(UnicodeString text, Int playerMask) override;
	virtual void sendDisconnectChat(UnicodeString text) override;

	virtual void sendFile(AsciiString path, UnsignedByte playerMask, UnsignedShort commandID) override;
	virtual UnsignedShort sendFileAnnounce(AsciiString path, UnsignedByte playerMask) override;
	virtual Int getFileTransferProgress(Int playerID, AsciiString path) override;
	virtual Bool areAllQueuesEmpty() override;

	virtual void quitGame() override;
	virtual void selfDestructPlayer(Int index) override;


	virtual void voteForPlayerDisconnect(Int slot) override;
	virtual Bool isPacketRouter() override;

	// Bandwidth metrics
	virtual Real getIncomingBytesPerSecond() override;
	virtual Real getIncomingPacketsPerSecond() override;
	virtual Real getOutgoingBytesPerSecond() override;
	virtual Real getOutgoingPacketsPerSecond() override;
	virtual Real getUnknownBytesPerSecond() override;
	virtual Real getUnknownPacketsPerSecond() override;

	// Multiplayer Load Progress Functions
	virtual void updateLoadProgress( Int percent ) override;
	virtual void loadProgressComplete() override;
	virtual void sendTimeOutGameStart() override;

#if defined(RTS_DEBUG)
	// Disconnect screen testing
	virtual void toggleNetworkOn() override;
#endif

	// Exposing some info contained in the Connection Manager
	virtual UnsignedInt getLocalPlayerID() override;
	virtual UnicodeString getPlayerName(Int playerNum) override;
	virtual Int getNumPlayers() override;

	virtual Int getAverageFPS() override { return m_conMgr->getAverageFPS(); }
	virtual Int getSlotAverageFPS(Int slot) override;

	virtual void attachTransport(Transport *transport) override;
	virtual void initTransport() override;

	virtual void setSawCRCMismatch() override;
	virtual Bool sawCRCMismatch() override { return m_sawCRCMismatch; }
	virtual Bool isPlayerConnected( Int playerID ) override;

	virtual void notifyOthersOfCurrentFrame() override;														///< Tells all the other players what frame we are on.
	virtual void notifyOthersOfNewFrame(UnsignedInt frame) override;								///< Tells all the other players that we are on a new frame.

	virtual Int  getExecutionFrame() override;																			///< Returns the next valid frame for simultaneous command execution.

	// For disconnect blame assignment
	virtual UnsignedInt getPingFrame() override;
	virtual Int getPingsSent() override;
	virtual Int getPingsReceived() override;

protected:
	void GetCommandsFromCommandList();														///< Remove commands from TheCommandList and put them on the Network command list.
	void SendCommandsToConnectionManager();												///< Send the new commands to the ConnectionManager
	Bool AllCommandsReady(UnsignedInt frame);											///< Do we have all the commands for the given frame?
	void RelayCommandsToCommandList(UnsignedInt frame);						///< Put the commands for the given frame onto TheCommandList.
	static Bool isMessageTypeWithinNetworkRange(GameMessage::Type type);
	void updateLogicFrame();																			///< Send our frame info to the other players when the logic frame has changed.
	Bool processCommand(GameMessage *msg);												///< Whatever needs to be done as a result of this command, do it now.
	void processFrameSynchronizedNetCommand(NetCommandRef *msg);	///< If there is a network command that needs to be executed at the same frame number on all clients, it happens here.
	void processRunAheadCommand(NetRunAheadCommandMsg *msg);			///< Do what needs to be done when we get a new run ahead command.
	void processDestroyPlayerCommand(NetDestroyPlayerCommandMsg *msg);	///< Do what needs to be done when we need to destroy a player.
	void updateRejoin();															///< Network update while we rejoin after a lost connection.
	void endOfGameCheck();																				///< Checks to see if its ok to leave this game.  If it is, send the apropriate command to the game logic.
	Bool timeForNewFrame();

	ConnectionManager *m_conMgr;																	///< The connection manager object

	UnsignedInt m_lastFrame;																			///< The last game logic frame that was processed.

	NetLocalStatus m_localStatus;															///< My local status as a player in this game.

	Int m_runAhead;																						///< The current run ahead of the game.
	Int m_frameRate;
	Int m_lastExecutionFrame;																	///< The highest frame number that a command could have been executed on.
	Int m_lastFrameCompleted;
	Bool m_didSelfSlug;
	__int64 m_perfCountFreq;														///< The frequency of the performance counter.

	__int64 m_nextFrameTime;														///< When did we execute the last frame?  For slugging the GameLogic...

	Bool m_frameDataReady;																		///< Is the frame data for the next frame ready to be executed by TheGameLogic?
	Bool m_isStalling;

	// CRC info
	Bool m_checkCRCsThisFrame;
	Bool m_sawCRCMismatch;
	std::vector<UnsignedInt> m_CRC[MAX_SLOTS];
	std::list<Int> m_playersToDisconnect;
	Bool m_rejoinStart;													///< Rejoin: this game started to come back into a running game.
	UnsignedInt m_playerRejoinFrame[MAX_SLOTS];	///< Rejoin: the frame each slot came back on (0: never)
	Bool m_hostPaused;														///< Host pause: stopped after m_hostPauseFrame until the host resumes
	Bool m_hostPauseRequested;										///< Host pause: we are the host and sent MSG_HOST_PAUSE, it did not run yet
	UnsignedInt m_hostPauseFrame;									///< Host pause: the frame MSG_HOST_PAUSE ran on
	UnsignedInt m_hostResumedFrame;								///< Host pause: the latest pause frame the host resumed (0: none)
	Bool m_hostResumeRepeat;											///< Host pause: we are the host and repeat the resume until the game goes on
	UnsignedInt m_hostResumeLastSent;							///< Host pause: when we sent the resume last (timeGetTime)
	Bool m_rejoinStartPending;
	UnsignedInt m_rejoinLimitFrame;								///< Rejoin: the last frame whose commands are all here.
	UnsignedInt m_rejoinTargetFrame;							///< Rejoin: the last frame to catch up on.
	Bool m_rejoinCatchingUp;										///< Rejoin: running the logic on the missed commands.
	UnsignedInt m_rejoinInfo;										///< Rejoin: run ahead, frame rate and slots of the game we come back to.
	GameWindow *m_messageWindow;

#if defined(RTS_DEBUG)
	Bool m_networkOn;
#endif
};

UnsignedInt Network::getPingFrame()
{
	return (m_conMgr)?m_conMgr->getPingFrame():0;
}

Int Network::getPingsSent()
{
	return (m_conMgr)?m_conMgr->getPingsSent():0;
}

Int Network::getPingsReceived()
{
	return (m_conMgr)?m_conMgr->getPingsReceived():0;
}

Bool Network::isPlayerConnected( Int playerID ) {
	if (playerID == getLocalPlayerID()) {
		return m_localStatus == NETLOCALSTATUS_INGAME || m_localStatus == NETLOCALSTATUS_LEAVING;
	}
	return m_conMgr->isPlayerConnected(playerID);
}


// PRIVATE FUNCTIONS //////////////////////////////////////////////////////////

///////////////////////////////////////////////////////////////////////////////
// PUBLIC FUNCTIONS ///////////////////////////////////////////////////////////
///////////////////////////////////////////////////////////////////////////////

/**
 * This creates a network object and returns it.
 */
NetworkInterface *NetworkInterface::createNetwork()
{
	return NEW Network;
}

////////////////////////////////////////////////////////////////////////////////

/**
 * The constructor.
 */
Network::Network()
{
	m_checkCRCsThisFrame = FALSE;
	m_didSelfSlug = FALSE;
	m_frameDataReady = FALSE;
	m_isStalling = FALSE;
	m_sawCRCMismatch = FALSE;
	m_conMgr = nullptr;
	m_messageWindow = nullptr;

#if defined(RTS_DEBUG)
	m_networkOn = TRUE;
#endif
}

/**
 * The destructor.
 */
Network::~Network()
{
	deinit();
}

/**
 * This basically releases all the memory.
 */
Bool Network::deinit()
{
	if (m_conMgr)
	{
		m_conMgr->destroyGameMessages();
		delete m_conMgr;
		m_conMgr = nullptr;
	}
	if (m_messageWindow) {
		TheWindowManager->winDestroy(m_messageWindow);
		m_messageWindow = nullptr;
	}

	return true;
}

/**
 * Takes the network back to the initial state.
 */
void Network::reset() {
	init();
}

/**
 * Initializes all the network subsystems.
 */
void Network::init()
{
	if (!deinit())
	{
		DEBUG_LOG(("Could not deinit network prior to init!"));
		return;
	}

	m_conMgr = NEW ConnectionManager;
	m_conMgr->init();

	m_lastFrame = 0;
	m_runAhead = min(max(30, MIN_RUNAHEAD), MAX_FRAMES_AHEAD/2); ///< @todo: don't hard-code the run-ahead.
	m_frameRate = 30;
	m_lastExecutionFrame = m_runAhead - 1; // subtract 1 since we're starting on frame 0
	m_lastFrameCompleted = m_runAhead - 1; // subtract 1 since we're starting on frame 0
	m_frameDataReady = FALSE;
	m_isStalling = FALSE;
	m_didSelfSlug = FALSE;

	m_localStatus = NETLOCALSTATUS_PREGAME;

	QueryPerformanceFrequency((LARGE_INTEGER *)&m_perfCountFreq);
	m_nextFrameTime = 0;
	m_sawCRCMismatch = FALSE;
	m_checkCRCsThisFrame = FALSE;
	m_rejoinTargetFrame = 0;
	m_rejoinLimitFrame = 0;
	m_rejoinStart = FALSE;
	m_rejoinStartPending = FALSE;
	for (Int i = 0; i < MAX_SLOTS; ++i)
		m_playerRejoinFrame[i] = 0;
	m_hostPaused = FALSE;
	m_hostPauseRequested = FALSE;
	m_hostPauseFrame = 0;
	m_hostResumedFrame = 0;
	m_hostResumeRepeat = FALSE;
	m_hostResumeLastSent = 0;
	m_rejoinCatchingUp = FALSE;
	m_rejoinInfo = 0;

	DEBUG_LOG(("Network timing values:"));
	DEBUG_LOG(("NetworkFPSHistoryLength: %d", TheGlobalData->m_networkFPSHistoryLength));
	DEBUG_LOG(("NetworkLatencyHistoryLength: %d", TheGlobalData->m_networkLatencyHistoryLength));
	DEBUG_LOG(("NetworkRunAheadMetricsTime: %d", TheGlobalData->m_networkRunAheadMetricsTime));
	DEBUG_LOG(("NetworkCushionHistoryLength: %d", TheGlobalData->m_networkCushionHistoryLength));
	DEBUG_LOG(("NetworkRunAheadSlack: %d", TheGlobalData->m_networkRunAheadSlack));
	DEBUG_LOG(("NetworkKeepAliveDelay: %d", TheGlobalData->m_networkKeepAliveDelay));
	DEBUG_LOG(("NetworkDisconnectTime: %d", TheGlobalData->m_networkDisconnectTime));
	DEBUG_LOG(("NetworkPlayerTimeoutTime: %d", TheGlobalData->m_networkPlayerTimeoutTime));
	DEBUG_LOG(("NetworkDisconnectScreenNotifyTime: %d", TheGlobalData->m_networkDisconnectScreenNotifyTime));
	DEBUG_LOG(("Other network stuff:"));
	DEBUG_LOG(("FRAME_DATA_LENGTH = %d", FRAME_DATA_LENGTH));
	DEBUG_LOG(("FRAMES_TO_KEEP = %d", FRAMES_TO_KEEP));


#if defined(RTS_DEBUG)
	m_networkOn = TRUE;
#endif
}

#if RTS_MULTIPLAYER_REJOIN
/**
 * A slot that came back sends its first commands, its CRCs among them, only for frames a run ahead after the frame of
 * MSG_PLAYER_REJOIN. Until then a CRC check would miss its CRC: GameLogic does not count it as missing for a while.
 */
Bool Network::isPlayerJustRejoined(Int slot)
{
	const UnsignedInt rejoinCRCGraceFrames = 300;
	if ((slot < 0) || (slot >= MAX_SLOTS) || (m_playerRejoinFrame[slot] == 0)) {
		return FALSE;
	}
	return TheGameLogic->getFrame() <= m_playerRejoinFrame[slot] + rejoinCRCGraceFrames;
}

/**
 * MSG_HOST_PAUSE of the host ran on this frame (every player runs it on the same frame): stop after it. Not while we
 * catch up after a rejoin (those pauses are over, or we stop anyway where the others wait), nor for a pause the host
 * resumed already (its resume came before we reached the frame).
 */
void Network::hostPause(UnsignedInt frame)
{
	if (m_rejoinStart || (frame <= m_hostResumedFrame) || m_hostPaused) {
		return;
	}
	m_hostPaused = TRUE;
	m_hostPauseRequested = FALSE;
	m_hostPauseFrame = frame;
	DEBUG_LOG(("Network::hostPause - the host paused the game on frame %d", frame));
	if ((TheGameInfo != nullptr) && isPauseMaster(TheGameInfo->getLocalSlotNum())) {
		TheInGameUI->message(UnicodeString(L"You paused the game. Shift+P resumes it."));
	} else {
		TheInGameUI->message(UnicodeString(L"The host paused the game."));
	}
}

void Network::hostResume(UnsignedInt pauseFrame)
{
	if (pauseFrame <= m_hostResumedFrame) {
		return;
	}
	m_hostResumedFrame = pauseFrame;
	if (m_hostPaused && (m_hostPauseFrame == pauseFrame)) {
		m_hostPaused = FALSE;
		DEBUG_LOG(("Network::hostResume - the host resumed the pause of frame %d", pauseFrame));
		TheInGameUI->message(UnicodeString(L"The host resumed the game."));
	}
}

/// The host (slot 0) pauses and resumes; when it is gone, the packet router that took over (the same for everyone).
Bool Network::isPauseMaster(Int slot)
{
	return (slot == 0) || ((m_conMgr != nullptr) && (slot == (Int)m_conMgr->getPacketRouterSlot()));
}

/// The local player pressed the pause key in a LAN game: only the host pauses and resumes.
void Network::toggleHostPause()
{
	if ((TheGameInfo == nullptr) || (m_conMgr == nullptr) || (m_localStatus != NETLOCALSTATUS_INGAME) || m_rejoinStart) {
		return;
	}
	if (!isPauseMaster(TheGameInfo->getLocalSlotNum())) {
		TheInGameUI->message(UnicodeString(L"Only the host can pause the game."));
		return;
	}
	if (m_hostPaused) {
		hostResume(m_hostPauseFrame);
		m_conMgr->sendHostResume(m_hostResumedFrame);
		m_hostResumeRepeat = TRUE;
		m_hostResumeLastSent = timeGetTime();
		return;
	}
	if (m_hostPauseRequested) {
		return; // on its way: it runs a few frames later for everyone
	}
	TheMessageStream->appendMessage(GameMessage::MSG_HOST_PAUSE);
	m_hostPauseRequested = TRUE;
}
#else
Bool Network::isPlayerJustRejoined(Int slot)
{
	return FALSE;
}
void Network::hostPause(UnsignedInt frame) {}
void Network::hostResume(UnsignedInt pauseFrame) {}
void Network::toggleHostPause() {}
Bool Network::isPauseMaster(Int slot)
{
	return FALSE;
}
#endif

void Network::setSawCRCMismatch()
{
	m_sawCRCMismatch = TRUE;

	TheScriptActions->closeWindows( TRUE );
	m_messageWindow = TheWindowManager->winCreateFromScript("Menus/CRCMismatch.wnd");
	TheScriptEngine->startEndGameTimer();

	TheRecorder->logCRCMismatch();

	// dump GameLogic random seed
	DEBUG_LOG(("Latest frame for mismatch = %d GameLogic frame = %d",
		TheGameLogic->getFrame()-m_runAhead-1, TheGameLogic->getFrame()));
	DEBUG_LOG(("GetGameLogicRandomSeedCRC() = %d", GetGameLogicRandomSeedCRC()));

	// dump CRCs
	{
		DEBUG_LOG(("--- GameState Dump ---"));
#ifdef DEBUG_CRC
		outputCRCDumpLines();
#endif
		DEBUG_LOG(("------ End Dump ------"));
	}
	{
		DEBUG_LOG(("--- DebugInfo Dump ---"));
#ifdef DEBUG_CRC
		outputCRCDebugLines();
#endif
		DEBUG_LOG(("------ End Dump ------"));
	}
}

/**
 * Take a user list and build the connection queues and player lists and stuff like that.
 */
void Network::parseUserList( const GameInfo *game )
{
	if (!game)
	{
		DEBUG_LOG(("FAILED parseUserList with a null game"));
		return;
	}

	m_conMgr->parseUserList(game);

	// TheSuperHackers @feature Judgement 16/12/2026 Start at the game speed the host chose; the run ahead
	// metrics lower it later if a computer cannot keep up.
	m_frameRate = game->getGameSpeedFps();

	// Now that we have the players in this game, we need to reset the FrameData stuff.
	m_conMgr->destroyGameMessages();
	m_conMgr->zeroFrames(1, m_runAhead-1); ///< we zero out m_runAhead frames +1 because the game actually starts at frame 1.
}

/**
 * Guess what, we're starting a game!
 */
void Network::startGame() {
}

/**
 * Tell the network which ip address the user has chosen to use.  Well ok, they probably didn't choose
 * it explicitly, but regardless, this is the one we're going to use.
 */
void Network::setLocalAddress(UnsignedInt ip, UnsignedInt port) {
	DEBUG_ASSERTCRASH(m_conMgr != nullptr, ("Connection manager does not exist."));
	if (m_conMgr != nullptr) {
		m_conMgr->setLocalAddress(ip, port);
	}
}

/**
 * Tell the network to initialize the transport object
 */
void Network::initTransport() {
	DEBUG_ASSERTCRASH(m_conMgr != nullptr, ("Connection manager does not exist."));
	if (m_conMgr != nullptr) {
		m_conMgr->initTransport();
	}
}

void Network::attachTransport(Transport *transport) {
	DEBUG_ASSERTCRASH(m_conMgr != nullptr, ("Connection manager does not exist."));
	if (m_conMgr != nullptr) {
		m_conMgr->attachTransport(transport);
	}
}

Bool Network::isMessageTypeWithinNetworkRange(GameMessage::Type type) {
	return type > GameMessage::MSG_BEGIN_NETWORK_MESSAGES && type < GameMessage::MSG_END_NETWORK_MESSAGES;
}

/**
 * Take commands from TheCommandList and give them to the connection manager for transport.
 */
// TheSuperHackers @refactor The logic frame update no longer depends on a MSG_FRAME_TICK in TheCommandList.
// It now runs once before any message is sent, and on logic frame 1 it puts the local player in game.
void Network::GetCommandsFromCommandList() {
	updateLogicFrame();

	GameMessage *msg = TheCommandList->getFirstMessage();
	GameMessage *next = nullptr;
	while (msg != nullptr) {
		next = msg->next();
		if (isMessageTypeWithinNetworkRange(msg->getType())) {
			// Is this something we should be sending to the other players?
			if (m_localStatus == NETLOCALSTATUS_INGAME) {
				m_conMgr->sendLocalGameMessage(msg, getExecutionFrame());
			}
			TheCommandList->removeMessage(msg); // This does not destroy msg's prev and next pointers, so they should still be valid.
			deleteInstance(msg);
		} else {
			if (processCommand(msg)) {
				TheCommandList->removeMessage(msg);
				deleteInstance(msg);
			}
		}
		msg = next;
	}
}

Int Network::getExecutionFrame() {
	Int logicFrame = TheGameLogic->getFrame() + m_runAhead;
	if (logicFrame > m_lastExecutionFrame) {
		m_lastExecutionFrame = logicFrame;
		return (logicFrame);
	}
	return m_lastExecutionFrame;
}

/**
 * Check to see if the logic frame number has changed to see if we need to
 * send our info for the last frame to the other players.
 */
void Network::updateLogicFrame()
{
	if ((m_lastFrame != TheGameLogic->getFrame()) || (m_localStatus == NETLOCALSTATUS_PREGAME)) {
		// If this is the start of a new game logic frame, then tell the connection manager that the last
		// frame is over and that it should now produce a frame info packet for the other players.

		if (m_localStatus == NETLOCALSTATUS_PREGAME) {
			// a sort-of-hack that prevents extraneous frames from being executed before the game actually starts.
			// Ideally this shouldn't be necessary, but I don't think its hurting anything by being here.
			if (TheGameLogic->getFrame() == 1) {
				m_localStatus = NETLOCALSTATUS_INGAME;
				NetCommandList *netcmdlist = m_conMgr->getFrameCommandList(0); // clear out frame 0 since we skipped it
				deleteInstance(netcmdlist);
			} else {
				return;
			}
		}

		// Only send frame info packets for frames where we are actually going to be in the game.
		// The reason is so we don't have to wait for frame info packets to be sent that aren't going to
		// matter anyways when we actually try to leave the game ourselves.
		if (m_localStatus == NETLOCALSTATUS_INGAME) {
			Int executionFrame = getExecutionFrame();

			// Send command counts for all the frames we can.
			for (Int i = m_lastFrameCompleted + 1; i < executionFrame; ++i) {
				m_conMgr->processFrameTick(i);
				//DEBUG_LOG(("Network::processCommand - calling processFrameTick for frame %d", i));
				m_lastFrameCompleted = i;
			}
		}

		//DEBUG_LOG(("Next Execution Frame - %d, last frame completed - %d", getExecutionFrame(), m_lastFrameCompleted));
		m_lastFrame = TheGameLogic->getFrame();
	}
}

/**
 * This is where any processing that needs to be done for specific game messages.
 * Return true if the message should be "eaten" by the network.
 */
Bool Network::processCommand(GameMessage *msg)
{
	// Are we leaving the game?
	// This has to happen after the check to see if this is the start of a new logic frame.
	// The reason is that we have to send all the frame info packets necessary to get to the
	// frame where everyone else is going to see that we left.
	if ((msg->getType() == GameMessage::MSG_CLEAR_GAME_DATA) && (m_localStatus == NETLOCALSTATUS_INGAME)) {
		Int executionFrame = getExecutionFrame();
		DEBUG_LOG(("Network::processCommand - local player leaving, executionFrame = %d, player leaving on frame %d", executionFrame, executionFrame+1));

		m_conMgr->handleLocalPlayerLeaving(executionFrame+1);
		m_conMgr->processFrameTick(executionFrame); // This is the last command we will execute, so send the command count.
																								// Also, we are guaranteed not to send any more commands for this frame
																								// since the local status will change to "Leaving" so we don't have to
																								// worry about messing up the other players.
		m_conMgr->processFrameTick(executionFrame+1); // since we send it for executionFrame+1, we need to process both ticks
		m_lastFrameCompleted = executionFrame;
		DEBUG_LOG(("Network::processCommand - player leaving on frame %d", executionFrame));
		m_localStatus = NETLOCALSTATUS_LEAVING;
		return TRUE;
	}
	return FALSE;
}

/**
 * returns true if all the commands are ready for the given frame.
 */
Bool Network::AllCommandsReady(UnsignedInt frame) {
	if (m_conMgr == nullptr) {
		return TRUE;
	}

	if (m_localStatus == NETLOCALSTATUS_PREGAME) {
		return TRUE;
	}

	if (m_localStatus == NETLOCALSTATUS_POSTGAME) {
		return TRUE;
	}

	return m_conMgr->allCommandsReady(frame);// && m_conMgr->allCRCsReady(frame);
}

/**
 * Take commands from the connection manager and put them on TheCommandList.
 * The commands need to be put on in the same order across all clients.
 */
void Network::RelayCommandsToCommandList(UnsignedInt frame) {
	if ((m_conMgr == nullptr) || (m_localStatus == NETLOCALSTATUS_PREGAME)) {
		return;
	}
	m_checkCRCsThisFrame = FALSE;
	NetCommandList *netcmdlist = m_conMgr->getFrameCommandList(frame);
	NetCommandRef *msg = netcmdlist->getFirstMessage();
	while (msg != nullptr) {
		NetCommandType cmdType = msg->getCommand()->getNetCommandType();
		if (cmdType == NETCOMMANDTYPE_GAMECOMMAND) {
			NetGameCommandMsg* gmsg = static_cast<NetGameCommandMsg*>(msg->getCommand());
#if RTS_MULTIPLAYER_REJOIN
			if (gmsg->getGameMessageType() == GameMessage::MSG_PLAYER_REJOIN) {
				// The slot is back from the next frame on, on every client on the same frame.
				GameMessage *rejoin = gmsg->constructGameMessage();
				if (rejoin->getArgumentCount() > 0) {
					const Int rejoinSlot = rejoin->getArgument(0)->integer;
					GameSlot *rejoinGameSlot = TheGameInfo ? TheGameInfo->getSlot(rejoinSlot) : nullptr;
					if ((rejoin->getArgumentCount() > 1) && (rejoin->getArgument(1)->integer != 0) && rejoinGameSlot
						&& (rejoinSlot != TheGameInfo->getLocalSlotNum())) {
						rejoinGameSlot->setIP((UnsignedInt)rejoin->getArgument(1)->integer);
					}
					m_conMgr->reconnectPlayer(rejoinSlot, frame);
					if ((rejoinSlot >= 0) && (rejoinSlot < MAX_SLOTS)) {
						m_playerRejoinFrame[rejoinSlot] = frame;
					}
				}
				deleteInstance(rejoin);
			}
#endif
#if RETAIL_COMPATIBLE_CRC
			TheCommandList->appendMessage(gmsg->constructGameMessage());
#else
			// TheSuperHackers @fix stephanmeesters 14/05/2026 Verify accepted type of incoming game messages
			if (isMessageTypeWithinNetworkRange(gmsg->getGameMessageType())) {
				//DEBUG_LOG(("Network::RelayCommandsToCommandList - appending command %d of type %s to command list on frame %d", msg->getCommand()->getID(), gmsg->getCommandAsString(), TheGameLogic->getFrame()));
				TheCommandList->appendMessage(gmsg->constructGameMessage());
			} else {
				DEBUG_LOG(("Network::RelayCommandsToCommandList - rejecting game message from player %d of type %s, which is not a network type.",
					gmsg->getPlayerID(), GameMessage::getCommandTypeAsString(gmsg->getGameMessageType())));
			}
#endif
		} else {
			processFrameSynchronizedNetCommand(msg);
		}
		msg = msg->getNext();
	}

	for (std::list<Int>::iterator selfDestructIt = m_playersToDisconnect.begin(); selfDestructIt != m_playersToDisconnect.end(); ++selfDestructIt)
	{
		//Int playerToDisconnect = *selfDestructIt;
		//GameMessage *msg = newInstance(GameMessage)( GameMessage::MSG_SELF_DESTRUCT );
		//msg->friend_setPlayerIndex(playerToDisconnect);
		//msg->appendBooleanArgument(TRUE);
		//TheCommandList->appendMessage(msg);
	}
	m_playersToDisconnect.clear();

	deleteInstance(netcmdlist);
}

/**
 * This is where network commands that need to be executed on the same frame should be executed.
 */
void Network::processFrameSynchronizedNetCommand(NetCommandRef *msg) {
	NetCommandMsg *cmdMsg = msg->getCommand();
	if (cmdMsg->getNetCommandType() == NETCOMMANDTYPE_PLAYERLEAVE) {
		PlayerLeaveCode retval = m_conMgr->processPlayerLeave((NetPlayerLeaveCommandMsg *)cmdMsg);
		if (retval == PLAYERLEAVECODE_LOCAL) {
			DEBUG_LOG(("Network::processFrameSynchronizedNetCommand - Local player left the game on frame %d.", TheGameLogic->getFrame()));
			m_localStatus = NETLOCALSTATUS_LEFT;
		} else if (retval == PLAYERLEAVECODE_PACKETROUTER) {
			DEBUG_LOG(("Network::processFrameSynchronizedNetCommand - Packet router left the game on frame %d", TheGameLogic->getFrame()));
		} else {
			DEBUG_LOG(("Network::processFrameSynchronizedNetCommand - Client left the game on frame %d", TheGameLogic->getFrame()));
		}
	}
	else if (cmdMsg->getNetCommandType() == NETCOMMANDTYPE_RUNAHEAD) {
		NetRunAheadCommandMsg *netmsg = (NetRunAheadCommandMsg *)cmdMsg;
		processRunAheadCommand(netmsg);
		DEBUG_LOG_LEVEL(DEBUG_LEVEL_NET, ("command to set run ahead to %d and frame rate to %d on frame %d actually executed on frame %d", netmsg->getRunAhead(), netmsg->getFrameRate(), netmsg->getExecutionFrame(), TheGameLogic->getFrame()));
	}
	else if (cmdMsg->getNetCommandType() == NETCOMMANDTYPE_DESTROYPLAYER) {
		NetDestroyPlayerCommandMsg *netmsg = (NetDestroyPlayerCommandMsg *)cmdMsg;
		processDestroyPlayerCommand(netmsg);
	}
}

void Network::processRunAheadCommand(NetRunAheadCommandMsg *msg) {
	m_runAhead = msg->getRunAhead();
	m_frameRate = msg->getFrameRate();
	time_t frameGrouping = (1000 * m_runAhead) / m_frameRate; // number of miliseconds between packet sends
	frameGrouping = frameGrouping / 2; // since we only want the latency for one way to be a factor.
//	DEBUG_LOG(("Network::processRunAheadCommand - trying to set frame grouping to %d.  run ahead = %d, m_frameRate = %d", frameGrouping, m_runAhead, m_frameRate));
	if (frameGrouping < 1) {
		frameGrouping = 1; // Having a value less than 1 doesn't make sense.
	}
	if (frameGrouping > 500) {
		frameGrouping = 500; // Max of a half a second.
	}
	m_conMgr->setFrameGrouping(frameGrouping);
}

void Network::processDestroyPlayerCommand(NetDestroyPlayerCommandMsg *msg)
{
	UnsignedInt slotIndex = msg->getPlayerIndex();
	DEBUG_ASSERTCRASH(slotIndex < MAX_SLOTS, ("Bad slot index"));
	if (slotIndex >= MAX_SLOTS)
		return;

	Player *pPlayer = ThePlayerList->getPlayerFromSlotIndex(slotIndex);
	if (pPlayer)
	{
		GameMessage *msg = newInstance(GameMessage)(GameMessage::MSG_SELF_DESTRUCT);
#if RETAIL_COMPATIBLE_CRC
		const Bool transferAssets = FALSE;
#else
		const Bool transferAssets = TRUE;
#endif
		msg->appendBooleanArgument(transferAssets);
#if !PRESERVE_RETAIL_DISCONNECT_SELF_DESTRUCT
		// A skirmish AI takes over the side of the disconnected player (see GameLogic::onSelfDestruct).
		msg->appendBooleanArgument(TRUE);
#endif
		msg->friend_setPlayerIndex(pPlayer->getPlayerIndex());
		TheCommandList->appendMessage(msg);
	}

	DEBUG_LOG(("Saw DestroyPlayer from %d about %d for frame %d on frame %d", msg->getPlayerID(), msg->getPlayerIndex(),
		msg->getExecutionFrame(), TheGameLogic->getFrame()));
}

/**
 * Service queues, process message stream, etc
 */
void Network::update()
{
//
// 1. Take Commands off TheCommandList, hand them off to the ConnectionManager.
// 2. Call ConnectionManager->update;
// 3. Check to see if all the commands for the next frame are there.
// 4. If all commands are there, put that frame's commands on TheCommandList.
//
	m_frameDataReady = FALSE;
	m_isStalling = FALSE;

#if RTS_MULTIPLAYER_REJOIN
	// LAN game: the packet router answers players who ask to come back (LANAPI::update runs five times a second).
	if ((TheLAN != nullptr) && TheGameLogic->isInLanGame()) {
		TheLAN->update();
	}
#endif

#if defined(RTS_DEBUG)
	if (m_networkOn == FALSE) {
		return;
	}
#endif

#if RTS_MULTIPLAYER_REJOIN
	if (m_rejoinStartPending && (m_conMgr != nullptr) && TheGameLogic->isInLanGame() && !TheGameLogic->isLoadingMap()) {
		// The map is loaded: ask the packet router for all commands from the first frame on.
		m_rejoinStartPending = FALSE;
		m_localStatus = NETLOCALSTATUS_INGAME;
		m_conMgr->enterRejoinWait();
	}
	if ((m_conMgr != nullptr) && m_conMgr->isRejoinActive()) {
		updateRejoin();
		return;
	}
#endif

	GetCommandsFromCommandList(); // Remove commands from TheCommandList and send them to the connection manager.
#if RTS_MULTIPLAYER_REJOIN
	if ((m_conMgr != nullptr) && (m_localStatus == NETLOCALSTATUS_INGAME)) {
		// Packet router: a player who lost the connection asked to come back.
		Int rejoinSlot = m_conMgr->takeRejoinGameMessageSlot();
		if (rejoinSlot >= 0) {
			GameMessage *msg = newInstance(GameMessage)(GameMessage::MSG_PLAYER_REJOIN);
			msg->appendIntegerArgument(rejoinSlot);
			// Where the player is now: it may have come back from another machine, or someone else took over the side.
			const GameSlot *rejoinGameSlot = TheGameInfo ? TheGameInfo->getConstSlot(rejoinSlot) : nullptr;
			msg->appendIntegerArgument(rejoinGameSlot ? (Int)rejoinGameSlot->getIP() : 0);
			m_conMgr->sendLocalGameMessage(msg, getExecutionFrame());
			m_conMgr->rejoinGameMessageSent(getExecutionFrame());
			deleteInstance(msg);
		}
		m_conMgr->updateRejoinServe(m_runAhead, m_frameRate);
	}
#endif
	if (m_conMgr != nullptr) {
		if (m_localStatus == NETLOCALSTATUS_INGAME) {
			m_conMgr->updateRunAhead(m_runAhead, m_frameRate, m_didSelfSlug, getExecutionFrame());
			m_didSelfSlug = FALSE;
		}
		//m_conMgr->update(); // Do the priority thing, packetize thing. This also calls the Transport::update function.
									 // depacketizes the incoming packets and puts them on the Network command list.
	}

	liteupdate();

	if (m_localStatus == NETLOCALSTATUS_LEFT) {
		// || (m_localStatus == NETLOCALSTATUS_LEAVING)) {
		endOfGameCheck();
	}

#if RTS_MULTIPLAYER_REJOIN
	if ((m_conMgr != nullptr) && m_hostResumeRepeat) {
		// The resume goes out of the frame stream, without an ack: repeat it until the game went on for a while.
		if (TheGameLogic->getFrame() > m_hostResumedFrame + 2 * (UnsignedInt)m_runAhead + 30) {
			m_hostResumeRepeat = FALSE;
		} else if (timeGetTime() - m_hostResumeLastSent > 300) {
			m_conMgr->sendHostResume(m_hostResumedFrame);
			m_hostResumeLastSent = timeGetTime();
		}
	}
	if (m_hostPaused) {
		// Paused by the host: no new frame, the network keeps going (commands given meanwhile wait for later frames).
		return;
	}
#endif

	if (AllCommandsReady(TheGameLogic->getFrame())) {
		// If all the commands are ready for the next frame...
		m_conMgr->handleAllCommandsReady();
//		DEBUG_LOG(("Network::update - frame %d is ready", TheGameLogic->getFrame()));
		if (timeForNewFrame()) {
			// This needs to come after any other pre-frame execution checks as this changes the timing variables.
			RelayCommandsToCommandList(TheGameLogic->getFrame());	// Put the commands for the next frame on TheCommandList.
			m_frameDataReady = TRUE; // Tell the GameEngine to run the commands for the new frame.
		}
	}
	else {
		__int64 curTime;
		QueryPerformanceCounter((LARGE_INTEGER *)&curTime);
		m_isStalling = curTime >= m_nextFrameTime;
	}
}

/**
 * We lost the connection and come back: run the logic on the missed commands as they arrive, without waiting for the
 * network, as a replay does, while the others play on; then up to the frame the others wait on for us.
 */
void Network::updateRejoin()
{
	// Our own commands are not sent while we are away: the others would never execute them. On the update that
	// finishes the catch up they go out as usual, among them our CRC of the rejoin frame.
	const Bool finishing = m_rejoinCatchingUp && (m_rejoinTargetFrame != 0) && (TheGameLogic->getFrame() > m_rejoinTargetFrame);
	if (!finishing) {
		GameMessage *msg = TheCommandList->getFirstMessage();
		while (msg != nullptr) {
			GameMessage *next = msg->next();
			if (isMessageTypeWithinNetworkRange(msg->getType())) {
				TheCommandList->removeMessage(msg);
				deleteInstance(msg);
			}
			msg = next;
		}
	}

	m_conMgr->updateRejoin();
	liteupdate();

	std::vector<UnsignedByte> data;
	UnsignedInt playableFrame = 0;
	UnsignedInt targetFrame = 0;
	UnsignedInt info = 0;
	if (m_conMgr->takeRejoinData(data, playableFrame, targetFrame, info)) {
		if (!m_rejoinCatchingUp) {
			if (!TheRecorder->beginRejoinCatchUp()) {
				DEBUG_CRASH(("Network::updateRejoin - cannot catch up from frame %d", TheGameLogic->getFrame()));
				TheGameLogic->exitGame();
				return;
			}
			m_rejoinCatchingUp = TRUE;
			m_rejoinTargetFrame = 0;
			m_rejoinLimitFrame = 0;
		}
		if (!TheRecorder->extendRejoinCatchUp(data)) {
			DEBUG_CRASH(("Network::updateRejoin - cannot store the missed commands"));
			TheGameLogic->exitGame();
			return;
		}
		m_rejoinTargetFrame = targetFrame;
		m_rejoinInfo = info;
		m_rejoinLimitFrame = (targetFrame != 0) ? targetFrame : playableFrame;
	}
	if (!m_rejoinCatchingUp) {
		return;
	}

	const UnsignedInt frame = TheGameLogic->getFrame();
	if (frame <= m_rejoinLimitFrame) {
		TheRecorder->appendRejoinCommands(frame);
		m_frameDataReady = TRUE;
		return;
	}
	if ((m_rejoinTargetFrame == 0) || (frame <= m_rejoinTargetFrame)) {
		return; // the next commands are not here yet
	}

	// Caught up: from here on we play with the others again.
	m_rejoinCatchingUp = FALSE;
	TheRecorder->endRejoinCatchUp();
	const Int runAhead = m_rejoinInfo & 0xff;
	const Int frameRate = (m_rejoinInfo >> 8) & 0xff;
	if ((runAhead > 0) && (frameRate > 0)) {
		m_runAhead = runAhead;
		m_frameRate = frameRate;
		time_t frameGrouping = ((1000 * m_runAhead) / m_frameRate) / 2;
		m_conMgr->setFrameGrouping(min(max(frameGrouping, (time_t)1), (time_t)500));
	}
	m_lastFrameCompleted = m_rejoinTargetFrame;
	m_lastExecutionFrame = 0;
	m_lastFrame = frame - 1;
	m_nextFrameTime = 0;
	m_rejoinStart = FALSE;
	m_conMgr->finishRejoin((m_rejoinInfo >> 16) & 0xff);
	DEBUG_LOG(("Network::updateRejoin - caught up, playing on from frame %d", frame));
}

void Network::liteupdate() {

#if defined(RTS_DEBUG)
	if (m_networkOn == FALSE) {
		return;
	}
#endif

	if (m_conMgr != nullptr) {
		if (m_localStatus == NETLOCALSTATUS_PREGAME) {
			m_conMgr->update(FALSE);
		} else {
			m_conMgr->update(TRUE);
		}
	}
}

void Network::endOfGameCheck() {
	if (m_conMgr != nullptr) {
		if (m_conMgr->canILeave()) {
			m_conMgr->disconnectLocalPlayer();
			TheGameLogic->exitGame();
			m_localStatus = NETLOCALSTATUS_POSTGAME;

			DEBUG_LOG(("Network::endOfGameCheck - about to show the shell"));
		}
#if defined(RTS_DEBUG)
		else {
			m_conMgr->debugPrintConnectionCommands();
		}
#endif
	}
}

Bool Network::timeForNewFrame() {
	__int64 curTime;
	QueryPerformanceCounter((LARGE_INTEGER *)&curTime);
	__int64 frameDelay = m_perfCountFreq / m_frameRate;

	/*
	 * If we're pushing up against the edge of our run ahead, we should slow the framerate down a bit
	 * to avoid being frozen by spikes in network lag.  This will happen if another user's computer is
	 * running too far behind us, so we need to slow down to let them catch up.
	 */
	if (m_conMgr != nullptr) {
		Real cushion = m_conMgr->getMinimumCushion();
		Real runAheadPercentage = m_runAhead * (TheGlobalData->m_networkRunAheadSlack / (Real)100.0); // If we are at least 50% into our slack, we need to slow down.
		if (cushion < runAheadPercentage) {
			__int64 oldFrameDelay = frameDelay;
			frameDelay += oldFrameDelay / 10; // temporarily decrease the frame rate by 20%.
//			DEBUG_LOG(("Average cushion = %f, run ahead percentage = %f.  Adjusting frameDelay from %I64d to %I64d", cushion, runAheadPercentage, oldFrameDelay, frameDelay));
			m_didSelfSlug = TRUE;
//		} else {
//			DEBUG_LOG(("Average cushion = %f, run ahead percentage = %f", cushion, runAheadPercentage));
		}
	}

	// Check to see if we can run another frame.
	if (curTime >= m_nextFrameTime) {
//		DEBUG_LOG(("Allowing a new frame, frameDelay = %I64d, curTime - m_nextFrameTime = %I64d", frameDelay, curTime - m_nextFrameTime));

//		if (m_nextFrameTime + frameDelay < curTime) {
		if ((m_nextFrameTime + (2 * frameDelay)) < curTime) {
			// If we get too far behind on our framerate we need to reset the nextFrameTime thing.
			m_nextFrameTime = curTime;
//			DEBUG_LOG(("Initializing m_nextFrameTime to %I64d", m_nextFrameTime));
		} else {
			// Set the soonest possible starting time for the next frame.
			m_nextFrameTime += frameDelay;
//			DEBUG_LOG(("m_nextFrameTime = %I64d", m_nextFrameTime));
		}

		return TRUE;
	}
//	DEBUG_LOG(("Slowing down frame rate. frame rate = %d, frame delay = %I64d, curTime - m_nextFrameTime = %I64d", m_frameRate, frameDelay, curTime - m_nextFrameTime));
	return FALSE;
}

/**
 * Returns true if the game commands for the next frame have been put on the command list.
 */
Bool Network::isFrameDataReady() {
	return (m_frameDataReady || (m_localStatus == NETLOCALSTATUS_LEFT));
}

Bool Network::isStalling()
{
	return m_isStalling;
}

/**
 * returns the number of incoming bytes per second averaged over the last 30 sec.
 */
Real Network::getIncomingBytesPerSecond()
{
	if (m_conMgr)
		return m_conMgr->getIncomingBytesPerSecond();
	else
	  return 0.0;
}

/**
 * returns the number of incoming packets per second averaged over the last 30 sec.
 */
Real Network::getIncomingPacketsPerSecond()
{
	if (m_conMgr)
		return m_conMgr->getIncomingPacketsPerSecond();
	else
	  return 0.0;
}

/**
 * returns the number of outgoing bytes per second averaged over the last 30 sec.
 */
Real Network::getOutgoingBytesPerSecond()
{
	if (m_conMgr)
		return m_conMgr->getOutgoingBytesPerSecond();
	else
	  return 0.0;
}

/**
 * returns the number of outgoing packets per second averaged over the last 30 sec.
 */
Real Network::getOutgoingPacketsPerSecond()
{
	if (m_conMgr)
		return m_conMgr->getOutgoingPacketsPerSecond();
	else
	  return 0.0;
}

/**
 * returns the number of bytes received per second that are not from a generals client averaged over 30 sec.
 */
Real Network::getUnknownBytesPerSecond()
{
	if (m_conMgr)
		return m_conMgr->getUnknownBytesPerSecond();
	else
	  return 0.0;
}

/**
 * returns the number of packets received per second that are not from a generals client averaged over 30 sec.
 */
Real Network::getUnknownPacketsPerSecond()
{
	if (m_conMgr)
		return m_conMgr->getUnknownPacketsPerSecond();
	else
	  return 0.0;
}

/**
 * returns the smallest packet arrival cushion since this was last called.
 */
UnsignedInt Network::getPacketArrivalCushion()
{
	if (m_conMgr)
		return m_conMgr->getPacketArrivalCushion();
	else
		return 0;
}

/**
 * Sends a line of chat to the other players
 */
void Network::sendChat(UnicodeString text, Int playerMask) {
	Int executionFrame = getExecutionFrame();
	m_conMgr->sendChat(text, playerMask, executionFrame);
}

/**
 * Sends a line of chat to the other players using the disconnect manager.
 */
void Network::sendDisconnectChat(UnicodeString text) {
	m_conMgr->sendDisconnectChat(text);
}

// send a file.  woohoo.
void Network::sendFile(AsciiString path, UnsignedByte playerMask, UnsignedShort commandID)
{
	m_conMgr->sendFile(path, playerMask, commandID);
}

// send a file.  woohoo.
UnsignedShort Network::sendFileAnnounce(AsciiString path, UnsignedByte playerMask)
{
	return m_conMgr->sendFileAnnounce(path, playerMask);
}

Int Network::getFileTransferProgress(Int playerID, AsciiString path)
{
	return m_conMgr->getFileTransferProgress(playerID, path);
}

Bool Network::areAllQueuesEmpty()
{
	return m_conMgr->canILeave();
}

/**
 * Quit the game now.  This should only be called from the disconnect screen.
 */
void Network::quitGame() {
	if (m_conMgr != nullptr) {
		m_conMgr->quitGame();
	}

#if !RTS_GENERALS || !RETAIL_COMPATIBLE_CRC
	// Blow up / Transfer your units when you quit.  Like a normal quit menu quit.
	GameMessage *msg = TheMessageStream->appendMessage(GameMessage::MSG_SELF_DESTRUCT);
	msg->appendBooleanArgument(TRUE);
#endif

	TheGameLogic->exitGame();
	m_localStatus = NETLOCALSTATUS_POSTGAME;
	DEBUG_LOG(("Network::quitGame - quitting game..."));
}

void Network::selfDestructPlayer(Int index)
{
	m_playersToDisconnect.push_back(index);
}


Bool Network::isPacketRouter()
{
	return m_conMgr && m_conMgr->isPacketRouter();
}

/**
 * Register a vote towards a player being disconnected.
 */
void Network::voteForPlayerDisconnect(Int slot) {
	if (m_conMgr != nullptr) {
		m_conMgr->voteForPlayerDisconnect(slot);
	}
}

void Network::updateLoadProgress( Int percent )
{
#if RTS_MULTIPLAYER_REJOIN
	if (m_rejoinStart) {
		return; // the others play already; we load alone
	}
#endif
	if (m_conMgr != nullptr) {
		m_conMgr->updateLoadProgress( percent );
	}
}

void Network::loadProgressComplete()
{
#if RTS_MULTIPLAYER_REJOIN
	if (m_rejoinStart) {
		return; // the others play already; we load alone
	}
#endif
	if (m_conMgr != nullptr) {
		m_conMgr->loadProgressComplete();
	}
}

void Network::sendTimeOutGameStart()
{
#if RTS_MULTIPLAYER_REJOIN
	if (m_rejoinStart) {
		return; // the others play already; we load alone
	}
#endif
	if (m_conMgr != nullptr) {
		m_conMgr->sendTimeOutGameStart();
	}
}


UnsignedInt Network::getLocalPlayerID()
{
if (m_conMgr != nullptr) {
		return m_conMgr->getLocalPlayerID();
	}
	return 49;
}
UnicodeString Network::getPlayerName(Int playerNum)
{
	if (playerNum == m_conMgr->getLocalPlayerID()) {
		if (m_localStatus != NETLOCALSTATUS_INGAME) {
			return UnicodeString::TheEmptyString;
		}
	}
	if (m_conMgr != nullptr) {
		return m_conMgr->getPlayerName( playerNum );
	}
	return UnicodeString::TheEmptyString;
}
Int Network::getNumPlayers()
{
	if (m_conMgr != nullptr) {
		return m_conMgr->getNumPlayers();
	}
	return -1;
}

Int Network::getSlotAverageFPS(Int slot) {
	if (m_conMgr != nullptr) {
		return m_conMgr->getSlotAverageFPS(slot);
	}
	return -1;
}

#if defined(RTS_DEBUG)
void Network::toggleNetworkOn() {
	if (m_networkOn == TRUE) {
		m_networkOn = FALSE;
	} else {
		m_networkOn = TRUE;
	}
}
#endif

void Network::notifyOthersOfCurrentFrame() {
	if (m_conMgr != nullptr) {
		m_conMgr->notifyOthersOfCurrentFrame(TheGameLogic->getFrame());
	}
}

void Network::notifyOthersOfNewFrame(UnsignedInt frame) {
	if (m_conMgr != nullptr) {
		m_conMgr->notifyOthersOfNewFrame(frame);
	}
}
