#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 AERA | Erez Yaary
"""gate.py HATARI_DIR OUT [WHAT ...]: EHypView on the rows of the family's
regression gate (decided 17 Nov 2026; AERA-Atari standards/TEST-MATRIX.md,
the gate table; guidelines 1.2) that `make test`, `make gui-test`,
`make colour-test` and the others don't already boot, one boot a row, each
named by machines.py's describe().

Which boots (decided 30 Nov 2026: the gate's core six, AERA-Atari cf6a516):
with no WHAT, `core`: Falcon-4:256 with NVDI, Falcon-4:16, TT:ttmed, ST:mono
(TOS 1.04), MiNT + XaAES on a 32-bit screen (ARAnyM, decided 8 Dec 2026), the
accessory's first and second boot, and the boot with NatFeats off. The others run when the change touches what they
test, named by their trigger: `st` (ST:med, ST-1, STE, small_acc.py: drawing
on a 68000, memory or the start), `colour` (Falcon:65536, TT:mono: drawing,
colours, the palette), `fb` (the FireBee stand-in: the ColdFire build),
`files` (the 68060 and ext2: 68030-only code, the overlays, file names or
file access), `mint` (XaAES on its Falcon); `all` for every one, or the
table's row numbers.

- 1-4, 8, 9: the program on the machine with a page given on its command
  line, the index built, Settings opened and cancelled, the library opened
  and closed, quit: by keys, so it holds on any screen; no CRASH.LOG.
- 5 (core; decided 8 Dec 2026, AERA-Atari 5ee1613b, in place of XaAES on
  Hatari's TT): common/tests/aranym (ARAnyM's 68040, EmuTOS 1.4, FreeMiNT
  1.17.0 + XaAES, fVDI: a graphics card's screen, a CT60's Radeon, the
  FireBee, a Vampire) at 800 x 600 in 32 bits, and, as EHypView draws
  pictures and text in true colour (src/gem/colour.c), in 24 and 16: the
  library shown, a subject heading's bold black name drawn (its pixels in
  the shot), the About box opened from the menu with its name drawn, quit; no CRASH.LOG, no bus or address error. EmuTOS is
  the real-TOS rule's one exception here. The TT is row 4's, under TOS 3.06.
- 5 (mint, files), 6: common/tests/xaaes (FreeMiNT 1.17 and XaAES on
  EmuTOS, NVDI) on its Falcon and its 68060 (a CT60's stand-in), and once
  with the guides on a case-sensitive ext2 drive (6.6): the library,
  Settings, quit.
- 7: the FireBee stand-in (a 68060, so not the FireBee build's ColdFire
  code: that is make cf-test's) has the standard build refuse, as the
  guidelines' 7.4 wants: tests/hatari/firebee_test.py on FireBee:16 and
  FireBee:256, the program's alert naming the FireBee package and no
  window, the accessory's boot reaching the desktop and its alert when
  opened; with its Falcon and ST cases, the FireBee build's alerts.
- 10: tests/hatari/acc_files.py on ST-2:mono, the least the accessory runs
  on (first and second boot; the Falcon's is make acc-files-test), and
  tests/hatari/small_acc.py: on ST-1:mono its Desk entry's 2 MB alert and
  nothing taken (decided 26 Nov 2026; the guidelines, 2.1).
- 12: one boot with no NATFEATS= (the program says nothing through
  NatFeats then): LOG=1, so its own ehypview.log shows it started and
  quit, and no CRASH.LOG.
Row 11 (network) is not EHypView's: it connects to nothing."""
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HDIR, OUT = sys.argv[1], sys.argv[2]
WANT = set(sys.argv[3:]) or {"core"}
sys.argv = [sys.argv[0], HDIR, OUT]
sys.path.insert(0, HERE)
import run_gui as g  # noqa: E402
import machines  # noqa: E402

