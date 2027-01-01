#!/usr/bin/env python3
"""Ultraboost picture ad v5 fixed (from v4 improved).
Fixes: no chapter captions anywhere; all three layer labels incl.
outsole, held readable inside frame margins; auto-fit headlines/subs
so no text clips; new stereo music (audio_v5.wav, see
make_audio_v5.py) different from dark ad and v3; dismantle starts
from a properly assembled shoe (knit upper cut along the sole
junction + white Boost core + outsole stacked), separates
staggered, then reassembles into the assembled shoe before hero.
Usage: render_v5_fixed.py [--stills]
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

W, H, FPS, DUR = 720, 1280, 30, 30.0
PROJ = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(PROJ, "assets")
OUT = os.path.join(PROJ, "ultraboost-picture-ad-v7-heromatch.mp4")
HERO_P = os.path.join(SRC, "media-generation-ultraboost-hero-0-925fd2d2-1210-4dc9-ad61-52400de57950.webp")
KNIT_P = os.path.join(SRC, "media-generation-ultraboost-knit-macro-0-23fc8ba9-c7fa-4a75-afdc-3bf1c653f6a1.webp")
SOLE_P = os.path.join(SRC, "media-generation-ultraboost-sole-macro-0-fdc57cfa-4709-422e-ad4c-1b6303e34ff3.webp")
LAYERS_P = os.path.join(SRC, "media-generation-ultraboost-layers-0-7e415ee4-0fe5-4dc2-b0a0-ed7ffbe9849c.webp")
F_BLACK = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf"
F_BOLD = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBold.ttf"
F_MED = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Medium.ttf"
INK = (22, 20, 18); PAPER = (245, 242, 238)
MARGIN = 40  # every text element stays inside this margin

def font(p, s): return ImageFont.truetype(p, s)
def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, t): return a + (b - a) * t
def seg(t, a, b): return clamp01((t - a) / (b - a))
def eo(t): return 1 - 2 ** (-10 * clamp01(t))
def eio(t):
    t = clamp01(t); return 4 * t ** 3 if t < .5 else 1 - ((-2 * t + 2) ** 3) / 2
def eoc(t): return 1 - (1 - clamp01(t)) ** 3

def load(p):
    im = Image.open(p).convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.03)
    im = ImageEnhance.Color(im).enhance(0.94)
    return im
hero, knit, sole = load(HERO_P), load(KNIT_P), load(SOLE_P)

def cover(im, zoom=1.0, cx=0.5, cy=0.5, bright=1.0):
    iw, ih = im.size; ar = W / H
    cw = min(iw, ih * ar) / zoom; ch = cw / ar
    x = clamp01(cx) * (iw - cw); y = clamp01(cy) * (ih - ch)
    fr = im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((W, H), Image.LANCZOS)
    if bright != 1.0: fr = ImageEnhance.Brightness(fr).enhance(bright)
    return fr

def tracked_width(dr, text, f, tracking):
    return sum(dr.textlength(c, font=f) for c in text) + tracking * (len(text) - 1)

def tracked(dr, center, text, f, fill, tracking=2):
    total = tracked_width(dr, text, f, tracking)
    x = center[0] - total / 2
    for c in text:
        dr.text((x, center[1]), c, font=f, fill=fill)
        x += dr.textlength(c, font=f) + tracking
    return total

def fit_font(path, size, texts, tracking, max_w=W - 2 * MARGIN):
    """Shrink font until every line fits inside the margins (no clipping)."""
    dr = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while size > 18:
        f = font(path, size)
        if all(tracked_width(dr, t, f, tracking) <= max_w for t in texts):
            return f, size
        size -= 2
    return font(path, size), size

def headline(fr, lines, y, p, size=64, sub=None, color=INK):
    if p <= 0: return fr
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    e = eo(p); dy = int((1 - e) * 46); a = int(255 * e)
    f, size = fit_font(F_BLACK, size, lines, 1)
    for i, ln in enumerate(lines):
        tracked(dr, (W / 2, y + dy + i * (size + 8)), ln, f, color + (a,), tracking=1)
    if sub:
        sf, _ = fit_font(F_MED, 24, [sub], 4)
        tracked(dr, (W / 2, y + dy + len(lines) * (size + 8) + 6), sub,
                sf, color + (int(a * 0.85),), tracking=4)
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def sweep(fr, p, alpha=64):
    if p <= 0 or p >= 1: return fr
    ov = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(ov)
    cx = lerp(-260, W + 260, p)
    dr.polygon([(cx - 150, H), (cx + 40, 0), (cx + 190, 0), (cx, H)], fill=alpha)
    ov = ov.filter(ImageFilter.GaussianBlur(46))
    return Image.composite(Image.new("RGB", (W, H), (255, 252, 246)), fr, ov)

def grain(fr, t):
    a = np.asarray(fr).astype(np.float32)
    rng = np.random.default_rng(int(t * FPS) % 97)
    a += rng.normal(0, 3.2, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---- dismantle components from layers picture ----
def cutout(box, sole_curve=None):
    """Beige-background cutout. sole_curve: list of (x, y) points in crop
    coords; pixels below the curve are removed (knit upper only, so the
    three parts can stack into one assembled shoe)."""
    im = Image.open(LAYERS_P).convert("RGB").crop(box)
    a = np.asarray(im).astype(np.float32)
    warm = a[:, :, 0] - a[:, :, 2]; bright = a.mean(axis=2)
    alpha = np.ones(bright.shape, np.float32)
    alpha[(warm > 34) & (bright > 95) & (bright < 238)] = 0
    if sole_curve:
        xs = np.array([p[0] for p in sole_curve], float)
        ys = np.array([p[1] for p in sole_curve], float)
        curve = np.interp(np.arange(im.width), xs, ys)
        yy = np.arange(im.height)[:, None]
        alpha[yy > curve[None, :]] = 0
    ai = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))
    # harden ragged semi-transparent edges (white core bottom) so the
    # part behind does not show through as a smudge when assembled
    ai = ai.point(lambda v: 255 if v > 90 else int(v * 2.2)).filter(ImageFilter.GaussianBlur(0.8))
    out = im.convert("RGBA"); out.putalpha(ai)
    bb = ai.getbbox(); return out.crop(bb) if bb else out

# Upper: crop down to y=720, cut along knit/sole junction (crop coords:
# original junction y~650 heel -> 695 mid -> 660 toe tip, minus box top 270)
upper = cutout((30, 270, 1120, 720),
               sole_curve=[(0, 368), (200, 385), (500, 410), (800, 425), (1000, 418), (1090, 375)])
midsole_src = cutout((30, 1010, 1120, 1285))
# HERO MATCH: beige hero = black upper, WHITE stripes, thin white Boost
# core, thin black outsole, toe LEFT / heel RIGHT. Make parts match:
from PIL import ImageDraw as _ID
_dr = _ID.Draw(upper)
# paint the three stripe bars white (coords in upper cutout space)
for _poly in [[(368,252),(518,158),(548,182),(402,276)],
              [(478,292),(628,198),(658,222),(512,316)],
              [(588,327),(743,237),(773,261),(622,351)]]:
    _dr.polygon(_poly, fill=(243,243,241,255))
upper = upper.transpose(Image.FLIP_LEFT_RIGHT)      # toe left, like hero
midsole = midsole_src                                # original core already toe-left
midsole = midsole.resize((midsole.width, int(midsole.height*0.62)), Image.LANCZOS)  # thin core like hero
outsole = cutout((30, 1470, 1120, 1720)).transpose(Image.FLIP_LEFT_RIGHT)  # toe left
outsole = outsole.resize((outsole.width, int(outsole.height*0.72)), Image.LANCZOS)
print("parts", upper.size, midsole.size, outsole.size)

_grad = np.zeros((H, W, 3), np.float32)
for i in range(H):
    f = i / H
    _grad[i, :, 0] = lerp(238, 206, f); _grad[i, :, 1] = lerp(222, 182, f); _grad[i, :, 2] = lerp(200, 152, f)
beige_bg = Image.fromarray(_grad.astype(np.uint8))
_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _dr = ImageDraw.Draw(_ov)
_dr.ellipse([-180, 900, W + 180, 1420], fill=(255, 246, 232, 70))
beige_bg = Image.alpha_composite(beige_bg.convert("RGBA"),
                                 _ov.filter(ImageFilter.GaussianBlur(60))).convert("RGB")

def paste_part(fr, im, w, cx, cy, rot, alpha=1.0, shadow_only=False, no_shadow=False, flip_e=0.0):
    if alpha <= 0.01: return fr
    comp = im.resize((int(w), int(im.height * w / im.width)), Image.LANCZOS)
    if flip_e:
        cx_scale = math.cos(math.pi * flip_e)  # 180deg Y-rotation during open, back on close
        if cx_scale < 0:
            comp = comp.transpose(Image.FLIP_LEFT_RIGHT)
        comp = comp.resize((max(8, int(comp.width * abs(cx_scale))), comp.height), Image.LANCZOS)
    if alpha < 1.0:
        a = comp.getchannel("A").point(lambda v: int(v * alpha))
        comp.putalpha(a)
    sh = Image.new("RGBA", comp.size, (0, 0, 0, 0))
    sh.putalpha(comp.getchannel("A").filter(ImageFilter.GaussianBlur(8)))
    sh = Image.composite(Image.new("RGBA", comp.size, (60, 45, 30, 65)),
                         Image.new("RGBA", comp.size, (0, 0, 0, 0)), sh.getchannel("A"))
    if rot:
        comp = comp.rotate(rot, resample=Image.BICUBIC, expand=True)
        sh = sh.rotate(rot, resample=Image.BICUBIC, expand=True)
    fr = fr.convert("RGBA")
    if not no_shadow:
        fr.alpha_composite(sh, (int(cx - comp.width / 2), int(cy - comp.height / 2) + 13))
    if not shadow_only:
        fr.alpha_composite(comp, (int(cx - comp.width / 2), int(cy - comp.height / 2)))
    return fr.convert("RGB")

def label_pill(fr, x, y, num, title, sub, p):
    """Spec-sheet label under its part, fully inside frame margins."""
    if p <= 0: return fr
    e = eo(p); dy = int((1 - e) * 18)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    f1, _ = fit_font(F_BOLD, 30, [title], 0, max_w=W - 2 * MARGIN - 90)
    f2 = font(F_MED, 21)
    tw = max(dr.textlength(title, font=f1), dr.textlength(sub, font=f2)) + 78
    tw = min(tw, W - 2 * MARGIN)
    y = y + dy
    dr.rounded_rectangle([x, y, x + tw, y + 70], 16, fill=(250, 247, 242, int(232 * e)))
    dr.ellipse([x + 14, y + 16, x + 52, y + 54], fill=INK + (int(255 * e),))
    nf = font(F_BOLD, 24)
    nw = dr.textlength(num, font=nf)
    dr.text((x + 33 - nw / 2, y + 22), num, font=nf, fill=(250, 247, 242, int(255 * e)))
    dr.text((x + 66, y + 8), title, font=f1, fill=INK + (int(255 * e),))
    dr.text((x + 66, y + 42), sub, font=f2, fill=(90, 80, 70, int(255 * e)))
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

# ---- scenes (no bottom captions in any scene) ----
def s_intro(t):
    if t < 1.2:
        p = seg(t, 0, 1.2)
        fr = cover(sole, lerp(1.9, 1.6, eio(p)), 0.5, 0.62, lerp(0.42, 0.72, p))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        for k in range(2):
            rp = ((t * 0.9) + k * 0.5) % 1.0; r = 60 + rp * 300
            dr.ellipse([W / 2 - r, 600 - r * 0.6, W / 2 + r, 600 + r * 0.6],
                       outline=(255, 255, 255, int(115 * (1 - rp))), width=3)
        fr = fr.convert("RGBA"); fr.alpha_composite(ov); fr = fr.convert("RGB")
        fr = headline(fr, ["HEAVY", "STEPS?"], 140, seg(t, 0.12, 0.7), 82,
                      sub="EVERY RUN DRAINS YOU", color=PAPER)
        return grain(fr, t)
    p = seg(t, 1.2, 3.4)
    zoom = lerp(1.55, 1.08, eo(seg(t, 1.2, 2.1))) + 0.03 * eio(p)
    cy = lerp(0.62, 0.5, eo(seg(t, 1.2, 2.2)))
    fr = cover(hero, zoom, 0.5, cy, lerp(0.6, 1.05, eoc(seg(t, 1.2, 2.1))))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    for i in range(3):
        bp = eo(seg(t, 1.6 + i * 0.14, 2.2 + i * 0.14)); x0 = -220 + bp * (W + 440)
        dr.polygon([(x0, 1010 + i * 46), (x0 + 150, 1010 + i * 46),
                    (x0 + 90, 1044 + i * 46), (x0 - 60, 1044 + i * 46)], fill=(22, 20, 18, 235))
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); fr = fr.convert("RGB")
    fr = headline(fr, ["EPIC ENERGY"], 104, seg(t, 2.0, 2.7), 66, sub="ULTRABOOST LIGHT")
    return grain(sweep(fr, seg(t, 1.35, 2.7)), t)

def s_hero(t):
    p = seg(t, 3.4, 7.2)
    fr = cover(hero, lerp(1.08, 1.22, eio(p)), lerp(0.5, 0.46, p), 0.5 + 0.012 * math.sin(t * 0.9))
    fr = headline(fr, ["EPIC ENERGY"], 104, 1, 66, sub="ULTRABOOST LIGHT")
    return grain(sweep(fr, seg(t, 5.6, 6.8), 44), t)

def s_knit(t):
    p = seg(t, 7.2, 11.0)
    fr = cover(knit, lerp(1.25, 1.02, eio(p)), lerp(0.62, 0.45, p), lerp(0.4, 0.55, p))
    fr = headline(fr, ["PRIMEKNIT+"], 1000, seg(t, 7.5, 8.2), 62,
                  sub="SOCK-LIKE FIT · BREATHES WITH YOU", color=PAPER)
    return grain(fr, t)

def s_boost(t):
    p = seg(t, 11.0, 15.0)
    fr = cover(sole, lerp(1.35, 1.05, eio(p)), lerp(0.35, 0.55, p), 0.55)
    fr = headline(fr, ["LIGHT BOOST"], 110, seg(t, 11.3, 12.0), 64,
                  sub="30% LIGHTER · ENERGY RETURNED")
    return grain(sweep(fr, seg(t, 13.2, 14.4), 40), t)

# Assembled stack (width 620): upper h~240, core h~131, outsole h~115,
# overlaps tuck the junctions. Exploded centres leave room for labels.
PARTS = [
    # im, width_asm, width_exp, assembled_cy, exploded_cy, separate (a,b), rot
    (upper,   620, 620, 605, 345, (16.3, 18.6), -3),
    (midsole, 605, 620, 712, 655, (16.7, 19.0),  2),
    (outsole, 600, 620, 762, 895, (17.1, 19.4),  4),
]
LABELS = [
    ("01", "PRIMEKNIT+ UPPER", "breathable sock fit", 472, 18.6),
    ("02", "LIGHT BOOST CORE", "30% lighter foam", 738, 19.1),
    ("03", "CONTINENTAL OUTSOLE", "wet + dry grip tread", 968, 19.6),
]

def dismantle_frame(t):
    fr = beige_bg.copy()
    # floor shadow under assembled / exploded stack
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    dr.ellipse([90, 868, 630, 928], fill=(90, 70, 50, 52))
    fr = fr.convert("RGBA")
    fr.alpha_composite(ov.filter(ImageFilter.GaussianBlur(18))); fr = fr.convert("RGB")
    drift = 5 * math.sin(t * 0.7)
    placed = []
    for idx, (im, w_asm, w_exp, cy_asm, cy_exp, (a, b), rot_exp) in enumerate(PARTS):
        sep = eio(seg(t, a, b))                       # 0 assembled -> 1 exploded
        back = eio(seg(t, 21.7, 22.55))  # fast close, faster than slow open                # reassemble
        k = sep * (1 - back)
        cy = lerp(cy_asm, cy_exp, k) + drift * (0.35 + 0.4 * k)
        rot = lerp(0, rot_exp, k) + 0.8 * math.sin(t * 0.6 + cy_exp) * k
        placed.append((im, lerp(w_asm, w_exp, k) * (1 + 0.02 * k), cy, rot, k if idx == 1 else 0.0))
    # all shadows first (no shadow strips between assembled layers),
    # then parts bottom-first so upper sits on top when assembled
    for im, w, cy, rot, fe in placed:
        fr = paste_part(fr, im, w, W / 2, cy, rot, shadow_only=True, flip_e=fe)
    for im, w, cy, rot, fe in reversed(placed):
        fr = paste_part(fr, im, w, W / 2, cy, rot, no_shadow=True, flip_e=fe)
    # guide line only while separating / exploded
    gp = seg(t, 16.3, 17.4) * (1 - seg(t, 21.7, 22.3))
    if gp > 0:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        for y in range(300, int(300 + 640 * gp), 26):
            dr.line([W / 2, y, W / 2, y + 13], fill=(90, 75, 60, int(110 * gp)), width=2)
        fr = fr.convert("RGBA"); fr.alpha_composite(ov); fr = fr.convert("RGB")
    # exact hero shoe at dismantle start (morph hero -> assembled parts)
    if t < 16.35:
        hero_fr = cover(hero, 1.14, 0.5, 0.5)
        fr = Image.blend(fr, hero_fr, 1 - seg(t, 15.65, 16.2))
    # headlines: mechanism while dismantling, layer line on reassemble
    fr = headline(fr, ["INSIDE THE", "MECHANISM"], 64,
                  seg(t, 15.1, 15.8) * (1 - seg(t, 21.5, 21.9)), 50,
                  sub="ONE SHOE · THREE LAYERS")
    fr = headline(fr, ["EVERY LAYER.", "A JOB."], 64,
                  seg(t, 22.1, 22.7), 52, sub="KNIT · BOOST · GRIP")
    # labels appear staggered, all three held, fade before reassemble
    fade = 1 - seg(t, 21.5, 21.9)
    for num, title, sub, y, t_in in LABELS:
        fr = label_pill(fr, 56, y, num, title, sub, seg(t, t_in, t_in + 0.45) * fade)
    fr = sweep(fr, seg(t, 20.6, 21.5), 34)
    return grain(fr, t)

def s_dismantle(t):
    # 15.0-16.3 assembled hold, 16.3-19.4 separate, labels to 21.6,
    # 21.7-23.0 reassemble, 23.0-23.5 assembled hold, hero punch to 24.4
    fr = dismantle_frame(t)
    hp = eio(seg(t, 23.5, 24.15))
    if hp > 0:
        hero_fr = cover(hero, lerp(1.32, 1.14, eo(seg(t, 23.5, 24.4))), 0.5, 0.5)
        hero_fr = headline(hero_fr, ["EVERY LAYER.", "A JOB."], 64, 1, 52,
                           sub="KNIT · BOOST · GRIP")
        hero_fr = grain(sweep(hero_fr, seg(t, 23.5, 24.4)), t)
        fr = Image.blend(fr, hero_fr, hp)
    return fr

def s_grip(t):
    p = seg(t, 24.4, 27.0)
    fr = cover(hero, lerp(1.12, 1.3, eio(p)), 0.5, lerp(0.5, 0.62, p))
    fr = headline(fr, ["CONTINENTAL RUBBER"], 1010, seg(t, 24.6, 25.3), 48,
                  sub="GRIP, WET OR DRY")
    return grain(fr, t)

def s_outro(t):
    p = seg(t, 27.0, 30.0)
    fr = cover(hero, lerp(1.3, 1.1, eio(p)) + 0.012 * math.sin(t * 1.4),
               0.5, lerp(0.58, 0.48, eo(seg(t, 27, 28.0))))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    for k in range(2):
        rp = ((t - 27) * 0.45 + k * 0.5) % 1.0; r = 120 + rp * 330
        dr.ellipse([W / 2 - r, 560 - r * 0.6, W / 2 + r, 560 + r * 0.6],
                   outline=(22, 20, 18, int(100 * (1 - rp))), width=3)
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); fr = fr.convert("RGB")
    fr = headline(fr, ["READY TO", "RUN?"], 84, seg(t, 27.2, 27.9), 70,
                  sub="ULTRABOOST LIGHT · RUN WITH ENERGY")
    bp = seg(t, 28.05, 28.6)
    if bp > 0:
        e = eo(bp); pulse = 1 + 0.035 * math.sin((t - 28.6) * 6) * seg(t, 28.6, 29.15)
        s = (0.65 + 0.35 * e) * pulse
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        bw, bh = 340 * s, 86 * s; cx, cy = W / 2, 1124
        dr.rounded_rectangle([cx - bw / 2 + 5, cy - bh / 2 + 9, cx + bw / 2 + 5, cy + bh / 2 + 9],
                             43 * s, fill=(60, 45, 30, 160))
        dr.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                             43 * s, fill=(22, 20, 18, 255))
        tracked(dr, (cx - 24 * s, cy - 22 * s), "SHOP NOW",
                font(F_BOLD, int(37 * s)), (250, 247, 242, 255), tracking=3)
        ax = cx + 122 * s
        dr.polygon([(ax, cy - 13 * s), (ax, cy + 13 * s), (ax + 22 * s, cy)],
                   fill=(250, 247, 242, 255))
        fr = fr.convert("RGBA"); fr.alpha_composite(ov); fr = fr.convert("RGB")
    return grain(sweep(fr, seg(t, 27.4, 28.7), 44), t)

SCENES = [(0, 3.4, s_intro), (3.4, 7.2, s_hero), (7.2, 11.0, s_knit),
          (11.0, 15.0, s_boost), (15.0, 24.4, s_dismantle),
          (24.4, 27.0, s_grip), (27.0, 30.01, s_outro)]
def frame_at(t):
    for i, (a, b, fn) in enumerate(SCENES):
        if a <= t < b:
            fr = fn(t)
            if i + 1 < len(SCENES) and t > b - 0.45:
                fr = Image.blend(fr, SCENES[i + 1][2](t), eio(seg(t, b - 0.45, b)))
            return fr
    return SCENES[-1][2](t)

QA_TIMES = [0.8, 2.7, 5.2, 9.2, 13.2, 15.7, 17.9, 20.5, 22.4, 23.25, 25.8, 28.9]
def contact_sheet(frames, path):
    thumbs = [frames[q].resize((270, 480)) for q in QA_TIMES if q in frames]
    cols = 4; rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (270 * cols, 480 * rows), (0, 0, 0))
    for i, th in enumerate(thumbs):
        sheet.paste(th, ((i % cols) * 270, (i // cols) * 480))
    sheet.save(path); print("sheet", path)

def main():
    if "--stills" in sys.argv:
        frames = {q: frame_at(q) for q in QA_TIMES}
        contact_sheet(frames, os.path.join(PROJ, "contact_v7_stills.png"))
        for q in (15.7, 20.5, 23.25):
            frames[q].save(os.path.join(PROJ, f"still_v7_{q}.png"))
        return
    wav = os.path.join(PROJ, "audio_v5.wav")
    assert os.path.exists(wav), "run make_audio_v5.py first"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium",
           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-shortest", "-movflags", "+faststart", OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    qa = {}; total = int(FPS * DUR)
    for i in range(total):
        t = i / FPS; fr = frame_at(t)
        for qt in QA_TIMES:
            if abs(t - qt) < 0.5 / FPS: qa[qt] = fr.copy()
        proc.stdin.write(np.asarray(fr, np.uint8).tobytes())
        if i % 150 == 0: print(f"frame {i}/{total}", flush=True)
    proc.stdin.close(); proc.wait()
    assert proc.returncode == 0, proc.returncode
    contact_sheet(qa, os.path.join(PROJ, "contact_v7_heromatch.png"))
    print("done", OUT)

if __name__ == "__main__":
    main()
