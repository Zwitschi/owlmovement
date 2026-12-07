# TODO

Current focus: **T1 - runnable test suite**. Deploy is live on `coreypellizzi.com` (T9/W1-W4, W6-W7, W9 done); T9/W5 needs a pull request, T9/W8 and W10 are follow-ups.
Tasks are ordered by priority; one commit per task.
Status markers and conventions: [`AGENTS.md`](AGENTS.md) § Task Management.

## T1 - runnable test suite

Goal: `python3 -m pytest -q` starts from the repo root and collects all 36 tests (finding F2).

- [ ] W1: change `tests/conftest.py:5` to `from app import create_app` — the suite no longer raises `ModuleNotFoundError: No module named 'run'`
- [ ] W2: move the `sys.path.insert(0, …)` line above the app import — collection succeeds when pytest is run from the repo root
- [ ] W3: add `pytest.ini` with `testpaths = tests` — `python3 -m pytest -q` collects without a path argument

Done when: the suite collects and runs; the remaining failure is the contact assertion owned by T3/W3.

## T2 - line endings and git attributes

Goal: one normalisation, then no recurring whole-file diffs (findings F4, F10).

- [ ] W1: add `.gitattributes` with `* text=auto eol=lf` plus binary rules for `*.png *.jpg *.gif *.ico *.webp` — `git check-attr text -- README.md` prints `text: set`
- [ ] W2: renormalise in a commit that contains nothing else (`git add --renormalize .`) — afterwards `git ls-files --eol | grep i/crlf` is empty
- [ ] W3: add `.editorconfig` with `end_of_line = lf` and `insert_final_newline = true` — saving a file in the editor leaves `git diff` empty
- [ ] W4: dedupe `.gitignore` and save it as LF, dropping the repeated `build/`, `dist/` and `*.egg-info/` lines 60-62 — `grep -c '^build/$' .gitignore` prints 1

Done when: a fresh clone shows no diff after touching a file. W2 touches every text file, so run it when no other branch is open.

## T3 - contact page contract

Goal: page, route, tests and docs describe the same contact path (findings F3, F5, F6).

- [C] W1: choose the contact mechanism — question: Netlify Forms, links-only, or Flask mail? Recommended: Netlify Forms if T9/W1 confirms Netlify serves the exported site, links-only as the fallback; Flask mail only with a Python host
- [ ] W2: apply the choice in `app/__init__.py:91-103` and `app/templates/contact.html` — no code path returns `{"status": "success"}` while discarding the message
- [ ] W3: replace `test_contact_has_form` (`tests/test_app.py:226`) with an assertion of the shipped contract — the test passes against the page as rendered
- [ ] W4: rewrite or delete `TestFormValidation` (`tests/test_app.py:332-368`) — no test asserts the removed stub
- [ ] W5: correct `docs/testing.md` (lines 23, 56, 125, 210-214, 220): drop the form claims, `--cov=run`, `pytest==7.4.0`, `pytest-flask`, and the win32/Python 3.10 banner — every command left in the document was run in this repo
- [ ] W6: state in `README.md` how a visitor reaches Corey — the paragraph matches the shipped route

Done when: `python3 -m pytest -q` is green and `grep -ri "contact form" README.md docs/` returns nothing the code contradicts.

## T4 - asset pipeline reproducibility

Goal: the icon script and the static export run in either order, and the toolchain is declared (findings F7, F8).

- [ ] W1: move the scratch directory from `build/favicon-work` to `.cache/favicon-work` and add `.cache/` to `.gitignore` — `generate_static.py` then `make_favicon.py`, and the reverse order, both succeed
- [ ] W2: warn in `generate_static.py` when `favicon.ico`, `favicon-256.png` or `apple-touch-icon.png` is missing, naming `tools/make_favicon.py` — deleting one prints the hint and still exits 0
- [ ] W3: add `requirements-dev.txt` with `pytest` and `vtracer>=1.0` — `python3 -m pip install -r requirements-dev.txt` in a clean venv installs the pipeline
- [ ] W4: add the missing trailing newline to `requirements.txt` and keep it runtime-only — `git diff --check` is silent
- [x] W5: document the build requirements (vtracer, Pillow, numpy, ImageMagick) in `tools/README.md` — "Requirements" paragraph added 2026-12-07

Done when: a clean rebuild reproduces the icons byte for byte (`md5sum app/static/images/favicon.ico` before and after) and `generate_static.py` imports no tracer.

## T5 - source artwork location

Goal: the 1.09 MB original stays in the repository but out of the published static directory (finding F9).

- [ ] W1: `git mv app/static/images/owlmovement.png assets/source/owlmovement-original.png` — `grep -rn "owlmovement.png" app/ build/` finds nothing
- [ ] W2: point `SRC` in `tools/make_favicon.py` at the new path — the pipeline rebuilds the committed icons unchanged
- [ ] W3: record the deploy size change — `du -sh build/static/images` before and after, roughly 1.1 MB smaller

Done when: the static export carries no source artwork and the icons still regenerate from the moved file.

