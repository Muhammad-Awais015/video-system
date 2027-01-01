#!/usr/bin/env python3
"""Jellyfish v3: ONE continuous scene, element-by-element animation.
Cutouts extracted from exploded generated pic; each element moves.
No scene cuts, no crossfades between finished images."""
import math, subprocess, wave, struct
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageEnhance
from scipy import ndimage

BASE = "/home/hatch/workspace/video-system/projects/jellyfish-ad"
EXP = f"{BASE}/media-generation-jellyfish-exploded-0-5687e159-3a02-4b37-be69-fdeed8bd66b8.webp"
HERO = f"{BASE}/media-generation-jellyfish-hero-0-752367f6-5f80-4582-9d2a-286c5c9cc533.webp"
OUT = "/home/hatch/workspace/your_files/jellyfish-ad-v3.mp4"
W, H, FPS, DUR = 720, 1280, 30, 24.0

# ---------- extract element cutouts (neutral-black shoe vs blue ocean) ----------
src = Image.open(EXP).convert("RGB")
a = np.asarray(src).astype(int)
mx, mn = a.max(2), a.min(2)
mask = (mx < 100) & ((mx - mn) < 18)
REGS = {"upper": (120,150,1000,780), "insole": (140,800,960,1170),
        "midsole": (120,1270,980,1650), "outsole": (130,1700,960,2070)}
elems = {}
for name,(x0,y0,x1,y1) in REGS.items():
    m = mask[y0:y1, x0:x1]
    m = ndimage.binary_closing(m, structure=np.ones((13,13)))
    lab,n = ndimage.label(m); sizes = ndimage.sum(m,lab,range(1,n+1))
    m = np.isin(lab,[np.argmax(sizes)+1]); m = ndimage.binary_fill_holes(m)
    m = ndimage.binary_opening(m, structure=np.ones((3,3)))
    if name == "outsole": m[235:, :165] = False  # rock patch bottom-left
    crop = src.crop((x0,y0,x1,y1))
    alpha = Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new("RGBA", crop.size); out.paste(crop,(0,0)); out.putalpha(alpha)
    out = out.crop(out.getbbox())
    out = ImageEnhance.Brightness(out).enhance(1.25)
    elems[name] = out
    print(name, out.size)

# ---------- background plate: same ocean world whole clip ----------
plate = Image.open(HERO).convert("RGB")
plate = plate.resize((int(W*1.25), int(H*1.25)))
plate = plate.filter(ImageFilter.GaussianBlur(8))
plate = ImageEnhance.Brightness(plate).enhance(0.72)
plate = ImageEnhance.Color(plate).enhance(1.15)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(p,s): return ImageFont.truetype(p,s)

def smooth(x): x=max(0.,min(1.,x)); return x*x*(3-2*x)
def seg(t,a,b): return smooth((t-a)/(b-a))

# element layout: assembled centre-y -> exploded centre-y, split/rejoin times
LAY = {  # name: (width, y_asm, y_exp, split_a, split_b, join_a, join_b, label, sub)
 "upper":   (630, 575, 295, 3.5,5.2, 16.6,18.0, "UPPER","Secure Fit"),
 "insole":  (585, 650, 545, 5.2,6.9, 15.4,16.6, "INSOLE","Soft Comfort"),
 "midsole": (600, 690, 775, 6.9,8.6, 14.2,15.4, "MIDSOLE","Cushioned Ride"),
 "outsole": (590, 730, 1005, 8.6,10.3, 13.0,14.2, "OUTSOLE","Strong Grip"),
}
ORDER = ["outsole","midsole","insole","upper"]  # draw bottom first

rng = np.random.default_rng(7)
bubbles = [(rng.uniform(0,W), rng.uniform(0,H), rng.uniform(1.5,5), rng.uniform(14,42)) for _ in range(70)]

def text_c(d, cx, y, s, f, fill, alpha=255):
    w = d.textlength(s, font=f)
    d.text((cx-w/2, y), s, font=f, fill=fill+(alpha,))

_spr_cache={}
def sprite(name,w2):
    k=(name,w2)
    if k not in _spr_cache:
        el=elems[name]; h2=int(el.height*w2/el.width)
        spr=el.resize((w2,h2),Image.LANCZOS)
        sh=Image.new("RGBA",(w2,h2),(0,0,0,0))
        sh.putalpha(spr.split()[3].point(lambda v:int(v*0.45)))
        _spr_cache[k]=(spr,sh.filter(ImageFilter.GaussianBlur(16)),h2)
    return _spr_cache[k]
