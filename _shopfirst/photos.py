"""Install the Blender product photos (Dal's "product pictures suck", 6 Dec 2026).
usage: python3 _shopfirst/photos.py <renders_dir>
  <renders_dir>/hq/dark-<slug>.png  800x1000 studio shots   -> ph/<slug>.webp (640x800 centre crop, home cards)
  <renders_dir>/hq/trio.png         1600x1000 hero          -> ph/trio.webp
  <renders_dir>/cut/<slug>.png      transparent cut-outs    -> v/<img>.webp, fitted to the old cut-outs' exact box
  <renders_dir>/cut/bpc-157-2x.png  transparent, 2x         -> a/bpc-hi.webp
The old flat cut-outs all sit in the box (161,85)-(638,891) of 800x1000, so every page layout stays as it was."""
import os, sys
from PIL import Image

R = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUGS = ['bpc-157', 'tb-500', 'bpc-157-tb-500', 'kpv', 'glow', 'klow', 'retatrutide', 'tesamorelin', 'cjc-1295-dac',
         'cjc-1295-no-dac', 'mots-c', 'nad', 'epitalon', 'semax', 'selank', 'dsip', 'ghk-cu', 'mt-2', 'pt-141']
VNAME = {'bpc-157-tb-500': 'bpc-tb-10', 'cjc-1295-dac': 'cjcdac-5mg'}
BOX = (161, 85, 638, 891)


def card(src, dst):
    im = Image.open(src).convert('RGB')
    w, h = im.size
    cw = int(w * 0.8)
    x = (w - cw) // 2
    im = im.crop((x, 0, x + cw, h)).resize((640, 800), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=86, method=6)


def fit(src, dst, scale=1):
    im = Image.open(src).convert('RGBA')
    bb = im.getchannel('A').point(lambda a: 255 if a > 40 else 0).getbbox()
    im = im.crop(bb)
    bx = [v * scale for v in BOX]
    th = bx[3] - bx[1]
    tw = round(im.width * th / im.height)
    im = im.resize((tw, th), Image.LANCZOS)
    out = Image.new('RGBA', (800 * scale, 1000 * scale), (0, 0, 0, 0))
    cx = (bx[0] + bx[2]) // 2
    out.alpha_composite(im, (cx - tw // 2, bx[1]))
    out.save(dst, 'WEBP', quality=88, method=6)


for s in SLUGS:
    card(os.path.join(R, 'hq', f'dark-{s}.png'), os.path.join(REPO, 'ph', f'{s}.webp'))
    fit(os.path.join(R, 'cut', f'{s}.png'), os.path.join(REPO, 'v', VNAME.get(s, s) + '.webp'))
im = Image.open(os.path.join(R, 'hq', 'trio.png')).convert('RGB')
im.save(os.path.join(REPO, 'ph', 'trio.webp'), 'WEBP', quality=86, method=6)
fit(os.path.join(R, 'cut', 'bpc-157-2x.png'), os.path.join(REPO, 'a', 'bpc-hi.webp'), scale=2)
print('ok', len(SLUGS), 'products')
