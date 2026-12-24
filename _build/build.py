"""Builds the Adsense Files hub and the database pages from _build/template.html.
Run from the repo root: python3 _build/build.py"""
import json, os, html

BASE = "https://adsense.benjaminspider.com"
T = open("_build/template.html", encoding="utf-8").read()
HEAD = ('<link rel="stylesheet" href="/assets/db.css?v=3">\n'
        '<script src="/assets/db.js?v=1" defer></script>\n')


COFFEE = ('<div class="coffee" style="text-align:center;margin:32px 0 8px;">'
          '<a href="https://paypal.me/Benspider" target="_blank" rel="nofollow noopener" style="display:inline-block;background:#ffce3a;color:#2b2114;padding:12px 20px;border-radius:10px;font-weight:700;font-size:15px;text-decoration:none;box-shadow:0 2px 5px rgba(0,0,0,0.15);">&#9749; Buy me a coffee</a>'
          '<div style="font-size:13px;color:#777;margin-top:8px;line-height:1.45;">Enjoying the blog? Leave a tip via PayPal &mdash; thank you!</div></div>')

def count(path):
    return len(json.load(open(path, encoding="utf-8")))


def page(slug, title, desc, body, files_current=False, db=False):
    url = f"{BASE}/{slug}/" if slug else f"{BASE}/"
    art = (f'<article class="page type-page status-publish"><div class="inside-article">'
           f'<header class="entry-header"><h1 class="entry-title" itemprop="headline">{html.escape(title)}</h1></header>'
           f'<div class="entry-content" itemprop="text">{body}</div></div></article>')
    s = (T.replace("{{TITLE}}", html.escape(title)).replace("{{DESC}}", html.escape(desc, quote=True))
          .replace("{{URL}}", url).replace("{{ARTICLE}}", art).replace("{{HEAD}}", HEAD if db else "")
          .replace("{{FILES_CUR}}", " current-menu-item page_item current_page_item" if files_current else "")
          .replace("{{FILES_ARIA}}", ' aria-current="page"' if files_current else ""))
    out = f"{slug}/index.html" if slug else "index.html"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w", encoding="utf-8").write(s)


def table(src, cols):
    return f'<div class="adb" data-src="/data/{src}" data-cols=\'{json.dumps(cols)}\'></div>'


