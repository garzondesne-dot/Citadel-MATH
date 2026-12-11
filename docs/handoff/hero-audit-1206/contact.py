#!/usr/bin/env python3
"""contact sheets: python3 -I contact.py <repo> <outdir> file1 [file2 ...] -> png/<key>.png (rows stacked, bbox red, feet line cyan y=135, idle height line yellow)"""
import sys, json
from PIL import Image, ImageDraw
REPO, OUT = sys.argv[1], sys.argv[2]
ART = f'{REPO}/public/art/heroes'
frames = json.load(open(f'{OUT}/out/frames.json'))
NAMES = ['idle', 'walk', 'attack', 'hit', 'win', 'fall', 'heal', 'portal', 'sit', 'healed', 'think', 'pant']
CW, CH = 256, 144
for f in sys.argv[3:]:
    im = Image.open(f'{ART}/{f}').convert('RGBA')
    W, H = im.size
    bg = Image.new('RGBA', (W + 70, H), (52, 54, 64, 255))
    for y in range(0, H, CH):
        for x in range(0, W, CW):
            if ((x // CW) + (y // CH)) % 2: ImageDraw.Draw(bg).rectangle([70 + x, y, 70 + x + CW - 1, y + CH - 1], fill=(60, 62, 74, 255))
    bg.alpha_composite(im, (70, 0)); d = ImageDraw.Draw(bg)
    L = [x for x in frames if x['file'] == f]
    ref = [x for x in L if x['row'] == 0 and x['col'] == 0 and not x['empty']]
    for x in L:
        ox, oy = 70 + x['col'] * CW, x['row'] * CH
        d.line([ox, oy + 135, ox + CW - 1, oy + 135], fill=(0, 220, 255, 200))
        if ref: d.line([ox, oy + 135 - ref[0]['h'] + 1, ox + CW - 1, oy + 135 - ref[0]['h'] + 1], fill=(255, 220, 0, 160))
        if x['empty']: d.text((ox + 100, oy + 60), 'EMPTY', fill=(255, 80, 80)); continue
        d.rectangle([ox + x['l'], oy + x['top'], ox + x['r'], oy + x['bot']], outline=(255, 60, 60, 255))
        d.text((ox + 3, oy + 3), f"h{x['h']} b{x['bot']}", fill=(255, 255, 255))
    if H > CH:
        for r in range(H // CH): d.text((4, r * CH + 60), NAMES[r], fill=(255, 255, 255))
    else: d.text((4, 60), 'idle8', fill=(255, 255, 255))
    bg.save(f"{OUT}/png/{f.replace('.webp', '')}.png")
    print('saved', f)
