#!/usr/bin/env python3
"""Icons and the navbar mark, built from the curated owl blueprint.

`assets/source/owlmovement.svg` is the source of truth: a hand-cleaned trace of the owl badge,
512x512 viewBox, transparent background, no wordmark. Everything the site publishes is derived
from it, so editing that file and re-running this script updates the whole icon set.

Outputs in `app/static/images/`:

    owl-mark.svg          navbar mark: the same art with the viewBox cropped to the artwork and
                          the editor's metadata stripped, because the header shows it at 72 px
    favicon.ico           16, 32, 48, 64, 128 px frames, each rendered at its own size
    favicon-256.png       256 px, 192-colour palette, transparent
    apple-touch-icon.png  180 px, flattened onto the brand navy (iOS composites alpha on black)

Usage:

    python3 tools/make_favicon.py                       # rebuild every derived file
    python3 tools/make_favicon.py --rebuild-blueprint   # re-trace the raster artwork into the
                                                        # blueprint; destroys hand edits
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / 'app' / 'static' / 'images'
BLUEPRINT = ROOT / 'assets' / 'source' / 'owlmovement.svg'
RASTER = ROOT / 'assets' / 'source' / 'owlmovement-original.png'
WORK = ROOT / '.cache' / 'favicon-work'   # outside build/, which the export deletes

SVG_NS = '{http://www.w3.org/2000/svg}'
VIEWBOX = 512              # the blueprint's coordinate system
ICO_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128)]
NAV_PADDING = 2            # blueprint units kept around the artwork in the navbar mark
NAV_RES = 224              # the header draws the mark at 72 px; 224 covers a 2x screen with margin
BRAND_NAVY = '#002E54'     # apple-touch-icon backing: iOS composites alpha on black

# --rebuild-blueprint only: how the blueprint was first produced from the 1024x1024 artwork.
CROP = (166, 22, 858, 510)   # owl badge; the wordmark halo starts at y=546
WHITE_TOL = 232              # min(RGB) above this counts as background white
CANVAS = 1024                # square working canvas
MARGIN = 0.025               # safe margin as a fraction of the canvas
FADE_BOTTOM = 0.07           # chest is cut by the crop; dissolve that edge
TRACE_RES = 512              # trace a half-size copy: clean splines, half the bytes


def log(msg: str) -> None:
    print(msg, flush=True)


# ---------------------------------------------------- blueprint -> SVG fragments
def blueprint_paths(svg: Path) -> list[tuple[str, str]]:
    """Return (d, fill) for every path, in document order, and nothing else."""
    root = ET.parse(svg).getroot()
    paths = []
    for node in root.iter(f'{SVG_NS}path'):
        d = node.get('d')
        fill = node.get('fill')
        if d and fill:
            paths.append((d, fill))
    if not paths:
        raise SystemExit(f'{svg} holds no filled paths')
    return paths


def artwork_box(svg: Path) -> tuple[int, int, int, int]:
    """Alpha bounding box of the artwork, in viewBox units."""
    WORK.mkdir(parents=True, exist_ok=True)
    png = WORK / 'blueprint-box.png'
    render(svg, VIEWBOX, png)
    box = Image.open(png).convert('RGBA').getbbox()
    if box is None:
        raise SystemExit(f'{svg} renders empty')
    return box


def write_svg(out: Path, paths: list[tuple[str, str]], view: tuple[float, float, float, float],
              label: str) -> None:
    x, y, w, h = view
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}" '
        f'height="{h}" role="img" aria-label="{label}">',
        f'  <title>{label}</title>',
    ]
    lines += [f'  <path d="{d}" fill="{fill}"/>' for d, fill in paths]
    lines.append('</svg>')
    out.write_text('\n'.join(lines) + '\n')


def render(svg: Path, size: int, out: Path) -> Image.Image:
    """Rasterise the blueprint at exactly `size` px with ImageMagick's SVG renderer."""
    subprocess.run(
        ['magick', '-background', 'none', str(svg), '-resize', f'{size}x{size}', str(out)],
        check=True,
    )
    return Image.open(out).convert('RGBA')