GUIDES = "PATHS=C:\\FIXT\nREF=C:\\FIXT\\ALL.REF\n"
SMOKE = [
    ([], ["menu shown", "page %s Main" % g.BASIC]),
    ([], ["index 5 guides"]),
    ([("ctrl", g.COMMA)], ["dialog settings *"]),
    ([g.ESC], ["dialog-closed settings cancel"]),
    ([("ctrl", g.L)], ["library *"]),
    ([("ctrl", g.U)], ["closed library"]),
    ([("ctrl", g.Q)], ["quit", "quit-step out of the AES"]),
]
# the rows the program boots on (a screen at least 640 wide: guidelines 5.2;
# ST low and TT low are the accessory's, colour-test's)
BOOTS = [
    ("1", "Falcon-4:256", True, "core"),
    ("2", "Falcon-4:16", False, "core"),
    ("3", "Falcon:65536", True, "colour"),
    ("4", "TT:ttmed", False, "core"),
    ("4", "TT:mono", False, "colour"),
    ("8", "ST:mono", False, "core"),
    ("8", "ST:med", False, "st"),
    ("8", "ST-1:mono", False, "st"),
    ("9", "STE:med", False, "st"),
]
report = []


def note(row, ok, what, group="core"):
    """a result, with the row's trigger (core: the six every candidate runs)"""
    what = "[%s] %s" % (group, what)
    report.append((row, ok, what))
    print("%s  row %s: %s" % ("ok  " if ok else "FAIL", row, what), flush=True)


def wanted(row, group):
    """a boot of the table's row, in the core six or run on its trigger"""
    return "all" in WANT or row in WANT or group in WANT


def crash_log(d):
    return any(f.upper() == "CRASH.LOG" for _, _, fs in os.walk(d) for f in fs)


def with_nvdi(on):
    if on:
        os.environ["AERA_WITH_NVDI"] = "1"
    else:
        os.environ.pop("AERA_WITH_NVDI", None)


def boots():
    for row, spec, nvdi, group in BOOTS:
        if not wanted(row, group):
            continue
        with_nvdi(nvdi)
        name = "gate-%s" % spec.replace(":", "-").lower()
        d = g.copy_dir(name, GUIDES, start=g.BASIC)
        m = machines.Machine(spec, d)
        m.args()                                     # (NVDI in AUTO, when asked: describe() sees it)
        what = m.describe()
        ok = g.run_scenario(name, d, SMOKE, auto=g.LAUNCH, machine=spec)
        ok = ok and not crash_log(d)
        note(row, ok, what + ("" if ok else " (see %s)" % os.path.join(OUT, name + ".log")), group)
    with_nvdi(False)


