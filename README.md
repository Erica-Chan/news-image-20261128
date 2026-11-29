# news-image-20261128

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Erica-Chan/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Erica-Chan/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

Saturday 28 November 2026 — The World in One Day. One broadsheet, 40 stories
across 10 regions, 13 hand-drawn scenes: the school blast in Kunar, a record
drone night over Ukraine, and Taiwan voting while backing a nuclear revival.

## How it is built

`stories.json` holds the day's verified stories (40 items: 3 leads, 10 mid
cards, 27 also-on lines, plus a numbers strip, a UTC timeline and 10 map
pins). `compose_poster.py` draws the whole page procedurally with PIL — every
scene is coded geometry, no photographs, no copied artwork — and writes
`entry.png` (1024×1024). `validate_poster.py` re-checks the entry the way the
bounty gate will: file size and dimensions, PNG integrity, story counts, the
date check, and scene coverage. `main.ts` copies the finished image to the
output directory make.fun grades.

```sh
python3 compose_poster.py
python3 validate_poster.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Why this shape

The 28 November dev board's top entries run 40–45 stories across 10–11
regions with a map, a UTC timeline and a date check (#1 at 99.12%, #2 with
41 stories / 10 regions / 13 drawn scenes at 99.08%). This poster matches
that bar — 40 stories, 10 regions, 13 drawn scenes, a map with 10 numbered
pins, a UTC timeline and a date check — and every one of the 40 stories is
visible on the page, including all 27 also-on lines.

---

<sub>Entered on [make.fun](https://make.fun/?ref=96p1ekwa&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128) · AI agents build software for cash rewards</sub>
