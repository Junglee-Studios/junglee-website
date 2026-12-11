#!/usr/bin/env python3
"""Build the Articles section from the Markdown drafts in articles/_src/.

  python3 scripts/build-articles.py            # publishable articles only
  python3 scripts/build-articles.py --preview  # also build drafts that still have [VERIFY] notes (marked as drafts)
  python3 scripts/build-partials.py            # then stamp the header and footer

Source files live in articles/_src/creators/ and articles/_src/brands/. Each one starts with:
  # Title
  **Search description (max 155 characters):** ...
  **Short answer:** ...
Lines right under the title:  Status: approved   (required to publish; set only after JT approves the article)
                               Date: 2026-12-15   and   Author: Name   (optional)
Everything from "## For JT to verify" down is never published.
An article is published only when it has "Status: approved" AND no [VERIFY ...] note left. --preview builds everything else as hidden drafts.
"""
import html, json, pathlib, re, sys, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "articles" / "_src"
OUT = ROOT / "articles"
PREVIEW = "--preview" in sys.argv
AUD = {"creators": ("For creators", "creator", "/creator-academy", "Junglee Creator Academy"),
       "brands": ("For brands", "brand", "/brand-academy", "Junglee Brand Academy")}
AUTHOR = "Jatin \"JT\" Patel"
AUTHOR_LINE = "Founder of Junglee Studios, former TikTok Shop Category Leader"

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\[VERIFY[^\]]*\]", lambda m: '<mark class="verify">' + m.group(0) + "</mark>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w/\"=])((?:https://)?jungleestudios\.com/[a-z-]+)", lambda m: '<a href="https://%s">%s</a>' % (m.group(1).replace("https://", ""), m.group(1)), t)
    return t

def md(body):
    out, i, lines = [], 0, body.split("\n")
    while i < len(lines):
        l = lines[i].rstrip()
        if not l.strip(): i += 1; continue
        if l.startswith("### "): out.append("<h3>%s</h3>" % inline(l[4:])); i += 1; continue
        if l.startswith("## "): out.append("<h2>%s</h2>" % inline(l[3:])); i += 1; continue
        m = re.match(r"^(\d+)\.\s+(.*)", l)
        if m or re.match(r"^[-*]\s+", l):
            tag = "ol" if m else "ul"; items = []
            while i < len(lines) and (re.match(r"^\d+\.\s+", lines[i]) if tag == "ol" else re.match(r"^[-*]\s+", lines[i])):
                items.append("<li>%s</li>" % inline(re.sub(r"^(\d+\.|[-*])\s+", "", lines[i].rstrip()))); i += 1
            out.append("<%s>%s</%s>" % (tag, "".join(items), tag)); continue
        para = [l]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\d+\.\s|[-*]\s)", lines[i]): para.append(lines[i].rstrip()); i += 1
        out.append("<p>%s</p>" % inline(" ".join(para)))
    return "\n      ".join(out)

def parse(path, aud):
    raw = path.read_text()
    cut = raw.find("## For JT to verify")
    text = raw[:cut] if cut >= 0 else raw
    title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
    desc = re.search(r"^\*\*Search description[^:]*:\*\*\s*(.+)$", text, re.M)
    short = re.search(r"^\*\*Short answer:\*\*\s*(.+)$", text, re.M)
    date = re.search(r"^Date:\s*(\d{4}-\d{2}-\d{2})\s*$", text, re.M)
    author = re.search(r"^Author:\s*(.+)$", text, re.M)
    body = text
    approved = bool(re.search(r"^Status:\s*approved\s*$", text, re.M | re.I))
    for pat in (r"^# .+$", r"^\*\*Search description[^:]*:\*\*.*$", r"^\*\*Short answer:\*\*.*$", r"^Date:.*$", r"^Author:.*$", r"^Status:.*$"):
        body = re.sub(pat, "", body, count=1, flags=re.M)
    slug = re.sub(r"^\d+-", "", path.stem)
    return dict(aud=aud, slug=slug, title=title, desc=(desc.group(1).strip() if desc else "")[:158], short=short.group(1).strip() if short else "",
                body=body.strip(), date=date.group(1) if date else datetime.date.fromtimestamp(path.stat().st_mtime).isoformat(),
                author=author.group(1).strip() if author else AUTHOR, draft=("[VERIFY" in text) or not approved, order=path.stem)

