#!/usr/bin/env python3
"""Picture shoe ad v3 (fixes over v2-improved):
- No internal chapter captions; viewer-facing captions only.
- Dismantle starts as a properly assembled shoe, parts separate staggered,
  all three labelled (incl. Continental outsole), then reassemble into the shoe.
- Headlines auto-fit inside safe margins (no clipped SNAP BACK / outro sub).
- Brand-new synthesized music (A minor, 112 BPM, offbeat bass + claps + arp),
  not the reused v1/v2 track. SFX re-synced to the new dismantle timing.
"""
import importlib.util, math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

PROJ = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(PROJ, "render.py")
spec = importlib.util.spec_from_file_location("v1", BASE)
v1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v1)
W, H, FPS, DUR = v1.W, v1.H, v1.FPS, v1.DUR
OUT = os.path.join(PROJ, "picture-shoe-ad-v5-heromatch.mp4")
LAYERS_P = os.path.join(PROJ, "assets",
    "media-generation-ultraboost-layers-0-7e415ee4-0fe5-4dc2-b0a0-ed7ffbe9849c.webp")

# ---- extract real components from exploded picture (remove warm beige bg) ----
def cutout(box):
    im = Image.open(LAYERS_P).convert("RGB").crop(box)
    a = np.asarray(im).astype(np.float32)
    warm = (a[:, :, 0] - a[:, :, 2])
    bright = a.mean(axis=2)
    alpha = np.ones(bright.shape, np.float32)
    bg = (warm > 34) & (bright > 95) & (bright < 238)
    alpha[bg] = 0
    alpha_img = Image.fromarray((alpha * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(1.6))
    out = im.convert("RGBA"); out.putalpha(alpha_img)
    bbox = alpha_img.getbbox()
    return out.crop(bbox) if bbox else out

upper   = cutout((30, 270, 1120, 660))
midsole_src = cutout((30, 1010, 1120, 1285))
midsole = midsole_src.transpose(Image.FLIP_LEFT_RIGHT)  # aligned toe-right for assembled shoe
# HERO MATCH: dark hero is all-black (black Boost core), so recolor the
# white core to black, preserving its foam texture/shading.
_arr = np.asarray(midsole).astype(np.float32)
_arr[:, :, :3] = np.clip(_arr[:, :, :3] * 0.16 + 6, 0, 255)
midsole = Image.fromarray(_arr.astype(np.uint8), "RGBA")
outsole = cutout((30, 1470, 1120, 1720))
for name, im in [("upper", upper), ("midsole", midsole), ("outsole", outsole)]:
    print(name, im.size)

def scaled(im, w):
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)

# ---- typography with safe margins ----
def caption(fr, text, p=1.0):
    """Viewer caption pill at bottom; font auto-shrinks to fit W-72."""
    if p <= 0:
        return fr
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    size, tracking = 22, 4
    while size > 13 and v1.text_w(dr, text, v1.font(v1.F_MED, size), tracking) > W - 104:
        size -= 1
    f = v1.font(v1.F_MED, size); w = v1.text_w(dr, text, f, tracking)
    x = (W - w) / 2; y = H - 58
    dr.rounded_rectangle([x - 16, y - 8, x + w + 16, y + 34], 18,
                         fill=(5, 6, 8, int(150 * p)))
    v1.draw_tracked(dr, (W / 2, y), text, f, (220, 224, 228, int(255 * p)), tracking)
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def headline(fr, lines, y, p, size=64, sub=None):
    """v1 masked reveal, but size/tracking auto-fit inside W-64 safe margin."""
    if p <= 0:
        return fr
    dr0 = ImageDraw.Draw(Image.new("RGB", (W, H)))
    while size > 30 and max(v1.text_w(dr0, ln, v1.font(v1.F_BLACK, size), 2)
                            for ln in lines) > W - 64:
        size -= 2
    sub_size, sub_track = 27, 5
    if sub:
        while sub_size > 16 and v1.text_w(
                dr0, sub, v1.font(v1.F_MED, sub_size), sub_track) > W - 64:
            sub_track = max(1, sub_track - 1)
            if sub_track == 1:
                sub_size -= 1
    e = v1.ease_out_expo(p)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    f = v1.font(v1.F_BLACK, size); yy = y + (1 - e) * 46
    for i, ln in enumerate(lines):
        v1.draw_tracked(dr, (W / 2, yy + i * (size + 8)), ln, f,
                        (245, 246, 247, 255), tracking=2)
    if sub:
        v1.draw_tracked(dr, (W / 2, yy + len(lines) * (size + 8) + 12), sub,
                        v1.font(v1.F_MED, sub_size), (196, 200, 204, 255),
                        tracking=sub_track)
    total_h = len(lines) * (size + 8) + (52 if sub else 0)
    edge = y + total_h * e
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rectangle([0, y - 14, W, edge], fill=255)
    ov.putalpha(Image.composite(ov.getchannel("A"),
                                Image.new("L", (W, H), 0), mask))
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

