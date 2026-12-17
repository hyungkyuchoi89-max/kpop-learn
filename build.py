#!/usr/bin/env python3
"""Build the K-PoP learn concert hub (static index.html) from data/concerts.json.

Usage:  python3 build.py
Output: index.html, robots.txt, sitemap.xml (GitHub Pages root)

To refresh the hub: edit data/concerts.json, add the poster to img/ (and img/<id>-sm.webp),
run this script, commit and push. Dates expire automatically in the browser.
"""
import json
import os
import datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "concerts.json")

SITE_URL = "https://hyungkyuchoi89-max.github.io/kpop-learn/"
CHANNEL = "https://www.youtube.com/@kvoca_global_official?sub_confirmation=1"
CHANNEL_PLAIN = "https://www.youtube.com/@kvoca_global_official"
IG_GLOBAL = "https://www.instagram.com/kvoca_global_official/"
IG_VN = "https://www.instagram.com/kvoca_viet/"
TIKTOK = "https://www.tiktok.com/@jjhchysg4b4"

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
MONTHS_LONG = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]


def d(iso):
    return dt.date.fromisoformat(iso)


def short_range(c):
    a, b = d(c["start"]), d(c["end"])
    if a == b:
        return f"{MONTHS[a.month - 1]} {a.day}"
    if a.month == b.month:
        return f"{MONTHS[a.month - 1]} {a.day}–{b.day}"
    if a.year == b.year and a.month != b.month:
        return f"{MONTHS[a.month - 1]} {a.day} – {MONTHS[b.month - 1]} {b.day}"
    return f"{MONTHS[a.month - 1]} {a.day}, {a.year} – {MONTHS[b.month - 1]} {b.day}, {b.year}"


def long_range(c):
    a, b = d(c["start"]), d(c["end"])
    if a == b:
        return f"{MONTHS_LONG[a.month - 1]} {a.day}, {a.year}"
    if a.year == b.year and a.month == b.month:
        return f"{MONTHS_LONG[a.month - 1]} {a.day}–{b.day}, {a.year}"
    if a.year == b.year:
        return f"{MONTHS_LONG[a.month - 1]} {a.day} – {MONTHS_LONG[b.month - 1]} {b.day}, {a.year}"
    return (f"{MONTHS_LONG[a.month - 1]} {a.day}, {a.year} – "
            f"{MONTHS_LONG[b.month - 1]} {b.day}, {b.year}")


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def artist_lesson_label(c):
    name = c["artist"]
    if c.get("festival"):
        return "Learn Korean with K-Pop lyrics"
    if name.endswith("S"):
        return f"Learn Korean with {name}' lyrics"
    return f"Learn Korean with {name}'s lyrics"


