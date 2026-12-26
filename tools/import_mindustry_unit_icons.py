# -*- coding: utf-8 -*-
"""Download official Mindustry combat-unit sprites (GPLv3 upstream), cache raw copies, and write 128px runtime icons.
Runtime ids: icons/mindustry/unit-<unit>.png. Usage: python tools/import_mindustry_unit_icons.py
"""
import io, json, os, sys, time, urllib.request
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'data', '_dl', 'mindustry_unit_sprites')
OUT = os.path.join(ROOT, 'icons', 'mindustry')
BASE = 'https://raw.githubusercontent.com/Anuken/Mindustry/master/core/assets-raw/sprites/units/'
def main():
    os.makedirs(RAW, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    pack = json.load(open(os.path.join(ROOT, 'packs', 'mindustry.json'), encoding='utf-8'))
    names = sorted(k[5:] for k in pack['items'] if k.startswith('unit-'))
    ok = 0; failed = []
    for n in names:
        cache = os.path.join(RAW, n + '.png')
        data = None
        if os.path.exists(cache) and os.path.getsize(cache) > 100:
            data = open(cache, 'rb').read()
        else:
            for attempt in range(4):
                try:
                    data = urllib.request.urlopen(urllib.request.Request(BASE + n + '.png', headers={'User-Agent': 'fbc-icon-import'}), timeout=20).read()
                    if data[:4] == b'\x89PNG': open(cache, 'wb').write(data); break
                    data = None
                except Exception as e:
                    time.sleep(0.8)
        if not data: failed.append(n); continue
        im = Image.open(io.BytesIO(data)).convert('RGBA')
        im.thumbnail((128, 128), Image.Resampling.LANCZOS)
        canvas = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
        canvas.paste(im, ((128 - im.width) // 2, (128 - im.height) // 2), im)
        canvas.save(os.path.join(OUT, 'unit-' + n + '.png'), optimize=True); ok += 1
    print('unit icons written', ok, '/', len(names), 'failed', failed)
    return 0 if not failed else 1
if __name__ == '__main__':
    sys.exit(main())