def callout(fr, anchor, label, sub, p, alpha=1.0):
    """Label with leader line; whole callout fades with alpha (for reassembly)."""
    if p <= 0 or alpha <= 0:
        return fr
    e = v1.ease_out_expo(p)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    ax, ay = anchor
    ex, ey = ax + 96 * e, ay - 40 * e
    A = int(255 * alpha)
    dr.line([ax, ay, ex, ey], fill=(240, 242, 244, int(230 * alpha)), width=2)
    r = 5 + 2.5 * math.sin(min(p, 1) * math.pi)
    dr.ellipse([ax - r, ay - r, ax + r, ay + r], fill=(245, 246, 247, A))
    f1, f2 = v1.font(v1.F_BOLD, 30), v1.font(v1.F_MED, 21)
    w1 = max(v1.text_w(dr, label, f1, 1), v1.text_w(dr, sub, f2, 2))
    x = max(28, min(ex + 12, W - 28 - w1))          # never clipped at edges
    dr.rounded_rectangle([x - 12, ey - 38, x + w1 + 12, ey + 34], 10,
                         fill=(8, 9, 11, int(178 * alpha)))
    v1.draw_tracked(dr, (x, ey - 32), label, f1, (246, 247, 248, A), 1,
                    anchor_center=False)
    v1.draw_tracked(dr, (x, ey + 4), sub, f2, (188, 193, 198, A), 2,
                    anchor_center=False)
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); return fr.convert("RGB")

# ---- hook: problem -> reveal ----
def scene_hook2(t):
    if t < 1.15:
        p = v1.seg(t, 0, 1.15)
        zoom = v1.lerp(2.3, 1.95, v1.ease_inout(p))
        fr = v1.crop_frame(v1.macro, 0.45, 0.55, zoom)
        fr = ImageEnhance.Brightness(fr).enhance(v1.lerp(0.35, 0.75, p))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        for k in range(2):
            rp = ((t * 0.9) + k * 0.5) % 1.0; r = 60 + rp * 300
            dr.ellipse([W/2-r, 560-r*0.62, W/2+r, 560+r*0.62],
                       outline=(245, 246, 247, int(120 * (1 - rp))), width=3)
        fr = fr.convert("RGBA"); fr.alpha_composite(ov); fr = fr.convert("RGB")
        fr = headline(fr, ["TIRED", "LEGS?"], 150, v1.seg(t, 0.15, 0.75), 84,
                      sub="EVERY RUN FEELS HEAVY")
        fr = caption(fr, "THE PROBLEM")
        return v1.finish(fr, t)
    p = v1.seg(t, 1.15, 3.2)
    zoom = v1.lerp(1.62, 1.16, v1.ease_out_expo(v1.seg(t, 1.15, 2.0))) \
        + 0.04 * v1.ease_inout(p)
    dy = v1.lerp(150, 10, v1.ease_out_expo(v1.seg(t, 1.15, 2.1)))
    rot = v1.lerp(-6, 0, v1.ease_out_expo(p))
    bright = v1.lerp(0.55, 1.16, v1.ease_out_cubic(v1.seg(t, 1.15, 2.0)))
    fr = v1.picture_frame(v1.hero_bg, v1.hero_fit, v1.hero_mask,
                          zoom, 0, dy, rot, bright)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    for i in range(3):
        bp = v1.ease_out_expo(v1.seg(t, 1.55 + i * 0.14, 2.15 + i * 0.14))
        x0 = -220 + bp * (W + 440)
        dr.polygon([(x0, 1030+i*44), (x0+150, 1030+i*44),
                    (x0+90, 1062+i*44), (x0-60, 1062+i*44)],
                   fill=(245, 246, 247, 235))
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); fr = fr.convert("RGB")
    fr = headline(fr, ["EPIC", "ENERGY"], 110, v1.seg(t, 1.95, 2.65), 78,
                  sub="ULTRABOOST LIGHT")
    fr = caption(fr, "MEET ULTRABOOST LIGHT", p=1 - v1.seg(t, 2.75, 3.1))
    return v1.finish(fr, t, sweep_p=v1.seg(t, 1.3, 2.6))

