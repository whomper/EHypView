/* SPDX-License-Identifier: GPL-2.0-or-later
 * Copyright (C) 2026 AERA | Erez Yaary */
/*
 * EHypView - the menu bar: EHypView's titles and items, built by the
 * AERA programs' shared builder (common/ui/mbar.c, which started here).
 *
 * menu_build() only fills in an OBJECT tree; it makes no AES calls, so
 * tests/test_menu.c checks the tree on the host.
 */
#ifndef EHV_MENU_H
#define EHV_MENU_H

#include "gem.h"
#include "mbar.h"
#include "bookmark.h"

/* the Window menu's lines: the viewers and the library (Erez, 14 Nov
   2026; EWeb 1.11's) */
#define MENU_WINDOWS 7
#define MENU_WIN_LABEL 30          /* a title shown in it: winset.c's WINSET_TITLE - 1 */

/* commands */
enum {
	CMD_NONE = 0,
	CMD_ABOUT,
	CMD_OPEN,
	CMD_LIBRARY,
	CMD_CLOSE,
	CMD_QUIT,
	CMD_BACK,
	CMD_HOME,
	CMD_INDEX,
	CMD_TOC,
	CMD_HELP,
	CMD_PREV,
	CMD_NEXT,
	CMD_FONT,
	CMD_LARGER,
	CMD_SMALLER,
	CMD_CUT,
	CMD_COPY,
	CMD_PASTE,
	CMD_NEWWIN,                    /* a new viewer window, same page */
	CMD_LINKWIN,                   /* the selected link in a new window */
	CMD_BM_ADD,
	CMD_BM_REMOVE,
	CMD_FORWARD,                   /* forward again after Back */
	CMD_SEEALSO,                   /* the page's @xref list, as a menu */
	CMD_SETTINGS,                  /* the Settings dialog (EHYPVIEW.INF) */
	CMD_GUIDE,                     /* EHypView's own guide, EHYPVIEW.HYP */
	CMD_NEXTWIN,                   /* ^W: the next of its windows on top */
	CMD_LINKTAB,                   /* the selected link in a new tab */
	CMD_KEYS,                      /* Keys...: the guide's Keys page */
	CMD_LOG,                       /* Write a log: LOG=, ticked (guidelines 6.5) */
	CMD_BM0,                       /* open bookmark 0 ... */
	CMD_WIN0 = CMD_BM0 + BM_MAX,   /* the Window menu's first line ... */
	CMD_COUNT = CMD_WIN0 + MENU_WINDOWS
};

/* the menu bar itself is the shared builder's (common/ui/mbar.c) */
typedef MBAR ehv_menu;

/*
 * Build the menu tree for character cells cw x ch on a screen of
 * screen_w x screen_h pixels, with the bookmarks bm (may be NULL) in
 * the Bookmarks menu.  Returns 0, or -1 when out of memory.  Built
 * again whenever the bookmarks change.
 */
int menu_build(ehv_menu *m, const ehv_bookmarks *bm, short cw, short ch, short screen_w, short screen_h);
void menu_free(ehv_menu *m);

/* the object of a command, or -1 */
short menu_object(const ehv_menu *m, int cmd);

/* the command of a selected item */
int menu_command(const ehv_menu *m, short item);

/*
 * The Window menu as it is now: n windows (0 to MENU_WINDOWS), oldest
 * first, their titles in title[], the one in front at index front (-1:
 * none of them). Its lines are written in the tree, those not used hidden
 * and the drop-down cut to the rest: no AES call, the AES draws it so
 * the next time it drops. With none, one line says so, not chosen.
 */
void menu_windows(ehv_menu *m, const char *const *title, int n, int front);

/* "open", "next", ... for the log */
const char *menu_command_name(int cmd);

#endif
