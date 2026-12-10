# The test corpus

What EHypView's rigs and speed pairs open (the AERA guidelines 1.7): real hypertexts as users have
them, besides the small made-up ones the unit tests keep. Nothing here is the owner's: each case is
EHypView's own, built from a freely redistributable source, or made to match a real one.

| Case | What it exercises | Source |
|---|---|---|
| `EHYPVIEW.HYP` | a real guide, typical: the family's front page with its two pictures (the banner and the window), 16 pages of styled text, links between them, `@xref`s, the index | this repository: `make help` from `docs/GUIDE.md` and `docs/front.json` (GPL) |
| `ECAL.HYP`, `ECONTACT.HYP`, `EMAIL.HYP`, `EFTP.HYP`, `CLAUDEST.HYP`, `EUPDATE.HYP` | a library of real guides: each with its front page and pictures, under the subjects users see (Personal, Communication, Internet) | the family's public repositories (GPL): each `docs/GUIDE.md` and `docs/front.json`, fetched and built into `build/family` by `tests/tools/familyguides.sh` with EHypView's own `tools/mkhelp.py` and hcp; never committed |
| `tests/fixtures/front` | the family's front page as a test guide (both pictures) | made here, `tests/regen.sh` |
| `big.hyp` | heavy: a page of 900 lines, the line and page scroll, the full-text search | made here, `tests/tools/mkfixtures.py` |
| `images.hyp`, `colour.hyp` | heavy: a 640 x 400 16-colour picture; coloured text and pictures in every mode | made here |
| `many/many.hyp` | a library of 60 hypertexts (the speed rig copies it 60 times): the index, the scan, the search over many files | made here |
| `basic.hyp`, `other.hyp`, the `_raw` and `_enc` ones | the format's corners, for the unit and golden tests | made here |

The speed rig (`tests/hatari/speed.py`) times its rows on `big.hyp` and `images.hyp` (heavy),
`colour.hyp`, `tests/fixtures/front` (the family's front page) and a library of `many.hyp`; its report
names the case in each row. From the candidate after 2.16, the typical rows open `EHYPVIEW.HYP`'s
front page and pages as well, and the library holds the family's guides beside the 60. The showcase
pictures (`make shots`, the guidelines 1.5) show `EHYPVIEW.HYP` with five of the family's guides in
the library (`SHOT_GUIDES=build/family/five`).
