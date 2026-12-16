"""Builds the Adsense Files hub and the database pages from _build/template.html.
Run from the repo root: python3 _build/build.py"""
import json, os, html

BASE = "https://adsense.benjaminspider.com"
T = open("_build/template.html", encoding="utf-8").read()
HEAD = ('<link rel="stylesheet" href="/assets/db.css?v=3">\n'
        '<script src="/assets/db.js?v=1" defer></script>\n')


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
