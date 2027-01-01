#!/usr/bin/env python3
"""Picture-animation shoe ad: animate generated pictures (no 3D model).
Parallax dust/smoke/light layers over pictures, speed-ramp camera moves,
picture-slice layer explosion with callout labels, natural dark grade.
"""
import math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

W, H, FPS, DUR = 720, 1280, 30, 30.0
PROJ = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(PROJ, "picture-shoe-ad-v1.mp4")
HERO_P = os.path.join(PROJ, "media-generation-ultraboost-hero-0-a979435e-db7b-4a41-92a3-9ebe28e5d327.webp")
MACRO_P = os.path.join(PROJ, "media-generation-ultraboost-macro-0-c8436f2a-fa6e-4837-8c85-68adfa69b0c9.webp")
random.seed(7); np.random.seed(7)

F_BLACK = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf"
F_BOLD = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBold.ttf"
F_MED = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Medium.ttf"
def font(p, s): return ImageFont.truetype(p, s)

# ---------- easing / speed control ----------
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, t): return a + (b - a) * t
def ease_out_expo(t): return 1 - 2 ** (-10 * clamp01(t))
def ease_in_quart(t): return clamp01(t) ** 4
def ease_inout(t):
    t = clamp01(t); return 4*t**3 if t < .5 else 1 - ((-2*t+2)**3)/2
def ease_out_cubic(t): return 1 - (1-clamp01(t))**3
def seg(t, a, b): return clamp01((t-a)/(b-a))

# ---------- load pictures ----------
hero = Image.open(HERO_P).convert("RGB")
macro = Image.open(MACRO_P).convert("RGB")
# natural grade: slight contrast, no neon saturation push
def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.04)
    im = ImageEnhance.Color(im).enhance(0.92)
    return im
hero, macro = grade(hero), grade(macro)

def fit_width(im, w=W):
    return im.resize((w, int(im.height*w/im.width)), Image.LANCZOS)
hero_fit = fit_width(hero)          # 720x1080
macro_fit = fit_width(macro)

def dark_bg(im):
    bg = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(28))
    return ImageEnhance.Brightness(bg).enhance(0.42)
hero_bg, macro_bg = dark_bg(hero), dark_bg(macro)

# feather mask for fitted picture (top/bottom)
def feather_mask(w, h, f=90):
    m = np.ones((h, w), np.float32)
    ramp = np.linspace(0, 1, f, dtype=np.float32)
    m[:f] *= ramp[:, None]; m[-f:] *= ramp[::-1][:, None]
    return Image.fromarray((m*255).astype(np.uint8))
hero_mask = feather_mask(*hero_fit.size)
macro_mask = feather_mask(*macro_fit.size)