## T6 - 16 px icon legibility

Goal: the mark stays visible on a near-black tab at 16 px (finding F1).

- [C] W1: choose the small-size treatment — question: 1-2 px cream halo behind the silhouette, opaque navy badge, or accept the current frame? Recommended: halo, because it stays invisible on light tabs and keeps the icon transparent
- [ ] W2: implement the choice in `build_favicons()` in `tools/make_favicon.py` — the 16 px frame is distinguishable on `#000`, `#1f2430` and `#fff`
- [ ] W3: rebuild and check — `identify app/static/images/favicon.ico` still lists 16/32/48/64/128, and corners stay transparent for the halo option

Done when: the 16 px entry reads on a dark tab strip and no larger frame changed appearance unintentionally.

## T7 - favicon regression tests

Goal: a template edit cannot silently drop the icon links (finding F12).

- [B] W1: add a `TestIcons` class asserting the three `<link>` tags on all five routes — blocked by T1, the suite cannot start; unblocks when T1/W3 is `[x]`
- [B] W2: assert the referenced files exist on disk and `favicon.ico` begins with `\x00\x00\x01\x00` — blocked by T1; unblocks when T1/W3 is `[x]`

Done when: removing a `<link>` line or an icon file turns the suite red.

## T8 - icon cleanup

Goal: no transparent iOS tile and no unreferenced icon files (findings F11, F13).

- [C] W1: decide the fate of the legacy `favicon.svg` — question: keep it as a brand asset or delete it? Recommended: delete, the history keeps it
- [ ] W2: flatten `apple-touch-icon.png` onto `#002E54` in `build_favicons()` — `identify -verbose` reports no alpha channel for that file only
- [ ] W3: apply W1's decision — nothing under `app/static/images/` is unreferenced, with T7/W2 guarding the wiring

Done when: every file in `app/static/images/` is used by a template or documented as a build deliverable, and the iOS tile has no alpha.

## T9 - Netlify build and deploy

Goal: pushes to `main` build through Netlify's build pipeline and publish `build/`, pull requests get deploy previews, and the live site serves every asset the templates reference (finding F14).

- [x] W1: confirm how the Netlify project is wired — answered 2026-12-07: the repo is being imported on the Sinn Consulting team, production branch `main`, and the dashboard still held no build command
- [x] W2: replace `netlify.toml` with the build command, `publish = "build"`, `[build.environment] PYTHON_VERSION = "3.13"` and the `$schema` key — file written 2026-12-07; file-based settings override the dashboard, so the import screen values are only initial defaults
- [x] W3: confirm the build log shows `pip install -r requirements.txt` and Flask 3.1.1 before the export runs — first build 2026-12-07: `Installing pip dependencies from requirements.txt`, Flask 3.1.1 and six transitive packages, then five pages generated
- [x] W4: confirm the interpreter the build image resolves from `PYTHON_VERSION` — first build: `mise python@3.13.18`, `Python version set to 3.13`, and a `cp313` markupsafe wheel; bump to `3.15` for local parity only after a build proves the image provides it
- [ ] W5: confirm a pull request produces a deploy preview and nothing reaches production — the PR gets a preview URL and the production deploy list is unchanged
- [x] W6: verify the published site serves the assets — `https://owlmovement.netlify.app`: `style.css` 200 `text/css`, `favicon.ico` 200 `image/vnd.microsoft.icon` 43485 bytes, home page carries both `rel="icon"` links
- [x] W7: document the Netlify build pipeline, the settings, verification and rollback in `docs/deployment.md` — the document was revised to the Netlify design on 2026-12-07, replacing the GitHub Actions design before it was ever implemented
- [D] W8: cache `/static/images/*` for a year with a `[[headers]]` rule — deferred: the paths are unhashed, so a rename would serve a stale icon; revisit when the asset naming question is settled

- [x] W9: attach the canonical domain to this site — 2026-12-07: the 404 came from the Matomo Worker's stale `ORIGIN_URL` (`cheerful-bombolone-0947f9.netlify.app`, a deleted site), not from DNS; fixed in `00-docs` (`zones.json` → regenerated wrangler config → deploy), apex 200, `www` 301, five pages and both icons 200 on `coreypellizzi.com`
- [ ] W10: decouple the domain from the Netlify site's generated hostname — the Worker's `ORIGIN_URL` breaks whenever the site is renamed or re-imported; acceptance: renaming the Netlify site does not take `coreypellizzi.com` down, either by a stable site name, a Netlify custom domain, or a documented one-line update path

Done when: a `main` push builds and publishes without manual steps, a PR produces a preview and no production deploy, and every referenced asset resolves on the live site.

## Deferred and blocked

- [D] T10/W1-W8: GitHub Actions publish pipeline — retired 2026-12-07, publishing goes through Netlify's build tools instead (T9); nothing was implemented, and the research that made Actions attractive is kept in `docs/deployment.md` § Alternatives considered

Items land here when a task is otherwise complete and its remainder is `[B]`, `[C]` or `[D]`.
