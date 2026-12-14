# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 AERA | Erez Yaary
# EHypView
#
#   make            build the host tools (hypdump) into build/host
#   make test       build and run the test suite on the host
#   make asan       the same, with AddressSanitizer/UBSan
#   make m68k-test  run the suite on big-endian 68020 code under QEMU
#                   (needs gcc-m68k-linux-gnu and qemu-user-static)
#   make atari      build the Atari programs (68000: ST, STE, TT, Falcon) into
#                   build/hatari and binary/ (needs gcc-m68k-linux-gnu)
#   make hatari-test run EHVCHECK.PRG in Hatari (Falcon:16, ST:mono) and compare
#                   its report with the host build's (needs hatari)
#   make gui-test   drive EHYPVIEW.PRG in Hatari with the keyboard and mouse
#                   (needs Xvfb and xdotool for the mouse)
#   make quiet-test the accessory's start and indexing measured in Hatari:
#                   no stretch over 50 ms between event calls
#   make speed-test each action's longest stretch on ST and Falcon-4 against
#                   the guidelines' times (tests/hatari/speed.py)
#   make icons      the icon again from common/icons/EHYPVIEW.txt: src/gem/icon*.h,
#                   docs/icon*.png, icons/ (python3-pil for the PNGs)
#   make dist       a release in dist/: ehypview-x.y.zip and ehypview-x.y-firebee.zip
#
# binary/ is what make builds, never committed: releases carry the
# programs (.github/workflows/release.yml).

CC      ?= cc
CFLAGS  ?= -O2 -g
WARN     = -std=c99 -Wall -Wextra -pedantic -Wshadow -Wstrict-prototypes
CPPFLAGS = -Isrc/core -Isrc/view

CROSS   ?= m68k-atari-mint-
XCFLAGS  = -O2 -fomit-frame-pointer

# portable core (also built for the Atari) + the host platform layer
CORE_PORT = src/core/lh5.c src/core/hypfile.c src/core/page.c src/core/charset.c \
            src/core/ref.c src/core/inf.c src/core/pool.c src/core/fsys.c \
            src/core/index.c src/core/names.c src/core/scan.c src/core/resolve.c src/core/plat.c \
            src/core/search.c src/core/libjob.c
CORE_SRC  = $(CORE_PORT) src/core/plat_posix.c
VIEW_SRC  = src/view/view.c src/view/library.c src/view/fontpref.c src/view/bookmark.c

HOST     = build/host
CORE_OBJ = $(patsubst src/core/%.c,$(HOST)/%.o,$(CORE_SRC)) $(HOST)/view.o $(HOST)/library.o $(HOST)/fontpref.o $(HOST)/bookmark.o

all: $(HOST)/hypdump $(HOST)/test_core $(HOST)/test_index $(HOST)/test_view $(HOST)/test_library \
     $(HOST)/test_menu $(HOST)/test_toolbar $(HOST)/test_tabs $(HOST)/test_colour $(HOST)/test_stmem $(HOST)/test_stmem_acc $(HOST)/test_fonts $(HOST)/test_bookmark \
     $(HOST)/test_fontsel $(HOST)/test_accmem $(HOST)/test_dialog