# ---- dismantle: assembled shoe -> staggered separation -> labels -> reassemble ----
# part: (image, width, assembled_cy, exploded_cy, open_window, close_window, rot)
PARTS = [
    (upper,   600, 560, 368, (15.8, 18.0), (20.05, 20.80), -4),
    (midsole, 610, 675, 648, (16.1, 18.3), (19.90, 20.65),  2),
    (outsole, 610, 722, 908, (16.4, 18.6), (19.75, 20.50),  5),
]  # slow open ~2.2s staggered, fast close ~0.75s
LABELS = [("PRIMEKNIT+ UPPER", "breathable sock fit", 17.35),
          ("LIGHT BOOST CORE", "30% lighter foam",    17.85),
          ("CONTINENTAL",      "outsole - wet + dry grip", 18.35)]

def scene_dismantle(t):
    fr = v1.hero_bg.copy()
    # dashed guide line only while open
    open_amt = v1.seg(t, 16.2, 17.4) * (1 - v1.seg(t, 19.7, 20.6))
    if open_amt > 0:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        for y in range(310, int(310 + 620 * open_amt), 26):
            dr.line([W/2, y, W/2, y + 13],
                    fill=(230, 233, 236, int(110 * open_amt)), width=2)
        fr = fr.convert("RGBA"); fr.alpha_composite(ov); fr = fr.convert("RGB")
    anchors = []
    drift = 5 * math.sin(t * 0.7)
    for idx, (im, w, cy_asm, cy_exp, (oa, ob), (ca, cb), rot_exp) in enumerate(PARTS):
        e_open = v1.ease_inout(v1.seg(t, oa, ob))
        e_close = v1.ease_inout(v1.seg(t, ca, cb))
        e = e_open * (1 - e_close)                    # 0 assembled, 1 exploded
        # gentle settle bounce as parts land back together
        land = math.sin(min(max((t - cb) / 0.35, 0), 1) * math.pi) \
            * 6 * (1 - v1.seg(t, cb, cb + 0.35)) if t > cb else 0
        cy = v1.lerp(cy_asm, cy_exp, e) + drift * (0.35 + 0.3 * e) + land
        rot = v1.lerp(0, rot_exp, e) + 1.0 * math.sin(t * 0.6 + cy_exp) * e
        comp = scaled(im, int(w * (1 + 0.03 * e)))
        if idx == 1:
            # Center part: 180deg horizontal (Y-axis) rotation DURING opening,
            # rotating back during the faster close. e=0 exact assembled shoe,
            # e=1 exploded flipped view, e back to 0 exact same shoe.
            cx_scale = math.cos(math.pi * e)
            if cx_scale < 0:
                comp = comp.transpose(Image.FLIP_LEFT_RIGHT)
            nw = max(8, int(comp.width * abs(cx_scale)))
            comp = comp.resize((nw, comp.height), Image.LANCZOS)
        sh = Image.new("RGBA", comp.size, (0, 0, 0, 0))
        sh.putalpha(comp.getchannel("A").filter(ImageFilter.GaussianBlur(14)))
        sh = Image.composite(Image.new("RGBA", comp.size, (0, 0, 0, 150)),
                             Image.new("RGBA", comp.size, (0, 0, 0, 0)),
                             sh.getchannel("A"))
        if rot:
            comp_r = comp.rotate(rot, resample=Image.BICUBIC, expand=True)
            sh_r = sh.rotate(rot, resample=Image.BICUBIC, expand=True)
        else:
            comp_r, sh_r = comp, sh
        x = int((W - comp_r.width) / 2); y = int(cy - comp_r.height / 2)
        fr = fr.convert("RGBA")
        fr.alpha_composite(sh_r, (x, y + 24))
        fr.alpha_composite(comp_r, (x, y))
        fr = fr.convert("RGB")
        anchors.append((int(W/2 + comp_r.width * 0.22), int(cy)))
    # exact hero shoe at dismantle start and end (morph to/from parts)
    hero_fr = v1.picture_frame(v1.hero_bg, v1.hero_fit, v1.hero_mask, 1.12, 0, 10, 0)
    hero_a = (1 - v1.seg(t, 15.45, 15.95)) if t < 18 else v1.seg(t, 20.75, 21.35)
    if hero_a > 0:
        fr = Image.blend(fr, hero_fr, max(0.0, min(1.0, hero_a)))
    fr = headline(fr, ["INSIDE THE", "MECHANISM"], 76, v1.seg(t, 15.3, 16.1),
                  48, sub="EVERY PART, UP CLOSE")
    label_alpha = 1 - v1.seg(t, 19.55, 19.95)        # fade before reassembly
    for (label, sub, at), anchor in zip(LABELS, anchors):
        fr = callout(fr, anchor, label, sub, v1.seg(t, at, at + 0.55),
                     alpha=label_alpha)
    if t < 16.4:
        cap = "ONE SHOE. THREE PARTS."
        cp = v1.seg(t, 15.05, 15.4) * (1 - v1.seg(t, 16.1, 16.4))
    elif t < 19.7:
        cap, cp = "EXPLODED VIEW", v1.seg(t, 16.4, 16.7)
    else:
        cap = "BACK TOGETHER"
        cp = v1.seg(t, 19.7, 20.0) * (1 - v1.seg(t, 20.85, 21.15))
    fr = caption(fr, cap, p=max(cp, 0.0))
    return v1.finish(fr, t, sweep_p=v1.seg(t, 20.5, 21.35))

