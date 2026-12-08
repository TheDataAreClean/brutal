# APP — brutal

Technical reference for the portfolio build system. See [README.md](README.md) for quickstart.

## Architecture

`build.py` is the only build step. It reads all content, calls render functions, then calls `render_page()` per page. There is no markdown library — each render function parses its own format.

```
content/
  meta.md             ← site-wide url/site-name/favicon + per-page title/description/heading/tagline (see OG images)
  hero.md             ← home page heading + tagline
  reference.md        ← /reference page (see Reference and style pages)
  style.md            ← /style page
  samples.md          ← generic demo content for the style page's component specimens
  footer.md           ← location, credits, license (kv-list)
  labels.md           ← all UI copy (keys fixed, values editable)
  work/
    intro.md          ← work page opening tagline
    about.md          ← "What is a …" two-column section
    toolkit.md        ← skills tag cloud
    blog.md           ← blog feature card (heading, name, description, url, categories)
    projects.md       ← section heading for the projects grid
    project-order.md  ← display order (one slug per line)
    articles.md       ← published writings
    projects/         ← one .md per project case study
      *.md
  play/
    intro.md              ← play page opening tagline
    lately.md             ← current month's activity (kv-list)
    lately-archive.md     ← past updates, one `## YYYY-MM-DD HH:MM` section per update, RSS-only
    playground.md         ← external project cards
    ideas.md              ← rolodex links
    interests.md          ← curiosity tags
scripts/
  archive_lately.py             ← pre-commit hook: logs changed lately items to the archive
  screenshot_playground.py      ← retakes playground thumbnails (monthly workflow)
.github/workflows/              ← pages, lately reminder, playground screenshots
template.html    ← shared HTML shell with {{placeholders}}
style.css        ← all styling, design tokens at top
script.js        ← theme, seasons, live data (Open-Meteo)
build.py         ← assembles dist/
requirements.txt ← Python deps (Pillow)
assets/
  fonts/
    SchibstedGrotesk.ttf          ← variable font (Regular…Black), used by Pillow for OG images
    MaterialSymbolsSharp.woff2    ← icon font, downloaded + subsetted by build.py
  monthly/
    og-01.png … og-12.png        ← pre-generated seasonal OG images (home only)
  og/
    work.png                      ← work page OG image, generated fresh every build
    play.png                      ← play page OG image, generated fresh every build
    work/<slug>.png                ← one per project, generated fresh every build
  playground/
    *.webp                        ← playground card previews (site screenshots, refreshed monthly)
  projects/
    *.webp / *.gif                ← case study images
  og-image.png                    ← copied from monthly/ at build time (home only)
  favicon.png                     ← generated fresh on every build
dist/            ← generated output, git-tracked, committed with source
```

### Render functions

| Function | Input | Output |
|---|---|---|
| `render_hero(md)` | hero.md | hero header |
| `render_about(md)` | about.md | two-column section |
| `render_toolkit(md)` | toolkit.md | tag cloud |
| `render_blog(md)` | blog.md | linked card with category row, between toolkit and projects |
| `render_projects(heading_md, mds, labels)` | projects.md + projects/*.md | 3-col grid of cards |
| `render_articles(md, labels)` | articles.md | 3-col grid + show-more |
| `render_lately(md, labels)` | lately.md | activity list |
| `render_playground(md)` | playground.md | 2-col linked image card grid |
| `render_rolodex(md)` | ideas.md | 5 random links from different categories, no repeats within 3 flips |
| `render_interests(md)` | interests.md | tag cloud |
| `render_project_page(md, labels)` | projects/*.md | case study page |
| `render_doc_page(md, blocks)` | reference.md / style.md | page body: `#` line as intro, `##` sections, ``` code, generated blocks |
| `style_blocks(css, template, labels, demo)` | style.css, template.html, labels, samples | the generators behind `<!-- name \| arg -->` lines in style.md |
| `parse_samples(md)` | samples.md | demo content parsed with the real formats' parsers |
| `render_feed(articles_md, project_mds, lately_archive_md, playground_md, site_url, site_title, site_desc, labels)` | articles + projects + lately-archive + playground | RSS 2.0 XML |
| `render_meta(title, description, url, image_url, favicon)` | per-page values resolved in `build()` | `<title>` + OG/Twitter `<meta>` tags |
| `render_page(template, css, js, meta_html, ...)` | all above | complete HTML file |
| `generate_og_image(accent_hex, heading_raw, tagline_raw, domain_text, site_name, output_path)` | per-page heading/tagline | 2400x1260 OG PNG — see OG images |

