"""Builds the site (Portuguese at /, English at /en/) from the files of this folder.

Run: pip install markdown pillow && python gerador/build.py

New article: add artigos/YYYY-MM-DD-slug.md and artigos/YYYY-MM-DD-slug.en.md, then run it.
Re-running is safe: the pages are written again with the same content and nothing is duplicated.
If it stops halfway, run it again. It does not delete pages and does not publish anything.
"""
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import quote

import markdown
from PIL import Image

from career import CAREER
from concepts import CONCEPTS
from content import T

ROOT = Path(__file__).resolve().parent
BASE = "https://vitorchavernue.github.io/"
GH = "https://github.com/vitorchavernue/"
LINKEDIN = "https://www.linkedin.com/in/vitorchavernue/"

e = html.escape
SIZE = {}


def img(name, alt, root):
    w, h = SIZE[name]
    return f'<img src="{root}img/{name}.webp" width="{w}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async">'


CONTACT = json.loads((ROOT / "contact.json").read_text())
MONTHS = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
PATHS = {"home": {"pt": "", "en": "en/"}, "articles": {"pt": "artigos/", "en": "en/articles/"},
         "concepts": {"pt": "conceitos/", "en": "en/concepts/"}, "career": {"pt": "trajetoria/", "en": "en/career/"}}
CODE = {"pt": "pt-BR", "en": "en"}


def read_article(f, lang):
    head, text = f.read_text().split("\n\n", 1)
    meta = dict(line.split(": ", 1) for line in head.splitlines())
    day = date.fromisoformat(f.name[:10])
    when = f"{day.day} de {MONTHS[day.month - 1]} de {day.year}" if lang == "pt" else f"{day:%B} {day.day}, {day.year}"
    return dict({"slug": f.name[11:].split(".")[0]}, **meta, day=day, when=when, html=markdown.markdown(text),
                minutes=max(1, round(len(re.sub("<[^>]+>", " ", text).split()) / 200)))


def articles():
    """Newest first. Every article needs both files: YYYY-MM-DD-slug.md and YYYY-MM-DD-slug.en.md."""
    out = []
    for f in sorted((ROOT / "artigos").glob("*.md"), reverse=True):
        if f.name.endswith(".en.md"):
            continue
        en = f.with_name(f.stem + ".en.md")
        if not en.exists():
            raise SystemExit(f"Missing English version: {en.name}")
        out.append({"pt": read_article(f, "pt"), "en": read_article(en, "en")})
    return out


class View:
    """One page in one language. Knows the relative path to the others."""

    def __init__(self, kind, lang, article=None):
        self.kind, self.lang, self.article = kind, lang, article
        self.path = PATHS["articles"][lang] + article[lang]["slug"] + "/" if article else PATHS[kind][lang]
        self.root = "../" * self.path.count("/")
        self.pre = ""
        self.t = T[lang]

    def name(self):
        return f"v-{self.kind}-{self.lang}"

    def to(self, kind, anchor="", article=None):
        other = View(kind, self.lang, article)
        same = other.path == self.path
        return ("" if same and anchor else (self.root + other.path or "./")) + (f"#{anchor}" if anchor else "")

    def twin(self):
        return View(self.kind, "en" if self.lang == "pt" else "pt", self.article)


def art_list(v, items, tag="h3"):
    t = v.t
    return '<ul class="arts">' + "".join(
        f'<li><p class="stack">{e(a["when"])}, {a["minutes"]} {e(t["art_min"])}</p><{tag}><a href="{v.to("article", article=p)}">{e(a["title"])}</a></{tag}><p>{e(a["summary"])}</p></li>'
        for p, a in ((p, p[v.lang]) for p in items)) + "</ul>"


def top(v):
    t, twin = v.t, v.twin()
    where = {"open": lambda: v.to("home", "open"), "end": lambda: "#end"}
    menu = "".join(f'<a href="{where[k]() if k in where else v.to(k)}"{" aria-current=page" if k == v.kind else ""}>{e(name)}</a>' for k, name in t["menu"])
    other = v.root + twin.path or "./"
    return (f'<a class="skip" href="#{v.name()}-main">{e(t["skip"])}</a><header class="top"><div class="wrap"><a class="name" href="{v.to("home")}">Vitor Chavernue</a>'
            f'<nav class="menu">{menu}</nav><a class="lang" href="{other}" hreflang="{CODE[twin.lang]}">{e(t["lang"])}</a></div></header>')


