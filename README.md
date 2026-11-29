# news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/scht6m/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/scht6m/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

One 1024x1024 front page for Sunday 29 November 2026: Spain's snap general election, Iran's claim of a tanker hit by a sea mine near Hormuz and four Swiss referendums lead, with seven shorter stories (Yemen/Saudi, Israel, Ecuador, Ukraine/Russia, DR Congo, Qatar F1, Myanmar), a pinned world map, the day in numbers, a UTC timeline, a status label on every story and a date check of stories left out because they belong to other days. The picture is drawn by `tools/make_image.py` from `news.json`; `main.ts` copies it to the output folder.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

To redraw the picture (build time only, needs Python with Pillow and the Georgia and Arial fonts; set `FONT_DIR` if they are not in the Windows fonts folder):

```sh
python tools/make_image.py
```

## Sources

Compiled 29 Nov 2026, about 01:30 UTC, before any results: votes are shown as scheduled, claims as claims.

- Al Jazeera: Spain election (28 Nov), Iran war live coverage and Hormuz tanker, Houthi and coalition claims, Israel coalition talks, Ukraine/Russia strikes, Myanmar air strikes
- Reuters: Spain snap election called (9 Nov)
- swissinfo, Le Temps: the four Swiss federal votes
- Primicias: Ecuador local elections
- DR Congo government figures (about 11 Nov) as reported: Ebola outbreak
- formula1.com: Qatar Grand Prix schedule

---

<sub>Entered on [make.fun](https://make.fun/?ref=dbg46djz&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
