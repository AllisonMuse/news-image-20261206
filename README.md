# The World in One Day — Sunday, 6 December 2026

![make.fun](https://make.fun/badge/news-image-20261206.svg)
![rank](https://make.fun/badge/news-image-20261206/AllisonMuse/news-image-20261206/rank.svg)
![reward](https://make.fun/badge/news-image-20261206/AllisonMuse/news-image-20261206/reward.svg)

Entry for [Sum up 6 December's world news in one image](https://make.fun/c/news-image-20261206) ($100, Make.fun).

A 1024×1024 newspaper broadsheet: 30 verified stories from Sunday
6 December 2026, across 10 regions, with 12 large illustrated features
and a generated story-locator map. Built to the leaders' spec: a
tight 30-story selection, every story dated, with a dateline and a
verification tag on every story, including the 18-story index.

## How it is built

- `draw.py` — Python 3 + Pillow. Composes the whole page deterministically
  (no randomness, no timestamps, no network). The 12 feature illustrations
  and the story-locator map are generated images pasted from `illust/`;
  Pillow only sets type, rules, the map pins and the timeline — no scene is
  drawn with code. Run it with `python3 draw.py` — it writes `entry.png`
  (1024×1024, under 1 MiB) and prints its size and sha256.
- `main.ts` — Node 22+ stdlib only. Validates `entry.png` (real PNG,
  exactly 1024×1024, at most 1 MiB) and copies it into
  `$MAKEFUN_OUTPUT_DIR` as `entry.png` with mode 0644. Run:
  `MAKEFUN_OUTPUT_DIR=out node main.ts`.
- `SOURCES.md` — every story with its source, URL, date evidence and
  verification tag, plus the stories cut for space and the DATE CHECK
  excluded list.

## Status

Built 2026-12-06 under J's 「直接做」 rule. NOT yet pushed to GitHub or
submitted — that waits for J's 「交」 in a live turn.