def card(c, featured_order=None):
    pid = c["poster"]
    search = " ".join([c["artist"], c["title"], c["city"], c["country"], c["venue"]]).lower()
    aliases = ",".join(c.get("aliases", []))
    flag = ""
    if c.get("featured"):
        flag = '<span class="pill flag">★ HOT</span>'
    if c.get("free"):
        flag = '<span class="pill flag free">FREE</span>'
    price = f'<p class="price">{esc(c["price"])}</p>' if c.get("price") else ""
    note = f'<p class="note">{esc(c["note"])}</p>' if c.get("note") else ""
    domestic = ""
    if c.get("ticketDomesticUrl"):
        domestic = (f'<a class="btn ghost kr" href="{c["ticketDomesticUrl"]}" target="_blank" rel="noopener"'
                    f' data-ticket-kr>🇰🇷 {esc(c.get("ticketVendorDomestic", "Domestic ticketing"))}</a>')
    primary_label = "🎫 Official tickets — Global" if c.get("ticketDomesticUrl") else "🎫 Official tickets"
    return f'''
      <article class="card" id="{c["id"]}" data-id="{c["id"]}"
        data-start="{c["start"]}" data-end="{c["end"]}"
        data-aliases="{esc(aliases)}"
        data-search="{esc(search)}"
        data-sale-opens="{c.get("saleOpens", "")}"
        data-sale-closes="{c.get("saleCloses", "")}">
        <a class="shot" href="#{c["id"]}" aria-label="{esc(c["artist"])} — {esc(c["title"])}">
          <img src="img/{pid}-sm.webp" srcset="img/{pid}-sm.webp 360w, img/{pid}.webp 720w"
               sizes="(min-width:1000px) 31vw, (min-width:620px) 46vw, 92vw"
               alt="{esc(c["artist"])} — {esc(c["title"])} official poster"
               width="360" height="480" loading="lazy" decoding="async">
          <span class="pill status">{short_range(c)}</span>
          {flag}
        </a>
        <div class="body">
          <p class="artist">{esc(c["artist"])}</p>
          <h3 class="title">{esc(c["title"])}</h3>
          <p class="meta">🗓 <span>{esc(long_range(c))}</span></p>
          <p class="meta">⏰ <span>{esc(c["times"])}</span></p>
          <p class="meta loc">📍 <span>[{esc(c["city"])}, {esc(c["country"])}] · {esc(c["venue"])}</span></p>
          {price}
          <p class="sale">🎫 {esc(c["saleNote"])} · {esc(c.get("ticketVendor", "official"))}</p>
          <div class="actions">
            <a class="btn primary" href="{c["ticketUrl"]}" target="_blank" rel="noopener"
               data-ticket>{primary_label}</a>
            {domestic}
            <a class="btn ghost lesson" href="{CHANNEL}" target="_blank" rel="noopener"
               data-lesson>🎵 {esc(artist_lesson_label(c))}</a>
          </div>
          {note}
        </div>
      </article>'''


