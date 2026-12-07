# tools

Build-time helpers. Nothing here runs as part of the site.

## `make_favicon.py`

Turns the owl artwork into the icon set in `app/static/images/`. The source image lives outside the published
tree, at `assets/source/owlmovement-original.png` (1024x1024, white background, wordmark included), because the
export copies everything under `app/static` and the 1.09 MB original is not served to visitors.

| Output | Purpose |
| --- | --- |
| `owlmovement.svg` | transparent vector badge (512 px trace of the cropped artwork) |
| `owl-mark.svg` | navbar mark: the owl alone, traced at 192 px (36 KB) because the 239 KB favicon trace is too heavy for a header; no wordmark, the site name is HTML text beside it |
| `favicon.ico` | 16, 32, 48, 64, 128 px frames, PNG-compressed, transparent |
| `favicon-256.png` | 256 px hi-dpi fallback, 192-colour palette |
| `apple-touch-icon.png` | 180 px iOS tile, flattened onto the brand navy `#002E54` (iOS composites alpha on black) |

```sh
python3 tools/make_favicon.py            # full pipeline
python3 tools/make_favicon.py --preview  # stop after the transparent PNG
```

Pipeline: crop to the badge (the wordmark is dropped), flood-fill the white background away from the
crop border only, recover edge alpha and un-premultiply the colours, frame on a square canvas, trace with
`vtracer`, then downscale `favicon.ico` and the PNGs from the 1024 px badge.

Requirements: `vtracer`, Pillow and numpy, all declared in `requirements-dev.txt`
(`python3 -m pip install -r requirements-dev.txt`), plus ImageMagick for the verification renders.
They stay out of `requirements.txt` because the deploy installs only what the site needs at runtime.

Known limitation: at 16 px the artwork's black outer outline merges with a near-black browser tab, so mainly the
eyes read; 32 px and up are unaffected. The owner accepted that on 2026-12-07 rather than adding a halo or an
opaque badge, which would have changed the mark's look at every size.

Intermediate files go to `.cache/favicon-work/`, outside `build/`. `generate_static.py` deletes `build/`
on every run, so keeping the scratch files there made the two scripts order-dependent; they are not any more,
and either order produces the same icons.
