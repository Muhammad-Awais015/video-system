"""Original synth music/fizz per template. Usage: python3 make_audio_templates.py"""
import math, random, wave, struct, os
OUT = os.path.dirname(os.path.abspath(__file__))
def make(name, dur, bpm, bass_notes, arp, kick_amp, fizz_spots, seed):
    random.seed(seed); sr = 48000; n = int(sr * dur); out = [0.0] * n
    bps = bpm / 60.0
    for i in range(n):
        t = i / sr; beat = t * bps; bt = beat - math.floor(beat); s = 0.0
        if bt < 0.18:
            s += kick_amp * math.sin(2 * math.pi * (58 - 30 * bt) * t) * math.exp(-bt * 16)
        ht = (beat + 0.5) - math.floor(beat + 0.5)
        if ht < 0.05:
            s += 0.09 * random.uniform(-1, 1) * math.exp(-ht * 70)
        bar = int(t // (4 / bps)) % len(bass_notes); f = bass_notes[bar]
        s += 0.15 * math.sin(2 * math.pi * f * t) + 0.05 * math.sin(2 * math.pi * f * 2 * t)
        step = int(t * bps * 2); af = arp[step % len(arp)]; st = t * bps * 2 - step
        s += 0.04 * math.sin(2 * math.pi * af * t) * math.exp(-st * 5)
        out[i] = s
    for start, length, amp in fizz_spots:
        prev = 0.0
        for i in range(int(start * sr), min(n, int((start + length) * sr))):
            t = (i / sr - start) / length
            env = max(0.0, math.sin(math.pi * min(t, 1))) ** 1.5
            white = random.uniform(-1, 1); prev = 0.72 * prev + 0.28 * white
            out[i] += amp * env * (white - prev) * 1.6
    peak = max(abs(x) for x in out) or 1
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        for i, x in enumerate(out):
            t = i / sr; env = min(1, t / 0.4, (dur - t) / 0.8)
            w.writeframes(struct.pack('<h', int(max(-0.92, min(0.92, x / peak * 0.85 * env)) * 32767)))
    print(name, dur, bpm)
make('audio_t1.wav', 12.0, 100, [65.41, 65.41, 87.31, 98.0],
     [523.25, 659.25, 783.99, 659.25], 0.5, [(0.4, 1.6, .18), (6.0, 2.0, .14), (9.4, 2.0, .18)], 11)
make('audio_t2.wav', 10.0, 132, [73.42, 73.42, 110.0, 98.0],
     [587.33, 739.99, 880.0, 739.99], 0.62, [(0.2, 2.4, .22), (3.0, 2.6, .2), (7.0, 2.2, .2)], 22)
make('audio_t3.wav', 10.0, 120, [65.41, 98.0, 87.31, 98.0],
     [523.25, 523.25, 783.99, 1046.5], 0.66, [(0.3, 1.2, .16), (8.0, 1.6, .2)], 33)
