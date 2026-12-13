#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 AERA | Erez Yaary
"""EHypView's windows with another program's window over them, under
FreeMiNT and XaAES through common's tests/xaaes/run.py (the hub's audit,
13 Dec 2026, after a tester's EUpdate painted its list over a window lying
on top of it; EUpdate's overlap_test.py, 0f0dc955).

EHypView opens the basic test from its library (Return), a viewer
window on the whole desk; WINBOX.PRG (winbox.c) then opens a window of
one colour over the viewer's toolbar and page on the right, and moves
itself 60 pixels left five times, 4 s apart: each move a redraw for
EHypView of what it uncovers. Every screenshot with the window in it
(each 2 s after a move, as WINBOX says it moved): the window's work area wholly its colour,
nothing of EHypView's on it, and the page drawn again beside it. A press
on EHypView's toolbar (app_press_box, its box drawn only in the window's
rectangles, read under the lock, since 13 Dec 2026) can't be tried with
the window over it: XaAES tops the window a press is in (EUpdate's
finding too).

    overlap_test.py WORK [falcon|ct60] [--nvdi]

falcon: a Falcon's 68030 on EmuTOS's own VDI (the tester's VDI); ct60: a
68040 with _CPU 60; --nvdi with the reference NVDI under it. Needs make
atari and make base in common/tests/xaaes.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.normpath(os.path.join(HERE, "..", ".."))
XA = os.path.join(TOP, "common", "tests", "xaaes")
HDIR = os.path.join(TOP, "build", "hatari")
sys.path.insert(0, os.path.join(TOP, "common", "tools"))
import machines  # noqa: E402

work = os.path.abspath(sys.argv[1])
how = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "falcon"
nvdi = "--nvdi" in sys.argv
fails = 0
# 60 s after it starts (EHypView's viewer is up), at 440,40, 160x260: over
# the toolbar's right part and the page; then 60 left five times, 4 s apart
WINBOX = "60 440 40 160 260 60 5 4\r\n"


def check(cond, what):
    global fails
    print(("ok   " if cond else "FAIL ") + what, flush=True)
    fails += not cond


def find(top, name):
    """a file under top, its name in any case"""
    for d, _, fs in os.walk(top):
        for f in fs:
            if f.lower() == name:
                return os.path.join(d, f)
    return None


def winbox_prg(out):
    """WINBOX.PRG from winbox.c, on the objects of common's xaaes rig (make)"""
    b = os.path.join(XA, "build")
    subprocess.run(["make", "-s", "-C", XA], check=True)
    cc = "m68k-linux-gnu-gcc"
    inc = subprocess.run([cc, "-print-file-name=include"], capture_output=True, text=True).stdout.strip()
    a = os.path.join(TOP, "common", "atari")
    obj, elf = os.path.join(work, "winbox.o"), os.path.join(work, "winbox.elf")
    subprocess.run([cc, "-m68000", "-Os", "-fomit-frame-pointer", "-ffreestanding", "-fno-builtin", "-fno-pic",
                    "-fno-pie", "-fno-tree-loop-distribute-patterns", "-fno-asynchronous-unwind-tables", "-Wall",
                    "-Werror", "-nostdinc", "-isystem", inc, "-I" + os.path.join(a, "include"), "-I" + a,
                    "-c", "-o", obj, os.path.join(HERE, "winbox.c")], check=True)
    subprocess.run([cc, "-m68000", "-nostdlib", "-static", "-no-pie", "-Wl,--emit-relocs",
                    "-Wl,-T," + os.path.join(a, "link.ld"), "-Wl,--build-id=none", "-Wl,-z,noexecstack",
                    "-Wl,--no-warn-rwx-segments", "-o", elf, os.path.join(b, "crt0.o"), obj,
                    os.path.join(b, "gem.o"), os.path.join(b, "tos.o"), os.path.join(b, "libc.o"),
                    os.path.join(b, "nf.o"), "-lgcc"], check=True)
    subprocess.run([sys.executable, os.path.join(TOP, "common", "tools", "elf2tos.py"), elf, out],
                   check=True, capture_output=True)


def box_in(path):
    """the window's work area in a screenshot (the bounding box of its
    colour, pen 3's green), and how many pixels in it are another colour;
    None when the window isn't there"""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    green = [[1 if px[x, y][1] > 200 and px[x, y][0] < 80 and px[x, y][2] < 80 else 0 for x in range(w)]
             for y in range(h)]
    cols = [x for x in range(w) if sum(green[y][x] for y in range(h)) > 40]
    rows = [y for y in range(h) if sum(green[y]) > 40]
    if not cols or not rows:
        return None
    box = (min(cols), min(rows), max(cols) + 1, max(rows) + 1)
    if (box[2] - box[0]) * (box[3] - box[1]) < 5000:
        return None
    other = sum(1 for y in range(box[1], box[3]) for x in range(box[0], box[2]) if not green[y][x])
    return box, other


