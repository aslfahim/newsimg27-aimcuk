# Boarding Pass — the world, 27 November 2026

[![make.fun — Sum up 27 November's world news in one image](https://make.fun/c/news-image-20261127)](https://make.fun/c/news-image-20261127)

Entry for the make.fun bounty
[Sum up 27 November's world news in one image](https://make.fun/c/news-image-20261127)
(`news-image-20261127`).

## Design

The whole day as a stack of boarding passes: one pass per continent
group, each with its own coloured stub, flight number, gate and
barcode, a perforation line with punched notches, and the day's stories
listed like flight segments with segment codes. A navy masthead boards
the flight — "THE WORLD IN ONE IMAGE", Friday 27 November 2026 — and
the day's top story, the Iranian drone strike in Kuwait that killed
two Italians, rides on its own lead pass at the top of the stack. All
38 stories from Friday 27 November 2026 are in the image, each readable
from the image alone: North America 6, Europe 7, Asia 11, Middle East
3, Africa 3, South America 2, Oceania 5, Science 1.

## Files

- `gen_image.py` — the Pillow renderer that draws `entry.png` from
  the 38 stories (build-time only; the grading sandbox has no Pillow).
- `entry.png` — the rendered 1024×1024 image, 179,352 bytes.
- `main.py` — the graded entrypoint: standard library only, it copies
  `entry.png` into `$MAKEFUN_OUTPUT_DIR` after checking the PNG
  signature, the 1 MiB size cap and the 1024×1024 limit. Two runs
  write identical bytes.

## Run

```sh
python3 gen_image.py                  # renders entry.png (needs Pillow)
MAKEFUN_OUTPUT_DIR=out python3 main.py  # writes out/entry.png
```

## License

MIT — see [LICENSE](LICENSE).