# --------------------------------------------------------------- derived output
def build_nav_mark() -> None:
    """Trace the blueprint again, small and cropped, because the header may not pay for the detail.

    Copying the blueprint's 843 paths straight into the navbar file costs about 240 KB. The mark is
    drawn at 72 px, so it is re-traced at NAV_RES instead: same artwork, a tenth of the bytes.
    """
    import vtracer

    x0, y0, x1, y1 = artwork_box(BLUEPRINT)
    x0, y0 = max(0, x0 - NAV_PADDING), max(0, y0 - NAV_PADDING)
    x1, y1 = min(VIEWBOX, x1 + NAV_PADDING), min(VIEWBOX, y1 + NAV_PADDING)

    flat = render(BLUEPRINT, VIEWBOX, WORK / 'nav-flat.png')
    cropped = flat.crop((x0, y0, x1, y1))
    scale = NAV_RES / cropped.size[0]
    small = cropped.resize((NAV_RES, max(1, round(cropped.size[1] * scale))), Image.LANCZOS)
    src = WORK / 'nav-mark-src.png'
    small.save(src)

    traced = WORK / 'nav-mark-trace.svg'
    vtracer.convert_file(str(src), str(traced), vtracer.Config(
        hierarchical='stacked', mode='spline', filter_speckle=4, color_precision=5,
        layer_difference=32, corner_threshold=60, length_threshold=3.0, max_iterations=10,
        splice_threshold=45, path_precision=1, optimize=1, adaptive=False,
    ))
    out = IMG_DIR / 'owl-mark.svg'
    write_svg(out, blueprint_paths(traced), (0, 0, small.size[0], small.size[1]),
              'Owlmovement owl mark')
    log(f'✓ svg {out.name} ({out.stat().st_size / 1024:.1f} KB, {small.size[0]}x{small.size[1]})')


def build_favicons() -> None:
    sizes = [size for size, _ in ICO_SIZES]
    frames = [render(BLUEPRINT, size, WORK / f'ico-{size}.png') for size in sizes]

    ico = IMG_DIR / 'favicon.ico'
    frames[-1].save(ico, format='ICO', sizes=ICO_SIZES, append_images=frames[:-1])
    log(f'✓ ico {ico.name} ({ico.stat().st_size / 1024:.1f} KB, {len(frames)} sizes: '
        + ', '.join(str(size) for size in sizes) + ')')

    # 192-colour palette: a fraction of the RGBA weight at an imperceptible error.
    wide = render(BLUEPRINT, 256, WORK / 'favicon-256.png')
    wide.quantize(colors=192, method=Image.FASTOCTREE).save(IMG_DIR / 'favicon-256.png', optimize=True)
    log(f'✓ png favicon-256.png ({IMG_DIR.joinpath("favicon-256.png").stat().st_size / 1024:.1f} KB, 256px)')

    # iOS ignores alpha: flatten onto the brand navy rather than let it composite on black.
    touch = Image.new('RGB', (180, 180), BRAND_NAVY)
    art = render(BLUEPRINT, 180, WORK / 'touch-src.png')
    touch.paste(art, (0, 0), art)   # mask, or the transparent pixels paste as black
    touch.quantize(colors=192, method=Image.FASTOCTREE).save(IMG_DIR / 'apple-touch-icon.png', optimize=True)
    log(f'✓ png apple-touch-icon.png ({IMG_DIR.joinpath("apple-touch-icon.png").stat().st_size / 1024:.1f} KB, 180px, opaque {BRAND_NAVY})')