def main():
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    rel = os.path.join(work, "files")
    os.makedirs(rel)
    with open(os.path.join(rel, "ST-GUIDE.INF"), "w", newline="") as f:
        f.write("PATHS=C:\\FIXT\r\nREF=C:\\FIXT\\ALL.REF\r\n")
    with open(os.path.join(rel, "ehypview.inf"), "w", newline="") as f:
        f.write("; NatFeats for the test rigs (written by the rigs only)\r\nNATFEATS=1\r\n")
    winbox_prg(os.path.join(rel, "WINBOX.PRG"))
    with open(os.path.join(rel, "WINBOX.TXT"), "w", newline="") as f:
        f.write(WINBOX)
    args = [sys.executable, os.path.join(XA, "run.py"), os.path.join(work, "w"), machines.emutos(),
            os.path.join(HDIR, "EHYPVIEW.PRG"), "--copy", os.path.join(HDIR, "FIXT")] + \
        [os.path.join(rel, f) for f in ("ST-GUIDE.INF", "ehypview.inf", "WINBOX.PRG", "WINBOX.TXT")]
    args += ["--cnf", "run c:\\WINBOX.PRG"]
    if nvdi:
        args += ["--nvdi"]
    if how == "ct60":
        args += ["--machine", "ct60"]
    moves = "; ".join("until WINBOX moved, %d left; wait 2; shot" % n for n in range(4, 0, -1))
    args += ["--steps",
             "until EHV index saved; wait 2; click 120 145; until EHV page; move 5 470; until WINBOX opened; wait 2; shot; %s; "
             "until WINBOX moved, the last; wait 2; shot; wait 4; shot" % moves]
    print("on", "FreeMiNT 1.17.0 + XaAES,", "the reference NVDI," if nvdi else "EmuTOS's own VDI,",
          "EmuTOS 1.4,", {"falcon": "a Falcon's 68030, VGA", "ct60": "a 68040, _CPU 60 (a CT60's stand-in)"}[how],
          "; WINBOX.PRG's window over EHypView's viewer", flush=True)
    r = subprocess.run(args, capture_output=True, text=True, timeout=1200)
    print(r.stdout[-600:], r.stderr[-800:], flush=True)
    check(r.returncode == 0, "the rig's steps ran")
    hl = os.path.join(work, "w", "hatari.log")
    htext = open(hl, errors="replace").read() if os.path.exists(hl) else ""
    check(htext.count("WINBOX moved") == 5, "WINBOX.PRG's window opened and moved five times")
    shots = os.path.join(work, "w", "shots")
    g = sorted(os.listdir(shots)) if os.path.isdir(shots) else []
    seen = 0
    for name in g:
        b = box_in(os.path.join(shots, name))
        if b is None:
            continue
        seen += 1
        check(b[1] == 0, "%s: the window's work area %s wholly its own (%d pixels of another colour)"
              % (name, b[0], b[1]))
        if name == g[-1]:
            # the page and the toolbar beside it, where the window was:
            # drawn again (EHypView's pixels right of it, not the window's)
            from PIL import Image
            im = Image.open(os.path.join(shots, name)).convert("RGB")
            px = im.load()
            drawn = sum(1 for x in range(b[0][2] + 8, im.size[0] - 24) for y in range(b[0][1] - 40, b[0][3])
                        if px[x, y] != (255, 255, 255) and not (px[x, y][1] > 200 and px[x, y][0] < 80))
            green = sum(1 for x in range(b[0][2] + 8, im.size[0] - 24) for y in range(b[0][1], b[0][3])
                        if px[x, y][1] > 200 and px[x, y][0] < 80 and px[x, y][2] < 80)
            check(drawn > 200 and green == 0, "%s: EHypView's page drawn again beside the window (%d pixels of it, "
                  "%d of the window's colour left)" % (name, drawn, green))
    check(seen == 7, "the window in every screenshot after it opened (%d of %d)" % (seen, len(g)))
    out = os.path.join(work, "w", "out")
    check(find(out, "crash.log") is None, "no CRASH.LOG")
    check("Panic" not in htext and "Exception number" not in htext, "no unhandled exception or panic")
    print("%d failed" % fails)
    sys.exit(fails != 0)


if __name__ == "__main__":
    main()
