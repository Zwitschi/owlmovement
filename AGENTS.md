---
title: AGENTS.md
description: Instructions for AI agents working in this repository.
# applyTo: 'Use every conversation' # when provided, instructions will automatically be added to the request context when the pattern matches an attached file
---

# AGENTS.md

Instructions for AI agents working in this repository. Read this file before editing code, content, or the task trackers.

## Project

Owlmovement is Corey Pellizzi's website: a small Flask app that renders Jinja templates from two JSON files, plus a generator that exports the same pages to static HTML.

- Runtime: `python3` (3.15 on this machine), Flask 3.1.1, no database, no background jobs.
- Content source of truth: `content.json` (bio, portfolio, projects, social links) and `metadata.json` (title, description, Open Graph tags per page). Templates render these, so do not hardcode copy into `app/templates/`.
- Static export: `generate_static.py` writes `build/` (generated, gitignored).
- Icons: every icon is derived by `tools/make_favicon.py` from the blueprint `assets/source/owlmovement.svg`; edit that file, not the outputs.
- Hosting: Netlify builds and publishes the exported site at `coreypellizzi.com`, which is fronted by a Cloudflare Worker whose `ORIGIN_URL` names the Netlify host — a rename of the Netlify site silently 404s the domain. `netlify.toml`, that coupling, the verification steps and the rollback path are in [`docs/deployment.md`](docs/deployment.md).

## Documents

| File | Purpose | Audience |
| --- | --- | --- |
| `README.md` | Project overview, setup, routes, data structures, templating | humans |
| `docs/` | Focused guides: `content.md`, `metadata.md`, `static_site.md`, `testing.md` | humans |
| `TODO.md` | Open tasks and work items, plus the deferred and blocked register | agents |
| `DONE.md` | Completed task sections, newest first | agents and humans |
| `tools/README.md` | How the favicon pipeline is run and what it emits | agents |
| `AGENTS.md` | This file | agents |

`docs/` describes the site as it is. Backlog, plans, findings, and "remaining work" belong in `TODO.md`, never in `docs/`.

## Task Management

Tracking rules, in the order an agent needs them.

### 1. Get approval before changing files

Reading code, running read-only commands, and answering questions need no approval.

Before any change other than writing the plan into `TODO.md`, present the plan and wait for an explicit approval such as `ok`, `go`, or `yes`; treat any other reply, including `next`, as a request to revise the plan and ask again. On `no`, `stop`, or `cancel`, abandon the change and go back to planning. If the reply changes the request, update the plan in `TODO.md` and ask again. If the reply is neither a listed approval word nor a clear refusal, treat it as a question: answer it, do not change any files, and ask for an explicit approval word.

The closeout sweep in section 7 is the only exception to this rule: it edits `TODO.md` and `DONE.md` without waiting for approval, because it records work that was already approved.

### 2. One place for open work, one place for history

- `TODO.md` holds open work only: every task and every work item stays there until it is finished.
- `DONE.md` holds finished work. A task section moves there whole and keeps its outcome and evidence.
- Plans live in `TODO.md`. Never keep the only copy of a plan in chat, a commit message, or a scratch file.
- Do not maintain a second in-memory task list alongside `TODO.md`. If you use one, sync it from the file before you report progress, and write back before you stop.

### 3. Task and work item identifiers

A task is a `##` heading with a permanent identifier and a short goal:

```markdown
## T4 - asset pipeline reproducibility
Goal: `generate_static.py` and the icon script can run in any order.
```

Work items sit under it, numbered from `W1` inside each task:

```markdown
- [ ] W1: move the favicon scratch directory out of `build/` — `rm -rf build .cache` then both scripts succeed
```

- Reference an item as `T4/W1`. Identifiers are permanent and never reused after a task moves to `DONE.md`.
- One action per line. A line that needs "and" to describe two outcomes is two work items.
- Keep the action in the first clause and the proof in the second, so the line can be checked without reading the code.

### 4. Work item status fields

The marker inside the brackets is the status field. It is the only thing that tells the next agent whether an item can be picked up.

