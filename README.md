# K-PoP learn · Concert Hub

One mobile-first page that collects this season's K-pop shows — official ticket links,
date/venue/price facts, and a "Learn Korean with [artist]'s lyrics" button under every card.

Live: https://hyungkyuchoi89-max.github.io/kpop-learn/

- `data/concerts.json` — the only file to edit when the line-up changes
- `img/<id>.webp` (720×960) and `img/<id>-sm.webp` (360×480) — card posters, 3:4
- `build.py` — renders `index.html` (inline CSS/JS, no external requests)

## Weekly update

1. Edit `data/concerts.json` (add/remove a concert, set `"updated"`).
2. Drop a 3:4 poster at `img/<id>.webp` + `img/<id>-sm.webp`.
3. `python3 build.py`
4. `git add -A && git commit -m "concerts: <date>" && git push`

Past shows do not need deleting: the page marks anything whose `end` date has passed as
`CONCERT ENDED` and moves it into the collapsed "Past shows" tray on its own.

## Deep links

`#day6`, `#kyuhyun`, `#jeonghan-joshua`/`#seventeen`/`#jxj`, `#ive`, `#txt`, `#straykids`/`#skz`, `#ateez`,
`#plave`, `#nctwish`, `#taeyeon`, `#iu`, `#bts`, `#aespa`, `#gda`, `#kbs` —
each scrolls to that card and highlights it. Aliases live in `data/concerts.json`.
