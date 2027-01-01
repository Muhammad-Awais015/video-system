#!/usr/bin/env python3
"""New original music for beige Ultraboost v5 (not reused from dark ad,
not the v3 beige track): warm F-major, 102 BPM, stereo.
Pad chords (F-Dm-Bb-C) + plucked melody + bass + kick/hat/clap,
section intensity follows the picture, SFX matched to animation:
reveal whoosh 1.2s, label pops 18.6/19.1/19.6s, reassemble whoosh
21.7s, assembled thud 23.0s, CTA pop 28.05s.
"""
import os, wave
import numpy as np

SR = 44100
DUR = 30.0
N = int(SR * DUR)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio_v5.wav")
rng = np.random.default_rng(20261213)
mix = np.zeros((N, 2), np.float64)

def mf(midi): return 440.0 * 2 ** ((midi - 69) / 12)

def add(sig, t0, gain=1.0, pan=0.0):
    i0 = int(t0 * SR)
    if i0 >= N: return
    sig = sig[:N - i0] * gain
    l = np.sqrt((1 - pan) / 2) * np.sqrt(2)
    r = np.sqrt((1 + pan) / 2) * np.sqrt(2)
    mix[i0:i0 + len(sig), 0] += sig * l
    mix[i0:i0 + len(sig), 1] += sig * r

def tone(freq, dur, harmonics=(1, .45, .2, .08), decay=3.0, attack=0.008):
    t = np.arange(int(dur * SR)) / SR
    sig = sum(a * np.sin(2 * np.pi * freq * (i + 1) * t) for i, a in enumerate(harmonics))
    env = np.exp(-decay * t) * np.minimum(1, t / attack)
    return sig * env / sum(harmonics)

def pad_note(freq, dur, detune=0.0015):
    t = np.arange(int(dur * SR)) / SR
    sig = (np.sin(2 * np.pi * freq * (1 - detune) * t)
           + 0.7 * np.sin(2 * np.pi * freq * (1 + detune) * t)
           + 0.28 * np.sin(2 * np.pi * freq * 2 * t)
           + 0.10 * np.sin(2 * np.pi * freq * 3 * t))
    env = np.minimum(1, t / 0.45) * np.minimum(1, (dur - t) / 0.45)
    env *= 0.92 + 0.08 * np.sin(2 * np.pi * 0.22 * t)
    return sig * env / 2.1

def kick(dur=0.28):
    t = np.arange(int(dur * SR)) / SR
    f = 118 * np.exp(-9 * t) + 42
    ph = np.cumsum(f) / SR * 2 * np.pi
    return np.sin(ph) * np.exp(-11 * t)

def noise(dur, hp=False):
    x = rng.normal(0, 1, int(dur * SR))
    if hp: x = np.diff(np.concatenate([[0], x]))
    # gentle lowpass by cumulative smoothing for body
    return x

def hat(dur=0.05, open_=False):
    x = noise(0.22 if open_ else dur, hp=True)
    t = np.arange(len(x)) / SR
    return x * np.exp(-(28 if open_ else 85) * t) * 0.5

def clap():
    x = noise(0.24, hp=True)
    t = np.arange(len(x)) / SR
    env = np.exp(-16 * t) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 42 * t)))
    body = np.sin(2 * np.pi * 185 * t) * np.exp(-22 * t) * 0.35
    return x * env * 0.55 + body

def whoosh(dur=0.7, rising=True):
    x = noise(dur)
    # moving-average lowpass with widening/narrowing window = sweep feel
    out = np.zeros_like(x)
    for i in range(len(x)):
        frac = i / len(x)
        w = int(8 + (90 if rising else 8) * (frac if rising else 1 - frac))
        out[i] = x[max(0, i - w):i + 1].mean()
    t = np.arange(len(x)) / SR
    env = np.sin(np.pi * np.minimum(1, t / dur)) ** 1.5
    return out * env * 3.2

def pop(freq0=620):
    t = np.arange(int(0.16 * SR)) / SR
    f = freq0 * np.exp(-14 * t) + 180
    ph = np.cumsum(f) / SR * 2 * np.pi
    return np.sin(ph) * np.exp(-26 * t)

