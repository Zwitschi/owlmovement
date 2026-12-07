#!/usr/bin/env python3
"""Owlmovement logo -> transparent badge -> SVG -> favicon.ico

Pipeline (see TODO.md):
  1. crop the owl badge out of the 1024x1024 RGB artwork (drops the "Corey Pellizzi" wordmark)
  2. flood-fill the white background away from the border only, so enclosed whites stay
  3. recover anti-aliased edges and un-premultiply their colour (no white fringe on dark tabs)
  4. centre on a square canvas with a safe margin
  5. vectorise with vtracer -> SVG
  6. pack a multi-resolution favicon.ico from the SVG

Usage:
    python tools/make_favicon.py            # full pipeline
    python tools/make_favicon.py --preview  # stop after the PNG stage
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'assets' / 'source' / 'owlmovement-original.png'
IMG_DIR = ROOT / 'app' / 'static' / 'images'
WORK = ROOT / '.cache' / 'favicon-work'   # outside build/, which the export deletes

# Owl badge only: ear tufts top out at y=36, the wordmark halo starts at y=546.
CROP = (166, 22, 858, 510)        # left, top, right, bottom
WHITE_TOL = 232                    # min(RGB) above this counts as background white
CANVAS = 1024                      # square working canvas
MARGIN = 0.025                     # safe margin as a fraction of the canvas
FADE_BOTTOM = 0.07                 # chest is cut by the crop; dissolve that edge
BRAND_NAVY = '#002E54'             # apple-touch-icon backing: iOS composites alpha on black


def log(msg: str) -> None:
    print(msg, flush=True)


# ---------------------------------------------------------------- 1. crop
def crop_badge(path: Path) -> Image.Image:
    im = Image.open(path).convert('RGB')
    log(f'✓ source {im.size[0]}x{im.size[1]} {im.mode}')
    box = CROP
    log(f'✓ crop {box} (wordmark excluded)')
    return im.crop(box)


# ------------------------------------------------- 2. background flood fill
def background_mask(rgb: np.ndarray, tol: int = WHITE_TOL) -> np.ndarray:
    """Flood fill white from the border: only *connected* background goes transparent."""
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


# ------------------------------------------------------- 3. alpha recovery
def to_rgba(rgb: np.ndarray, bg: np.ndarray) -> np.ndarray:
    alpha = (~bg).astype(np.float32) * 255.0

    # Soften the cut edge one pixel so the trace doesn't inherit stair-steps.
    a_img = Image.fromarray(alpha.astype(np.uint8), mode='L')
    a_img = a_img.filter(ImageFilter.GaussianBlur(0.7))
    alpha = np.asarray(a_img).astype(np.float32)

    # Un-premultiply: source was composited over white, so recover the pure colour.
    a = (alpha / 255.0)[..., None]
    safe = np.where(a < 0.02, 1.0, a)
    straight = (rgb.astype(np.float32) - (1.0 - a) * 255.0) / safe
    straight = np.clip(straight, 0, 255)

    out = np.dstack([straight, alpha]).round().astype(np.uint8)
    return out


# ------------------------------------------------------------ 4. framing
def fade_bottom_edge(im: Image.Image, fraction: float) -> Image.Image:
    """Soften the flat cut where the crop sliced the owl's chest."""
    if fraction <= 0:
        return im
    a = np.asarray(im.getchannel('A')).astype(np.float32)
    h = a.shape[0]
    start = int(h * (1 - fraction))
    ramp = np.ones(h, dtype=np.float32)
    t = np.linspace(0.0, 1.0, h - start, dtype=np.float32)
    ramp[start:] = np.cos(t * np.pi / 2) ** 2  # smoothstep-ish, hits 0 at the cut
    a *= ramp[:, None]
    out = im.copy()
    out.putalpha(Image.fromarray(a.round().astype(np.uint8), mode='L'))
    return out


