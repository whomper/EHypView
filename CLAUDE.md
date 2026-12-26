# Notes for working on EHypView

EHypView is one of the AERA Atari apps (ECal, EContact, EMail, EFTP, EHypView, ClaudeST). They are meant to
look and behave as one family.

## For every AERA app

These come from AERA-Atari's repo template and are the same in every app's CLAUDE.md.

- **Follow the AERA Atari app guidelines** ([ATARI-APP-GUIDELINES.md](https://github.com/whomper/AERA-Atari/blob/main/standards/ATARI-APP-GUIDELINES.md)). Pay most
  attention to:
  - About box
  - family shortcuts
  - PRG/ACC rules
  - context menus
  - VA_START, help, alerts
  - INF location

  When a change touches one of these, do it the guideline's way, even if the old code here did it
  differently.
- **Shared code lives in [AERA-Atari](https://github.com/whomper/AERA-Atari).** Files under `common/` come from it. Change them
  there, not here, and pull them in with `tools/sync-common.sh`. A fix made only in this repo will drift
  again.
- **Build and test before every push:** `make` with no warnings and `make test`, plus this repo's
  own checks (below): `make itest` when network code changed, the Hatari rigs in `tests/hatari/` when
  the GEM side changed.
- **Versions and releases:** `VERSION` changes only in a release commit. A release: `tools/bump.py`,
  commit, push, then run the Release workflow on `main` with the notes (or push a tag `vX.Y` made with
  `git tag -a`); it tests, builds, tags vX.Y and publishes each file and the zip as a GitHub Release.
  A build must leave every tracked file unchanged and shows the version in `VERSION` as it is (there is
  no `-dev` label). Don't commit built programs, help files or certificates (`binary/`, `dist/`). Never reuse a number.
- **Only formal releases leave the build machine.** The owner gets vX.Y releases made by the Release workflow from `main`, nothing else: no test builds, no CI artifacts, no builds from a branch. Work lands on `main`; to try a fix on real hardware, release it. If a release doesn't work, roll back with a release: revert on `main`, release the next number, and say in the bad release's notes that it is withdrawn and which one to use.
- **Fewer releases, each carrying more** (decided 26 Nov 2026; guidelines 1.2; this replaces 23 Oct's
  release as soon as the work is done): no release for every single fix or feature. Changes gather on
  `main` and go out together when a body of work is complete, the fixes known at the time and the phase's
  features, as one candidate through the gate and the AERA Orchestrator's family check. Only a data-loss, security or
  crash fault (or a breakage that stops users working) goes out on its own at once, with only that fix,
  its notes saying why. A fault a user reports is fixed with its rig case and rides the next release;
  docs, CLAUDE.md and rig changes need none; the AERA Orchestrator's shared fixes ride the next release unless it names
  one as the exception.
- **A feature ships whole** (decided 6 Dec 2026; guidelines 1.2, AERA-Atari fc654ca): fewer releases,
  the code combined, complete single releases first. A body of work is never split across releases to get
  part of it out sooner, and no session proposes such a split; a feature goes out complete, with the fixes
  made meanwhile, in one release. Only a data-loss, security or crash fault still goes out on its own.
- **Nothing known is left in a queue behind a release** (decided 26 Nov 2026, for every app; guidelines
  1.2, AERA-Atari bf0b8d5, c8429a7): before a candidate goes to the gate, every known fault and pending
  item that can be done within a few days is folded in. The candidate's message to the AERA Orchestrator lists what was
  left out and why, and the AERA Orchestrator checks it before its go. A reported fault that is waiting goes into the
  release being prepared, not the one after. In maintenance mode this decides what a release carries, not
  whether there is one.
- **Releases go out without asking the owner** (decided 23 Oct 2026; guidelines 1.2), once the candidate
  has passed **the regression gate** (decided 17 Nov 2026: extra care with regressions, since the software has
  users, and no speed lost; guidelines 1.2, AERA-Atari standards/TEST-MATRIX.md), in this order:
  1. this repo's checks (below);
  2. the rigs on the gate's core six (decided 30 Nov 2026; AERA-Atari cf6a516), on real TOS images and NVDI
     (EmuTOS is no evidence), each named by describe(): Falcon-4:256 with NVDI, Falcon-4:16, ST:mono (TOS
     1.04), TT:ttmed, MiNT + XaAES on a 32-bit screen, the accessory's first and second boot, with one boot
     with NatFeats off; the checks, then `make gate-test` (tests/gate.py: the core boots they don't make).
     Row 5 (decided 8 Dec 2026; AERA-Atari 5ee1613b, common 0ab8f97a; in place of XaAES on Hatari's TT, the
     TT staying row 4's under TOS 3.06) is common's `tests/aranym/run.py`: ARAnyM's 68040, EmuTOS 1.4 (the
     real-TOS rule's one exception), FreeMiNT 1.17.0 + XaAES, fVDI at 800x600, a graphics card's screen (a
     CT60's Radeon, the FireBee, a Vampire); EHypView draws in true color, so 32, 24 and 16 bits, the
     library shown, a bold subject heading and the About box's name drawn (their pixels in the shots), quit, no CRASH.LOG, no bus or address error (`apt install aranym`);
     `common/tests/xaaes` stays for the `mint` and `files` rows. The other rows
     run when the change touches what they test, the report naming the trigger (`make gate-test
     ROWS="core st ..."`): `st` (ST:med, ST-1, STE, small_acc.py) when drawing on a 68000, memory or the
     start changes; `colour` (Falcon:65536, TT:mono; colour-test's TT low) when drawing, colors or the
     palette change; `fb` (the FireBee stand-in) when the ColdFire build changes; `files` (the 68060, ext2)
     when 68030-only code, the overlays, file names or file access change; `mint` (XaAES on its Falcon);
     `all` for every row. Where in doubt, the row runs. Row 11, network, isn't EHypView's;
     how deep (decided 30 Nov 2026; AERA-Atari 2bbd3ef): one boot per rig per configuration, a second only
     to confirm a failure; long rigs once, and only when their code changes; nothing re-run for a docs or
     rig commit; a common sync alone triggers no row beyond the six;
  3. the paired speed run against the last release on the reference configuration, Falcon-4:16 and ST:mono, timed at
     the shipped layout (`make speed-test`, common/tools/profpad.py), one interleaved pair per row, more only
     for a flagged row: no row slower beyond a tick; fix it
     first, only the owner accepts one;
  4. the candidate's commit and the results to the AERA Orchestrator, which runs the family check and answers go or the
     faults it found;
  5. then the release. A fault a user reports becomes a case in the rigs, in the release that fixes it.

  Then give the owner the link in one line, with anything he has to do, and send the AERA Orchestrator the link. Roll
  back a bad release the same way. Decisions that are his still go to him first.
- **Who decides what** (decided 31 Oct 2026; the guidelines' "Who decides what"). The owner's part, put
  to him before the work as a decision with a short context:
  - new programs and ideas, their core capabilities, and how they work with the other programs;
  - the user experience: the look, the layout, the way through a task, the words, the icons, the
    defaults;
  - phases: work stays inside the phase he approved; at its end, one phase report (what it set out
    to do, what was done with the release links, what is left, the next phase as a proposal), and
    the next phase starts when he says so;
  - priorities and conflicts between programs or sessions (through the AERA Orchestrator, with its options and
    recommendation);
  - packages on the Pi and ports.

  How it is made is the team's, without asking: code, structure, shared code, tests, measurements,
  fixes, docs and releases inside an approved phase.
- **No app tests with another AERA program or accessory** (decided 8 Nov 2026; guidelines 1.2). This
  app's tests run it alone: nothing else AERA is loaded beside it, started by it or fetched for it
  (`getrelease.py` is not used here). What it does with another program is tested against a stand-in
  this repo owns; the real programs together are the AERA Orchestrator's family checks.
- **Every new source file starts with the SPDX line and copyright** (see any `.c` file); a generator
  writes them into the files it makes.
- **The name** reads "AERA | Erez Yaary" wherever it is given: copyright lines
  (`Copyright (C) 2026 AERA | Erez Yaary`), the About box, the help file's `@author`, the docs, and as
  the author of every commit: `git commit --author="AERA | Erez Yaary <yaary@me.com>"`, with Claude as
  the signing committer, so GitHub shows the commits as Verified (AERA-Atari,
  `standards/GITHUB-IDENTITY.md`).
- **Never commit:**
  - real addresses from the owner's network: use `192.168.1.x`, `PI_IP`, `ATARI_IP`
  - passwords, session keys, `.KEY` / `.INF` files from a test run
  - photos that still carry EXIF/GPS data
  - anything the owner gives a session (decided 24 Nov 2026; AERA-Atari standards/GITHUB-IDENTITY.md,
    Commits): his files, hypertexts, logs, screenshots, share links or file IDs, his messages and words,
    his machine's settings; no commit message, test name or note quotes them either, and a decision is
    written "decided <date>: <what>". A fault he reports becomes a case made from scratch that shows the
    same thing. Existing quotes are put in plain words when their file is next touched; history stays
    (decided 24 Nov 2026: current files only)
- **README:** keep the section order from the template (Highlights, Getting started, How it reaches the
  servers, Building, Source, Tests, License, family footer). Use US English (guidelines 1.8, decided 25 Dec 2026).

## Talking with the owner

- **Messages to the owner** (decided 12 Dec 2026; the guidelines' "Messages to the owner"): only when a
  milestone is reached (a release out, a phase done, a body of work finished), an analysis has reached its
  conclusion, or the owner has a decision to make. No intermediate steps or progress logs; work between
  milestones goes to the hub. A turn that reaches none of these (a rig ended, a message read) ends with no
  text at all: no "still running" or "nothing needs your decision" line, never the same status twice.
- When presenting an analysis, give just the information, your assessment of it and what he should do.
- Messages to the AERA Orchestrator session stay as they are.

## EHypView

- **A release** is two zips and nothing else (guidelines 7.4): `ehypview-x.y.zip` and
  `ehypview-x.y-firebee.zip`, each with `EHYPVIEW.PRG`, `EHYPVIEW.ACC`, `EHYPVIEW.HYP` and `.REF`
  (`make help`, hcp from `common/tools/build-hcp.sh`) and the icon in `icons/` (`make atari` copies
  the programs to `binary/` and `binary/firebee/`; the icons are committed in `icons/`). The
  release workflow uploads the FireBee zip first and the standard zip last, as a draft until
  GitHub's API shows that order (an EUpdate up to 2.14 unpacks each zip, the last one wins). The
  first release was 1.0.
- The guide is `docs/GUIDE.md` (tools/mkhelp.py, EContact's) with the family's front page
  (guidelines 4.3, `docs/front.json`, `common/tools/helpfront.py`). Its window picture
  `docs/help/WINDOW.IMG` is committed: when the viewer changes, `make shots HCP=...` takes it again
  (a Hatari screenshot of a page of the guide, 640 x 480, made into it with
  `python3 common/tools/helpfront.py thumb SHOT.PNG docs/help/WINDOW.IMG 4,36,632,410 32,90 210,68 330,206 412,90 596,90`),
  with the README's pictures in docs/ (tests/run_gui.py's SHOT_STEPS).
- Settings (src/gem/ehvset.c on common/ui/settings.c, ^,) is EMail's layout: pages on the left, run by the shared
  `dlg_do`. It edits `START=`, `LIBRARY=` and `PATHS=`; the font is Options > Font... (no key, D6),
  as in the other apps.
- The library (src/view/library.c, the model, tested on the host; src/gem/libwin.c draws it) has two
  layouts, `LIBRARY=outline` (the default: Continue, folding groups, two-line rows) and `panes`
  (Subjects | rows | details). The pages read last are `RECENT1=`... in the INF, written when a
  viewer window closes and at the end, never per page.
- **The index is the single source of truth for where a hypertext belongs** (decided 27 Oct 2026): a
  `.HYP`'s `@subject` is read only when the scan first meets the file (by path, else by file name);
  after that the subject in EHYPVIEW.IDX counts (`known_subject` in src/core/scan.c). The library
  files hypertexts elsewhere (drag, File under..., Rename subject...) by changing the index
  (`ehv_index_set_subject`, `lib_rename_pane`) and writing it again in steps (`app_index_edited`,
  `save_step` in src/gem/ehypview.c); a run's changes are made again in any index a running job
  hands over. The `.HYP` files are never written.
- Disk access (guidelines 6.5): a file is looked at once and opened once a job (`pf_load`,
  `hyp_open` take size and date from the open file; listings carry them; `pf_look` and
  `hyp_recent` hold an event's lookups); the INF is read once a start; the index's head
  (the hypertexts) is read in 32 KB (68000: 16 KB) pieces and written in one go. Its names
  stay in the file (src/core/names.c: sorted 1 KB blocks, a lookup reads one or two, a search
  reads them all in pieces with one open), built a 32 KB batch at a time (NAME.RUN when there
  is more than one) and merged into NAME.ID$, written 32 KB (68000: 16 KB) at a time, which
  the head finishes and makes EHYPVIEW.IDX. `make acc-files-test`
  (tests/hatari/acc_files.py) counts each job's opens and looks and fails above its budget;
  run it when file access changes.
- Before pushing: `make test`, `make asan`, `make m68k-test`,
  `make hatari-test`, `make gui-test`, `make quiet-test` (these two
  need hatari, Xvfb and xdotool) and `make colour-test`, `make cf-test` (qemu-m68k), `make firebee-test` and
  `make small-acc-test`, and `make atari`
  with no warnings.
- One build, for the 68000, runs on every ST, STE, TT and Falcon. GCC 13
  joins byte reads into word reads, which fault on a 68000 at an odd
  address: keep `-fdisable-tree-bswap` (with `-fno-store-merging`) in
  XCPU/XFLAGS (never `-fno-expensive-optimizations`: GCC 13 miscompiles
  scan.c with it), and run `make hatari-test`, which runs the self-test
  on an ST too. Code an ST runs per pixel or per byte avoids 32-bit multiplies
  and long shifts (tos.c does those in software).
- Pictures and text colors go through src/gem/colour.c (no VDI; tested on
  the host). `make colour-test` checks them pixel by pixel in eleven screen
  modes, the ST's too, and the family's help front page (a test guide,
  tests/fixtures/front, made by tests/regen.sh) on 1 MB machines; in TT low and the Falcon's 320-wide true
  color only the accessory runs (guideline 5.2), asked by tests/askhelp.c.
- No accessory on a machine with under 2 MB of ST RAM (decided 26 Nov 2026; guidelines 2.1): right
  after its Desk entry, common's `acc_small_machine()`; there it takes no heap, opens no workstation,
  loads no fonts and builds no index, and AC_OPEN shows `acc_small_alert` only (EHYPVIEW.PRG is the
  1 MB reader). `make small-acc-test` (tests/hatari/small_acc.py): ST-1's alert and nothing taken,
  ST-2's usual start; the accessory's 1 MB cases are ST-2's (colour-test, gate row 10).
- An accessory's memory is its own (guidelines 2.2, common 9fd1335): every GEMDOS block it takes goes
  through libc's `acc_core` (stmem.c's ST RAM areas, gemui.c's icon buffer; `acc_free` for any it gives
  back), owned by it on plain TOS, never by the program that was current. small_acc.py's held case
  (`--held`, ST-2): programs the desktop starts one after another (HELDFAST.PRG at boot, then
  HELDSLOW.PRG with no fast-load bit, each filling all it is given), then the library and a viewer.
- The accessory starts quietly (guideline 2.2): nothing but set-up before
  its first event call, and the index (src/core/libjob.c) in short steps
  through common/ui/bgwork.c. `make quiet-test` measures it with an
  `-DAES_PROFILE` build: no stretch over 50 ms while it reads and indexes.
  No file stays open from one step to the next, nor across any event call,
  and no GEMDOS memory is taken after `acc_heap()` (guidelines 2.2), which
  is common/ui/accmem.c's `acc_heap_take` (HEAPKB=, else MEMKB=, written by
  `acc_mem_note` after the index job: the index and PAGEKB=, what a viewer's
  pages needed, 64 KB until `acc_mem_grow` measures more when a viewer window
  closes; PAGEKB= only grows), with nothing malloc'd before it
  (`heap_early`; the INF is read into the stack first; with TT RAM a block
  of ST RAM for the pictures, else they come from the heap);
  test_index.c checks the library job's steps.
- The icon is the family's lifebuoy (guidelines 5.5), drawn in AERA-Atari's
  common/icons/EHYPVIEW.txt (a pixel is changed there, not here); `make icons`
  (common/tools/appicon.py) writes src/gem/icon*.h, docs/icon*.png and
  icons/ (committed). The About box (src/gem/about.c) follows
  EMail's, ECal's and EContact's.
- The Font dialog is the family's, common/ui/fontsel.c (guidelines 5.3);
  src/gem/font.c keeps EHypView's part (FONT= by name, ^+ ^-, the font
  protocol through `fontsel_usable`). The accessory calls `vst_load_fonts`
  only in `font_init()`, before its first event call: always under NVDI
  (the `NVDI` cookie), so its dialog lists the program's fonts; under
  FONTGDOS or SpeedoGDOS only when `FONT=` names a GDOS font, and then the
  dialog lists EHYPVIEW.FNT's fonts "from the next start" (guidelines 2.2). Hatari has no GDOS:
  say so when a change touches it.
- Control shortcuts test `key_ctrl(kstate, key)` (common/atari/gem.h),
  never `kstate & K_CTRL` alone: a ^key typed while EHypView is busy
  arrives with kstate 0 (guidelines 3.2).
- Tabs (decided 31 Oct 2026: the proposal as it stood): a viewer holds up to TABS_MAX (8)
  pages, `viewer.view` the one in front, the others `view_parked` (src/view/view.c `view_park` /
  `view_unpark`: place and history kept, hypertext and page let go, read again when shown; host
  tested). src/gem/tabs.c lays the strip out (tests/test_tabs.c); it shows under the toolbar with
  two tabs or more (`head_h()`). ^-click / ^Return / Link in new tab open one in front; ^Tab,
  ⇧^Tab; ^U and the closer close the tab in front, the window with its last; tabs are dropped when
  the window closes. gui-test's mouse scenario and bubble scenario check them.
- Tooltips (guidelines 3.4): toolbar buttons, and a tab whose title is cut, after a second; through
  BubbleGEM (`BUBBLEGEM_SHOW` to "BUBBLE  ", the text in `av_shared` memory taken before the first
  event call) when it runs, else EHypView's own box. gui-test's bubble scenario runs common's
  stand-in (tests/notify's BUBBLE.PRG as BUBBLE.ACC).
- Presses (guidelines 5.8, decided 1 Nov 2026): the program asks evnt_multi for one click (0x101; the
  accessory two for now, the AERA Orchestrator's call for 1.38: on TOS one lost a double click's second press;
  EHypView has no double click), a link, a library row or a Continue button is drawn chosen on the press (only
  the rows or links it left and took) and acted on when let go over it (`app_press`, common's
  `press_track` in src/gem/press.h); a library row moved 4 px while held is dragged (4.2). Buttons
  EHypView draws (the toolbar, a tab, Open and Index, a Subjects line while a search shows) go
  through `app_press_box`. `make speed-test` with SPEED_ONLY=click times the press and the
  release apart.
- Drawing outside a WM_REDRAW (a press, a redraw of our own) goes through the window's rectangle list
  under BEG_UPDATE, and the check that the window is in front is made inside the lock (the hub's audit,
  13 Dec 2026, after a tester's EUpdate painted over a window lying on it under XaAES): `app_press_box`
  draws only in the rectangles it read under the lock. `make overlap-test` (tests/hatari/overlap_test.py,
  common's xaaes rig and its WINBOX.PRG): another program's window over a viewer, moved five times,
  nothing of ours on it.
- GUI events for the tests go out through NatFeats as "EHV ..." lines
  (log_event); tests/run_gui.py waits for them.
- Only `atari/plat_tos.c` is EHypView's own runtime; the rest (start-up, C library, TOS, AES/VDI,
  elf2tos.py) is `common/`.

## Maintenance mode (decided 1 Nov 2026; 17 Nov 2026)

EHypView is in maintenance mode while EWeb, EPDF and EPlay go to 1.0 (AERA-Atari, ATARI-APP-GUIDELINES.md,
section 8). Maintenance means no new features and no speed rounds of its own, nothing more (decided 17 Nov
2026: "all applications must adhere to family rules and be notified. We will review whether they need to
issue a release. Applications on maintenance does not mean they contain faults"):
- Every family rule holds for EHypView as for the focus apps. The AERA Orchestrator notifies each new or changed rule
  and each shared fix, with what to do; do it, and keep `common/` synced to AERA-Atari's common branch
  (`tools/sync-common.sh`).
- Whether a change needs a release is reviewed with the owner through the AERA Orchestrator; a fault fix rides the next
  release unless it is the exception above (data loss, security, a crash), and the notes say why.
- Nothing runs in the background; the session waits for the owner or the AERA Orchestrator.
- Only the owner's explicit word ends this mode. The AERA Orchestrator passes it on quoting him.

**Lifted for two items (decided 19 Nov 2026: both items)** until both are released;
maintenance then comes back:
1. The speed rig's open row, the line scroll within the guidelines' time on ST and Falcon-4, "and every
   other row too".
2. EHypView's own small dialogs in the family's look: the black title band (D22), bitmap check boxes and radio
   buttons up to four choices (D23, D24), buttons 10 wide (D26), an out-of-range number refused with an
   alert that says what to type (D30); common's dlgbuild and engine wherever they fit. "Look there
   anyway?" stays as it is (decided 19 Nov 2026: unchanged): `[2][C:\NOWHERE isn't a folder on this
   Atari.|Look there anyway?][Keep|Change]`, Keep the default.
The same gate as any release: the pairs against 2.7 (the D39 rows timed at the whole-desk layout), then
the candidate to the AERA Orchestrator for the family check.
Done in 2.9 (20 Nov 2026): the speed rows (the ST's and the line scroll's times over the guidelines
accepted by the owner, 20 Nov, named in tests/hatari/speed.py's ACCEPTED) and START as four radios. Back in
maintenance mode. The help front page's pictures loaded more frugally (the accessory's heap on a 1 MB machine;
the AERA Orchestrator's (c), 20 Nov) was dropped on 26 Nov 2026: the accessory runs on 2 MB or more, and colour-test's ST-2
case shows both pictures at its first boot.

**Lifted for the FireBee edition (decided 22 Nov 2026: the apps native on the FireBee;
guidelines 7.4)** until it is released; maintenance then comes back. Two packages (decided 22 Nov: one for the
FireBee and one for the ST, TT and Falcon, with the same names): `ehypview-x.y.zip` as before, and
`ehypview-x.y-firebee.zip` with the same names, its `ehypview.prg` and `.acc` ColdFire code made by common's
`tools/mkfirebee.py --elf build/atari/ehypview.elf` (build/fb, binary/firebee); the loose release files are
the standard package's. Each build names the other package (`cpu_cf_alert` and `cpu_cf_acc_alert` in the
68000 build, `cpu_alert` and `cpu_acc_alert` under `__mcoldfire__`; the owner's words through the AERA Orchestrator, lines of
30 characters at most); an accessory on the wrong machine shows its alert from its Desk entry. Tests: the
core under `qemu-m68k -cpu cfv4e` against the host's (`make cf-test`: the HYP reader, the index, the
search), each build's alert on the wrong machine and each accessory's boot reaching the desktop
(`make firebee-test`), and the full gate for the 68000 files against 2.9.
Done in 2.10 (22 Nov 2026): the two packages, the alerts, the tests (gate row 7 is now the stand-in's
refusals and the accessories' boots); the IMAGES start rows at 405 ms on ST:mono and 485 ms on ST:med
accepted by the owner (decided 22 Nov 2026, with the release; AERA-Atari PERF-REVISIT 9b43ddc). Back in maintenance
mode.

**Lifted for the family rules and speed (decided 22 Nov 2026: the family rules and speed)** until
released; maintenance then comes back. Done in 2.11 (23 Nov 2026):
- the rules: the full-text search's `45%` and Undo to stop it (D35, 3.2); the library's selection from
  common's theme.c (D42: `theme_keep`, `theme_palette` = pagedraw's `screen_palette()`, read once a start,
  `theme_roles` P_SEL only, 16 colors and up); ⇧^S hides or shows the Subjects pane (D45);
- D39: further viewers cascaded, a title bar down and right of the last, room for four steps; W18: `WINDOW=`
  and `PANES=` written only when changed (gui-test's cascaded and INF-untouched cases);
- speed: a picture copied only for its rows in the band, text transparent only over a picture or drawing
  (`over_gfx`); common's scr_rows by the CPU whenever the screen's form is known. The rows over the limits
  accepted (decided 23 Nov 2026, with the release; AERA-Atari PERF-REVISIT 30f82bd) are in
  tests/hatari/speed.py's ACCEPTED; the picture pages' line scrolls stay owed for when speed is the focus.
- the owner not named as who asked or decided on GitHub (AERA-Atari c7279f0, 37e434d): comments, commits,
  the published notes (the Notes workflow, `.github/workflows/notes.yml`, cleaned 12 of 51).
Back in maintenance mode.

**2.12 (28 Nov 2026), a fault release** (the AERA Orchestrator's go): the help front page on a 256-color screen in the
accessory, reported on the reference configuration.
- The pictures in the screen's pens of now: 2.11's one palette read at the start (`screen_palette`) counted
  for the first page laid out, the accessory's long after its boot, when the program in front may have set
  pens; `screen_palette_stale()` at the first event call. colour-test's pens case (MODES=pens).
- The accessory learns what a page's pictures need: AC_CLOSE (the AES closing its window when the program
  asking ends) measures and saves as a close does; a picture lost for memory counts what it needed
  (`layout_short_take`); in the accessory a picture's planes are made in its unpacked block. colour-test's
  learns case (MODES=learns): both pictures from the second start on (the first start's 160 KB holds the
  banner beside the index job: accepted by the AERA Orchestrator).
- With what main held since 2.11: common to 9fd1335, no accessory under 2 MB (2.1), its memory its own (2.2).
- Speed: the IMAGES start on ST:med at 455-460 (layout; within the 485 accepted on 22 Nov) and the search
  letter on ST:mono at 52.5 (within the 55 of 23 Nov), named in tests/hatari/speed.py's ACCEPTED.
Back in maintenance mode.

**2.13 (30 Nov 2026), what main held** (decided 30 Nov 2026: release what is ready on main; maintenance
lifted for this release only, the AERA Orchestrator's go): the Desk entry `  E-Hyper View` (guidelines 1.1, AERA-Atari
9723174); the About box's font put back (`font_again`); common to 48924ed; the gate's core six and how deep
each rig runs (above); CI's host job with the m68k compiler. The gate: the six, the FireBee stand-in and
ST-1's small_acc; the speed pairs against 2.12 with no row slower. Back in maintenance mode.

**2.14 (3 Dec 2026), the latest code released** (decided 3 Dec 2026: every application released with its
latest code; maintenance lifted for this release only, the AERA Orchestrator's go):
- the windows onto common's ui/winset.c (AERA-Atari 03afdbe, guidelines 3.1, 3.2): `wins` holds the
  viewers and the library (`app_window_top`, `app_window_opened`, `app_window_gone`; a window with no
  memory left for it closed again with an alert); ^W brings the window longest behind to the front, ^U
  closes the front one; the Window menu lists them oldest first, titles cut at 30 characters, "No window"
  when there is none, written again only when the front window, the set or a viewer's page changed
  (winset_menu asks the AES for the front window; the ST's start stayed within a tick of 2.13's);
- the Window menu holds the windows' commands (AERA-Atari ac28c16, guidelines 3.1, ui/MENUS.md 1.4, 1.5):
  New window ^N, Close window ^U, Next window ^W, a line, the windows; File ends with Quit ^Q; the keys as
  they were; the accessory's menu in the bar's order; Keys..., the guide and gui-test with it;
- the Settings standard's second part (main since 2 Dec: the row of air, nothing left behind on a switch);
- common to 1da4440.
The gate: the checks, the core six, the speed pairs against 2.13 on Falcon-4:256 with NVDI, Falcon-4:16 and
ST:mono with no row slower beyond a tick. Back in maintenance mode.

**2.15 (5 Dec 2026), the arrows on a fast Falcon and EmuTOS** (decided 5 Dec 2026: every application
released; maintenance lifted for this release only, the AERA Orchestrator's go):
- common to a2ec483 (AERA-Atari 2f67f17) with ui's gem_emu.c: EmuTOS's AES repeats WM_ARROWED for one
  click; the first of a press is given, then none for 250 ms, then one every 60 ms at most. `gem_emu.o` is
  linked last, after cpucheck.o and version.o, so no code before it moves;
- the arrowed case (tests/run_gui.py) without its KNOWN marking: three clicks, the arrow held 1.5 s
  (several lines, each one on), six short clicks 0.6 s apart (one line each), on TOS 4.04, TOS 1.04 and
  EmuTOS, Falcon-4:16 and ST:mono.
The gate: the checks, the core six, the speed pairs against 2.14 (three per machine) with no row slower
beyond a tick; the IMAGES start on Falcon-4:256 with NVDI, 230 -> 240, cleared by the AERA Orchestrator as
data placement with the same instructions (gemprof; tests/hatari/speed.py's note). The speed rig has no
held-arrow row: the arrowed case holds them. Back in maintenance mode.

**2.16 (10 Dec 2026), bold text on true-color screens** (decided 10 Dec 2026: release all four, the
backlog emptied; maintenance lifted for this release only, the AERA Orchestrator's go):
- a subject's bold heading and the About box's name drawn on a graphics card's 16, 24 and 32-bit screen
  (common to 9b0765b45); gate row 5 on ARAnyM checks their pixels; EHypView's own libwin.c built by its
  own rule; cf-test's qemu with a guest base (`-B`);
- the guidelines 1.5-1.7: the docs' real-Falcon wording, docs/CORPUS.md, and `make shots` making the
  README's showcase picture, the library's two and USING.md's toolbar and Settings illustrations (on main
  after approval, 10 Dec 2026; illustrations don't count toward the three).
The gate: the checks, the full gate (all rows), the speed pairs against 2.15 with no row slower beyond a
tick; the front page's page scroll on ST:mono, 185 -> 190, cleared by the AERA Orchestrator as timing on
gemprof (tests/hatari/speed.py's note). Back in maintenance mode.

**2.18 (15 Dec 2026), the backlog cleared** (decided 15 Dec 2026: every application's planned work released;
maintenance and the FMD hold lifted for this release only, the AERA Orchestrator's go):
- a press's box drawn only in the window's rectangles read under the lock (the hub's audit, 13 Dec);
  `make overlap-test` on common's WINBOX.PRG;
- common to 50250d5d: form_dial's FMD_START paired with FMD_FINISH in the pop-ups, dialogs and About
  box (a tester's MyAES; AERA-Atari 3736eb67).
The gate: the short set (decided 14 Dec 2026): make and make test, the overlap rig once, run_gui.py's
short boot (a pop-up, Settings, About) on Falcon-4:256 with NVDI and ST:mono, one speed pair against 2.17
on each of the three machines (the front page's start on Falcon-4:256 with NVDI, 130 -> 135 over three
pairs); three ST:mono rows a tick over their accepted times, cleared by the AERA Orchestrator and named in
tests/hatari/speed.py's ACCEPTED. Back in maintenance mode.

### UI backlog (the owner's UI decisions, 9 Nov 2026; AERA-Atari a261597, standards/ui)

All done (2.0, 2.1 and 2.11; checked against the code 26 Nov 2026): the list stays as the record of where
each one went. A new UI decision from the AERA Orchestrator is taken the way the list's were: S items with a release made
anyway, H only if that release is otherwise untouched; every GEM release still passes the speed rig.
1. Font... from View to Options, no key; ⇧^F goes (D6, MD2). S.
2. Index leaves ^I (D2, MD13). S. The new key is still open: change nothing until the AERA Orchestrator passes the owner's answer.
3. File: Close window, Next window, Quit, a line above the group and none inside it (MD8, MD9). S.
4. Help: the guide item reads `EHypView help` with no key, and `Keys...` is added; the Help key still
   shows the hypertext's own help page (D10, D11, MG5, MD4). H.
5. The asks (`[ Keep |Change]` and the like) get a black title band (D22, C4). H. Alert padding waits
   for the AERA Orchestrator (C19); "Look there anyway?" stays as it is (decided 19 Nov 2026).
6. The viewer's first window on the whole desk (D39, W11). S. Further viewers cascaded (done in 2.11).
7. INF: `FONT=name` and `POINT=pt` become `FONT=name,points`, `POINT=` read once (D43, D44, W18). S.
   `PANES=` and the library's `WINDOW=`, written only when changed (decided 22 Nov 2026; done in 2.11).
8. Clipboard: `Copied to the clipboard.` for `The page is on the clipboard.` (D50, W17). S.
9. A disabled toolbar button drawn as the AES's DISABLED, not the dim pattern (W2). S.
10. Arrows and Shift+Up/Down page `rows - 1` (W5). S; waits for the AERA Orchestrator (key_shift).
11. The library window handles `WM_BOTTOMED` (W13). S.
12. Build with `-DDLG_CLICK` (C16). S.
13. Tooltips from the shared tooltip.c, 0.7 s for 1 s (D18, MD21, W19). S; waits for the AERA Orchestrator. Window
    arrows to the pane under the pointer (D37); waits for the AERA Orchestrator.

Nothing to do: the toolbar's look and behavior (D33), About first in the ≡ menu, Insert opens the menu.

**Alignment (decided 10 Nov 2026): maintenance mode lifted for it** until the AERA Orchestrator says it is done.
2.0 (11 Nov) carried items 1, 2 (Index on ⇧^T), 3, 4 and 8, with the crash catcher's XBRA fix and
the shared code synced. The rest goes out as 2.1, with the build writing lowercase names (6.6). On main
for 2.1: the pop-ups on `popup_m`, Settings' choices on `popup_over` (D15, D27); the name asks under a band
(ask.c, D22) and `[Keep|Change]` (C19); `-DDLG_CLICK` (C16): Settings waits for a page's or a pop-up
button's release before it draws (`let_go_over`, dialog.h's rule), then draws the two tabs and the page
alone (`dlg_draw_range`); gui-test's quick scenario double-clicks the pages at 70 and 150 ms on ST-1 and
Falcon-4:256 with NVDI. Step 5: the first viewer window on the whole desk (D39); paging rows - 1
(`page_lines`, `page_rows`; W5) with Shift read by `key_shift`; the window's arrows over the Subjects pane
scroll it (common's `arrow_target`, D37); the library handles `WM_BOTTOMED` (W13); a disabled toolbar
button grayed by the AES (`objc_draw` of a DISABLED box over it, W2).

**At that release, the reference configuration in the rigs** (decided 10 Nov 2026; AERA-Atari 148df17,
`machines.ERZ_MACHINE`, `machines.erz_env()`): one of the Falcon function runs (hatari-test, gui-test,
colour-test's Falcon run besides the 16-color and true-color cases) becomes `Falcon-4:256` with
`AERA_WITH_NVDI=1`, in place of a second Falcon run, not added to it. Without TOS images or NVDI the
same machine runs on EmuTOS and the report says "stand-in". At least 60% of a candidate's boots under
NVDI, ST boots counted (decided 7 Nov).