$(HOST)/%.o: src/core/%.c src/core/*.h | $(HOST)
	$(CC) $(CPPFLAGS) $(WARN) $(CFLAGS) -c -o $@ $<

$(HOST)/%.o: src/view/%.c src/view/*.h src/core/*.h | $(HOST)
	$(CC) $(CPPFLAGS) $(WARN) $(CFLAGS) -c -o $@ $<

$(HOST)/libehv.a: $(CORE_OBJ)
	rm -f $@
	ar rcs $@ $^

$(HOST)/hypdump: tools/hypdump.c $(HOST)/libehv.a
	$(CC) $(CPPFLAGS) $(WARN) $(CFLAGS) -o $@ $< $(HOST)/libehv.a

$(HOST)/test_core: tests/test_core.c $(HOST)/libehv.a
	$(CC) $(CPPFLAGS) $(WARN) $(CFLAGS) -o $@ $< $(HOST)/libehv.a

$(HOST)/test_index: tests/test_index.c $(HOST)/libehv.a
	$(CC) $(CPPFLAGS) $(WARN) $(CFLAGS) -o $@ $< $(HOST)/libehv.a

$(HOST)/test_view: tests/test_view.c $(HOST)/libehv.a
	$(CC) $(CPPFLAGS) $(WARN) $(CFLAGS) -o $@ $< $(HOST)/libehv.a

$(HOST)/test_library: tests/test_library.c $(HOST)/libehv.a
	$(CC) $(CPPFLAGS) $(WARN) $(CFLAGS) -o $@ $< $(HOST)/libehv.a

$(HOST)/test_fonts: tests/test_fonts.c $(HOST)/libehv.a
	$(CC) $(CPPFLAGS) $(WARN) $(CFLAGS) -o $@ $< $(HOST)/libehv.a

# an accessory's memory (common/tests/accmem, with its stubbed GEMDOS)
$(HOST)/test_accmem: common/tests/accmem/test_accmem.c common/ui/accmem.c common/ui/accmem.h | $(HOST)
	$(CC) $(CFLAGS) -Icommon/tests/accmem/stub -Icommon/ui -o $@ common/tests/accmem/test_accmem.c common/ui/accmem.c

# the shared dialog loop and its fields that hold more than they show
# (guidelines 5.4), against common/tests/dialog's stand-in AES
$(HOST)/test_dialog: common/tests/dialog/test_dialog.c common/ui/dialog.c common/ui/field.c common/ui/field.h common/ui/dialog.h common/ui/eye.c | $(HOST)
	$(CC) $(CFLAGS) -Icommon/tests/dialog/stub -Icommon/ui -Icommon/atari -o $@ common/tests/dialog/test_dialog.c common/ui/dialog.c common/ui/field.c common/ui/eye.c

# the family's Font dialog, its part without GEM (common/tests/fontsel)
$(HOST)/test_fontsel: common/tests/fontsel/test_fontsel.c common/ui/fontsel.c common/ui/fontsel.h | $(HOST)
	$(CC) $(CFLAGS) -DFONTSEL_NAMES_ONLY -Icommon/ui -o $@ common/tests/fontsel/test_fontsel.c common/ui/fontsel.c

$(HOST)/test_bookmark: tests/test_bookmark.c $(HOST)/libehv.a
	$(CC) $(CPPFLAGS) $(WARN) $(CFLAGS) -o $@ $< $(HOST)/libehv.a

# the menu tree is plain data: built and checked on the host too
$(HOST)/test_menu: tests/test_menu.c src/gem/menu.c src/gem/menu.h src/view/bookmark.h common/ui/mbar.c common/ui/mbar.h common/atari/gem.h | $(HOST)
	$(CC) -Isrc/gem -Isrc/view -Isrc/core -Icommon/ui -Icommon/atari $(WARN) $(CFLAGS) -o $@ tests/test_menu.c src/gem/menu.c common/ui/mbar.c

# so is the toolbar's layout
$(HOST)/test_toolbar: tests/test_toolbar.c src/gem/toolbar.c src/gem/toolbar.h | $(HOST)
	$(CC) -Isrc/gem $(WARN) $(CFLAGS) -o $@ tests/test_toolbar.c src/gem/toolbar.c

# and the tab strip's
$(HOST)/test_tabs: tests/test_tabs.c src/gem/tabs.c src/gem/tabs.h | $(HOST)
	$(CC) -Isrc/gem $(WARN) $(CFLAGS) -o $@ tests/test_tabs.c src/gem/tabs.c

$(HOST)/test_colour: tests/test_colour.c src/gem/colour.c src/gem/colour.h | $(HOST)
	$(CC) -Isrc/gem $(WARN) $(CFLAGS) -o $@ tests/test_colour.c src/gem/colour.c

# and the pictures' ST RAM, with malloc for GEMDOS (the program's, the accessory's)
$(HOST)/test_stmem: tests/test_stmem.c src/gem/stmem.c src/gem/stmem.h | $(HOST)
	$(CC) -Isrc/gem $(WARN) $(CFLAGS) -o $@ tests/test_stmem.c src/gem/stmem.c
$(HOST)/test_stmem_acc: tests/test_stmem_acc.c src/gem/stmem.c src/gem/stmem.h | $(HOST)
	$(CC) -Isrc/gem $(WARN) $(CFLAGS) -o $@ tests/test_stmem_acc.c src/gem/stmem.c

$(HOST):
	mkdir -p $@

test: all build/prof/EHYPVIEW.PRG    # (the timed build: profpad checks its layout)
	$(HOST)/test_core tests/fixtures
	$(HOST)/test_index tests/fixtures
	$(HOST)/test_view tests/fixtures
	$(HOST)/test_library tests/fixtures
	$(HOST)/test_menu
	$(HOST)/test_toolbar
	$(HOST)/test_tabs
	$(HOST)/test_colour
	$(HOST)/test_stmem
	$(HOST)/test_stmem_acc
	$(HOST)/test_fonts
	$(HOST)/test_bookmark
	$(HOST)/test_fontsel
	$(HOST)/test_accmem
	$(HOST)/test_dialog
	sh tests/run_golden.sh $(HOST)/hypdump

asan:
	$(MAKE) test HOST=build/asan CFLAGS="-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all"

# --- big-endian check: Linux/m68k binaries run under QEMU --------------

M68K_CC = m68k-linux-gnu-gcc
M68K    = build/m68k-linux

m68k-test: $(CORE_SRC) $(VIEW_SRC) src/core/*.h src/gem/menu.c src/gem/toolbar.c src/gem/tabs.c src/gem/colour.c src/gem/stmem.c common/ui/mbar.c tests/test_menu.c tests/test_toolbar.c tests/test_tabs.c tests/test_colour.c tests/test_stmem.c tests/test_stmem_acc.c tests/test_fonts.c tests/test_bookmark.c tests/test_core.c tests/test_index.c tests/test_view.c tests/test_library.c tools/hypdump.c
	mkdir -p $(M68K)
	$(M68K_CC) $(CPPFLAGS) $(WARN) -O2 -static -o $(M68K)/test_core tests/test_core.c $(CORE_SRC)
	$(M68K_CC) $(CPPFLAGS) $(WARN) -O2 -static -o $(M68K)/test_index tests/test_index.c $(CORE_SRC)
	$(M68K_CC) $(CPPFLAGS) $(WARN) -O2 -static -o $(M68K)/test_view tests/test_view.c $(CORE_SRC) $(VIEW_SRC)
	$(M68K_CC) $(CPPFLAGS) $(WARN) -O2 -static -o $(M68K)/test_library tests/test_library.c $(CORE_SRC) $(VIEW_SRC)
	$(M68K_CC) -Isrc/gem -Isrc/view -Isrc/core -Icommon/ui -Icommon/atari $(WARN) -O2 -static -o $(M68K)/test_menu tests/test_menu.c src/gem/menu.c common/ui/mbar.c
	$(M68K_CC) -Isrc/gem $(WARN) -O2 -static -o $(M68K)/test_toolbar tests/test_toolbar.c src/gem/toolbar.c
	$(M68K_CC) -Isrc/gem $(WARN) -O2 -static -o $(M68K)/test_tabs tests/test_tabs.c src/gem/tabs.c
	$(M68K_CC) -Isrc/gem $(WARN) -O2 -static -o $(M68K)/test_colour tests/test_colour.c src/gem/colour.c
	$(M68K_CC) -Isrc/gem $(WARN) -O2 -static -o $(M68K)/test_stmem tests/test_stmem.c src/gem/stmem.c
	$(M68K_CC) -Isrc/gem $(WARN) -O2 -static -o $(M68K)/test_stmem_acc tests/test_stmem_acc.c src/gem/stmem.c
	$(M68K_CC) $(CPPFLAGS) $(WARN) -O2 -static -o $(M68K)/test_fonts tests/test_fonts.c $(CORE_SRC) $(VIEW_SRC)
	$(M68K_CC) $(CPPFLAGS) $(WARN) -O2 -static -o $(M68K)/test_bookmark tests/test_bookmark.c $(CORE_SRC) $(VIEW_SRC)
	$(M68K_CC) $(CPPFLAGS) $(WARN) -O2 -static -o $(M68K)/hypdump tools/hypdump.c $(CORE_SRC)
	printf '#!/bin/sh\nexec qemu-m68k-static "%s" "$$@"\n' "$(CURDIR)/$(M68K)/hypdump" > $(M68K)/hypdump.sh
	chmod +x $(M68K)/hypdump.sh
	qemu-m68k-static $(M68K)/test_core tests/fixtures
	qemu-m68k-static $(M68K)/test_index tests/fixtures
	qemu-m68k-static $(M68K)/test_view tests/fixtures
	qemu-m68k-static $(M68K)/test_library tests/fixtures
	qemu-m68k-static $(M68K)/test_menu
	qemu-m68k-static $(M68K)/test_toolbar
	qemu-m68k-static $(M68K)/test_tabs
	qemu-m68k-static $(M68K)/test_colour
	qemu-m68k-static $(M68K)/test_stmem
	qemu-m68k-static $(M68K)/test_stmem_acc
	qemu-m68k-static $(M68K)/test_fonts
	qemu-m68k-static $(M68K)/test_bookmark
	sh tests/run_golden.sh $(M68K)/hypdump.sh

# --- Atari programs ----------------------------------------------------
#
# Built like ECal: a stock m68k ELF compiler (gcc-m68k-linux-gnu), no
# MiNTLib (common/atari/ is a small freestanding runtime, the AERA
# programs' shared code: a git subtree of github.com/whomper/AERA-Atari,
# changed there and brought here with tools/sync-common.sh), and
# common/tools/elf2tos.py writes the TOS program header and relocation table.
# atari/plat_tos.c is EHypView's own: the platform layer on GEMDOS.

XCC      = m68k-linux-gnu-gcc
GCCINC  := $(shell $(XCC) -print-file-name=include 2>/dev/null)
# one build for every machine: ST, STE, TT and Falcon. A 68000 faults on
# a word read at an odd address, and GCC 13 joins byte reads into one
# (be32() in the HYP and REF readers, a struct's bytes) even with
# -mstrict-align: its bswap pass, turned off here (as -fno-store-merging
# does for stores; it says so in a note on every file).  Not with
# for size (a quarter smaller than -O2): the accessory's code is memory
# taken from the programs; functions and data nobody calls are left out
# (--gc-sections)
XOPT    ?= -Os
# -fno-expensive-optimizations: GCC 13 then miscompiles scan.c
XCPU    ?= -m68000 -mstrict-align -fdisable-tree-bswap
XFLAGS   = $(XCPU) $(XEXTRA) $(XOPT) -fomit-frame-pointer -ffreestanding -fno-builtin \
           -fno-pic -fno-pie -fno-tree-loop-distribute-patterns -fno-store-merging \
           -fno-asynchronous-unwind-tables -ffunction-sections -fdata-sections -Wall -Wextra -Werror=implicit-function-declaration \
           -DEHV_TOS -DDLG_CLICK -nostdinc -isystem $(GCCINC) -Icommon/atari/include -Icommon/atari -Isrc/core \
           -Icommon/ui -Icommon/src
XLDFLAGS = $(XCPU) -nostdlib -static -no-pie -Wl,--emit-relocs -Wl,-T,common/atari/link.ld \
           -Wl,--gc-sections -Wl,--build-id=none -Wl,-z,noexecstack -Wl,--no-warn-rwx-segments

ATARI    = build/atari
HATARI_DIR = build/hatari
RUNTIME  = crt0 nf libc tos plat_tos gem crash crash_s alert dialog bidi
RT_OBJ   = $(addprefix $(ATARI)/,$(addsuffix .o,$(RUNTIME)))
XCORE_OBJ = $(patsubst src/core/%.c,$(ATARI)/core_%.o,$(CORE_PORT))
XHDRS    = $(wildcard src/core/*.h common/atari/*.h common/atari/include/*.h common/ui/*.h)

# the stack: 15 KB, four times the deepest the rigs found (3.7 KB after
# an alert, 1 Nov 2026: a STACK_PROBE build, make gui-test
# XEXTRA=-DSTACK_PROBE, then the "STACK" lines of its console logs);
# crt0's default is 48 KB. Every KB here is the accessory's, resident
STACK_SIZE ?= 15360
$(ATARI)/%.o: common/atari/%.S Makefile | $(ATARI)
	$(XCC) $(XCPU) -DSTACK_SIZE=$(STACK_SIZE) -c -o $@ $<
$(ATARI)/crash_s.o: common/atari/crash.S | $(ATARI)
	$(XCC) $(XCPU) -c -o $@ $<
$(ATARI)/crash.o: common/atari/crash.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 -Wno-sign-compare -Wno-unused-parameter -c -o $@ $<
$(ATARI)/%.o: common/atari/%.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 -Wno-sign-compare -Wno-unused-parameter -c -o $@ $<
$(ATARI)/%.o: common/ui/%.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -Isrc/gem -std=gnu99 -Wno-sign-compare -Wno-unused-parameter -c -o $@ $<
$(ATARI)/bidi.o: common/src/bidi.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 -Wno-sign-compare -Wno-unused-parameter -c -o $@ $<
$(ATARI)/%.o: atari/%.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 -Wno-sign-compare -Wno-unused-parameter -c -o $@ $<
$(ATARI)/core_%.o: src/core/%.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=c99 -pedantic -Wshadow -c -o $@ $<
$(ATARI)/view.o: src/view/view.c src/view/view.h $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -Isrc/view -std=c99 -pedantic -Wshadow -c -o $@ $<
$(ATARI)/library.o: src/view/library.c src/view/library.h $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -Isrc/view -std=c99 -pedantic -Wshadow -c -o $@ $<
$(ATARI)/fontpref.o: src/view/fontpref.c src/view/fontpref.h $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -Isrc/view -std=c99 -pedantic -Wshadow -c -o $@ $<
$(ATARI)/bookmark.o: src/view/bookmark.c src/view/bookmark.h $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -Isrc/view -std=c99 -pedantic -Wshadow -c -o $@ $<
$(ATARI)/%.o: src/gem/%.c src/gem/*.h src/view/*.h $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -Isrc/view -Isrc/gem -std=gnu99 -c -o $@ $<
# EHypView's library window, named as it is: common/ui has a libwin.c of
# its own (EMail's), which the common/ui rule above would otherwise take
$(ATARI)/libwin.o: src/gem/libwin.c src/gem/*.h src/view/*.h $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -Isrc/view -Isrc/gem -std=gnu99 -c -o $@ $<
$(ATARI)/ehvcheck.o: tests/ehvcheck.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 -c -o $@ $<
$(ATARI)/pagebench.o: tests/pagebench.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 -c -o $@ $<
$(ATARI):
	mkdir -p $@

$(ATARI)/askhelp.o: tests/askhelp.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 -c -o $@ $<
$(ATARI)/askhelp.elf: $(RT_OBJ) $(ATARI)/askhelp.o common/atari/link.ld
	$(XCC) $(XLDFLAGS) -o $@ $(RT_OBJ) $(ATARI)/askhelp.o -lgcc
$(HATARI_DIR)/ASKHELP.PRG: $(ATARI)/askhelp.elf common/tools/elf2tos.py
	mkdir -p $(HATARI_DIR)
	python3 common/tools/elf2tos.py $< $@

$(ATARI)/acopen.o: tests/acopen.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 -c -o $@ $<
$(ATARI)/acopen.elf: $(RT_OBJ) $(ATARI)/acopen.o common/atari/link.ld
	$(XCC) $(XLDFLAGS) -o $@ $(RT_OBJ) $(ATARI)/acopen.o -lgcc
build/fb/ACOPEN.PRG: $(ATARI)/acopen.elf common/tools/elf2tos.py
	@python3 common/tools/oddaccess.py $<
	mkdir -p build/fb
	python3 common/tools/elf2tos.py $< $@

$(ATARI)/launch.o: tests/launch.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 -c -o $@ $<
$(ATARI)/launch.elf: $(RT_OBJ) $(ATARI)/launch.o common/atari/link.ld
	$(XCC) $(XLDFLAGS) -o $@ $(RT_OBJ) $(ATARI)/launch.o -lgcc
$(HATARI_DIR)/LAUNCH.PRG: $(ATARI)/launch.elf common/tools/elf2tos.py
	mkdir -p $(HATARI_DIR)
	python3 common/tools/elf2tos.py $< $@

# common's stand-in for BubbleGEM (tests/notify), run as an accessory:
# gui-test's bubble scenario (the tooltips, guidelines 3.4)
$(HATARI_DIR)/BUBBLE.ACC: common/tests/notify/fakebgem.c common/ui/notify.h
	$(MAKE) -C common/tests/notify B=$(abspath build/bubble) $(abspath build/bubble)/BUBBLE.PRG
	mkdir -p $(HATARI_DIR)
	cp build/bubble/BUBBLE.PRG $@

$(ATARI)/ehvcheck.elf: $(RT_OBJ) $(XCORE_OBJ) $(ATARI)/ehvcheck.o common/atari/link.ld
	$(XCC) $(XLDFLAGS) -o $@ $(RT_OBJ) $(XCORE_OBJ) $(ATARI)/ehvcheck.o -lgcc
$(ATARI)/pagebench.elf: $(RT_OBJ) $(XCORE_OBJ) $(ATARI)/pagebench.o common/atari/link.ld
	$(XCC) $(XLDFLAGS) -o $@ $(RT_OBJ) $(XCORE_OBJ) $(ATARI)/pagebench.o -lgcc

GEM_OBJ  = $(ATARI)/view.o $(ATARI)/library.o $(ATARI)/fontpref.o $(ATARI)/bookmark.o $(ATARI)/ehypview.o \
           $(ATARI)/libwin.o $(ATARI)/menu.o $(ATARI)/toolbar.o $(ATARI)/tabs.o $(ATARI)/stmem.o $(ATARI)/mbar.o $(ATARI)/font.o $(ATARI)/fontsel.o $(ATARI)/about.o $(ATARI)/ehvset.o $(ATARI)/settings.o $(ATARI)/ask.o \
           $(ATARI)/aboutbox.o $(ATARI)/aboutline.o $(ATARI)/gemui.o $(ATARI)/av.o $(ATARI)/popup.o \
           $(ATARI)/iconify.o $(ATARI)/clip.o $(ATARI)/dd.o $(ATARI)/twin.o $(ATARI)/bgwork.o \
           $(ATARI)/bigbuf.o $(ATARI)/accmem.o $(ATARI)/field.o $(ATARI)/dlgbuild.o $(ATARI)/panebar.o $(ATARI)/libbar.o $(ATARI)/click.o $(ATARI)/arrowed.o $(ATARI)/tooltip.o $(ATARI)/theme.o $(ATARI)/winset.o

# the version: VERSION holds the last release (major.minor, e.g. 1.0),
# and the build never writes it. Every build shows it as it is in the
# About box; there is no -dev label, since only releases leave the
# build machine. tools/bump.py starts a release.
VERSION_STR := $(shell cat VERSION)

# written again whenever the string changes (a release commit changes VERSION)
$(ATARI)/version.c: FORCE | $(ATARI)
	@printf '/* written by the Makefile: do not edit */\nconst char app_version[] = "%s";\n' "$(VERSION_STR)" > $@.new
	@if cmp -s $@.new $@; then rm $@.new; else mv $@.new $@; fi