def frame(rgba: np.ndarray) -> tuple[Image.Image, Image.Image]:
    """Return the square favicon canvas plus the tight badge, which the nav mark reuses."""
    im = Image.fromarray(rgba, mode='RGBA')
    bbox = im.getbbox()  # alpha-aware
    im = im.crop(bbox)
    log(f'✓ alpha bbox {bbox} -> {im.size[0]}x{im.size[1]}')
    im = fade_bottom_edge(im, FADE_BOTTOM)
    tight = im.copy()

    inner = int(CANVAS * (1 - 2 * MARGIN))
    scale = inner / max(im.size)
    im = im.resize((max(1, round(im.size[0] * scale)), max(1, round(im.size[1] * scale))),
                   Image.LANCZOS)

    canvas = Image.new('RGBA', (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.paste(im, ((CANVAS - im.size[0]) // 2, (CANVAS - im.size[1]) // 2), im)
    log(f'✓ framed on {CANVAS}x{CANVAS} canvas (margin {MARGIN:.0%})')
    return canvas, tight


# ------------------------------------------------------------ 5. vectorise
TRACE_RES = 512   # trace a half-size copy: geometry stays clean, byte count halves


def vectorise(png: Path, svg: Path) -> None:
    """Colour trace of a 512 px copy: clean splines without chasing anti-alias noise."""
    import vtracer

    trace_src = WORK / f'trace-{TRACE_RES}.png'
    Image.open(png).convert('RGBA').resize((TRACE_RES, TRACE_RES), Image.LANCZOS).save(trace_src)

    cfg = vtracer.Config(
        clustering='color-cluster',
        hierarchical='stacked',
        mode='spline',
        filter_speckle=4,      # keep the fine feather lines
        color_precision=6,
        layer_difference=8,
        corner_threshold=60,
        length_threshold=4.0,
        max_iterations=10,
        splice_threshold=45,
        simplify=None,
        path_precision=2,
        optimize=1,
        adaptive=False,
    )
    vtracer.convert_file(str(trace_src), str(svg), cfg)

    rewrite_head(svg, TRACE_RES, TRACE_RES, 'Owlmovement owl badge')
    log(f'✓ svg {svg.name} ({svg.stat().st_size / 1024:.1f} KB)')


def rewrite_head(svg: Path, width: int, height: int, label: str) -> None:
    """Replace vtracer's bare <svg> tag with one that carries a viewBox and a title."""
    lines = svg.read_text().splitlines()
    for i, line in enumerate(lines):
        if line.startswith('<svg'):
            lines[i] = (
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
                f'width="{width}" height="{height}" role="img" aria-label="{label}">'
            )
            lines.insert(i + 1, f'  <title>{label}</title>')
            break
    svg.write_text('\n'.join(lines) + '\n')


NAV_RES = 192   # the navbar draws the mark about 72 px tall, so 192 px covers a 2x screen


def build_nav_mark(tight: Image.Image, svg: Path) -> None:
    """Vector owl without the wordmark, for the navbar. The site name is HTML text there.

    Traced small on purpose: the favicon trace is 239 KB at 512 px, which is not a price a
    navbar may pay, and at 72 px display height the extra detail never reaches the screen.
    """
    import vtracer

    w, h = tight.size
    scale = NAV_RES / max(w, h)
    small = tight.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
    src = WORK / 'nav-mark-src.png'
    small.save(src)

    cfg = vtracer.Config(
        hierarchical='stacked',
        mode='spline',
        filter_speckle=5,       # 8 erased the black contour at this size
        color_precision=4,
        layer_difference=48,
        corner_threshold=60,
        length_threshold=3.0,
        max_iterations=10,
        splice_threshold=45,
        path_precision=1,
        optimize=1,
        adaptive=False,
    )
    vtracer.convert_file(str(src), str(svg), cfg)
    rewrite_head(svg, small.size[0], small.size[1], 'Owlmovement owl mark')
    log(f'✓ svg {svg.name} ({svg.stat().st_size / 1024:.1f} KB, {small.size[0]}x{small.size[1]})')


# --------------------------------------------------------------- 6. favicon
# 256 px is left out of the .ico on purpose (it alone would add ~85 KB to a 42 KB file);
# it ships as a standalone PNG together with the 180 px apple-touch-icon instead.
ICO_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128)]


def build_favicons(badge: Image.Image) -> None:
    frames = [badge.resize(size, Image.LANCZOS) for size in ICO_SIZES]
    ico = IMG_DIR / 'favicon.ico'
    frames[-1].save(ico, format='ICO', sizes=ICO_SIZES, append_images=frames[:-1])
    log(f'✓ ico {ico.name} ({ico.stat().st_size / 1024:.1f} KB, {len(frames)} sizes: '
        + ', '.join(str(w) for w, _ in ICO_SIZES) + ')')

    # 192-colour palette: 5x smaller than RGBA at an imperceptible error (MAE ~2.5/255).
    transparent = IMG_DIR / 'favicon-256.png'
    badge.resize((256, 256), Image.LANCZOS).quantize(
        colors=192, method=Image.FASTOCTREE).save(transparent, optimize=True)
    log(f'✓ png {transparent.name} ({transparent.stat().st_size / 1024:.1f} KB, 256px)')

    # iOS ignores alpha and composites transparent icons on black, which swallows the
    # owl's black outline. Flatten onto the brand navy instead: no alpha, by design.
    touch = IMG_DIR / 'apple-touch-icon.png'
    flat = Image.new('RGB', (180, 180), BRAND_NAVY)
    flat.paste(badge.resize((180, 180), Image.LANCZOS), (0, 0), badge.resize((180, 180), Image.LANCZOS))
    flat.quantize(colors=192, method=Image.FASTOCTREE).save(touch, optimize=True)
    log(f'✓ png {touch.name} ({touch.stat().st_size / 1024:.1f} KB, 180px, opaque {BRAND_NAVY})')


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', action='store_true', help='stop after the transparent PNG')
    args = ap.parse_args()

    WORK.mkdir(parents=True, exist_ok=True)

    badge = crop_badge(SRC)
    rgb = np.asarray(badge).astype(np.int16)
    bg = background_mask(np.asarray(badge))
    log(f'✓ background {100 * bg.mean():.1f}% of crop')

    rgba = to_rgba(rgb, bg)
    framed, tight = frame(rgba)
    png = WORK / 'owlmovement-badge.png'
    framed.save(png)
    log(f'✓ png {png}')

    if args.preview:
        return 0

    svg = IMG_DIR / 'owlmovement.svg'
    vectorise(png, svg)
    build_nav_mark(tight, IMG_DIR / 'owl-mark.svg')
    build_favicons(framed)
    return 0


if __name__ == '__main__':
    sys.exit(main())
