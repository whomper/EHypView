/* SPDX-License-Identifier: GPL-2.0-or-later
 * Copyright (C) 2026 AERA | Erez Yaary */
/*
 * EHypView tests for the menu tree (src/gem/menu.c): the AES walks it
 * by ob_next/ob_head/ob_tail, so a broken link hangs the machine.
 *
 *   test_menu
 */
#include <stdio.h>
#include <string.h>
#include "menu.h"

static int failures, checks;

#define CHECK(cond) do { \
	checks++; \
	if (!(cond)) { \
		failures++; \
		printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #cond); \
	} \
} while (0)

static int visits[200];

/* walk the children of `parent` the way the AES does */
static int walk(const OBJECT *t, short n, short parent, int depth)
{
	short c;
	int count = 0;

	if (depth > 4)
		return -1000;
	if (t[parent].ob_head == -1)
		return t[parent].ob_tail == -1 ? 0 : -1000;
	for (c = t[parent].ob_head; c != parent; c = t[c].ob_next)
	{
		int sub;

		if (c < 0 || c >= n || count > n)
			return -1000;
		visits[c]++;
		sub = walk(t, n, c, depth + 1);
		if (sub < 0)
			return sub;
		count += 1 + sub;
		if (t[c].ob_next == parent && t[parent].ob_tail != c)
			return -1000;
	}
	return count;
}

static const char *text(const OBJECT *o)
{
	return (const char *) o->ob_spec;
}

static int ends_with(const char *s, const char *end)
{
	size_t n = strlen(s), m = strlen(end);

	return n >= m && strcmp(s + n - m, end) == 0;
}

/* two bookmarks, the second with a title too long for the menu */
static ehv_bookmarks two = {
	{
		{ "C:\\A.HYP", "Main", "A - Main" },
		{ "C:\\B.HYP", "Start", "A title much longer than the menu shows it" }
	},
	2
};

