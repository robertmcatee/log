# The Log — design

The Log (robertmcatee.net/log) is in the **Record** register: paper, Tobacco Serif, the estate kit. It is a place of writing, published here first; the projects stand on the shelf at robertmcatee.net/projects.

## Tokens (from build.py, the page template)

- `--paper: #f7f1e1` — page ground
- `--tile: #fdfaf1` — article and contents tiles
- `--ink: #33241a` — body text
- `--muted: #7a6a55` — secondary text
- `--border: #c9ba98` — tile borders (1.5px)

Type: 'Tobacco Serif', Georgia, 'Times New Roman', serif; line-height 1.6. Articles sit on tiles with 26px vertical rhythm.

## Night scheme

The canon night scheme (Style of Record, "The night scheme," ruled 2027-01-02): build.py's template carries a `@media (prefers-color-scheme: dark)` block re-declaring the tokens by role — `--paper: #171009`, `--tile: #241a12`, `--ink: #f7f1e1`, `--muted: #b39b72`, `--border: #8a7a58`. No toggle, no JavaScript; light rendering is unchanged. Crimson survives as filled ground only (the kit ribbon) and crimson text becomes gold — the Log sets no crimson text of its own; the grouped footer takes the kit's own night block in estate.css. Artwork in posts keeps its own ground.

## Kit

On the estate kit in full: estate.css and estate.js from robertmcatee.net/assets/estate/, the ribbon at the top, the grouped footer with the feed link at the foot. The kit supplies the Tobacco Serif faces and the .mc name form; this repo carries no local copies of shared blocks.

## Structure

- Posts are org-mode files in posts/, named YYYY-MM-DD-slug.org; each post also has a dated entry in posts-index.org, from which build.py recovers its title.
- build.py renders the index, the post pages, and the Atom feed (full text) into docs/.
- Post URLs carry the full dated stem: /log/YYYY-MM-DD-slug/.
- Images live in assets/, are embedded in the org source, and must be listed in build.py's copy list or they do not ship.

## Change rule

Design changes are made in this file first, then in build.py. Content is not design: a new post needs no entry here.
