#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 AERA | Erez Yaary
"""The speed rig (the AERA guidelines, "Speed: the stock machines set it").

    tests/hatari/speed.py BUILD_DIR OUT_DIR

BUILD_DIR holds EHYPVIEW.PRG and EHYPVIEW.ACC built with -DAES_PROFILE=20
(make speed-test), LAUNCH.PRG and ASKHELP.PRG: every stretch of 20 ms or
more between event calls goes to the emulator's console as "AESGAP <ms>
ms <tag>".  Each action is sent on its own, and its time is the longest
stretch from it to the program's next event calls (the stretches of the
background index, "idx-*", are left out).

On each machine in SPEED_MACHINES (default ST:mono, ST:med, Falcon-4:16;
"Falcon-4:16+nvdi" under the reference configuration's NVDI, which machines.py installs):

  page     EHYPVIEW.PRG started with BIG.HYP (a page of 900 lines): the
           start; Down, Shift+Down (a line, a page); Tab (a link chosen);
           Settings (^,) opened and closed with Esc; the library (^L)
           drawn whole; letters typed into its search; a full-text search
           (Return); the library closed (^U): the page uncovered
  images   IMAGES.HYP (a 640 x 400 16-colour picture): the page drawn, a
           line and a page scrolled; on a Falcon in 256 colours COLOUR.HYP
           drawn (its page fits the window)
  front    ECal's guide from its release (the family's front page, 4.3)
  acc      EHYPVIEW.ACC opened from the Desk menu (Xvfb and xdotool)
           (acc and help skip ST and Falcon-4: the accessory on those
           4 MB machines is no longer a test configuration, decided 4 Nov
           2026, AERA-Atari 21ba998)
  click    a link in BIG.HYP pressed and let go (Xvfb and xdotool; the
           guidelines, 5.8): the press, the link drawn chosen; the
           release, the page it leads to
  help     the accessory asked for a front page (tests/fixtures/front) as a Help key asks
           (ASKHELP.PRG, VA_START)

It prints a table: each action's longest stretch on each machine, marked
"over" where it is over the guidelines' time, and fails when one is, or
when what an action waits for never came ("no event": a scroll's "top",
Tab's "select", a page's "page"; the speed build logs them), so a row
never times a key that did nothing.
SPEED_ONLY=page,acc runs only those. SPEED_FONT="Courier,14" writes
EHYPVIEW.INF's FONT=name,points (the font's name as the VDI gives it,
trailing blanks off: a GDOS font, under NVDI); unset, the system font.
"""
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "common", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tests"))
import machines  # noqa: E402
import natfeats  # noqa: E402

BDIR, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
FIX = os.path.join(ROOT, "tests", "fixtures")
DISPLAY = ":97"
SPECS = os.environ.get("SPEED_MACHINES", "ST:mono,ST:med,Falcon-4:16").split(",")
ONLY = os.environ.get("SPEED_ONLY")
FONT = os.environ.get("SPEED_FONT")
GUIDES = 60

ESC, TAB, RETURN, DOWN, CTRL, SHIFT = 1, 15, 28, 0x50, 29, 0x2A
COMMA, L, U, Q = 0x33, 0x26, 0x16, 0x10

