/* SPDX-License-Identifier: GPL-2.0-or-later
 * Copyright (C) 2026 AERA | Erez Yaary */
/*
 * EHypView - the menu bar: its titles, items and shortcuts, built by
 * the AERA programs' shared builder (common/ui/mbar.c), which started
 * here.
 */
#include <stdio.h>
#include <string.h>
#include "menu.h"

/* the separator and the accessories' slots are added by the builder */
static const MBAR_ITEM desk_items[] = {
	{ "About EHypView...", NULL, CMD_ABOUT },
	{ NULL, NULL, CMD_NONE }
};

/* the windows' commands are in the Window menu (decided 3 Dec 2026;
   guidelines 3.1): File keeps Quit, last under its line */
static const MBAR_ITEM file_items[] = {
	{ "Open hypertext...", "^O", CMD_OPEN },
	{ "Library and search", "^L", CMD_LIBRARY },
	{ "-", NULL, CMD_NONE },
	{ "Quit", "^Q", CMD_QUIT },
	{ NULL, NULL, CMD_NONE }
};

static const MBAR_ITEM edit_items[] = {
	{ "Cut", "^X", CMD_CUT },
	{ "Copy", "^C", CMD_COPY },
	{ "Paste", "^V", CMD_PASTE },
	{ NULL, NULL, CMD_NONE }
};

/* \x01 is the Shift arrow in the Atari character set */
static const MBAR_ITEM view_items[] = {
	{ "Larger text", "^+", CMD_LARGER },
	{ "Smaller text", "^-", CMD_SMALLER },
	{ NULL, NULL, CMD_NONE }
};

static const MBAR_ITEM opt_items[] = {
	{ "Settings...", "^,", CMD_SETTINGS },
	{ "Font...", NULL, CMD_FONT },
	{ "-", NULL, CMD_NONE },
	{ "Write a log", NULL, CMD_LOG },          /* last (3.1, 6.5) */
	{ NULL, NULL, CMD_NONE }
};

static const MBAR_ITEM help_items[] = {
	{ "EHypView help", NULL, CMD_GUIDE },
	{ "Keys...", NULL, CMD_KEYS },
	{ NULL, NULL, CMD_NONE }
};

static const MBAR_ITEM nav_items[] = {
	{ "Back", "Undo", CMD_BACK },
	{ "Forward", "\x01Undo", CMD_FORWARD },
	{ "Link in new window", "\x01Return", CMD_LINKWIN },
	{ "Link in new tab", "^Return", CMD_LINKTAB },
	{ "-", NULL, CMD_NONE },
	{ "Main page", "^Home", CMD_HOME },
	{ "Contents", "^T", CMD_TOC },
	{ "Index", "\x01^T", CMD_INDEX },
	{ "Help page", "Help", CMD_HELP },
	{ "See also...", NULL, CMD_SEEALSO },
	{ "-", NULL, CMD_NONE },
	{ "Previous page", "^Left", CMD_PREV },
	{ "Next page", "^Right", CMD_NEXT },
	{ NULL, NULL, CMD_NONE }
};

/* the bookmarks themselves follow these, a line each */
#define BM_FIXED 2
#define BM_LABEL 32                /* a title shown in the menu is cut to this */
static MBAR_ITEM bm_items[BM_FIXED + 1 + BM_MAX + 1] = {
	{ "Add bookmark", "^D", CMD_BM_ADD },
	{ "Remove bookmark", NULL, CMD_BM_REMOVE }
};
static char bm_label[BM_MAX][BM_LABEL + 4];

/* the Window menu: the windows' commands, a line, then the windows'
   lines written by menu_windows, the widest title setting its width */
#define WIN_FIXED 4
static char win_blank[MENU_WIN_LABEL + 1];
static MBAR_ITEM win_items[WIN_FIXED + MENU_WINDOWS + 1] = {
	{ "New window", "^N", CMD_NEWWIN },
	{ "Close window", "^U", CMD_CLOSE },
	{ "Next window", "^W", CMD_NEXTWIN },
	{ "-", NULL, CMD_NONE }
};

/* the guidelines' order (3.1): the Desk menu (under the program's name,
   as ECal's), File, Edit, View, the app's, Options, Help */