_glow=None
def frame(t):
    global _glow
    # continuous camera drift (plate pan) + slow zoom out for exploded, back for hero
    zoom = 1.0 - 0.10*seg(t,3.5,10.3) + 0.10*seg(t,13,18) + 0.04*seg(t,18,24)
    panx = int(18*math.sin(t*0.22)); pany = int(26*math.sin(t*0.16+1))
    pw, ph = plate.size
    cx, cy = pw//2+panx, ph//2+pany
    cw, ch = int(W/ (0.92+0.08*zoom)), int(H/(0.92+0.08*zoom))
    img = plate.crop((cx-cw//2, cy-ch//2, cx+cw//2, cy+ch//2)).resize((W,H)).convert("RGBA")
    # glow behind shoe, pulsing like jellyfish
    if _glow is None:
        g = Image.new("RGBA",(W,H),(0,0,0,0)); gd = ImageDraw.Draw(g)
        gd.ellipse((W/2-310,640-355,W/2+310,640+355), fill=(30,190,210,52))
        _glow = g.filter(ImageFilter.GaussianBlur(70))
    img.alpha_composite(_glow)
    ov = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(ov)
    # light rays drifting
    for i in range(4):
        x = 90+i*170+40*math.sin(t*0.3+i)
        d.polygon([(x,0),(x+55,0),(x-70,H),(x-150,H)], fill=(120,220,235,7))
    # bubbles rising continuously
    for (bx,by,br,sp) in bubbles:
        y = (by - t*sp) % H; x = bx + 8*math.sin(t*0.9+by)
        d.ellipse((x-br,y-br,x+br,y+br), outline=(170,235,245,120), width=1)

    img.alpha_composite(ov)
    pos = {}
    for name,(wd,ya,ye,sa,sb,ja,jb,lab,sub) in LAY.items():
        p = seg(t,sa,sb) * (1-seg(t,ja,jb))          # 0 assembled, 1 exploded
        y = ya + (ye-ya)*p
        bob = 7*math.sin(t*1.35 + hash(name)%7)       # gentle float, always
        sway = 5*math.sin(t*0.8 + hash(name)%5)
        pos[name] = (W/2+sway, y+bob, p)

    # glow connector line while exploded
    ov = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(ov)
    pmax = max(v[2] for v in pos.values())
    if pmax > 0.05:
        alpha = int(110*pmax)
        for yy in range(320, 1010, 26):
            d.line((W/2,yy,W/2,yy+13), fill=(90,225,235,alpha), width=2)

    img.alpha_composite(ov)
    for name in ORDER:
        wd = LAY[name][0]
        w2 = int(wd*zoom/4)*4
        spr, sh, h2 = sprite(name,w2)
        cxp, cyp, p = pos[name]
        img.alpha_composite(sh, (int(cxp-w2/2), int(cyp-h2/2+26)))
        img.alpha_composite(spr, (int(cxp-w2/2), int(cyp-h2/2)))

    ov = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(ov)
    # labels appear as each element moves, fade on rejoin
    for name,(wd,ya,ye,sa,sb,ja,jb,lab,sub) in LAY.items():
        la = seg(t,sa+0.4,sb) * (1-seg(t,ja,jb-0.2))
        if la <= 0.02: continue
        cxp, cyp, p = pos[name]
        el = elems[name]; h2 = int(el.height*int(wd*zoom)/el.width)
        ly = cyp + h2/2 + 8
        slide = (1-la)*26
        f1, f2 = font(FB,28), font(FR,21)
        s = f"{lab}  ·  {sub}"
        tw = d.textlength(s, font=f1)
        d.rounded_rectangle((int(W/2-tw/2-16), int(ly+slide), int(W/2+tw/2+16), int(ly+slide+46)),
                            18, fill=(4,24,36,int(165*la)),
                            outline=(90,225,235,int(150*la)), width=1)
        text_c(d, W/2, ly+slide+8, s, f1, (235,250,252), int(255*la))

    # opening title, same scene
    ta = seg(t,0.3,1.2)*(1-seg(t,3.2,4.2))
    if ta > 0.02:
        text_c(d, W/2, 92, "FROM THE DEEP", font(FB,40), (240,252,253), int(255*ta))
        text_c(d, W/2, 146, "ADISTAR JELLYFISH", font(FR,26), (150,230,238), int(255*ta))
    # end card text fades in, same scene, assembled hero
    ea = seg(t,18.4,19.6)
    if ea > 0.02:
        text_c(d, W/2, 968, "adidas Originals", font(FR,27), (170,235,240), int(255*ea))
        text_c(d, W/2, 1010, "VIRGINIA ADISTAR", font(FB,44), (255,255,255), int(255*ea))
        text_c(d, W/2, 1062, "JELLYFISH", font(FB,44), (255,255,255), int(255*ea))
        text_c(d, W/2, 1128, "by Pharrell   ·   $300", font(FR,28), (200,240,245), int(255*ea))
    ca = seg(t,3.5,4.3)*(1-seg(t,17.6,18.4))
    if ca > 0.02:
        text_c(d, W/2, 1218, "One shoe. Four layers.", font(FR,24), (190,238,244), int(230*ca))
    img.alpha_composite(ov)
    return img.convert("RGB")

# ---------- music: slow cinematic pulse (different from v1/v2) ----------
SR = 44100
def audio(path):
    n = int(SR*DUR); t = np.arange(n)/SR; y = np.zeros(n)
    bpm = 90; beat = 60/bpm
    # sub heartbeat + soft kick
    for k in range(int(DUR/beat)+1):
        s = int(k*beat*SR); L = int(0.32*SR)
        if s+L > n: break
        tt = np.arange(L)/SR
        y[s:s+L] += 0.55*np.sin(2*np.pi*(52-18*tt)*tt)*np.exp(-tt*9)
        if k % 2 == 1:  # soft clap-ish noise
            y[s:s+int(0.09*SR)] += 0.10*np.random.default_rng(k).normal(0,1,int(0.09*SR))*np.exp(-np.arange(int(0.09*SR))/SR*45)
    # hats offbeat
    for k in range(int(DUR/(beat/2))+1):
        s = int((k*beat/2+beat/4)*SR); L = int(0.04*SR)
        if s+L > n: break
        y[s:s+L] += 0.05*np.diff(np.random.default_rng(100+k).normal(0,1,L+1))*np.exp(-np.arange(L)/SR*90)
    # minor bell arpeggio Dm - Bb - F - A
    chords = [[146.83,220,293.66,349.23],[116.54,174.61,233.08,293.66],
              [87.31,174.61,220,261.63],[110,164.81,220,277.18]]
    step = beat/2
    for k in range(int(DUR/step)):
        ch = chords[(k//8) % 4]; f = ch[k % 4]*2
        s = int(k*step*SR); L = int(0.7*SR)
        if s+L > n: break
        tt = np.arange(L)/SR; env = np.exp(-tt*4.5)
        tt0=k*step; swell = 0.45 if tt0<3.5 else (0.8 if tt0<10.3 else (1.0 if tt0<13 else (0.75 if tt0<18 else 0.55)))
        y[s:s+L] += 0.13*swell*(np.sin(2*np.pi*f*tt)+0.35*np.sin(2*np.pi*f*2*tt))*env
    # pad
    for i,ch in enumerate(chords*2):
        s = int(i*4*beat*SR); L = int(4*beat*SR)
        if s+L > n: break
        tt = np.arange(L)/SR; env = np.minimum(1,tt*2)*np.minimum(1,(L/SR-tt)*2)
        for f in ch: y[s:s+L] += 0.035*np.sin(2*np.pi*f*tt)*env
    # bubble pops + whoosh on split/rejoin
    rng2 = np.random.default_rng(3)
    for _ in range(26):
        s = int(rng2.uniform(0,DUR-0.3)*SR); L = int(0.12*SR); tt = np.arange(L)/SR
        y[s:s+L] += 0.07*np.sin(2*np.pi*(500+900*tt)*tt)*np.exp(-tt*28)
    for t0 in (3.5,5.2,6.9,8.6,13.0,14.2,15.4,16.6):  # soft pop per element move
        s = int(t0*SR); L = int(0.16*SR); tt = np.arange(L)/SR
        y[s:s+L] += 0.16*np.sin(2*np.pi*(320-500*tt)*tt)*np.exp(-tt*22)
    for t0 in (3.5,13.0,18.0):
        s = int(t0*SR); L = int(1.4*SR); tt = np.arange(L)/SR
        nz = np.convolve(rng2.normal(0,1,L), np.ones(240)/240, mode="same")
        y[s:s+L] += 0.5*nz*np.sin(np.pi*tt/1.4)**2
    y *= np.minimum(1, t*2) * np.minimum(1, np.maximum(0,(DUR-t))*1.2)
    y = np.tanh(y*1.15)*0.85
    with wave.open(path,"wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(struct.pack("<%dh"%n, *(np.clip(y,-1,1)*32767).astype(np.int16)))

audio("/tmp/jelly3/music.wav")
for tt in (1.5, 4.5, 7.5, 11.5, 15.0, 21.0):
    frame(tt).save(f"/tmp/jelly3/still_{tt}.png")
print("stills done")

proc = subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24",
    "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","/tmp/jelly3/music.wav",
    "-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium",
    "-c:a","aac","-b:a","160k","-shortest",OUT], stdin=subprocess.PIPE,
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for i in range(int(FPS*DUR)):
    proc.stdin.write(frame(i/FPS).tobytes())
proc.stdin.close(); proc.wait()
print("done", proc.returncode)