# the guidelines' times, ms
KEY, LINE, PAGE, DIALOG, WHOLE, ACC, START = 50, 50, 150, 150, 300, 500, 2000
SLICE = 100                     # a longer job's slices: a key answered within
# on an 8 MHz ST (ST, ST-1) a dialog over about half the screen or more,
# Settings, has 300 ms (the guidelines' table, decided 1 Nov 2026)
ST_DIALOG = 300
# times accepted over the guidelines' (the row, the machine: its figure): the
# line scroll, the copy at the bus and the scroll's own wind_update (decided
# 20 Nov 2026: accepted; AERA-Atari PERF-REVISIT)
ACCEPTED = {
    ("big page: a line scrolled (Down)", "ST:mono"): 70,
    ("big page: a line scrolled (Down)", "ST:med"): 60,
    ("big page: a line scrolled (Down)", "Falcon-4:16"): 55,
    # the ST's rows for 2.9 (decided 20 Nov 2026: accepted, with the release)
    ("a key: Tab chooses a link", "ST:mono"): 60,
    ("a key: Tab chooses a link", "ST:med"): 55,
    ("a letter typed in the library's search", "ST:mono"): 50,
    ("a letter typed in the library's search", "ST:med"): 55,
    ("full-text search (Return): the key", "ST:mono"): 65,
    ("full-text search (Return): the key", "ST:med"): 60,
    ("search: started, its rows made", "ST:mono"): 140,
    ("search: started, its rows made", "ST:med"): 145,
    ("search: the rows found drawn", "ST:mono"): 250,
    ("search: the rows found drawn", "ST:med"): 210,
    ("full-text search: its slices", "ST:mono"): 110,
    ("full-text search: its slices", "ST:med"): 115,
    # for 2.11 (decided 23 Nov 2026: accepted, with the release): the ticks over the
    # figures above, the big page under NVDI, and the picture pages, whose
    # "line" is a picture's (48-80 px): their lines stay owed
    ("big page: a line scrolled (Down)", "ST:med"): 65,
    ("big page: a line scrolled (Down)", "Falcon-4:256+nvdi"): 80,
    ("a key: Tab chooses a link", "ST:mono"): 65,
    ("a key: Tab chooses a link", "ST:med"): 65,
    ("a letter typed in the library's search", "ST:mono"): 55,
    ("search: started, its rows made", "ST:mono"): 145,
    ("IMAGES.HYP (16-colour picture): a line scrolled (Down)", "ST:mono"): 85,
    ("IMAGES.HYP (16-colour picture): a line scrolled (Down)", "ST:med"): 75,
    ("IMAGES.HYP (16-colour picture): a line scrolled (Down)", "Falcon-4:16"): 55,
    ("IMAGES.HYP (16-colour picture): a line scrolled (Down)", "Falcon-4:256+nvdi"): 85,
    ("a front page (program): a line scrolled (Down)", "ST:mono"): 125,
    ("a front page (program): a line scrolled (Down)", "ST:med"): 120,
    ("a front page (program): a line scrolled (Down)", "Falcon-4:16"): 60,
    ("a front page (program): a line scrolled (Down)", "Falcon-4:256+nvdi"): 85,
    ("a front page (program): a page scrolled (Shift+Down)", "ST:mono"): 185,
    ("a front page (program): a page scrolled (Shift+Down)", "ST:med"): 190,
    # for 2.12 (the hub, 28 Nov 2026: within what was accepted for them, 485
    # ms on 22 Nov and 55 ms on 23 Nov): the IMAGES start on ST:med, which
    # moves between 445 and 460 with the build's layout alone (2.11 445, the
    # first common sync 455, the 1 MB rule 445, 2.12 455-460); the search
    # letter on ST:mono, 52.5, is the 55 above
    ("IMAGES.HYP (16-colour picture): page drawn at the start (longest stretch)", "ST:med"): 460,
    # 2.15 (the hub, 5 Dec 2026: the same work, not a slower row): the IMAGES start on
    # Falcon-4:256+nvdi, 230 in 2.14 and 240 in 2.15 (within its 300), is data placement.
    # gem_emu.o's 516 bytes after the code moved data, BSS and the heap; the code stayed
    # at its addresses. gemprof on the stretch (layout_work's 122nd call to the next
    # event call): EHypView 120.0 -> 122.3 ms (layout_work +1.58, nibbles +0.70), TOS
    # 3.9 -> 4.0, NVDI 81.7 -> 81.8, and the instructions the same (layout_work 564,304,
    # row_keys 36,024, nibbles 33,280 in both; 644,689 and 644,750 in all)
    # 2.16 (cleared by the hub on gemprof, 10 Dec 2026: the same work, timing): the
    # front page's page scroll on ST:mono, 185 in 2.15 and 190 in 2.16 (drawn whole
    # 180 -> 185-190, within its 300). gemprof on Shift+Clr/Home's redraw (scroll_to
    # to the next event call): EHypView 74.10 -> 74.09 ms, TOS 103.95 -> 103.78; a data
    # pad back to 2.15's places modulo 256 left the time as it was
    ("a front page (program): a page scrolled (Shift+Down)", "ST:mono"): 190,
    # 2.18 (cleared by the hub, 15 Dec 2026: within a tick of 2.17, which was at or
    # under these): one pair against 2.17 on ST:mono, a tick over their figures above
    ("big page: a line scrolled (Down)", "ST:mono"): 75,
    ("search: the rows found drawn", "ST:mono"): 255,
    ("IMAGES.HYP (16-colour picture): a line scrolled (Down)", "ST:mono"): 90,
}

