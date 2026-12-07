# DONE

This file contains all completed tasks for the project, moved here from the [TODO.md](TODO.md) file for record-keeping and reference.

## 2026-12-07 - The test suite gates pull requests

Outcome: a pull request that breaks a test or the static export now fails a check instead of relying on someone
running the suite by hand. GitHub previously saw only Netlify's three inspectors, which confirm a preview built and
list what changed but execute none of the code.

- W1: `.github/workflows/tests.yml` runs `python -m pytest -q`, then `python generate_static.py`, then asserts every
  page reached `build/`. Triggers: pull requests, pushes to `main`, manual dispatch. Python 3.13, the version
  `netlify.toml` pins for the build image; pip cache keyed on both requirements files; `permissions: contents: read`
  and no secrets, so fork pull requests run it too; one run per ref with superseded runs cancelled.
- W2: `requirements-dev.txt` gained `Pillow>=11`. The luminance assertions in the tests import it, and neither
  requirements file declared it — it had worked only because the system interpreter carries it. `tools/make_card_images.py`
  had the same undeclared dependency.
- W3: proven in a throwaway venv installing only the two requirements files — Flask 3.1.1, pytest 9.2.0, Pillow
  13.0.0, vtracer 1.0.0 — where the suite reported 74 passed and the export wrote all six pages.
- W4: PR #5 merged as `60343df`. The check "pytest and export" reported **success** on the pull request, and the
  `push` run on `main` that followed also reported success, so both triggers are live.

`docs/deployment.md` gained a "Checks on a pull request" section separating what Netlify's inspectors do from what
the workflow does, and noting that a new page must be added to the page list the final step checks.

## 2026-12-07 - The domain no longer names the Netlify site

Outcome: `coreypellizzi.com` reaches Netlify through a hostname this zone owns, `origin.coreypellizzi.com`. The
`.netlify.app` name survives in exactly one DNS record, so renaming or re-importing the Netlify site is a
one-record edit instead of the silent 404 that hit the domain on 2026-12-07.

Closes the register item `T9/W10`. What changed:

| Record | Type | Points at | Proxy |
| --- | --- | --- | --- |
| `origin.coreypellizzi.com` | CNAME | `owlmovement.netlify.app` | **off** — a proxied record would send the Worker's subrequest back into this zone |
| `www.coreypellizzi.com` | CNAME | `origin.coreypellizzi.com` | on, still 301 to the apex |
| `coreypellizzi.com` | CNAME | `apex-loadbalancer.netlify.com` | on, unchanged |

- W1: the owner chose `origin.coreypellizzi.com`, mirroring `origin.allucanget.biz` in the same infra repository.
- W2: the DNS-only CNAME was created through the Cloudflare API (`1204cc461cd0fdff90a3133ec8f408b9`).
- W3: the hostname became a Netlify `domain_aliases` entry for the site, which is what makes Netlify answer it and
  issue a certificate; it now answers 200 with `server: Netlify`.
- W4: `www` repointed at the origin host (`5894d739fe242bf76a2e341ff2f75c24`).
- W5: the Worker's `ORIGIN_URL` in `00-docs` was one line in `zones.json`; the wrangler config was regenerated,
  `--check` and that repository's tests passed, and the Worker deployed as version
  `1f2e2a25-e691-46a2-a034-5f2e7ce99c6f` (commit `c008bdb` there).
- W6: `VENDOR.md` in that repository lost the stale `cheerful-bombolone-0947f9.netlify.app` row it still carried.
- W7: verified — `grep owlmovement.netlify.app` over `zones.json`, every `wrangler.*.toml` and `VENDOR.md` returns
  nothing; apex and `origin.` both answer 200 for `/music`; `www.` answers 301 to the apex; the stylesheet still
  arrives through the Worker with `server: cloudflare`.
- W8: `docs/deployment.md` § Custom domain now documents the request path, the three records, why the origin must
  stay unproxied, the one-record rename procedure and the diagnosis order.

Verified with `python3 -m pytest -q` (74 passed) after the doc change, and live requests to all three hostnames.

## 2026-12-07 - "Corkyverse" retired from the copy

Outcome: five occurrences of the invented umbrella name are gone; the copy now says Owl Movement, which is what the
music actually is and what a visitor can search for.

- `content.json` — the music heading (`Original music from Owl Movement`), the "Owl Movement Music" card
  description and the "Original Music" project description, which had leaned on the word twice.
- `metadata.json` — the `/music` Open Graph description, so link previews match the page.
- `assets/source/design/prototype.html` — the archived layout mock, so a search for the old name returns nothing.

Left alone deliberately: "Corky Time", "Corky Merchandise Store", "Corkytube" and the handles — those are the
names of things, not the umbrella term that was retired.

Verified with `grep -rn -i corkyverse` over the tracked files returning nothing, `python3 -m pytest -q` (74 passed,
two new `TestRetiredBranding` cases so the name cannot creep back in), and a rebuilt export with zero occurrences.

## 2026-12-07 - One site name in every page title

Outcome: no page names the brand twice in its `<title>`. The home page had named it three times over.

`_base.html` rendered `<title>{{ title }} - Corey Pellizzi</title>` while every `metadata.json` title already ended
with the brand, so the suffix doubled on five pages and the home page read `Corey Pellizzi - Comedian, Producer,
Musician & Director - Corey Pellizzi`.

