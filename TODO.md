# TODO

Current focus: **T15 - poster layout on the owl palette**, which starts with the palette tokens. T14 (dead form CSS) is still open; the register holds `T9/W5`, `T9/W10` and `T13/W6`.
Tasks are ordered by priority; one commit per task.
Status markers and conventions: [`AGENTS.md`](AGENTS.md) § Task Management.

## T15 - poster layout on the owl palette
Goal: the site looks like the artwork it belongs to — ink, cream, terracotta, plum and amber, a brutal poster grid instead of a centred gradient hero — with the generated psychedelic owl imagery carrying the page edges and two bands.

Palette taken from `assets/source/owlmovement.svg` (area-weighted over its opaque pixels, 2026-12-07):

| Token | Hex | Share | Role |
| --- | --- | --- | --- |
| `--ink` | `#140f1d` | 42.3 % | the outline: page ground, header, footer, type |
| `--clay` | `#9b5a50` | 12.6 % | secondary text on paper, rules |
| `--plum` | `#672f55` | 10.8 % | CTA band, hover states |
| `--paper` | `#e9d3b0` | 9.4 % | the owl's face: warm band background |
| `--tan` | `#dd9255` | 9.4 % | small labels, footer headings |
| `--amber` | `#e7a235` | 4.5 % | primary action |
| `--crimson` | `#b22c35` | 2.2 % | links, emphasis |
| `--berry` | `#9e366d` | 2.1 % | 3 px rule under the header |
| `--chalk` | `#ece4db` | 2.1 % | body text on ink |

Layout proposal, prototyped and screenshotted at 1280 px (`assets/source/design/prototype.html`, `proposed-home.jpg`):

- header: flat `--ink` bar, owl mark 46 px, name in `--chalk`, uppercase nav at 0.8 rem with 0.12 em tracking, 3 px `--berry` rule beneath
- hero: ink panel, **not** a gradient; the generated feather frame runs as a 90 px strip along the top and a mirrored one along the bottom, headline at 4.6 rem in `--chalk`, no centre gradient
- divider: 130 px band of the generated owl-eye kaleidoscope, full bleed
- featured work: `--chalk` ground, hairlines above each card, images uncarded, links in `--crimson` with a colour-matched underline
- poster band: the generated owl crowd, ink scrim from the left so the copy stays legible
- CTA: solid `--plum`, amber button; footer: `--ink` with `--tan` headings

- [x] W1: add the palette tokens to `:root` — nine tokens in `:root`; the old blue/orange pair stays for the four pages not yet restyled, and goes in W5
- [x] W2: move the generated backgrounds into `app/static/images/backgrounds/` as webp with a jpg fallback — `hero-frame-strip` 65 KB and `eye-divider-strip` 51 KB webp are wired through `image-set()`; `owls-poster` is there for W5
- [x] W3: rebuild the header and hero on the ink ground with the frame strip, portrait kept — ink bar with a 3 px berry rule, 88 px feather strip over the hero, 4.6 rem headline, amber and ghost buttons, photo in place; the frame works as a strip because its empty centre is too small for a headline
- [x] W4: restyle the home bands — 170 px eye divider flush under the hero, featured cards on chalk with hairline rules and images kept, CTA as a two-column plum band, ink footer with tan headings; `assets/source/design/home-poster.jpg` is the accepted reference
- [x] W5: rework the remaining pages onto the same tokens — `/bio`, `/portfolio`, `/projects`, `/contact` keep their layout but lose the old gradient and blue accents — the six legacy colour variables are renamed to palette tokens (0 `var(--primary-color)` and friends left), both brand gradients are flat ink, and `/bio`, `/portfolio`, `/projects`, `/contact` were captured at 1280 px and 390 px showing ink header and footer, chalk ground, left-aligned titles, crimson links and hairline buttons
- [x] W6: verify the home slice — 36 tests pass, the export rebuilds, home captured at 1280 px and 390 px, and `/portfolio` still renders the old skin. The 1.5 MB target is **not** met: the page ships 4.7 MB of card images that pre-date this change (`thumbnail_for_odyssey.png` 2.2 MB, `corky-eye-pizza.gif` 2.4 MB), against 116 KB of new webp backgrounds
- [x] W7: bring the home page under 1.5 MB by re-encoding the two heavy card images — `thumbnail_for_odyssey.png` and `corky-eye-pizza.gif` shrink to webp at their displayed size, and a 1280 px load of `/` transfers under 1.5 MB — `tools/make_card_images.py` writes `app/static/images/cards/` (5.5 MB of sources → 500 KB of variants: odyssey 22/62 KB, pizza animation 2.3 MB → 295 KB at 37 frames), the `card_webp` filter feeds `<picture>` sources in all three card templates, and the image the browser actually picks at 1280 px totals ~460 KB
- [x] W8: replace the six legacy colour variables so one vocabulary covers the site — `var(--primary-color)`, `--secondary-color`, `--accent-color`, `--text-dark`, `--text-light` and `--bg-light` are gone; `grep -c 'var(--primary-color)\|var(--secondary-color)\|var(--accent-color)' app/static/css/style.css` returns 0
- [x] W9: make the header and footer shared instead of home-only — the `.page-home .navbar`, `.page-home .footer` and header-value overrides are deleted, so all five pages render the same 46 px mark, 1.3 rem wordmark and 3 px berry rule; mobile header re-scaled to fit 390 px on one line
- [x] W10: move the three images no template or JSON references out of the published tree — `getting-caught-up.jpg`, `new-beginnings-and-old-endings.jpg` and `stains-of-comedy.png` are in `assets/source/unused/`; `grep -rn` finds no reference under `app/` or `build/`, and the deploy drops 2 MB

Decided by the owner 2026-12-07: the hero keeps the portrait photo beside the copy, and the three featured cards keep their images. Both are what `assets/source/design/prototype.html` already shows, so the prototype is the target.

Done when: the site reads as poster-print owl, every colour is a token from the artwork, and the page weight does not exceed today's by more than the two band images.

## T14 - remove the dead contact-form styles
Goal: `style.css` stops carrying rules for a form the site no longer has.

- [ ] W1: delete `.contact-form`, `.form-group`, its `label`/`input`/`textarea` rules and the focus states — `grep -n "form-group\|contact-form" app/static/css/style.css` returns nothing and `python3 generate_static.py` still renders all five pages

Done when: the stylesheet has no rule for an element no template renders.

## Deferred and blocked

Items land here when a task would otherwise be complete and its remainder is `[B]`, `[C]` or `[D]`.

- [D] T13/W6: replace the two three-up card grids (home "Featured Work", `/projects` "Featured Shows") with flat editorial lists — deferred by the owner 2026-12-07; revisit when the home page is next redesigned
- [B] T9/W5: confirm a pull request produces a deploy preview and nothing reaches production — blocked by no pull request existing on the repository; unblocks when a PR is opened against `main`
- [D] T9/W10: decouple the domain from the Netlify site's generated hostname — deferred: the coupling is documented and the fix is three commands; revisit when the site is renamed again or a second environment is added
- [D] T10/W1-W8: GitHub Actions publish pipeline — retired 2026-12-07, publishing goes through Netlify's build tools instead (T9); nothing was implemented, and the research that made Actions attractive is kept in `docs/deployment.md` § Alternatives considered
