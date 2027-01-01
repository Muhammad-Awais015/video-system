"""Spotify ad v2 — poster color-block Reel, Ads Mode renderer.
Original mock covers/names/beat; style/rhythm matched to user reference.
720x1280, 30fps, 12s. Usage: render_v2.py stills|full
"""
import math, os, subprocess, sys, wave
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ads_motion import *

W, H, FPS, DUR, BPM = 720, 1280, 30, 12.0, 128
GREEN = (30, 215, 96); BLACK = (18, 18, 18); WHITE = (255, 255, 255)
PLAYLISTS = [("Chill Hits", (255, 106, 61)), ("Discover Weekly", (46, 116, 255)),
             ("Heat Waves", (255, 70, 150)), ("On Repeat", (150, 80, 255)),
             ("Release Radar", (30, 190, 110))]
SONGS = [("Neon Skyline", "Nova Waves"), ("Midnight City Lights", "Nova Waves"),
         ("Golden Hour Drive", "The Daylights"), ("Electric Bloom", "Mira Sol"),
         ("Paper Planes", "June Harbor"), ("Ultraviolet", "KAIRO"),
         ("Slow Motion Summer", "Lena Vale"), ("Heartbeat City", "The Daylights")]
COVERS = {i: mock_cover(480, i, SONGS[i % len(SONGS)][0]) for i in range(16)}
MINI = [mock_cover(120, i + 3) for i in range(6)]
LOGO = spotify_logo(300)
HERO = mock_cover(480, 8)  # no title bar; matches Now Playing
MOSAIC = [mock_cover(220, i) for i in range(16)]

def bg(t):
    # deep purple-magenta wash -> near black as ad progresses
    k = ease_in_out_cubic(seg(t, 2.0, 6.0))
    top = tuple(int(lerp(a, b, k)) for a, b in zip((52, 14, 72), (18, 18, 18)))
    bot = tuple(int(lerp(a, b, k)) for a, b in zip((24, 6, 38), (5, 5, 8)))
    return gradient(W, H, top, bot, glow=(60, 0, 50), glow_xy=(.5, .3), glow_r=.9)

def persistent(img, t, alpha=255):
    d = ImageDraw.Draw(img, "RGBA")
    # green line thread: sine path, draw-on in first 2s, then undulates
    prog = ease_out_cubic(seg(t, 0.2, 2.0))
    pts = []
    for i in range(121):
        u = i / 120
        if u > prog: break
        x = 40 + u * (W - 80)
        y = H * .52 + math.sin(u * math.pi * 3 + t * 1.6) * 150 * math.sin(u * math.pi)
        pts.append((x, y))
    if len(pts) > 1:
        d.line(pts, fill=GREEN + (int(alpha * .9),), width=7, joint="curve")
    # floating mini covers, corners, gentle drift
    spots = [(78, 190), (642, 250), (70, 1030), (650, 980), (110, 640), (620, 700)]
    for i, (x, y) in enumerate(spots):
        s = 74
        m = MINI[i].resize((s, s), Image.LANCZOS)
        if alpha < 255: m.putalpha(m.split()[3].point(lambda a: a * alpha // 255))
        paste_rot(img, m, x + math.sin(t * .9 + i * 2) * 10,
                  y + math.cos(t * .7 + i * 1.7) * 14, math.sin(t + i) * 7)

def scene_stack(t):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer, "RGBA")
    text_center(d, W/2, 150, "Your playlists", font(54), WHITE + (255,))
    for i, (name, col) in enumerate(PLAYLISTS):
        a = ease_out_back(seg(t, 0.15 + i * 0.19, 0.65 + i * 0.19), 1.5)
        if a <= 0: continue
        cx = W/2 + (1 - a) * (520 if i % 2 else -520)
        cy = 330 + i * 142 + math.sin(t * 2 + i) * 3
        w, h = 560 * min(a, 1.04), 118
        card = Image.new("RGBA", (int(w), h), (0, 0, 0, 0)); cd = ImageDraw.Draw(card, "RGBA")
        cd.rounded_rectangle([0, 0, w, h], radius=26, fill=col + (255,))
        cd.rounded_rectangle([0, 0, w, h*.45], radius=20, fill=(255, 255, 255, 36))
        thumb = COVERS[i].resize((88, 88), Image.LANCZOS); card.alpha_composite(thumb, (16, 15))
        cd.text((126, h/2), name, font=font(42, "xbold"), fill=WHITE + (255,), anchor="lm")
        cd.ellipse([w-86, h/2-27, w-32, h/2+27], fill=(0, 0, 0, 70))
        cd.polygon([(w-68, h/2-14), (w-68, h/2+14), (w-46, h/2)], fill=WHITE + (255,))
        paste_rot(layer, card, cx, cy, (1 - a) * (5 if i % 2 else -5))
    return layer

def scene_carousel(t):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer, "RGBA")
    text_center(d, W/2, 210, "New music,", font(58), WHITE + (255,))
    text_center(d, W/2, 282, "every day", font(58), GREEN + (255,))
    # continuous sideways slide; centre index passes at t~4.6
    travel = ease_in_out_cubic(seg(t, 2.2, 5.5))
    offset = lerp(340, -340, travel)
    for i in range(7):
        cx = W/2 + (i - 3) * 330 + offset
        dist = abs(cx - W/2) / 330
        scale = lerp(1.12, 0.82, clamp(dist)) * beat_pulse(t, BPM, .012)
        size = int(300 * scale)
        cover = (HERO if i == 3 else COVERS[i + 1]).resize((size, size), Image.LANCZOS)
        if dist < 0.45:  # green outline on centre pop
            ring = Image.new("RGBA", (size + 18, size + 18), (0, 0, 0, 0))
            ImageDraw.Draw(ring).rounded_rectangle([4, 4, size + 13, size + 13],
                radius=34, outline=GREEN + (255,), width=9)
            paste_rot(layer, ring, cx, 610, 0)
        paste_rot(layer, cover, cx, 610, math.sin(t * 1.4 + i) * 2)
    # centre song caption
    a = ease_out_back(seg(t, 3.4, 3.9), 1.6)
    if a > 0:
        y = 880 + (1 - a) * 40
        text_center(d, W/2, y, SONGS[1][0], font(44, "xbold"), WHITE + (255,))
        text_center(d, W/2, y + 58, SONGS[1][1], font(34, "bold"), (190, 190, 190, 255))
    return layer

