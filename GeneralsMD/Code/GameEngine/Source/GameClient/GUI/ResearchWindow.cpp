// Judgement: the research window, see ResearchWindow.h. Client only: a purchase goes out as MSG_PURCHASE_SCIENCE.

#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "Common/AudioEventRTS.h"
#include "Common/GameAudio.h"
#include "Common/MessageStream.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/PlayerTemplate.h"
#include "Common/Science.h"
#include "GameClient/ControlBar.h"
#include "GameClient/Display.h"
#include "GameClient/DisplayString.h"
#include "GameClient/DisplayStringManager.h"
#include "GameClient/GameFont.h"
#include "GameClient/GameText.h"
#include "GameClient/GameWindow.h"
#include "GameClient/GameWindowManager.h"
#include "GameClient/Image.h"
#include "GameClient/InGameUI.h"
#include "GameClient/KeyDefs.h"
#include "GameClient/Mouse.h"
#include "GameClient/ResearchWindow.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/ScriptEngine.h"

namespace
{

// All sizes below are for a window of 1580 x 880 on a screen of 1600 x 900. The tree grows from left to right and scrolls;
// the bars above and below are drawn over it and are at least as high as a card, so they hide what sticks out.
enum
{
	WIN_W = 1580, WIN_H = 880,
	TREE_TOP = 72, TREE_BOTTOM = 680,
	CARD_W = 240, CARD_H = 70, CARD_STEP_X = 260, CARD_STEP_Y = 82, CARD_X = 14, CARD_Y = 16, PAGE_GAP = 18,
	TITLE_H = 20,
	TAB_X = 14, TAB_Y = 24, TAB_W = 176, TAB_H = 46,
	SCROLL_X = 1562, SCROLL_W = 12,
	DETAIL_Y = 680, MILESTONE_Y = 748, MILESTONE_ROW = 64,
	CLOSE_X = 1534, CLOSE_Y = 20, CLOSE_SIZE = 32,
	PAGE_ALL = -1
};

const Color COLOR_TITLE = GameMakeColor(255, 214, 130, 255);
const Color COLOR_TEXT = GameMakeColor(236, 226, 204, 255);
const Color COLOR_DIM = GameMakeColor(158, 146, 124, 255);
const Color COLOR_SHADOW = GameMakeColor(0, 0, 0, 220);
const Color COLOR_GREEN = GameMakeColor(150, 222, 92, 255);
const Color COLOR_RED = GameMakeColor(232, 96, 66, 255);

/// one color for each page: start, offensive, defensive, passive
const UnsignedByte PAGE_COLORS[MAX_RESEARCH_PAGES][3] = { { 222, 178, 92 }, { 226, 84, 48 }, { 92, 160, 222 }, { 132, 196, 84 } };

Color pageColor(Int page, Int alpha = 255, Real scale = 1.0f)
{
	const UnsignedByte* c = PAGE_COLORS[page];
	return GameMakeColor(REAL_TO_INT(c[0] * scale), REAL_TO_INT(c[1] * scale), REAL_TO_INT(c[2] * scale), alpha);
}

GameWindow* s_window = nullptr;
Int s_page = PAGE_ALL;
Int s_chosen = 0;		///< the doctrine at the last look
Int s_scroll = 0;
Int s_grab = -1;		///< the scroll bar is held here (window units from its top)
ScienceType s_hover = SCIENCE_INVALID;
ScienceType s_confirm = SCIENCE_INVALID;	///< a doctrine is for the whole game and needs a second click
ScienceVec s_sciences;

typedef std::map<UnicodeString, DisplayString*> TextMap;	///< the key holds text, size and width
TextMap s_texts;

Real scaleOf()
{
	return min(TheDisplay->getWidth() / 1600.0f, TheDisplay->getHeight() / 900.0f);
}

void clearTexts()
{
	for (TextMap::iterator it = s_texts.begin(); it != s_texts.end(); ++it)
		TheDisplayStringManager->freeDisplayString(it->second);
	s_texts.clear();
}

/// Draws in units of the window and scales to the screen.
class Painter
{
public:
	Painter(Int x, Int y) : m_x(x), m_y(y), m_scale(scaleOf()) { }

	Int px(Int x) const { return m_x + REAL_TO_INT(x * m_scale); }
	Int py(Int y) const { return m_y + REAL_TO_INT(y * m_scale); }
	Int size(Int n) const { return max(1, REAL_TO_INT(n * m_scale)); }