# ---- snap: same move as v1, headline inside safe margins ----
def scene_snap2(t):
    p = v1.seg(t, 21.4, 24.2)
    snap = v1.ease_in_quart(v1.seg(t, 21.4, 22.15))
    settle = v1.ease_out_expo(v1.seg(t, 22.15, 24.2))
    zoom = v1.lerp(1.06, 1.38, snap) - 0.10 * settle + 0.03 * v1.ease_inout(p)
    rot = v1.lerp(0, -7, snap) + 7 * settle
    dy = v1.lerp(0, -34, snap) + 20 * settle
    fr = v1.picture_frame(v1.hero_bg, v1.hero_fit, v1.hero_mask, zoom, 0, dy, rot)
    fr = headline(fr, ["SNAP BACK.", "TAKE OFF."], 104, v1.seg(t, 22.3, 23.0), 52)
    fr = caption(fr, "SNAP BACK. TAKE OFF.",
                 p=v1.seg(t, 21.55, 21.9) * (1 - v1.seg(t, 23.75, 24.1)))
    return v1.finish(fr, t, sweep_p=v1.seg(t, 21.7, 22.7))

# ---- outro ----
def scene_outro2(t):
    p = v1.seg(t, 27.0, 30.0)
    zoom = v1.lerp(1.30, 1.14, v1.ease_inout(p)) + 0.015 * math.sin(t * 1.4)
    dy = v1.lerp(30, -70, v1.ease_out_expo(v1.seg(t, 27, 28.0)))
    fr = v1.picture_frame(v1.hero_bg, v1.hero_fit, v1.hero_mask, zoom, 0, dy,
                          1.5 * math.sin(t * 0.8))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    for k in range(2):
        rp = ((t - 27) * 0.45 + k * 0.5) % 1.0; r = 120 + rp * 330
        dr.ellipse([W/2-r, 520-r*0.6, W/2+r, 520+r*0.6],
                   outline=(245, 246, 247, int(110 * (1 - rp))), width=3)
    fr = fr.convert("RGBA"); fr.alpha_composite(ov); fr = fr.convert("RGB")
    fr = headline(fr, ["READY TO", "RUN?"], 92, v1.seg(t, 27.25, 28.0), 72,
                  sub="RUN WITH ENERGY")
    bp = v1.seg(t, 28.1, 28.65)
    if bp > 0:
        e = v1.ease_out_expo(bp)
        pulse = 1 + 0.035 * math.sin((t - 28.65) * 6) * v1.seg(t, 28.65, 29.2)
        s = (0.65 + 0.35 * e) * pulse
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        bw, bh = 330 * s, 84 * s; cx, cy = W / 2, 1128
        dr.rounded_rectangle([cx-bw/2+5, cy-bh/2+9, cx+bw/2+5, cy+bh/2+9],
                             42 * s, fill=(0, 0, 0, 160))
        dr.rounded_rectangle([cx-bw/2, cy-bh/2, cx+bw/2, cy+bh/2], 42 * s,
                             fill=(245, 246, 247, 255))
        v1.draw_tracked(dr, (cx - 22 * s, cy - 21 * s), "SHOP NOW",
                        v1.font(v1.F_BOLD, int(36 * s)), (10, 11, 13, 255),
                        tracking=3)
        ax = cx + 118 * s
        dr.polygon([(ax, cy-13*s), (ax, cy+13*s), (ax+22*s, cy)],
                   fill=(10, 11, 13, 255))
        fr = fr.convert("RGBA"); fr.alpha_composite(ov); fr = fr.convert("RGB")
    fr = caption(fr, "YOUR NEXT RUN STARTS HERE", p=v1.seg(t, 27.1, 27.45))
    return v1.finish(fr, t, sweep_p=v1.seg(t, 27.5, 28.8))