results = {}                    # (action, limit) -> {machine: ms}
order = []


def note(action, limit, machine, ms):
    if (action, limit) not in results:
        results[(action, limit)] = {}
        order.append((action, limit))
    row = results[(action, limit)]
    if machine in row and row[machine] is None:
        return                          # once an action came to nothing, the row says so
    old = row.get(machine)
    row[machine] = ms if old is None or ms is None else max(old, ms)


def gaps(lines):
    """the AESGAP lines of the user's work: (ms, tag)"""
    out = []
    for l in lines:
        m = re.match(r"AESGAP (\d+) ms (\S+)", l)
        if m and not m.group(2).startswith("idx-"):
            out.append((int(m.group(1)), m.group(2)))
    return out


def longest(lines, tags=None):
    """the longest stretch (of those tagged so, when tags are given)"""
    return max([g for g, t in gaps(lines) if tags is None or t in tags] or [0])


def make_drive(d, nvdi, start=None, acc=False, ask=None):
    if os.path.exists(d):
        shutil.rmtree(d)
    fixt = os.path.join(d, "FIXT")
    os.makedirs(os.path.join(fixt, "IMAGES"))
    os.makedirs(os.path.join(fixt, "MANY"))
    shutil.copy(os.path.join(FIX, "big.hyp"), os.path.join(fixt, "BIG.HYP"))
    shutil.copy(os.path.join(FIX, "big.ref"), os.path.join(fixt, "BIG.REF"))
    shutil.copy(os.path.join(FIX, "colour.hyp"), os.path.join(fixt, "COLOUR.HYP"))
    shutil.copy(os.path.join(FIX, "images.hyp"), os.path.join(fixt, "IMAGES", "IMAGES.HYP"))
    # the family's front page, as a test guide of the repository's (no other
    # AERA program's files, guidelines 1.2)
    shutil.copy(os.path.join(FIX, "front", "front.hyp"), os.path.join(fixt, "FRONT.HYP"))
    for i in range(GUIDES):
        for ext in ("hyp", "ref"):
            shutil.copy(os.path.join(FIX, "many", "many." + ext),
                        os.path.join(fixt, "MANY", "G%03d.%s" % (i, ext.upper())))
    with open(os.path.join(d, "ST-GUIDE.INF"), "w", newline="") as f:
        f.write("PATHS=C:\\FIXT\r\n")
    if FONT:
        name, _, point = FONT.rpartition(",")
        with open(os.path.join(d, "ehypview.inf"), "w", newline="") as f:
            f.write("; the font\r\nFONT=%s,%s\r\n" % (name or point, point if name else "0"))
    if acc:
        shutil.copy(os.path.join(BDIR, "EHYPVIEW.ACC"), d)
    else:
        shutil.copy(os.path.join(BDIR, "EHYPVIEW.PRG"), d)
    if start is not None:
        shutil.copy(os.path.join(BDIR, "LAUNCH.PRG"), d)
        with open(os.path.join(d, "LAUNCH.TXT"), "w", newline="") as f:
            f.write("C:\\EHYPVIEW.PRG\r\n%s\r\n" % start)
    if ask is not None:
        shutil.copy(os.path.join(BDIR, "ASKHELP.PRG"), d)
        with open(os.path.join(d, "ASKHELP.TXT"), "w", newline="") as f:
            f.write(ask + "\r\n")
    m = machines.Machine(SPEC_NAME, d)
    if nvdi and not m.nvdi():
        sys.exit("speed.py: no NVDI here (machines.py, AERA_NVDI)")
    return m