FORCE:
$(ATARI)/version.o: $(ATARI)/version.c
	$(XCC) $(XFLAGS) -std=c99 -c -o $@ $<

# (its map beside it: common/tools/profpad.py lays the timed build out by it)
# a page's redraw pinned by link order (the guidelines, Speed: "The hot
# loop is pinned by link order"): the AES/VDI calls, the text's cell loops,
# the page's lines and the colours straight after the start-up code, so no
# other edit moves them in a 68030's 256-byte instruction cache (common
# b51644b moved them: Falcon-4:16's front page drawn at the start 160 ->
# 175 ms; pinned, 160). Not hotcode.h's sort: profpad pads by object.
HOT_OBJ  = $(ATARI)/gem.o $(ATARI)/text.o $(ATARI)/pagedraw.o $(ATARI)/colour.o
APP_OBJ  = $(wordlist 1,2,$(RT_OBJ)) $(HOT_OBJ) $(filter-out $(ATARI)/gem.o,$(wordlist 3,99,$(RT_OBJ))) \
           $(XCORE_OBJ) $(GEM_OBJ) $(ATARI)/cpucheck.o $(ATARI)/version.o $(ATARI)/gem_emu.o
$(ATARI)/ehypview.elf: $(APP_OBJ) common/atari/link.ld
	$(XCC) $(XLDFLAGS) -Wl,-Map,$@.map -o $@ $(APP_OBJ) -lgcc

