#!/usr/bin/env python3
"""Web-sized variants of the images the content JSON references.

A card shows an image about 360 px wide, so serving the 1672 px original wastes bandwidth. This
script reads every image path in `content.json` and writes smaller WebP files next to it:

    app/static/images/cards/<stem>-400w.webp   half-size screens
    app/static/images/cards/<stem>-800w.webp   2x screens
    app/static/images/cards/<stem>.webp        animated sources, one file, frames kept

Templates pick them up through the `card_webp` Jinja filter, which returns a srcset string or an
empty string when no variant exists. Originals stay untouched and remain the fallback.

Usage: python3 tools/make_card_images.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / 'app' / 'static'
OUT = STATIC / 'images' / 'cards'
WIDTHS = (400, 800)
QUALITY = 80
ANIM_MAX = 280       # the source animation is 320 px; 280 keeps it legible at card size
ANIM_QUALITY = 58


def content_images() -> list[Path]:
    data = json.loads((ROOT / 'content.json').read_text())
    found: list[Path] = []
    for section in ('featured_projects', 'portfolio_items', 'projects'):
        for item in data.get(section, []):
            url = item.get('image')
            if isinstance(url, str) and url.startswith('/static/'):
                path = STATIC / url[len('/static/'):]
                if path.exists() and path not in found:
                    found.append(path)
    return found


def still_variants(src: Path) -> list[Path]:
    written = []
    with Image.open(src) as im:
        width = im.width
    for target in WIDTHS:
        if target >= width:
            continue
        dest = OUT / f'{src.stem}-{target}w.webp'
        subprocess.run(['magick', str(src), '-resize', f'{target}x', '-quality', str(QUALITY),
                        '-define', 'webp:method=6', str(dest)], check=True)
        written.append(dest)
    return written


def animated_variant(src: Path) -> list[Path]:
    """An animation keeps one file: 37 frames of 320 px cost 2.3 MB as a GIF, 10x less as WebP."""
    dest = OUT / f'{src.stem}.webp'
    subprocess.run(
        ['magick', str(src), '-coalesce', '-resize', f'{ANIM_MAX}x', '-layers', 'Optimize',
         '-quality', str(ANIM_QUALITY), '-define', 'webp:method=6', '-define', 'webp:loop=0',
         str(dest)],
        check=True,
    )
    return [dest]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    images = content_images()
    if not images:
        print('no image paths found in content.json')
        return 1

    total_before = total_after = 0
    for src in images:
        with Image.open(src) as im:
            frames = getattr(im, 'n_frames', 1)
        made = animated_variant(src) if frames > 1 else still_variants(src)
        if not made:
            continue
        before = src.stat().st_size
        after = sum(p.stat().st_size for p in made)
        total_before += before
        total_after += after
        detail = ', '.join(f'{p.name} {p.stat().st_size // 1024} KB' for p in made)
        print(f'✓ {src.name:32} {before // 1024:5} KB → {after // 1024:5} KB  ({detail})')

    print(f'\ntotal: {total_before // 1024} KB → {total_after // 1024} KB')
    return 0


if __name__ == '__main__':
    sys.exit(main())
