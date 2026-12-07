# TODO

Current focus: **T22 - Music page**, which starts with its branch. T17-T21 closed on 2026-12-07; the register below holds `T9/W5` (which T22/W12 unblocks), `T9/W10`, `T13/W6` and `T10`.
Tasks are ordered by priority; one commit per task.
Status markers and conventions: [`AGENTS.md`](AGENTS.md) § Task Management.

## New Page: Music

- [ ] Create a branch for the Music page development
- [ ] Add a new page for Music
- [ ] Update `metadata.json` with the Music page entry
- [ ] Update `app/__init__.py` with the Music page route
- [ ] Create a template for the Music page
- [ ] Add styling for the Music page in `app/static/css/style.css`
- [ ] Add content for the Music page in `content.json`
- [ ] Make sure the link on "Owl Movement Music" showcase on the main page, link on the biography page, and in portfolio points to the new Music page
- [ ] Create a unique background image for the Music page
- [ ] Run the development server and verify the Music page is accessible and displays correctly
- [ ] Commit and push the changes for the Music page development
- [ ] Create a pull request for the Music page development, and ensure it is reviewed and merged

## T22 - Music page
Goal: a page of its own for the music, reachable from the home showcase, the bio and the portfolio, opening on its
own dimmed pattern like the rest of the site.

Content comes from what already exists — the Spotify artist page, the two SoundCloud accounts and the music
entries in `portfolio_items` — so the page adds no claim the site does not already make.

- [x] W1: create the working branch — `git switch -c feat/music-page` is the base every later item commits to — `feat/music-page` branched from `main` at `7d4306f`
- [x] W2: add the `music` block to `content.json` — platforms and releases, with the Spotify and SoundCloud URLs — 42 lines: a heading, an intro, three platforms and two releases, all built from URLs the site already published
- [x] W3: add the `music` entry to `metadata.json` — title, description, canonical `https://coreypellizzi.com/music`, Open Graph tags — title `Music - Owl Movement & Corky Time`, its own description, og_image, og_url and canonical
- [x] W4: add the `/music` route to `app/__init__.py` — it renders the template with the music block — `load_content()` returns the block as `MUSIC`, the route passes it with its metadata and the social links
- [x] W5: write `app/templates/music.html` — page band, a platform row and a release grid, built from the shared card primitives — band, intro, three platform cards with brand marks, two release cards with `<picture>` sources and stream buttons
- [x] W6: style what the shared primitives do not cover — one `.page-music` scope, no new colours or sizes outside the tokens — `.music-section`, `.platform-list`, `.release-grid` only; `TestDesignSystem` still passes, so no new colour or size slipped in
- [x] W7: add `/music` to the route table in `generate_static.py` — `build/music.html` appears after an export — six pages in `build/`, `/music.html` among them
- [x] W8: point the three existing links at the page — the home "Owl Movement Music" card, the bio's featured list and the portfolio's "Owl Movement Collection" item all reach `/music` — the bio reads the same `featured_projects` entry, so it followed without an edit; internal links no longer open a new tab
- [x] W9: generate the page pattern and wire it — a dimmed band image as avif, webp and jpg, set through `--band-image` on `.page-music` — `bg-music-dim` (lute, hand drums, owl and feathers, seed 1554852003), mean luminance 0.024 so the copy measures well past 4.5:1; avif 66 KB, webp 105 KB, jpg 275 KB
- [x] W10: verify — `python3 -m pytest -q` green with a test per new surface, `python3 generate_static.py`, 200 from `/music` on the dev server and from the export, screenshots at 1280 px and 390 px — 69 tests pass with nine new `TestMusicPage` cases; `/music` answers 200 on the dev server and `/music.html` from the export; captured at both widths, header holds one line at 390 px with the extra link
- [x] W11: commit and push the branch — `git push -u origin feat/music-page` — pushed; the branch is one commit ahead of `main`
- [C] W12: open the pull request — the compare URL is https://github.com/Zwitschi/owlmovement/pull/new/feat/music-page, which needs a GitHub login; question for the owner: open it, or should I have pushed with a token? Once it exists, the deploy preview URL confirms `T9/W5` and both close together

## Deferred and blocked

Items land here when a task would otherwise be complete and its remainder is `[B]`, `[C]` or `[D]`.

- [D] T13/W6: replace the two three-up card grids (home "Featured Work", `/projects` "Featured Shows") with flat editorial lists — deferred by the owner 2026-12-07; revisit when the home page is next redesigned
- [B] T9/W5: confirm a pull request produces a deploy preview and nothing reaches production — blocked by no pull request existing on the repository; unblocks when a PR is opened against `main`
- [D] T9/W10: decouple the domain from the Netlify site's generated hostname — deferred: the coupling is documented and the fix is three commands; revisit when the site is renamed again or a second environment is added
- [D] T10/W1-W8: GitHub Actions publish pipeline — retired 2026-12-07, publishing goes through Netlify's build tools instead (T9); nothing was implemented, and the research that made Actions attractive is kept in `docs/deployment.md` § Alternatives considered
