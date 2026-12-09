#!/usr/bin/env python3
"""Rebuild the 2011-2017 Tumblr posts as static pages.

Reads the Tumblr pages saved on Dec 9 2026 (kept outside this repository) and
writes one page per post at post/<id>/<slug>/index.html, the same path Tumblr
used, so old links keep working once the main domain points here. Also writes
archive/index.html. Text that Melody reblogged from other people is not copied:
those pages keep her own comment and link to the original.

Usage: build_archive.py <saved_tumblr_pages_dir> <out_dir>
"""
import html, os, re, sys, urllib.request, hashlib
from email.utils import parsedate_to_datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(sys.argv[1])   # folder of saved Tumblr pages: <id>.html, urls.txt, rss.xml
OUT = os.path.abspath(sys.argv[2])
rss = open(os.path.join(SRC, "rss.xml"), encoding="utf-8").read()
DATES = {}
for item in re.findall(r"<item>(.*?)</item>", rss, re.S):
    DATES[re.search(r"<link>(.*?)</link>", item).group(1).split("/")[4]] = parsedate_to_datetime(re.search(r"<pubDate>(.*?)</pubDate>", item).group(1))

def text_of(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()

def localise_images(body, depth):
    def repl(m):
        src = m.group(1)
        ext = os.path.splitext(src.split("?")[0])[1] or ".jpg"
        if ext == ".pnj": ext = ".png"
        name = hashlib.sha1(src.encode()).hexdigest()[:12] + ext
        dest = os.path.join(OUT, "assets", "archive", name)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if not os.path.exists(dest):
            try:
                req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
                open(dest, "wb").write(urllib.request.urlopen(req, timeout=30).read())
            except Exception as e:
                print("  image failed:", src, e); return m.group(0)
        return '<img src="%sassets/archive/%s" alt="" loading="lazy">' % ("../" * depth, name)
    return re.sub(r'<img[^>]*?src="([^"]+)"[^>]*>', repl, body)

def clean(body):
    body = re.sub(r"<(script|style|iframe)[^>]*>.*?</\1>", "", body, flags=re.S)
    body = re.sub(r'\s(class|style|data-[a-z-]+|width|height|target)="[^"]*"', "", body)
    body = re.sub(r"<figure>\s*", "<figure>", body)
    return body.strip()

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Melody Koh</title>
<meta name="description" content="{desc}">
{robots}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..600;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/site.css">
</head>
<body class="archive">
<header class="mast"><a class="mast-name" href="{root}">Melody Koh</a><nav><a href="{root}archive/">Archive 2011&ndash;2017</a></nav></header>
<main class="post">
<p class="post-date"><time datetime="{iso}">{nice}</time> &middot; from my old blog</p>
<h1>{title}</h1>
{note}
<div class="post-body">
{body}
</div>
<p class="post-foot">I now write <a href="https://melodykoh.substack.com">Ground Truth</a>, on building with AI. <a href="{root}">More about me</a>.</p>
</main>
</body>
</html>
"""

posts = []
for link in open(os.path.join(SRC, "urls.txt")).read().split():
    parts = link.split("/")
    pid, slug = parts[4], parts[5]
    dt = DATES[pid]
    page = open(os.path.join(SRC, pid + ".html"), encoding="utf-8", errors="ignore").read()
    i = page.index('<div class="post">')
    ends = [x for x in (page.find('<div id="notes">', i), page.find('<div class="meta bar"', i), page.find('<div id="disqus_thread"', i)) if x > 0]
    seg = page[i:min(ends)]
    h1 = re.search(r"<h1>(.*?)</h1>", seg, re.S)
    title = text_of(h1.group(1)) if h1 else ""
    h1link = re.search(r'<h1><a href="([^"]+)"', seg)
    c = seg.find('<div class="content">')
    if c > 0:
        lead = "".join(re.findall(r"<img[^>]*>", seg[:c]))   # photo posts keep the photo above the caption
        body = lead + seg[c + len('<div class="content">'):]
    else:
        body = seg[seg.index(">", seg.index('class="postbody')) + 1:]
        if h1: body = body.replace(h1.group(0), "")
    body = re.sub(r"(\s*</div>)+\s*$", "", body.strip())
    reblog = "tumblr_blog" in body
    note = ""
    if reblog:
        src = re.search(r'<a[^>]*class="tumblr_blog"[^>]*href="([^"]+)"', body) or re.search(r'<a[^>]*href="([^"]+)"', body)
        own = re.sub(r'<p><a[^>]*class="tumblr_blog".*?</blockquote>', "", body, flags=re.S)
        own = re.sub(r"<blockquote>.*?</blockquote>", "", own, flags=re.S)
        own = re.sub(r"<figure.*?</figure>|<img[^>]*>", "", own, flags=re.S)
        body = own if text_of(own) else ""
        if src:
            note = '<p class="post-note">I shared this from someone else. <a href="%s" rel="noopener">Read the original</a>.</p>' % html.escape(src.group(1))
    elif h1link and "melodykoh.com" not in h1link.group(1):
        note = '<p class="post-note">A link I shared: <a href="%s" rel="noopener">%s</a>.</p>' % (html.escape(h1link.group(1)), html.escape(title))
    if not title or title.lower().startswith("photo") :
        title = (text_of(body)[:70].rsplit(" ", 1)[0] + "…") if text_of(body) else "Untitled"
    title = text_of(title)
    body = localise_images(clean(body), 3)
    desc = html.escape(text_of(body)[:155])
    posts.append(dict(pid=pid, slug=slug, dt=dt, title=title, reblog=reblog, words=len(text_of(body).split())))
    d = os.path.join(OUT, "post", pid, slug)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(PAGE.format(
        title=html.escape(title), desc=desc, root="../../../", iso=dt.date().isoformat(),
        nice=dt.strftime("%B %-d, %Y"), note=note, body=body,
        robots=open(os.path.join(HERE, "robots-meta.txt")).read() if os.path.exists(os.path.join(HERE, "robots-meta.txt")) else ""))

# The old blog also answered /post/<id> without the title part; send those to the full address.
for p in posts:
    open(os.path.join(OUT, "post", p["pid"], "index.html"), "w", encoding="utf-8").write(
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>%s | Melody Koh</title><meta name="robots" content="noindex"><link rel="canonical" href="%s/"><meta http-equiv="refresh" content="0; url=%s/"></head><body><p><a href="%s/">%s</a></p></body></html>\n'
        % (html.escape(p["title"]), p["slug"], p["slug"], p["slug"], html.escape(p["title"])))

rows = "\n".join('<li><time datetime="%s">%s</time><a href="../post/%s/%s/">%s</a></li>' % (
    p["dt"].date().isoformat(), p["dt"].strftime("%b %Y"), p["pid"], p["slug"], html.escape(p["title"])) for p in posts)
open(os.path.join(OUT, "archive", "index.html") if os.makedirs(os.path.join(OUT, "archive"), exist_ok=True) is None else "", "w", encoding="utf-8").write(
    PAGE.format(title="Archive, 2011&ndash;2017", desc="Posts from my old blog, written while I was at Harvard Business School, starting a company, and working in product.",
                root="../", iso="2017-10-11", nice="2011 to 2017", note='<p class="post-note">Posts from my old blog: business school, a wine startup, and my first product jobs. Kept as written.</p>',
                body='<ul class="archive-list">\n%s\n</ul>' % rows,
                robots=open(os.path.join(HERE, "robots-meta.txt")).read() if os.path.exists(os.path.join(HERE, "robots-meta.txt")) else ""))
for p in posts: print(p["dt"].date(), "reblog" if p["reblog"] else "own   ", p["words"], p["title"][:60])
print(len(posts), "posts written to", OUT)
