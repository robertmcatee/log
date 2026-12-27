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
  @font-face{font-family:'Tobacco Serif';src:url('FPATH/TobaccoSerif-Regular-0.5.otf') format('opentype');font-weight:400;font-style:normal;font-display:swap}
  @font-face{font-family:'Tobacco Serif';src:url('FPATH/TobaccoSerif-Italic-0.5.otf') format('opentype');font-weight:400;font-style:italic;font-display:swap}
  @font-face{font-family:'Tobacco Serif';src:url('FPATH/TobaccoSerif-Bold-0.5.otf') format('opentype');font-weight:700;font-style:normal;font-display:swap}
  @font-face{font-family:'Tobacco Serif';src:url('FPATH/TobaccoSerif-BoldItalic-0.5.otf') format('opentype');font-weight:700;font-style:italic;font-display:swap}
"""

def fmt_date(d):
    return datetime.date.fromisoformat(d).strftime('%d %B %Y')

# The house ribbon (2026-12-25): the livery band that rides at the top of every
# page of the house — the door, the Shelf, and the Log. Webring stops, nothing more.
RIBBON = ('<div style="background:#58111A;color:#DAA520;font-family:\'Tobacco Serif\',Georgia,'
          '\'Times New Roman\',serif;display:flex;justify-content:space-between;align-items:center;'
          'padding:7px 14px;font-size:13.5px;line-height:1.4">'
          '<a href="https://robertmcatee.net/" style="color:#DAA520;text-decoration:none;letter-spacing:.14em">ROBERT MᶜATEE</a>'
          '<span><a href="https://robertmcatee.net/projects" style="color:#DAA520;text-decoration:none;margin-left:16px">Projects</a>'
          '<a href="https://robertmcatee.net/log" style="color:#DAA520;text-decoration:none;margin-left:16px">The Log</a></span></div>')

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
               .replace('government-never-funded.png','../government-never-funded.png')
    feed_frag = frag.replace('src="../', 'src="https://robertmcatee.net/log/') \
                    .replace('href="../', 'href="https://robertmcatee.net/log/')
    feed_entries.append((date, title, stem, feed_frag))
    d = os.path.join(OUT, stem); os.makedirs(d, exist_ok=True)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} — Robert McAtee</title>
<link rel="alternate" type="application/atom+xml" title="The Log — Robert McAtee" href="/log/feed.xml">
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
  <footer style="border-top:1.5px solid #c9ba98;margin-top:44px;padding:18px 2px 8px;font-family:'Tobacco Serif',Georgia,'Times New Roman',serif;color:#33241a;font-size:13.5px;line-height:1.45"><div style="display:flex;flex-wrap:wrap;gap:12px 28px"><div style="min-width:118px"><p style="font-size:11px;letter-spacing:.16em;color:#7a6a55;margin:0 0 5px;border-bottom:1px solid #c9ba98;padding-bottom:3px">THE RECORD</p><a href="https://robertmcatee.net/tobacco/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Tobacco Serif</a><a href="https://robertmcatee.net/biblia/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Biblia</a><a href="https://robertmcatee.net/bexarcollegeofarms/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">The Roll of Arms</a><a href="https://robertmcatee.net/bexarcollegeofarms/records.html" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Armorial Record Format</a><a href="https://robertmcatee.net/catechismus/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Catechismus</a><a href="https://robertmcatee.net/super-flumina/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Super Flumina</a><a href="https://www.tartanregister.gov.uk/tartanDetails?ref=12817" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">The MᶜAtee Tartan</a><a href="https://robertmcatee.net/style/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">The House Style</a></div><div style="min-width:118px"><p style="font-size:11px;letter-spacing:.16em;color:#7a6a55;margin:0 0 5px;border-bottom:1px solid #c9ba98;padding-bottom:3px">THE WORKSHOP</p><a href="https://robertmcatee.net/shellbeacon/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">ShellBeacon · KJ5GBY</a><a href="https://robertmcatee.net/saigo/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Saigo</a><a href="https://github.com/robertmcatee/guile-web-server-example" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">The Guile Servers</a></div><div style="min-width:118px"><p style="font-size:11px;letter-spacing:.16em;color:#7a6a55;margin:0 0 5px;border-bottom:1px solid #c9ba98;padding-bottom:3px">CIVIC TOOLS</p><a href="https://robertmcatee.net/funding/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Is the Government Funded?</a><a href="https://robertmcatee.net/pacemaker/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Pacemaker</a></div><div style="min-width:118px"><p style="font-size:11px;letter-spacing:.16em;color:#7a6a55;margin:0 0 5px;border-bottom:1px solid #c9ba98;padding-bottom:3px">GAMES</p><a href="https://robertmcatee.net/cozycats/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Cozy Cats</a><a href="https://robertmcatee.net/pieces-of-eight/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Pieces of Eight</a><a href="https://robertmcatee.net/dailyoverworld/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Daily Overworld</a><a href="https://robertmcatee.net/the-tally/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">The Tally</a><a href="https://robertmcatee.net/loteria/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Lotería</a></div><div style="min-width:118px"><p style="font-size:11px;letter-spacing:.16em;color:#7a6a55;margin:0 0 5px;border-bottom:1px solid #c9ba98;padding-bottom:3px">THEIR OWN</p><a href="https://robertmcatee.net/kajukenbo-family-tree/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Kajukenbo Family Tree</a><a href="https://gembeandwatson.com" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Gembe &amp; Watson</a><a href="https://github.com/robertmcatee/vccc-2026-ti-pc-scheme" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Nativity in the Christmas Block</a></div></div><p style="margin:16px 0 4px;padding-top:10px;border-top:1px solid #c9ba98;text-align:center;color:#7a6a55">Robert McAtee · San Antonio, Texas · <a href="https://robertmcatee.net/" style="color:#33241a">robertmcatee.net</a></p></footer>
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
<title>The Log — Robert McAtee</title>
<meta name="description" content="The project log of Robert McAtee — what was built, why, and what happened when it met the real world.">
<link rel="alternate" type="application/atom+xml" title="The Log — Robert McAtee" href="/log/feed.xml">
<style>{CSS.replace('FPATH','.')}</style>
</head>
<body>
{RIBBON}
<div class="wrap">
  <header>
    <h1>THE LOG</h1>
    <p class="sub">My project log. I build small things, and write down what I built,
    why, and what happened when it met the real world.</p>
  </header>
  <hr class="rule">
  <div class="toc">
{rows}
  </div>
  <footer style="border-top:1.5px solid #c9ba98;margin-top:44px;padding:18px 2px 8px;font-family:'Tobacco Serif',Georgia,'Times New Roman',serif;color:#33241a;font-size:13.5px;line-height:1.45"><div style="display:flex;flex-wrap:wrap;gap:12px 28px"><div style="min-width:118px"><p style="font-size:11px;letter-spacing:.16em;color:#7a6a55;margin:0 0 5px;border-bottom:1px solid #c9ba98;padding-bottom:3px">THE RECORD</p><a href="https://robertmcatee.net/tobacco/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Tobacco Serif</a><a href="https://robertmcatee.net/biblia/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Biblia</a><a href="https://robertmcatee.net/bexarcollegeofarms/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">The Roll of Arms</a><a href="https://robertmcatee.net/bexarcollegeofarms/records.html" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Armorial Record Format</a><a href="https://robertmcatee.net/catechismus/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Catechismus</a><a href="https://robertmcatee.net/super-flumina/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Super Flumina</a><a href="https://www.tartanregister.gov.uk/tartanDetails?ref=12817" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">The MᶜAtee Tartan</a><a href="https://robertmcatee.net/style/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">The House Style</a></div><div style="min-width:118px"><p style="font-size:11px;letter-spacing:.16em;color:#7a6a55;margin:0 0 5px;border-bottom:1px solid #c9ba98;padding-bottom:3px">THE WORKSHOP</p><a href="https://robertmcatee.net/shellbeacon/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">ShellBeacon · KJ5GBY</a><a href="https://robertmcatee.net/saigo/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Saigo</a><a href="https://github.com/robertmcatee/guile-web-server-example" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">The Guile Servers</a></div><div style="min-width:118px"><p style="font-size:11px;letter-spacing:.16em;color:#7a6a55;margin:0 0 5px;border-bottom:1px solid #c9ba98;padding-bottom:3px">CIVIC TOOLS</p><a href="https://robertmcatee.net/funding/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Is the Government Funded?</a><a href="https://robertmcatee.net/pacemaker/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Pacemaker</a></div><div style="min-width:118px"><p style="font-size:11px;letter-spacing:.16em;color:#7a6a55;margin:0 0 5px;border-bottom:1px solid #c9ba98;padding-bottom:3px">GAMES</p><a href="https://robertmcatee.net/cozycats/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Cozy Cats</a><a href="https://robertmcatee.net/pieces-of-eight/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Pieces of Eight</a><a href="https://robertmcatee.net/dailyoverworld/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Daily Overworld</a><a href="https://robertmcatee.net/the-tally/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">The Tally</a><a href="https://robertmcatee.net/loteria/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Lotería</a></div><div style="min-width:118px"><p style="font-size:11px;letter-spacing:.16em;color:#7a6a55;margin:0 0 5px;border-bottom:1px solid #c9ba98;padding-bottom:3px">THEIR OWN</p><a href="https://robertmcatee.net/kajukenbo-family-tree/" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Kajukenbo Family Tree</a><a href="https://gembeandwatson.com" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Gembe &amp; Watson</a><a href="https://github.com/robertmcatee/vccc-2026-ti-pc-scheme" style="color:#33241a;text-decoration:none;display:block;padding:1.5px 0">Nativity in the Christmas Block</a></div></div><p style="margin:16px 0 4px;padding-top:10px;border-top:1px solid #c9ba98;text-align:center;color:#7a6a55">Robert McAtee · San Antonio, Texas · <a href="https://robertmcatee.net/" style="color:#33241a">robertmcatee.net</a> · <a href="feed.xml" style="color:#33241a">Feed</a></p></footer>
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
  <title>The Log — Robert McAtee</title>
  <subtitle>The project log of Robert McAtee — what was built, why, and what happened when it met the real world.</subtitle>
  <link href="https://robertmcatee.net/log/feed.xml" rel="self"/>
  <link href="https://robertmcatee.net/log/"/>
  <id>https://robertmcatee.net/log/</id>
  <updated>{rfc3339(feed_entries[0][0])}</updated>
  <author><name>Robert McAtee</name><uri>https://robertmcatee.net/</uri></author>
{feed_items}
</feed>
"""
open(os.path.join(OUT,'feed.xml'),'w').write(feed)
for img in ('vccc-2026-nativity.png','government-never-funded.png'):
    subprocess.run(['cp', os.path.join(ASSETS,img), os.path.join(OUT,img)], check=True)
print('built', len(built), 'posts')