class Mouse:
    """xdotool on the Xvfb display, in Atari screen coordinates (Hatari
    shows ST medium with its lines doubled: scaled by the window's size)"""

    def __init__(self, sw, sh):
        self.env = dict(os.environ, DISPLAY=DISPLAY)
        self.sw, self.sh, self.geo = sw, sh, None

    def xdo(self, *args):
        return subprocess.run(["xdotool", *args], env=self.env, capture_output=True, text=True).stdout

    def window(self):
        for _ in range(100):
            if self.geo:
                return self.geo
            found = (self.xdo("search", "--name", "Hatari") or self.xdo("search", "--class", "hatari")).split()
            if found:
                g = dict(l.split("=") for l in self.xdo("getwindowgeometry", "--shell", found[0]).split())
                self.geo = tuple(int(g[k]) for k in ("X", "Y", "WIDTH", "HEIGHT"))
            else:
                time.sleep(0.2)
        raise RuntimeError("no Hatari window")

    def home(self):
        """the Atari's pointer and ours in step (tests/run_gui.py's): a move
        bigger than the screen to the window's top-left corner"""
        wx, wy, ww, wh = self.window()
        self.xdo("mousemove", str(wx + ww - 1), str(wy + wh - 1))
        time.sleep(0.2)
        for i in range(1, 25):
            self.xdo("mousemove", str(wx + ww - 1 - (ww - 1) * i // 24), str(wy + wh - 1 - (wh - 1) * i // 24))
            time.sleep(0.03)
        time.sleep(0.4)

    def down(self):
        self.xdo("mousedown", "1")

    def up(self):
        self.xdo("mouseup", "1")

    def click(self, x, y, press=True):
        wx, wy, ww, wh = self.window()
        x, y = wx + x * ww // self.sw, wy + y * wh // self.sh
        loc = dict(l.split("=") for l in self.xdo("getmouselocation", "--shell").split())
        x0, y0 = int(loc["X"]), int(loc["Y"])
        for i in range(1, 13):
            self.xdo("mousemove", str(x0 + (x - x0) * i // 12), str(y0 + (y - y0) * i // 12))
            time.sleep(0.03)
        time.sleep(0.4)
        if press:
            self.xdo("click", "1")
            time.sleep(0.4)


class Run:
    """one boot of Hatari: keys through its command FIFO, the console read"""

    def __init__(self, name, m, auto=None, windowed=False):
        self.dir = os.path.join(OUT, name)
        os.makedirs(self.dir, exist_ok=True)
        self.log = os.path.join(self.dir, "console.log")
        self.fifo = os.path.join(self.dir, "fifo")
        if os.path.exists(self.fifo):
            os.remove(self.fifo)
        natfeats.seed(m.hd)                             # its EHV lines (NATFEATS=1)
        env = m.env()
        args = ["hatari"] + m.args() + ["--natfeats", "yes", "--statusbar", "no", "--log-level", "fatal",
                                        "--cmd-fifo", self.fifo, "--borders", "no"]
        if windowed:                    # the mouse: real speed, in a window on Xvfb
            env["DISPLAY"] = DISPLAY
            env.pop("SDL_VIDEODRIVER", None)
            args += ["-w", "--zoom", "1", "--fast-forward", "no"]
        else:                           # the times are the emulated machine's own
            args += ["--fast-forward", "yes"]
        if auto:
            args += ["--auto", auto]
        self.h = subprocess.Popen(args, env=env, stdout=open(self.log, "w"), stderr=subprocess.STDOUT)
        for _ in range(100):
            if os.path.exists(self.fifo):
                break
            time.sleep(0.1)
        self.ctl = open(self.fifo, "w")
        self.mark = 0

    def lines(self):
        with open(self.log, errors="replace") as f:
            return [l.strip() for l in f]

    def events(self, since=0):
        return [l[4:] for l in self.lines()[since:] if l.startswith("EHV ")]

    def send(self, cmd):
        self.ctl.write(cmd + "\n")
        self.ctl.flush()
        time.sleep(0.2)

    def key(self, k, mods=()):
        for m in mods:
            self.send("hatari-event keydown 0x%x" % m)
        self.send("hatari-event keypress %s" % (k if isinstance(k, str) else "0x%x" % k))
        for m in reversed(mods):
            self.send("hatari-event keyup 0x%x" % m)

    def wait(self, want, timeout=60, since=None):
        """till an event starting with want comes; True if it did"""
        since = self.mark if since is None else since
        end = time.time() + timeout
        if want == "index-done":        # "index N guides"
            hit = lambda e: re.match(r"index \d+ guides", e)
        else:
            hit = lambda e: e.startswith(want)
        while time.time() < end:
            if any(hit(e) for e in self.events(since)):
                return True
            if self.h.poll() is not None:
                return False
            time.sleep(0.2)
        return False

    def act(self, do, want=None, settle=1.5, timeout=60, tags=None):
        """an action: the longest stretch it caused (None: what it waits
        for never came); with tags, of those stretches only"""
        self.mark = len(self.lines())
        do()
        ok = want is None or self.wait(want, timeout)
        time.sleep(settle)
        return longest(self.lines()[self.mark:], tags) if ok else None

    def since(self, tags):
        """the longest stretch so tagged since the last action began"""
        return longest(self.lines()[self.mark:], tags)

    def stop(self):
        try:
            self.send("hatari-debug quit")
            self.h.wait(10)
        except (subprocess.TimeoutExpired, BrokenPipeError):
            pass
        if self.h.poll() is None:
            self.h.kill()


def screen(run):
    """the screen's size from the program's "screen WxH depth" line"""
    for e in run.events(0):
        if e.startswith("screen "):
            w, h = e.split()[1].split("x")
            return int(w), int(h)
    return 640, 400


def start_times(run, page):
    """the start: the first event call, and the longest stretch till the page was drawn"""
    ok = run.wait("page " + page, 120, 0)
    # a big page is shown from its head, the rest loaded in steps: the
    # actions are timed once it is whole (an older build says nothing)
    run.wait("page-whole", 10, 0)
    time.sleep(2)
    evs = run.events(0)
    first = next((int(e.split()[1]) for e in evs if e.startswith("started ")), None)
    return first, longest(run.lines()) if ok else None


def whole(run, spec, what):
    """the page drawn whole: Shift+Clr/Home to its end, Clr/Home to its top"""
    for mods in ([SHIFT], []):
        note(what + ": drawn whole (Shift+Clr/Home, Clr/Home)", WHOLE, spec,
             run.act(lambda: run.key(0x47, mods), "top ", settle=1.0, timeout=20))


def to_top(run):
    """Clr/Home, not timed: the page at its top (a "top" only if it moved)"""
    run.act(lambda: run.key(0x47), "top 0 ", settle=1.0, timeout=5)


def scrolls(run, spec, what, from_top=False):
    """from_top: each scroll from the page's top (Clr/Home first, not
    timed), for a page too short to move three times in a row"""
    for _ in range(3):
        if from_top:
            to_top(run)
        note(what + ": a line scrolled (Down)", LINE, spec,
             run.act(lambda: run.key(DOWN), "top ", settle=1.0, timeout=20))
    for _ in range(3):
        if from_top:
            to_top(run)
        note(what + ": a page scrolled (Shift+Down)", PAGE, spec,
             run.act(lambda: run.key(DOWN, [SHIFT]), "top ", settle=1.0, timeout=20))


def page_case(spec, nvdi):
    d = os.path.join(OUT, slug(spec), "page")
    page = "C:\\FIXT\\BIG.HYP Main"
    m = make_drive(os.path.join(d, "c"), nvdi, start="C:\\FIXT\\BIG.HYP")
    run = Run(os.path.join(slug(spec), "page"), m, r"C:\LAUNCH.PRG")
    try:
        first, drawn = start_times(run, page)
        note("program started: first event call", START, spec, first)
        note("program started: its window drawn (longest stretch)", START, spec, drawn)
        run.wait("index-done", 600, 0)                  # the background index done
        time.sleep(1)
        whole(run, spec, "big page")
        scrolls(run, spec, "big page")
        to_top(run)                     # the page's one link is on its first line
        note("a key: Tab chooses a link", KEY, spec, run.act(lambda: run.key(TAB), "select", timeout=20))
        note("Settings opened (^,)", DIALOG, spec,
             run.act(lambda: run.key(COMMA, [CTRL]), "dialog settings"))
        note("Settings closed (Esc): the page uncovered", WHOLE, spec,
             run.act(lambda: run.key(ESC), "dialog-closed settings"))
        note("library opened (^L): drawn whole", WHOLE, spec,
             run.act(lambda: run.key(L, [CTRL]), "library"))
        # the key's own turn (the letter drawn); the search started and
        # its rows made in the next (lib-model), drawn in the one after
        # (lib-rows), the names searched through in slices (lib-work)
        for ch in "gen":
            note("a letter typed in the library's search", KEY, spec,
                 run.act(lambda: run.key(ch), "search", settle=2.0, tags=("event",)))
            note("search: started, its rows made", SLICE, spec, run.since(("lib-model",)))
            note("search: the rows found drawn", PAGE, spec, run.since(("lib-rows",)))
            note("search: the slider and info line set", PAGE, spec, run.since(("lib-frame",)))
            note("search: its slices through the names", SLICE, spec, run.since(("lib-work",)))
        # its slices for 30 s (the whole search takes minutes on an ST);
        # what it finds drawn in turns of their own (lib-rows)
        note("full-text search (Return): the key", KEY, spec,
             run.act(lambda: run.key(RETURN), "fulltext-start", settle=30.0, tags=("event",)))
        note("full-text search: its slices", SLICE, spec, run.since(("lib-work",)))
        note("full-text search: what it found drawn", PAGE, spec, run.since(("lib-rows",)))
        note("library closed (^U): the page uncovered", WHOLE, spec,
             run.act(lambda: run.key(U, [CTRL]), "closed library"))
    finally:
        run.stop()


def picture_case(spec, nvdi, name, hyp, what, scrolled=True):
    d = os.path.join(OUT, slug(spec), name)
    m = make_drive(os.path.join(d, "c"), nvdi, start=hyp)
    run = Run(os.path.join(slug(spec), name), m, r"C:\LAUNCH.PRG")
    try:
        ok = run.wait("page " + hyp, 120, 0)
        run.wait("pictures", 30, 0)
        time.sleep(2)
        note(what + ": page drawn at the start (longest stretch)", WHOLE, spec,
             longest(run.lines()) if ok else None)
        if scrolled:                    # COLOUR.HYP's page fits the window: nothing to scroll
            scrolls(run, spec, what, from_top=True)
            to_top(run)
            whole(run, spec, what)
    finally:
        run.stop()


def acc_case(spec, nvdi):
    d = os.path.join(OUT, slug(spec), "acc")
    m = make_drive(os.path.join(d, "c"), nvdi, acc=True)
    run = Run(os.path.join(slug(spec), "acc"), m, windowed=True)
    try:
        run.wait("acc registered", 120, 0)
        time.sleep(10)                  # the desktop drawn, the accessory idle
        sw, sh = screen(run)
        mouse = Mouse(sw, sh)
        ch = 8 if sh < 400 else 16
        run.mark = len(run.lines())
        mouse.click(18, ch // 2)                    # the Desk menu
        mouse.click(60, 4 * ch)                     # EHypView, the first accessory in it
        ok = run.wait("acc opened", 30)
        time.sleep(4)
        mine = run.lines()[run.mark:]
        note("accessory opened from the Desk menu: its window drawn", ACC, spec,
             longest(mine) if ok else None)
    finally:
        run.stop()


def click_case(spec, nvdi):
    """5.8: "Other" in BIG.HYP's first line (columns 42-46) pressed, then
    let go: each its own longest stretch"""
    d = os.path.join(OUT, slug(spec), "click")
    page = "C:\\FIXT\\BIG.HYP Main"
    m = make_drive(os.path.join(d, "c"), nvdi, start="C:\\FIXT\\BIG.HYP")
    run = Run(os.path.join(slug(spec), "click"), m, r"C:\LAUNCH.PRG", windowed=True)
    try:
        ok = run.wait("page " + page, 180, 0)
        run.wait("page-whole", 20, 0)   # a big page whole (an older build says nothing)
        # pressed once the index is done, in both builds the same state
        run.wait("index-done", 600, 0)
        time.sleep(5)
        at = [e.split()[1:5] for e in run.events(0) if e.startswith("text-at ")]
        if not ok or not at:
            note("a link pressed: drawn chosen", KEY, spec, None)
            note("a link let go over: its page", WHOLE, spec, None)
            return
        x, y, cw, ch = (int(v) for v in at[-1])
        sw, sh = screen(run)
        mouse = Mouse(sw, sh)
        mouse.home()
        mouse.click(x + 44 * cw + cw // 2, y + ch // 2, press=False)
        # Hatari's console reaches the file in blocks, and nothing more is
        # written while the button is held: one action, the press and the
        # release told apart by their stretches' tags (the press's turn
        # "event", press_track's release "click")
        def press_release():
            mouse.down()
            time.sleep(1.5)
            mouse.up()
        ok = run.act(press_release, "page C:\\FIXT\\BIG.HYP Other", settle=2.0) is not None
        note("a link pressed: drawn chosen", KEY, spec, run.since(("event",)) if ok else None)
        note("a link let go over: its page", WHOLE, spec, run.since(("click",)) if ok else None)
    finally:
        run.stop()


def help_case(spec, nvdi):
    d = os.path.join(OUT, slug(spec), "help")
    page = "C:\\FIXT\\FRONT.HYP Main"
    m = make_drive(os.path.join(d, "c"), nvdi, acc=True, ask=page)
    run = Run(os.path.join(slug(spec), "help"), m, r"C:\ASKHELP.PRG")
    try:
        run.wait("acc registered", 120, 0)
        # from the accessory's start on: under fast-forward the request
        # can come before the rig looks
        run.mark = next((i for i, l in enumerate(run.lines()) if l == "EHV acc registered"), 0)
        ok = run.wait("page " + page, 120, 0)
        run.wait("pictures", 30, 0)
        time.sleep(3)
        note("Help key: a front page in the accessory (longest stretch)", WHOLE, spec,
             longest(run.lines()[run.mark:]) if ok else None)
    finally:
        run.stop()


def front_case(spec, nvdi):
    picture_case(spec, nvdi, "front", "C:\\FIXT\\FRONT.HYP", "a front page (program)")


def slug(spec):
    return spec.replace(":", "-").replace("+", "-")


SPEC_NAME = None


def main():
    global SPEC_NAME
    if not shutil.which("hatari"):
        print("skip  speed: needs hatari")
        return 0
    os.makedirs(OUT, exist_ok=True)
    xvfb = None
    want = lambda c: not ONLY or c in ONLY.split(",")
    if (want("acc") or want("click")) and shutil.which("Xvfb") and shutil.which("xdotool"):
        xvfb = machines.xvfb(DISPLAY)
    try:
        for spec in SPECS:
            nvdi = spec.endswith("+nvdi")
            SPEC_NAME = spec[:-5] if nvdi else spec
            desc = machines.Machine(SPEC_NAME, os.path.join(OUT, "probe")).describe() + (" + NVDI" if nvdi else "")
            print("      %s: %s" % (spec, desc))
            if want("page"):
                page_case(spec, nvdi)
            if want("images"):
                picture_case(spec, nvdi, "images", "C:\\FIXT\\IMAGES\\IMAGES.HYP", "IMAGES.HYP (16-colour picture)")
                if SPEC_NAME.startswith("Falcon"):
                    SPEC_NAME = SPEC_NAME.split(":")[0] + ":256"
                    picture_case(spec, nvdi, "colour256", "C:\\FIXT\\COLOUR.HYP", "COLOUR.HYP in 256 colours",
                                 scrolled=False)
                    SPEC_NAME = spec[:-5] if nvdi else spec
            if want("front"):
                front_case(spec, nvdi)
            retired = SPEC_NAME.split(":")[0] in ("ST", "Falcon-4")   # the accessory there: 4 Nov 2026
            if want("acc") and retired:
                print("skip  acc on %s: no longer a test configuration for the accessory" % spec)
            elif want("acc"):
                if xvfb is not None or os.environ.get("DISPLAY") is None and shutil.which("xdotool"):
                    acc_case(spec, nvdi)
                else:
                    print("skip  acc: needs Xvfb and xdotool")
            if want("click"):
                if xvfb is not None or os.environ.get("DISPLAY") is None and shutil.which("xdotool"):
                    click_case(spec, nvdi)
                else:
                    print("skip  click: needs Xvfb and xdotool")
            if want("help") and not retired:
                help_case(spec, nvdi)
    finally:
        if xvfb is not None:
            xvfb.terminate()
    over = 0
    whole_st = []
    w = max(len(a) for a, _ in order) if order else 10
    print("\n%-*s %6s  %s" % (w, "action", "limit", "  ".join("%14s" % s for s in SPECS)))
    for a, lim in order:
        cells = []
        for s in SPECS:
            v = results[(a, lim)].get(s)
            if v is None:
                missing = s in results[(a, lim)]
                over += missing          # what it waited for never came: the row timed nothing
                cells.append("%14s" % ("no event" if missing else "-"))
            else:
                bad = v > lim
                # on the 8 MHz ST a window is drawn whole where pieces
                # can't meet the 10 %, at whatever its stretch (decided 19
                # Nov 2026: "Draw whole on the ST"): its 300 isn't its limit
                if bad and lim == WHOLE and s.split(":")[0] in ("ST", "ST-1"):
                    bad = False
                    whole_st.append("%s on %s, %d ms" % (a, s, v))
                if bad and (a, s) in ACCEPTED:
                    bad = v > ACCEPTED[(a, s)]
                    if not bad:
                        whole_st.append("%s on %s, %d ms (accepted %d)" % (a, s, v, ACCEPTED[(a, s)]))
                if bad and a.startswith("Settings opened") and s.split(":")[0] in ("ST", "ST-1"):
                    bad = v > ST_DIALOG
                    if not bad:
                        whole_st.append("%s on %s, %d ms (its %d)" % (a, s, v, ST_DIALOG))
                over += bad
                cells.append("%14s" % ("%d%s" % (v, " OVER" if bad else "")))
        print("%-*s %6d  %s" % (w, a, lim, "  ".join(cells)))
    if whole_st:
        print("within their own times (the ST's whole draws, decided 19 Nov 2026; Settings on the ST 300, 1 Nov; "
              "the times accepted): " + "; ".join(whole_st))
    print("%d over" % over)
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