# ------------------------------------------- optional: raster artwork -> blueprint
def background_mask(rgb: np.ndarray, tol: int = WHITE_TOL) -> np.ndarray:
    """Flood fill white from the border: only connected background goes transparent."""
    h, w, _ = rgb.shape
    bright = rgb.min(axis=2) > tol
    bg = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if bright[y, x] and not bg[y, x]:
                bg[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if bright[y, x] and not bg[y, x]:
                bg[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h and 0 <= nx < w and bright[ny, nx] and not bg[ny, nx]:
                bg[ny, nx] = True
                q.append((ny, nx))
    return bg


def to_rgba(rgb: np.ndarray, bg: np.ndarray) -> np.ndarray:
    """Recover edge alpha and un-premultiply, so no white fringe survives on dark tabs."""
    alpha = (~bg).astype(np.float32) * 255.0
    a_img = Image.fromarray(alpha.astype(np.uint8), mode='L').filter(ImageFilter.GaussianBlur(0.7))
    alpha = np.asarray(a_img).astype(np.float32)
    a = (alpha / 255.0)[..., None]
    straight = (rgb.astype(np.float32) - (1.0 - a) * 255.0) / np.where(a < 0.02, 1.0, a)
    return np.dstack([np.clip(straight, 0, 255), alpha]).round().astype(np.uint8)


def fade_bottom_edge(im: Image.Image, fraction: float) -> Image.Image:
    """Soften the flat cut where the crop sliced the owl's chest."""
    a = np.asarray(im.getchannel('A')).astype(np.float32)
    start = int(a.shape[0] * (1 - fraction))
    ramp = np.ones(a.shape[0], dtype=np.float32)
    t = np.linspace(0.0, 1.0, a.shape[0] - start, dtype=np.float32)
    ramp[start:] = np.cos(t * np.pi / 2) ** 2
    a *= ramp[:, None]
    out = im.copy()
    out.putalpha(Image.fromarray(a.round().astype(np.uint8), mode='L'))
    return out


def rebuild_blueprint() -> None:
    """Re-trace the source artwork. Overwrites the curated blueprint."""
    import vtracer

    im = Image.open(RASTER).convert('RGB').crop(CROP)
    rgba = to_rgba(np.asarray(im).astype(np.int16), background_mask(np.asarray(im)))

    badge = Image.fromarray(rgba, mode='RGBA')
    badge = fade_bottom_edge(badge.crop(badge.getbbox()), FADE_BOTTOM)
    inner = int(CANVAS * (1 - 2 * MARGIN))
    scale = inner / max(badge.size)
    badge = badge.resize((max(1, round(badge.size[0] * scale)), max(1, round(badge.size[1] * scale))),
                         Image.LANCZOS)
    canvas = Image.new('RGBA', (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.paste(badge, ((CANVAS - badge.size[0]) // 2, (CANVAS - badge.size[1]) // 2), badge)

    WORK.mkdir(parents=True, exist_ok=True)
    png = WORK / 'owlmovement-badge.png'
    canvas.save(png)
    trace_src = WORK / f'trace-{TRACE_RES}.png'
    canvas.resize((TRACE_RES, TRACE_RES), Image.LANCZOS).save(trace_src)

    traced = WORK / 'blueprint-trace.svg'
    vtracer.convert_file(str(trace_src), str(traced), vtracer.Config(
        hierarchical='stacked', mode='spline', filter_speckle=4, color_precision=6,
        layer_difference=8, corner_threshold=60, length_threshold=4.0, max_iterations=10,
        splice_threshold=45, path_precision=2, optimize=1, adaptive=False,
    ))
    write_svg(BLUEPRINT, blueprint_paths(traced),
              (0, 0, TRACE_RES, TRACE_RES), 'Owlmovement owl badge')
    log(f'✓ blueprint re-traced from {RASTER.name} -> {BLUEPRINT.relative_to(ROOT)} '
        f'({BLUEPRINT.stat().st_size / 1024:.1f} KB) — hand edits are gone')


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--rebuild-blueprint', action='store_true',
                    help='re-trace the raster artwork into the blueprint (destroys hand edits)')
    args = ap.parse_args()

    WORK.mkdir(parents=True, exist_ok=True)
    if args.rebuild_blueprint:
        rebuild_blueprint()

    build_nav_mark()
    build_favicons()
    return 0


if __name__ == '__main__':
    sys.exit(main())
