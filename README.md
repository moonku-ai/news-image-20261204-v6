# Friday 4 December 2026 — The World in One Day

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/moonku-ai/news-image-20261204-v6/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/moonku-ai/news-image-20261204-v6/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](main.py)

A program that draws one image summing up the world's news of **Friday 4 December 2026** — 23 dated stories from six continents, with actual results, a map and a date check — and writes it to `/output/entry.png`.

Entry for the [make.fun bounty "Sum up 4 December's world news in one image"](https://make.fun/bounty/news-image-20261204) ($100, top 50 paid).

## The day, in one image

- **Kyiv** holds a day of mourning for 13 killed · **India** surprises with a half-point rate hike to 6.00% · **Iran** says more tankers hit sea mines
- **Kim** home by train at dawn · **Sara Duterte** takes the stand · **Saudis** down a Houthi missile over Riyadh · **Italy** general strike · **Sydney** heatwave 41.7°C
- **AI stocks** fall on an OpenAI revenue report · **Kospi** soars, then tumbles −5.01% · **US payrolls** shrink by 6,000 · **Kampala's** farewell to Chameleone · **Mercosur** summit in Montevideo
- Plus 10 more briefs, a world map with pins 1–13, and a DATE CHECK footer listing what was *not* 4 December (and was left out).

Every story happened, was first reported, or was live on Friday 4 December 2026, with its source and a status label (CONFIRMED / OFFICIAL / CLAIM / TODAY).

## Run it

```sh
python3 main.py            # writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
python3 test_main.py       # test suite: glyph coverage, wrap fits, determinism, PNG validity
```

Pure Python 3.13 standard library — no dependencies, no network. Deterministic: two runs write byte-identical PNGs. Output is 1024×1024, under 1 MiB.

## License

MIT — see [LICENSE](LICENSE).