	void fill(Int x, Int y, Int w, Int h, Color color) const { TheDisplay->drawFillRect(px(x), py(y), px(x + w) - px(x), py(y + h) - py(y), color); }
	void image(const Image* image, Int x, Int y, Int w, Int h, Color color = 0xFFFFFFFF) const
	{
		if (image)
			TheDisplay->drawImage(image, px(x), py(y), px(x + w), py(y + h), color);
	}
	void frame(Int x, Int y, Int w, Int h, Int thick, Color color) const
	{
		fill(x, y, w, thick, color);
		fill(x, y + h - thick, w, thick, color);
		fill(x, y + thick, thick, h - 2 * thick, color);
		fill(x + w - thick, y + thick, thick, h - 2 * thick, color);
	}
	/// align: 0 left, 1 center, 2 right of x. Returns the height in window units.
	Int text(const UnicodeString& text, Int x, Int y, Int points, Bool bold, Color color, Int align = 0, Int wrap = 0) const
	{
		if (text.isEmpty())
			return 0;
		UnicodeString key;
		key.format(L"%d|%d|%d|%d|", points, (Int)bold, wrap, align);
		key.concat(text);
		DisplayString*& string = s_texts[key];
		if (!string)
		{
			string = TheDisplayStringManager->newDisplayString();
			string->setFont(TheFontLibrary->getFont("Arial", max(6, REAL_TO_INT(points * m_scale + 0.5f)), bold));
			if (wrap > 0)
			{
				string->setWordWrap(size(wrap));
				string->setWordWrapCentered(align == 1);
			}
			string->setText(text);
		}
		Int w = 0, h = 0;
		string->getSize(&w, &h);
		string->draw(px(x) - (align == 1 ? w / 2 : align == 2 ? w : 0), py(y), color, COLOR_SHADOW);
		return REAL_TO_INT(h / m_scale);
	}

private:
	Int m_x, m_y;
	Real m_scale;
};

/// the looks of the tree that is shown: its images and colors
const ResearchTree* s_tree = nullptr;

const Image* treeImage(const char* name)
{
	AsciiString image = s_tree ? s_tree->m_iconPrefix : AsciiString("JGF");
	image.concat(name);
	return TheMappedImageCollection->findImageByName(image);
}

Color shadeOf(const RGBColor& color, Real scale)
{
	return GameMakeColor(min(255, REAL_TO_INT(color.red * 255 * scale + 0.5f)), min(255, REAL_TO_INT(color.green * 255 * scale + 0.5f)),
		min(255, REAL_TO_INT(color.blue * 255 * scale + 0.5f)), 255);
}
Color barColor(Real scale = 1.0f) { return s_tree ? shadeOf(s_tree->m_barColor, scale) : COLOR_SHADOW; }
Color frameColor(Real scale = 1.0f) { return s_tree ? shadeOf(s_tree->m_frameColor, scale) : COLOR_DIM; }

/// a tree can have its own names for the pages: RESEARCH:<tree>Page1 instead of RESEARCH:Page1
UnicodeString pageName(Int page)
{
	AsciiString name;
	if (s_tree)
	{
		Bool exists = FALSE;
		name.format("RESEARCH:%sPage%d", s_tree->m_name.str(), page);
		const UnicodeString text = TheGameText->fetch(name, &exists);
		if (exists)
			return text;
	}
	name.format("RESEARCH:Page%d", page);
	return TheGameText->fetch(name);
}

UnicodeString label(const char* name)
{
	return TheGameText->fetch(name);
}

UnicodeString nameOf(ScienceType science, UnicodeString* description = nullptr)
{
	UnicodeString name, text;
	TheScienceStore->getNameAndDescription(science, name, text);
	if (description)
		*description = text;
	return name;
}

const Player* localPlayer()
{
	return ThePlayerList ? ThePlayerList->getLocalPlayer() : nullptr;
}

/// the science that chooses the doctrine of this page (row 0)
ScienceType doctrineOf(Int page)
{
	for (ScienceVec::const_iterator it = s_sciences.begin(); it != s_sciences.end(); ++it)
	{
		const ScienceResearch* research = TheScienceStore->getResearch(*it);
		if (page > 0 && research->m_page == page && research->m_column == 0)
			return *it;
	}
	return SCIENCE_INVALID;
}

Int chosenPage(const Player* player)
{
	for (Int page = 1; page < MAX_RESEARCH_PAGES; ++page)
		if (player->hasScience(doctrineOf(page)))
			return page;
	return 0;
}

Bool showsBanner(const Player* player)
{
	return s_page > 0 && chosenPage(player) == 0;
}

struct Box { Int x, y, w, h; };

/// height of a page in the tree
Int pageHeight(Int page)
{
	Int row = 0;
	for (ScienceVec::const_iterator it = s_sciences.begin(); it != s_sciences.end(); ++it)
	{
		const ScienceResearch* research = TheScienceStore->getResearch(*it);
		if (research->m_page == page)
			row = max(row, research->m_row);
	}
	return row * CARD_STEP_Y / 100 + CARD_STEP_Y;
}

/// after the choice the other doctrines are gone from the window
Bool isPageOpen(Int page)
{
	const Player* player = localPlayer();
	const Int chosen = player ? chosenPage(player) : 0;
	return page <= 0 || chosen == 0 || page == chosen;
}

/// the pages of the tabs from left to right, the first one shows all
void getTabs(std::vector<Int>& pages)
{
	for (Int page = PAGE_ALL; page < MAX_RESEARCH_PAGES; ++page)
		if (isPageOpen(page))
			pages.push_back(page);
}

Bool isPageShown(Int page)
{
	return (s_page == PAGE_ALL || s_page == page) && isPageOpen(page);
}

/// where the pages start, the total height is in the last entry
void layoutPages(Int (&tops)[MAX_RESEARCH_PAGES + 1])
{
	Int y = CARD_Y;
	for (Int page = 0; page < MAX_RESEARCH_PAGES; ++page)
	{
		tops[page] = y;
		if (isPageShown(page))
			y += pageHeight(page) + PAGE_GAP;
	}
	tops[MAX_RESEARCH_PAGES] = y;
}

Int maxScroll(const Int (&tops)[MAX_RESEARCH_PAGES + 1])
{
	return max(0, tops[MAX_RESEARCH_PAGES] - (TREE_BOTTOM - TREE_TOP));
}

/// m_column is the tier (0 = the choice of the doctrine), m_row counts in hundredths so that a card can sit between two others
Box boxOf(const ScienceResearch* research, const Int (&tops)[MAX_RESEARCH_PAGES + 1])
{
	Box box;
	box.x = CARD_X + (research->m_page > 0 ? research->m_column : research->m_column - 1) * CARD_STEP_X;
	box.y = TREE_TOP - s_scroll + tops[research->m_page] + research->m_row * CARD_STEP_Y / 100;
	box.w = CARD_W;
	box.h = CARD_H;
	return box;
}

Box scrollThumb(const Int (&tops)[MAX_RESEARCH_PAGES + 1])
{
	const Int view = TREE_BOTTOM - TREE_TOP, range = maxScroll(tops);
	Box box = { SCROLL_X, TREE_TOP, SCROLL_W, view };
	if (range > 0)
	{
		box.h = view * view / (view + range);
		box.y += (view - box.h) * s_scroll / range;
	}
	return box;
}

/// what a click at this place would mean
struct Hit { ScienceType science; Int tab; Bool close; };	// tab: the page, -2 = none

Hit hitTest(Int x, Int y)
{
	Hit hit = { SCIENCE_INVALID, -2, FALSE };
	const Player* player = localPlayer();
	if (!player)
		return hit;
	if (x >= CLOSE_X && x < CLOSE_X + CLOSE_SIZE && y >= CLOSE_Y && y < CLOSE_Y + CLOSE_SIZE)
	{
		hit.close = TRUE;
		return hit;
	}
	std::vector<Int> tabs;
	getTabs(tabs);
	if (y >= TAB_Y && y < TAB_Y + TAB_H && x >= TAB_X && x < TAB_X + TAB_W * (Int)tabs.size())
	{
		hit.tab = tabs[(x - TAB_X) / TAB_W];
		return hit;
	}
	if (y < TREE_TOP || y >= TREE_BOTTOM)
		return hit;
	Int tops[MAX_RESEARCH_PAGES + 1];
	layoutPages(tops);
	for (ScienceVec::const_iterator it = s_sciences.begin(); it != s_sciences.end(); ++it)
	{
		const ScienceResearch* research = TheScienceStore->getResearch(*it);
		if (!isPageShown(research->m_page))
			continue;
		const Box box = boxOf(research, tops);
		if (x >= box.x && x < box.x + box.w && y >= box.y && y < box.y + box.h)
			hit.science = *it;
	}
	return hit;
}

void drawCard(const Painter& paint, const Player* player, ScienceType science, const ScienceResearch* research, const Box& box)
{
	static const Color tierColors[] = { COLOR_TEXT, COLOR_TEXT, GameMakeColor(111, 224, 76, 255), GameMakeColor(92, 180, 255, 255),
		GameMakeColor(201, 139, 255, 255), GameMakeColor(255, 154, 60, 255) };
	const Bool owned = player->hasScience(science);
	const Bool buyable = player->isCapableOfPurchasingScience(science);
	const Bool closed = !owned && player->isResearchExcluded(science);
	const Bool bright = owned || buyable;
	const Int page = research->m_page;

	paint.fill(box.x + 4, box.y + 5, box.w, box.h, GameMakeColor(0, 0, 0, 110));
	paint.fill(box.x, box.y, box.w, box.h, GameMakeColor(12, 10, 7, 255));
	// the title bar in the color of the page gets brighter to the right
	const Real dim = closed ? 0.35f : bright ? 1.0f : 0.62f;
	for (Int i = 0; i < 12; ++i)
		paint.fill(box.x + i * CARD_W / 12, box.y, CARD_W / 12, TITLE_H, pageColor(page, 255, dim * (0.20f + 0.028f * i)));
	if (science == s_hover)
		paint.fill(box.x, box.y, box.w, box.h, GameMakeColor(255, 255, 255, 26));

	const Int shade = bright ? 255 : closed ? 70 : 135;
	paint.image(TheMappedImageCollection->findImageByName(research->m_image), box.x + 5, box.y + 9, 66, 53, GameMakeColor(shade, shade, shade, 255));
	paint.frame(box.x + 4, box.y + 8, 68, 55, 1, GameMakeColor(0, 0, 0, 255));

	const Color textColor = closed ? GameMakeColor(104, 96, 80, 255) : bright ? COLOR_TEXT : COLOR_DIM;
	const Int x = box.x + 78;
	paint.text(nameOf(science), x, box.y + 2, 10, TRUE, textColor);

	UnicodeString line;
	if (research->m_column == 0)
		line = label("RESEARCH:Doctrine");
	else
		line.format(label("RESEARCH:Tier"), pageName(page).str(), research->m_column);
	paint.text(line, x, box.y + 24, 9, FALSE, closed ? textColor : tierColors[min(research->m_column, 5)]);

	const Int cost = TheScienceStore->getSciencePurchaseCost(science);
	if (owned)
		paint.text(label("RESEARCH:Owned"), x, box.y + 42, 9, TRUE, COLOR_GREEN);
	else if (cost == 0)
	{
		if (player->getResearchPointsSpent() < research->m_pointsSpentRequired)
			line.format(label("RESEARCH:ChooseLater"), research->m_pointsSpentRequired - player->getResearchPointsSpent());
		else
			line = label(closed ? "RESEARCH:Excluded" : s_confirm == science ? "RESEARCH:ChooseConfirm" : "RESEARCH:Choose");
		paint.text(line, x, box.y + 38, 8, buyable, buyable ? COLOR_TITLE : textColor, 0, 156);
	}
	else
	{
		paint.text(label("RESEARCH:CostLabel"), x, box.y + 42, 9, FALSE, textColor);
		for (Int i = 0; i < cost; ++i)
			paint.image(treeImage("Punkt"), x + 48 + 18 * i, box.y + 42, 16, 16,
				bright ? 0xFFFFFFFF : GameMakeColor(shade, shade, shade, 255));
	}

	if (owned)
		paint.frame(box.x, box.y, box.w, box.h, 2, COLOR_GREEN);
	else if (buyable)
	{
		// glows gently: this can be bought right now
		const Real wave = 0.72f + 0.28f * sinf((timeGetTime() % 6283) * 0.004f);
		paint.frame(box.x - 1, box.y - 1, box.w + 2, box.h + 2, science == s_hover ? 4 : 3, pageColor(page, 255, wave));
	}
	else
		paint.frame(box.x, box.y, box.w, box.h, 2, closed ? GameMakeColor(50, 43, 30, 255) : frameColor(0.7f));
}

void drawLinks(const Painter& paint, const Player* player, ScienceType science, const ScienceResearch* research, const Int (&tops)[MAX_RESEARCH_PAGES + 1])
{
	const ScienceVec* prereqs = TheScienceStore->getSciencePrereqs(science);
	const Box to = boxOf(research, tops);
	for (ScienceVec::const_iterator it = prereqs->begin(); it != prereqs->end(); ++it)
	{
		const ScienceResearch* other = TheScienceStore->getResearch(*it);
		if (!other || other->m_page != research->m_page)
			continue;
		const Box from = boxOf(other, tops);
		const Bool owned = player->hasScience(*it);
		const Color color = owned ? pageColor(research->m_page) : GameMakeColor(134, 118, 86, 255);
		const Int thick = owned ? 3 : 2, x1 = from.x + from.w, x2 = to.x, middle = (x1 + x2) / 2;
		// only the part inside the tree, a long line would show above or below the window
		const Int y1 = from.y + from.h / 2, y2 = to.y + to.h / 2;
		const Int top = max(min(y1, y2), (Int)TREE_TOP), bottom = min(max(y1, y2) + thick, (Int)TREE_BOTTOM);
		if (y1 >= TREE_TOP && y1 < TREE_BOTTOM)
			paint.fill(x1, y1, middle - x1, thick, color);
		if (bottom > top)
			paint.fill(middle, top, thick, bottom - top, color);
		if (y2 >= TREE_TOP && y2 < TREE_BOTTOM)
			paint.fill(middle, y2, x2 - middle, thick, color);
	}
}

void drawTree(const Painter& paint, const Player* player)
{
	Int tops[MAX_RESEARCH_PAGES + 1];
	layoutPages(tops);
	s_scroll = min(max(s_scroll, 0), maxScroll(tops));
	for (Int pass = 0; pass < 2; ++pass)
	{
		for (ScienceVec::const_iterator it = s_sciences.begin(); it != s_sciences.end(); ++it)
		{
			const ScienceResearch* research = TheScienceStore->getResearch(*it);
			if (!isPageShown(research->m_page))
				continue;
			const Box box = boxOf(research, tops);
			if (pass == 0)
				drawLinks(paint, player, *it, research, tops);
			else if (box.y + box.h > TREE_TOP && box.y < TREE_BOTTOM)
				drawCard(paint, player, *it, research, box);
		}
	}
	if (maxScroll(tops) > 0)
	{
		const Box thumb = scrollThumb(tops);
		paint.fill(SCROLL_X, TREE_TOP, SCROLL_W, TREE_BOTTOM - TREE_TOP, barColor(0.65f));
		paint.fill(thumb.x + 1, thumb.y, thumb.w - 2, thumb.h, s_grab >= 0 ? COLOR_TITLE : frameColor(1.06f));
	}
}

/// above one cell for each row of milestones (the next one of it), below one for each building
void drawMilestones(const Painter& paint, const Player* player, const ResearchTree* tree)
{
	std::vector<size_t> rows[2];
	for (size_t i = 0; i < tree->m_milestones.size(); ++i)
	{
		const ResearchMilestoneType type = tree->m_milestones[i].m_type;
		std::vector<size_t>& cells = rows[type == MILESTONE_OWNS ? 1 : 0];
		if (type != MILESTONE_OWNS && !cells.empty() && tree->m_milestones[cells.back()].m_type == type)
		{
			if (player->isResearchMilestoneDone(cells.back()))
				cells.back() = i;
		}
		else
			cells.push_back(i);
	}
	for (Int row = 0; row < 2; ++row)
	for (size_t i = 0; i < rows[row].size(); ++i)
	{
		const std::vector<size_t>& cells = rows[row];
		const Int step = (WIN_W - 24) / (Int)cells.size(), width = step - 8, y = MILESTONE_Y + 6 + row * MILESTONE_ROW;
		const ResearchMilestone& milestone = tree->m_milestones[cells[i]];
		const Bool reached = player->isResearchMilestoneDone(cells[i]);
		const Int x = 14 + step * i, progress = reached ? milestone.m_count : min(player->getResearchMilestoneProgress(milestone), milestone.m_count);
		paint.fill(x, y, width, 56, barColor(1.55f));
		paint.text(TheGameText->fetch(milestone.m_label), x + 9, y + 6, 9, TRUE, reached ? COLOR_GREEN : COLOR_TEXT);
		if (reached)
			paint.image(treeImage("Haken"), x + width - 26, y + 24, 18, 18, COLOR_GREEN);
		else
		{
			for (Int p = 0; p < milestone.m_points; ++p)
				paint.image(treeImage("Punkt"), x + width - 24 - 17 * p, y + 24, 16, 16);
			UnicodeString count;
			count.format(L"%d / %d", progress, milestone.m_count);
			paint.text(count, x + 9, y + 25, 9, FALSE, COLOR_DIM);
		}
		paint.fill(x + 9, y + 46, width - 18, 5, GameMakeColor(0, 0, 0, 255));
		paint.fill(x + 9, y + 46, (Int)((width - 18) * (Real)progress / max(1, milestone.m_count)), 5, reached ? COLOR_GREEN : pageColor(0));
	}
}

void drawTabs(const Painter& paint, const Player* player)
{
	const Int chosen = chosenPage(player);
	std::vector<Int> tabs;
	getTabs(tabs);
	for (size_t tab = 0; tab < tabs.size(); ++tab)
	{
		const Int page = tabs[tab], x = TAB_X + (Int)tab * TAB_W;
		const Bool active = page == s_page, closed = chosen != 0 && page >= 0 && page != chosen;
		const Color color = page < 0 ? frameColor(1.17f) : closed ? GameMakeColor(80, 72, 58, 255) : pageColor(page);
		if (active)
			paint.fill(x, TAB_Y, TAB_W - 6, TAB_H, page < 0 ? frameColor(0.55f) : pageColor(page, 255, 0.42f));
		paint.fill(x, TAB_Y, TAB_W - 6, 3, color);
		AsciiString icon;
		icon.format("Doktrin%d", page);
		paint.image(treeImage(icon.str()), x + 10, TAB_Y + 10, 28, 28, color);
		paint.text(page < 0 ? label("RESEARCH:PageAll") : pageName(page), x + 46, TAB_Y + 14, 13, TRUE, closed ? COLOR_DIM : active ? COLOR_TITLE : COLOR_TEXT);
		if (page > 0 && page == chosen)
			paint.image(treeImage("Haken"), x + TAB_W - 32, TAB_Y + 14, 20, 20, COLOR_GREEN);
	}
}

void drawDetails(const Painter& paint, const Player* player)
{
	const Int x = 18, y = DETAIL_Y + 8;
	if (s_hover == SCIENCE_INVALID)
	{
		paint.text(label("RESEARCH:Hint"), x, y + 16, 11, FALSE, COLOR_DIM);
		return;
	}
	const ScienceResearch* research = TheScienceStore->getResearch(s_hover);
	UnicodeString description, status;
	paint.text(nameOf(s_hover, &description), x, y, 14, TRUE, COLOR_TITLE);
	paint.text(description, x, y + 28, 11, FALSE, COLOR_TEXT, 0, 1040);

	Color color = COLOR_RED;
	if (player->hasScience(s_hover))
	{
		status = label("RESEARCH:Owned");
		color = COLOR_GREEN;
	}
	else if (player->isResearchExcluded(s_hover))
		status = label("RESEARCH:Excluded");
	else if (player->isCapableOfPurchasingScience(s_hover))
	{
		status = label(research->m_column == 0 ? (s_confirm == s_hover ? "RESEARCH:ChooseConfirm" : "RESEARCH:Choose") : "RESEARCH:ClickToBuy");
		color = COLOR_GREEN;
	}
	else if (!TheScienceStore->playerHasPrereqsForScience(player, s_hover))
	{
		UnicodeString missing;
		const ScienceVec* prereqs = TheScienceStore->getSciencePrereqs(s_hover);
		for (ScienceVec::const_iterator it = prereqs->begin(); it != prereqs->end(); ++it)
		{
			if (player->hasScience(*it))
				continue;
			if (!missing.isEmpty())
				missing.concat(L", ");
			missing.concat(nameOf(*it));
		}
		status.format(label("RESEARCH:Needs"), missing.str());
	}
	else if (player->getResearchPointsSpent() < research->m_pointsSpentRequired)
		status.format(label("RESEARCH:ChooseLater"), research->m_pointsSpentRequired - player->getResearchPointsSpent());
	else
		status = label("RESEARCH:NoPoints");
	paint.text(status, WIN_W - 18, y + 16, 12, TRUE, color, 2);
}

void drawResearch(GameWindow* window, WinInstanceData* /*instData*/)
{
	const Player* player = localPlayer();
	const ResearchTree* tree = player ? player->getResearchTree() : nullptr;
	if (!tree)
		return;
	s_tree = tree;

	if (s_chosen != chosenPage(player))
	{
		// the doctrine is chosen: go on with its page
		s_chosen = chosenPage(player);
		s_page = s_chosen > 0 ? s_chosen : (Int)PAGE_ALL;
		s_scroll = 0;
	}
	if (s_texts.size() > 600)
		clearTexts();

	Int x, y;
	window->winGetScreenPosition(&x, &y);
	const Painter paint(x, y);

	if (TheMouse)
	{
		const ICoord2D& mouse = TheMouse->getMouseStatus()->pos;
		const Real scale = scaleOf();
		s_hover = hitTest(REAL_TO_INT((mouse.x - x) / scale), REAL_TO_INT((mouse.y - y) / scale)).science;
	}
	if (s_confirm != SCIENCE_INVALID && s_hover != s_confirm)
		s_confirm = SCIENCE_INVALID;

	TheDisplay->drawFillRect(0, 0, TheDisplay->getWidth(), TheDisplay->getHeight(), GameMakeColor(0, 0, 0, 130));
	paint.image(TheMappedImageCollection->findImageByName(tree->m_background), 0, 0, WIN_W, WIN_H);
	drawTree(paint, player);

	const Color line = frameColor();
	paint.fill(0, 0, WIN_W, TREE_TOP, barColor());
	paint.fill(0, TREE_TOP - 2, WIN_W, 2, line);
	drawTabs(paint, player);
	UnicodeString points;
	points.format(L"%d", player->getSciencePurchasePoints());
	paint.text(label("RESEARCH:Points"), 1430, 27, 13, TRUE, COLOR_TEXT, 2);
	paint.image(treeImage("Punkt"), 1438, 20, 32, 32);
	paint.text(points, 1476, 17, 22, TRUE, player->getSciencePurchasePoints() > 0 ? COLOR_GREEN : COLOR_DIM);
	const Int seconds = player->getSecondsToResearchPoint();
	if (seconds >= 0)
	{
		UnicodeString next;
		next.format(label("RESEARCH:NextPoint"), seconds / 60, seconds % 60);
		paint.text(next, 1430, 48, 9, FALSE, COLOR_DIM, 2);
	}
	paint.fill(CLOSE_X, CLOSE_Y, CLOSE_SIZE, CLOSE_SIZE, GameMakeColor(112, 36, 22, 255));
	paint.frame(CLOSE_X, CLOSE_Y, CLOSE_SIZE, CLOSE_SIZE, 2, GameMakeColor(210, 120, 70, 255));
	paint.text(UnicodeString(L"X"), CLOSE_X + CLOSE_SIZE / 2 + 1, CLOSE_Y + 5, 14, TRUE, COLOR_TEXT, 1);

	paint.fill(0, DETAIL_Y, WIN_W, MILESTONE_Y - DETAIL_Y, barColor(0.85f));
	paint.fill(0, DETAIL_Y, WIN_W, 2, line);
	paint.fill(0, MILESTONE_Y, WIN_W, WIN_H - MILESTONE_Y, barColor(0.5f));
	paint.fill(0, MILESTONE_Y, WIN_W, 1, line);
	drawDetails(paint, player);
	drawMilestones(paint, player, tree);
	paint.frame(0, 0, WIN_W, WIN_H, 3, line);
}

void click(Int x, Int y)
{
	const Player* player = localPlayer();
	const Hit hit = hitTest(x, y);
	if (hit.close)
	{
		ResearchWindow::hide();
		return;
	}
	if (hit.tab >= PAGE_ALL)
	{
		if (hit.tab != s_page)
		{
			AudioEventRTS sound("GUIClick");
			TheAudio->addAudioEvent(&sound);
		}
		s_page = hit.tab;
		s_scroll = 0;
		s_confirm = SCIENCE_INVALID;
		return;
	}
	if (hit.science == SCIENCE_INVALID || !player || !player->isCapableOfPurchasingScience(hit.science))
		return;

	AudioEventRTS sound("GUIClick");
	TheAudio->addAudioEvent(&sound);
	if (TheScienceStore->getResearch(hit.science)->m_column == 0 && s_confirm != hit.science)
	{
		s_confirm = hit.science;
		return;
	}
	s_confirm = SCIENCE_INVALID;
	GameMessage* msg = TheMessageStream->appendMessage(GameMessage::MSG_PURCHASE_SCIENCE);
	msg->appendIntegerArgument(hit.science);
}

void dragScroll(Int y)
{
	if (s_grab < 0)
		return;
	Int tops[MAX_RESEARCH_PAGES + 1];
	layoutPages(tops);
	const Int way = TREE_BOTTOM - TREE_TOP - scrollThumb(tops).h;
	if (way > 0)
		s_scroll = min(max((y - s_grab - TREE_TOP) * maxScroll(tops) / way, 0), maxScroll(tops));
}

WindowMsgHandledType researchInput(GameWindow* window, UnsignedInt msg, WindowMsgData mData1, WindowMsgData /*mData2*/)
{
	Int left, top;
	window->winGetScreenPosition(&left, &top);
	const Real scale = scaleOf();
	const Int x = REAL_TO_INT(((Int)LOLONGTOSHORT(mData1) - left) / scale), y = REAL_TO_INT(((Int)HILONGTOSHORT(mData1) - top) / scale);
	switch (msg)
	{
		case GWM_MOUSE_ENTERING:
			// get rid of any building placement mode
			if (TheInGameUI)
				TheInGameUI->placeBuildAvailable(nullptr, nullptr);
			break;

		case GWM_WHEEL_UP:
			s_scroll -= CARD_STEP_Y;	// drawTree keeps it in range
			break;

		case GWM_WHEEL_DOWN:
			s_scroll += CARD_STEP_Y;
			break;

		case GWM_LEFT_DOWN:
			if (x >= SCROLL_X - 4 && y >= TREE_TOP && y < TREE_BOTTOM)
			{
				Int tops[MAX_RESEARCH_PAGES + 1];
				layoutPages(tops);
				const Box thumb = scrollThumb(tops);
				s_grab = y >= thumb.y && y < thumb.y + thumb.h ? y - thumb.y : thumb.h / 2;
				dragScroll(y);
			}
			break;

		case GWM_LEFT_DRAG:
			dragScroll(y);
			break;

		case GWM_LEFT_UP:
			if (s_grab >= 0)
				s_grab = -1;
			else
				click(x, y);
			break;

		case GWM_RIGHT_UP:
			ResearchWindow::hide();
			break;

		case GWM_CHAR:
			if ((UnsignedByte)mData1 == KEY_ESC)
				ResearchWindow::hide();
			break;
	}
	return MSG_HANDLED;
}

WindowMsgHandledType researchSystem(GameWindow* /*window*/, UnsignedInt msg, WindowMsgData mData1, WindowMsgData mData2)
{
	switch (msg)
	{
		case GWM_INPUT_FOCUS:
			// the keyboard stays with the game
			if (mData1 == TRUE)
				*(Bool*)mData2 = FALSE;
			return MSG_HANDLED;

		case GWM_DESTROY:
			s_window = nullptr;
			return MSG_HANDLED;
	}
	return MSG_IGNORED;
}

} // namespace