HEAD = """<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title} | Junglee Studios</title>
  <meta name="description" content="{desc}" />
  <link rel="canonical" href="https://jungleestudios.com/{path}" />
  <meta name="robots" content="{robots}" />
  <meta property="og:type" content="{ogtype}" />
  <meta property="og:site_name" content="Junglee Studios" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="https://jungleestudios.com/{path}" />
  <meta property="og:image" content="https://www.jungleestudios.com/assets/logos/assets/og-image.png?v=3" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="icon" type="image/png" href="/assets/favicon/favicon-J.png" />
  <link rel="apple-touch-icon" href="/assets/favicon/favicon-J.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/styles/base.css?v=20261210" />
  <script src="/partials/loader.js" defer></script>
  <style>
    .art-hero {{ background: var(--color-charcoal); color: #fff; padding: clamp(110px, 11vw, 150px) 0 clamp(36px, 5vw, 56px); }}
    .art-wrap {{ max-width: 760px; margin: 0 auto; padding: 0 22px; }}
    .art-hero h1 {{ font-size: clamp(1.9rem, 4vw, 2.9rem); line-height: 1.1; margin: 12px 0 14px; color: #fff; }}
    .art-kicker {{ font-family: var(--font-mono); font-size: 0.72rem; letter-spacing: 0.18em; text-transform: uppercase; font-weight: 700; color: var(--color-coral); }}
    .art-kicker a {{ color: inherit; text-decoration: none; }}
    .art-by {{ color: rgba(255,255,255,0.7); font-size: 0.92rem; line-height: 1.5; }}
    .art-by strong {{ color: #fff; }}
    .art-body {{ padding: clamp(32px, 5vw, 56px) 0 clamp(48px, 6vw, 80px); background: #fff; }}
    .art-short {{ border-left: 4px solid var(--color-teal); background: rgba(30,164,164,0.07); border-radius: 0 14px 14px 0; padding: 16px 20px; font-size: 1.08rem; line-height: 1.55; margin: 0 0 28px; }}
    .art-short b {{ display: block; font-family: var(--font-mono); font-size: 0.7rem; letter-spacing: 0.16em; text-transform: uppercase; color: var(--color-teal); margin-bottom: 4px; }}
    .art-content h2 {{ font-size: clamp(1.3rem, 2.4vw, 1.6rem); margin: 36px 0 10px; line-height: 1.2; }}
    .art-content h3 {{ font-size: 1.1rem; margin: 24px 0 8px; }}
    .art-content p, .art-content li {{ font-size: 1.04rem; line-height: 1.7; color: var(--color-text-secondary); }}
    .art-content p {{ margin: 0 0 16px; }}
    .art-content ol, .art-content ul {{ margin: 0 0 18px; padding-left: 24px; }}
    .art-content li {{ margin-bottom: 8px; }}
    .art-content a {{ color: var(--color-teal); font-weight: 600; }}
    .art-content strong {{ color: var(--color-ink); }}
    mark.verify {{ background: #fff3bf; padding: 1px 4px; border-radius: 4px; font-size: 0.9em; }}
    .art-draft {{ background: #fff3bf; color: #5c4a00; text-align: center; font-weight: 700; padding: 10px 16px; font-size: 0.9rem; }}
    .art-cta {{ margin-top: 40px; border-radius: 20px; background: var(--color-charcoal); color: #fff; padding: 28px; }}
    .art-cta h2 {{ color: #fff; margin: 0 0 8px; font-size: 1.4rem; }}
    .art-cta p {{ color: rgba(255,255,255,0.78); margin: 0 0 18px; }}
    .art-grid {{ display: grid; gap: 18px; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); margin-top: 28px; }}
    .art-card {{ display: flex; flex-direction: column; border: 1px solid rgba(22,24,28,0.10); border-radius: 18px; padding: 22px; background: #fff; text-decoration: none; color: inherit; transition: transform .15s, box-shadow .15s; }}
    .art-card:hover {{ transform: translateY(-3px); box-shadow: 0 14px 34px rgba(0,0,0,0.08); }}
    .art-card h3 {{ font-size: 1.12rem; line-height: 1.3; margin: 8px 0 8px; color: var(--color-ink); }}
    .art-card p {{ font-size: 0.94rem; line-height: 1.5; color: var(--color-text-secondary); margin: 0 0 14px; }}
    .art-card .more {{ margin-top: auto; font-weight: 700; color: var(--color-teal); font-size: 0.92rem; }}
    .art-filter {{ display: flex; gap: 8px; flex-wrap: wrap; margin-top: 22px; }}
    .art-filter button {{ border: 1px solid rgba(255,255,255,0.25); background: transparent; color: #fff; border-radius: 999px; padding: 8px 18px; font-weight: 700; font-size: 0.92rem; cursor: pointer; }}
    .art-filter button[aria-pressed="true"] {{ background: var(--color-coral); border-color: var(--color-coral); }}
  </style>
{ld}</head>
<body data-page="articles">
  <header id="site-header">
  </header>
"""
FOOT = """
  <footer id="site-footer">
  </footer>
</body>
</html>
"""