static void test_tree(short cw, short ch, short sw, short sh)
{
	ehv_menu m;
	const OBJECT *t;
	short i, screen, title, drop;
	int lastobs = 0;

	CHECK(menu_build(&m, &two, cw, ch, sw, sh) == 0);
	t = m.tree;
	CHECK(m.ntitles == 9);

	/* every object reached exactly once from the root */
	memset(visits, 0, sizeof(visits));
	CHECK(walk(t, m.nobjects, 0, 0) == m.nobjects - 1);
	for (i = 1; i < m.nobjects; i++)
		CHECK(visits[i] == 1);
	for (i = 0; i < m.nobjects; i++)
		if (t[i].ob_flags & LASTOB)
			lastobs++;
	CHECK(lastobs == 1 && (t[m.nobjects - 1].ob_flags & LASTOB));

	/* root: the bar, then the screen */
	CHECK(t[0].ob_next == -1 && t[0].ob_head == 1);
	screen = t[0].ob_tail;
	CHECK(t[1].ob_next == screen && t[1].ob_type == G_BOX && t[1].ob_head == 2);
	CHECK(t[screen].ob_type == G_IBOX && t[screen].ob_y == t[1].ob_height);
	CHECK(t[0].ob_width == sw && t[0].ob_height == sh);

	/* the titles, one drop-down each, in the same order */
	title = t[2].ob_head;
	drop = t[screen].ob_head;
	for (i = 0; i < m.ntitles; i++)
	{
		short it, n = 0, x = (short) (t[2].ob_x + t[title].ob_x);

		CHECK(t[title].ob_type == G_TITLE && t[title].ob_height == t[1].ob_height);
		CHECK(t[drop].ob_type == G_BOX);
		/* below its title when there is room, always on the screen */
		CHECK(t[drop].ob_x >= 0 && t[drop].ob_x + t[drop].ob_width <= sw);
		if (x + t[drop].ob_width <= sw)
			CHECK(t[drop].ob_x == x);
		for (it = t[drop].ob_head; it != drop; it = t[it].ob_next, n++)
		{
			CHECK(t[it].ob_type == G_STRING);
			CHECK(t[it].ob_y == n * ch && t[it].ob_width == t[drop].ob_width);
			CHECK((short) strlen(text(&t[it])) * cw <= t[drop].ob_width);
			if (text(&t[it])[0] == '-')
				CHECK(t[it].ob_state & DISABLED);
		}
		CHECK(t[drop].ob_height == n * ch);
		if (i == 0)
			CHECK(n == 8);                      /* About, separator, six accessories */
		title = t[title].ob_next;
		drop = t[drop].ob_next;
	}
	CHECK(title == 2 && drop == screen);
	CHECK(strcmp(text(&t[t[2].ob_head]), " EHypView ") == 0);

	/* commands: every one, a bookmark's only while there is one */
	for (i = CMD_ABOUT; i < CMD_COUNT; i++)
	{
		short o = menu_object(&m, i);

		if (i >= CMD_BM0 + (short) two.n && i < CMD_WIN0)
		{
			CHECK(o == -1);
			continue;
		}
		CHECK(o > 0 && menu_command(&m, o) == i && t[o].ob_type == G_STRING);
		CHECK(!(t[o].ob_state & DISABLED));
	}
	CHECK(strncmp(text(&t[menu_object(&m, CMD_BM0)]), "  A - Main", 10) == 0);
	CHECK(strstr(text(&t[menu_object(&m, CMD_BM0 + 1)]), "A title much longer than the ...") != NULL);
	CHECK(ends_with(text(&t[menu_object(&m, CMD_NEWWIN)]), "^N "));
	CHECK(ends_with(text(&t[menu_object(&m, CMD_BM_ADD)]), "^D "));
	CHECK(strcmp(menu_command_name(CMD_BM0 + 1), "bookmark") == 0);
	CHECK(strcmp(menu_command_name(CMD_WIN0 + 2), "window") == 0);
	/* the Window menu (decided 14 Nov 2026): the windows oldest first,
	   the one in front ticked, the lines not used hidden and the
	   drop-down cut to the rest; with none, one line, not chosen */
	{
		static const char *const three[] = { " A - Main ", "Hypertexts",
			"A window title much longer than the Window menu shows it" };
		short w0 = menu_object(&m, CMD_WIN0), wdrop = t[w0 + MENU_WINDOWS - 1].ob_next;

		short nw = menu_object(&m, CMD_NEWWIN), quit = menu_object(&m, CMD_QUIT);

		/* the windows' commands in it, a line, then the windows; File's
		   Quit last (decided 3 Dec 2026) */
		CHECK(w0 > 0 && t[wdrop].ob_type == G_BOX && t[wdrop].ob_head == nw);
		CHECK(menu_object(&m, CMD_CLOSE) == nw + 1 && menu_object(&m, CMD_NEXTWIN) == nw + 2 && w0 == nw + 4);
		CHECK(text(&t[nw + 3])[0] == '-' && (t[nw + 3].ob_state & DISABLED));
		CHECK(t[t[quit].ob_next].ob_tail == quit && text(&t[quit - 1])[0] == '-');
		menu_windows(&m, three, 3, 1);
		CHECK(strncmp(text(&t[w0]), "   A - Main ", 12) == 0);
		CHECK(strncmp(text(&t[w0 + 1]), "  Hypertexts ", 13) == 0);
		CHECK(strstr(text(&t[w0 + 2]), "  A window title much longer ...") != NULL);
		CHECK(strlen(text(&t[w0 + 2])) == strlen(text(&t[w0])));    /* the width kept */
		CHECK(!(t[w0].ob_state & CHECKED) && (t[w0 + 1].ob_state & CHECKED) && !(t[w0 + 2].ob_state & CHECKED));
		for (i = 0; i < MENU_WINDOWS; i++)
			CHECK(!(t[w0 + i].ob_flags & HIDETREE) == (i < 3));
		CHECK(t[wdrop].ob_height == (4 + 3) * ch);
		menu_windows(&m, three, 0, -1);
		CHECK(strncmp(text(&t[w0]), "  No window ", 12) == 0 && (t[w0].ob_state & DISABLED));
		CHECK(!(t[w0].ob_flags & HIDETREE) && (t[w0 + 1].ob_flags & HIDETREE) && t[wdrop].ob_height == (4 + 1) * ch);
		menu_windows(&m, three, 1, -1);
		CHECK(!(t[w0].ob_state & (DISABLED | CHECKED)) && t[wdrop].ob_height == (4 + 1) * ch);
	}
	CHECK(strcmp(menu_command_name(CMD_LINKWIN), "link-window") == 0);
	/* the titles in the guidelines' order */
	{
		short ti = t[2].ob_head;
		static const char *const want[] = { " EHypView ", " File ", " Edit ", " View ", " Navigate ", " Bookmarks ",
						    " Window ", " Options ", " Help " };

		for (i = 0; i < 9; i++, ti = t[ti].ob_next)
			CHECK(strcmp(text(&t[ti]), want[i]) == 0);
	}
	CHECK(menu_object(&m, CMD_NONE) == -1);
	CHECK(strcmp(menu_command_name(CMD_OPEN), "open") == 0 && strcmp(menu_command_name(CMD_NEXT), "next") == 0);
	CHECK(strcmp(menu_command_name(CMD_COUNT), "none") == 0 && strcmp(menu_command_name(-1), "none") == 0);
	CHECK(menu_command(&m, 0) == CMD_NONE && menu_command(&m, 1) == CMD_NONE);
	CHECK(menu_command(&m, -1) == CMD_NONE && menu_command(&m, m.nobjects) == CMD_NONE);
	CHECK(strncmp(text(&t[menu_object(&m, CMD_QUIT)]), "  Quit", 6) == 0);
	CHECK(ends_with(text(&t[menu_object(&m, CMD_QUIT)]), "^Q "));
	CHECK(ends_with(text(&t[menu_object(&m, CMD_NEXT)]), "^Right "));
	CHECK(ends_with(text(&t[menu_object(&m, CMD_LARGER)]), "^+ "));
	CHECK(strcmp(menu_command_name(CMD_SMALLER), "smaller") == 0);
	CHECK(strncmp(text(&t[menu_object(&m, CMD_ABOUT)]), "  About EHypView", 16) == 0);
	menu_free(&m);
	CHECK(m.tree == NULL);

	/* no bookmarks: the menu has just its two commands */
	CHECK(menu_build(&m, NULL, cw, ch, sw, sh) == 0);
	CHECK(menu_object(&m, CMD_BM_ADD) > 0 && menu_object(&m, CMD_BM_REMOVE) > 0);
	CHECK(menu_object(&m, CMD_BM0) == -1);
	menu_free(&m);
}

int main(void)
{
	test_tree(8, 16, 640, 480);                 /* Falcon VGA, TT medium */
	test_tree(8, 8, 320, 200);                  /* ST low: the menus move left */
	test_tree(8, 16, 1280, 960);                /* TT high */
	printf("%d checks, %d failures\n", checks, failures);
	return failures != 0;
}
