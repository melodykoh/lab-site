#!/usr/bin/env python3
"""Build the home page (index.html), sitemap.xml, robots.txt and llms.txt.

Usage: build_home.py <out_dir> <public_base_url> [--noindex]
  e.g. build_home.py ../preview-home https://lab.melodykoh.com/preview-home/ --noindex
       build_home.py <new-repo> https://melodykoh.com/
Content lives in this file and in two data files beside it:
  ground-truth-posts.json  (title, subtitle, date, url for each essay)
  appearances.json         (podcasts and talks)
"""
import html, json, os, sys, datetime, glob, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1]); BASE = sys.argv[2]; NOINDEX = "--noindex" in sys.argv
e = html.escape
posts = [p for p in json.load(open(os.path.join(HERE, "ground-truth-posts.json"))) if not p["url"].endswith("/start-here")]
talks = json.load(open(os.path.join(HERE, "appearances.json")))
M = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
def mon(d): y, m, _ = d.split("-"); return "%s %s" % (M[int(m)-1], y)

DESC = ("Melody Koh is a partner at NextView Ventures and the former head of product at Blue Apron. "
        "An investor who builds: she writes Ground Truth, essays on building products with AI, and ships her own software.")

PICKS = ["the-structural-divide", "the-build-vs-buy-reset", "the-judgment-layer", "single-player-mode", "the-context-gate",
         "who-captures-the-value", "the-memory-problem-isnt-retrieval", "show-me-your-mech", "the-four-relationships-with-ai"]
by_slug = {p["url"].rsplit("/", 1)[1]: p for p in posts}

SAME_AS = [
 "https://melodykoh.substack.com", "https://www.linkedin.com/in/melodykoh/", "https://x.com/melodykoh",
 "https://www.threads.com/@melodykoh", "https://github.com/melodykoh", "https://medium.com/@melodykoh",
 "https://nextview.vc/team/melody-koh/",
]

TILES = [
 dict(name="Hanzi Dojo", art=("icon", "assets/hanzi-dojo.png"), url="https://hanzi-dojo.vercel.app", link="Open the demo",
      text="A Mandarin practice app for kids, with three drills and dojo belts to earn. I built it so my kids learn the traditional characters I grew up with, a few minutes a day."),
 dict(name="臥龍傳, a Three Kingdoms game", art=("img", "assets/kongming.jpg"), url="https://kongming-ipad-game.vercel.app", link="Play it",
      text="A tactics game for iPad set in the Three Kingdoms, with the Chinese read aloud. I made it so reading practice comes inside a story my kids want to finish."),
 dict(name="The Mini Mint", art=("icon", "assets/mini-mint.png"), url=None, link="Private, for my family",
      text="A pretend bank and brokerage with play money. I built it so saving, interest and investing are things my kids do, not things I explain."),
 dict(name="Who trains the agent?", art=("word", "who trains the agent?"), url="https://lab.melodykoh.com/who-trains-the-agent/", link="Explore the map",
      text="An interactive map of AI agent products and who supplies the know-how behind each one. It goes with a Ground Truth essay, so readers can check the data themselves."),
 dict(name="Learning Loop", art=("word alt", "learning loop"), url="https://github.com/melodykoh/learning-loop-skill", link="See it on GitHub",
      text="An open-source skill for Claude Code that writes down what a working session taught me before the session ends. I built it because the lessons kept disappearing."),
 dict(name="The Automation Curve", art=("word sky", "automation curve"), url="https://github.com/melodykoh/automation-curve", link="See it on GitHub",
      text="A method for deciding how much of a recurring task to hand to AI: push for full automation, find where it breaks, walk back. It started with planning a ski trip."),
 dict(name="Content Machine", art=("word", "content machine"), url="https://github.com/melodykoh/content-machine", link="See it on GitHub",
      text="How I use Claude Code to turn working notes into a steady publishing rhythm. I shared it because people kept asking how the essays get made."),
 dict(name="Runway Rockets", art=("img", "assets/runway-rockets.jpg"), url=None, link="Private, for my family",
      text="A small storefront for handmade toy airplanes, each sold with its own build manual. I built it so a kid's designs could become a real, tiny business."),
 dict(name="Lego World", art=("word alt", "lego world"), url=None, link="Private, for my family",
      text="A catalog of my son's Lego creations with photos and notes. I built it so the builds outlive the moment they get taken apart."),
 dict(name="Homework planner", art=("word sky", "one week, one page"), url=None, link="Private, for my family",
      text="A printable one-page view of the week's homework with a finish line for each day. I made it to end the Sunday-night scramble."),
]

