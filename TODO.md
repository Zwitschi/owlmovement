# TODO

Current focus: **T20 - page style consistency**, then the Cloudflare cache purge (T21). T17, T18 and T19 closed on 2026-12-07.
Tasks are ordered by priority; one commit per task.
Status markers and conventions: [`AGENTS.md`](AGENTS.md) § Task Management.

## T17 - one header on every page
Goal: the same header everywhere, carrying navigation, the owl mark and the Instagram link, with nothing page-specific left in it.

- [x] W1: confirm the header is shared — one `.navbar` rule set serves all five pages, with no `.page-*` header override left — `grep -c 'page-.* \.navbar' app/static/css/style.css` returns 0, `_nav.html` is the only header markup, and the navbar container width was aligned to the 1200 px measure the other containers use so the new icon fits
- [x] W2: add an Instagram link to the header — the mark links to `https://instagram.com/owlmovement` with its brand icon and an accessible name, on every page — the destination comes from `content.json` `social_media.Instagram`, the mark is an inline 18 px SVG with `aria-label="Instagram"`, and the 404 and 500 pages pass the same data
- [x] W3: keep the header readable at 390 px with the icon present — the nav row still fits one line — captured at 390 px: five links plus the mark on one row

## T18 - Spotify link
Goal: `https://open.spotify.com/intl-de/artist/367DsRThjCifIkh8BN3y0j` reaches the listener from every place music is sold.

- [x] W1: add Spotify to `social_media` — it appears in the footer's follow list — ninth entry in `content.json`, rendered between SoundCloud and TikTok on every page
- [x] W2: add Spotify to the contact page links — it sits under "More Platforms" — labelled `Spotify: Owl Movement`, second entry of that group
- [x] W3: add Spotify to the projects page — the "Original Music" card links to the artist page — `Owl Movement Spotify` sits beside the two SoundCloud links
- [x] W4: verify the URL renders on all three surfaces — `/contact`, `/projects` and every footer contain the artist URL — `/contact` and `/projects` each carry it twice, the other three routes once; `TestSpotify` holds all three cases

## T19 - icons from simple-icons
Goal: social and platform links carry the recognisable brand mark, drawn from one vendored source instead of a CDN call.

Research (2026-12-07): `github.com/simple-icons/simple-icons`, 26.3k stars, **CC0-1.0**, 3300+ marks, single 24x24
`path` per brand. Two integration options: reach the CDN at runtime (`cdn.simpleicons.org/<slug>`), or vendor the
path data and render inline SVG. Vendoring wins: no third-party request on page load, no CDN outage, `currentColor`
inherits our palette, and the icons work in the static export.

- [x] W1: vendor the ten marks the site needs into `app/icons.py` — instagram, spotify, soundcloud, youtube, twitch, tiktok, facebook, x, kofi, shop — with the CC0 provenance noted in `tools/README.md` — eleven marks vendored (the merch shop uses the Spreadshirt mark), 1988-character Instagram path down to 116 for Spreadshirt, source and date in the module docstring
- [x] W2: render them through one Jinja helper — `icon(name)` emits an inline `<svg aria-hidden="true">` at the inherited colour — `_icons.html` provides `icon()` and `icon_for(url)`; the data is a Jinja global, because an imported macro does not inherit the render context
- [x] W3: put icons on the contact page links — each row shows its platform mark before the label — twenty marks on `/contact`, one per row plus the footer's nine
- [x] W4: put icons on the footer follow list and the projects card buttons — matched by URL host — `icon_for_url()` resolves `open.spotify.com`, `ko-fi.com` and `myspreadshop.com` too, so no template names a brand
- [x] W5: verify the marks render at 16 px and inherit the text colour — screenshots at 1280 px and 390 px, tests green — marks show in the header, the footer list and the contact rows at 16-18 px, taking the crimson of contact links and the paper of the footer; 48 tests pass with eight new cases

## T20 - page style consistency
Goal: every page demonstrably follows the design system, with its own background image in an efficient format.

- [ ] W1: audit the five pages against the system — one navbar, one band, one card treatment, one type scale, no page-specific colour
- [ ] W2: serve the band patterns as AVIF with a webp fallback — browsers that take AVIF transfer less than the webp
- [ ] W3: add a second generated band to the two longest pages — `/projects` and `/portfolio` get a divider between sections, matching the home page's eye divider

## T21 - purge the Cloudflare cache on deploy
Goal: a new Netlify deploy is visible immediately, not after the edge cache expires.

- [ ] W1: establish what Cloudflare caches today — the Worker's `ORIGIN_URL` proxy, and which asset paths carry long `max-age`
- [ ] W2: decide the purge mechanism — Netlify deploy-succeeded hook to a Worker route that calls the Cloudflare cache-purge API, versus short edge TTLs
- [ ] W3: implement the chosen mechanism and document the credentials it needs
- [ ] W4: verify a deploy invalidates the cached HTML — the new build's hash appears in a request straight after publishing

## Deferred and blocked

Items land here when a task would otherwise be complete and its remainder is `[B]`, `[C]` or `[D]`.

- [D] T13/W6: replace the two three-up card grids (home "Featured Work", `/projects` "Featured Shows") with flat editorial lists — deferred by the owner 2026-12-07; revisit when the home page is next redesigned
- [B] T9/W5: confirm a pull request produces a deploy preview and nothing reaches production — blocked by no pull request existing on the repository; unblocks when a PR is opened against `main`
- [D] T9/W10: decouple the domain from the Netlify site's generated hostname — deferred: the coupling is documented and the fix is three commands; revisit when the site is renamed again or a second environment is added
- [D] T10/W1-W8: GitHub Actions publish pipeline — retired 2026-12-07, publishing goes through Netlify's build tools instead (T9); nothing was implemented, and the research that made Actions attractive is kept in `docs/deployment.md` § Alternatives considered