static const MBAR_TITLE titles[] = {
	{ " EHypView ", desk_items },
	{ " File ", file_items },
	{ " Edit ", edit_items },
	{ " View ", view_items },
	{ " Navigate ", nav_items },
	{ " Bookmarks ", bm_items },
	{ " Window ", win_items },
	{ " Options ", opt_items },
	{ " Help ", help_items },
	{ NULL, NULL }
};

int menu_build(ehv_menu *m, const ehv_bookmarks *bm, short cw, short ch, short screen_w, short screen_h)
{
	unsigned int i, n = BM_FIXED;

	if (bm != NULL && bm->n > 0)
	{
		bm_items[n].text = "-";
		bm_items[n].key = NULL;
		bm_items[n++].cmd = CMD_NONE;
		for (i = 0; i < bm->n && i < BM_MAX; i++)
		{
			size_t len = strlen(bm->b[i].title);

			if (len > BM_LABEL)
				sprintf(bm_label[i], "%.*s...", BM_LABEL - 3, bm->b[i].title);
			else
				strcpy(bm_label[i], bm->b[i].title);
			bm_items[n].text = bm_label[i];
			bm_items[n].key = NULL;
			bm_items[n++].cmd = CMD_BM0 + (int) i;
		}
	}
	bm_items[n].text = NULL;
	memset(win_blank, ' ', MENU_WIN_LABEL);
	for (i = 0; i < MENU_WINDOWS; i++)
	{
		win_items[WIN_FIXED + i].text = win_blank;
		win_items[WIN_FIXED + i].key = NULL;
		win_items[WIN_FIXED + i].cmd = CMD_WIN0 + (int) i;
	}
	win_items[WIN_FIXED + MENU_WINDOWS].text = NULL;
	return mbar_build(m, titles, cw, ch, screen_w, screen_h);
}

void menu_windows(ehv_menu *m, const char *const *title, int n, int front)
{
	int i;
	short drop = -1, first = mbar_object(m, CMD_WIN0);

	if (first < 0)
		return;
	for (i = 0; i < MENU_WINDOWS; i++)
	{
		OBJECT *o = &m->tree[first + i];
		char *t = (char *) o->ob_spec + 2;      /* "  Title      " */
		const char *s = i < n ? title[i] : i == 0 ? "No window" : "";
		size_t len = strlen(s);

		memset(t, ' ', MENU_WIN_LABEL);
		if (len > MENU_WIN_LABEL)
		{
			memcpy(t, s, MENU_WIN_LABEL - 3);
			memcpy(t + MENU_WIN_LABEL - 3, "...", 3);
		} else
			memcpy(t, s, len);
		o->ob_state = (unsigned short) ((i == front ? CHECKED : 0) | (n == 0 && i == 0 ? DISABLED : 0));
		if (i < (n > 0 ? n : 1))
			o->ob_flags &= (unsigned short) ~HIDETREE;
		else
			o->ob_flags |= HIDETREE;
		if (i == MENU_WINDOWS - 1)
			drop = o->ob_next;              /* the last line's next: its drop-down */
	}
	m->tree[drop].ob_height = (short) ((WIN_FIXED + (n > 0 ? n : 1)) * m->tree[first].ob_height);
}

void menu_free(ehv_menu *m)
{
	mbar_free(m);
}

short menu_object(const ehv_menu *m, int cmd)
{
	return mbar_object(m, cmd);
}

int menu_command(const ehv_menu *m, short item)
{
	return mbar_command(m, item);
}

const char *menu_command_name(int cmd)
{
	static const char *const names[CMD_BM0] = {
		"none", "about", "open", "library", "close", "quit",
		"back", "home", "index", "toc", "help", "prev", "next",
		"font", "larger", "smaller", "cut", "copy", "paste",
		"new-window", "link-window", "bookmark-add", "bookmark-remove",
		"forward", "see-also", "settings", "guide", "next-window", "link-tab", "keys", "log"
	};

	if (cmd >= CMD_WIN0 && cmd < CMD_COUNT)
		return "window";
	if (cmd >= CMD_BM0 && cmd < CMD_WIN0)
		return "bookmark";
	return cmd > CMD_NONE && cmd < CMD_BM0 ? names[cmd] : "none";
}