| Marker | Status | Meaning | Required annotation on the line |
| --- | --- | --- | --- |
| `- [ ]` | Open | planned, actionable now | none |
| `- [A]` | Active | being worked in the current session | current step, if the session may end before the item does |
| `- [B]` | Blocked | cannot proceed because something outside the repo is missing | `blocked by <what>; unblocks when <condition>` |
| `- [C]` | Decision needed | cannot proceed without a user answer | the question in one line, plus the recommended option |
| `- [D]` | Deferred | deliberately postponed, not blocked | `deferred: <reason>; revisit when <condition>` |
| `- [x]` | Done | performed **and** verified | the command or check that proved it |

Rules that keep the markers honest:

- Exactly one marker per item. An item carrying two markers is a status change nobody made.
- `[B]`, `[C]`, and `[D]` are meaningless without their annotation. An unannotated one is read as `[ ]` and will be picked up by the next agent.
- `[x]` without a verification command that actually ran is not done. Keep `[A]` and say what is missing.
- Mark `[A]` when work starts and `[x]` in the same change that finishes it, not at the end of the session.
- A defect found while working becomes its own work item, not a sentence in a status report.

### 5. Deferred and blocked register

Open items that cannot be worked stay visible. When a task section would otherwise be complete apart from items that are `[B]`, `[C]`, or `[D]`, move those lines into a `## Deferred and blocked` section at the end of `TODO.md`, keep their identifiers, and move the rest of the section to `DONE.md`.

A task may not stay in `TODO.md` because it is old. Either its work is done or its remainder is a register line with an unblock condition.

### 6. Finishing a task

A section moves to `DONE.md` only when:

1. every item is `[x]`, or the remainder is in the register;
2. the verification commands below passed against the final state;
3. the commit that contains the move is ready to push.

When moving it: delete the section from `TODO.md`, keep its identifiers and its evidence, write the entry at the top of `DONE.md` under `## YYYY-MM-DD - <title>`, and state outcomes rather than intentions. Fix any anchors that pointed at the removed section.

### 7. Closeout sweep

Do this unprompted before ending a work session. This is the exception to the approval rule in section 1, so it needs no approval: it only edits `TODO.md` and `DONE.md` to record work that was already approved.

1. read `TODO.md` top to bottom and list sections whose items are all `[x]`;
2. move date-gated or blocked leftovers into the register with a reason and a revisit condition;
3. move the finished sections into `DONE.md`;
4. update the "Current focus" line at the top of `TODO.md` to the next open task;
5. confirm `git status` shows only intended changes.

### 8. Bookkeeping is part of the commit

A commit that leaves the trackers describing a different repository is unfinished. Changing behaviour updates `TODO.md` statuses; closing the last item of a task also updates `DONE.md`.

### 9. Tracker state

`TODO.md` has followed this convention since 2026-12-07. Older notes, commit messages and `DONE.md` entries may refer to findings `F1`-`F14`; each task's `Goal:` line names the findings it closes, so an `F` number still leads to its task.

The four decisions that gate T3, T6, T8 and T9 are the first work item of each task, marked `[C]` with the question and the recommended answer.

## Task workflow

- Work one work item at a time: mark it `[A]` when you start, `[x]` in the same change that finishes it, with the verification command that proved it.
- Commit often — ideally one commit per work item, and always before starting the next task. A finished task must never sit uncommitted at the end of a session.
- Use Conventional Commits: `<type>: <summary>`, e.g. `feat: add multi-category project filter`, `docs: link docs index from README`, `fix: correct 404 handler template`. Use at least `feat`, `docs`, `fix`; `chore`, `refactor`, `test`, `build`, `ci` are fine when they fit better.
- Use Semantic Versioning (`MAJOR.MINOR.PATCH`) for releases.

## Releases and version tags

- When a task is finished, check whether related tasks should also be finished first; bundle them into one release rather than tagging twice.
- Decide the next version from the change:
  - `patch` — bug fixes, copy/metadata corrections, internal cleanups with no behaviour change.
  - `minor` — new pages, routes, features, or content sections added backwards-compatibly.
  - `major` — removed routes or pages, restructured JSON contracts, or anything breaking existing URLs or data expectations.