DBS = [
    dict(slug="blocked-ads", title="Blocked Ads", data="blocked-ads.json",
         cols=[["d", "Domain"], ["y", "Reason"], ["a", "Ad account"], ["v", "Advertiser"], ["g", "Categories"],
               ["r", "Review"], ["c", "Creative ID"]],
         text="Every ad I have blocked in the AdSense Ad review center, one row per ad. Each row shows why it was blocked, the domain the ad "
              "sent readers to, the Google Ads account that ran it, the advertiser Google detected, the ad's categories, "
              "and the review it was blocked in. "
              "The creative ID is Google's ID for the ad itself.",
         blurb="Every ad I have blocked from the Ad review center, with the domain, ad account, advertiser, categories, "
               "the review it was blocked in, and Google's creative ID."),
    dict(slug="repeat-offenders", title="Repeat Offenders", data="repeat-offenders.json",
         cols=[["v", "Advertiser"], ["y", "Why blocked"], ["g", "Top categories"], ["fit", "Categories fit the ads"], ["cu", "Categories used"], ["cm", "Category mixes"], ["n", "Ad accounts"], ["d", "Domains"], ["b", "Blocked ads"], ["f", "First found"], ["l", "Last found"], ["s", "Status"]],
         text="Advertisers that keep coming back. Google detects the advertiser behind each ad, and these advertisers "
              "have had junk ads blocked under 10 or more different Google Ads accounts, or across 3 or more domains. "
              "When one account is banned, the same advertiser often returns with a new account or a new domain. "
              "Why blocked is the kind of junk its ads led to. Top categories are the ones Google filed its ads under most often. "
              "Categories fit the ads says whether those categories match where the ads actually led: a fake search page "
              "filed under Apparel or a dating site filed under News does not fit. Categories used is how many different "
              "categories its ads were filed under. Category mixes is how many different sets of categories its ad accounts "
              "used. High numbers mean the advertiser keeps relabeling itself, which is how it gets past category blocks. "
              "First found and last found are the reviews where its ads were first and most recently blocked. "
              "An advertiser with no new blocked ads for over a month is marked Archived but stays on the list. "
              "The counts come from my Blocked Ads database.",
         blurb="Advertisers whose junk ads came back under 10 or more Google Ads accounts or 3 or more domains, with when each was first and last found."),
    dict(slug="banned-accounts", title="Banned Ad Accounts", data="banned-accounts.json",
         cols=[["n", "Ad account"], ["d", "Domain"], ["b", "Banned in review"]],
         text="Google Ads accounts I have banned outright. An account is banned once it shows two or more junk ads. "
              "A ban blocks every ad from that account, including ads still waiting for review, so nothing from it is "
              "left running. The domain is one the account's junk ads sent readers to.",
         blurb="Google Ads accounts banned after showing two or more junk ads. A ban blocks every ad from the account."),
    dict(slug="blocked-domains", title="Blocked Domains", data="blocked-domains.json",
         cols=[["d", "Domain"], ["r", "Registered"], ["e", "Expires"]],
         text="Domains on my AdSense blocked advertiser URL list. A whole domain gets blocked when the same junk domain "
              "turns up under more than one ad account. AdSense allows only 500 entries on this list, so I track when "
              "each domain was registered and when it expires, taken from public domain records. Junk domains are often "
              "left to lapse, and a lapsed domain can come off the list to make room.",
         blurb="Domains on my blocked advertiser URL list, with registration and expiry dates from public domain records."),
    dict(slug="unblockable-domains", title="Domains AdSense Won't Block", data="unblockable-domains.json",
         cols=[["d", "Domain"], ["w", "Why AdSense refused"], ["t", "Date refused"]],
         text="Domains AdSense refused to add to my blocked URL list, with the reason AdSense gave. These are shared "
              "hosting platforms where anyone can put up a site. Junk ads sent through them have to be blocked one ad or "
              "one ad account at a time instead.",
         blurb="Hosting platform domains AdSense refused to let me block, and the reason it gave."),
    dict(slug="unblockable-advertisers", title="Advertisers AdSense Won't Block", data="unblockable-advertisers.json",
         cols=[["v", "Advertiser"], ["a", "Ad account"], ["d", "Domain"], ["y", "What its ads are"], ["b", "Banned in review"],
               ["n", "Ads blocked since the ban"], ["s", "Came back in reviews"], ["l", "Last found"]],
         text="Advertisers whose Google Ads account I banned, and the Ad review center still shows as banned, but whose new ads "
              "keep showing up for review anyway. The ban is in place and is not stopping them, so every new ad has to be "
              "found and blocked one at a time. Ads blocked since the ban counts the ads blocked in later reviews. "
              "Came back in reviews lists the reviews where its new ads turned up. The counts come from my Blocked Ads database.",
         blurb="Advertisers still sending ads after their ad account was banned, while the ban still shows as in place."),
    dict(slug="authorized-buyers", title="Blocked Authorized Buyers", data="authorized-buyers.json",
         cols=[["n", "Authorized Buyer"]],
         text="Authorized Buyers blocked from bidding on my ad space. Authorized Buyers are ad networks, trading desks "
              "and demand side platforms that bid for ad space through Google. Some buyers are listed by region, so one "
              "company can appear more than once.",
         blurb="Ad networks and demand side platforms blocked from bidding on my ad space."),
]

items = []
for d in DBS:
    n = count("data/" + d["data"])
    body = f"<p>{html.escape(d['text'])}</p>" + table(d["data"], d["cols"])
    page(d["slug"], d["title"], d["blurb"], body, db=True)
    items.append(f'<dt><a href="/{d["slug"]}/">{html.escape(d["title"])}</a> ({n:,})</dt><dd>{html.escape(d["blurb"])}</dd>')

hub = ("<p>The databases behind my AdSense work. Each one is searchable, and you can sort any column by clicking its heading.</p>"
       '<dl class="adb-files">' + "".join(items) + "</dl>")
page("adsense-files", "Adsense Files", "Links to Benjamin Spider's AdSense databases.", hub, files_current=True, db=True)
print("built", len(DBS) + 1, "pages")


# ---- Blog posts, home feed, category and tag pages ----
import re, datetime

def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

def nice(d):
    x = datetime.date.fromisoformat(d)
    return f"{x.strftime('%B')} {x.day}, {x.year}"

def write(slug, title, desc, article, head=""):
    url = f"{BASE}/{slug}/" if slug else f"{BASE}/"
    s = (T.replace("{{TITLE}}", html.escape(title)).replace("{{DESC}}", html.escape(desc, quote=True))
          .replace("{{URL}}", url).replace("{{ARTICLE}}", article).replace("{{HEAD}}", head)
          .replace("{{FILES_CUR}}", "").replace("{{FILES_ARIA}}", ""))
    out = f"{slug}/index.html" if slug else "index.html"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w", encoding="utf-8").write(s)

POSTS = sorted(json.load(open("data/posts.json", encoding="utf-8")), key=lambda p: p["date"], reverse=True)