# F major progression: F, Dm, Bb, C  (midi roots / chord tones)
CHORDS = [
    (41, [53, 57, 60, 64]),   # F  F A C E
    (38, [50, 53, 57, 60]),   # Dm D F A C
    (46, [58, 62, 65, 69]),   # Bb Bb D F A
    (48, [60, 64, 67, 71]),   # C  C E G B
]
BPM = 102
BEAT = 60 / BPM
BAR = BEAT * 4
# pluck melody (midi, beat-in-bar) - warm pentatonic phrases, varied per bar
MELODY = [
    [(69, 0), (72, 1), (74, 2), (72, 3)],
    [(74, 0), (72, 1.5), (69, 2), (65, 3)],
    [(70, 0), (74, 1), (77, 2), (74, 3)],
    [(76, 0), (72, 1), (74, 2.5), (79, 3)],
    [(77, 0), (74, 1), (72, 2), (69, 3)],
    [(69, 0), (74, 1.5), (77, 2), (74, 3.5)],
]

def section_gain(t):
    if t < 1.2: return 0.45
    if t < 3.4: return 0.45 + 0.55 * (t - 1.2) / 2.2
    if t < 15.0: return 1.0
    if t < 16.3: return 0.62          # assembled hold: breathe
    if t < 21.6: return 0.78          # dismantle
    if t < 23.5: return 0.95          # reassemble
    if t < 27.0: return 1.0
    return 0.9

bar = 0
while bar * BAR < DUR:
    t0 = bar * BAR
    root, tones = CHORDS[bar % 4]
    g = section_gain(t0 + 0.1)
    # pad
    for j, m in enumerate(tones):
        add(pad_note(mf(m), BAR + 0.3), t0, gain=0.16 * g, pan=-0.35 + 0.23 * j)
    # bass: root pattern, octave lift late in bar
    for beat, lift in [(0, 0), (1.5, 0), (2, 0), (3.5, 12)]:
        tt = t0 + beat * BEAT
        if tt < DUR:
            add(tone(mf(root + 12 + lift), 0.5, (1, .35, .12), decay=5.5),
                tt, gain=0.42 * section_gain(tt), pan=0)
    # drums (sparse before reveal)
    for beat in range(4):
        tt = t0 + beat * BEAT
        if tt >= DUR: continue
        gg = section_gain(tt)
        if tt >= 1.2 and beat in (0, 2):
            add(kick(), tt, gain=0.85 * gg)
        if tt >= 3.4 and beat in (1, 3):
            add(clap(), tt, gain=0.5 * gg, pan=0.08)
        if tt >= 1.2:
            add(hat(open_=(beat == 3)), tt + BEAT / 2, gain=0.20 * gg, pan=-0.25)
            add(hat(), tt + BEAT * 0.25, gain=0.07 * gg, pan=0.3)
            add(hat(), tt + BEAT * 0.75, gain=0.07 * gg, pan=0.3)
    # melody from reveal onward; softer during dismantle
    if t0 >= 1.2:
        for m, beat in MELODY[bar % len(MELODY)]:
            tt = t0 + beat * BEAT
            if tt < 27.0:
                add(tone(mf(m), 0.85, (1, .5, .22, .09, .04), decay=3.6),
                    tt, gain=0.34 * section_gain(tt), pan=0.18)
                add(tone(mf(m), 0.85, (1, .5, .22, .09, .04), decay=3.6),
                    tt + 0.012, gain=0.12 * section_gain(tt), pan=-0.3)  # stereo echo
    bar += 1

# final resolve chord at outro button
for j, m in enumerate([53, 57, 60, 65, 69]):
    add(pad_note(mf(m), 2.1), 28.05, gain=0.15, pan=-0.3 + 0.15 * j)
add(tone(mf(77), 1.6, decay=2.2), 28.05, gain=0.30, pan=0.15)

# animation-matched SFX
add(whoosh(0.8, True), 1.05, gain=0.55)          # reveal
add(whoosh(0.55, True), 14.85, gain=0.35)        # into dismantle
for tt, f in [(18.6, 660), (19.1, 590), (19.6, 520)]:
    add(pop(f), tt, gain=0.5, pan=-0.2)          # label pops
add(whoosh(0.75, False), 21.65, gain=0.6)        # reassemble
add(kick(0.4), 23.0, gain=0.9)                   # assembled thud
add(whoosh(0.6, True), 23.35, gain=0.45)         # hero punch
add(pop(740), 28.05, gain=0.65)                  # CTA button

# end fade + normalize
fade = int(0.7 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix = np.tanh(mix * 1.0) * 0.9   # soft compression for loudness
peak = np.abs(mix).max()
mix *= 0.80 / peak
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
rms = float(np.sqrt((mix ** 2).mean()))
print("wrote", OUT, "peak", round(float(np.abs(mix).max()), 3), "rms", round(rms, 4))
for s in range(0, 30, 5):
    seg = mix[s * SR:(s + 5) * SR]
    print(s, round(float(np.sqrt((seg ** 2).mean())), 3))
