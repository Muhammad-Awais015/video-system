"""Reusable Ads Mode motion-graphics helpers (2D card/typography ads).

Deterministic frame renderer helpers: easing, beat clock, gradients,
grain, original mock-cover generation, kinetic type. Used by
projects/spotify-ad/render_v2.py; reusable for any app/product ad.
No downloaded assets, no copyrighted artwork.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_BLACK = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"
FONT_XBOLD = "/usr/share/fonts/truetype/noto/NotoSans-ExtraBold.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
_fonts = {}
def font(size, weight="black"):
    key = (size, weight)
    if key not in _fonts:
        path = {"black": FONT_BLACK, "xbold": FONT_XBOLD, "bold": FONT_BOLD}[weight]
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else 1.0

def ease_out_back(t, s=1.70158):
    t = clamp(t); return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2
def ease_out_cubic(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in_cubic(t): t = clamp(t); return t ** 3
def ease_in_out_cubic(t):
    t = clamp(t)
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2
def pop(t, dur=0.22, peak=1.06):
    """Beat pop scale: 1 -> peak -> 1 over dur seconds from t=0."""
    if t < 0 or t > dur: return 1.0
    return 1 + (peak - 1) * math.sin(math.pi * t / dur)

def beat_phase(t, bpm=128): return (t * bpm / 60.0) % 1.0
def beat_pulse(t, bpm=128, strength=0.03):
    return 1 + strength * max(0.0, 1 - beat_phase(t, bpm) * 3)

def gradient(w, h, top, bottom, glow=None, glow_xy=(0.5, 0.35), glow_r=0.75):
    y = np.linspace(0, 1, h)[:, None, None]
    img = np.array(top, float)[None, None, :] * (1 - y) + np.array(bottom, float)[None, None, :] * y
    img = np.repeat(img, w, axis=1)
    if glow:
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.sqrt(((xx / w - glow_xy[0]) ** 2 + (yy / h - glow_xy[1]) ** 2)) / glow_r
        g = np.clip(1 - d, 0, 1) ** 2
        img += g[:, :, None] * np.array(glow, float)[None, None, :]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

def add_grain(img, amount=7, seed=0):
    rng = np.random.default_rng(seed)
    a = np.asarray(img).astype(np.int16)
    noise = rng.integers(-amount, amount + 1, a.shape[:2])[:, :, None]
    a[:, :, :3] = np.clip(a[:, :, :3] + noise, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")

def rounded(draw, box, r, **kw): draw.rounded_rectangle(box, radius=r, **kw)

def paste_rot(base, layer, cx, cy, angle=0):
    if angle:
        layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

def text_center(draw, cx, cy, s, fnt, fill, tracking=0):
    if tracking:
        widths = [draw.textlength(ch, font=fnt) + tracking for ch in s]
        x = cx - sum(widths) / 2 + tracking / 2
        for ch, wd in zip(s, widths):
            draw.text((x, cy), ch, font=fnt, fill=fill, anchor="lm"); x += wd
    else:
        draw.text((cx, cy), s, font=fnt, fill=fill, anchor="mm")

# --- original mock album covers: geometric poster art, made-up titles ---
COVER_PALETTES = [
    ((255, 90, 60), (120, 20, 80)), ((40, 110, 255), (10, 20, 90)),
    ((255, 70, 150), (90, 10, 120)), ((150, 80, 255), (30, 10, 90)),
    ((30, 215, 96), (5, 60, 40)), ((255, 190, 40), (160, 60, 10)),
    ((40, 220, 210), (10, 70, 110)), ((240, 240, 235), (40, 40, 50)),
    ((255, 60, 90), (70, 0, 40)), ((90, 200, 80), (20, 80, 30)),
    ((255, 130, 200), (120, 30, 140)), ((70, 160, 255), (20, 40, 140)),
]
def mock_cover(size, idx, title=None):
    rng = random.Random(1000 + idx)
    c1, c2 = COVER_PALETTES[idx % len(COVER_PALETTES)]
    img = gradient(size, size, c1, c2, glow=tuple(int(v * .35) for v in c1),
                   glow_xy=(rng.uniform(.25, .75), rng.uniform(.2, .5)), glow_r=.8)
    d = ImageDraw.Draw(img, "RGBA")
    kind = idx % 6
    if kind == 0:  # sun / disc
        r = size * rng.uniform(.24, .34); cx, cy = size * .5, size * .42
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(255, 255, 255, 235))
        d.ellipse([cx-r*.32, cy-r*.32, cx+r*.32, cy+r*.32], fill=c2 + (255,))
    elif kind == 1:  # diagonal stripes
        for i in range(-2, 8):
            x = i * size / 5
            d.polygon([(x, size), (x+size*.28, size), (x+size*.28+size*.45, 0), (x+size*.45, 0)],
                      fill=(255, 255, 255, 90 if i % 2 else 200))
    elif kind == 2:  # concentric arcs
        for i in range(6, 0, -1):
            r = size * .09 * i
            d.ellipse([size*.5-r, size*.55-r, size*.5+r, size*.55+r],
                      outline=(255, 255, 255, 220), width=max(3, size//42))
    elif kind == 3:  # checker blocks
        n = 5; s = size / n
        for yy in range(n):
            for xx in range(n):
                if (xx + yy) % 2 == 0:
                    d.rectangle([xx*s, yy*s, (xx+1)*s, (yy+1)*s], fill=(255, 255, 255, 170))
    elif kind == 4:  # waves
        for k in range(5):
            pts = [(x, size*(.3+.13*k) + math.sin(x/size*6+k)*size*.05) for x in range(0, size+1, 8)]
            d.line(pts, fill=(255, 255, 255, 230), width=max(4, size//36))
    else:  # big triangle / poster shape
        d.polygon([(size*.5, size*.14), (size*.86, size*.78), (size*.14, size*.78)],
                  fill=(255, 255, 255, 235))
        d.ellipse([size*.42, size*.48, size*.58, size*.64], fill=c1 + (255,))
    # bottom title bar
    d.rectangle([0, size*.84, size, size], fill=(0, 0, 0, 165))
    if title:
        f = font(max(13, size//11), "xbold")
        d.text((size*.07, size*.92), title, font=f, fill=(255, 255, 255, 255), anchor="lm")
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size, size], radius=size//14, fill=255)
    out = Image.new("RGBA", (size, size)); out.paste(img, (0, 0), mask)
    return out

def spotify_logo(size, green=(30, 215, 96)):
    """Green disc + three black arcs (mockup mark, drawn from shapes)."""
    ss = 4; S = size * ss
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.ellipse([0, 0, S, S], fill=green + (255,))
    for i, (r, wdt, yoff) in enumerate([(0.36, 0.07, -0.06), (0.29, 0.065, 0.05), (0.22, 0.06, 0.16)]):
        cx, cy, rx, ry = S*.5, S*(.55 + yoff), S*r, S*r*.78
        d.arc([cx-rx, cy-ry, cx+rx, cy+ry], start=200, end=340, fill=(0, 0, 0, 255), width=int(S*wdt))
    return img.resize((size, size), Image.LANCZOS)