//-------------------------------------------------------------------------------------------------
Bool ResearchWindow::isAvailable()
{
	const Player* player = localPlayer();
	return player && player->getResearchTree() != nullptr;
}

//-------------------------------------------------------------------------------------------------
Bool ResearchWindow::isVisible()
{
	return s_window && !s_window->winIsHidden();
}

//-------------------------------------------------------------------------------------------------
void ResearchWindow::show()
{
	if (TheScriptEngine->isGameEnding() || !isAvailable() || isVisible())
		return;

	const Player* player = localPlayer();
	TheScienceStore->getResearchSciences(player->getResearchTree(), player->getSide(), s_sciences);

	const Real scale = scaleOf();
	const Int width = REAL_TO_INT(WIN_W * scale), height = REAL_TO_INT(WIN_H * scale);
	const Int x = (TheDisplay->getWidth() - width) / 2, y = (TheDisplay->getHeight() - height) / 2;
	clearTexts();	// the resolution may have changed
	if (!s_window)
	{
		s_window = TheWindowManager->winCreate(nullptr, WIN_STATUS_ENABLED | WIN_STATUS_HIDDEN, x, y, width, height, researchSystem);
		if (!s_window)
			return;
		s_window->winSetDrawFunc(drawResearch);
		s_window->winSetInputFunc(researchInput);
	}
	s_window->winSetPosition(x, y);
	s_window->winSetSize(width, height);
	s_chosen = chosenPage(player);
	s_page = s_chosen > 0 ? s_chosen : (Int)PAGE_ALL;
	s_scroll = 0;
	s_grab = -1;
	s_hover = s_confirm = SCIENCE_INVALID;
	s_window->winHide(FALSE);
	s_window->winBringToTop();
}

//-------------------------------------------------------------------------------------------------
void ResearchWindow::hide()
{
	if (s_window)
		s_window->winHide(TRUE);
	clearTexts();
}

//-------------------------------------------------------------------------------------------------
void ResearchWindow::destroy()
{
	clearTexts();
	if (s_window)
	{
		TheWindowManager->winDestroy(s_window);
		s_window = nullptr;
	}
	s_sciences.clear();
}

//-------------------------------------------------------------------------------------------------
Int ResearchWindow::getProgress()
{
	const Player* player = localPlayer();
	const ResearchTree* tree = player ? player->getResearchTree() : nullptr;
	Int best = 0;
	if (tree)
		for (size_t i = 0; i < tree->m_milestones.size(); ++i)
			if (!player->isResearchMilestoneDone(i))
				best = max(best, (Int)min(100.0f, 100.0f * player->getResearchMilestoneProgress(tree->m_milestones[i]) / max(1, tree->m_milestones[i].m_count)));
	return best;
}