def scene_now_playing(t):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer, "RGBA")
    a = ease_out_back(seg(t, 5.5, 6.2), 1.25)
    size = int(lerp(330, 470, a) * beat_pulse(t, BPM, .008))
    cover = HERO.resize((size, size), Image.LANCZOS)
    paste_rot(layer, cover, W/2, 470, 0)
    rise = ease_out_cubic(seg(t, 5.9, 6.5))
    y0 = 790 + (1 - rise) * 70
    text_center(d, W/2, y0, SONGS[1][0], font(48, "xbold"), WHITE + (255,))
    text_center(d, W/2, y0 + 62, SONGS[1][1], font(36, "bold"), (180, 180, 180, 255))
    # progress bar (linear is correct here)
    px, pw, py = 110, W - 220, y0 + 130
    d.rounded_rectangle([px, py, px + pw, py + 10], radius=5, fill=(90, 90, 90, 255))
    prog = seg(t, 6.0, 8.8)
    d.rounded_rectangle([px, py, px + max(12, pw * prog), py + 10], radius=5, fill=GREEN + (255,))
    d.ellipse([px + pw * prog - 11, py - 6, px + pw * prog + 11, py + 16], fill=WHITE + (255,))
    # controls: prev / pause / next
    cy = py + 105
    for cx, kind in [(W/2 - 150, "prev"), (W/2 + 150, "next")]:
        d.polygon([(cx + (18 if kind == "prev" else -18), cy - 24),
                   (cx + (18 if kind == "prev" else -18), cy + 24),
                   (cx + (-20 if kind == "prev" else 20), cy)], fill=WHITE + (255,))
    r = 52 * pop((t * BPM / 60) % 1 / (BPM / 60), .22, 1.07)
    d.ellipse([W/2 - r, cy - r, W/2 + r, cy + r], fill=GREEN + (255,))
    d.rounded_rectangle([W/2 - 22, cy - 26, W/2 - 6, cy + 26], radius=5, fill=BLACK + (255,))
    d.rounded_rectangle([W/2 + 6, cy - 26, W/2 + 22, cy + 26], radius=5, fill=BLACK + (255,))
    return layer

def scene_mosaic(t):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = ease_out_cubic(seg(t, 8.8, 10.0))
    scale = lerp(1.45, 1.0, a)
    cols, rows, cell = 5, 8, 150
    grid = Image.new("RGBA", (cols * cell, rows * cell), (0, 0, 0, 0))
    for r in range(rows):
        for c in range(cols):
            cov = MOSAIC[(r * cols + c) % 16].resize((cell - 10, cell - 10), Image.LANCZOS)
            grid.alpha_composite(cov, (c * cell + 5, r * cell + 5))
    gw, gh = int(grid.width * scale), int(grid.height * scale)
    grid = grid.resize((gw, gh), Image.LANCZOS)
    grid.putalpha(grid.split()[3].point(lambda v: int(v * (0.25 + 0.75 * a))))
    paste_rot(layer, grid, W/2, H/2, 0)
    # dark band + kinetic type
    d = ImageDraw.Draw(layer, "RGBA")
    d.rectangle([0, 500, W, 800], fill=(0, 0, 0, 150))
    for i, word in enumerate(["Millions", "of songs"]):
        wa = ease_out_back(seg(t, 9.2 + i * 0.28, 9.65 + i * 0.28), 1.8)
        if wa <= 0.02: continue
        size = max(8, int(92 * min(wa, 1.08)))
        text_center(d, W/2, 590 + i * 112, word, font(size),
                    (WHITE if i == 0 else GREEN) + (255,))
    return layer