# one program, two names: it sees at start-up whether TOS loaded it as
# an accessory or started it as an application (PRGFLAGS 7: fast load,
# program and memory in TT/Alt RAM when there is some)
$(HATARI_DIR)/EHYPVIEW.PRG: $(ATARI)/ehypview.elf common/tools/elf2tos.py
	mkdir -p $(HATARI_DIR)
	PRGFLAGS=7 python3 common/tools/elf2tos.py $< $@
$(HATARI_DIR)/EHYPVIEW.ACC: $(HATARI_DIR)/EHYPVIEW.PRG
	cp $< $@

# test folder for the Atari check program: 8+3 names, one level of nesting
define make_fixt
	rm -rf $(1)/FIXT && mkdir -p $(1)/FIXT/SUB/DEEP $(1)/FIXT/IMAGES
	cp tests/fixtures/basic.hyp $(1)/FIXT/BASIC.HYP
	cp tests/fixtures/basic.ref $(1)/FIXT/BASIC.REF
	cp tests/fixtures/big.hyp $(1)/FIXT/BIG.HYP
	cp tests/fixtures/all.ref $(1)/FIXT/ALL.REF
	cp tests/fixtures/other.hyp $(1)/FIXT/SUB/DEEP/OTHER.HYP
	cp tests/fixtures/images.hyp $(1)/FIXT/IMAGES/IMAGES.HYP
	printf 'HDOC\0\0\0\100\0\005\003\002garbage' > $(1)/FIXT/BROKEN.HYP