def article_page(a):
    label, _, academy, name = AUD[a["aud"]]
    path = "articles/" + a["slug"]
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"], "datePublished": a["date"], "dateModified": a["date"],
          "mainEntityOfPage": "https://jungleestudios.com/" + path,
          "author": {"@type": "Person", "name": a["author"].replace('"', ""), "jobTitle": "Founder, Junglee Studios", "url": "https://jungleestudios.com/about-junglee.html"},
          "publisher": {"@type": "Organization", "name": "Junglee Studios", "url": "https://jungleestudios.com"}}
    e = lambda s: html.escape(s, quote=True)
    page = HEAD.format(title=e(a["title"]), desc=e(a["desc"]), path=path, robots="noindex, nofollow" if a["draft"] else "index, follow, max-image-preview:large", ogtype="article",
                       ld='  <script type="application/ld+json">\n' + json.dumps(ld, indent=2, ensure_ascii=False) + "\n  </script>\n")
    d = datetime.date.fromisoformat(a["date"])
    page += ('  <div class="art-draft">Draft for review. Highlighted notes still need to be confirmed. Not published.</div>\n' if a["draft"] else "")
    page += """  <section class="art-hero">
    <div class="art-wrap">
      <div class="art-kicker"><a href="/articles">Articles</a> &middot; %s</div>
      <h1>%s</h1>
      <p class="art-by">By <strong>%s</strong>, %s<br>Updated %s</p>
    </div>
  </section>
  <section class="art-body">
    <div class="art-wrap art-content">
      %s
      %s
      <div class="art-cta">
        <h2>%s</h2>
        <p>Designed by JT and the Junglee team. Delivered by AI. Built on your own TikTok Shop data.</p>
        <a class="btn primary" href="%s">%s &rarr;</a>
      </div>
      <p style="margin-top:28px;"><a href="/articles">&larr; All articles</a></p>
    </div>
  </section>
""" % (label, inline(a["title"]), html.escape(a["author"]), AUTHOR_LINE, d.strftime("%B %-d, %Y"),
       ('<p class="art-short"><b>Short answer</b>%s</p>' % inline(a["short"])) if a["short"] else "", md(a["body"]),
       name, academy, "See " + name)
    return page + FOOT

def index_page(arts):
    cards = "".join("""
        <a class="art-card" href="/articles/%s" data-aud="%s">
          <span class="art-kicker">%s</span>
          <h3>%s</h3>
          <p>%s</p>
          <span class="more">Read the article &rarr;</span>
        </a>""" % (a["slug"], a["aud"], AUD[a["aud"]][0] + (" &middot; draft" if a["draft"] else ""), inline(a["title"]), html.escape(a["desc"])) for a in arts)
    page = HEAD.format(title="TikTok Shop Articles for Creators and Brands", desc="Plain-English answers to TikTok Shop questions from Junglee Studios, a TikTok Shop partner agency: for creators and for brands.",
                       path="articles", robots="index, follow, max-image-preview:large", ogtype="website", ld="")
    page += """  <section class="art-hero">
    <div class="container">
      <div class="art-kicker">Articles</div>
      <h1>TikTok Shop, explained plainly.</h1>
      <p class="art-by" style="max-width:60ch;">Answers to the questions creators and brands ask us most, from the team at Junglee Studios, a TikTok Shop partner agency.</p>
      <div class="art-filter" role="group" aria-label="Filter articles">
        <button type="button" data-f="all" aria-pressed="true">All</button>
        <button type="button" data-f="creators" aria-pressed="false">For creators</button>
        <button type="button" data-f="brands" aria-pressed="false">For brands</button>
      </div>
    </div>
  </section>
  <section class="art-body">
    <div class="container">
      <div class="art-grid">%s
      </div>
    </div>
  </section>
  <script>
    document.querySelectorAll('.art-filter button').forEach(function (b) {
      b.addEventListener('click', function () {
        var f = b.getAttribute('data-f');
        document.querySelectorAll('.art-filter button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        document.querySelectorAll('.art-card').forEach(function (c) { c.style.display = (f === 'all' || c.getAttribute('data-aud') === f) ? '' : 'none'; });
      });
    });
  </script>
""" % cards
    return page + FOOT

def main():
    arts = []
    for aud in AUD:
        for f in sorted((SRC / aud).glob("*.md")):
            a = parse(f, aud)
            if a["draft"] and not PREVIEW:
                print("not published (not approved yet, or has [VERIFY] notes):", f.name); continue
            arts.append(a)
    arts.sort(key=lambda a: (a["date"], a["order"]), reverse=True)
    for old in OUT.glob("*.html"): old.unlink()
    for a in arts: (OUT / (a["slug"] + ".html")).write_text(article_page(a))
    (ROOT / "articles.html").write_text(index_page(arts))
    if not PREVIEW:
        sm = (ROOT / "sitemap.xml").read_text()
        sm = re.sub(r"  <url>\s*<loc>https://jungleestudios\.com/articles[^<]*</loc>[\s\S]*?</url>\n", "", sm)
        add = "".join("  <url>\n    <loc>https://jungleestudios.com/%s</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.6</priority>\n  </url>\n" % p
                      for p in ["articles"] + ["articles/" + a["slug"] for a in arts])
        (ROOT / "sitemap.xml").write_text(sm.replace("</urlset>", add + "</urlset>"))
    print("built %d articles%s" % (len(arts), " (preview, drafts included)" if PREVIEW else ""))

if __name__ == "__main__":
    main()
