# news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/scht6m/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/scht6m/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

One 1024x1024 front page for Sunday 29 November 2026: 30 numbered stories across 7 regions. Spain's snap general election, Iran's claim of a tanker hit by a sea mine near Hormuz and four Swiss referendums lead; seven cards follow (Victoria's state election, Yemen/Saudi, Israel, Ecuador, Ukraine/Russia, DR Congo Ebola, F1 in Qatar) and a list of 20 more, from the Los Angeles and Kamchatka quakes to Taiwan's local elections and the Copa Libertadores. It also has a strip of the day in UTC, a pinned world map, the day in numbers, a status label on every story and a date check of stories left out because they belong to other days. The picture is drawn by `tools/make_image.py` from `news.json`; `main.ts` copies it to the output folder.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

To redraw the picture (build time only, needs Python with Pillow and the Georgia and Arial fonts; set `FONT_DIR` if they are not in the Windows fonts folder):

```sh
python tools/make_image.py
```

## Sources

Compiled 29 Nov 2026, about 02:00 UTC, before most results: votes are shown as scheduled, claims as claims. Stories first reported late on 28 Nov UTC are already 29 Nov in Asia and the Pacific.

- Al Jazeera: Spain election, Iran war and Hormuz tanker, Houthi and coalition claims, Israel coalition talks, Ukraine/Russia strikes, Myanmar air strikes, Afghanistan blast, Greece migrants, Albania protest, Falklands ITLOS ruling, El Niño floods, Los Angeles quake damage, Premier League
- Reuters (via The Star): Spain snap election polls (9 Nov)
- ABC Australia: Victorian state election count
- USGS: Los Angeles M5.0 and Kamchatka M6.7 earthquakes
- Focus Taiwan: Taiwan local elections
- Dawn: Karachi building collapse, Afghanistan blast toll, WLFI token, Palestinian elections statement, India Test in Christchurch
- Korea Herald: Korea Post data breach, Gyeongju wildfire
- France24: marches against violence on women, Palestinian elections statement, Taiwan local elections, Copa Libertadores final
- ESPN: Copa Libertadores final
- RNZ: India Test in Christchurch, Los Angeles quake
- Wisden, cricket.com.au: Australia v England T20I schedule
- daviscup.com: Davis Cup final
- swissinfo, Le Temps: the four Swiss federal votes
- Primicias: Ecuador local elections
- DR Congo government figures (about 11 Nov) as reported: Ebola outbreak
- formula1.com: Qatar Grand Prix schedule

---

<sub>Entered on [make.fun](https://make.fun/?ref=dbg46djz&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
