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
