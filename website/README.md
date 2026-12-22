# AETHER9 — official website

Source of the public site at **https://fenerhotspur.github.io/aether9/**.
Static, no frameworks, no paid services: `build.py` (Python 3 standard library only)
turns the content below into plain HTML in `website/_site/`.

## Folder layout

| Path | What it is |
|---|---|
| `content/updates/*.md` | Development log — **one file per update** |
| `data/changelog.json` | Changelog per internal build (Added / Changed / Fixed / Performance / Known issues) |
| `data/roadmap.json` | Roadmap phases and task statuses |
| `data/media.json` | Screenshot captions, alt text, category, build and capture type |
| `data/project.json` | Name, tagline, current status, eras, disclaimer |
| `assets/` | CSS, JS, self-hosted fonts (SIL OFL, licences included), images |
| `build.py` | Validator + generator + internal link checker |

## Commit audit (nothing gets lost)

Every push to `dev/aether9-ana` — game work included — runs the **Website** workflow:

1. `tools/audit_commits.py` compares the full Git history with the dev log and the reviewed
   ledger `data/commit_ledger.json`. Website-only commits are left out.
2. New game commits are classified automatically (area, and only the verification the commit
   itself shows) and appear at once on **/devlog/commits/** as *Auto-classified*, with their
   original message — even before anyone writes them up. Gaps are listed in the workflow
   summary as warnings, grouped by day and area (or by a `group` id in the ledger).
3. The site is built and deployed, then `tools/verify_live.py` waits for the new build on the
   real URL and checks every update page, the dev log order and the audit totals.

Verification levels — kept strictly apart:

| Level | Meaning |
|---|---|
| `editor` | Play-in-editor test |
| `packaged` | Test or measurement of a packaged Windows build |
| `simulated-input` | Scripted or injected input; no physical device |
| `physical-hardware` | A real device was used — **only** with written `evidence` in the ledger; never set automatically |
| *(none)* | The commit does not say how it was checked |

Locally: `python3 website/tools/audit_commits.py` (report), `--write` (add new commits to the
ledger as unreviewed), `--strict` (fail if anything is unreviewed or not written up).

### Reviewing new commits

1. `python3 website/tools/audit_commits.py --write`
2. In `data/commit_ledger.json`, for each new record: write an English `summary`, check
   `area`, `verification`, `evidence` and `limits`, set `"reviewed": true`. Never add a
   verification level that the commit or a committed report does not show.
3. Write one update per group (below) and set `"update": "<slug>"` on each commit it covers.
   Existing records are never rewritten — only new ones are added.

## Publish a new development update

1. Copy `content/updates/_TEMPLATE.md` to `content/updates/YYYY-MM-DD-short-name.md`
   (files starting with `_` are ignored).
2. Fill in the front matter. `category` must be one of: ENGINEERING, GAMEPLAY,
   FLIGHT SYSTEMS, COCKPIT, GRAPHICS, AUDIO, MISSIONS, ENVIRONMENTS, PERFORMANCE,
   BUG FIXES, RELEASES, PHYSICS, CONTROLS, UI, OPTIMIZATION. `commit` is the main git hash of
   the update; the other commits it covers are linked from the ledger. Updates on the same
   day are ordered by commit time automatically.
3. Screenshots: add `<id>-800.webp` and `<id>-l.webp` (≤1600 px) to `assets/media/`
   and an entry in `data/media.json` (caption, alt text, build, and whether it is an
   in-game capture, editor render or concept art).
4. If the update is a new build, add an entry at the top of `data/changelog.json`
   and update `status` in `data/project.json`.
5. Check locally: `python3 website/build.py` (open `website/_site/index.html`, or serve
   the folder with `python3 -m http.server`).
6. Commit and push to `dev/aether9-ana`. The **Website** GitHub Action validates,
   builds, checks links and deploys to GitHub Pages.

## Content rules (enforced by review, partly by `build.py`)

- Publish only changes backed by Git history, project documentation or a verified
  development report. No invented updates, no invented download links.
- Builds are named `Demo_vN` (internal). No semantic version numbers until a real
  public release exists.
- A roadmap item becomes **Verified** only after it was run and checked in a packaged
  build; existing code or assets alone are not enough.
- Label media honestly: in-game capture, editor render, AI-generated or concept art.
- Never publish private builds, config files, credentials or internal paths.

## Languages

The site is English. A translation goes in `content/updates/<lang>/` with the **same file
name**; the audit fails if its date, commit or category differ from the original and lists
untranslated updates.

## Validation

`python3 website/build.py --check` fails on: unknown category or status, invalid or
future dates, non-hash commit values, media IDs missing from `data/media.json`,
missing image files, and broken internal links.