def with_caption(fn, text, start, end):
    # fade in after the crossfade, out before the next: no doubled captions
    def g(t):
        p = v1.seg(t, start + 0.1, start + 0.45) * (1 - v1.seg(t, end - 0.5, end - 0.15))
        return caption(fn(t), text, p=p)
    return g

SCENES = [(0, 3.2, scene_hook2),
          (3.2, 7.2, with_caption(v1.scene_hero, "ULTRABOOST LIGHT", 3.2, 7.2)),
          (7.2, 11.0, with_caption(v1.scene_knit, "FEATHERLIGHT FIT", 7.2, 11.0)),
          (11.0, 15.0, with_caption(v1.scene_boost, "ENERGY RETURN", 11.0, 15.0)),
          (15.0, 21.4, scene_dismantle),
          (21.4, 24.2, scene_snap2),
          (24.2, 27.0, with_caption(v1.scene_macro2, "SOFT LANDING", 24.2, 27.0)),
          (27.0, 30.01, scene_outro2)]

def frame_at(t):
    for i, (a, b, fn) in enumerate(SCENES):
        if a <= t < b:
            fr = fn(t)
            if i + 1 < len(SCENES) and t > b - 0.45:
                fr = Image.blend(fr, SCENES[i + 1][2](t),
                                 v1.ease_inout(v1.seg(t, b - 0.45, b)))
            return fr
    return SCENES[-1][2](t)

