#!/usr/bin/env python3
"""Draw the traced 'archlinux' lettering as SVG and PNG. Needs numpy and OpenCV."""
from pathlib import Path

import cv2
import numpy as np

ASSETS = Path(__file__).resolve().parent.parent / "assets"
def P(s): return [tuple(map(float,p.split(","))) for p in s.split()]
outlines=[
 # a, and its counter
 P("20,69 20,54 26,49.5 33,47 40,46 48,46.5 54,49 58,53 60.5,58.5 61,65 61,90 64,93 70,92 69,101 65,104 59,106 53,105 49,101.5 44,105 37,106 29,105 23,101 20,95 20,88 23,81 29,76 38,73 47,70 47,65 44,61 38,60 31,62 26,65.5"),
 P("47,80 40,81.5 36,85 36,90 38,93 42,94 47,91.5"),
 # r
 P("79,47.5 90.5,47.5 90.5,55 95,50 101,46.5 108,46 115,49 121,54 117,59 113,65 108,62 102,60.5 96,62 92,66 90.5,71 90.5,104.5 79,104.5"),
 # c
 P("170,50 170,65 164,62 158,59.5 151,59 145,62 140,68 138,76 140,84 145,90 152,92.5 159,92 170,87.5 170,103 162,106 153,107 142,105 133,101 127,94 124,86 123,76 125,66 130,57 137,50 146,47 153,46 162,47"),
 # h
 P("180,19 192,19 192,52 198,47.5 207,46 216,48 223,53 227,60 228,68 228,105 216,105 216,69 214,62 208,59 201,59 196,62 192,68 192,105 180,105"),
 # l, i, dot
 P("242,19 252,19 252,105 242,105"), P("266,47.5 276,47.5 276,105 266,105"), P("271,25 277,31 271,37 265,31"),
 # n
 P("288,48 298,48 298,54.5 304,49.5 311,47.5 320,49 327,53 331,58.5 333,66 333,105 323,105 323,66 320.5,59.5 315,55.5 308,55 302,58 298,64 298,105 288,105"),
 # u
 P("342,48 351,48 351,88 353.5,95 359,98.5 366,98.5 373,96 377,91 378,84 378,48 387,48 387,105 379,105 379,99.5 373,104 365,106 356,105 348,101 343.5,94 342,86"),
 # x (two crossed bars)
 P("393,48 400,48 440,105 433,105"), P("433,48 440,48 399,105 392,105"),
]
# zig-zag fill lines, each a single path running back and forth across a stroke
zigs=[
 P("20,69 26,49.5 22,62 40,46 26,65.5 54,49 31,62 58,53 38,60 60.5,58.5 47,65 61,65 47,70 61,90 47,80 61,90"),
 P("47,70 29,76 40,81.5 23,81 36,85 20,88 36,90 20,95 38,93 23,101 42,94 29,105 47,91.5 37,106 49,101.5 44,105"),
 P("47,91.5 64,93 49,101.5 69,101 53,105 65,104 49,101.5 70,92"),
 P("79,104.5 90.5,47.5 79,104.5 90.5,57"),
 P("90.5,55 101,46.5 90.5,71 108,46 92,66 115,49 96,62 121,54 102,60.5 117,59 108,62 113,65"),
 P("170,65 162,47 164,62 146,47 158,59.5 137,50 151,59 130,57 145,62 125,66 140,68 123,76 138,76 124,86 140,84 127,94 145,90 133,101 152,92.5 142,105 159,92 162,106 170,87.5 170,103"),
 P("180,105 192,19 180,105 192,52"),
 P("192,52 207,46 192,68 216,48 196,62 223,53 201,59 227,60 208,59 228,68 214,62 228,68 216,69 228,68 216,105 228,85 216,105"),
 P("242,105 252,19"), P("266,105 276,47.5"), P("265,31 277,31"),
 P("288,105 298,54.5 288,105 298,64 288,48"),
 P("298,54.5 311,47.5 298,64 320,49 302,58 327,53 308,55 331,58.5 315,55.5 333,66 320.5,59.5 333,66 323,105 333,66 323,66 333,105"),
 P("342,48 351,88 342,86 353.5,95 343.5,94 359,98.5 348,101 366,98.5 356,105 373,96 365,106 377,91 379,99.5 378,84 387,105 378,48 387,105 387,48"),
 P("393,48 440,105"), P("440,48 392,105"),
]
S=8; OX,OY,W,H=0,0,460,125          # canvas in source pixels
def ramp(x,stops): return np.stack([np.interp(x,[s[0] for s in stops],[s[1][k] for s in stops]) for k in range(3)],-1)/255
core=[(20,(255,160,0)),(80,(255,165,15)),(108,(252,170,95)),(138,(246,160,232)),(200,(238,150,242)),(262,(225,130,245)),(310,(220,150,248)),(350,(175,165,250)),(385,(45,170,245)),(440,(20,165,240))]
halo=[(20,(230,25,0)),(80,(235,20,0)),(120,(215,20,80)),(180,(170,20,170)),(260,(110,20,215)),(330,(50,20,235)),(440,(10,20,240))]
def coverage():
    m=np.zeros((H*S*2,W*S*2),np.uint8)
    def line(path,width,closed):
        pts=(np.array(path)*S*2*16).round().astype(np.int32)
        cv2.polylines(m,[pts],closed,255,int(width*S*2),cv2.LINE_AA,4)
    for o in outlines: line(o,1.5,True)
    for z in zigs: line(z,1.1,False)
    return cv2.resize(m,(W*S,H*S),interpolation=cv2.INTER_AREA).astype(np.float32)/255
a=coverage()[...,None]
x=(np.arange(W*S)+.5)/S
C=ramp(x,core)[None]; G=ramp(x,halo)[None]
def blur(v,s): return cv2.GaussianBlur(v,(0,0),s*S)[...,None]
glow=G*(0.9*blur(a,1.8)+1.1*blur(a,6))
img=np.clip(C*a+glow*(1-a),0,1)
cv2.imwrite(str(ASSETS / "archlinux_text_sharp.png"),(img[...,::-1]*255).round().astype(np.uint8))

def d(path,closed): return "M"+" L".join(f"{px:g},{py:g}" for px,py in path)+(" Z" if closed else "")
def grad(name,stops): return f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0">'+"".join(f'<stop offset="{s/W:.4f}" stop-color="rgb{c}"/>' for s,c in stops)+"</linearGradient>"
def paths(colour):
    return (f'<g fill="none" stroke="url(#{colour})" stroke-linejoin="round" stroke-linecap="round">'
            f'<path stroke-width="1.5" d="{" ".join(d(o,True) for o in outlines)}"/>'
            f'<path stroke-width="1.1" d="{" ".join(d(z,False) for z in zigs)}"/></g>')
svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*S}" height="{H*S}" viewBox="0 0 {W} {H}">\n<defs>{grad("core",core)}{grad("halo",halo)}'
     f'<filter id="glow" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><feGaussianBlur stdDeviation="3"/></filter></defs>\n'
     f'<g filter="url(#glow)">{paths("halo")}{paths("halo")}</g>\n{paths("core")}\n</svg>\n')
(ASSETS / "archlinux_text.svg").write_text(svg)
