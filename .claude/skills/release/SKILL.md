---
name: release
description: Pre-push checklist and release workflow (rebuild, changelog, tag, GitHub release) for the brutal portfolio. Use before pushing or shipping a release.
---

## Pre-push checklist

### Build
- [ ] `python3 build.py` passes, including its smoke check (22 expected files)
- [ ] `dist/` is rebuilt and committed with the source; `git status` shows only intended changes (a stray `assets/og/` or `.build-cache.json` change means a font, accent or drawing input moved)
- [ ] New raster images in `assets/` are WebP (`python3 build.py --optimize-images`; not `favicon.png`, `og-image.png`, `assets/monthly/`, `assets/og/`)

### Content and design
- [ ] All visible text is in `content/*.md`; none in `build.py`, `template.html`, `script.js` or `style.css`
- [ ] No raw colours or magic numbers in CSS; new tokens are in the comment block at the top of `style.css` and in APP.md
- [ ] Every icon-only control has an `aria-label`; non-submit buttons have `type="button"`; hover rules sit inside `@media (hover: hover)`; the skip link is still first
- [ ] New icons are in `ICON_NAMES` in `build.py`
- [ ] Preview (`cd dist && python3 -m http.server 9001`): home, work, a project, play, reference and style render; console clean; light and dark themes both work

### Docs
- [ ] New command → COMMANDS.md; new content format, page or token → APP.md
- [ ] Anything a reader can see → CHANGELOG.md under UNRELEASED
- [ ] Shipped items removed from FUTURE.md

## Release workflow

Content-only commits (lately updates, project edits) get no version.

1. **Version** (in the change's own PR): move UNRELEASED in CHANGELOG.md to a block headed `## YYYY-MM-DD (vX.Y.Z)` with a one-sentence summary, then bullets.
2. **Tag** (after it merges): `vX.Y.Z`, annotated, on the merge commit on `main`, message `vX.Y.Z`. Never tag a branch commit; never move or reuse a tag.
3. **Release (major versions only):** a major (`vX.0.0`) gets a GitHub release, titled `vX.0.0`, notes the CHANGELOG block verbatim, marked latest. Minor and patch versions are tags only: no release.

The sandbox can't push tags, so Claude gives cube these commands with the merge SHA filled in:

```sh
git checkout main && git pull
git tag -a vX.Y.Z <merge-sha> -m "vX.Y.Z" && git push origin vX.Y.Z
# majors only:
# majors only (vX.0.0):
gh release create vX.0.0 --title vX.0.0 --notes-file <(scripts/release-notes.sh X.0.0) --latest
# fix an existing release's notes:
gh release edit vX.0.0 --notes-file <(scripts/release-notes.sh X.0.0)
```

| Part | When to increment |
|---|---|
| MAJOR | Redesign |
| MINOR | New feature, section or page |
| PATCH | Content update or bug fix |

**Commit convention:** `{Type}: {description}` — `Add` `Fix` `Update` `Refactor` `Docs` `Chore`.