# ---- NEW music: A minor, 112 BPM, offbeat bass, claps, ping-pong arp ----
def make_audio(path):
    rng = np.random.default_rng(20261213)   # new seed, new composition
    sr = 44100; n = int(sr * DUR)
    L = np.zeros(n); R = np.zeros(n)

    def add(sig, start, gain=1.0, pan=0.0):
        i = int(start * sr); j = min(n, i + len(sig))
        if i >= n or j <= i:
            return
        s = sig[:j - i] * gain
        L[i:j] += s * math.cos((pan + 1) * math.pi / 4)
        R[i:j] += s * math.sin((pan + 1) * math.pi / 4)

    def tone(f, dur, kind="sine", decay=3.0):
        tt = np.arange(int(sr * dur)) / sr
        if kind == "sine":
            s = np.sin(2 * np.pi * f * tt)
        elif kind == "tri":
            s = 2 * np.abs(2 * (f * tt % 1) - 1) - 1
        else:  # soft square via tanh
            s = np.tanh(2.2 * np.sin(2 * np.pi * f * tt))
        return s * np.exp(-decay * tt)

    def noise(dur):
        return rng.standard_normal(int(sr * dur))

    def smooth(s, win):
        if win <= 1:
            return s
        k = np.ones(win) / win
        return np.convolve(s, k, mode="same")

    # Am - F - C - G
    chords = [(55.00, [220.00, 261.63, 329.63]),
              (43.65, [174.61, 220.00, 261.63]),
              (65.41, [261.63, 329.63, 392.00]),
              (49.00, [196.00, 246.94, 293.66])]
    beat = 60 / 112; bar = beat * 4
    arp_steps = [0, 1, 2, 1, 2, 0, 1, 2]      # eighth-note pattern per bar

    def intensity(t):
        if t < 1.15: return 0.25               # problem hook: sparse
        if t < 3.2:  return 0.75               # reveal
        if t < 15.0: return 1.0
        if t < 21.4: return 0.55               # dismantle: drums pull back
        if t < 27.0: return 1.0                # snap back in
        return 0.85

    for b in range(int(DUR / bar) + 1):
        root, notes = chords[b % 4]; start = b * bar
        if start >= DUR:
            break
        inten = intensity(start + 0.1)
        for f in notes:                        # warm pad, slow attack feel
            pad = tone(f, bar + 0.3, "tri", 0.45)
            pad[:int(sr * 0.25)] *= np.linspace(0, 1, int(sr * 0.25))
            add(pad, start, 0.040)
            add(tone(f / 2, bar + 0.3, "sine", 0.5), start, 0.020)
        for beat_i in range(4):
            bt = start + beat_i * beat
            if bt >= DUR:
                break
            inten_b = intensity(bt)
            # kick: four-on-floor, halved during dismantle, none in hook intro
            if bt >= 1.15 and not (15.0 <= bt < 21.4 and beat_i % 2 == 1):
                tt = np.arange(int(sr * 0.22)) / sr
                kick = np.sin(2 * np.pi * (120 * np.exp(-16 * tt) + 44) * tt) \
                    * np.exp(-10 * tt)
                add(kick, bt, 0.46 * inten_b)
            # clap on 2 and 4 (new vs v1 hats-only backbeat)
            if beat_i in (1, 3) and bt >= 3.2 and not (15.0 <= bt < 21.4):
                cl = noise(0.16); cl = cl - smooth(cl, 24)
                env = np.exp(-26 * np.arange(len(cl)) / sr)
                env[:int(sr * 0.03)] *= np.linspace(0.3, 1, int(sr * 0.03))
                add(cl * env, bt, 0.16 * inten_b, pan=0.08)
            # offbeat bass (house bounce, distinct from v1 on-beat pulse)
            add(tone(root * 2, 0.24, "soft", 7), bt + beat / 2,
                0.15 * inten_b)
            add(tone(root * 4, 0.12, "tri", 9), bt + beat / 2,
                0.035 * inten_b)
            # shaker 16ths
            for s16 in range(4):
                st = bt + s16 * beat / 4
                sh = noise(0.035); sh = sh - smooth(sh, 10)
                add(sh * np.exp(-90 * np.arange(len(sh)) / sr), st,
                    (0.045 if s16 % 2 == 0 else 0.028) * inten_b,
                    pan=-0.3 if s16 % 2 == 0 else 0.3)
        # ping-pong arpeggio eighths with echo
        for step_i, deg in enumerate(arp_steps):
            at = start + step_i * beat / 2
            if at >= DUR:
                break
            f = notes[deg] * 2
            pluck = tone(f, 0.5, "sine", 5.0)
            harm = 0.35 * tone(f * 2, 0.3, "sine", 8)
            pluck[:len(harm)] += harm
            g = 0.075 * intensity(at)
            pan = -0.45 if step_i % 2 == 0 else 0.45
            add(pluck, at, g, pan=pan)
            add(pluck, at + beat / 2, g * 0.38, pan=-pan)     # echo
            add(pluck, at + beat, g * 0.16, pan=pan)
        # chord stab on bar start (from reveal onwards)
        if start >= 3.2:
            for f in notes:
                add(tone(f * 2, 0.28, "soft", 9), start, 0.022 * inten)

    # ---- SFX synced to v3 animation ----
    def whoosh(start, dur=0.55, gain=0.15, up=True):
        s = noise(dur); tt = np.arange(len(s)) / sr
        env = np.sin(np.pi * tt / dur) ** 2
        # sweep brightness by blending raw / smoothed noise over time
        sm = smooth(s, 90)
        mix = (tt / dur) if up else (1 - tt / dur)
        add((sm * (1 - mix) + (s - smooth(s, 8)) * mix) * env, start, gain)

    def pop(start, gain=0.11, f=740):
        add(tone(f, 0.09, "sine", 24), start, gain)

    def thump(start, gain=0.5):
        tt = np.arange(int(sr * 0.5)) / sr
        add(np.sin(2 * np.pi * (78 * np.exp(-9 * tt) + 36) * tt)
            * np.exp(-8 * tt), start, gain)

    whoosh(0.5, 0.75, 0.12); thump(1.15, 0.36)          # hook reveal
    whoosh(3.0, 0.5, 0.10); whoosh(6.9, 0.55, 0.11)
    pop(7.95); pop(8.25)
    whoosh(10.6, 0.5, 0.13)
    pop(11.85, f=660); pop(12.15, f=660)
    whoosh(14.65, 0.6, 0.10)
    hs = noise(2.6); hs = hs - smooth(hs, 30)           # parts separating
    env = np.sin(np.pi * np.arange(len(hs)) / len(hs)) ** 1.5
    add(hs * env, 15.9, 0.040)
    pop(17.35, f=620); pop(17.85, f=700); pop(18.35, f=790)   # 3 labels
    whoosh(19.7, 1.15, 0.13, up=False)                  # reassemble rush
    thump(20.95, 0.42); pop(21.0, 0.10, f=520)          # shoe lands whole
    whoosh(21.35, 0.7, 0.17); thump(22.15, 0.58)        # snap back
    whoosh(23.95, 0.5, 0.11); pop(24.95, f=700)
    whoosh(26.8, 0.6, 0.10); thump(27.3, 0.34); pop(28.15, 0.13, f=880)

    fade = np.ones(n); k = int(sr * 1.1)
    fade[-k:] = np.linspace(1, 0, k) ** 1.5
    L *= fade; R *= fade
    peak = max(np.abs(L).max(), np.abs(R).max(), 1e-6)
    g = 0.84 / peak
    data = np.stack([L * g, R * g], 1)
    pcm = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    print(f"audio_v3 peak {peak:.3f} gain {g:.3f} "
          f"mean_dB {20 * np.log10(np.abs(data).mean() + 1e-9):.1f}")

