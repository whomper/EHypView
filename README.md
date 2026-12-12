# EHypView

<img src="docs/icon.png" width="96" align="right" alt="EHypView icon: a red and white lifebuoy, for help">

Every help file on your Atari in one place. EHypView finds the `.HYP` hypertexts on all your
drives, searches every page of them at once, and opens the right one when any program's Help key is
pressed: a drop-in for ST-Guide, on every ST, STE, TT and Falcon, a CT60, a Vampire V4SA and the FireBee.

**Highlights**

- **Every hypertext, found for you.** It looks through `\GUIDES` and your own folders on every drive, in the background: no `ALL.REF` to build by hand.
- **Search them all at once.** Type "printer" and matching pages from every hypertext show as you type; Return searches the full text of every page while you go on reading.
- **Help for all your programs.** Copy it to the boot drive as `ST-GUIDE.ACC` and every program's Help key opens it, on the page asked for.
- **Tabs, as in a web browser.** ^-click a link to open it in a new tab: up to eight in a window and six windows, each with its own Back and Forward.
- **Pictures in colour, in every mode.** From a mono ST to Falcon true colour, dithered where colours are few, with links in colour and styled text as their authors wrote them.
- **Your library, your way.** Drag a hypertext onto a subject to file it there; Continue opens the pages you read last.
- **Quick on a plain 8 MHz ST.** A line scrolls in about 70 ms, and every release is timed against the last on an ST and a Falcon.
- **At home on your machine.** A 1 MB ST, a CT60 Falcon, a Vampire V4SA or a FireBee; TOS, EmuTOS, MagiC or MiNT; as a program, or as an accessory that waits quietly until you need it.

![EHypView on a Falcon: the viewer shows the front page of EHypView's own guide, with its banner and the window's picture, and the library beside it lists the AERA programs' guides by subject](docs/screenshot.png)

## Getting started

Download the latest release from **[Releases](https://github.com/whomper/EHypView/releases/latest)**:
`ehypview-x.y.zip` for the ST, STE, TT and Falcon (a CT60 and a Vampire V4SA too) holds:

| File | What it is |
|---|---|
| `ehypview.prg` / `ehypview.acc` | the viewer as a program and as a desk accessory |
| `ehypview.hyp`, `ehypview.ref` | its guide |
| `ehypview.rsc`, `ehypvnv.rsc`, `ehypview.icn`, `ehypvwmk.icn` | the desktop icon, in `icons/` |

On the FireBee, take `ehypview-x.y-firebee.zip`: the same files, built for its ColdFire.

1. Start `EHYPVIEW.PRG` from a folder of its own, or copy `EHYPVIEW.ACC` to the root of the boot drive
   (the accessory needs 2 MB or more). To be the help viewer for every program, copy it there as `ST-GUIDE.ACC`.
2. Keep your hypertexts (each `.HYP` with its `.REF`) in `\GUIDES`, or add their folders in
   **Options > Settings...**; EHypView finds them on every drive and indexes them in the background.
3. Press ^L for the library and Help for the page's help; **Help > EHypView help** opens the guide.

**Needs:** any ST, STE, TT or Falcon, a CT60, a Vampire V4SA or a FireBee, with 1 MB or more (the accessory 2 MB); TOS, EmuTOS, MagiC or MiNT; a screen 640 pixels wide, in
any mode from mono to true colour. NVDI or another GDOS is optional, for more fonts.
**Under TOS, put Atari's `FOLDR100.PRG` first in `AUTO`**: the library looks into many folders.

More (updating, the library, fonts, Settings, the accessory): [docs/USING.md](docs/USING.md).

## Building

```sh
sudo apt install gcc-m68k-linux-gnu zip
make           # the host tools and tests
make atari     # binary/EHYPVIEW.PRG and .ACC, for the 68000
make help HCP=/path/to/hcp   # EHYPVIEW.HYP and .REF from docs/GUIDE.md
make dist      # a release's two zips
```

Releases and the guide: [docs/DEVELOPING.md](docs/DEVELOPING.md).

## Source

```
src/        the core (.HYP files, the index, search), the viewer, and the GEM program
common/     the AERA programs' shared code (from AERA-Atari)
tests/      unit and golden tests, and the rigs for the emulated machines
docs/       the guide's source, design, file formats
```

## Tests

EHypView is tested on a real Falcon and in daily use there, and on the family's emulated machines:
every release passes the family's gate (the ST, TT, Falcon, MiNT, a CT60 and the FireBee) and a speed
run against the last release. `make test` runs the unit and golden tests on this computer; the rest is in
[docs/DEVELOPING.md](docs/DEVELOPING.md#tests).

## Licence

GNU General Public License, version 2 or later ([COPYING](COPYING)). Copyright (C) 2026 AERA | Erez Yaary.
The test fixtures are compiled with [HypView](https://github.com/th-otto/hypview)'s `hcp`; none of its code is in EHypView.

---

Part of **AERA** for Atari: [ECal](https://github.com/whomper/ECal) · [EContact](https://github.com/whomper/EContact) · [EMail](https://github.com/whomper/EMail) · [EFTP](https://github.com/whomper/EFTP) · [EHypView](https://github.com/whomper/EHypView) · [ClaudeST](https://github.com/whomper/ClaudeST) · [EWeb](https://github.com/whomper/EWeb) · [EUpdate](https://github.com/whomper/EUpdate) · [EPDF](https://github.com/whomper/EPDF) · [EBackup](https://github.com/whomper/EBackup) · [EPlay](https://github.com/whomper/EPlay) · [EVideo](https://github.com/whomper/EVideo) · 8-bit: [EDOS](https://github.com/whomper/EDOS) · [EFTP_XL](https://github.com/whomper/EFTP_XL) · Gateway: [AERA-Gateway](https://github.com/whomper/AERA-Gateway)