def footer(v):
    t = v.t
    wa = f'https://wa.me/{CONTACT["whatsapp"]}?text={quote(t["wa_text"])}'
    return (f'<footer class="end" id="end"><div class="wrap"><h2>{e(t["end_h"])}</h2><p>{e(t["end_p"])}</p>'
            f'<ul class="reach"><li><b>WhatsApp</b><a href="{wa}">{CONTACT["whatsapp_label"]}</a></li>'
            f'<li><b>{e(t["mail"])}</b><a href="mailto:{CONTACT["email"]}">{CONTACT["email"]}</a></li>'
            f'<li><b>{"Perfis" if v.lang == "pt" else "Profiles"}</b><span><a href="{LINKEDIN}">LinkedIn</a> <a href="https://github.com/vitorchavernue">GitHub</a></span></li></ul>'
            f'<small>{e(t["small"])}</small></div></footer>')


def frame(v, main, cls=""):
    return f'{top(v)}\n<main id="{v.name()}-main"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{main}</main>\n{footer(v)}'


def term(lang, item, tag="h3"):
    name, text = item[1 if lang == "pt" else 2]
    return f"<{tag}>{e(name)}</{tag}><p>{e(text)}</p>"


def home(v):
    t, pre = v.t, v.pre
    pairs = lambda key: "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p></li>" for a, b in t[key])
    cells = "".join(f"<li><b>{e(a)}</b>{e(b)}</li>" for a, b in t["flow"])
    words = e(json.dumps(t["words"], ensure_ascii=False))
    every = {i[0]: i for _, _, items in CONCEPTS for i in items}
    some = "".join(f"<li>{term(v.lang, every[k])}</li>" for k in ("etl", "medallion", "granularidade", "valor-p", "camada-semantica", "rag"))
    clients = "".join(f"<li>{e(c)}</li>" for c in t["clients"])
    open_ = "".join(f'<li>{img(i, a, v.root)}<h3>{e(h)}</h3><p>{e(p)}</p><a class="go" href="{GH}{r}" aria-label="{e(t["code"])}: {e(h)}">{e(t["code"])}</a></li>'
                    for i, r, h, p, a in t["open"])
    return frame(v, f'''
<div class="wrap hero"><h1>{e(t["h1"])}</h1><div><p>{e(t["sub"])}</p><div class="acts"><a class="btn main" href="{v.to("articles")}">{e(t["see"])}</a><a class="btn" href="{v.to("career")}">{e(t["talk"])}</a></div></div></div>
<div class="flow"><canvas role="img" aria-label="{e(t["aria"])}" data-read="{pre}read" data-good="{pre}good" data-bad="{pre}bad" data-words="{words}"></canvas><ul>{cells}</ul></div>
<div class="wrap read"><p id="{pre}read" aria-live="polite">{e(t["words"]["idle"])}</p><button class="btn" id="{pre}good" type="button">{e(t["bgood"])}</button><button class="btn" id="{pre}bad" type="button">{e(t["bbad"])}</button></div>
<section class="wrap artsec"><div class="intro"><h2>{e(t["art_h"])}</h2><p>{e(t["art_p"])}</p></div>{art_list(v, articles()[:3])}<p class="all"><a class="btn" href="{v.to("articles")}">{e(t["art_all"])}</a></p></section>
<section class="serv"><div class="wrap"><div class="intro"><h2>{e(t["con_h"])}</h2><p>{e(t["con_p"])}</p></div><ul>{some}</ul><p class="all"><a class="btn" href="{v.to("concepts")}">{e(t["con_all"].format(n=len(every)))}</a></p></div></section>
<section class="wrap rules"><h2>{e(t["rules_h"])}</h2><ul>{pairs("rules")}</ul></section>
<section class="band silver" id="{pre}open"><div class="wrap"><div class="intro"><h2>{e(t["open_h"])}</h2><p>{e(t["open_p"])}</p></div><ul class="more">{open_}</ul><p class="all"><a class="btn" href="https://github.com/vitorchavernue">{e(t["all"])}</a></p></div></section>
<section class="band gold clients"><div class="wrap"><h2>{e(t["clients_h"])}</h2><ul>{clients}</ul><p>{e(t["clients_p"])}</p><p class="all"><a class="btn" href="{v.to("career")}">{e(t["clients_go"])}</a></p></div></section>
''')


