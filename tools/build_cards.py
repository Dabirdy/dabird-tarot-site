#!/usr/bin/env python3
"""Build the tarot card meaning pages from card-data/*.json.

Run from the repository root:  python3 tools/build_cards.py

It writes:
  tarot-card-meanings/<slug>.html   one page per card in card-data/
  tarot-card-meanings.html          the hub page (only published cards)
  sitemap.xml                       card URLs between the cards markers
  llms.txt                          card list between the cards markers
  llms-full.txt                     short card summaries between the cards markers
Then it checks every page and stops with an error if a rule is broken.
"""
import glob, html, json, os, re, sys

SITE = "https://birdydamessanger.online"
GUMROAD = "https://dabirdy.gumroad.com/l/zuibrv"
TIKTOK = "https://www.tiktok.com/@birddamessenger"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

ORDER = ["the-fool", "the-magician", "the-high-priestess", "the-empress", "the-emperor",
         "the-hierophant", "the-lovers", "the-chariot", "strength", "the-hermit",
         "wheel-of-fortune", "justice", "the-hanged-man", "death", "temperance", "the-devil",
         "the-tower", "the-star", "the-moon", "the-sun", "judgement", "the-world"]
for suit in ["wands", "cups", "swords", "pentacles"]:
    for rank in ["ace", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                 "ten", "page", "knight", "queen", "king"]:
        ORDER.append(f"{rank}-of-{suit}")
GROUPS = [("Major Arcana", ORDER[:22]), ("Suit of Wands", ORDER[22:36]),
          ("Suit of Cups", ORDER[36:50]), ("Suit of Swords", ORDER[50:64]),
          ("Suit of Pentacles", ORDER[64:78])]

AREAS = [
    ("general", "General meaning"),
    ("love_single", "Love, if you are single"),
    ("love_relationship", "Love, in a relationship"),
    ("feelings", "How someone feels about you"),
    ("career", "Work and career"),
    ("money", "Money"),
    ("growth", "Spiritual path and personal growth"),
    ("advice", "The card’s advice"),
]
REQUIRED = ["slug", "name", "numeral", "arcana", "correspondence", "published", "title",
            "description", "lede", "keywords_upright", "keywords_reversed", "in_this_deck",
            "upright", "reversed", "faq"]

e = lambda s: html.escape(s, quote=False)
a = lambda s: html.escape(s, quote=True)


def paras(value):
    items = value if isinstance(value, list) else [value]
    return "\n".join(f"    <p>{e(p)}</p>" for p in items)


def load_cards():
    cards = {}
    for path in glob.glob("card-data/*.json"):
        c = json.load(open(path, encoding="utf-8"))
        missing = [k for k in REQUIRED if k not in c]
        if missing:
            sys.exit(f"{path}: missing {missing}")
        for side in ("upright", "reversed"):
            gone = [k for k, _ in AREAS if k not in c[side]]
            if gone:
                sys.exit(f"{path}: {side} is missing {gone}")
        if c["slug"] not in ORDER:
            sys.exit(f"{path}: unknown slug {c['slug']}")
        if not os.path.exists(f"cards/{c['slug']}.webp"):
            sys.exit(f"{path}: no image cards/{c['slug']}.webp")
        cards[c["slug"]] = c
    return [cards[s] for s in ORDER if s in cards]


def chrome():
    art = open("tarot-vs-oracle-cards.html", encoding="utf-8").read()
    home = open("index.html", encoding="utf-8").read()
    ads = re.search(r'<script async src="https://pagead2\.googlesyndication\.com[^>]*>\s*</script>', art)
    header = art[art.index("<body"):art.index("<main id=\"main\">")]
    header = header.replace('<body class="article-page">', '<body class="article-page card-page">')
    footer = home[home.index("<footer"):]
    return (ads.group(0) if ads else ""), header, footer


