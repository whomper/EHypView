#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 AERA | Erez Yaary
# The family's guides for the test corpus and the showcase pictures (the
# AERA guidelines 1.5, 1.7; docs/CORPUS.md): each app's docs/GUIDE.md and
# docs/front.json from its public repository (GPL), made into a .HYP with
# EHypView's own tools/mkhelp.py, common's helpfront.py and hcp. Nothing of
# the apps' own code runs. Into build/family (never committed); five of them
# in build/family/five, for make shots (SHOT_GUIDES=).
#
#   tests/tools/familyguides.sh /path/to/hcp
set -e
HCP=${1:?usage: familyguides.sh /path/to/hcp}
EHV=$(cd "$(dirname "$0")/../.." && pwd)
OUT=$EHV/build/family
mkdir -p "$OUT/src" "$OUT/five"
for r in ecal econtact email eftp claudest eupdate; do
  d=$OUT/src/$r
  [ -d "$d/.git" ] || git clone -q --depth 1 "https://github.com/whomper/$r" "$d"
  U=$(echo $r | tr a-z A-Z)
  N=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['name'])" "$d/docs/front.json")
  VF=$(find "$d" -maxdepth 3 -name VERSION | head -1)
  [ -n "$VF" ] || { echo 1.0 > "$OUT/v.txt"; VF=$OUT/v.txt; }
  case $r in
    ecal) SUB="Personal/Calendar";; econtact) SUB="Personal";; email) SUB="Communication";;
    *) SUB="Internet";;
  esac
  python3 "$EHV/tools/mkhelp.py" "$d/docs/GUIDE.md" "$VF" "$OUT/$U.STG"
  sed -i "s/EHYPVIEW\.HYP/$U.HYP/; s/EHypView - hypertexts for the Atari/$N/; s/\"EHypView /\"$N /g; s/\"EHypView: /\"$N: /g; s#@subject \"Utilities\"#@subject \"$SUB\"#" "$OUT/$U.STG"
  (cd "$d" && python3 "$EHV/common/tools/helpfront.py" page docs/front.json "$OUT/$U.STG" "$OUT/$U.STG")
  "$HCP" -q -o "$OUT/$U.HYP" "$OUT/$U.STG" >/dev/null
  case $r in eupdate) ;; *) cp "$OUT/$U.HYP" "$OUT/$U.REF" "$OUT/five/";; esac
  echo "$U.HYP: $(stat -c %s "$OUT/$U.HYP") bytes, $N, $SUB"
done