endef

# (made again when a fixture changes, not only when the program does)
FIXT_SRC = $(wildcard tests/fixtures/*.hyp tests/fixtures/*.ref)

$(HATARI_DIR)/EHVCHECK.PRG: $(ATARI)/ehvcheck.elf common/tools/elf2tos.py $(FIXT_SRC)
	mkdir -p $(HATARI_DIR)
	python3 common/tools/elf2tos.py $< $@
	$(call make_fixt,$(HATARI_DIR))

$(HOST)/ehvcheck: tests/ehvcheck.c $(HOST)/libehv.a
	$(CC) $(CPPFLAGS) $(CFLAGS) -o $@ $< $(HOST)/libehv.a
$(HOST)/pagebench: tests/pagebench.c $(HOST)/libehv.a
	$(CC) $(CPPFLAGS) $(CFLAGS) -o $@ $< $(HOST)/libehv.a

atari: $(HATARI_DIR)/EHVCHECK.PRG $(HATARI_DIR)/EHYPVIEW.PRG $(HATARI_DIR)/EHYPVIEW.ACC \
       binary/EHYPVIEW.PRG binary/EHYPVIEW.ACC binary/firebee/EHYPVIEW.PRG binary/firebee/EHYPVIEW.ACC
	@# no word or long at an odd stack offset: an address error on a 68000
	@# (common/tools/oddaccess.py; common's accmem at sp+39, 27 Oct 2026)
	@python3 common/tools/oddaccess.py $(ATARI)/ehypview.elf $(ATARI)/ehvcheck.elf

# what goes onto the Atari: binary/ (built, never committed)
binary/EHYPVIEW.PRG binary/EHYPVIEW.ACC: binary/%: $(HATARI_DIR)/%
	mkdir -p binary
	cp $< $@
binary/firebee/EHYPVIEW.PRG binary/firebee/EHYPVIEW.ACC: binary/firebee/%: build/fb/%
	mkdir -p binary/firebee
	cp $< $@

# the FireBee package (the guidelines, 7.4; decided 22 Nov 2026: the apps
# native on the FireBee, as a second package with the same
# names): the same program as ColdFire code, made by common's mkfirebee.py
# from the 68000 build's own rules (build/cf/), under the same names. Each
# build names the other package (cpu_alert, cpu_cf_alert and the
# accessory's). In build/fb, not HATARI_DIR: the rigs boot that as C:
build/fb/EHYPVIEW.PRG: $(ATARI)/ehypview.elf common/tools/mkfirebee.py
	mkdir -p build/fb
	python3 common/tools/mkfirebee.py --elf $(ATARI)/ehypview.elf --outdir build/cf/ $@
build/fb/EHYPVIEW.ACC: build/fb/EHYPVIEW.PRG
	cp $< $@

# the icon: src/gem/icon.h and icon16.h (the About box), docs/icon*.png,
# and icons/ (EHYPVIEW.RSC, EHYPVNV.RSC for NVDI's own 256 colours, and
# ICN files for desktop icons), committed;
# a release carries them
# the family's icons (guidelines 5.5): the lifebuoy, drawn in AERA-Atari
# (common/icons/EHYPVIEW.txt), made into everything by common/tools/appicon.py
icons: common/icons/EHYPVIEW.txt common/tools/appicon.py
	python3 common/tools/appicon.py EHYPVIEW --rsc icons/EHYPVIEW.RSC --rscnv icons/EHYPVNV.RSC \
		--icn icons/EHYPVIEW.ICN --mask icons/EHYPVWMK.ICN --headers src/gem --docs docs

# the help file, EHYPVIEW.HYP, from docs/GUIDE.md with the family's front
# page (docs/front.json, common/tools/helpfront.py), and EHYPVIEW.REF, the
# pages' names for ST-Guide's index. Needs hcp (github.com/th-otto/hypview;
# common/tools/build-hcp.sh builds it): `make help HCP=/path/to/hcp`.
# EHypView's own reader then reads every page of it (hypdump)
HCP     ?= hcp
help: binary/EHYPVIEW.HYP
binary/EHYPVIEW.HYP: docs/GUIDE.md tools/mkhelp.py VERSION docs/front.json docs/help/WINDOW.IMG \
                     common/help/EHYPVIEW.IMG common/tools/helpfront.py common/tools/gemimg.py $(HOST)/hypdump
	mkdir -p build/help binary
	python3 tools/mkhelp.py docs/GUIDE.md VERSION build/help/EHYPVIEW.STG
	python3 common/tools/helpfront.py page docs/front.json build/help/EHYPVIEW.STG build/help/EHYPVIEW.STG
	$(HCP) -q -o $@ build/help/EHYPVIEW.STG >/dev/null
	test -s binary/EHYPVIEW.REF
	$(HOST)/hypdump check $@ >/dev/null

# the help file says the program's version (when it was made)
HYPCHECK = grep -q "EHYPVIEW.HYP $$(cat VERSION)" binary/EHYPVIEW.HYP || \
	  { echo "binary/EHYPVIEW.HYP isn't version $$(cat VERSION): make help"; exit 1; }

# drive EHYPVIEW.PRG in Hatari with the keyboard (screenshots in build/gui)
gui-test: atari $(HATARI_DIR)/ASKHELP.PRG $(HATARI_DIR)/LAUNCH.PRG $(HATARI_DIR)/BUBBLE.ACC
	python3 tests/run_gui.py $(HATARI_DIR) build/gui

# the accessory with a GDOS font under the owner's NVDI, alone (AERA_WITH_NVDI=1;
# skipped without it): tests/run_gui.py's accnvdi
accnvdi-test: atari $(HATARI_DIR)/ASKHELP.PRG
	python3 tests/run_gui.py $(HATARI_DIR) build/gui accnvdi

# the accessory's quiet start (the AERA guidelines, 2.2), measured: a build
# with -DAES_PROFILE=40 (common/atari/gem.c reports every stretch of 40 ms
# or more between event calls) booted with a library of 60 hypertexts,
# 6,720 pages (needs hatari, Xvfb and xdotool)
QUIET_DIR = build/aprof
quiet-test: atari
	$(MAKE) ATARI=$(QUIET_DIR)/obj HATARI_DIR=$(QUIET_DIR) XEXTRA=-DAES_PROFILE=40 $(QUIET_DIR)/EHYPVIEW.ACC \
		$(QUIET_DIR)/ASKHELP.PRG
	python3 tests/run_quiet.py $(QUIET_DIR) build/quiet

# the speed rig (the AERA guidelines, "Speed"): a build with
# -DAES_PROFILE=20, each action's longest stretch between event calls on
# ST:mono, ST:med and Falcon-4:16 (SPEED_MACHINES), against the
# guidelines' times (needs hatari; the accessory's case Xvfb and xdotool)
SPEED_DIR = build/speed
PROF      = build/prof
speed-test: atari $(PROF)/EHYPVIEW.PRG
	$(MAKE) ATARI=$(SPEED_DIR)/obj HATARI_DIR=$(SPEED_DIR) XEXTRA=-DAES_PROFILE=20 $(SPEED_DIR)/ASKHELP.PRG \
		$(SPEED_DIR)/LAUNCH.PRG
	cp $(PROF)/EHYPVIEW.PRG $(SPEED_DIR)/EHYPVIEW.PRG
	cp $(PROF)/EHYPVIEW.PRG $(SPEED_DIR)/EHYPVIEW.ACC
	python3 tests/hatari/speed.py $(SPEED_DIR) build/speed-out

# the timed EHypView the speed rig runs: the shipped objects but the two
# with AES_PROFILE (common's gem.c and ehypview.c), linked by
# common/tools/profpad.py at the shipped build's places modulo 256, so the
# rig times the layout that ships (the hub, 17 Nov 2026, from EPlay 1.45)
PROF_OBJ  = $(patsubst $(ATARI)/gem.o,$(PROF)/gem.o,$(patsubst $(ATARI)/ehypview.o,$(PROF)/ehypview.o,\
            $(APP_OBJ)))
$(PROF):
	mkdir -p $@
$(PROF)/gem.o: common/atari/gem.c $(XHDRS) | $(PROF)
	$(XCC) $(XFLAGS) -DAES_PROFILE=20 -std=gnu99 -Wno-sign-compare -Wno-unused-parameter -c -o $@ $<
$(PROF)/ehypview.o: src/gem/ehypview.c src/gem/*.h src/view/*.h $(XHDRS) | $(PROF)
	$(XCC) $(XFLAGS) -DAES_PROFILE=20 -Isrc/view -Isrc/gem -std=gnu99 -c -o $@ $<
$(PROF)/ehypview.elf: $(ATARI)/ehypview.elf $(PROF_OBJ) common/atari/link.ld common/tools/profpad.py \
		      common/atari/codepad.S
	python3 common/tools/profpad.py --ship $(ATARI)/ehypview.elf --out $@ --cpu=-m68000 --dir $(PROF)/pads \
	    --exclude $(ATARI)/gem.o --exclude $(PROF)/gem.o --exclude $(ATARI)/ehypview.o --exclude $(PROF)/ehypview.o \
	    -- $(XCC) $(XLDFLAGS) $(PROF_OBJ) -lgcc
$(PROF)/EHYPVIEW.PRG: $(PROF)/ehypview.elf common/tools/elf2tos.py
	PRGFLAGS=7 python3 common/tools/elf2tos.py $< $@

# the rows of the family's regression gate (decided 17 Nov 2026; AERA-Atari
# standards/TEST-MATRIX.md) the other rigs don't boot, one boot a row:
# tests/gate.py, the core six by default (decided 30 Nov 2026), ROWS="core st"
# and the like for the rows a change touches, ROWS=all for every one (needs
# hatari, Xvfb and xdotool, common/tests/xaaes's make base for rows 5 and 6)
gate-test: atari $(HATARI_DIR)/ASKHELP.PRG $(HATARI_DIR)/LAUNCH.PRG build/fb/ACOPEN.PRG
	python3 tests/gate.py $(HATARI_DIR) build/gate $(ROWS)

# pictures and text in colour in every screen mode: Falcon 4, 16, 256 and
# true colour, ST medium, TT medium, low and high, checked pixel by pixel
# (screenshots in build/colour)
# the showcase pictures (the guidelines 1.5): docs/screenshot.png, the
# README's, and docs/'s two, taken in Hatari on the reference configuration
# (Falcon-4:256, TOS 4.04, NVDI) with five of the family's guides
# (tests/tools/familyguides.sh HCP first; tests/run_gui.py's SHOWCASE_STEPS
# and SHOT_STEPS; needs hatari, Xvfb, xdotool)
shots: atari help $(HATARI_DIR)/LAUNCH.PRG
	AERA_WITH_NVDI=1 SHOT_GUIDES=$${SHOT_GUIDES:-build/family/five} python3 tests/run_gui.py $(HATARI_DIR) build/shots shots

colour-test: atari $(HATARI_DIR)/ASKHELP.PRG $(HATARI_DIR)/LAUNCH.PRG
	python3 tests/run_colour.py $(HATARI_DIR) build/colour

# the accessory's disk use, job by job, against its budget (the AERA
# guidelines, 6.5): Hatari's GEMDOS trace, on the family's Falcon:16
# (ACC_FILES_MACHINE=ST-2 for the smallest ST the accessory runs on, ACC_FILES_BIG=1 for a
# 60-guide library too)
acc-files-test: atari $(HATARI_DIR)/ASKHELP.PRG
	python3 tests/hatari/acc_files.py $(HATARI_DIR) build/accfiles $(or $(ACC_FILES_MACHINE),Falcon:16)

# run EHVCHECK.PRG in Hatari (the family's Falcon:16, then ST:mono;
# common/tools/machines.py) and compare with the host
# a page unpacked and parsed: the time on a machine (MACHINE, default
# ST:mono) and the checksums, the same on the host (tests/pagebench.c):
# a faster decoder or parser shows the same output
pagebench: $(ATARI)/pagebench.elf $(HOST)/pagebench
	mkdir -p build/pagebench/FIXT
	python3 common/tools/elf2tos.py $(ATARI)/pagebench.elf build/pagebench/PAGEBENC.PRG
	cp tests/fixtures/big.hyp build/pagebench/FIXT/BIG.HYP
	$(HOST)/pagebench tests/fixtures/big.hyp
	sh tests/run_bench.sh build/pagebench

# the FireBee edition's core under qemu-m68k -cpu cfv4e (the guidelines, 7.4):
# EHVCHECK as ColdFire code (mkfirebee.py's objects), TOS stood in for by
# tests/coldfire/tos_stub.c (drive C: is build/cfcheck), its report compared
# with the host's: the HYP reader, the pages, the index, the search
CF_CHECK_OBJ = $(patsubst $(ATARI)/%,build/cf/atari/%,$(filter-out $(ATARI)/crt0.o,$(RT_OBJ) $(XCORE_OBJ) \
               $(ATARI)/ehvcheck.o)) build/cf/rt/ll64.o
# -B: a guest base, so the stub's TOS low memory at 0 maps wherever the
# host keeps vm.mmap_min_addr above 0
QEMU_CF ?= $(or $(shell command -v qemu-m68k 2>/dev/null),$(shell command -v qemu-m68k-static 2>/dev/null)) -B 0x40000000 -cpu cfv4e
CF_GCC  = m68k-linux-gnu-gcc -mcpu=5475
build/cf/EHVCHECK.PRG: $(ATARI)/ehvcheck.elf common/tools/mkfirebee.py
	python3 common/tools/mkfirebee.py --elf $(ATARI)/ehvcheck.elf --outdir build/cf/ $@
build/cf/q/ehvcheck: build/cf/EHVCHECK.PRG tests/coldfire/tos_stub.c tests/coldfire/start.S common/tests/coldfire/rt.S
	mkdir -p build/cf/q
	m68k-linux-gnu-objcopy --redefine-sym _start=crt0_start build/cf/atari/crt0.o build/cf/q/crt0.o
	$(CF_GCC) -O2 -ffreestanding -fno-builtin -nostdinc -isystem $(shell $(XCC) -print-file-name=include) \
	    -Icommon/atari/include -Wall -Wextra -DROOT='"$(CURDIR)/build/cfcheck"' -c -o build/cf/q/tos_stub.o tests/coldfire/tos_stub.c
	$(CF_GCC) -c -o build/cf/q/start.o tests/coldfire/start.S
	$(CF_GCC) -DNO_START -c -o build/cf/q/rt.o common/tests/coldfire/rt.S
	$(CF_GCC) -nostdlib -static -no-pie -Wl,-z,noexecstack -Wl,--gc-sections -Wl,-e,_start -Wl,-Ttext-segment=0x100000 -o $@ build/cf/q/start.o \
	    build/cf/q/crt0.o $(CF_CHECK_OBJ) build/cf/q/tos_stub.o build/cf/q/rt.o
cf-test: build/cf/q/ehvcheck $(HOST)/ehvcheck
	$(call make_fixt,build/cfcheck)
	$(HOST)/ehvcheck build/cfcheck/FIXT > build/cf/q/host.txt
	$(call make_fixt,build/cfcheck)
	timeout 300 $(QEMU_CF) build/cf/q/ehvcheck | tr -d '\r' | sed -n '/^EHVCHECK /,/^END /p' > build/cf/q/cf.txt
	@test -s build/cf/q/cf.txt || { echo "FAIL: no report from the ColdFire build"; exit 1; }
	@diff -u build/cf/q/host.txt build/cf/q/cf.txt && echo "ok    the core as ColdFire code (qemu-m68k -cpu cfv4e) gives the host's report, $$(wc -l < build/cf/q/cf.txt) lines"

hatari-test: atari $(HOST)/ehvcheck
	$(call make_fixt,build/hostcheck)
	sh tests/run_hatari.sh $(HOST)/ehvcheck build/hostcheck/FIXT $(HATARI_DIR)
	MACHINE=ST:mono sh tests/run_hatari.sh $(HOST)/ehvcheck build/hostcheck/FIXT $(HATARI_DIR)

# a release: two zips in dist/ and nothing else (the guidelines, 7.4; decided
# 22 Nov 2026: "Remove all files from root and just have two ZIP files, one
# for each platform"): ehypview-x.y.zip for the ST, TT and Falcon and
# ehypview-x.y-firebee.zip, the same names with the programs as ColdFire
# code (the icons in icons/), for the release workflow;
# every name in lowercase (the guidelines, 6.6: MiNT's ext2 tells the
# cases apart)
DIST    := binary/EHYPVIEW.PRG binary/EHYPVIEW.ACC binary/EHYPVIEW.HYP binary/EHYPVIEW.REF
FIREBEE := binary/firebee/EHYPVIEW.PRG binary/firebee/EHYPVIEW.ACC binary/EHYPVIEW.HYP binary/EHYPVIEW.REF
ICONS   := icons/EHYPVIEW.RSC icons/EHYPVNV.RSC icons/EHYPVIEW.ICN icons/EHYPVWMK.ICN
lower    = $$(basename $(1) | tr A-Z a-z)
dist: atari help
	@$(HYPCHECK)
	rm -rf dist
	mkdir -p dist/zip/icons dist/fbzip/icons
	for f in $(DIST); do cp $$f dist/zip/$(call lower,$$f); done
	for f in $(FIREBEE); do cp $$f dist/fbzip/$(call lower,$$f); done
	for f in $(ICONS); do cp $$f dist/zip/icons/$(call lower,$$f); cp $$f dist/fbzip/icons/$(call lower,$$f); done
	cd dist/zip && zip -q -9 -r ../ehypview-$(VERSION_STR).zip .
	cd dist/fbzip && zip -q -9 -r ../ehypview-$(VERSION_STR)-firebee.zip .
	rm -rf dist/zip dist/fbzip

clean:
	rm -rf build binary dist

.PHONY: icons all help test asan m68k-test atari dist hatari-test gui-test quiet-test speed-test gate-test colour-test acc-files-test small-acc-test overlap-test accnvdi-test clean FORCE

# each file names the other (the guidelines, 7.4): the 68000 build on the
# FireBee stand-in, the FireBee build on a Falcon, in Hatari's AES trace
firebee-test: atari build/fb/ACOPEN.PRG
	python3 tests/hatari/firebee_test.py $(HATARI_DIR) build/fb build/firebee

# programs in front beside the accessory (tests/heldrun.c, heldfill.c):
# HELDFAST.PRG with the fast-load bit, HELDSLOW.PRG without (its memory
# cleared by TOS), each filling all it is given
$(ATARI)/heldfast.o: tests/heldfill.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 '-DNEXT="C:\\HELDSLOW.PRG"' -c -o $@ $<
$(ATARI)/heldslow.o: tests/heldfill.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 '-DNEXT="C:\\HELDRUN.PRG"' -c -o $@ $<
$(ATARI)/held%.elf: $(RT_OBJ) $(ATARI)/held%.o common/atari/link.ld
	$(XCC) $(XLDFLAGS) -o $@ $(RT_OBJ) $(ATARI)/held$*.o -lgcc
$(HATARI_DIR)/HELDFAST.PRG: $(ATARI)/heldfast.elf common/tools/elf2tos.py
	mkdir -p $(HATARI_DIR)
	PRGFLAGS=1 python3 common/tools/elf2tos.py $< $@
$(HATARI_DIR)/HELDSLOW.PRG: $(ATARI)/heldslow.elf common/tools/elf2tos.py
	mkdir -p $(HATARI_DIR)
	PRGFLAGS=0 python3 common/tools/elf2tos.py $< $@
$(ATARI)/heldrun.o: tests/heldrun.c $(XHDRS) | $(ATARI)
	$(XCC) $(XFLAGS) -std=gnu99 -c -o $@ $<
$(HATARI_DIR)/HELDRUN.PRG: $(ATARI)/heldrun.elf common/tools/elf2tos.py
	mkdir -p $(HATARI_DIR)
	python3 common/tools/elf2tos.py $< $@

# no family accessory on a machine with under 2 MB of ST RAM (the
# guidelines, 2.1): on ST-1 its Desk entry's alert and nothing taken, on
# ST-2 its usual start, and its library and a viewer after two programs
# in front used all their memory (tests/hatari/small_acc.py; 2.2)
small-acc-test: atari build/fb/ACOPEN.PRG $(HATARI_DIR)/ASKHELP.PRG $(HATARI_DIR)/HELDRUN.PRG \
		$(HATARI_DIR)/HELDFAST.PRG $(HATARI_DIR)/HELDSLOW.PRG
	python3 tests/hatari/small_acc.py $(HATARI_DIR) build/fb/ACOPEN.PRG build/smallacc

# another program's window over a viewer under FreeMiNT and XaAES (the
# hub's audit, 13 Dec 2026): nothing of EHypView's drawn on it, the page
# drawn again where it was (tests/hatari/overlap_test.py; needs make base
# in common/tests/xaaes); the reference NVDI when it is here
overlap-test: atari
	python3 tests/hatari/overlap_test.py build/overlap falcon $(if $(wildcard $(HOME)/.aera/nvdi/x/auto/nvdi.prg),--nvdi)
