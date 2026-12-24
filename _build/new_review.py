"""Makes a Daily Adsense Review post from a small JSON file.
Run from the repo root:  python3 _build/new_review.py _build/reviews/2026-12-16.json
Then:  python3 _build/build.py
"""
import json, sys, os, html, datetime
from PIL import Image, ImageOps

r = json.load(open(sys.argv[1], encoding="utf-8"))
d = datetime.date.fromisoformat(r["date"])
nice = f"{d.strftime('%B')} {d.day}, {d.year}"
slug = f"adsense-review-{d.strftime('%B').lower()}-{d.day}-{d.year}"
title = f"AdSense Review: {nice}"

def n(x): return f"{x:,}"
def pl(x, w): return f"{n(x)} {w}" + ("" if x == 1 else "s")

# --- What was done ---
done = [
    f"Reviewed the top 1,000 unreviewed ads in Prioritized for review and the top 1,000 in Most impressions. "
    f"Blocked {n(r['review_blocked'])} junk ads and marked the rest as reviewed.",
    r.get("search_text") or (
    f"Searched {n(r['searched'])} advertisers: the {n(r['ro_listed'])} on my Repeat Offenders list and "
    f"{n(r['searched'] - r['ro_listed'])} more I keep finding. Checked both unreviewed and allowed ads. "
    f"Blocked {n(r['search_blocked'])} ads."),
]
if r.get("banned"):
    done.append(r.get("banned_text") or f"Banned {pl(r['banned'], 'ad account')} that showed two or more junk ads.")
done += r.get("extra_done", [])
total = r["review_blocked"] + r["search_blocked"] + r.get("other_blocked", 0)
done.append(f"Blocked {n(total)} ads in total. Each one is in my Blocked Ads database with the date and the reason it was blocked.")
body = "<h2>What was done</h2><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in done) + "</ul>"

# --- New repeat offenders (counts come from the Repeat Offenders database) ---
ro = {x["v"]: x for x in json.load(open("data/repeat-offenders.json", encoding="utf-8"))}
new = r.get("new_repeat_offenders", [])
body += "<h2>New repeat offenders</h2>"
if new:
    body += (f"<p>{n(len(new))} advertiser{'s' if len(new) != 1 else ''} reached 10 or more ad accounts or 3 or more domains "
             f"and {'were' if len(new) != 1 else 'was'} added to Repeat Offenders:</p><ul>")
    for v in new:
        x = ro[v]
        body += (f"<li><strong>{html.escape(v)}</strong>: {html.escape(x['y'])} "
                 f"({pl(x['n'], 'ad account')}, {pl(x['d'], 'domain')})</li>")
    body += "</ul>"
else:
    body += "<p>No new repeat offenders in this review.</p>"

# --- Of note (left out when there is nothing) ---
notes = r.get("notes", [])
if notes:
    body += "<h2>Of note</h2><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in notes) + "</ul>"

# --- Added to the databases (only ones that changed) ---
DB = [("blocked-ads", "Blocked Ads"), ("repeat-offenders", "Repeat Offenders"), ("banned-accounts", "Banned Ad Accounts"),
      ("blocked-domains", "Blocked Domains"), ("unblockable-domains", "Domains AdSense Won't Block"),
      ("unblockable-advertisers", "Advertisers AdSense Won't Block"),
      ("authorized-buyers", "Blocked Authorized Buyers")]
items = []
for s, name in DB:
    add = r.get("added", {}).get(s, 0)
    if add:
        tot = len(json.load(open(f"data/{s}.json", encoding="utf-8")))
        items.append(f'<li><a href="/{s}/">{html.escape(name)}</a>: {n(add)} added ({n(tot)} total)</li>')
if items:
    body += "<h2>Added to the databases</h2><ul>" + "".join(items) + "</ul>"
open(f"_build/posts/{slug}.html", "w", encoding="utf-8").write(body)

# --- OG image: Prioritized for review screenshot + red stamp, bottom right ---
os.makedirs(slug, exist_ok=True)
og = Image.open(r["screenshot"]).convert("RGBA")
if og.size != (1200, 629):
    w, h = og.size; ch = int(w * 629 / 1200)
    if ch <= h: og = og.crop((0, 0, w, ch))
    og = og.resize((1200, 629), Image.LANCZOS)
st = Image.open("_build/stamp.png").convert("RGBA")
red = ImageOps.colorize(ImageOps.grayscale(st), black=(210, 0, 0), white=(255, 255, 255)).convert("RGBA")
red = red.resize((600, round(red.height * 600 / red.width)), Image.LANCZOS).rotate(12, expand=True, resample=Image.BICUBIC)
og.alpha_composite(red, (og.width - red.width - 20, og.height - red.height - 20))
og.convert("RGB").save(f"{slug}/og.jpg", quality=88)

# --- Post record ---
excerpt = r.get("excerpt") or (f"{n(total)} junk ads blocked, {pl(r.get('banned', 0), 'ad account')} banned, and "
                               f"{n(len(new)) if new else 'no'} new repeat offender{'s' if len(new) != 1 else ''} found in this review.")
post = {"slug": slug, "title": title, "date": r["date"], "category": "Daily Adsense Review",
        "tags": r.get("tags", ["AdSense", "Google", "Publishers", "Ad Review Center", "Junk Ads", "Scam Ads", "Repeat Offenders", "Banned Ad Accounts"]),
        "excerpt": excerpt,
        "desc": f"What I blocked and banned in my {nice} AdSense review, and the new repeat offenders it turned up.",
        "og": "og.jpg", "alt": "The AdSense Ad review center sorted by Prioritized for review, stamped Review in Progress."}
P = [p for p in json.load(open("data/posts.json", encoding="utf-8")) if p["slug"] != slug] + [post]
json.dump(P, open("data/posts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(slug)
print("Social post:\n" + f"{title}\n\n{excerpt}\n\nhttps://adsense.benjaminspider.com/{slug}/")
