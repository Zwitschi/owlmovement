# tools

Build-time helpers. Nothing here runs as part of the site.

## `make_favicon.py`

Builds every icon from one blueprint: `assets/source/owlmovement.svg`, a hand-cleaned trace of the owl badge
(512x512 viewBox, transparent, no wordmark). Edit that file and re-run the script; do not hand-edit the outputs.
The raster it was first traced from, `assets/source/owlmovement-original.png`, stays for provenance and for
`--rebuild-blueprint`, which re-traces it and overwrites the blueprint.

| Output | Purpose |
| --- | --- |
| `owl-mark.svg` | navbar mark: the blueprint cropped to the artwork and re-traced at 224 px (66 KB), because 843 paths at full detail cost ~240 KB and the header draws it at 72 px |
| `favicon.ico` | 16, 32, 48, 64, 128 px frames, each rendered from the blueprint at its own size |
| `favicon-256.png` | 256 px hi-dpi fallback, 192-colour palette, transparent |
| `apple-touch-icon.png` | 180 px iOS tile, flattened onto the brand navy `#002E54` (iOS composites alpha on black) |

```sh
python3 tools/make_favicon.py                       # rebuild every derived file
python3 tools/make_favicon.py --rebuild-blueprint   # re-trace the raster artwork into the
                                                    # blueprint; destroys hand edits
```

Pipeline: read the blueprint, render it with ImageMagick's SVG renderer at each icon size, pack the `.ico`,
quantise the two PNGs, and re-trace a small cropped copy for the navbar mark.

Requirements: `vtracer`, Pillow and numpy, all declared in `requirements-dev.txt`
(`python3 -m pip install -r requirements-dev.txt`), plus ImageMagick for the verification renders.
They stay out of `requirements.txt` because the deploy installs only what the site needs at runtime.

Known limitation: at 16 px the artwork's black outer outline merges with a near-black browser tab, so mainly the
eyes read; 32 px and up are unaffected. The owner accepted that on 2026-12-07 rather than adding a halo or an
opaque badge, which would have changed the mark's look at every size.

Intermediate files go to `.cache/favicon-work/`, outside `build/`. `generate_static.py` deletes `build/`
on every run, so keeping the scratch files there made the two scripts order-dependent; they are not any more,
and either order produces the same icons.

## `make_card_images.py`

Cards draw an image about 360 px wide, so the full-size originals are wasted bytes: `thumbnail_for_odyssey.png`
is 1672 px and 2.2 MB, `corky-eye-pizza.gif` is 2.4 MB of animation. This script reads every image path in
`content.json` and writes WebP copies into `app/static/images/cards/`.

| Source | Output | Rule |
| --- | --- | --- |
| still images | `<stem>-400w.webp`, `<stem>-800w.webp` | half and 2x card size, quality 80, `webp:method=6`; a width at or above the source width is skipped |
| animations | `<stem>.webp` | one file, all frames kept, resized to 280 px and quality 58 (2.3 MB → 295 KB) |

The originals stay in place and stay the fallback. Templates reach the variants through the `card_webp` Jinja
filter, which returns a `srcset` string for stills, a single URL for animations, and an empty string when no
variant exists:

```html
{% set card_webp = project.image|card_webp %}
<picture>
  {% if card_webp %}
  <source type="image/webp" srcset="{{ card_webp }}" sizes="(min-width: 960px) 30vw, 92vw" />
  {% endif %}
  <img src="{{ project.image }}" alt="{{ project.title }}" />
</picture>
```

```sh
python3 tools/make_card_images.py   # prints source size → variant size for every content image
```

The six content images go from 5.5 MB of originals to 500 KB of variants. Re-run it after adding or replacing an
image that `content.json` references; the script is idempotent and needs ImageMagick and Pillow.

## Brand marks (`app/icons.py`)

The social and platform links draw their logos from [simple-icons](https://github.com/simple-icons/simple-icons),
vendored rather than fetched: `app/icons.py` holds the `path` data of the 24x24 marks (CC0-1.0, retrieved
2026-12-07), `app/templates/_icons.html` wraps one in an inline SVG that inherits `currentColor`, and
`icon_for_url()` maps a link's hostname to its mark so templates never hard-code a brand name.

Ten marks are in use — instagram, spotify, soundcloud, youtube, twitch, tiktok, facebook, x, kofi, imdb — plus
the spreadshirt mark for the merch shop. Refreshing them means copying the new `path` from
`https://cdn.simpleicons.org/<slug>` into the dict; there is nothing to install and no runtime request.