# vignette + grain tiles
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt(((xx-W/2)/(W*0.72))**2 + ((yy-H/2)/(H*0.62))**2)
vig = Image.fromarray((np.clip(1-d, 0, 1)**1.6*255).astype(np.uint8))
black = Image.new("RGB", (W, H), (4, 5, 7))
grain_tiles = [Image.fromarray(np.random.randint(0, 255, (H//2, W//2), np.uint8)).resize((W, H))
               for _ in range(6)]

# parallax dust sprites (3 depth layers)
def sprite(r, a):
    s = Image.new("RGBA", (r*4, r*4), (0, 0, 0, 0))
    dr = ImageDraw.Draw(s)
    dr.ellipse([r, r, r*3, r*3], fill=(235, 238, 240, a))
    return s.filter(ImageFilter.GaussianBlur(r*0.55))
sprites = [sprite(3, 120), sprite(7, 80), sprite(16, 42)]
particles = []
for i in range(110):
    layer = i % 3
    particles.append([random.uniform(0, W), random.uniform(0, H), layer,
                      random.uniform(0.6, 1.4)])

# smoke overlay: blurred bright crop of hero, screen-blended, drifts (parallax)
smoke_src = hero.crop((150, 500, 1130, 1500)).resize((W, 760), Image.LANCZOS)
smoke_src = smoke_src.filter(ImageFilter.GaussianBlur(18))
smoke_arr = np.asarray(smoke_src).astype(np.float32)
smoke_arr = np.clip((smoke_arr - 28) * 0.55, 0, 255)
smoke_img = Image.fromarray(smoke_arr.astype(np.uint8))

def add_parallax(frame, t, strength=1.0):
    # smoke layer drifts slowly (background depth)
    sx = int(-30 + 26*math.sin(t*0.22)); sy = int(300 + 34*math.sin(t*0.16+1.3))
    base = np.asarray(frame).astype(np.float32)
    sm = np.asarray(smoke_img).astype(np.float32) * 0.34 * strength
    x0, y0 = max(sx, 0), max(sy, 0)
    x1, y1 = min(sx+W, W), min(sy+760, H)
    if x1 > x0 and y1 > y0:
        patch = sm[y0-sy:y1-sy, x0-sx:x1-sx]
        base[y0:y1, x0:x1] = 255 - (255-base[y0:y1, x0:x1])*(255-patch)/255
    frame = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    # dust: nearer layer moves faster (foreground depth)
    for px, py, layer, sp in particles:
        speed = [9, 22, 46][layer] * sp
        x = (px - t*speed*0.55) % (W+60) - 30
        y = (py - t*speed) % (H+60) - 30
        frame.alpha_composite(sprites[layer], (int(x), int(y)))
    return frame.convert("RGB")

def light_sweep(frame, p, alpha=70):
    if p <= 0 or p >= 1: return frame
    ov = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(ov)
    cx = lerp(-260, W+260, p)
    dr.polygon([(cx-150, H), (cx+40, 0), (cx+190, 0), (cx, H)], fill=alpha)
    ov = ov.filter(ImageFilter.GaussianBlur(46))
    return Image.composite(Image.new("RGB", (W, H), (238, 240, 242)), frame, ov)

def finish(frame, t, sweep_p=None):
    frame = add_parallax(frame, t)
    if sweep_p is not None:
        frame = light_sweep(frame, sweep_p)
    frame = Image.blend(frame, Image.composite(frame, black, vig), 0.45)
    g = grain_tiles[int(t*FPS) % 6]
    frame = Image.blend(frame, Image.merge("RGB", (g, g, g)), 0.028)
    return frame

# ---------- camera moves over a picture ----------
def picture_frame(bg, fit, mask, zoom, dx, dy, rot, bright=1.14):
    frame = bg.copy()
    w = int(W*zoom); h = int(fit.height*zoom)
    im = fit.resize((w, h), Image.LANCZOS)
    m = mask.resize((w, h), Image.LANCZOS)
    if bright != 1.0:
        im = ImageEnhance.Brightness(im).enhance(bright)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        m = m.rotate(rot, resample=Image.BICUBIC, expand=True)
    x = int((W-im.width)/2 + dx); y = int((H-im.height)/2 + dy)
    frame.paste(im, (x, y), m)
    return frame

def crop_frame(im, cx, cy, zoom, dx=0, dy=0):
    """Zoom into a region of the source picture (macro move)."""
    cw, ch = int(W/zoom*1.35), int(H/zoom*1.35)
    x0 = int(np.clip(cx*im.width - cw/2, 0, im.width-cw))
    y0 = int(np.clip(cy*im.height - ch/2, 0, im.height-ch))
    crop = im.crop((x0, y0, x0+cw, y0+ch)).resize((W, H), Image.LANCZOS)
    if dx or dy:
        base = dark_bg(im); base.paste(crop, (int(dx), int(dy))); return base
    return crop

# ---------- typography ----------
def text_w(draw, s, f, tracking=0):
    return sum(draw.textlength(c, font=f) + tracking for c in s) - tracking

def draw_tracked(draw, xy, s, f, fill, tracking=0, anchor_center=True):
    w = text_w(draw, s, f, tracking)
    x = xy[0] - w/2 if anchor_center else xy[0]
    for c in s:
        draw.text((x, xy[1]), c, font=f, fill=fill)
        x += draw.textlength(c, font=f) + tracking
    return w

def headline(frame, lines, y, p, size=64, sub=None):
    """Masked upward reveal, snappy in / long settle."""
    if p <= 0: return frame
    e = ease_out_expo(p)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    f = font(F_BLACK, size)
    yy = y + (1-e)*46
    for i, ln in enumerate(lines):
        draw_tracked(dr, (W/2, yy + i*(size+8)), ln, f, (245, 246, 247, 255), tracking=2)
    if sub:
        draw_tracked(dr, (W/2, yy + len(lines)*(size+8) + 12), sub,
                     font(F_MED, 27), (196, 200, 204, 255), tracking=5)
    # reveal mask: clip below a rising edge
    total_h = len(lines)*(size+8) + (52 if sub else 0)
    edge = y + total_h * e
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rectangle([0, y-14, W, edge], fill=255)
    ov.putalpha(Image.composite(ov.getchannel("A"), Image.new("L", (W, H), 0), mask))
    frame = frame.convert("RGBA"); frame.alpha_composite(ov)
    return frame.convert("RGB")

def callout(frame, anchor, label, sub, p, side=1):
    if p <= 0: return frame
    e = ease_out_expo(p)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    ax, ay = anchor
    ex = ax + side*118*e; ey = ay - 34*e
    dr.line([ax, ay, ex, ey], fill=(240, 242, 244, 230), width=2)
    r = 5 + 2.5*math.sin(p*math.pi)
    dr.ellipse([ax-r, ay-r, ax+r, ay+r], fill=(245, 246, 247, 255))
    f1, f2 = font(F_BOLD, 31), font(F_MED, 22)
    tx = ex + (12 if side > 0 else -12)
    w1 = text_w(dr, label, f1, 1)
    x = tx if side > 0 else tx - w1
    x = max(26, min(x, W-26-w1))
    # dark backing for readability
    dr.rounded_rectangle([x-12, ey-38, x+w1+12, ey+34], 10, fill=(8, 9, 11, 168))
    draw_tracked(dr, (x, ey-32), label, f1, (246, 247, 248, 255), 1, anchor_center=False)
    draw_tracked(dr, (x, ey+4), sub, f2, (188, 193, 198, 255), 2, anchor_center=False)
    frame = frame.convert("RGBA"); frame.alpha_composite(ov)
    return frame.convert("RGB")

# ---------- scenes (one continuous flow, speed ramps everywhere) ----------
def scene_hook(t):  # 0-3.2 fast punch-in, then slow drift
    p = seg(t, 0, 3.2)
    zoom = lerp(1.42, 1.16, ease_out_expo(seg(t, 0, 1.1))) + 0.05*ease_inout(p)
    bright = lerp(0.4, 1.14, ease_out_cubic(seg(t, 0.1, 1.2)))
    fr = picture_frame(hero_bg, hero_fit, hero_mask, zoom, 0, 26*(1-p), lerp(-2.2, 0, ease_out_expo(p)), bright)
    fr = headline(fr, ["EPIC", "ENERGY"], 120, seg(t, 0.9, 1.7), 78)
    return finish(fr, t, sweep_p=seg(t, 0.5, 1.9))

def scene_hero(t):  # 3.2-7.2 slow orbit-feel pan/rotate, speed ramp out
    p = seg(t, 3.2, 7.2)
    zoom = lerp(1.21, 1.32, ease_inout(p))
    dx = lerp(-26, 30, ease_inout(p)); dy = lerp(10, -16, ease_inout(p))
    rot = lerp(1.6, -1.8, ease_inout(p))
    fr = picture_frame(hero_bg, hero_fit, hero_mask, zoom, dx, dy, rot)
    fr = headline(fr, ["ULTRABOOST", "LIGHT"], 108, seg(t, 3.5, 4.3), 62,
                  sub="RUN WITH ENERGY")
    return finish(fr, t)

def scene_knit(t):  # 7.2-11 macro knit: slow push, fast whip out at end
    p = seg(t, 7.2, 11.0)
    zoom = lerp(1.15, 1.62, ease_inout(seg(t, 7.2, 10.4)))
    cx = lerp(0.62, 0.52, ease_inout(p)); cy = lerp(0.60, 0.50, ease_inout(p))
    whip = ease_in_quart(seg(t, 10.55, 11.0)) * -190
    fr = crop_frame(hero, cx, cy, zoom, dx=whip)
    fr = callout(fr, (470, 560), "PRIMEKNIT+", "sock-like fit", seg(t, 7.9, 8.6), side=-1)
    fr = headline(fr, ["FEATHERLIGHT", "FIT"], 1010, seg(t, 8.2, 9.0), 54)
    return finish(fr, t)

def scene_boost(t):  # 11-15 macro Boost pellets diagonal pan, slow-mo feel
    p = seg(t, 11.0, 15.0)
    zoom = lerp(1.5, 1.12, ease_inout(p))
    cx = lerp(0.30, 0.58, ease_inout(p)); cy = lerp(0.42, 0.62, ease_inout(p))
    fr = crop_frame(macro, cx, cy, zoom)
    fr = callout(fr, (300, 700), "LIGHT BOOST", "energy return", seg(t, 11.8, 12.5), side=1)
    fr = headline(fr, ["EVERY STEP", "BOUNCES BACK"], 120, seg(t, 12.1, 12.9), 46)
    return finish(fr, t, sweep_p=seg(t, 13.6, 14.8))

# layer slices of the hero picture
SLICES = [(250, 600), (600, 775), (775, 1040)]  # frame-coord bands
def scene_layers(t):  # 15-21.4 slow staggered open, labels one by one
    p = seg(t, 15.0, 21.4)
    fr = hero_bg.copy()
    zoom = lerp(1.14, 1.06, ease_inout(seg(t, 15, 17.5)))
    base = picture_frame(hero_bg, hero_fit, hero_mask, zoom, 0, 0, 0)
    # offsets: upper lifts, midsole stays, outsole drops; staggered starts
    offs = []
    for i, (a, b) in enumerate([(15.6, 18.6), (16.0, 19.0), (16.4, 19.4)]):
        e = ease_inout(seg(t, a, b))
        offs.append([-54, -3, 52][i] * e)
    comp = hero_bg.copy()
    for (y0, y1), off in zip(SLICES, offs):
        sy0, sy1 = y0, y1
        strip = base.crop((0, max(sy0, 0), W, min(sy1, H)))
        # feather strip edges
        m = Image.new("L", strip.size, 255)
        md = np.asarray(m).astype(np.float32)
        f = 7
        md[:f] *= np.linspace(0.25, 1, f)[:, None]
        md[-f:] *= np.linspace(1, 0.25, f)[:, None]
        comp.paste(strip, (0, int(sy0+off)), Image.fromarray(md.astype(np.uint8)))
    fr = comp
    fr = headline(fr, ["EVERY LAYER", "HAS A PURPOSE"], 92, seg(t, 15.3, 16.1), 46)
    fr = callout(fr, (330, 500+offs[0]), "PRIMEKNIT+ UPPER", "breathable fit",
                 seg(t, 17.2, 17.9), side=1)
    fr = callout(fr, (300, 690+offs[1]), "LIGHT BOOST", "30% lighter foam",
                 seg(t, 18.0, 18.7), side=1)
    fr = callout(fr, (330, 875+offs[2]), "CONTINENTAL", "wet + dry grip",
                 seg(t, 18.8, 19.5), side=1)
    return finish(fr, t)

def scene_snap(t):  # 21.4-24.2 FAST close + rotate punch, then settle drift
    p = seg(t, 21.4, 24.2)
    snap = ease_in_quart(seg(t, 21.4, 22.15))          # fast
    settle = ease_out_expo(seg(t, 22.15, 24.2))        # long settle
    zoom = lerp(1.06, 1.38, snap) - 0.10*settle + 0.03*ease_inout(p)
    rot = lerp(0, -7, snap) + 7*settle
    dy = lerp(0, -34, snap) + 20*settle
    fr = picture_frame(hero_bg, hero_fit, hero_mask, zoom, 0, dy, rot)
    fr = headline(fr, ["SNAP BACK.", "TAKE OFF."], 108, seg(t, 22.3, 23.0), 56)
    return finish(fr, t, sweep_p=seg(t, 21.7, 22.7))

def scene_macro2(t):  # 24.2-27 fast pan in, slow-mo hold on pellets
    p = seg(t, 24.2, 27.0)
    zoom = lerp(1.05, 1.55, ease_out_expo(seg(t, 24.2, 25.0))) + 0.08*ease_inout(p)
    cx = lerp(0.66, 0.44, ease_inout(p)); cy = lerp(0.70, 0.52, ease_inout(p))
    fr = crop_frame(macro, cx, cy, zoom)
    fr = headline(fr, ["SOFT LANDING.", "FAST TAKEOFF."], 1016, seg(t, 24.9, 25.7), 48)
    return finish(fr, t)

def scene_outro(t):  # 27-30 hero slow push, CTA
    p = seg(t, 27.0, 30.0)
    zoom = lerp(1.26, 1.15, ease_inout(p))
    fr = picture_frame(hero_bg, hero_fit, hero_mask, zoom, 0, lerp(-8, -52, ease_inout(p)), 0)
    fr = headline(fr, ["ULTRABOOST", "LIGHT"], 880, seg(t, 27.3, 28.1), 66,
                  sub="RUN WITH ENERGY")
    # CTA button pops in fast, settles
    bp = seg(t, 28.2, 28.75)
    if bp > 0:
        e = ease_out_expo(bp); s = 0.7 + 0.3*e
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        bw, bh = 252*s, 66*s; cx, cy = W/2, 1146
        dr.rounded_rectangle([cx-bw/2+4, cy-bh/2+7, cx+bw/2+4, cy+bh/2+7], 33*s,
                             fill=(0, 0, 0, 140))
        dr.rounded_rectangle([cx-bw/2, cy-bh/2, cx+bw/2, cy+bh/2], 33*s,
                             fill=(245, 246, 247, 255))
        draw_tracked(dr, (cx, cy-17*s), "SHOP NOW", font(F_BOLD, int(30*s)),
                     (10, 11, 13, 255), tracking=3)
        fr = fr.convert("RGBA"); fr.alpha_composite(ov); fr = fr.convert("RGB")
    return finish(fr, t, sweep_p=seg(t, 27.6, 28.9))

SCENES = [(0, 3.2, scene_hook), (3.2, 7.2, scene_hero), (7.2, 11.0, scene_knit),
          (11.0, 15.0, scene_boost), (15.0, 21.4, scene_layers),
          (21.4, 24.2, scene_snap), (24.2, 27.0, scene_macro2),
          (27.0, 30.01, scene_outro)]

def frame_at(t):
    for i, (a, b, fn) in enumerate(SCENES):
        if a <= t < b:
            fr = fn(t)
            # morph-blend into next scene over last 0.45s (zoom crossfade)
            if i+1 < len(SCENES) and t > b-0.45:
                nxt = SCENES[i+1][2](t)
                k = ease_inout(seg(t, b-0.45, b))
                fr = Image.blend(fr, nxt, k)
            return fr
    return SCENES[-1][2](t)

# ---------- audio: original synth music + synced SFX ----------
def make_audio(path):
    sr = 44100; n = int(sr*DUR); t = np.arange(n)/sr
    L = np.zeros(n); R = np.zeros(n)
    def add(sig, start, gain=1.0, pan=0.0):
        i = int(start*sr); j = min(n, i+len(sig))
        if i >= n or j <= i: return
        s = sig[:j-i]*gain
        L[i:j] += s*math.sqrt((1-pan)/2*2)*0.7071
        R[i:j] += s*math.sqrt((1+pan)/2*2)*0.7071
    def tone(f, dur, kind="sine", decay=3.0):
        tt = np.arange(int(sr*dur))/sr
        if kind == "sine": s = np.sin(2*np.pi*f*tt)
        elif kind == "tri": s = 2*np.abs(2*(f*tt % 1)-1)-1
        else: s = np.sign(np.sin(2*np.pi*f*tt))*0.6
        return s*np.exp(-decay*tt)
    def noise(dur):
        return np.random.randn(int(sr*dur))
    def lowpass(s, a=0.12):
        out = np.zeros_like(s); acc = 0.0
        for i, v in enumerate(s):
            acc += a*(v-acc); out[i] = acc
        return out
    # D minor cinematic pulse, 100 BPM; chords Dm - Bb - F - C (2.4s each)
    chords = [(73.42, [293.66, 349.23, 440.0]), (58.27, [233.08, 293.66, 349.23]),
              (87.31, [174.61, 220.0, 261.63]), (65.41, [261.63, 329.63, 392.0])]
    beat = 0.6
    for bar in range(13):
        root, notes = chords[bar % 4]; start = bar*2.4
        if start >= DUR: break
        for f in notes:  # soft pad
            add(tone(f, 2.5, "tri", 0.55), start, 0.055)
            add(tone(f*2, 2.5, "sine", 0.8), start, 0.018)
        for b in range(4):
            bt = start + b*beat
            if bt >= DUR: break
            intensity = 0.55 + 0.45*min(1, bt/6)   # builds after slow start
            if bt > 26.5: intensity = 0.8
            # kick
            tt = np.arange(int(sr*0.24))/sr
            kick = np.sin(2*np.pi*(110*np.exp(-18*tt)+42)*tt)*np.exp(-11*tt)
            add(kick, bt, 0.5*intensity)
            # bass eighth pulse
            add(tone(root*2, 0.28, "tri", 6), bt, 0.16*intensity)
            add(tone(root*2, 0.2, "tri", 7), bt+beat/2, 0.10*intensity)
            # hat offbeat
            h = noise(0.05); h = h - lowpass(h, 0.35)
            add(h*np.exp(-60*np.arange(len(h))/sr), bt+beat/2, 0.07*intensity,
                pan=0.25 if b % 2 else -0.25)
            # piano-ish pluck melody (sparse, changes with chords)
            if b in (0, 2):
                f = notes[(bar+b//2) % 3]*2
                pluck = tone(f, 0.7, "sine", 4.5)
                harm = 0.4*tone(f*2, 0.4, "sine", 7)
                pluck[:len(harm)] += harm
                add(pluck, bt+0.02, 0.085*intensity, pan=-0.15)
    # SFX synced to animation
    def whoosh(start, dur=0.55, gain=0.16, up=True):
        s = noise(dur); tt = np.arange(len(s))/sr
        env = np.sin(np.pi*tt/dur)**2
        # crude sweep via time-varying smoothing
        out = np.zeros_like(s); acc = 0.0
        for i, v in enumerate(s):
            a = 0.02 + 0.30*(i/len(s) if up else 1-i/len(s))
            acc += a*(v-acc); out[i] = acc
        add(out*env, start, gain)
    def pop(start, gain=0.12):
        add(tone(620, 0.09, "sine", 26), start, gain)
    def thump(start, gain=0.55):
        tt = np.arange(int(sr*0.5))/sr
        add(np.sin(2*np.pi*(72*np.exp(-9*tt)+34)*tt)*np.exp(-8*tt), start, gain)
    whoosh(0.45, 0.8, 0.13); thump(1.05, 0.34)          # hook reveal
    whoosh(3.0, 0.5, 0.11); whoosh(6.9, 0.55, 0.12)     # hero -> knit
    pop(7.95); pop(8.25)
    whoosh(10.6, 0.5, 0.14)                              # whip to boost
    pop(11.85); pop(12.15)
    whoosh(14.7, 0.6, 0.11)
    # hiss while layers separate
    hs = noise(3.2); hs = hs - lowpass(hs, 0.2)
    env = np.sin(np.pi*np.arange(len(hs))/len(hs))**1.5
    add(hs*env, 15.6, 0.045)
    pop(17.25); pop(18.05); pop(18.85)                   # layer labels
    whoosh(21.35, 0.7, 0.18)                             # snap close
    thump(22.15, 0.6)                                    # snap-back impact
    whoosh(23.95, 0.5, 0.12); pop(24.95)
    whoosh(26.8, 0.6, 0.11); thump(27.35, 0.36); pop(28.25, 0.14)
    # fade out last 1.2s, normalize
    fade = np.ones(n); k = int(sr*1.2)
    fade[-k:] = np.linspace(1, 0, k)**1.5
    L *= fade; R *= fade
    peak = max(np.abs(L).max(), np.abs(R).max(), 1e-6)
    g = 0.82/peak
    data = np.stack([L*g, R*g], 1)
    pcm = (np.clip(data, -1, 1)*32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    print(f"audio peak {peak:.3f} gain {g:.3f} mean_dB "
          f"{20*np.log10(np.abs(data).mean()+1e-9):.1f}")

def main():
    wav = os.path.join(PROJ, "audio.wav")
    make_audio(wav)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-shortest", "-movflags", "+faststart", OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    qa_times = [1.6, 5.2, 9.2, 13.2, 19.6, 22.8, 25.9, 28.9]
    qa = {}
    total = int(FPS*DUR)
    for i in range(total):
        t = i/FPS
        fr = frame_at(t)
        for qt in qa_times:
            if abs(t-qt) < 0.5/FPS:
                qa[qt] = fr.copy()
        proc.stdin.write(np.asarray(fr, np.uint8).tobytes())
        if i % 150 == 0: print(f"frame {i}/{total}", flush=True)
    proc.stdin.close(); proc.wait()
    # contact sheet
    thumbs = [qa[q].resize((270, 480)) for q in qa_times if q in qa]
    sheet = Image.new("RGB", (270*4, 480*2), (0, 0, 0))
    for i, th in enumerate(thumbs):
        sheet.paste(th, ((i % 4)*270, (i//4)*480))
    sheet.save(os.path.join(PROJ, "contact.png"))
    print("done", OUT)

if __name__ == "__main__":
    main()