def main():
    wav = os.path.join(PROJ, "audio_v3.wav")   # new track, v1 audio.wav untouched
    make_audio(wav)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
           "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-shortest", "-movflags", "+faststart", OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    qa_times = [0.8, 2.6, 5.2, 9.2, 13.2, 15.5, 17.8, 19.2, 20.5, 21.2,
                22.8, 28.9]
    qa = {}; total = int(FPS * DUR)
    for i in range(total):
        t = i / FPS; fr = frame_at(t)
        for qt in qa_times:
            if abs(t - qt) < 0.5 / FPS:
                qa[qt] = fr.copy()
        proc.stdin.write(np.asarray(fr, np.uint8).tobytes())
        if i % 150 == 0:
            print(f"frame {i}/{total}", flush=True)
    proc.stdin.close(); proc.wait()
    thumbs = [qa[q].resize((240, 427)) for q in qa_times if q in qa]
    sheet = Image.new("RGB", (240 * 4, 427 * 3), (0, 0, 0))
    for i, th in enumerate(thumbs):
        sheet.paste(th, ((i % 4) * 240, (i // 4) * 427))
    out_sheet = os.path.join(PROJ, "contact_v5_heromatch.png")
    sheet.save(out_sheet)
    print("done", OUT, out_sheet, "qa", sorted(qa))

if __name__ == "__main__":
    main()
