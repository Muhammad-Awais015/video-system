# Spotify app ad — first test (mockup, not official)
Date: 2026-12-08. User: try yourself first, reference video comes after.
Rules: marked style — Blender only, one continuous clip, gentle camera zoom to subject in context, clean small text, plan first, stills before full render.

## Reasoning
- App ad = one product (the phone/app), so no story chain needed. Premium comes from: dark studio, one green accent, glossy phone, emissive screen UI, slow confident camera, beat-synced motion. Avoid clutter and cheap rainbow colours; album cards give colour pops only.
- Vertical 720x1280, 24fps, 16s (384 frames): app-ad format, short enough to render fast.
- No downloaded assets / no copyrighted music: UI, logo mark (green disc + 3 arcs), cards all built in Blender; original synth beat made in Python.

## Beats (one camera, no cuts)
1. 0-3s  Close on Spotify logo/screen top, gentle pull-back begins. Cards float in.
2. 3-7s  Orbit a little left, full phone in context, equalizer bars pulse to beat, "Music for everyone" fades in below phone.
3. 7-11s Push in a little to play button / progress bar (still showing screen context), play button pulses, progress fills.
4. 11-16s Pull back + orbit right to hero shot: phone centre, floating album cards, green rings/particles, end text "Listen free".

## Look steps
Model: rounded phone, screen, UI cards/discs/text, floating cards, rings, eq bars. Base colour: black/grey + Spotify green #1ED760. Texture: glossy frame, emissive screen. Shading: principled + emission, Eevee bloom. Lighting: white key, green rim lights L/R, dark backdrop. Effects: glow particles, pulsing rings/eq. Post: AgX, slight exposure lift; ffmpeg encode crf 18.

## Audio
Original 120 BPM synth loop (kick/hat/bass/pluck), 16s, fade out. Music only, no voice, no Spotify songs.

## Check before full render
Stills at logo close-up, mid orbit, play-button push-in, hero end. Fix: text readable/not mirrored, phone not cropped badly, logo clear, not too dark, cards in frame in hero.
