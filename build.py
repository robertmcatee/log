import subprocess, os, re, html, datetime

POSTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'posts')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs')
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')

CSS = """
  :root{ --paper:#f7f1e1; --tile:#fdfaf1; --ink:#33241a; --muted:#7a6a55; --border:#c9ba98; }
  *{box-sizing:border-box}
  body{margin:0;background:var(--paper);color:var(--ink);
       font-family:'Tobacco Serif',Georgia,'Times New Roman',serif;line-height:1.6}
  .wrap{max-width:760px;margin:0 auto;padding:32px 20px 64px}
  header{text-align:center;padding:24px 0 8px}
  h1{font-size:1.9rem;letter-spacing:.12em;margin:.35em 0 .1em;font-weight:bold}
  .sub{color:var(--muted);font-size:1rem;margin:0 0 6px}
  .date{color:var(--muted);letter-spacing:.08em}
  .rule{border:none;border-top:1.5px solid var(--border);margin:22px auto;width:62%}
  article{background:var(--tile);border:1.5px solid var(--border);padding:26px 28px;margin:26px 0}
  article p{margin:.65em 0}
  article img{max-width:100%;height:auto;display:block;margin:14px auto;border:1px solid var(--border)}
  article ul{margin:.4em 0 .4em 1.2em;padding:0}
  a{color:var(--ink)}
  .toc{background:var(--tile);border:1.5px solid var(--border);padding:10px 28px;margin:26px 0}
  .toc .row{padding:13px 0;border-bottom:1px solid var(--border)}
  .toc .row:last-child{border-bottom:none}
  .toc .d{color:var(--muted);font-size:.88rem;letter-spacing:.1em;text-transform:uppercase}
  .toc .t{font-size:1.12rem;margin:.15em 0}
  .toc .p{color:var(--muted);margin:.1em 0 0}
  footer{text-align:center;color:var(--muted);font-size:.9rem;margin-top:34px}
  .back{font-size:.95rem}
  /* The night scheme (Style of Record, ruled 2027-01-02), by role. */
  @media (prefers-color-scheme: dark){
    :root{ --paper:#171009; --tile:#241a12; --ink:#f7f1e1; --muted:#b39b72; --border:#8a7a58; }
  }
"""

def fmt_date(d):
    return datetime.date.fromisoformat(d).strftime('%d %B %Y')

# The house ribbon (2026-12-25): the livery band that rides at the top of every
# page of the house — the door, the Shelf, and the Log. Webring stops, nothing more.
RIBBON = '<div data-estate-ribbon></div>'

entries = []
for fn in sorted(os.listdir(POSTS), reverse=True):
    if not fn.endswith('.org'): continue
    stem = fn[:-4]
    date = stem[:10]
    src = open(os.path.join(POSTS, fn)).read()
    # title is not in the per-post file; recover from index.org split naming:
    entries.append((date, stem, src))

# recover titles from the cenzontle master
master = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'posts-index.org')).read()
titles = {}
for m in re.finditer(r'\*\* (\d{4}-\d{2}-\d{2}) (.+)', master):
    titles.setdefault(m.group(1), []).append(m.group(2).strip())
used = {}
def title_for(date, stem):
    slug = stem[11:]
    cands = titles.get(date, [])
    for c in cands:
        s = re.sub(r'[^a-z0-9]+','-', c.lower()).strip('-')
        if s == slug: return c
    return slug.replace('-', ' ').title()

built = []
feed_entries = []
for date, stem, src in entries:
    title = title_for(date, stem)
    frag = subprocess.run(['pandoc','-f','org','-t','html'],
                          input=src, capture_output=True, text=True).stdout
    frag = frag.replace('vccc-2026-nativity.png','../vccc-2026-nativity.png') \
               .replace('government-never-funded.png','../government-never-funded.png') \
               .replace('take-the-shilling-rippingille.jpg','../take-the-shilling-rippingille.jpg')
    feed_frag = frag.replace('src="../', 'src="https://robertmcatee.net/log/') \
                    .replace('href="../', 'href="https://robertmcatee.net/log/')
    feed_entries.append((date, title, stem, feed_frag))
    d = os.path.join(OUT, stem); os.makedirs(d, exist_ok=True)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} — Robert MᶜAtee</title>