def main():
    with open(DATA, encoding="utf-8") as f:
        cfg = json.load(f)
    concerts = cfg["concerts"]
    updated = d(cfg["updated"])

    feat = [c for c in concerts if c.get("featured")]
    rest = [c for c in concerts if not c.get("featured")]
    rest.sort(key=lambda c: (d(c["start"]), c["artist"]))
    ordered = feat + rest

    cards = "".join(card(c) for c in ordered)

    cities = {c["city"] for c in concerts if "→" not in c["city"]}
    n = len(concerts)

    ld = []
    for c in concerts:
        ld.append({
            "@context": "https://schema.org",
            "@type": "MusicEvent",
            "name": f'{c["artist"]} — {c["title"]}',
            "startDate": c["start"],
            "endDate": c["end"],
            "eventStatus": "https://schema.org/EventScheduled",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "location": {
                "@type": "Place",
                "name": c["venue"],
                "address": {"@type": "PostalAddress", "addressLocality": c["city"],
                            "addressCountry": c["country"]},
            },
            "performer": {"@type": "MusicGroup", "name": c["artist"]},
            "offers": {"@type": "Offer", "url": c["ticketUrl"], "availability":
                       "https://schema.org/InStock"},
            "url": f'{SITE_URL}#{c["id"]}',
        })
    ldjson = json.dumps(ld, ensure_ascii=False, indent=1)

    html = TEMPLATE
    html = html.replace("{{LD}}", ldjson)
    html = html.replace("{{CARDS}}", cards)
    html = html.replace("{{COUNT}}", str(n))
    html = html.replace("{{CITYCOUNT}}", str(len(cities)))
    html = html.replace("{{UPDATED}}", f"{MONTHS_LONG[updated.month - 1]} {updated.day}, {updated.year}")
    html = html.replace("{{CHANNEL}}", CHANNEL)
    html = html.replace("{{CHANNEL_PLAIN}}", CHANNEL_PLAIN)
    html = html.replace("{{IG_GLOBAL}}", IG_GLOBAL)
    html = html.replace("{{IG_VN}}", IG_VN)
    html = html.replace("{{TIKTOK}}", TIKTOK)
    html = html.replace("{{SITE_URL}}", SITE_URL)

    with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    with open(os.path.join(HERE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n")
    with open(os.path.join(HERE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                f'  <url><loc>{SITE_URL}</loc><lastmod>{updated.isoformat()}</lastmod>'
                '<changefreq>daily</changefreq><priority>1.0</priority></url>\n'
                '</urlset>\n')

    print(f"index.html written · {n} concerts · {len(cities)} cities")


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>K-PoP learn · K-Pop Concert Hub — official tickets + Korean lyrics</title>
<meta name="description" content="Every K-pop show worth flying for — official ticket links, dates and venues in one page. Then learn the Korean words inside the songs you'll hear live.">
<meta name="theme-color" content="#07070d">
<link rel="canonical" href="{{SITE_URL}}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="K-PoP learn">
<meta property="og:title" content="K-PoP learn · K-Pop Concert Hub">
<meta property="og:description" content="Official ticket links for this season's K-pop shows — plus the lyric lessons that teach you the words you'll sing along to.">
<meta property="og:image" content="{{SITE_URL}}img/og.jpg">
<meta property="og:url" content="{{SITE_URL}}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="K-PoP learn · K-Pop Concert Hub">
<meta name="twitter:description" content="Official ticket links + Korean lyrics for this season's K-pop shows.">
<meta name="twitter:image" content="{{SITE_URL}}img/og.jpg">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%8E%B5%3C/text%3E%3C/svg%3E">
<script type="application/ld+json">
{{LD}}
</script>
<style>
:root{
  --bg:#07070d; --card:#101019; --line:rgba(255,255,255,.09);
  --txt:#f2f3f8; --dim:#9aa0b8;
  --a:#8b5cf6; --b:#f43f8e; --c:#22d3ee; --ok:#34d399; --warn:#fbbf24;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%; scroll-behavior:smooth}
body{
  margin:0; background:var(--bg); color:var(--txt);
  font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,
       "Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;
  overflow-x:hidden; -webkit-font-smoothing:antialiased;
}
body::before{
  content:""; position:fixed; inset:0; z-index:-1; pointer-events:none;
  background:
    radial-gradient(60vw 50vw at 12% -8%, rgba(139,92,246,.28), transparent 62%),
    radial-gradient(55vw 45vw at 92% 4%, rgba(244,63,142,.22), transparent 60%),
    radial-gradient(70vw 50vw at 50% 100%, rgba(34,211,238,.13), transparent 62%);
}
a{color:inherit}
img{display:block}

/* header */
.top{
  position:sticky; top:0; z-index:60; display:flex; align-items:center; justify-content:space-between;
  gap:12px; padding:10px 16px; border-bottom:1px solid var(--line);
  background:rgba(7,7,13,.78); backdrop-filter:blur(16px); -webkit-backdrop-filter:blur(16px);
}
.brand{display:flex; align-items:center; gap:9px; text-decoration:none; font-weight:900; letter-spacing:-.02em}
.mark{
  width:30px; height:30px; border-radius:9px; display:grid; place-items:center; font-size:15px;
  background:linear-gradient(135deg,var(--a),var(--b)); box-shadow:0 6px 18px -6px rgba(244,63,142,.8);
}
.brand b{font-size:16px}
.brand b span{background:linear-gradient(92deg,var(--a),var(--b)); -webkit-background-clip:text; background-clip:text; color:transparent}
.top-cta{
  font-size:13px; font-weight:800; text-decoration:none; padding:8px 12px; border-radius:999px;
  color:#fff; background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.16); white-space:nowrap;
}
.top-cta:active{transform:scale(.97)}

/* hero */
.hero{padding:26px 16px 6px; max-width:1240px; margin:0 auto}
.eyebrow{
  display:inline-flex; align-items:center; gap:6px; margin:0 0 12px; font-size:11px; font-weight:800;
  letter-spacing:.18em; text-transform:uppercase; color:#c4b5fd;
  border:1px solid rgba(139,92,246,.35); background:rgba(139,92,246,.12); padding:6px 10px; border-radius:999px;
}
.hero h1{margin:0 0 12px; font-size:clamp(27px,7.4vw,46px); line-height:1.1; letter-spacing:-.03em; font-weight:900}
.grad{background:linear-gradient(92deg,var(--a),var(--b) 58%,var(--c)); -webkit-background-clip:text; background-clip:text; color:transparent}
.hero p.sub{margin:0; color:#b9bed2; font-size:15px; max-width:46ch}
.hero .stats{display:flex; flex-wrap:wrap; gap:8px; margin:16px 0 0; padding:0; list-style:none}
.hero .stats li{
  font-size:12px; color:#cfd3e2; background:rgba(255,255,255,.05);
  border:1px solid var(--line); padding:6px 10px; border-radius:999px;
}
.hero .stats b{color:#fff}
.hero-actions{display:flex; gap:10px; margin:18px 0 4px; flex-wrap:wrap; max-width:620px}
.hero-actions a{
  text-decoration:none; font-weight:800; font-size:14px; padding:12px 16px; border-radius:12px; text-align:center;
}
.hero-actions .p{flex:1 1 190px; background:linear-gradient(92deg,#7c3aed,#e0399b); color:#fff; box-shadow:0 12px 28px -16px rgba(224,57,155,.95)}
.hero-actions .g{flex:1 1 160px; background:rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.14); color:#e8eaf6}

/* how it works */
.steps{display:grid; grid-template-columns:repeat(3,1fr); gap:8px; padding:18px 16px 4px; max-width:1240px; margin:0 auto}
.step{background:rgba(255,255,255,.035); border:1px solid var(--line); border-radius:14px; padding:10px}
.step b{display:block; font-size:12px; color:#fff; margin-bottom:2px}
.step span{font-size:11.5px; color:#9aa0b8; line-height:1.35; display:block}
.step i{font-style:normal; font-size:14px}

/* sticky filters */
.filters{
  position:sticky; top:51px; z-index:50; display:flex; gap:8px; align-items:center;
  padding:9px 12px; overflow-x:auto; scrollbar-width:none;
  background:rgba(7,7,13,.88); backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px);
  border-bottom:1px solid var(--line);
}
.filters::-webkit-scrollbar{display:none}
.chip{
  flex:0 0 auto; font:800 13px/1 inherit; color:#c8cce0; background:rgba(255,255,255,.06);
  border:1px solid rgba(255,255,255,.12); padding:9px 13px; border-radius:999px; cursor:pointer;
}
.chip[aria-pressed="true"]{color:#0a0a12; background:linear-gradient(92deg,#a78bfa,#f472b6); border-color:transparent}
.search{
  flex:1 0 130px; min-width:120px; font:500 13px/1 inherit; color:#fff;
  background:rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.12);
  padding:10px 12px; border-radius:999px; outline:none;
}
.search::placeholder{color:#7e849b}
.search:focus{border-color:rgba(139,92,246,.7); box-shadow:0 0 0 3px rgba(139,92,246,.2)}

/* grid */
.grid{display:grid; grid-template-columns:1fr; gap:16px; padding:16px 12px}
@media(min-width:620px){.grid{grid-template-columns:repeat(2,1fr); gap:18px; padding:20px 16px}}
@media(min-width:1000px){.grid{grid-template-columns:repeat(3,1fr); gap:20px; padding:22px 20px; max-width:1240px; margin:0 auto} .hero{padding:40px 20px 8px} .hero h1{max-width:16ch}}

.card{
  position:relative; border-radius:20px; overflow:hidden; scroll-margin-top:118px;
  background:linear-gradient(180deg,#12121d,#0b0b14); border:1px solid var(--line);
  transition:transform .25s ease, box-shadow .25s ease, border-color .25s ease;
  content-visibility:auto; contain-intrinsic-size:640px;
}
.card:hover{transform:translateY(-3px); border-color:rgba(139,92,246,.45); box-shadow:0 22px 46px -26px rgba(139,92,246,.85)}
.shot{position:relative; display:block; aspect-ratio:3/4; overflow:hidden; background:#15151f}
.shot img{width:100%; height:100%; object-fit:cover; transition:transform .6s ease}
.card:hover .shot img{transform:scale(1.035)}
.shot::after{content:""; position:absolute; left:0; right:0; bottom:0; height:42%;
  background:linear-gradient(to top,rgba(9,9,15,.92),rgba(9,9,15,0))}
.pill{
  position:absolute; z-index:2; font-size:11px; font-weight:900; letter-spacing:.07em;
  padding:6px 10px; border-radius:999px; backdrop-filter:blur(8px); white-space:nowrap;
}
.pill.status{left:10px; top:10px; background:rgba(8,8,14,.74); border:1px solid rgba(255,255,255,.2); color:#fff}
.pill.status.today{background:linear-gradient(92deg,#f43f8e,#ff7a45); border-color:transparent}
.pill.status.soon{background:rgba(34,211,238,.18); border-color:rgba(34,211,238,.5); color:#c8f7ff}
.pill.status.ended{background:rgba(255,255,255,.12); border-color:transparent; color:#c3c7d6}
.pill.flag{right:10px; top:10px; background:linear-gradient(92deg,#8b5cf6,#f43f8e); color:#fff}
.pill.flag.free{background:linear-gradient(92deg,#10b981,#22d3ee); color:#04241f}
.body{padding:14px 14px 16px}
.artist{margin:0 0 3px; font-size:10.5px; font-weight:900; letter-spacing:.16em; color:#c4b5fd; text-transform:uppercase}
.title{margin:0 0 9px; font-size:17px; line-height:1.28; font-weight:900; letter-spacing:-.015em}
.meta{margin:0 0 4px; font-size:13px; color:var(--dim); display:flex; gap:5px}
.meta.loc{color:#d7dbe9}
.price{margin:8px 0 0; font-size:13.5px; font-weight:800; color:#fff}
.sale{
  margin:10px 0 12px; font-size:12.5px; line-height:1.45; padding:9px 10px; border-radius:11px;
  background:rgba(139,92,246,.11); border:1px solid rgba(139,92,246,.28); color:#ddd6ff;
}
.sale.hot{background:rgba(244,63,142,.13); border-color:rgba(244,63,142,.4); color:#ffd6e6}
.sale.closed{background:rgba(255,255,255,.05); border-color:var(--line); color:#a9aec1}
.actions{display:grid; gap:8px}
.btn{
  display:flex; align-items:center; justify-content:center; gap:7px; padding:12px 12px;
  border-radius:12px; font-weight:800; font-size:13.5px; text-decoration:none; border:1px solid transparent;
  transition:filter .2s ease, background .2s ease, transform .1s ease; text-align:center;
}
.btn:active{transform:scale(.985)}
.btn.primary{background:linear-gradient(92deg,#7c3aed,#e0399b); color:#fff; box-shadow:0 12px 26px -18px rgba(224,57,155,1)}
.btn.primary:hover{filter:brightness(1.08)}
.btn.ghost{background:rgba(255,255,255,.05); border-color:rgba(255,255,255,.16); color:#e9ebf6}
.btn.ghost:hover{background:rgba(255,255,255,.1)}
.btn.ghost.kr{font-size:12.5px; color:#c9f7e8; border-color:rgba(52,211,153,.35); background:rgba(52,211,153,.08)}
.btn.ghost.kr:hover{background:rgba(52,211,153,.15)}
.btn[aria-disabled="true"]{opacity:.4; pointer-events:none}
.note{margin:10px 0 0; font-size:11.5px; color:#7f849b; line-height:1.45}

/* ended */
.card.ended .shot{filter:grayscale(.9) brightness(.5)}
.card.ended .title{color:#b9bccb}
.card.ended .sale{display:none}
.ended-wrap{max-width:1240px; margin:8px auto 0; padding:0 12px 30px}
.ended-wrap summary{
  cursor:pointer; list-style:none; display:flex; align-items:center; justify-content:space-between;
  padding:14px 16px; border-radius:14px; border:1px solid var(--line); background:rgba(255,255,255,.04);
  font-weight:800; font-size:14px; color:#cfd3e2;
}
.ended-wrap summary::-webkit-details-marker{display:none}
.ended-wrap[open] summary{margin-bottom:14px}
.ended-wrap .grid{padding:0}

/* target highlight */
@keyframes pulseA{
  0%,100%{box-shadow:0 0 0 2px rgba(139,92,246,.95),0 0 48px 6px rgba(139,92,246,.55)}
  50%{box-shadow:0 0 0 3px rgba(34,211,238,.95),0 0 60px 10px rgba(34,211,238,.45)}
}
.card.target{border-color:rgba(139,92,246,.95); animation:pulseA 1.5s ease-in-out 2}

/* footer */
footer{padding:26px 16px 44px; border-top:1px solid var(--line); margin-top:10px; text-align:center}
footer .lead{font-size:14px; color:#cfd3e2; margin:0 0 12px; font-weight:700}
.socials{display:flex; gap:10px; justify-content:center; flex-wrap:wrap; margin-bottom:16px}
.socials a{
  text-decoration:none; font-size:13px; font-weight:800; padding:10px 14px; border-radius:999px;
  background:rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.14); color:#e9ebf6;
}
footer .fine{font-size:11.5px; color:#767b90; line-height:1.6; max-width:620px; margin:0 auto}
.empty{display:none; padding:34px 16px; text-align:center; color:#9aa0b8; font-size:14px}
.empty.on{display:block}
.toast{
  position:fixed; left:50%; bottom:22px; transform:translate(-50%,20px); opacity:0; pointer-events:none;
  background:rgba(18,18,28,.96); border:1px solid rgba(139,92,246,.5); color:#fff;
  padding:11px 16px; border-radius:12px; font-size:13px; font-weight:700; z-index:99; transition:.3s;
  box-shadow:0 18px 40px -20px #000; max-width:92vw;
}
.toast.on{opacity:1; transform:translate(-50%,0)}
@media(prefers-reduced-motion:reduce){*{animation:none!important; transition:none!important}}
</style>
</head>
<body>

<header class="top">
  <a class="brand" href="#top"><span class="mark">♪</span><b>K-PoP <span>learn</span></b></a>
  <a class="top-cta" href="{{CHANNEL}}" target="_blank" rel="noopener">▶ Learn Korean</a>
</header>

<main id="top">
  <section class="hero">
    <p class="eyebrow">🎤 K-POP CONCERT HUB</p>
    <h1>Every show, <span class="grad">one tap</span> from the ticket.</h1>
    <p class="sub">Official ticket links for this season's K-pop tours — dates, venues and prices in one page.
       Then learn the Korean words inside the songs you'll hear live.</p>
    <ul class="stats">
      <li><b>{{COUNT}}</b> shows</li>
      <li><b>{{CITYCOUNT}}</b> cities</li>
      <li>Updated <b>{{UPDATED}}</b></li>
    </ul>
    <div class="hero-actions">
      <a class="p" href="#concerts">🎫 Browse concerts</a>
      <a class="g" href="{{CHANNEL}}" target="_blank" rel="noopener">🎵 Learn Korean with lyrics</a>
    </div>
  </section>

  <section class="steps" aria-label="How it works">
    <div class="step"><b><i>1.</i> Find your show</b><span>Anchor link drops you on the card.</span></div>
    <div class="step"><b><i>2.</i> Grab tickets</b><span>Straight to the official vendor.</span></div>
    <div class="step"><b><i>3.</i> Learn the lyrics</b><span>Sing it in Korean when you go.</span></div>
  </section>

  <nav class="filters" aria-label="Filters">
    <button class="chip" data-filter="all" aria-pressed="true">All</button>
    <button class="chip" data-filter="week" aria-pressed="false">This week</button>
    <button class="chip" data-filter="ticketing" aria-pressed="false">Ticketing</button>
    <button class="chip" data-filter="korea" aria-pressed="false">🇰🇷 Korea</button>
    <input class="search" id="search" type="search" placeholder="Search artist" aria-label="Search artist or venue">
  </nav>

  <section id="concerts" class="grid">
{{CARDS}}
  </section>
  <p class="empty" id="empty">No show matches that yet — try another artist, or comment <b>[TICKET]</b> on Instagram and we'll add it.</p>

  <details class="ended-wrap" id="endedWrap" hidden>
    <summary><span>Past shows <span id="endedCount">0</span></span><span aria-hidden="true">▾</span></summary>
    <section class="grid" id="endedGrid"></section>
  </details>
</main>

<footer>
  <p class="lead">Learn Korean with the songs you already love.</p>
  <div class="socials">
    <a href="{{CHANNEL}}" target="_blank" rel="noopener">▶ YouTube</a>
    <a href="{{IG_GLOBAL}}" target="_blank" rel="noopener">◎ Instagram</a>
    <a href="{{TIKTOK}}" target="_blank" rel="noopener">♪ TikTok</a>
    <a href="{{IG_VN}}" target="_blank" rel="noopener">🇻🇳 Tiếng Việt</a>
  </div>
  <p class="fine">
    Ticket links go straight to the official vendor or artist page (NOL World, Melon Ticket, Ticketbox, artist official sites).
    Prices are shown in the local currency of the vendor. Dates and hours are KST unless noted — always confirm on the official page before booking.
    Posters belong to their artists and labels; shown here for event info only.
  </p>
</footer>

<div class="toast" id="toast" role="status" aria-live="polite"></div>

<script>
(function(){
  var KST = 540; // minutes
  var cards = Array.prototype.slice.call(document.querySelectorAll('#concerts .card'));
  var grid = document.getElementById('concerts');
  var endedWrap = document.getElementById('endedWrap');
  var endedGrid = document.getElementById('endedGrid');
  var endedCount = document.getElementById('endedCount');
  var empty = document.getElementById('empty');
  var toast = document.getElementById('toast');
  var searchInput = document.getElementById('search');
  var chips = Array.prototype.slice.call(document.querySelectorAll('.chip'));
  var state = { filter: 'all', q: '' };

  function dayNum(iso){
    if(!iso) return null;
    var p = iso.split('-');
    return Date.UTC(+p[0], +p[1]-1, +p[2]) / 864e5;
  }
  var KST_FMT = new Intl.DateTimeFormat('en-CA', {timeZone:'Asia/Seoul', year:'numeric', month:'2-digit', day:'2-digit'});
  var KST_TIME = new Intl.DateTimeFormat('en-US', {timeZone:'Asia/Seoul', hour:'numeric', minute:'2-digit', hour12:true});
  function kstDayNum(dateObj){
    var p = KST_FMT.format(dateObj).split('-');
    return Date.UTC(+p[0], +p[1]-1, +p[2]) / 864e5;
  }
  function todayNum(){
    return kstDayNum(new Date());
  }
  function kstHourMin(iso){
    return KST_TIME.format(new Date(iso)).replace(/\s?([AP])M/i, function(m, p){ return ' ' + p.toUpperCase() + 'M'; }) + ' KST';
  }
  function showToast(msg){
    toast.textContent = msg; toast.classList.add('on');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(function(){ toast.classList.remove('on'); }, 3600);
  }

  var today = todayNum();

  // ---- status pass: label each card, move finished shows into the collapsed tray
  cards.forEach(function(card){
    var s = dayNum(card.dataset.start), e = dayNum(card.dataset.end);
    var pill = card.querySelector('.pill.status');
    var sale = card.querySelector('.sale');
    var ticket = card.querySelector('[data-ticket]');
    card.dataset.startNum = s; card.dataset.endNum = e;

    var ended = today > e;
    card.classList.toggle('ended', ended);

    if(ended){
      pill.textContent = 'CONCERT ENDED';
      pill.className = 'pill status ended';
      if(ticket){ ticket.setAttribute('aria-disabled','true'); ticket.textContent = '🎫 Concert ended'; }
      var tkKr = card.querySelector('[data-ticket-kr]');
      if(tkKr){ tkKr.setAttribute('aria-disabled','true'); tkKr.textContent = '🇰🇷 Ticketing closed'; }
      endedGrid.appendChild(card);
      return;
    }

    var dToStart = s - today;
    if(dToStart < 0){
      pill.textContent = 'HAPPENING NOW';
      pill.className = 'pill status today';
    } else if(dToStart === 0){
      pill.textContent = '🔥 TODAY';
      pill.className = 'pill status today';
    } else if(dToStart === 1){
      pill.textContent = 'TOMORROW';
      pill.className = 'pill status today';
    } else if(dToStart <= 7){
      pill.textContent = 'THIS WEEK';
      pill.className = 'pill status soon';
    }

    // ticketing countdown
    if(card.dataset.saleCloses){
      var close = new Date(card.dataset.saleCloses).getTime();
      if(Date.now() > close){
        sale.classList.add('closed');
        sale.textContent = '🎫 Entry window closed — see the official page for the next sale · ' + (sale.textContent.split('·').pop() || '');
      }
    }
    if(card.dataset.saleOpens){
      var open = new Date(card.dataset.saleOpens).getTime();
      var diff = open - Date.now();
      if(diff > 0){
        var daysLeft = kstDayNum(new Date(open)) - today;
        if(daysLeft <= 0){
          sale.classList.add('hot');
          sale.innerHTML = '⚡ <b>OPENS TODAY · ' + kstHourMin(card.dataset.saleOpens) + '</b><br>' + sale.innerHTML.replace(/^🎫\s*/,'');
        } else if(daysLeft <= 8){
          sale.classList.add('hot');
          sale.innerHTML = '⚡ <b>OPENS IN ' + daysLeft + ' DAY' + (daysLeft > 1 ? 'S' : '') + '</b><br>' + sale.innerHTML.replace(/^🎫\s*/,'');
        }
      }
    }
  });

  var ended = cards.filter(function(c){ return c.classList.contains('ended'); });
  if(ended.length){
    endedWrap.hidden = false;
    endedCount.textContent = '(' + ended.length + ')';
  }

  // ---- filtering
  function apply(){
    var t = todayNum(), shown = 0;
    cards.forEach(function(card){
      var okFilter = true;
      var s = +card.dataset.startNum, e = +card.dataset.endNum;
      if(state.filter === 'week') okFilter = (s - t <= 7 && e >= t);
      if(state.filter === 'ticketing'){
        var open = card.dataset.saleOpens ? new Date(card.dataset.saleOpens).getTime() : null;
        var soon = open && open > Date.now() && (open - Date.now()) < 1000*60*60*24*10;
        okFilter = card.classList.contains('ended') ? false : (soon || (s - t <= 10));
      }
      if(state.filter === 'korea') okFilter = card.dataset.search.indexOf('korea') > -1 || card.dataset.search.indexOf('busan') > -1 || card.dataset.search.indexOf('incheon') > -1;
      var okQ = !state.q || card.dataset.search.indexOf(state.q) > -1;
      var hide = !(okFilter && okQ);
      card.style.display = hide ? 'none' : '';
      if(!hide && !card.classList.contains('ended')) shown++;
    });
    empty.classList.toggle('on', shown === 0 && !state.q);
    if(state.q){ empty.classList.toggle('on', shown === 0); }
    if(endedWrap.hidden) empty.classList.toggle('on', shown === 0);
  }

  chips.forEach(function(chip){
    chip.addEventListener('click', function(){
      chips.forEach(function(c){ c.setAttribute('aria-pressed', c === chip ? 'true' : 'false'); });
      state.filter = chip.dataset.filter;
      apply();
    });
  });
  var timer;
  searchInput.addEventListener('input', function(){
    clearTimeout(timer);
    timer = setTimeout(function(){ state.q = searchInput.value.trim().toLowerCase(); apply(); }, 120);
  });

  // ---- deep links: /#day6 , /#seventeen , /#kyuhyun
  function aliasMap(){
    var m = {};
    cards.forEach(function(c){
      m[c.id] = c;
      (c.dataset.aliases || '').split(',').forEach(function(a){
        a = a.trim().toLowerCase(); if(a) m[a] = c;
      });
    });
    return m;
  }
  function focusHash(initial){
    var raw = decodeURIComponent(location.hash.replace(/^#/, '')).toLowerCase();
    if(!raw || raw === 'top' || raw === 'concerts') return;
    var map = aliasMap();
    var card = map[raw];
    if(!card){
      if(initial) showToast('That show is not on the hub yet — DM [TICKET] and we will add it.');
      return;
    }
    if(card.closest('#endedWrap')) endedWrap.open = true;
    card.style.display = '';
    setTimeout(function(){
      card.scrollIntoView({behavior: 'smooth', block: 'start'});
      card.classList.add('target');
      setTimeout(function(){ card.classList.remove('target'); }, 3400);
    }, 60);
  }
  window.addEventListener('hashchange', function(){ focusHash(true); });
  focusHash(true);

  // keep the sticky offsets honest on resize (iOS toolbars)
  function syncTop(){
    var h = document.querySelector('.top').offsetHeight;
    document.documentElement.style.setProperty('--topH', h + 'px');
    document.querySelector('.filters').style.top = h + 'px';
  }
  window.addEventListener('resize', syncTop); syncTop();

  apply();
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