def article(v):
    a, t = v.article[v.lang], v.t
    return frame(v, f'''<p class="stack"><a href="{v.to("articles")}">{e(t["art_h"])}</a></p><h1>{e(a["title"])}</h1>
<p class="lede">{e(a["summary"])}</p><p class="stack">Vitor Chavernue, <time datetime="{a["day"]}">{e(a["when"])}</time>, {a["minutes"]} {e(t["art_min"])}</p>
<div class="text">{a["html"]}</div>''', "wrap post")


def article_index(v):
    t = v.t
    return frame(v, f'<div class="intro"><h1>{e(t["art_h"])}</h1><p>{e(t["art_p"])}</p></div>{art_list(v, articles(), "h2")}', "wrap artsec")


def concepts(v):
    t, k = v.t, 0 if v.lang == "pt" else 1
    groups = "".join(f'<section class="terms"><h2>{e(g[k])}</h2><div>' + "".join(f'<article id="{v.pre}{i[0]}">{term(v.lang, i)}</article>' for i in g[2]) + "</div></section>" for g in CONCEPTS)
    return frame(v, f'<div class="intro"><h1>{e(t["con_h"])}</h1><p>{e(t["con_p"])}</p></div>'
                    f'<label class="find">{e(t["con_find"])}<input type="search" id="{v.pre}find" autocomplete="off"></label><p class="none" role="status" hidden>{e(t["con_none"])}</p>{groups}', "wrap artsec")


def career(v):
    d, L = CAREER[v.lang], CAREER[v.lang]["labels"]
    k = 1 if v.lang == "pt" else 2
    names = {i[0]: i[k][0] for _, _, items in CONCEPTS for i in items}
    row = lambda label, value: f"<div><dt>{e(label)}</dt><dd>{value}</dd></div>" if value else ""

    def job(j):
        did = "<ul>" + "".join(f"<li>{e(x)}</li>" for x in j["did"]) + "</ul>"
        links = ", ".join(f'<a href="{v.to("concepts", c)}">{e(names[c])}</a>' for c in j["concepts"])
        repo = f'<a href="{GH}{j["open"]}">{j["open"]}</a>' if j["open"] else ""
        when = f'<p class="when">{e(j["when"])}</p>' if j["when"] else ""
        return (f'<article class="job {j["tone"]}"><header><h2>{e(j["name"])}</h2><p>{e(j["sub"])}</p>{when}</header>'
                f'<dl>{row(L["context"], e(j["context"]))}{row(L["did"], did)}{row(L["result"], e(j["result"]))}{row(L["tools"], e(j["tools"]))}{row(L["concepts"], links)}{row(L["open"], repo)}</dl></article>')

    table = lambda items: "<dl>" + "".join(row(a, e(b)) for a, b in items) + "</dl>"
    return frame(v, f'<div class="wrap artsec"><div class="intro"><h1>{e(d["title"])}</h1><p>{e(d["intro"])}</p></div></div>{"".join(job(j) for j in d["jobs"])}'
                    f'<section class="wrap tools"><h2>{e(d["skills_h"])}</h2>{table(d["skills"])}</section><section class="wrap tools"><h2>{e(d["edu_h"])}</h2>{table(d["edu"])}</section>')


RENDER = {"home": home, "articles": article_index, "article": article, "concepts": concepts, "career": career}


def head_of(v):
    """Title and description of a page."""
    if v.article:
        return v.article[v.lang]["title"], v.article[v.lang]["summary"]
    if v.kind == "career":
        return CAREER[v.lang]["title"] + ", Vitor Chavernue", CAREER[v.lang]["desc"]
    return {"home": (v.t["title"], v.t["desc"]), "articles": (v.t["art_h"] + ", Vitor Chavernue", v.t["art_p"]),
            "concepts": (v.t["con_h"] + ", Vitor Chavernue", v.t["con_p"])}[v.kind]