<link rel="alternate" type="application/atom+xml" title="The Log — Robert MᶜAtee" href="/log/feed.xml">
<link rel="stylesheet" href="https://robertmcatee.net/assets/estate/estate.css">
<script src="https://robertmcatee.net/assets/estate/estate.js" defer></script>
<style>{CSS.replace('FPATH','..')}</style>
</head>
<body>
{RIBBON}
<div class="wrap">
  <header>
    <p class="back"><a href="../">&larr; THE LOG</a></p>
    <h1>{html.escape(title).upper()}</h1>
    <p class="date">{fmt_date(date)}</p>
  </header>
  <hr class="rule">
  <article>
{frag}
  </article>
  <div data-estate-footer></div>
</div>
</body>
</html>
"""
    open(os.path.join(d,'index.html'),'w').write(page)
    text = re.sub(r'<[^>]+>', ' ', frag)
    text = html.unescape(re.sub(r'\s+', ' ', text)).strip()
    preview = text[:170].rsplit(' ', 1)[0] + ('\u2026' if len(text) > 170 else '')
    built.append((date, title, stem, preview))

rows = '\n'.join(
    f'    <div class="row"><div class="d">{fmt_date(d)}</div><div class="t"><a href="{s}/">{html.escape(t)}</a></div><p class="p">{html.escape(p)}</p></div>'
    for d, t, s, p in built)
index = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Log — Robert MᶜAtee</title>
<meta name="description" content="The Log of Robert MᶜAtee — writing, published here first.">
<link rel="alternate" type="application/atom+xml" title="The Log — Robert MᶜAtee" href="/log/feed.xml">
<link rel="stylesheet" href="https://robertmcatee.net/assets/estate/estate.css">
<script src="https://robertmcatee.net/assets/estate/estate.js" defer></script>
<style>{CSS.replace('FPATH','.')}</style>
</head>
<body>
{RIBBON}
<div class="wrap">
  <header>
    <h1>THE LOG</h1>
    <p class="sub">Writing, published here first. What I make stands on the shelf
    at robertmcatee.net/projects; what I write stands here.</p>
  </header>
  <hr class="rule">
  <div class="toc">
{rows}
  </div>
  <div data-estate-footer data-feed-link="feed.xml"></div>
</div>
</body>
</html>
"""
open(os.path.join(OUT,'index.html'),'w').write(index)

# The Atom feed (added 2026-12-25): full text, newest first, written beside the index.
def rfc3339(d):
    return d + 'T12:00:00-06:00'
feed_items = '\n'.join(
    '  <entry>\n'
    f'    <title>{html.escape(t)}</title>\n'
    f'    <link href="https://robertmcatee.net/log/{s}/"/>\n'
    f'    <id>https://robertmcatee.net/log/{s}/</id>\n'
    f'    <published>{rfc3339(d)}</published>\n'
    f'    <updated>{rfc3339(d)}</updated>\n'
    f'    <content type="html">{html.escape(f)}</content>\n'
    '  </entry>'
    for d, t, s, f in feed_entries)
feed = f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>The Log — Robert MᶜAtee</title>
  <subtitle>The Log of Robert MᶜAtee — writing, published here first.</subtitle>
  <link href="https://robertmcatee.net/log/feed.xml" rel="self"/>
  <link href="https://robertmcatee.net/log/"/>
  <id>https://robertmcatee.net/log/</id>
  <updated>{rfc3339(feed_entries[0][0])}</updated>
  <author><name>Robert MᶜAtee</name><uri>https://robertmcatee.net/</uri></author>
{feed_items}
</feed>
"""
open(os.path.join(OUT,'feed.xml'),'w').write(feed)
for img in ('vccc-2026-nativity.png','government-never-funded.png','take-the-shilling-rippingille.jpg'):
    subprocess.run(['cp', os.path.join(ASSETS,img), os.path.join(OUT,img)], check=True)
print('built', len(built), 'posts')
