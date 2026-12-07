# tools

Build-time helpers. Nothing here runs as part of the site.

## `make_favicon.py`

Turns the owl artwork into the icon set in `app/static/images/`:

| Output | Purpose |
| --- | --- |
| `owlmovement.svg` | transparent vector badge (512 px trace of the cropped artwork) |
| `favicon.ico` | 16, 32, 48, 64, 128 px frames, PNG-compressed, transparent |
| `favicon-256.png` | 256 px hi-dpi fallback, 192-colour palette |
| `apple-touch-icon.png` | 180 px iOS tile, 192-colour palette |

```sh
python3 tools/make_favicon.py            # full pipeline
python3 tools/make_favicon.py --preview  # stop after the transparent PNG
```

Pipeline: crop to the badge (the wordmark is dropped), flood-fill the white background away from the
crop border only, recover edge alpha and un-premultiply the colours, frame on a square canvas, trace with
`vtracer`, then downscale `favicon.ico` and the PNGs from the 1024 px badge.

Requirements: `vtracer` (`python3 -m pip install --user vtracer`), Pillow, numpy, and ImageMagick for the
verification renders. All three are missing from `requirements.txt` on purpose: they are build-time only.

Intermediate files go to `build/favicon-work/`, so run this **before** `python3 generate_static.py`,
which deletes `build/` (tracked as finding F7 in `TODO.md`).
