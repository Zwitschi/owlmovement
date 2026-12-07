#!/usr/bin/env python3
"""Purge the Cloudflare edge cache for the site.

Cloudflare caches `/static/*` for four hours (Netlify's default `max-age`), so a deploy that rewrites
the stylesheet or a background image can sit behind stale copies. This script drops those copies.

Usage:
    python3 tools/purge_cache.py                  # everything in the zone
    python3 tools/purge_cache.py --soft           # exit 0 even when the purge fails
    python3 tools/purge_cache.py --list URL ...   # just these URLs (max 30 per request)

Reads CLOUDFLARE_API_TOKEN (or CLOUDFLARE_PURGE_TOKEN) and CLOUDFLARE_ZONE_ID from the
environment, falling back to `.env` in the repository root.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = 'https://api.cloudflare.com/client/v4'
ZONE_NAME = 'coreypellizzi.com'


def load_env() -> None:
    """Read `.env` for the two secrets, without overriding anything already exported."""
    env_file = ROOT / '.env'
    if not env_file.exists():
        return
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        os.environ.setdefault(key.strip(), value.strip())


def token() -> str:
    value = os.environ.get('CLOUDFLARE_PURGE_TOKEN') or os.environ.get('CLOUDFLARE_API_TOKEN')
    if not value:
        raise SystemExit('CLOUDFLARE_PURGE_TOKEN or CLOUDFLARE_API_TOKEN must be set')
    return value


def request(method: str, path: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(
        f'{API}{path}', data=data, method=method,
        headers={'Authorization': f'Bearer {token()}', 'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read())


def zone_id() -> str:
    explicit = os.environ.get('CLOUDFLARE_ZONE_ID')
    if explicit:
        return explicit
    result = request('GET', f'/zones?name={ZONE_NAME}')
    zones = result.get('result') or []
    if not zones:
        raise SystemExit(f'no Cloudflare zone found for {ZONE_NAME}')
    return zones[0]['id']


def purge(paths: list[str] | None = None) -> dict:
    payload = {'files': paths} if paths else {'purge_everything': True}
    return request('POST', f'/zones/{zone_id()}/purge_cache', payload)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--list', nargs='+', metavar='URL', help='purge only these URLs')
    parser.add_argument('--soft', action='store_true', help='exit 0 when the purge fails')
    args = parser.parse_args()

    load_env()
    try:
        result = purge(args.list)
    except (urllib.error.URLError, urllib.error.HTTPError, SystemExit) as error:
        print(f'✗ purge failed: {error}', file=sys.stderr)
        return 0 if args.soft else 1

    if not result.get('success'):
        print(f'✗ purge rejected: {result.get("errors")}', file=sys.stderr)
        return 0 if args.soft else 1

    target = f'{len(args.list)} URLs' if args.list else 'the whole zone'
    print(f'✓ purged {target}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
