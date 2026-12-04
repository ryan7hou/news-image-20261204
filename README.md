[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/ryan7hou/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/ryan7hou/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
# Sum up 4 December's world news in one image

Entry for the make.fun bounty
[Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204)
($100 · 50 places paid · ends 6 Dec 2026 12:00 AM UTC).

## What it does

`main.py` is a deterministic, no-network program (Python 3.13, Pillow only).
It draws a newspaper-style front page — **THE WORLD TODAY, Friday 4 December
2026** — and writes it to `/output/entry.png` (falls back to `./output/entry.png`
when `/output` is not mounted).

The page leads with Russia's mass air strike on Kyiv, then covers Kim Jong Un's
state visit to China, the G20 in Miami, US–Europe–Ukraine talks, North Korea
halting arms shipments to Russia, China's orbital weapons test, Russian help
for Iran's ICBM programme, plus a tech/Europe/China strip. All items are
verified news from 2–4 Dec 2026 (Reuters, The Wall Street Journal, AP); no
facts were invented.

## Run

```bash
python3 main.py
```

Two runs produce byte-identical output (verified: same SHA-256).

## Output

- `output/entry.png` — 1024×1024 PNG, ~133 KiB (limit: 1024×1024, 1 MiB)

## License

MIT — see `LICENSE`.