NV = "https://nextview.vc/blog/"
EARLIER = [
 ("Mar 2025", "Defensibility in the AI Era: What's Changed and What Hasn't", NV + "defensibility-in-the-ai-era-whats-changed-and-what-hasnt/"),
 ("Mar 2025", "The Untapped Potential of AI in Consumer Markets", NV + "the-untapped-potential-of-ai-in-consumer-markets/"),
 ("Jun 2020", "Be Like Water: A Guiding Principle for Consumer Product", "https://medium.com/startup-traction/be-like-water-a-guiding-principle-for-consumer-product-e86dfbff5c61"),
 ("Jul 2019", "Reflecting On Parenthood & Entrepreneurship", "https://medium.com/startup-traction/reflecting-on-parenthood-entrepreneurship-ccca24a54851"),
 ("Feb 2019", "Making Your First Analytics Hire", "https://medium.com/startup-traction/making-your-first-analytics-hire-86b9edcc6f88"),
 ("Jan 2019", "How to Build A Great Product Before Hiring Your First PM", "https://medium.com/startup-traction/how-to-build-a-great-product-before-hiring-your-first-pm-f5f98375355f"),
 ("Oct 2018", "If CAC is the New Rent, How Should You Operate Differently?", "https://medium.com/startup-traction/if-cac-is-the-new-rent-how-should-you-operate-differently-e9973dc76ea0"),
 ("Jun 2018", "Why Startups Should Care About Creating a “Winning” Product Experience", "https://medium.com/startup-traction/why-startups-should-care-about-creating-a-winning-product-experience-b228daf17f8d"),
 ("Apr 2018", "What I Learned Building a Hiring Machine at Blue Apron", "https://medium.com/startup-traction/what-i-learned-building-a-hiring-machine-at-blue-apron-6c7d6e346679"),
 ("Mar 2018", "Why Delight Matters: The Case for Building Thoughtful & Clever Product Experiences", "https://medium.com/startup-traction/why-delight-matters-the-case-for-building-thoughtful-clever-product-experiences-88ea13ead91f"),
 ("Jan 2018", "How to Think About Making Your First Product Hire", NV + "how-to-think-about-making-your-first-product-hire/"),
 ("Dec 2017", "The Build vs. Buy Hiring Framework", NV + "the-build-vs-buy-hiring-framework/"),
 ("Nov 2017", "What I Learned Helping Blue Apron Grow 25X in 3.5 Years", NV + "what-i-learned-helping-blue-apron-grow-25x-in-3-5-years/"),
]
INVEST = [
 ("2025", "Onboard AI", NV + "announcing-our-investment-in-onboard-ai/"),
 ("2023", "Prequel", NV + "why-we-invested-in-prequel-the-future-of-etl-and-data-sharing/"),
 ("2022", "HomePace", NV + "why-nextview-invested-in-homepace/"),
 ("2020", "Opus", NV + "why-we-invested-in-opus/"),
 ("2020", "Ten Little", NV + "our-investment-in-ten-little/"),
 ("2019", "Summer", NV + "meet-summer-our-portfolio-company-changing-the-student-loan-landscape/"),
 ("2018", "Properly", NV + "meet-our-newest-investment-properly/"),
]

BACKGROUND = json.load(open(os.path.join(HERE, "background.json")))

def essay(p, dated):
    t = '<time datetime="%s">%s</time>' % (p["date"], mon(p["date"])) if dated else ""
    return '<li>%s<a href="%s">%s</a><span class="sub">%s</span></li>' % (t, e(p["url"]), e(p["title"]), e(p["sub"] or ""))

def tile(t):
    kind, val = t["art"]
    if kind == "img": art = '<div class="tile-art"><img src="%s" alt="" loading="lazy"></div>' % val
    elif kind == "icon": art = '<div class="tile-art icon"><img src="%s" alt="" loading="lazy"></div>' % val
    else: art = '<div class="tile-art %s" aria-hidden="true">%s</div>' % (kind, e(val))
    link = '<a class="tile-link" href="%s">%s</a>' % (e(t["url"]), e(t["link"])) if t["url"] else '<span class="tile-link none">%s</span>' % e(t["link"])
    return '<li class="tile">%s<div class="tile-text"><h3>%s</h3><p>%s</p>%s</div></li>' % (art, e(t["name"]), e(t["text"]), link)

def row(when, what, url, note):
    w = '<a href="%s">%s</a>' % (e(url), e(what)) if url else e(what)
    return '<li><span class="when">%s</span><span class="what">%s</span><span class="note">%s</span></li>' % (e(when), w, e(note))

