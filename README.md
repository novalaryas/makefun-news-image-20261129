# 36 stories, 9 regions: 140 drones, Spain votes, Hormuz mines (early edition)

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/novalaryas/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/novalaryas/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A program-drawn broadsheet summing up Sunday 29 November 2026 world news in
one 1024x1024 image: 36 sourced stories across 9 regions, a day-in-numbers
strip, a UTC timeline, three illustrated lead stories, ten more illustrated
stories, numbered one-line briefs, a dotted world map with pins 1-13, a
DATE CHECK footer, and a HOW SURE legend. Early edition, wires read to
13:30 UTC.

Entry for the make.fun bounty
[news-image-20261129](https://make.fun/bounty/news-image-20261129):
"Sum up 29 November's world news in one image".

## Run

```
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` (Python 3, standard library only) copies the prebuilt `image.png`
byte-for-byte to `$MAKEFUN_OUTPUT_DIR/entry.png`. The image itself is
rendered deterministically by `build_image.py` with Pillow-drawn text and
flat shapes only.