- Tag the release commit `vMAJOR.MINOR.PATCH` (annotated: `git tag -a v0.2.0 -m "v0.2.0"`).
- Ask user for confirmation before pushing the release.
- Push the release: `git push --follow-tags`.

## Commands

| Purpose | Command | Notes |
| --- | --- | --- |
| Dev server | `python3 app.py` | Flask debug on port 5000 |
| Static export | `python3 generate_static.py` | deletes `build/` first, then rewrites pages and copies `app/static` |
| Rebuild icons | `python3 tools/make_favicon.py` | needs `pip install -r requirements-dev.txt` and ImageMagick; `--preview` stops after the transparent PNG |
| Rebuild card images | `python3 tools/make_card_images.py` | needs ImageMagick; reads `content.json` and writes `app/static/images/cards/` |
| Purge the edge cache | `python3 tools/purge_cache.py` | needs `CLOUDFLARE_ZONE_ID` and a purge token in `.env`; the same purge runs automatically after each deploy (`plugins/purge-edge-cache/`) |
| Tests | `python3 -m pytest -q` | 60 tests, `testpaths` pinned by `pytest.ini` |
| Serve the export | `python3 -m http.server 8000 --directory build/` | run `generate_static.py` first |
| Inspect the icon | `identify app/static/images/favicon.ico` | expect 16, 32, 48, 64, 128 |
| Preview a vector | `magick -background none assets/source/owlmovement.svg -resize 256x256 /tmp/preview.png` | composite over a background before judging transparency |

Order matters: run `tools/make_favicon.py` before `generate_static.py`, because the static generator wipes `build/` and the icon pipeline keeps its scratch output there (T4).

## Repository map

| Path | What lives there | How to treat it |
| --- | --- | --- |
| `app.py` | Entry point; runs the dev server | edit freely |
| `app/__init__.py` | `create_app()`, all routes, JSON loading | routes and page data wiring |
| `app/templates/` | Jinja templates, `_base.html` carries `<head>` and asset links | add pages here, keep copy in JSON |
| `app/static/css/style.css`, `app/static/js/main.js` | Styling and small interactions | no build step, edit directly |
| `app/static/images/` | Site images plus the derived icon set | `favicon.ico`, `favicon-256.png`, `apple-touch-icon.png` and `owl-mark.svg` are generated from the blueprint; keep source artwork out of here |
| `app/static/images/cards/` | Web-sized WebP variants of every image `content.json` references, served through the `card_webp` filter and a `<picture>` source | generated; rerun `tools/make_card_images.py` instead of editing |
| `assets/source/` | Source artwork the pipeline reads: `owlmovement.svg` (the blueprint every icon is built from) and `owlmovement-original.png` (the raster it was traced from) | never published |
| `assets/source/backgrounds/` | Generated page backgrounds and band patterns, their prompts and seeds in `prompts.json` | never published; the copies that ship go to `app/static/images/backgrounds/` |
| `app/static/images/backgrounds/` | The band patterns, dividers and strips the CSS loads, each as AVIF, WebP and JPEG | set per page through `--band-image`; regenerate rather than editing |
| `assets/source/design/` | Layout prototype and before/after screenshots | never published |
| `content.json`, `metadata.json` | All page copy and SEO metadata | the source of truth for text |
| `tests/` | pytest suite, fixtures in `conftest.py` | see T1 before running |
| `app/icons.py` | Brand marks for social and platform links, vendored from simple-icons (CC0-1.0), plus the hostname lookup | edit the path data only when a brand changes its mark |
| `tools/make_favicon.py` | Crop, alpha, vector trace, ICO packing | regenerate rather than hand-editing icons |
| `tools/make_card_images.py` | WebP variants of the content images, 400/800 px for stills and one file for animations | regenerate rather than hand-editing |
| `plugins/purge-edge-cache/` | Netlify build plugin that purges the Cloudflare edge cache in `onSuccess` | runs on Netlify only; `tools/purge_cache.py` is the manual path |
| `generate_static.py` | Static site export | never edit `build/` by hand |
| `build/` | Generated output, gitignored | throw it away and regenerate |
| `docs/` | Human-facing guides | describes current state, not the backlog |

## Conventions