person = {
 "@context": "https://schema.org", "@type": "Person", "@id": "https://melodykoh.com/#melody",
 "name": "Melody Koh", "url": "https://melodykoh.com/", "image": BASE + "assets/melody-koh.jpg",
 "jobTitle": "Partner", "description": DESC,
 "worksFor": {"@type": "Organization", "name": "NextView Ventures", "url": "https://nextview.vc"},
 "alumniOf": [{"@type": "CollegeOrUniversity", "name": "Harvard Business School"},
              {"@type": "CollegeOrUniversity", "name": "University of Virginia, McIntire School of Commerce"}],
 "knowsAbout": ["Artificial intelligence products", "AI agents", "Product management", "Seed-stage venture capital", "Building software with coding agents"],
 "sameAs": SAME_AS,
}
blog = {"@context": "https://schema.org", "@type": "Blog", "name": "Ground Truth", "url": "https://melodykoh.substack.com",
        "author": {"@id": "https://melodykoh.com/#melody"},
        "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "description": p["sub"], "datePublished": p["date"], "url": p["url"]} for p in posts]}

page = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Melody Koh: investor who builds. Partner at NextView Ventures, writer of Ground Truth</title>
<meta name="description" content="{desc}">
{robots}<link rel="canonical" href="https://melodykoh.com/">
<meta property="og:type" content="profile">
<meta property="og:title" content="Melody Koh: investor who builds">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://melodykoh.com/">
<meta property="og:image" content="{base}assets/melody-koh.jpg">
<meta name="twitter:card" content="summary">
<meta name="twitter:creator" content="@melodykoh">
<link rel="me" href="https://x.com/melodykoh">
<link rel="me" href="https://www.threads.com/@melodykoh">
<link rel="me" href="https://github.com/melodykoh">
<link rel="alternate" type="application/rss+xml" title="Ground Truth" href="https://melodykoh.substack.com/feed">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..600;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css">
<script type="application/ld+json">{person}</script>
<script type="application/ld+json">{blog}</script>
</head>
<body>
<header class="mast">
<a class="mast-name" href="./">Melody Koh</a>
<nav aria-label="Sections"><a href="#writing">Writing</a><a href="#building">Building</a><a href="#investing">Investing</a><a href="#talks">Talks</a><a href="#background">Background</a><a href="#elsewhere">Elsewhere</a></nav>
</header>
<main class="wrap">

<section class="hero">
<h1>Investor who builds.</h1>
<div class="hero-intro">
<p>I'm Melody Koh, a partner at NextView Ventures, where I back founders at the seed stage and lead the firm's AI and data work. Before investing I was the first product hire at Blue Apron and led product, design and data science through 25x growth and its IPO.</p>
<p>These days I build software most days with AI coding agents, for my firm and for my family, and I write down what that teaches me in <a href="https://melodykoh.substack.com">Ground Truth</a>.</p>
</div>
<div class="hero-side">
<img class="portrait" src="assets/melody-koh.jpg" alt="Melody Koh" width="400" height="400">
<p><strong>Melody Koh</strong><br>Partner, NextView Ventures<br>New York</p>
</div>
</section>

<div class="tracks">
<div class="track"><h2>Invests</h2><ul>
<li>Partner at NextView Ventures, a seed-stage venture firm</li>
<li>Earlier: venture investor at Time Warner's strategic VC group</li>
<li>MBA with Distinction, Harvard Business School</li>
</ul></div>
<div class="track"><h2>Builds</h2><ul>
<li>First product hire at Blue Apron, then head of product through its IPO</li>
<li>Founder and CEO of a seed-funded wine subscription startup</li>
<li>Now: AI-assisted deal evaluation at NextView, and apps and games at home</li>
</ul></div>
</div>

<section class="section" id="writing">
<div class="section-head"><h2>Writing</h2><p class="section-lede">Ground Truth is where AI capability meets reality. One idea per essay, from building with these models every day.</p></div>
<div class="section-body">
<h3>A few to start with</h3>
<ul class="essays picks">
{picks}
</ul>
<p class="more"><a href="https://melodykoh.substack.com/p/start-here">Start here</a> for a reading order, or <a href="https://melodykoh.substack.com/subscribe">subscribe to Ground Truth</a>.</p>
<h3>Every essay, newest first</h3>
<ul class="essays all">
{all}
</ul>
<h3>Earlier writing</h3>
<p class="plain">Before Ground Truth I wrote about product, hiring and consumer startups for NextView. A selection, with <a href="https://nextview.vc/blog/author/melodykoh/">everything on the NextView blog</a>.</p>
<ul class="essays all">
{medium}
</ul>
<p class="more">Older still: <a href="archive/">my blog from 2011 to 2017</a>, written through business school, a startup and my first product jobs.</p>
</div>
</section>

<section class="section" id="building">
<div class="section-head"><h2>Building</h2><p class="section-lede">Things I've made with AI coding agents. Some are for work, most are for the people at my dinner table.</p></div>
<div class="section-body">
<ul class="tiles">
{tiles}
</ul>
</div>
</section>

<section class="section" id="investing">
<div class="section-head"><h2>Investing</h2><p class="section-lede">NextView investments I've written about, each linked to the post on why we invested.</p></div>
<div class="section-body">
<ul class="rows">
{invest}
</ul>
</div>
</section>

<section class="section" id="talks">
<div class="section-head"><h2>Talks and podcasts</h2><p class="section-lede">Conversations about investing, product and building with AI.</p></div>
<div class="section-body">
<ul class="rows">
{talks}
</ul>
</div>
</section>

<section class="section" id="background">
<div class="section-head"><h2>Background</h2></div>
<div class="section-body">
<ul class="rows">
{background}
</ul>
{extra}
</div>
</section>

</main>
<footer class="foot" id="elsewhere"><div class="wrap">
<ul>
<li><a rel="me" href="https://melodykoh.substack.com">Ground Truth on Substack</a></li>
<li><a rel="me" href="https://www.linkedin.com/in/melodykoh/">LinkedIn</a></li>
<li><a rel="me" href="https://x.com/melodykoh">X</a></li>
<li><a rel="me" href="https://www.threads.com/@melodykoh">Threads</a></li>
<li><a rel="me" href="https://github.com/melodykoh">GitHub</a></li>
<li><a href="https://nextview.vc/team/melody-koh/">NextView</a></li>
</ul>
<p>The best way to reach me is a message on LinkedIn or X.</p>
</div></footer>
</body>
</html>
"""
out = page.format(
    desc=e(DESC), base=BASE, robots='<meta name="robots" content="noindex, nofollow">\n' if NOINDEX else "",
    person=json.dumps(person, ensure_ascii=False), blog=json.dumps(blog, ensure_ascii=False),
    picks="\n".join(essay(by_slug[s], False) for s in PICKS),
    all="\n".join(essay(p, True) for p in posts),
    medium="\n".join('<li><time>%s</time><a href="%s">%s</a></li>' % (d, e(u), e(t)) for d, t, u in EARLIER),
    invest="\n".join(row(d, t, u, "") for d, t, u in INVEST),
    tiles="\n".join(tile(t) for t in TILES),
    talks="\n".join(row(t["when"], t["what"], t.get("url"), t["where"]) for t in talks),
    background="\n".join(row(b["when"], b["what"], b.get("url"), b["note"]) for b in BACKGROUND["rows"]),
    extra="".join('<p class="plain">%s</p>' % x for x in BACKGROUND.get("extra", [])),
)
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(out)

# llms.txt: a plain-text summary for AI assistants (see README for how much this is actually read)
L = ["# Melody Koh", "", "> " + DESC, "",
     "Melody Koh is a partner at NextView Ventures (seed-stage venture capital, New York). She was the first product hire at Blue Apron and led product, design and data science through its IPO. She writes Ground Truth, a publication on building products with AI, and builds her own software with AI coding agents.", "",
     "## Ground Truth essays", ""]
L += ["- [%s](%s): %s" % (p["title"], p["url"], p["sub"] or "") for p in posts]
L += ["", "## Things she has built", ""] + ["- %s: %s%s" % (t["name"], t["text"], " " + t["url"] if t["url"] else "") for t in TILES]
L += ["", "## Talks and podcasts", ""] + ["- %s, %s (%s)%s" % (t["what"], t["where"], t["when"], " " + t["url"] if t.get("url") else "") for t in talks]
L += ["", "## NextView investments she has written about", ""] + ["- %s (%s): %s" % (t, d, u) for d, t, u in INVEST]
L += ["", "## Profiles", ""] + ["- " + u for u in SAME_AS]
open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")

if not NOINDEX:
    today = datetime.date.today().isoformat()
    urls = [BASE, BASE + "archive/"] + sorted(BASE + os.path.relpath(os.path.dirname(f), OUT) + "/" for f in glob.glob(os.path.join(OUT, "post", "*", "*", "index.html")))
    open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join("  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (u, today) for u in urls) + "</urlset>\n")
    open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % BASE)
print("built", os.path.join(OUT, "index.html"), len(out), "bytes;", len(posts), "essays;", len(TILES), "tiles;", len(talks), "talks")