def xaaes():
    run = os.path.join(ROOT, "common", "tests", "xaaes", "run.py")
    steps = ("until EHV menu shown;until EHV library;ctrl ,;until EHV dialog settings;key 0x01;"
             "until EHV dialog-closed settings;ctrl q;until EHV quit-step out of the AES")
    for row, mach, ext2, group in (("5", "falcon", False, "mint"),
                                   ("5", "falcon", True, "files"), ("6", "ct60", False, "files")):
        if not wanted(row, group):
            continue
        name = "gate-xaaes-%s%s" % (mach, "-ext2" if ext2 else "")
        work = os.path.join(OUT, name)
        src = os.path.join(OUT, name + "-files")
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(src, ignore_errors=True)
        os.makedirs(src)
        guides = "D:\\FIXT" if ext2 else "C:\\FIXT"
        with open(os.path.join(src, "ST-GUIDE.INF"), "w", newline="") as f:
            f.write("PATHS=%s\r\nREF=%s\\ALL.REF\r\n" % (guides, guides))
        with open(os.path.join(src, "ehypview.inf"), "w", newline="") as f:
            f.write("; NatFeats for the test rigs (written by the rigs only)\r\nNATFEATS=1\r\n")
        copy = [os.path.join(src, "ST-GUIDE.INF"), os.path.join(src, "ehypview.inf")]
        args = ["python3", run, work, machines.emutos(), os.path.join(HDIR, "EHYPVIEW.PRG"),
                "--nvdi", "--machine", mach, "--steps", steps]
        if ext2:
            os.makedirs(os.path.join(src, "ext2"))
            shutil.copytree(os.path.join(HDIR, "FIXT"), os.path.join(src, "ext2", "FIXT"))
            args += ["--ext2", os.path.join(src, "ext2")]
        else:
            copy.append(os.path.join(HDIR, "FIXT"))
        args += ["--copy"] + copy                    # (one --copy, every file after it)
        r = subprocess.run(args, capture_output=True, text=True)
        out = os.path.join(work, "out")
        ok = r.returncode == 0 and not crash_log(out)
        what = "FreeMiNT 1.17 + XaAES on EmuTOS 1.4, NVDI, run.py --machine %s%s" % (
            mach, " with the guides on an ext2 drive" if ext2 else "")
        with open(work + ".out", "w") as f:
            f.write(r.stdout + r.stderr)
        note(row, ok, what + ("" if ok else " (see %s.out, %s/hatari.log)" % (work, work)), group)
    note("6", True, "plain TOS on a 68060: machines.py has no such machine; the 68060 runs as XaAES's "
         "ct60 (above); the FireBee stand-in's 68060 (row 7) has the standard build refuse", "files") if wanted("6", "files") else None


def bold_heading(png):
    """the dark pixels of the library's first subject heading, its name in
    bold black on white (found by its rule, a thin grey line out to the
    right). common text.c's fast bold ORed the text onto itself, which on a
    screen deeper than 8 planes made black white: the headings, the titles
    and the Search label gone (8 Dec 2026, common adf3a81e)"""
    try:
        from PIL import Image
    except ImportError:
        return None
    im = Image.open(png).convert("RGB")
    w, h = im.size
    px = im.load()
    grey = lambda c: abs(c[0] - c[1]) < 12 and abs(c[1] - c[2]) < 12 and 40 < c[0] < 225
    white = lambda y: all(min(px[x, y]) > 230 for x in range(w - 200, w - 60, 8))
    for y in range(40, h - 20):
        if all(grey(px[x, y]) for x in range(w - 200, w - 60, 4)) and white(y - 3) and white(y + 3):
            start = next(x for x in range(w - 200, 0, -1) if not grey(px[x, y]))
            return sum(1 for x in range(40, start) for yy in range(y - 8, y + 6) if sum(px[x, yy]) < 150)
    return 0