def catlink(p):
    return f'<a href="/category/{slugify(p["category"])}/">{html.escape(p["category"])}</a>'

def taglinks(p):
    return ", ".join(f'<a href="/tag/{slugify(t)}/" rel="tag">{html.escape(t)}</a>' for t in p["tags"])

for p in POSTS:
    url = f"{BASE}/{p['slug']}/"
    body = open(f"_build/posts/{p['slug']}.html", encoding="utf-8").read()
    meta = (f'<div class="entry-meta">Published: <time datetime="{p["date"]}">{nice(p["date"])}</time>'
            f' · Category: {catlink(p)}</div>')
    art = (f'<article class="post type-post status-publish"><div class="inside-article">'
           f'<div class="featured-image page-header-image-single" style="margin-bottom:1em"><img src="/{p["slug"]}/{p["og"]}" alt="{html.escape(p["alt"], quote=True)}" width="1200" height="629" style="width:100%;height:auto"/></div>'
           f'<header class="entry-header">'
           f'<h1 class="entry-title" itemprop="headline">{html.escape(p["title"])}</h1>{meta}</header>'
           f'<div class="entry-content" itemprop="text">{body}{COFFEE}</div>'
           f'<footer class="entry-meta"><span class="tags-links">Tags: {taglinks(p)}</span></footer></div></article>')
    img = url + p["og"]
    alt = html.escape(p["alt"], quote=True)
    head = (f'<meta property="og:type" content="article"/>\n<meta property="og:image" content="{img}"/>\n'
            f'<meta property="og:image:width" content="1200"/>\n<meta property="og:image:height" content="629"/>\n'
            f'<meta property="og:image:alt" content="{alt}"/>\n<meta property="article:published_time" content="{p["date"]}"/>\n'
            f'<meta property="article:section" content="{html.escape(p["category"], quote=True)}"/>\n'
            + "".join(f'<meta property="article:tag" content="{html.escape(t, quote=True)}"/>\n' for t in p["tags"])
            + f'<meta name="twitter:card" content="summary_large_image"/>\n<meta name="twitter:image" content="{img}"/>\n'
            f'<meta name="twitter:image:alt" content="{alt}"/>\n')
    write(p["slug"], p["title"], p["desc"], art, head)

def feed(ps):
    return "".join(f'<div class="post-summary" style="margin-bottom:1.5em"><a href="/{p["slug"]}/"><img src="/{p["slug"]}/{p["og"]}" alt="{html.escape(p["alt"], quote=True)}" width="1200" height="629" style="width:100%;height:auto;margin-bottom:8px"/></a><h2 class="entry-title" style="margin-bottom:4px">'
                   f'<a href="/{p["slug"]}/">{html.escape(p["title"])}</a></h2>'
                   f'<div class="entry-meta" style="font-size:16px">{nice(p["date"])} · {catlink(p)}</div>'
                   f'<p>{html.escape(p["excerpt"])}</p></div>' for p in ps)

def listpage(slug, title, desc, intro, ps):
    art = (f'<article class="page type-page status-publish"><div class="inside-article"><header class="entry-header">'
           f'<h1 class="entry-title" itemprop="headline">{html.escape(title)}</h1></header>'
           f'<div class="entry-content" itemprop="text">{intro}{feed(ps)}</div></div></article>')
    write(slug, title, desc, art)

listpage("", "AdSense Blog", "Benjamin Spider's AdSense blog: daily reviews of the junk ads he blocks and the accounts he bans.",
         "", POSTS)
cats = {}
tags = {}
for p in POSTS:
    cats.setdefault(p["category"], []).append(p)
    for t in p["tags"]:
        tags.setdefault(t, []).append(p)
for c, ps in cats.items():
    listpage(f"category/{slugify(c)}", c, f"Posts in {c}.", "", ps)
for t, ps in tags.items():
    listpage(f"tag/{slugify(t)}", f"Tag: {t}", f"Posts tagged {t}.", "", ps)
print("built", len(POSTS), "posts,", len(cats), "categories,", len(tags), "tags")

# ---- sitemap.xml and robots.txt ----
urls = [("", POSTS[0]["date"] if POSTS else None), ("adsense-files", None)] + [(d["slug"], None) for d in DBS]
urls += [(p["slug"], p["date"]) for p in POSTS]
urls += [(f"category/{slugify(c)}", None) for c in cats] + [(f"tag/{slugify(t)}", None) for t in tags]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u, d in urls:
    sm.append(f"<url><loc>{BASE}/{u + '/' if u else ''}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>")
sm.append("</urlset>")
open("sitemap.xml", "w", encoding="utf-8").write("\n".join(sm) + "\n")
open("robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
print("sitemap", len(urls), "urls")
