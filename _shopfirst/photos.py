"""Install the Blender product photos (Dal's "product pictures suck", 6 Dec 2026).
usage: python3 _shopfirst/photos.py <renders_dir>
  <renders_dir>/hq/dark-<slug>.png  800x1000 studio shots   -> ph/<slug>.webp (640x800 crop around the vial, home cards)
  <renders_dir>/hq/trio.png         1600x1000 hero          -> ph/trio.webp
Product, shop and category pages keep Rochelle's own vial cut-outs (v/, a/bpc-hi.webp): side by side on light
backgrounds hers read better than a transparent cut of this render, so only the home cards and hero change."""
import os, sys
from PIL import Image

R = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUGS = ['bpc-157', 'tb-500', 'bpc-157-tb-500', 'kpv', 'glow', 'klow', 'retatrutide', 'tesamorelin', 'cjc-1295-dac',
         'cjc-1295-no-dac', 'mots-c', 'nad', 'epitalon', 'semax', 'selank', 'dsip', 'ghk-cu', 'mt-2', 'pt-141']


def card(src, dst):
    # 4:5 crop around the vial (it stands at about y 230-740 of 1000), no stretching
    im = Image.open(src).convert('RGB').resize((800, 1000), Image.LANCZOS)
    im = im.crop((108, 120, 692, 850)).resize((640, 800), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=86, method=6)


for s in SLUGS:
    card(os.path.join(R, 'hq', f'dark-{s}.png'), os.path.join(REPO, 'ph', f'{s}.webp'))
im = Image.open(os.path.join(R, 'hq', 'trio.png')).convert('RGB')
im.save(os.path.join(REPO, 'ph', 'trio.webp'), 'WEBP', quality=86, method=6)
print('ok', len(SLUGS), 'products')
