# AGENTS.md — brutal

Operating manual for AI agents and contributors (Claude Code reads it through CLAUDE.md). Architecture, content formats and design tokens: [APP.md](APP.md). Commands: [COMMANDS.md](COMMANDS.md). Releases and the full checklist: [the release skill](.claude/skills/release/SKILL.md).

---

## Quick facts

- **Stack:** Python `build.py` + Pillow (pinned in `requirements.txt`), markdown in `content/`, no framework; Python 3.12 from `.python-version`
- **Live:** https://thedataareclean.com on GitHub Pages; `pages.yml` builds and deploys on push to `main` and monthly
- **Build:** `python3 build.py` (ends with a smoke check); no dev server, preview with `cd dist && python3 -m http.server 9001`
- **Committed output:** `dist/` is git-tracked; commit source and `dist/` together
- **Automation:** weekly "update lately" issue, monthly playground screenshot PR, a pre-commit hook that archives `lately.md` changes

---

## Before you push

- `python3 build.py` passes and `git status` shows only the changes you meant (the pull request check runs the same build)
- `python3 scripts/check_a11y.py` finds no violations after a layout or template change (CI can't run it)
- Browser console clean on the home page, work and play; the rest of the checklist is in [the release skill](.claude/skills/release/SKILL.md)


---

## Build

Edits only take effect after `python3 build.py`; commit source and `dist/` together.

## Content-first principle

**All user-visible text lives in `content/*.md` files.** Never write copy into `build.py`, `template.html`, `script.js`, or `style.css`. This includes:

- Section headings → each section's own `.md` file
- Button and UI labels → `content/labels.md` (keys are fixed; edit values only)
- Project section headings → each project's `.md` file (`## overview`, `## what i did`, etc.)
- Season picker footnote → `labels.md` key `season-info`

If a string appears on the page, it must be editable without touching Python or CSS.

## Architecture

See [APP.md](APP.md) for the full render function table, template placeholder reference, and key helpers. Short version: `build()` reads all content, calls render functions, calls `render_page()` per page. No markdown library — each render function parses its own format.

## Design system rules

- **Never use raw color values** — always use a CSS custom property. Dark mode swaps `--black`/`--white` at `:root`; hardcoded colors break it.
- **Never use magic numbers** — use spacing tokens. Full token tables in [APP.md](APP.md).
- **New tokens must be documented** — add to the comment block at the top of `style.css` and to the tables in APP.md.
- **`.bar-box` is the universal interactive element** — extend with modifier classes only, never override base styles inline.
- **Icon sizes** — `var(--icon-sz)` (16px) for inline icons, `var(--icon-sz-lg)` (18px) for bar-box icons. The `opsz` value in `font-variation-settings` must match numerically.
- **Hover pattern** — all bordered interactive elements use: `background: var(--accent)`, `color: var(--on-accent)`, `border-color: var(--accent)`. Accent-coloured children must also override to `var(--on-accent)`. Always wrap in `@media (hover: hover)`.
- **`--on-accent`** — `#ffffff` light / `#000000` dark. Always use for text/icons on accent fills.

## Accessibility rules

- Every icon-only button or link must have `aria-label`.
- Non-submit buttons must have `type="button"`.
- Hover styles must be inside `@media (hover: hover)`.
- The `skip-to-content` link in `template.html` must remain the first focusable element.

## Standard

This site follows the shared site standard (the `site-standard` skill: rule ids D, T, C, U, P, A, S, Q, R, V, B, Y). Opt-outs:

- **S1:** security headers can't be set on GitHub Pages; a Cloudflare response-header rule would do it.

---

## Releases

Semver: **major** = redesign · **minor** = new feature/section/page · **patch** = content or bug fix. Every version gets an annotated tag; only a **major** version (`vX.0.0`) also gets a GitHub release, whose notes are its CHANGELOG block; minor and patch versions are tags only; content-only commits (lately updates, project edits) get no version. Steps: [the release skill](.claude/skills/release/SKILL.md).

**Commit convention:** `{Type}: {description}` — `Add` `Fix` `Update` `Refactor` `Docs` `Chore`.

**Branches and PRs (V6):** a branch is `type/area-what`, lowercase with hyphens (`feat/series-picker`, `fix/menu-overlap`, `chore/standard-rollout`), with `type` one of `feat` `fix` `docs` `chore` `perf` `a11y` `refactor` `release`. One PR, one purpose; the PR title is `Type: what changed`. Delete the branch after merge.

---

## Do not

- **No hardcoded copy in `build.py` or `script.js`** — use `content/labels.md`.
- **No raw colors in CSS** — use custom properties.
- **No new CSS tokens without documentation** in `style.css` and APP.md.
- **No new icons without updating `ICON_NAMES`** in `build.py`.
- **No bare interactive elements** — every button and icon link needs `aria-label` or visible text.
- **No hover styles outside `@media (hover: hover)`**.
- **No committing without rebuilding** — `dist/` must reflect the current source.
- **No hardcoded letter-spacing** — use `var(--ls-ui)` (1px) or `var(--ls-label)` (0.5px).
- **No hardcoded tag padding or gap** — use `var(--tag-pad)` and `var(--tag-gap)`.
- **No unoptimised images** — all raster images in `assets/` must be WebP. Run `python3 build.py --optimize-images` after adding any PNG/JPG. Exceptions: `favicon.png`, `og-image.png`, `assets/monthly/`, `assets/og/`.
