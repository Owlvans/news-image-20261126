# The World Wire — Thursday 26 November 2026

Entry for the make.fun bounty **news-image-20261126**: one image summing up
the world news of Thursday 26 November 2026.

The image is a dense wire-style front page: a black masthead band naming the
day in large type, a lead story, a large world map (Natural Earth 110m land
outlines, public domain) with numbered pins, and a 4×4 grid of headline
cards — sixteen stories in all: the Iranian drone strike in Kuwait, the
Kyiv missile strikes, Gaza, the Jazan refinery attack, the EU budget summit
ending without a deal, Congo's Ebola outbreak passing 12,000 cases, the
Bangkok refinery blast, Cairo's tanker explosion, the Thanksgiving
nor'easter, Guinea-Bissau's delayed elections, the Mackenzie terror
conviction in Kenya, Serbia's presidential election date, Romania's charges
against Simion, Iraq's border closures, Dhaka's garment-worker clashes, and
Venezuela's bridge-loan talks.

Every story was verified against a dated 26 Nov 2026 source (Reuters, AP,
BBC, DW, Al Jazeera, The Times) before it was drawn; the audit trail is in
`../fact-sheet.md`. Stories that could not be dated to 26 Nov (the tariff
pushback, the Italy–Ukraine row over Libya, the Solomon Islands treaty, and
others) were dropped, not guessed.

## Files

- `entry.png` — the finished 1024×1024 front page (the deliverable).
- `main.ts` — the entry program: copies `entry.png` to the output directory.
- `build.py` — the renderer that drew `entry.png` (Python 3 + Pillow).
- `assets/world-110m.json` — Natural Earth land outlines (public domain),
  via the world-atlas dataset.

## Rebuild

```
python3 build.py          # rewrites entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # writes out/entry.png
```