def about_name(png):
    """the dark pixels of the About box's name, under the lifebuoy (found by
    its red): common aboutbox.c's own bold, an OR too, wiped the name,
    "Created by" and OK past 8 planes (common 817007f9). Its underline, one
    long line, is left out"""
    try:
        from PIL import Image
    except ImportError:
        return None
    im = Image.open(png).convert("RGB")
    px = im.load()
    w, h = im.size
    red = [(x, y) for y in range(h) for x in range(w)
           if px[x, y][0] > 180 and px[x, y][1] < 80 and px[x, y][2] < 80]
    if not red:
        return 0
    cx = sorted(x for x, _ in red)[len(red) // 2]           # most of the red is the lifebuoy
    cy = sorted(y for _, y in red)[len(red) // 2]
    yb = max(y for x, y in red if abs(x - cx) < 40 and abs(y - cy) < 40)
    rows = {}
    for y in range(yb + 4, min(h, yb + 26)):
        for x in range(max(0, cx - 70), min(w, cx + 70)):
            if sum(px[x, y]) < 150:
                rows[y] = rows.get(y, 0) + 1
    return sum(n for n in rows.values() if n < 40)


def aranym():
    """row 5: a graphics card's screen (ARAnyM, fVDI), 32, 24 and 16 bits"""
    if not wanted("5", "core"):
        return
    run = os.path.join(ROOT, "common", "tests", "aranym", "run.py")
    if not os.path.exists(run):
        note("5", False, "MiNT + XaAES on a 32-bit screen: common/ has no tests/aranym (sync common/ to "
             "AERA-Atari's common 0ab8f97a or later)", "core")
        return
    if not shutil.which("aranym"):
        note("5", False, "MiNT + XaAES on a 32-bit screen: needs aranym (apt install aranym)", "core")
        return
    # the library shot, then the About box from the menu (its title, then the item) shot and closed
    steps = ("until EHV menu shown;until EHV library;wait 3;shot;click 40 8;wait 1;click 60 27;wait 3;shot;"
             "key Return;wait 2;ctrl q;until EHV quit;wait 6")
    for depth in (32, 24, 16):
        name = "gate-aranym-%d" % depth
        work = os.path.join(OUT, name)
        src = os.path.join(OUT, name + "-files")
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(src, ignore_errors=True)
        os.makedirs(src)
        with open(os.path.join(src, "ST-GUIDE.INF"), "w", newline="") as f:
            f.write("PATHS=C:\\FIXT\r\nREF=C:\\FIXT\\ALL.REF\r\n")
        with open(os.path.join(src, "ehypview.inf"), "w", newline="") as f:
            f.write("; NatFeats for the test rigs (written by the rigs only)\r\nNATFEATS=1\r\n")
        args = ["python3", run, work, os.path.join(HDIR, "EHYPVIEW.PRG"), "--depth", str(depth),
                "--steps", steps, "--copy", os.path.join(src, "ST-GUIDE.INF"), os.path.join(src, "ehypview.inf"),
                os.path.join(HDIR, "FIXT"), "--expect", "EHV quit "]   # the last line, a clean end (quit-step is earlier)
        r = subprocess.run(args, capture_output=True, text=True)
        out = os.path.join(work, "out")
        ok = r.returncode == 0 and not crash_log(out)
        shot = os.path.join(work, "shots", "0001.png")
        dark = bold_heading(shot) if os.path.exists(shot) else 0
        shot = os.path.join(work, "shots", "0002.png")
        name = about_name(shot) if os.path.exists(shot) else 0
        ok = ok and dark is not None and dark >= 30 and name >= 20
        with open(work + ".out", "w") as f:
            f.write(r.stdout + r.stderr)
        what = ("ARAnyM (68040), EmuTOS 1.4, FreeMiNT 1.17.0 + XaAES, fVDI at 800x600x%d: the library, a "
                "bold heading drawn (%s dark pixels), the About box's name (%s), quit"
                % (depth, "no PIL:" if dark is None else dark, name))
        note("5", ok, what + ("" if ok else " (see %s.out, %s/aranym.log)" % (work, work)), "core")


def firebee():
    if not wanted("7", "fb"):
        return
    out = os.path.join(OUT, "gate-firebee")
    env = dict(os.environ, FIREBEE_STANDIN="FireBee:16,FireBee:256")
    env.pop("AERA_WITH_NVDI", None)
    r = subprocess.run(["python3", os.path.join(HERE, "hatari", "firebee_test.py"), HDIR,
                        os.path.join(ROOT, "build", "fb"), out], capture_output=True, text=True, env=env)
    with open(out + ".log", "w") as f:
        f.write(r.stdout + r.stderr)
    lines = [l for l in r.stdout.splitlines() if l.startswith(("ok  ", "FAIL"))]
    for l in lines:
        note("7", l.startswith("ok"), l[6:], "fb")
    if r.returncode != 0 and all(l.startswith("ok") for l in lines):
        note("7", False, "firebee_test.py ended %d (see %s.log)" % (r.returncode, out), "fb")


def accessory():
    if wanted("10", "core"):
        out = os.path.join(OUT, "gate-acc-st2")
        r = subprocess.run(["python3", os.path.join(HERE, "hatari", "acc_files.py"), HDIR, out, "ST-2:mono"],
                           capture_output=True, text=True)
        ok = r.returncode == 0
        with open(out + ".log", "w") as f:
            f.write(r.stdout + r.stderr)
        note("10", ok, "the accessory's first and second boot, " + machines.Machine("ST-2:mono", out).describe() +
             ("" if ok else " (see %s.log)" % out), "core")
    if not wanted("10", "st"):
        return
    out = os.path.join(OUT, "gate-acc-small")
    r = subprocess.run(["python3", os.path.join(HERE, "hatari", "small_acc.py"), HDIR,
                        os.path.join(ROOT, "build", "fb", "ACOPEN.PRG"), out], capture_output=True, text=True)
    with open(out + ".log", "w") as f:
        f.write(r.stdout + r.stderr)
    for l in r.stdout.splitlines():
        if l.startswith(("ok", "FAIL")):
            note("10", l.startswith("ok"), l[6:], "st")
    if r.returncode != 0 and all(l.startswith("ok") for l in r.stdout.splitlines() if l.startswith(("ok", "FAIL"))):
        note("10", False, "small_acc.py ended %d (see %s.log)" % (r.returncode, out), "st")


def natfeats_off():
    """started, quit, no CRASH.LOG, and nothing said through NatFeats"""
    if not wanted("12", "core"):
        return
    with_nvdi(True)
    spec = machines.ERZ_MACHINE
    d = g.copy_dir("gate-nfoff", GUIDES, settings="; Write a log\nLOG=1\n")
    fifo = os.path.join(OUT, "gate-nfoff.fifo")
    log_path = os.path.join(OUT, "gate-nfoff.log")
    seed = g.natfeats.seed
    g.natfeats.seed = lambda drive: None             # this boot: no NATFEATS=
    m = machines.Machine(spec, d)
    m.args()
    what = m.describe()
    try:
        h = g.start_hatari(d, r"C:\EHYPVIEW.PRG", fifo, log_path, machine=spec)
    finally:
        g.natfeats.seed = seed

    def send(cmd):
        with open(fifo, "w") as f:
            f.write(cmd + "\n")

    def inf_has(text):
        p = machines.ci_path(d, "ehypview.inf")
        return os.path.exists(p) and text in open(p, errors="replace").read()

    def quit_logged():
        p = machines.ci_path(d, "ehypview.log")
        return os.path.exists(p) and "out of the AES" in open(p, errors="replace").read()

    ok = False
    end = time.time() + 600
    while time.time() < end and not inf_has("FOLDER="):  # it started: its folder written
        time.sleep(2)
    started = inf_has("FOLDER=")
    if started:
        time.sleep(20)
        send("hatari-event keydown 29")
        send("hatari-event keypress 0x%x" % g.Q)
        send("hatari-event keyup 29")
        end = time.time() + 300
        while time.time() < end and not quit_logged():
            time.sleep(2)
        ok = quit_logged()
    h.terminate()
    h.wait()
    said = "EHV " in open(log_path, errors="replace").read()
    ok = ok and not said and not crash_log(d)
    note("12", ok, "no NATFEATS=: started, quit (its ehypview.log), no CRASH.LOG, nothing through NatFeats, " + what +
         ("" if ok else " (started %s, quit %s, said %s)" % (started, quit_logged(), said)))
    with_nvdi(False)


def main():
    os.makedirs(OUT, exist_ok=True)
    xvfb = None
    boots()
    aranym()
    xaaes()
    firebee()
    accessory()
    natfeats_off()
    if xvfb:
        xvfb.terminate()
    print()
    for row, ok, what in report:
        print("%s  %s: %s" % ("ok  " if ok else "FAIL", row, what))
    return 0 if all(ok for _, ok, _ in report) else 1


if __name__ == "__main__":
    sys.exit(main())