`render_page()` rewrites asset paths based on `depth`: 0 = home, 1 = work/play (`../`), 2 = project detail (`../../`). Unlike other render functions, `render_meta()` is called once per page (not once globally) — `build()` resolves each page's own title/description/image before calling it.

### Key helpers

`parse_kv_list`, `parse_meta(md)` (splits meta.md into site-wide dict + per-page dict), `parse_heading_tagline(md)` (hero.md's `# heading` + tagline format), `parse_labels`, `slugify`, `_BOLD_RE`, `_apply_span()`, `apply_highlight`, `apply_name`, `escape`, `render_inline` (bold + italic + links → HTML, escaped), `_link_parts(raw)` (lately/feed value → display text + first URL), `_valid_projects(mds)` (drops projects with no, invalid or duplicate slug), `parse_articles(md)` / `parse_playground(md)` (the one parser each for page, feed and asset check), `_og_image(cache, …)` (cached OG generation), `_domain_text(url)` (strips the protocol for the OG image domain label), `_abs_url(src, site_url)`, `_project_fields(md)` (slug/org/problem/year — replaces the old `_project_slug`), `_project_order`.

### Template placeholders

| Placeholder | Source |
|---|---|
| `{{meta}}` | per-page `render_meta()` output — see OG images |
| `{{body}}` | render function output |
| `{{footer}}` | footer.md |
| `{{nav_root}}` | depth-based prefix |
| `{{nav_work_active}}` / `{{nav_play_active}}` | active page |
| `{{toast_email_copied}}` | labels.md `email-copied` |
| `{{season_info}}` | labels.md `season-info` |
| `{{label_skip}}`, `{{label_home}}`, `{{label_accent}}`, `{{label_email}}`, `{{label_dark}}`, `{{label_work}}`, `{{label_play}}`, `{{label_instagram}}`, `{{label_linkedin}}` | labels.md nav/aria keys |
| `{{site_email}}`, `{{site_instagram}}`, `{{site_linkedin}}` | top-level keys in meta.md |
| `{{site_data_json}}` | `_site_data_json()` — labels `script.js` needs plus the `SEASONS` colour table, in a `<script type="application/json" id="site-data">` block |

## Reference and style pages

Both are ordinary content files rendered by `render_doc_page()`: the `# ` line becomes the full-height intro, each `## ` heading a section with the same renderer as case studies. They add two things case studies don't have: ``` fenced code blocks, and `` `inline code` ``.

`style.md` also uses generated blocks. A line like `<!-- type | sample text -->` followed by `- name: note` lines inserts a block whose values are read from `style.css` (`:root` and the dark-mode rule), `build.py` (`SEASONS`, `ICON_NAMES`) and `labels.md` at build time. Block names: `fonts`, `type`, `tracking`, `colour`, `space`, `icon-sizes`, `seasons`, `icons`, `components`. A token listed but missing from `style.css` prints a build warning. Component specimens use the real card renderers with the generic content in `content/samples.md`, so no personal content appears on either page. New tokens or components should be added to `style.md` too.

## Pages

| Path | Description |
|---|---|
| `/` | Full-viewport hero |
| `/work` | About, toolkit, blog card, project cards (3-col), articles (3-col, show-more) |
| `/play` | Lately, playground (2-col), rolodex (5 links, different categories), interests |
| `/work/<slug>/` | Case study: problem as h1, meta, tags, sections, back link |
| `/reference/` | Every content element and how to write it |
| `/style/` | Design tokens and components, read from `style.css` and `build.py` |
| `/feed.xml` | RSS 2.0 — articles, projects, lately archive, playground. `pubDate` carries a time when the content date has one (`YYYY-MM-DD HH:MM`, written in IST, sent as `+0530`); date-only content (`Mon YYYY`, `YYYY`, `YYYY-MM-DD`) is published at 00:00 |

## Content formats

### Projects

Files live at `content/work/projects/<filename>.md`. Display order is controlled by `content/work/project-order.md` (one slug per line). Projects not listed fall to the end alphabetically.

```markdown
<!-- CARD -->
- problem: Problem statement as a question.
- org: Organisation Name
- year: 2024
- tags: tag1, tag2

<!-- IDENTITY -->
- url: https://example.com/
- slug: custom-slug       ← optional; auto-derived from org if omitted
- added: Mon YYYY         ← used in RSS feed

<!-- CASE STUDY -->

## overview
## problem
## what i did
## highlights
## impact
## team

### Sub-team
- Person, Role
```

Section headings are displayed as written. Sections with no content are silently skipped. Supported inline: `**bold**`, `*italic*`, `[text](url)`, `![caption](src)`. Two consecutive image lines render side-by-side. Numbered lists (`1. item`) and `### sub-headings` are supported within sections.

### Blog

In `content/work/blog.md`: a `# ` heading, then `- name`, `- description`, `- url`, and one `- category: name | description` line per category. The whole card links out. No url, no section.

### Articles

In `content/work/articles.md`. Add newest at top. Each entry:

```markdown
## Article Title
- publisher: Name
- date: Mon YYYY
- tags: tag1, tag2
- url: https://url.com/
```

### Playground

In `content/play/playground.md`. One card per line:

```
[Name](https://url) | image.webp | one-line description | year
```

Thumbnails are screenshots of the live sites at 1146×716 (the 16:10 card ratio), kept in `assets/playground/`. `scripts/screenshot_playground.py` retakes them (`pip install playwright`, `playwright install chromium`, or set `CHROMIUM_PATH`; `--only image.webp` for one card) and the monthly workflow runs it. A site is skipped, keeping its current thumbnail, when its RSS/Atom feed (found via `<link rel="alternate">`, else `feed.xml`, `rss.xml`, `index.xml`) shows no item in the last 30 days; sites without a findable feed are always retaken. A new card needs only a line here plus its first screenshot (`--only`).

### Lately

In `content/play/lately.md`. Use `[title](url)` for a linked entry or leave blank to hide:

```markdown
- read: [Book Title](https://example.com)
- watched:
```

A value can also have text around its link (`[Dune](url) by Frank Herbert`): the link is reduced to its text and the whole item links to the first URL. Plain text renders unlinked.

Available keys: `read`, `listened`, `watched`, `cooked`, `explored`, `played`, `built`, `learned`, `ran`, `cycled`, `photographed`, `brewed`, `visited`, `wrote`.

**Archive:** Past updates go in `content/play/lately-archive.md`, one `## YYYY-MM-DD HH:MM` section per update (Asia/Kolkata time; older sections are date-only). The pre-commit hook (`scripts/archive_lately.py`) logs changed items with the current time on every commit, skipping items already logged that day. The feed uses the section time as each item's publish time. In a cloud clone the hook isn't installed: `git add` the changed `lately.md`, then run the script by hand.

### Rolodex

In `content/play/ideas.md`, add `[name](url)` bullet entries. Each visit and each shuffle shows 5 random links, each from a different category; a link shown in the last 3 flips isn't repeated while another is available (`ROLODEX_COUNT` / `ROLODEX_MEMORY` in `build.py`).

Group entries under a `<!-- category name | icon_name -->` comment. Every link below it shows that Material Symbols icon on its card, with the category name as a tooltip. `icon_name` must be in `ICON_NAMES` in `build.py`. Links above the first comment have no icon.

### Interests

In `content/play/interests.md`, add plain-text tags as a flat list. Rendered as a tag cloud.

### Labels

All UI copy lives in `content/labels.md`. Keys are fixed; edit values only.

| Key | Used for |
|---|---|
| `case-study` | Project card link text |
| `visit-site` | aria-label on case study visit button |
| `back-to-work` | Case study back link |
| `show-more` | Articles expand button |
| `email-copied`, `email-copy-failed` | Clipboard toast (success / failure) |
| `season-info` | Season picker footnote |
| `feed-title` | RSS feed title |
| `skip-to-content`, `nav-home`, `change-accent`, `copy-email`, `toggle-dark` | Skip link text and aria-labels in `template.html` |
| `nav-work`, `nav-play` | Nav link text |
| `nav-instagram`, `nav-linkedin` | aria-labels on the social links (URLs and email are in `meta.md`) |
| `separator` | Joins org · year and publisher · tags (project pages, OG tagline, feed) |
| `feed-case-study`, `feed-lately`, `feed-playground` | RSS item title prefixes |
| `shuffle` | aria-label on the rolodex shuffle button |
| `aqi` | AQI label in the footer |
| `time-suffix` | Suffix after the footer clock (e.g. `IST`) |
| `pair-separator`, `temp-unit` | Dash in `Jan — Flame of Forest` / `42 — Good`, and the temperature unit (`script.js`) |
| `aqi-good`, `aqi-moderate`, `aqi-sensitive`, `aqi-unhealthy`, `aqi-poor` | AQI bands shown by `script.js` |
| `month-names`, `season-names` | Comma-separated lists (12 each) for the season picker |
| `lately-<key>` | Verb beside each lately item (`lately-read: reading`, …) |

`script.js` reads the keys in `JS_LABEL_KEYS` (and the season colours, defined once in `SEASONS` in `build.py`) from the `site-data` block that `render_page()` fills in, so it has no copy or colour table of its own. `build()` warns about any key in `REQUIRED_LABEL_KEYS` that's missing or empty.

## OG images

Every page gets its own Open Graph image and its own `<title>`/description — not one shared site-wide image/title, which is how the site's early versions worked. Spec size is 1200x630; images are saved at 2400x1260 (same aspect ratio) so they stay crisp on retina/high-DPI unfurl previews.

### Content: `content/meta.md`

```markdown
- url: https://thedataareclean.com
- site-name: thedataareclean
- favicon: assets/favicon.png
- email: hello@thedataareclean.com
- instagram: https://www.instagram.com/thedataareclean/
- linkedin: https://www.linkedin.com/in/thedataareclean/

## home
- title: arpit | curious about everything | thedataareclean
- description: hello, i am arpit — i am curious about everything.

## work
- title: selected work | thedataareclean
- description: i help people understand their data — through products, research and stories.
- heading: selected works
- tagline: i help people understand their data — through products, research and stories.

## play
- title: whatever i want | thedataareclean
- description: reading, design, coffee, and everything in between.
- heading: my playground
- tagline: reading, creating, coffee, and everything in between.
```

Top-level keys (before the first `## page` header) are site-wide. Each `## pagename` section holds per-page `title`/`description` (→ `<title>`, `og:description`, `twitter:description`) and, for work/play, `heading`/`tagline` (→ the text actually drawn on the image). `parse_meta()` splits the file into `(site, pages)`.

- **home** — image heading/tagline come from `hero.md` instead, not duplicated in `meta.md`, so the hero copy has one source of truth.
- **work / play** — `heading`/`tagline` live in `meta.md` directly. `<br>` in a `heading` forces a line break in the image.
- **project pages** — no entry in `meta.md` at all. Image heading = the project's `problem` field (the question), tagline = `org · year`; `title`/`description` meta tags use `org`/`problem`. All already in `content/work/projects/<slug>.md` — nothing extra to maintain.

### Editing the image text

| What | Where |
|---|---|
| Home heading/tagline | `content/hero.md` |
| Work/play heading/tagline | `content/meta.md`, `## work` / `## play` sections |
| Project heading/tagline | `content/work/projects/<slug>.md` — `problem` and `org`/`year` fields |
| Domain label (`thedataareclean.com`) | Derived from `meta.md`'s `url` — not separately editable |

Work/play/project images regenerate automatically on every `python3 build.py`. Home's are precomputed per season — run `python3 build.py --gen-monthly` after editing `hero.md` or the accent palette.

### Generation: `generate_og_image()`

Called once per page inside `build()` for work/play/each project (fresh every run), and 12x by `--gen-monthly` for home (one per seasonal accent, checked into `assets/monthly/`, copied to `assets/og-image.png` at build time for the current month).

Drawing order: white 2400x1260 canvas → 1px-per-logical-px black border → accent-colour cube top-left (flush against the border, like a browser tab) → domain label top-right (site-name portion in accent colour, `.com` in black — same convention as `**bold**` words) → heading + tagline bottom-left, word-wrapped to fit rather than shrunk, so a short heading and a full project question render at the same type size everywhere.

Non-obvious implementation details, each fixing a real visual bug hit along the way:

- **Shapes and text are drawn on separate layers.** The border/cube are flat shapes drawn straight at final (2x) resolution — pixel-perfect, no resampling. Text is drawn on a separate transparent layer, supersampled 3x further, then downsampled onto the base with LANCZOS for smooth anti-aliased glyph edges. Supersampling everything together (shapes included) was tried first and blurred the 1px border into a multi-pixel grey smear on downsample.
- **Headline bold uses the font's real Bold instance, not a stroke hack.** `assets/fonts/SchibstedGrotesk.ttf` is a variable font (named instances Regular…Black) — `font_lg.set_variation_by_name('Bold')`. An earlier version faked bold with Pillow's `stroke_width`, which reads as a soft grey halo / chunky outline at large sizes. That's an artifact of the stroke technique itself, not a resolution problem — supersampling did not fix it.
- **2x output resolution.** 1200x630 is the OG spec floor; any retina/high-DPI viewer (browsers, Mac Preview, chat/social unfurl previews) upscales an exact-spec-size image, which reads as blur regardless of source pixel quality.
- **Fixed font metrics, not each string's tight glyph bbox**, drive vertical layout (`font.getmetrics()` → ascent + descent). A tight bbox varies with which letters are present — e.g. "VizChitra" has no descenders, "hello, i am arpit!" does — which shifted the heading/tagline baseline differently per page when layout math used it instead.
- Typographic hyphens (`‐` U+2010, `‑` U+2011) are normalized to ASCII `-` before drawing — the font has no glyph for them and they rendered as tofu boxes.

## Design system

### Colour

- `--black` / `--white` — swap in dark mode
- `--accent` — seasonal, set by JS per month (12 Bengaluru bloom colours)
- `--accent-light` / `--accent-dark` — light and dark variants
- `--on-accent` — `#ffffff` light / `#000000` dark; always use for text on accent fills

### Type scale

| Token | Mobile | Desktop | Use |
|---|---|---|---|
| `--text-display` | 32px | 128px | hero h1 |
| `--text-heading` | 24px | 36px | page intros, section titles, case study h1 |
| `--text-subhead` | 18px | 24px | hero tagline |
| `--text-body` | 15px | 17px | body text, case study prose, names |
| `--text-small` | 13px | 13px | article meta, footer, rolodex, lately, large tags |
| `--text-ui` | 11px | 11px | nav, toast, season picker, small tags |

Line heights: 1 display, 1.05 section titles, 1.3 case study heading, 1.4 small text, 1.5 body and above, 1.6 case study prose.

### Tags

Two tag styles, nothing else:

| Class | Look | Use |
|---|---|---|
| `.tag` (group: `.tags`) | `--text-ui`, `--tag-pad`, `--tag-gap` | inside project and article cards |
| `.tag-lg` (group: `.tags-lg`, `.offerings`, `.interests`) | `--text-small`, `--box-pad`, `--box-gap` | standalone: toolkit, interests, case study header |

### Opacity and measure

| Token | Value | Use |
|---|---|---|
| `--opacity-muted` | 0.65 | secondary text (season picker footnote, style page notes) |
| `--measure-prose` | 68ch | max width of case study and reference prose |
| `--measure-tagline` | 700px | max width of the hero tagline |

### Spacing

| Token | Value | Use |
|---|---|---|
| `--space-lg` | clamp(48px, 7vh, 80px) | between sections, footer |
| `--space-md` | clamp(24px, 3vw, 40px) | title-to-content, inner gaps |
| `--space-xs` | 4px | tight gaps (detail list rows), thin scrollbar |
| `--space-sm` | 12px | box gap (alias `--box-gap`) |
| `--box-pad` | `12px 16px` | inner padding for bordered boxes |
| `--tag-pad` | `2px 8px` | pill tag padding |
| `--tag-gap` | `6px` | gap between tags |
| `--bar-h` | 40px | height of all bars and buttons |
| `--bar-pad` | 20px | top/bottom padding inside top-bar and nav |
| `--btn-pad-x` | 16px | horizontal padding in text bar-boxes |
| `--inner-gap` | 8px | tight gap within component items |
| `--padding` | clamp(24px, 5vw, 64px) | horizontal page margin, hero/intro bottom |

### Icons

| Token | Value | Use |
|---|---|---|
| `--icon-sz` | 16px | inline/small icons |
| `--icon-sz-lg` | 18px | bar-box and primary icons |
| `--icon-sz-xl` | 24px | default size for any other icon |
| `--nav-logo-sz` | 14px | season picker dot |

Material Symbols `opsz` in `font-variation-settings` must match the rendered `font-size` numerically. New icons must be added to `ICON_NAMES` in `build.py` — the font is subsetted at build time.

### Responsive breakpoints

| Breakpoint | Behaviour |
|---|---|
| > 1024px | 3-col grids (projects, articles) |
| ≤ 1024px | 2-col grids |
| ≤ 768px | 1-col everything |

### Hover pattern

All bordered interactive elements (`.bar-box`, `.project`, `.article`, `.blog-card`, `.lately-item`, `.rolodex-item`, `.playground-card`, `.nav-link-box`, `.season-option`, `.style-season`, footer buttons) use: `background: var(--accent)`, `color: var(--on-accent)`, `border-color: var(--accent)`. Always inside `@media (hover: hover)`. On touch screens the same fill shows on `:active`.

Intentional exceptions: the season picker square (`.nav-logo-season`) swaps to `--white` on hover, since it sits on an accent fill; `.season-option` shows its fill for the active season as well as on hover; the footer's first row is static info (live values in accent, no hover).

Footer buttons (second row): each box is one link stretched over the whole box (`a::after`), and follows the standard hover and `:active` fill.

### Focus

Keyboard focus (`:focus-visible`) draws a `var(--focus-w)` outline in `var(--accent)`, offset by `var(--focus-w)`, so it recolours with the season. Every accent passes 4.5:1 on the page background, above the 3:1 a focus ring needs.

Exceptions, all where the ring would sit on something other than the page background:
- `.season-option` sits on the inverted dropdown, where several accents fall under 3:1, so its ring is `var(--white)` (the dropdown's text colour) drawn inside the row.
- The nav logo is an accent fill: the home link rings the whole `.nav-logo-wrap`, and `.nav-logo-season` turns `var(--white)` with a `var(--black)` ring, like its hover.
- Footer buttons put the ring on the box, not the link inside it.

## Build pipeline

Each `python3 build.py` run:

1. Downloads a subsetted `MaterialSymbolsSharp.woff2` (~25KB) from Google Fonts — only when the file is missing or `ICON_NAMES` changed (tracked in `.build-cache.json`)
2. Copies the current month's home OG image from `assets/monthly/`
3. Generates `favicon.png` (requires Pillow) — only when it's missing or the drawing code changed
4. Generates work/play/each-project's OG image into `assets/og/` (requires Pillow), skipping any whose inputs (text, accent, font, drawing code) match `.build-cache.json` — see [OG images](#og-images)
5. Renders all pages from markdown content, each with its own `<title>`/meta tags
6. Inlines minified CSS + JS into each HTML file
7. Writes output to `dist/`, copies assets
8. Generates `dist/feed.xml`
9. `smoke_check()` — verifies every expected `dist/` file (each page, `feed.xml`, favicon, every OG image) exists and is non-empty; exits 1 if anything's missing. Doesn't check output is *correct*, just that nothing was silently skipped or swallowed by an exception — see `check_content()` (missing images) and `_valid_projects()` (empty or duplicate slugs are skipped with a warning) for content-level validation instead.

`.build-cache.json` is committed so CI and local builds agree on what's up to date. A rebuild with unchanged content rewrites nothing, including `feed.xml` (its `lastBuildDate` is the newest entry's date and time, not the wall clock).

Flags: `--gen-monthly` regenerates all 12 seasonal home OG images (into `assets/monthly/`); `--optimize-images` converts PNG/JPG/GIF in `assets/` to WebP in-place (an animated GIF is converted only if the animated WebP is smaller — the project GIFs aren't, so they stay GIFs), applying EXIF rotation, leaving any file whose `.webp` name is already taken, and repointing references in `content/**/*.md` (skips `assets/og/`, `assets/monthly/`, fonts).

## Live data

The footer shows live Bengaluru data via [Open-Meteo](https://open-meteo.com/) (free, no API key):

- **Local time** — `Asia/Kolkata` timezone, updates every 60s
- **Temperature** — Open-Meteo forecast API, cached 1h in localStorage
- **AQI** — Open-Meteo air quality API (US AQI), cached 1h in localStorage

## Deploy

Three GitHub Actions workflows:

| Workflow | Trigger | What it does |
|---|---|---|
| `pages.yml` | push to `main`, and the 1st of every month | Runs `build.py`, deploys `dist/` to GitHub Pages (the monthly run refreshes the seasonal OG image and footer) |
| `lately-reminder.yml` | every Sunday 9am IST | Opens a GitHub issue to update `lately.md` (skips if one is already open) |
| `playground-screenshots.yml` | 1st of every month, or manual | Runs `scripts/screenshot_playground.py`, rebuilds, and opens a PR (`bot/playground-screenshots`) with refreshed playground thumbnails. The repo needs Settings → Actions → General → "Allow GitHub Actions to create and approve pull requests" |

Custom domain via `CNAME`. `dist/` is git-tracked and committed alongside source.
