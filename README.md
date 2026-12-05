# THE WORLD TODAY — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/JackEasons/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/JackEasons/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A one-page newspaper front page summing up the news of **Saturday 5
December 2026** — 33 verified stories, three illustrated features, ten
small illustrated stories, twenty briefs, a big-number strip and a world
map with numbered dots.

## Lead

Twenty-three migrants die as a boat sinks off Tunisia: four children
among the dead, 14–15 rescued, searches continuing for the missing.

## What's inside

- `draw05.py` — draws the whole page with PIL and writes `entry.png`
  (1024×1024, under 1 MiB). Run it with `python3 draw05.py`.
- `entry.png` — the pre-rendered front page. This is the entry.
- `main.py` — the entrypoint. In the judge environment it only copies
  `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`; it never renders,
  never writes to the repo directory and never touches the network. It
  refuses if the picture is missing, is not a PNG, is over 1 MiB, or is
  larger than 1024×1024.
- `STORIES.md` — all 33 stories with outlets, plus a DATE CHECK section
  listing what was excluded and why.
- `LICENSE` — MIT, from the competition kit.

## How to run

```bash
python3 draw05.py          # renders entry.png
python3 main.py            # copies entry.png to $MAKEFUN_OUTPUT_DIR
```

## Sources

Every story was checked against a real source dated 5 December 2026 —
either the event happened on 5 December, or it was first reported on
5 December in some time zone. Items scheduled for later in the day are
marked with `*` on the page and in `STORIES.md`; their outcomes were
not yet known at press time. Carried items are marked with `†` and
explained in the DATE CHECK section in `STORIES.md`. See that section
for the full reasoning and the stories that were left out.

## Referral

Made for the make.fun daily news image competition. Referral code:
**gbg9q3ye**.

---

<sub>Entered on [make.fun](https://make.fun/?ref=gbg9q3ye&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