ICON = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><path fill='#74442a' d='M0 0h11v32H0z'/>"
        "<path fill='#d2d7dc' d='M11 0h10v32H11z'/><path fill='#f4b71e' d='M21 0h11v32H21z'/>"
        "<path fill='#14171c' d='M12.500 12.500h7v7h-7z'/></svg>")

def document(v, content, extra=""):
    title, desc = head_of(v)
    return f'''<!DOCTYPE html>
<html lang="{CODE[v.lang]}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
{extra or f'<meta name="description" content="{e(desc)}">'}
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{v.root}icon.svg" type="image/svg+xml">
<link rel="preload" href="{v.root}fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{v.root}style.css">
</head>
<body>
{content}
<script src="{v.root}site.js"></script>
</body>
</html>
'''


def seo(v):
    title, desc = head_of(v)
    url, twin = BASE + v.path, v.twin()
    by = {"@type": "Person", "name": "Vitor Chavernue", "url": BASE, "sameAs": [LINKEDIN, "https://github.com/vitorchavernue"]}
    data = {"@context": "https://schema.org", **by, "knowsAbout": ["Data engineering", "Data analysis", "Business intelligence", "Data for AI"]}
    if v.article:
        data = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": title, "description": desc, "datePublished": str(v.article[v.lang]["day"]),
                "inLanguage": CODE[v.lang], "url": url, "author": by}
    first = BASE + (v.path if v.lang == "pt" else twin.path)
    return f'''<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="{CODE[v.lang]}" href="{url}"><link rel="alternate" hreflang="{CODE[twin.lang]}" href="{BASE}{twin.path}"><link rel="alternate" hreflang="x-default" href="{first}">
<meta property="og:type" content="{"article" if v.article else "website"}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">
<link rel="alternate" type="application/rss+xml" title="{e(v.t["art_h"])}" href="{v.root}{PATHS["articles"][v.lang]}feed.xml">
<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'''


def assets(out):
    """Images and font already live in img/ and fonts/. Copies the style and the script next to the pages."""
    for f in sorted((out / "img").glob("*.webp")):
        SIZE[f.stem] = Image.open(f).size
    for f in ("style.css", "site.js"):
        shutil.copy(ROOT / f, out / f)
    (out / "icon.svg").write_text(ICON)


def views():
    kinds = [(k, None) for k in PATHS] + [("article", a) for a in articles()]
    return [View(k, lang, a) for k, a in kinds for lang in ("pt", "en")]


def feed(lang):
    t, base = T[lang], BASE + PATHS["articles"][lang]
    items = "".join(f'<item><title>{e(a["title"])}</title><link>{base}{a["slug"]}/</link><guid>{base}{a["slug"]}/</guid>'
                    f'<pubDate>{a["day"]:%a, %d %b %Y} 09:00:00 -0300</pubDate><description>{e(a["summary"])}</description></item>' for a in (p[lang] for p in articles()))
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{e(t["art_h"])}, Vitor Chavernue</title><link>{base}</link>'
            f'<description>{e(t["art_p"])}</description><language>{CODE[lang].lower()}</language>{items}</channel></rss>\n')


def build_site():
    out = ROOT.parent
    assets(out)
    for v in views():
        (out / v.path).mkdir(parents=True, exist_ok=True)
        (out / v.path / "index.html").write_text(document(v, RENDER[v.kind](v), seo(v)))
    for lang in ("pt", "en"):
        (out / PATHS["articles"][lang] / "feed.xml").write_text(feed(lang))
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                     + "".join(f"<url><loc>{BASE}{v.path}</loc></url>" for v in views()) + "</urlset>\n")
    (out / "404.html").write_text(
        '<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Página não encontrada</title><link rel="stylesheet" href="/style.css"></head><body><div class="wrap hero"><h1>Esta página não existe</h1>'
        '<div><p lang="en">This page does not exist.</p><div class="acts"><a class="btn main" href="/">Vitor Chavernue</a></div></div></div></body></html>\n')


if __name__ == "__main__":
    build_site()