def scene_logo(t):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer, "RGBA")
    a = ease_out_back(seg(t, 11.0, 11.45), 1.6)
    if a <= 0: return layer
    size = int(250 * min(a, 1.07) * beat_pulse(t, BPM, .02))
    paste_rot(layer, LOGO.resize((size, size), Image.LANCZOS), W/2, 540, 0)
    text_center(d, W/2, 760, "Spotify", font(84), WHITE + (255,))
    text_center(d, W/2, 845, "Listen free", font(40, "xbold"), GREEN + (255,))
    return layer

def composite(base, layer, alpha):
    if alpha <= 0: return
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.split()[3].point(lambda v: int(v * alpha)))
    base.alpha_composite(layer)

def frame(t):
    img = bg(t)
    persistent(img, t, alpha=int(255 * (1 - 0.75 * ease_in_out_cubic(seg(t, 8.6, 9.2)))
                                     * (1 - ease_in_out_cubic(seg(t, 10.8, 11.25)))))
    # scene weights: overlap transitions with scale/motion already inside scenes
    w_stack = 1 - ease_in_out_cubic(seg(t, 2.0, 2.55))
    w_car = ease_in_out_cubic(seg(t, 2.0, 2.55)) * (1 - ease_in_out_cubic(seg(t, 5.3, 5.9)))
    w_np = ease_in_out_cubic(seg(t, 5.3, 5.9)) * (1 - ease_in_out_cubic(seg(t, 8.6, 9.2)))
    w_mos = ease_in_out_cubic(seg(t, 8.6, 9.2)) * (1 - ease_in_out_cubic(seg(t, 10.8, 11.25)))
    if w_stack > 0: composite(img, scene_stack(t), w_stack)
    if w_car > 0: composite(img, scene_carousel(t), w_car)
    if w_np > 0: composite(img, scene_now_playing(t), w_np)
    if w_mos > 0: composite(img, scene_mosaic(t), w_mos)
    if t > 10.8:  # final blackout under logo
        black = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * ease_in_out_cubic(seg(t, 10.8, 11.25)))))
        img.alpha_composite(black)
        composite(img, scene_logo(t), 1)
    # simulated camera push: gentle global zoom, resets per beat
    push = 1 + 0.045 * ease_in_out_cubic(seg(t, 0, 2.2)) \
             + 0.03 * math.sin(min(max((t - 5.5) / 3.3, 0), 1) * math.pi)
    if push > 1.001:
        nw, nh = int(W * push), int(H * push)
        img = img.resize((nw, nh), Image.LANCZOS).crop(
            ((nw - W)//2, (nh - H)//2, (nw - W)//2 + W, (nh - H)//2 + H))
    return add_grain(img.convert("RGB").convert("RGBA"), 6, seed=int(t * FPS)).convert("RGB")

def make_audio(path):
    sr = 44100; n = int(sr * DUR)
    x = np.zeros(n); beat = 60 / BPM
    def tone(f, start, dur, amp, kind="sine"):
        i0, i1 = int(start * sr), min(n, int((start + dur) * sr))
        if i0 >= n: return
        tt = np.arange(i1 - i0) / sr
        env = np.exp(-tt * (9 if kind == "pluck" else 5))
        wave_ = np.sin(2 * np.pi * f * tt) + (0.3 * np.sin(4 * np.pi * f * tt) if kind == "pluck" else 0)
        x[i0:i1] += amp * env * wave_
    for b in range(int(DUR / beat) + 1):
        t0 = b * beat
        tone(55, t0, .22, .85)                      # kick-ish low thump
        tone(150, t0, .08, .35)
        tone(6000, t0 + beat/2, .04, .10)           # hat tick
        bass = [110, 110, 130.8, 98][b % 4]
        tone(bass, t0, beat * .9, .34)
        notes = [440, 523.25, 659.25, 783.99, 659.25, 523.25]
        tone(notes[b % len(notes)], t0 + beat/2, .28, .20, "pluck")
    x *= np.linspace(1, 0.25, n) ** 0.3
    fade = int(sr * .6); x[-fade:] *= np.linspace(1, 0, fade)
    pcm = (np.clip(x, -1, 1) * 30000).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    here = os.path.dirname(os.path.abspath(__file__))
    if mode == "stills":
        out = os.path.join(here, "stills-v2"); os.makedirs(out, exist_ok=True)
        for t in [1.0, 4.0, 7.0, 10.0, 11.5]:
            frame(t).save(os.path.join(out, f"t{t}.png")); print("still", t)
    else:
        wav = os.path.join(here, "beat-v2.wav"); make_audio(wav)
        out = os.path.expanduser("~/workspace/your_files/spotify-ad-v2.mp4")
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
               "-c:v", "libx264", "-crf", "22", "-preset", "fast", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "160k", "-shortest", out]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            p.stdin.write(frame(i / FPS).tobytes())
            if i % 60 == 0: print("frame", i, flush=True)
        p.stdin.close(); p.wait(); print("done", out, p.returncode)