def head(title, desc, url, image, image_alt, ld, ads, og_type="article", published=None):
    pub = f'<meta property="article:published_time" content="{published}">\n' if published else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<!-- Site address: {SITE} . Built by tools/build_cards.py from card-data/. Edit the JSON, not this file. -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{a(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#141A33">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/imfell-regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/jost-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/styles.css">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="DaBird Tarot">
<meta property="og:title" content="{a(title)}">
<meta property="og:description" content="{a(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:alt" content="{a(image_alt)}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{a(title)}">
<meta name="twitter:description" content="{a(desc)}">
<meta name="twitter:image" content="{image}">
{pub}<script type="application/ld+json">
{json.dumps(ld, indent=1, ensure_ascii=False)}
</script>
{ads}
</head>
"""


def card_page(c, prev_c, next_c, ads, header, footer):
    slug, name = c["slug"], c["name"]
    url = f"{SITE}/tarot-card-meanings/{slug}"
    img = f"{SITE}/cards/{slug}.webp"
    alt = f"{name} card from the Swallow and Moon Tarot, DaBird’s own deck"
    faq = [{"@type": "Question", "name": q["q"],
            "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in c["faq"]]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": c["title"].split(" | ")[0], "description": c["description"],
         "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "url": url,
         "image": {"@type": "ImageObject", "url": img, "width": 600, "height": 1027,
                   "caption": f"{name}, Swallow and Moon Tarot"},
         "inLanguage": "en", "datePublished": c["published"],
         "dateModified": c.get("modified", c["published"]),
         "about": {"@type": "Thing", "name": f"{name} tarot card"},
         "author": {"@type": "Person", "name": "DaBird", "url": f"{SITE}/", "sameAs": [TIKTOK]},
         "publisher": {"@type": "Organization", "name": "DaBird Tarot", "url": f"{SITE}/",
                       "logo": {"@type": "ImageObject", "url": f"{SITE}/apple-touch-icon.png"},
                       "sameAs": [TIKTOK]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "DaBird Tarot", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Tarot card meanings", "item": f"{SITE}/tarot-card-meanings"},
            {"@type": "ListItem", "position": 3, "name": name, "item": url}]},
        {"@type": "FAQPage", "mainEntity": faq}]}

    def side(key, label):
        out = [f'    <h2 id="{key}">{e(name)} {label}</h2>']
        for k, title in AREAS:
            out.append(f"    <h3>{e(title)}</h3>")
            out.append(paras(c[key][k]))
        return "\n".join(out)

    kw = lambda xs: ", ".join(e(x) for x in xs)
    nav = []
    if prev_c:
        nav.append(f'<a class="card-nav-prev" href="/tarot-card-meanings/{prev_c["slug"]}">← {e(prev_c["name"])}</a>')
    nav.append('<a href="/tarot-card-meanings">All card meanings</a>')
    if next_c:
        nav.append(f'<a class="card-nav-next" href="/tarot-card-meanings/{next_c["slug"]}">{e(next_c["name"])} →</a>')
    faq_html = "\n".join(f"    <h3>{e(q['q'])}</h3>\n    <p>{e(q['a'])}</p>" for q in c["faq"])
    pub_text = f"{int(c['published'][8:])} {['January','February','March','April','May','June','July','August','September','October','November','December'][int(c['published'][5:7])-1]} {c['published'][:4]}"

    body = f"""<main id="main">
  <article class="wrap narrow article card-article">
    <p class="crumbs"><a href="/">DaBird Tarot</a> <span aria-hidden="true">/</span> <a href="/tarot-card-meanings">Tarot card meanings</a> <span aria-hidden="true">/</span> {e(name)}</p>
    <h1>{e(name)} Tarot Card Meaning</h1>
    <p class="lede">{e(c['lede'])}</p>
    <p class="byline">By DaBird. Published <time datetime="{c['published']}">{pub_text}</time>.</p>

    <figure class="card-figure">
      <img src="/cards/{slug}.webp" width="600" height="1027" alt="{a(alt)}" fetchpriority="high">
      <figcaption>{e(name)} from the Swallow and Moon Tarot, DaBird’s own deck.</figcaption>
    </figure>

    <dl class="card-facts">
      <div><dt>Upright</dt><dd>{kw(c['keywords_upright'])}</dd></div>
      <div><dt>Reversed</dt><dd>{kw(c['keywords_reversed'])}</dd></div>
      <div><dt>Card</dt><dd>{e(c['numeral'])} · {e(c['arcana'])}</dd></div>
      <div><dt>Linked to</dt><dd>{e(c['correspondence'])}</dd></div>
    </dl>

    <nav class="card-jump" aria-label="On this page"><a href="#upright">Upright</a> <a href="#reversed">Reversed</a> <a href="#faq">Questions</a></nav>

    <h2>{e(name)} in the Swallow and Moon Tarot</h2>
{paras(c['in_this_deck'])}

{side('upright', 'upright')}

{side('reversed', 'reversed')}

    <h2 id="faq">Questions people ask</h2>
{faq_html}

    <h2>A reading just for you</h2>
    <p>A card meaning is a starting point. In a reading, the cards speak to your own question and to each other. My <a href="{GUMROAD}">Divine Love Reading</a> brings channelled messages from Spirit and your guides through tarot and oracle cards, recorded as audio and sent by email or on Telegram, for $33.33.</p>
    <p>Card meanings are for guidance and reflection. They don’t predict fixed outcomes, and they are not medical, legal or financial advice.</p>

    <nav class="card-nav" aria-label="More cards">{' '.join(nav)}</nav>

    <aside class="article-cta" aria-labelledby="cta-h">
      <h2 id="cta-h">Get your Divine Love Reading now</h2>
      <p>Channelled messages from your spirit guides through tarot and oracle cards, recorded as audio and sent to you by email or on Telegram.</p>
      <a class="btn btn-big" href="{GUMROAD}">Book your reading · $33.33</a>
      <p class="soft-cta"><a href="/">See how it works</a></p>
    </aside>
  </article>
</main>
"""
    return head(c["title"], c["description"], url, img, alt, ld, ads, published=c["published"]) + header + body + footer


def hub_page(cards, ads, header, footer):
    url = f"{SITE}/tarot-card-meanings"
    title = "Tarot Card Meanings: Upright, Reversed, Love | DaBird"
    desc = "Tarot card meanings in plain words: upright and reversed, love, feelings, work and money, shown with the Swallow and Moon Tarot, DaBird’s own deck."
    by = {c["slug"]: c for c in cards}
    items = [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/tarot-card-meanings/{c['slug']}",
              "name": f"{c['name']} tarot card meaning"} for i, c in enumerate(cards)]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": "Tarot card meanings", "url": url, "description": desc,
         "inLanguage": "en", "publisher": {"@type": "Organization", "name": "DaBird Tarot", "url": f"{SITE}/"}},
        {"@type": "ItemList", "itemListElement": items}]}
    sections = []
    for label, slugs in GROUPS:
        live = [by[s] for s in slugs if s in by]
        if not live:
            continue
        lis = "\n".join(
            f'        <li><a href="/tarot-card-meanings/{c["slug"]}"><img src="/cards/{c["slug"]}-small.webp" width="300" height="514" alt="{a(c["name"])} card, Swallow and Moon Tarot" loading="lazy"><span>{e(c["name"])}</span></a></li>'
            for c in live)
        sections.append(f'    <h2>{label}</h2>\n      <ul class="card-grid">\n{lis}\n      </ul>')
    body = f"""<main id="main">
  <article class="wrap article card-hub">
    <div class="narrow-inner">
    <p class="crumbs"><a href="/">DaBird Tarot</a> <span aria-hidden="true">/</span> Tarot card meanings</p>
    <h1>Tarot Card Meanings</h1>
    <p class="lede">What each tarot card means, upright and reversed, for love, feelings, work, money and your own path. Every card is shown from the Swallow and Moon Tarot, DaBird’s own deck.</p>
    <p class="byline">By DaBird. New cards are added regularly.</p>
    <p>Each guide brings together the long-standing meaning of the card with what the Swallow and Moon artwork shows: the swallow that carries messages, the sun for what is clear, and the moon for what is still hidden. Choose a card to read its full meaning.</p>
    </div>
{chr(10).join(sections)}
    <div class="narrow-inner">
    <aside class="article-cta" aria-labelledby="cta-h">
      <h2 id="cta-h">Want the cards to speak to your own question?</h2>
      <p>The Divine Love Reading brings channelled messages from your spirit guides through tarot and oracle cards, recorded as audio and sent to you by email or on Telegram.</p>
      <a class="btn btn-big" href="{GUMROAD}">Book your reading · $33.33</a>
      <p class="soft-cta"><a href="/">See how it works</a></p>
    </aside>
    </div>
  </article>
</main>
"""
    return head(title, desc, url, f"{SITE}/cards/card-back.webp",
                "The back of the Swallow and Moon Tarot: moon phases and two swallows", ld, ads,
                og_type="website") + header + body + footer


def replace_between(path, start, end, new, before_anchor=None):
    s = open(path, encoding="utf-8").read()
    if start in s:
        s = s[:s.index(start) + len(start)] + "\n" + new + s[s.index(end):]
    else:
        block = f"{start}\n{new}{end}\n"
        if before_anchor and before_anchor in s:
            s = s.replace(before_anchor, block + before_anchor, 1)
        else:
            s = s.rstrip("\n") + "\n\n" + block
    open(path, "w", encoding="utf-8").write(s)


def check(path):
    s = open(path, encoding="utf-8").read()
    problems = []
    for bad in ["Parastoo", "Kheirkhahan", "WhatsApp", "whatsapp", "—", "–", "18+", "Armenia", "Yerevan"]:
        if bad in s:
            problems.append(f"contains {bad!r}")
    for p in set(re.findall(r"\$\s?\d+(?:\.\d+)?", s)):
        if p != "$33.33":
            problems.append(f"price {p}")
    for href in re.findall(r'href="([^"]*gumroad[^"]*)"', s):
        if href != GUMROAD:
            problems.append(f"wrong Gumroad link {href}")
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        json.loads(block)
    t = re.search(r"<title>(.*?)</title>", s).group(1)
    d = re.search(r'<meta name="description" content="(.*?)"', s).group(1)
    if len(html.unescape(t)) > 60:
        problems.append(f"title {len(html.unescape(t))} chars")
    if len(html.unescape(d)) > 155:
        problems.append(f"description {len(html.unescape(d))} chars")
    if problems:
        sys.exit(f"{path}: " + "; ".join(problems))


def main():
    cards = load_cards()
    ads, header, footer = chrome()
    os.makedirs("tarot-card-meanings", exist_ok=True)
    for i, c in enumerate(cards):
        prev_c = cards[i - 1] if i > 0 else None
        next_c = cards[i + 1] if i + 1 < len(cards) else None
        path = f"tarot-card-meanings/{c['slug']}.html"
        open(path, "w", encoding="utf-8").write(card_page(c, prev_c, next_c, ads, header, footer))
        check(path)
    open("tarot-card-meanings.html", "w", encoding="utf-8").write(hub_page(cards, ads, header, footer))
    check("tarot-card-meanings.html")

    today = max(c.get("modified", c["published"]) for c in cards)
    urls = [f"  <url>\n    <loc>{SITE}/tarot-card-meanings</loc>\n    <lastmod>{today}</lastmod>\n  </url>\n"]
    urls += [f"  <url>\n    <loc>{SITE}/tarot-card-meanings/{c['slug']}</loc>\n    <lastmod>{c.get('modified', c['published'])}</lastmod>\n  </url>\n" for c in cards]
    replace_between("sitemap.xml", "  <!-- cards:start -->", "  <!-- cards:end -->", "".join(urls), before_anchor="</urlset>")

    lines = [f"- [Tarot card meanings]({SITE}/tarot-card-meanings): every published card, shown with the Swallow and Moon Tarot, DaBird’s own deck\n"]
    lines += [f"- [{c['name']} tarot card meaning]({SITE}/tarot-card-meanings/{c['slug']}): upright ({', '.join(c['keywords_upright'][:4])}); reversed ({', '.join(c['keywords_reversed'][:4])})\n" for c in cards]
    replace_between("llms.txt", "<!-- cards:start -->", "<!-- cards:end -->", "## Tarot card meanings\n\n" + "".join(lines) + "\n", before_anchor="## Links")

    full = []
    for c in cards:
        up = c["upright"]["general"]; rv = c["reversed"]["general"]
        up = up[0] if isinstance(up, list) else up
        rv = rv[0] if isinstance(rv, list) else rv
        full.append(f"---\n\nPage: {SITE}/tarot-card-meanings/{c['slug']}\n\n# {c['name']} Tarot Card Meaning\n\n"
                    f"Upright keywords: {', '.join(c['keywords_upright'])}\n\nReversed keywords: {', '.join(c['keywords_reversed'])}\n\n"
                    f"Upright: {up}\n\nReversed: {rv}\n\n"
                    + "".join(f"Q: {q['q']}\nA: {q['a']}\n\n" for q in c["faq"]))
    replace_between("llms-full.txt", "<!-- cards:start -->", "<!-- cards:end -->", "".join(full))
    print(f"Built {len(cards)} card pages: " + ", ".join(c["name"] for c in cards))


if __name__ == "__main__":
    main()