- Python follows PEP 8 with 4-space indentation and single quotes. Templates use 4-space indentation as well, with Jinja blocks nested one level deeper. Match the file you are editing instead of reindenting it.
- Content changes go into `content.json` or `metadata.json`. Templates only render.
- Page-specific styling hangs off `<body class="{% block body_class %}{% endblock %}">`; a template opts in by overriding `body_class`, and the CSS scopes its rules under that class so a restyle can land one page at a time (`T15`).
- New page means a route in `app/__init__.py`, a template, an entry in `metadata.json`, and a line in the route list inside `generate_static.py`.
- Assets referenced from templates use `url_for('static', filename='...')`; the static export rewrites these to `/static/...`.
- Keep the existing link tags in `_base.html`: `favicon.ico` (`sizes="any"`), `favicon-256.png`, `apple-touch-icon.png`. They are covered by task T7 (no regression test yet).
- Secrets: `config.py` falls back to a development `SECRET_KEY`. Production must set `SECRET_KEY` in the environment. Never commit `.env` or credentials.
- Line endings: 30 tracked files are committed as CRLF and 6 as LF, and there is no `.gitattributes`. Editing a CRLF file can turn into a whole-file diff, so check `git diff --stat` before staging and prefer a focused commit over a reformat (T2 fixes this).
- `requirements.txt` lists Flask only. `vtracer` and ImageMagick are needed to rebuild the SVG and ICO and are not declared anywhere yet (T4).

## Verification before marking anything done

Run every option that applies to the change, and record each command you ran on the work item:

1. `python3 -m pytest -q` for route, metadata, and template behaviour; it runs green and takes well under a second.
2. `python3 generate_static.py` for template or asset changes, then confirm the new files appear in `build/static/`.
3. `identify app/static/images/favicon.ico` plus a visual check at 16, 32, 64, and 128 px for icon changes.
3a. `python3 tools/make_card_images.py` after changing an image `content.json` references, then confirm the variant appears in `app/static/images/cards/` and renders on the card.
4. A Flask test client request for anything served: `client.get('/static/images/...')` must return 200 with the right content type.
5. For copy-only changes, confirm the text renders on the affected route and the string comes from JSON.

If a check cannot run, leave the item `[A]` or `[C]`, write the failing command and its error into `TODO.md`, and say what is missing.

## Known traps

| Trap | Symptom | What to do |
| --- | --- | --- |
| `POST /contact` returns 405 | a client or script posts to the contact page | expected: the page is links-only by decision (T3), and `TestRoutes::test_contact_route_rejects_post` holds it |
| `generate_static.py` deletes `build/` | icon pipeline scratch files vanish | run `tools/make_favicon.py` first, or fix T4 |
| `vtracer` API differs from the README snippet | `AttributeError: convert_image_to_svg_py` | use `vtracer.convert_file(src, dst, vtracer.Config(...))` |
| `from PIL import Image, Filter` | `ImportError` | the filter module is `PIL.ImageFilter` |
| Flask not installed for the system interpreter | `ModuleNotFoundError: No module named 'flask'` | `python3 -m pip install --user 'Flask==3.1.1'` |
| Icon previews look wrong on a dark background | a correct transparent SVG appears as a dark block when composited over `#111` | check alpha numerically (`getpixel` at a corner returns `(0,0,0,0)`) before concluding the trace lost its transparency |
| 256 px inside the `.ico` | icon file jumps from 42 KB to ~128 KB | 256 px ships as `favicon-256.png`, not in the `.ico` |
| `git status` lists every file as modified after a renormalisation | the index keeps the old CRLF size in its stat cache | `git add -u` refreshes it; `git diff` was already empty |

## What not to do

- Do not edit `build/` or treat it as a source. Regenerate it.
- Do not add page copy to templates while `content.json` is the configured source.
- Do not commit generated icons by hand-editing them; change the pipeline and rebuild.
- Do not mark a work item `[x]` because the code looks right. Run the check.
- Do not put backlog, findings, or TODO pointers into `docs/`; those belong in `TODO.md`.
- Do not reformat unrelated files in a commit, and do not reorder or rewrite entries in `DONE.md`.
- Do not commit `build/`, `.env`, secrets, or interpreter caches.
- Do not force-push shared branches or rewrite pushed commits.
