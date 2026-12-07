# MT-2 and PT-141 vial images: Rochelle's TB-500 image with the name redrawn (Archivo 700, 53px, stretch 114%, via txt.js)
# and the RX-04 chip taken from her GHK-Cu image. Run txt.js first: node txt.js '[["MT-2",53,114],["PT-141",53,114]]'
import sys
from PIL import Image
import numpy as np
R='/home/user/ryxa-preview/'
base=Image.open(R+'v/tb-500.webp').convert('RGBA'); A=np.array(base)
ghk=np.array(Image.open(R+'v/ghk-cu.webp').convert('RGBA'))
def make(name,out):
    B=A.copy()
    B[556:620,262:540]=np.repeat(A[558:559,262:540],64,axis=0)   # wipe old name with the clean row above it
    B[658:698,352:448]=ghk[658:698,352:448]                       # RX-04 chip from Rochelle's GHK-Cu image
    im=Image.fromarray(B)
    t=Image.open(f't-{name}-53-114.png').convert('RGBA'); bb=t.getchannel('A').getbbox()
    t=t.crop(bb); im.alpha_composite(t,(400-t.width//2,570))
    im.save(out,'WEBP',quality=90,method=6)
make('TB-500','chk-tb.webp'); make('MT-2',R+'v/mt-2.webp'); make('PT-141',R+'v/pt-141.webp')
o=Image.new('RGBA',(1080,400),(245,243,238,255))
for i,f in enumerate([R+'v/tb-500.webp','chk-tb.webp',R+'v/mt-2.webp',R+'v/pt-141.webp']):
    im=Image.open(f).convert('RGBA').crop((220,420,580,800)); o.alpha_composite(im.resize((270,285)),(i*270,0))
o.convert('RGB').save('cmp.png')
