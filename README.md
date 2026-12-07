# News Image — 6 December 2026

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/bimaadijaya007/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/bimaadijaya007/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

One image that sums up the world's news of **Sunday 6 December 2026**: a dense
25-panel collage plus a markets ticker. Three hero panels lead the day — the
killing of Hamas military chief Nafez Sabih in Gaza, a Houthi drone striking
Riyadh's Faisaliah Tower, and the US saying its own aircraft brought down
Friday's F-16 near the Strait of Hormuz — followed by Gambia's election result,
Eisenkot's coalition announcement, Schumer's retirement, and twenty more
verified stories from every region and beat.

Every story in the image was verified against at least two independent sources;
see [BRIEF.md](BRIEF.md) for the full list, sources, market data, and the
stories deliberately left out (wrong day or single-sourced).

## Files

- `main.py` — the entry program (Python 3.13, standard library only). It draws
  the whole image from scratch: a hand-written 5×7 bitmap font, a small raster
  canvas, and a pure-stdlib PNG encoder. No network, no randomness, no clock —
  two runs write byte-identical files.
- `entry.png` — the rendered image (1024×1024, ≤ 1 MiB).
- `BRIEF.md` — the 25 verified stories, their sources, the ticker data, and
  the stories deliberately excluded.
- `LICENSE` — MIT.

## Build

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png
```

Render it twice and compare sha256 hashes: they must match.
