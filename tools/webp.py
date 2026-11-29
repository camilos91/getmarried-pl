#!/usr/bin/env python3
"""Tworzy wersje .webp obok zdjęć JPG/PNG w static/ (tylko gdy WebP jest mniejszy).
Oryginały zostają — stare adresy zdjęć (Grafika Google, og:image) dalej działają.
Uruchom po dodaniu nowych zdjęć: python3 tools/webp.py"""
import os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / 'static'
made = skipped = 0
before = after = 0
for p in ROOT.rglob('*'):
    if p.suffix.lower() not in ('.jpg', '.jpeg', '.png'):
        continue
    out = p.with_suffix('.webp')
    if out.exists() and out.stat().st_mtime >= p.stat().st_mtime:
        continue
    im = Image.open(p)
    im.load()
    alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)
    im = im.convert('RGBA' if alpha else 'RGB')
    im.save(out, 'WEBP', quality=90 if alpha else 88, method=6)
    o, w = p.stat().st_size, out.stat().st_size
    if w >= o * 0.97:          # brak realnego zysku — zostaje JPG/PNG
        out.unlink(); skipped += 1
        continue
    made += 1; before += o; after += w
print(f'WebP: {made} nowych, {skipped} pominiętych; {before/1e6:.1f} MB -> {after/1e6:.1f} MB')