- W1: the suffix is now added only when the title does not already contain `Corey Pellizzi`, so metadata stays the
  source of truth and an entry may end with the brand or omit it. `TestPageTitle` holds every page to exactly one
  occurrence across three cases (count, suffix added only when missing, no doubled separator). `docs/metadata.md`
  gained a "Title rule" section so the next entry follows the same shape.

Verified with `python3 -m pytest -q` (72 passed), `python3 generate_static.py`, and the live site after the merge:
`/`, `/bio`, `/portfolio`, `/projects`, `/contact` and `/music` each name the brand once. PR #3 merged as `b0a2fba`.

## 2026-12-07 - Music page

Outcome: `/music` exists as a page in its own right, reachable from the header, the home showcase, the bio and the
portfolio, and it opens on a pattern of its own. It also produced the repository's first pull request, which closed
the last blocked register item.

- W1: branch `feat/music-page` off `main` at `7d4306f`.
- W2: `content.json` gained a `music` block — a heading, an intro, three platforms and two releases, all built from
  URLs the site already published (Spotify artist page, the two SoundCloud accounts, the portfolio's music items).
- W3: `metadata.json` gained its own entry: title, description, keywords, Open Graph tags, canonical
  `https://coreypellizzi.com/music`.
- W4: `/music` route; `load_content()` returns the block as `MUSIC`.
- W5: `app/templates/music.html` — page band, platform row with brand marks, release grid with `<picture>` sources.
- W6: `.music-section`, `.platform-list`, `.release-grid` and the `.page-music` band only; `TestDesignSystem`
  still passes, so no new colour or type size entered the stylesheet.
- W7: `/music` in the export route table; `build/music.html` ships and appears in `sitemap.xml`.
- W8: the home card, the bio list (same JSON entry, so it followed for free) and the portfolio collection all point
  at `/music`; internal links stopped opening a new tab.
- W9: `bg-music-dim` — lute, hand drums, owl and feathers, seed 1554852003, mean luminance 0.024 — shipped as
  avif (66 KB), webp (105 KB) and jpg (275 KB) and wired through `--band-image`.
- W10: 69 tests pass with nine new `TestMusicPage` cases; `/music` 200 on the dev server and `/music.html` from the
  export; screenshots at 1280 px and 390 px, the header holding one line with the extra link.
- W11: pushed to `origin/feat/music-page`.
- W12: PR #2 is open and mergeable (17 files). Netlify's three checks ran and report neutral. The deploy preview at
  `deploy-preview-2--owlmovement.netlify.app` serves the branch build — `/music` 200 carrying `page-music`, the band
  and sixteen brand marks — while `coreypellizzi.com/music` still answers 404.

**Register item `T9/W5` closed here too.** The question it asked — does a pull request produce a deploy preview, and
does anything reach production — is answered by this PR: the preview exists and builds the branch, production is
untouched.

## 2026-12-07 - One header, Spotify everywhere, brand marks from simple-icons

Outcome: the header carries the same navigation and an Instagram link on every page, the Spotify artist page is
reachable from wherever music is sold, and social and platform links show the recognisable brand mark.

**T17 - one header.** `.navbar` is one rule set and `_nav.html` the only header markup; the navbar container was
narrowed to the 1200 px measure the rest of the site uses, which leaves room for the mark and keeps the row on one
line at 390 px. The Instagram link reads its destination from `content.json`, carries the brand mark at 18 px and
`aria-label="Instagram"`, and the 404 and 500 pages now receive the social links they render.

**T18 - Spotify.** `https://open.spotify.com/intl-de/artist/367DsRThjCifIkh8BN3y0j` is in the footer follow list on
every page, under *More Platforms* on `/contact`, and on the *Original Music* card on `/projects`. Three lines
added to `content.json`, so the copy still lives in one place.

**T19 - icons.** `app/icons.py` holds eleven marks vendored from simple-icons (CC0-1.0, retrieved 2026-12-07) —
instagram, spotify, soundcloud, youtube, twitch, tiktok, facebook, x, kofi, imdb and spreadshirt for the merch
shop. `_icons.html` renders one as an inline SVG in `currentColor`, and `icon_for_url()` maps a link's hostname to
its mark, so no template names a brand and no page load calls a CDN. The data is registered as a Jinja global
rather than a context processor, because an imported macro does not inherit the render context.

Verified with `python3 -m pytest -q` (48 passing at the time, eight new cases across `TestSpotify` and `TestIcons`),
markup counts per page (10 marks on a page without link lists, 20 on `/contact`, 22 on `/projects`), screenshots of
the header at 1280 px and 390 px, and a footer capture showing all nine platforms.

## 2026-12-07 - Cloudflare cache purged on deploy

Outcome: a deploy is visible at the edge immediately. Pages were already safe, because Netlify serves them with
`max-age=0` and Cloudflare answers `DYNAMIC`; the risk was `/static/*`, which the edge holds for four hours, so a
restyle could sit behind the previous stylesheet.

- W1: measured the live headers — pages `public, max-age=0, must-revalidate` and `DYNAMIC`, assets
  `public, max-age=14400, must-revalidate` and cached.
- W2: chose a local Netlify build plugin over a Worker endpoint or a dashboard webhook, because `onSuccess` is
  the only hook that fires after the deploy is published. Purging during the build would be undone by traffic
  refilling the cache from the old origin before the new files landed.
- W3: `plugins/purge-edge-cache/` wired through `[[plugins]]` in `netlify.toml`; it purges the whole zone, skips
  without credentials, and never fails a deploy that is already live. `tools/purge_cache.py` does the same by
  hand and reads `.env`. Credentials and the method are documented in `.env.example` and
  `docs/deployment.md` § Cache invalidation.
- W4: run against the live zone, the plugin reported `Edge cache purged`, and a request straight after a purge
  returned `cf-cache-status: MISS` where the cached copy had been. Observing a real deploy is still blocked on
  `T9/W5` (no pull request exists), so that half stays a register line.

Verified with `python3 -m pytest -q` (60 passed, six new `TestCachePurge` cases covering the netlify.toml wiring,
the plugin files, the `onSuccess` export, the credential guard and the purge payload), plus the two live purges
above.

## 2026-12-07 - Design system audit, AVIF backgrounds, divider bands

Outcome: the stylesheet has one palette and one type scale, the backgrounds travel in the format that saves the
most bytes, and the two longest pages split their content with a full-bleed band like the home page does.

- W1 audit: no hex value survives outside `:root`, and every functional colour is a token with alpha — the two
  strays were a tag tint still using the pre-palette `#f7b801` and a black overlay, now `--amber` and `--ink`.
  Twenty-one ad-hoc font sizes collapsed to twelve steps (0.72, 0.8, 0.9, 1, 1.1, 1.2, 1.3, 1.5, 2, 2.4, 3.4,
  4.6 rem). `TestDesignSystem` now holds both rules.
- W2: eight backgrounds ship AVIF, WebP and JPEG, offered through `image-set()` in that order. Encoded with
  libsvtav1 at crf 40 for the band patterns and 38 for the dividers and strips: patterns fall from 72-77 KB of
  WebP to 42-48 KB of AVIF, the strips from 64 and 49 KB to 56 and 39 KB. A page load fetches the `.avif`.
  ImageMagick on this machine has no AVIF delegate, so the pipeline uses `ffmpeg`.
- W3: `/portfolio` runs `divider-frames` (owl eyes inside printed frames, seed 336012167) under its page band;
  `/projects` runs `divider-branch` (owls on a paisley branch, seed 1413443166) between "Featured Shows" and
  "Other Projects". Both bleed to 100vw — the body carries `overflow-x: clip` so the bleed cannot scroll
  sideways — and both drop to 84 px on a phone.

Verified with `python3 -m pytest -q` (54 passed, six new `TestDesignSystem` cases covering the palette, the type
scale, the three formats per background, AVIF beating WebP, the divider placement and the overflow guard),
`python3 generate_static.py`, a 200 from every page and every image format in the exported build, and screenshots
at 1280 px and 390 px.

## 2026-12-07 - One poster layout for every page

Outcome: `/bio`, `/portfolio`, `/projects` and `/contact` no longer look like the old site wearing new colours.
Each opens on an ink band with its title and a lede drawn from `metadata.json`, sits on the chalk ground, and uses
the same hairline cards, left-aligned headings and accent link colour as the home page. Every page now carries one
generated pattern, dimmed until the copy on top measures above 5:1.

- W1: `body_class` on the four templates (`page-bio`, `page-portfolio`, `page-projects`, `page-contact`), which is
  what lets the band patterns be scoped one page at a time.
- W2: the poster primitives moved out of `.page-home` into shared rules — featured band ground, hairline
  `.project-card`, `.portfolio-item`, `.featured-item` and `.project-detail` cards, the link underline, and the
  button hover colour (the hardcoded `#d99c00` became `var(--tan)`). Card action buttons became ghost hairlines to
  match "Learn More", the four dead page-title rules and `.section-subtitle` went with the old headings, and two
  duplicated rule pairs were merged.
- W3: `.page-band` — ink ground, chalk title, paper lede, 3 px berry rule, gradient scrim.
- W4: three patterns generated locally on krea2_turbo_nvfp4 at 1920x1080 with a deliberately dimmed palette:
  `bg-bio-dim` (owl faces half in shadow, seed 862991795), `bg-portfolio-dim` (lattice of frames and owl eyes,
  seed 55490605) and `bg-contact-dim` (paisley feathers, seed 1978930469). Prompts, seeds and the export step are
  in `assets/source/backgrounds/prompts.json`.
- W5: shipped as `pattern-{bio,portfolio,contact}` webp (72-77 KB) plus jpg fallback, cropped to 1920x640 from the
  16:9 renders and wired through a per-page `--band-image` custom property.
- W6: `/projects` got the owl crowd that had been generated and never used. It measured a 99th-percentile
  luminance of 0.84, far too bright to scrim, so it ships dimmed to 0.09 as `pattern-projects`.
- W7: verified — 45 tests pass including five new `TestPageBands` cases (body class, band plus lede, files present,
  mean luminance under 60/255, home keeps its two strips), `generate_static.py` rebuilds with the patterns copied,
  every route answers 200 from the dev server and from the exported build, and screenshots were taken at 1280 px
  and 390 px. The contrast check puts chalk text at 6.4:1 and paper at 5.5:1 against the brightest pixel of the
  worst band, behind the 0.52 scrim at its lightest end.

## 2026-12-07 - Dead contact-form styles removed

Outcome: the contact page has been links-only since T3, so the `.contact-form` and `.form-group` rules were
describing an interface that no longer exists. Five rules removed from `app/static/css/style.css` (1007 to 958
lines): the form stack, the field groups, their labels, the input and textarea styling and the focus borders.

Verified with `grep -c 'form-group\|contact-form\|textarea' app/static/css/style.css` returning 0,
`grep -rn '<form' app/templates/` returning nothing, `python3 -m pytest -q` (40 passed) and a 200 response from
all five routes after `python3 generate_static.py`.

## 2026-12-07 - Poster layout on the owl palette

Outcome: the whole site reads as poster print of the owl artwork — ink bars, chalk ground, crimson links,
flat hairline cards, and the generated feather and eye bands carrying the home page edges. Every colour on the
site is now one of nine tokens measured from `assets/source/owlmovement.svg`. Page weight fell instead of
rising: the images the browser fetches for a card are a tenth of what they were.

The ten work items, as they closed:

- W1-W4 (earlier sessions): palette tokens in `:root`, backgrounds exported to
  `app/static/images/backgrounds/`, the home hero rebuilt as an ink panel with the feather frame as a top and
  bottom strip, and the home bands restyled. `assets/source/design/home-poster.jpg` is the accepted reference.
- W5: `/bio`, `/portfolio`, `/projects` and `/contact` moved onto the same tokens. The six legacy colour
  variables (`--primary-color`, `--secondary-color`, `--accent-color`, `--text-dark`, `--text-light`,
  `--bg-light`) were renamed to palette tokens and both brand gradients became flat ink, so no page keeps the
  blue/orange skin. Captured at 1280 px and 390 px: ink header and footer, chalk ground, left-aligned titles,
  crimson links, hairline buttons.
- W6: the home slice was verified before the rest of the site followed it; `/portfolio` still rendered the old
  skin at that point, which was the scoping check.
- W7: card images ship as WebP. `tools/make_card_images.py` writes `app/static/images/cards/` from every image
  `content.json` references: stills get 400 px and 800 px variants, animations get one file with all frames
  (2.3 MB GIF to 295 KB). Six sources totalling 5.5 MB became 500 KB of variants. A 1280 px load of `/` picks
  342 KB of content images plus 235 KB of chrome (two background strips, the navbar mark, the icon, the stylesheet),
  about 588 KB in all against the 1.5 MB target.
- W8: the six legacy variables are gone — `grep -c 'var(--primary-color)\|var(--secondary-color)\|var(--accent-color)'`
  on `style.css` returns 0.
- W9: header and footer are shared rules now. The `.page-home .navbar` and `.page-home .footer` overrides were
  deleted, so all five pages render the same 46 px mark, 1.3 rem wordmark and 3 px berry rule; the mobile header
  was re-scaled to sit on one line at 390 px.
- W10: `getting-caught-up.jpg`, `new-beginnings-and-old-endings.jpg` and `stains-of-comedy.png` — 2 MB that no
  template or JSON referenced — moved to `assets/source/unused/`.

Verified with `python3 -m pytest -q` (40 passed, including four new `TestCardImages` cases),
`python3 generate_static.py`, a 200 response from all five routes, and screenshots of every page at 1280 px and
390 px. Commit `f176972`.

## 2026-12-07 - AI-design tells removed from the stylesheet

Outcome: the site no longer reads as a generated template. The audit against the `de-ai-ui` banned list found
four failures and five clean patterns; three of the four are fixed and the fourth is deferred by decision.

- pills: `.filter-btn` (25 px), `.category-tag` (20 px), `.project-type` and `.project-link-btn` (999 px) are
  rectangular now, sharing one `--radius: 2px` token with the buttons and form controls
- radii: 15 values (5, 10, 12, 16, 20, 25, 999 px) collapsed to that single token; cards and photos are square
- arrows: the `→` before every item of `.expertise-list` and `.bio-projects-list` is gone, replaced by a
  hairline `border-top` between items
- card chrome: the near-white sheen gradient on `.featured-item` and every card shadow are gone, hover changes
  the border colour instead of lifting or scaling, and the only shadow left is the sticky navbar's
- deferred: the two three-up card grids (home "Featured Work", `/projects` "Featured Shows") stay as cards by
  the owner's decision, so `T13/W6` sits in the register

Two defects surfaced while editing and were fixed in the same pass:

- `.btn-primary:hover` set `background-color: darken(var(--accent-color), 10%)`, a Sass function that plain CSS
  ignores, so the primary button had no hover colour at all. Replaced with `#d99c00`, 10% darker than the accent.
- `.project-card` kept a two-line `transition` for `transform` and `box-shadow` after both were removed, and the
  portfolio card had lost its transition with the shadow; both now animate the border colour.

Verification, same day: `python3 -m pytest -q` reports 36 passed; `python3 generate_static.py` rebuilds the five
pages; the stylesheet has balanced braces, one `border-radius` value, no `"→"`, no `darken(`, and a single
`box-shadow`; `grep -c "2px solid var(--border-color)"` is 0. The pixel check at 1280 px and 375 px is the
owner's: no browser is installed here, and the change is CSS-only with no markup touched.

## 2026-12-07 - Every icon rebuilt from the curated blueprint

Outcome: `assets/source/owlmovement.svg` is the single source of the icon set. It moved out of
`app/static/images/`, where it sat unreferenced at 265 KB, and `tools/make_favicon.py` was rewritten around it.
Every other version was replaced by output derived from that file.

- blueprint: hand-cleaned Inkscape trace, 843 filled paths, 512x512 viewBox, transparent corners, no wordmark
- `owl-mark.svg`: cropped to the artwork's bounding box and re-traced at 224 px, 66.5 KB. Copying the 843 paths
  straight into the navbar file would cost about 240 KB for a mark drawn at 72 px; 224 px keeps the black
  contour that a 192 px trace flattened
- `favicon.ico`: 16, 32, 48, 64, 128 px, each rendered from the blueprint at its own size rather than
  downscaled from one image, 40.1 KB (was 43.5)
- `favicon-256.png`: 15.3 KB (was 17.6); `apple-touch-icon.png`: 10.3 KB, opaque navy
- `--rebuild-blueprint` keeps the old raster-to-trace path reachable and warns that it destroys hand edits; the
  default run never touches the blueprint

A defect found while wiring the touch icon: pasting the transparent render onto the navy canvas without an
alpha mask copied the transparent pixels' RGB, so the tile came out with black corners. The paste now uses the
image as its own mask and the corners read `(0, 45, 83)`.

Verification, same day: `python3 -m pytest -q` reports 36 passed; `python3 generate_static.py` publishes
`favicon.ico`, `favicon-256.png`, `apple-touch-icon.png` and `owl-mark.svg` and no longer carries
`owlmovement.svg`; every frame of the `.ico` has corner alpha 0; the touch icon reports alpha extrema
`(255, 255)`; rendering the mark at 288 px keeps the outline, and the 32/64/128 px frames are visibly sharper
than the previous raster downscales.

## 2026-12-07 - Navbar shows the owl mark beside the site name

Outcome: the header logo is the owl artwork with "Corey Pellizzi" as real text next to it. The old
C-and-wordmark `logo.svg` is gone.

- `tools/make_favicon.py`: new `build_nav_mark()` emits `owl-mark.svg`, the tight badge traced at 192x134. Tracing
  small is deliberate: the favicon trace is 239 KB at 512 px, which a header cannot afford, and the mark is drawn
  at 72 px.
- `_nav.html`: `images/owl-mark.svg` with `alt=""`, followed by `<span class="logo-text">Corey Pellizzi</span>`,
  so the link's accessible name is the visible text and the name stays selectable, searchable and translatable.
- `style.css`: `.logo a` becomes an inline flex row with a 0.65 rem gap; the mark is 72 px tall (64 px under
  768 px) and the text is white 1.75 rem (1.35 rem mobile) with a soft shadow, because the navbar is a
  blue-to-orange gradient rather than a flat colour.
- `app/static/images/logo.svg` deleted; `TestLogo` now covers the swap.

Verification, same day: `python3 -m pytest -q` reports 36 passed, and pointing the template back at `logo.svg`
fails `TestLogo`. `python3 generate_static.py` writes the mark into `build/static/images/`, every built page
renders it with the name, and the Flask test client serves it as `image/svg+xml` (36,588 bytes).
`grep -rn 'logo.svg' app/ build/` returns nothing.

Weight note: the plan's 30 KB target assumed a PNG. A vector was requested, and the smallest vector that kept the
black contour is 36.6 KB; a 28 KB trace lost the outline around the face, which shows at navbar size.

## 2026-12-07 - AGENTS.md diagnostics resolved

Outcome: the three Analyzer findings on `AGENTS.md` are fixed and the re-run on 2026-12-07 reported none.

- the approval rule and the closeout sweep no longer contradict each other: section 1 names section 7 as the one
  exception, and section 7 says it needs no approval
- `next` is gone from the approval word list, with a rule for replies that are neither an approval nor a refusal
- the verification section asks for every applicable check instead of the first one that matches

Also corrected while there: the Hosting bullet still claimed `netlify.toml` was unverified and published the repo
root, which stopped being true when T9 closed.

## 2026-12-07 - Legacy icon retired, iOS tile made opaque

Outcome: `app/static/images/` contains only files the site references, and the iOS touch icon no longer depends on
how the system composites transparency.

- `app/static/images/favicon.svg` (the old C-with-an-eye mark) deleted; the template comment no longer mentions it
- `tools/make_favicon.py`: `apple-touch-icon.png` is flattened onto the brand navy `#002E54` before quantising, so
  it has no alpha channel. `favicon.ico` and `favicon-256.png` are untouched and stay transparent.

Verification, same day: `identify` reports `srgb` for the touch icon and `srgba` for the 256 px PNG;
`identify app/static/images/favicon.ico` still lists five frames, each with corner alpha 0; `md5sum` shows
`favicon.ico`, `favicon-256.png` and `owlmovement.svg` unchanged; `python3 -m pytest -q` reports 35 passed and
`generate_static.py` copies only the files the templates reference.

## 2026-12-07 - 16 px icon limitation accepted

Outcome: the small-size icon stays as it is. On a near-black tab strip the artwork's black outline merges with the
background, so at 16 px mostly the eyes read; 32 px and up are fine.

The alternatives were a 1-2 px cream halo behind the silhouette or an opaque navy badge on the small frames. Both
would have changed the mark's appearance at other sizes, and the owner accepted the current frame instead. The
limitation is written down in `tools/README.md` so it is a decision rather than an unexplained rough edge.

Verification, same day: `identify app/static/images/favicon.ico` lists 16, 32, 48, 64 and 128 px, every frame with
corner alpha 0, and the rebuild reproduced the same bytes.

## 2026-12-07 - Icon wiring has a regression test

Outcome: a template edit that drops an icon link, or a missing icon file, now fails the suite instead of
reaching production silently.

- `tests/test_app.py`: new `TestIcons` class. `test_every_page_links_the_icons` walks all five routes and asserts
  each one references `images/favicon.ico`, `images/favicon-256.png` and `images/apple-touch-icon.png`, with
  exactly two `rel="icon"` declarations. `test_icon_files_exist_and_the_ico_is_well_formed` checks the files on
  disk and that `favicon.ico` begins with `00 00 01 00`.
- `docs/testing.md` and `AGENTS.md`: suite count and class table updated to 35 tests in eight classes.

Verification, same day: `python3 -m pytest -q` reports 35 passed. Negative checks: renaming
`apple-touch-icon.png` in `_base.html` fails `test_every_page_links_the_icons`, and moving `favicon-256.png` out
of `app/static/images/` fails the disk test; both were restored afterwards.

## 2026-12-07 - Source artwork moved out of the published tree

Outcome: the 1.09 MB owl original is no longer copied into every deploy, and the icon pipeline still builds the
same assets from its new home.

- `app/static/images/owlmovement.png` → `assets/source/owlmovement-original.png`
- `tools/make_favicon.py`: `SRC` points at the new path
- `tools/README.md` and the `AGENTS.md` repository map describe `assets/source/` as unpublished input

Verification, same day: `grep -rn 'owlmovement.png' app/ build/` returns nothing; `md5sum -c` confirms the four
generated files are byte-identical after the move; `du -sh build/static/images` fell from 8.8 MB to 7.8 MB, a
1.1 MB saving on every deploy.

## 2026-12-07 - The asset pipeline is reproducible

Outcome: `tools/make_favicon.py` and `generate_static.py` can run in either order, the toolchain is declared, and
a missing icon is reported instead of silently shipping a site without one.

- `tools/make_favicon.py`: scratch output moved from `build/favicon-work/` to `.cache/favicon-work/`, with
  `.cache/` in `.gitignore`. The order-dependence existed only because the export deletes `build/` wholesale.
- `generate_static.py`: after copying images it now checks for `favicon.ico`, `favicon-256.png` and
  `apple-touch-icon.png` and prints a warning naming `tools/make_favicon.py`. The export still exits 0, because
  the icons are committed inputs, not build products.
- `requirements-dev.txt`: `pytest>=8` and `vtracer>=1.0`. `requirements.txt` stays runtime-only and gained the
  trailing newline it was missing.
- `tools/README.md` and `AGENTS.md` describe the split and the new scratch location.

Verification, same day: `rm -rf build .cache` then export-then-icons, and icons-then-export, both ran clean and
`md5sum -c` confirmed the four generated assets were byte-identical to the committed ones. Moving `favicon.ico`
away made the export print the warning and exit 0. A fresh venv installed `requirements-dev.txt` (pytest 9.2.0,
`vtracer` importable). `git diff --check -- requirements.txt` is silent.

## 2026-12-07 - Contact page is links-only, and the suite is green

Outcome: the contact page, its route, the tests and the documentation say the same thing. Visitors reach Corey
through the links on `/contact`; nothing accepts a message it cannot deliver.

- `app/__init__.py`: `@app.route('/contact')`, `GET` only; the branch that answered `{"status": "success"}` and
  dropped the payload is gone, and the now-unused `request`/`jsonify` imports went with it
- `app/static/js/main.js`: removed the contact-form handler and its email helper, 41 lines of code that could
  never run because the page has no form
- `tests/test_app.py`: `test_contact_has_form` became `test_contact_lists_social_links`, which reads
  `contact_links` from `content.json` and asserts every URL renders with `target="_blank"` and no `<form>` exists;
  `test_contact_route_post` became `test_contact_route_rejects_post`; `TestFormValidation` is deleted
- `docs/testing.md`: rewritten for the real suite — 33 tests in seven classes, `pytest.ini`, the fixtures, the
  contact contract, and an explicit list of what is not covered
- `README.md`: the routes table says `GET` for `/contact`, with a paragraph naming `contact_links` as the path and
  stating that no form exists

Verification, same day: `python3 -m pytest -q` reports 33 passed in 0.3 s; a test client shows `GET /contact` 200,
`POST` 405, `PUT` 405; `python3 generate_static.py` produces 30 files with no `<form>` in `build/contact.html` and
no form handler in `build/static/js/main.js`; `grep -ri 'contact form' README.md docs/` only matches the sentence
that says there is none.

## 2026-12-07 - Text files normalised to LF

Outcome: the repository stores every text file with LF, and editors are told to write LF. The 30 trailing
files that were CRLF no longer produce whole-file diffs when a single line changes.

- `.gitattributes`: `* text=auto eol=lf`, with `binary` (`-text -diff`) for png, jpg, gif, ico, webp and the
  two woff formats
- `.editorconfig`: `root = true`, LF, final newline, trailing whitespace trimmed, except Markdown, which keeps
  its meaningful trailing spaces
- `.gitignore`: the duplicated `build/`, `dist/` and `*.egg-info/` block removed and the file saved as LF
- renormalisation committed separately from the config change, so the diff is reviewable as content-neutral

Verification, same day: `git ls-files --eol` reports 43 `i/lf` and no `i/crlf`; `git diff --ignore-cr-at-eol`
between the renormalisation commit and its parent is empty; `git check-attr text eol` gives `auto`/`lf` for text
and `unset` for the icons; `grep -c '^build/$' .gitignore` prints 1; the suite still reports 35 passing and the
export still produces a byte-identical `favicon.ico` (md5 `761e3c24…`, 43,485 bytes, equal to the live file).

One trap worth keeping: after `git add --renormalize`, the index keeps the *old* CRLF size in its stat cache, so
`git status` reports every normalised file as modified while `git diff` shows nothing. `git add -u` refreshes the
stat data and the status returns to normal.

## 2026-12-07 - Test suite runs from the repo root

Outcome: `python3 -m pytest -q` starts without a shim, collects all 36 tests and reports 35 passing.
`tests/conftest.py` imported `from run import create_app`, a module that stopped existing when the entry point
became `app.py`, and the `sys.path` insert that would have made the import resolvable ran *after* it.

- `tests/conftest.py`: imports `app.create_app`, and the path insert now precedes the application imports
- `pytest.ini`: `testpaths = tests`, so a bare `pytest` collects from the repository root
- verification: `python3 -m pytest -q` → 36 collected, 35 passed, 1 failed

The remaining failure is `TestPageContent::test_contact_has_form`, which asserts a form the contact page does
not have. That is the contact-contract work in T3, not a harness fault, and T1's goal was a suite that runs.

## 2026-12-07 - Netlify builds and publishes the site at coreypellizzi.com

Outcome: a push to `main` builds the export on Netlify and publishes `build/`; the custom domain serves the same
deploy, with no deploy token anywhere in CI.

- `netlify.toml`: `command` installs `requirements.txt` and runs `generate_static.py`, `publish = "build"`,
  `PYTHON_VERSION = "3.13"`
- first production build (2026-12-07): Python 3.13.18 via `mise`, Netlify's own pip install of Flask 3.1.1,
  five pages and 30 files exported, deploy from `build/`, build 1.2 s, request 14.9 s
- live checks: `owlmovement.netlify.app` and `coreypellizzi.com` both return 200 for `/`, the five pages,
  `style.css` and both icon files; `www.coreypellizzi.com` returns 301 to the apex
- the custom-domain 404 was traced to the Matomo Worker's `ORIGIN_URL` naming a deleted Netlify site, and fixed
  in `00-docs` (commit `4d7871e`)
- moved to the register: W5 (no pull request exists to exercise a deploy preview yet) and W10 (decouple the
  domain from the generated `.netlify.app` hostname)

## 2026-12-07 - Publish approach changed to Netlify builds

Outcome: the deployment design no longer runs a GitHub Actions workflow. `docs/deployment.md` was rewritten
for Netlify's own build pipeline, `T9` was rewritten around the `netlify.toml` build settings, and `T10`
(GitHub Actions publish pipeline) was retired before any of it was implemented.

- decision: Netlify clones the repository, runs `python generate_static.py`, and publishes `build/`; no deploy
  token, no CI secret, and deploy previews come with the git integration
- research kept: the Actions option and its checked versions (`netlify-cli` 27.23.0, `nwtgck/actions-netlify`
  v4.0.0, `netlify/actions/cli` without releases, `South-Paw/action-netlify-deploy` archived) live in
  `docs/deployment.md` under "Alternatives considered"
- bookkeeping: `T10/W1-W8` retired into the deferred register of `TODO.md`; `docs/README.md` and `AGENTS.md`
  point at the revised document; `.env.example` no longer describes a CI secret

Verification: the `netlify.toml` keys used (`build.command`, `build.publish`, `build.environment`) and the
Python selection rules (`PYTHON_VERSION`, `runtime.txt` needs `x.y` with no trailing newline) were read from
Netlify's file-based configuration and dependency-management documentation on 2026-12-07.


## 2026-12-07 - Owlmovement favicon set

Outcome: the owl artwork now supplies the site icon. The "Corey Pellizzi" wordmark is cropped away, the
white background is gone, and every tab size is covered by files built from one script.

Delivered:

- `app/static/images/owlmovement.svg` (239 KB): transparent vector badge, traced at 512 px, `viewBox 0 0 512 512`
- `app/static/images/favicon.ico` (42.5 KB): 16/32/48/64/128 px frames, PNG-compressed, transparent corners
- `app/static/images/favicon-256.png` (17 KB) and `app/static/images/apple-touch-icon.png` (11 KB): 192-colour palettes
- `tools/make_favicon.py`: reproducer for all four files, `--preview` stops after the transparent PNG
- `tools/README.md`: outputs, requirements, and the order the scripts have to run in
- `app/templates/_base.html`: `favicon.ico` (`sizes="any"`), 256 px PNG, and apple-touch-icon links

Verification run:

- `identify app/static/images/favicon.ico` lists five frames, all transparent at the corners
- the Flask test client returns 200 with the correct content type for all four assets
- `python3 generate_static.py` copies them into `build/static/images/` and every generated page links them
- `python3 -m pytest -q` through a shim: 35 passed, 1 failed (`test_contact_has_form`, tracked as T3/W3)

Notes worth keeping:

- tracing a 512 px copy instead of the 1024 px source halved the SVG size with no visible loss at icon sizes
- a 256 px frame inside the `.ico` adds about 85 KB, so it ships as a separate PNG
- edge pixels must be un-premultiplied after the background is flooded out, otherwise a white fringe shows on dark tabs
- the wordmark starts at y 561 with its halo at y 546, which is why the crop stops at y 510


## Source discovery

- [x] Crawl the page `https://owlmovement.wixsite.com/coreycomedy` and all internal links to discover all sources of content (HTML elements, text, images, videos, etc.) that are used on the website.
- [x] Compile a list of all discovered pages and their content, including the URLs of all images and videos.
- [x] Update the README.md file with a new section outlining the target content, documenting the list of discovered pages and their content, including the URLs of all images and videos.

## Templating and Flask application

- [x] Create a jinja2 HTML single-page template for Corey Pellizzi, a comedian, producer, musician, director and writer. The template should include sections for a biography, a portfolio of work, and contact information.
- [x] Document templating in the README.md file, including the structure of the template and how it can be used to create pages for the discovered content.
- [x] Scaffold a flask application that will serve the discovered content on a new website.
- [x] Document the flask application in the README.md file, including the structure of the application.

## Content population

- [x] Create pages from the discovered content using the jinja2 HTML template, ensuring that all images and videos are properly embedded and displayed on the pages.
- [x] Update the README.md file and include a section on the process of creating the pages from the discovered content, including any challenges faced and how they were overcome.
- [x] Download all images from the discovered content and store them in a local directory within the flask application, ensuring that all images are properly linked and displayed on the pages.
- [x] Ensure all images in template and `app/__init__.py` are updated to point to the local directory where the images are stored.

## Metadata and SEO

- [x] combine all static content data from the template pages into `__init__.py` to create a metadata structure that can be used for SEO purposes.
- [x] use the template `meta` variable to populate specific metadata for each page, such as the title, description, and keywords, as well as open graph tags for social media sharing.
- [x] Document the metadata and SEO process in the README.md file, including how the metadata structure is created and how it is used to populate the metadata for each page.

## Testing

- [x] Test the flask application with `pytest` to ensure that all pages are correctly rendered and that all images and videos are properly embedded and displayed on the pages.
- [x] Document the testing process in the README.md file.

## Static HTML generation

- [x] Create a script that generates static HTML pages from the flask application.
- [x] Test the script to ensure that it correctly generates static HTML pages from the flask application, and that all images and videos are properly embedded and displayed on the pages.
- [x] Document the static HTML generation process in the README.md file.

## SVG Logo Creation

- [x] Create an SVG Logo for Corey Pellizzi that can be used across the website and social media platforms. Do not make it an owl. Use these colors from the CSS:
  - Primary Color: #FF6B35
  - Secondary Color: #004E89
  - Accent Color: #F7B801
- [x] Ensure the logo is scalable and maintains quality across different screen sizes and resolutions, especially in small for favicon and website logo use.
- [x] Ensure the logo is used as header logo on the website and as a favicon, and that it is properly linked and displayed on all pages.
- [x] Use the logo in the open graph tags for social media sharing to ensure consistent branding across platforms.

## SVG Logo Revision - Geometric C + Eye

- [x] Redesign logo.svg featuring a large block letter C and an eye inside it.
- [x] Redesign favicon.svg to match the same C + eye geometric identity and remain legible at small sizes.
- [x] Remove decorative underline under the name in logo.svg. Full name "Corey Pellizzi" in clean white bold font.
- [x] Ensure good visibility over a blue to orange gradient background (white text + drop shadow, dark badge).
- [x] Maximize header logo visual size and optimize space usage in navbar via CSS/template adjustments.

## Projects

- [x] Update projects.html to use dynamic project data from app/**init**.py instead of hardcoded HTML, use FEATURED_PROJECTS variable to highlight recent projects on the projects page.
- [x] Update bio.html to list recent projects from the same FEATURED_PROJECTS variable, with links to project pages or external sites where applicable. Remove outdated project mentions and ensure consistency across pages.
- [x] Remove "blog" category from projects.html and app/**init**.py, as there are no current blog projects. Focus on "video" and "music" categories for now.
- [x] Extend the category filter functionality on projects.html to allow filtering by multiple categories simultaneously (e.g. show both "video" and "music" projects together). Update the UI to reflect multi-category selection. Extend the category data structure in app/**init**.py to support multiple categories per project if needed.

## Dynamic Content

- [x] Consolidate app/run.py and app/**init**.py to streamline application initialization and configuration. Move all dynamic content definitions (projects, categories, etc.) into a single configuration file or section for easier maintenance. Refactor templates to pull all dynamic content from this centralized source.
- [x] Move all content data from data.py into a single structured JSON file (e.g. content.json) that can be easily edited and updated without modifying code. Update app/**init**.py to load this JSON file at startup and populate the necessary variables for use in templates. Document the structure of the JSON file in the README.md for easy content management by non-developers.
- [x] Move all page metadata (title, description, keywords, open graph tags) into a separate metadata.json file. Update templates to pull metadata from this structured source for better SEO management. Document the metadata structure and how to update it in the README.md.
- [x] Remove any deprecated files or stale content from the project to keep the codebase clean and maintainable. Ensure that all references to removed files are also cleaned up in the code and documentation.
- [x] Move content from `bio.html` into `content.json` and update the template to render this content dynamically. This will allow for easier updates to the biography section without modifying the HTML template directly.
- [x] Move Social Contacts from `contact.html` into `content.json`, extend existing entries if possible, and update the template to render social media links dynamically. This will allow for easy updates to social media profiles without changing the HTML code.

## Revision 2026-04-25

- [x] Move `featured-projects-section` section in `projects.html` before the full project list `projects-list`.
- [x] Format the `projects-list` section to display projects in a grid layout with consistent spacing and alignment.
- [x] Add CSS classes for `project-featured-image` to make the images fit within their containers with consistent dimensions and aspect ratios.
- [x] Create grid layout for `featured-projects-list` section on `projects.html`, display featured projects in a visually appealing way, with images fitting within their containers.
