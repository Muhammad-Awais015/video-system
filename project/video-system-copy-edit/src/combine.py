"""Step 5 — Combine + captions.
ffmpeg: concat scene videos (or take ONE continuous video) -> add
voice-over timed per scene -> burn in captions (ASS subtitles).

Caption styles:
  centre  big yellow keyword in the middle (original style, kept)
  bottom  small white caption at the bottom, fully inside the frame
          (user override 2026-12-08: big centre captions block the
          view; bottom is the default for river v4 and future runs)

Inputs: projects/<slug>/video/scene-*.mp4 (or --video <file>),
        audio/scene-*.mp3 (or existing voice.mp3 with --reuse-voice),
        script.json (on_screen_text), timings.json
Output: output/<slug>-final.mp4 (or --out <name>)
"""
import argparse
import json
import subprocess
from pathlib import Path

STYLES = {
    # name -> (ASS style line, style name, output filename)
    "centre": (
        "Style: Keyword,Arial,64,&H00FFFF,&HFFFFFF,&H000000,&H000000,"
        "-1,0,0,0,100,100,0,0,1,3,0,8,10,10,280,1",
        "Keyword", "captions.ass"),
    # Bottom-centre (Alignment 2), 32px on 720x720, white bold,
    # black outline 2 + shadow 1, margins L/R 54 (max text width
    # 612 = 85% of frame), MarginV 40 (baseline ~40px above bottom).
    "bottom": (
        "Style: Caption,Arial,32,&HFFFFFF,&HFFFFFF,&H000000,&H80000000,"
        "-1,0,0,0,100,100,0,0,1,2,1,2,54,54,40,1",
        "Caption", "captions-bottom.ass"),
}


def _ass_file(proj: Path, script: dict, timings: list,
              style: str = "bottom") -> Path:
    style_line, style_name, filename = STYLES[style]
    lines = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 720",
        "PlayResY: 720",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, "
        "SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
        "MarginV, Encoding",
        style_line,
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, "
        "MarginV, Effect, Text",
    ]
    t = 0.0
    for s, tim in zip(script["scenes"], timings):
        start, end = t, t + tim["duration_sec"]

        def fmt(x):
            h, m = int(x // 3600), int((x % 3600) // 60)
            sec = x % 60
            return f"{h}:{m:02d}:{sec:05.2f}"

        text = s["on_screen_text"].replace("{", "").replace("}", "")
        if style == "bottom":
            text = r"{\fad(150,150)}" + text
        lines.append(
            f"Dialogue: 0,{fmt(start)},{fmt(end)},{style_name},,0,0,0,,"
            f"{text}")
        t = end
    p = proj / filename
    p.write_text("\n".join(lines))
    return p


def combine(slug: str, caption_style: str = "bottom",
            video_path=None, out_name=None,
            reuse_voice: bool = False) -> Path:
    proj = Path(f"projects/{slug}")
    script = json.loads((proj / "script.json").read_text())
    timings = json.loads((proj / "timings.json").read_text())
    ass = _ass_file(proj, script, timings, caption_style)
    total = sum(t["duration_sec"] for t in timings)

    # 1. silent video: one continuous file, or concat scene videos
    if video_path:
        silent = Path(video_path)
    else:
        concat = proj / "concat.txt"
        concat.write_text("".join(
            f"file '{(proj / 'video' / f'scene-{s['scene']:02d}.mp4').resolve()}'\n"
            for s in script["scenes"]))
        silent = proj / "silent.mp4"
        subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                        "-i", str(concat), "-c", "copy", str(silent)],
                       check=True)

    # 2. voice: reuse existing voice.mp3 untouched, or concat scenes
    voice = proj / "voice.mp3"
    if not (reuse_voice and voice.exists()):
        voice_list = proj / "voice.txt"
        voice_list.write_text("".join(
            f"file '{(proj / t['file']).resolve()}'\n" for t in timings))
        subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                        "-i", str(voice_list), "-c", "copy", str(voice)],
                       check=True)

    # 3. mux video + voice + captions; trim to the timed total so
    # mp3 padding does not decide the ending (no -shortest)
    out = Path("output") / (out_name or f"{slug}-final.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-i", str(silent), "-i", str(voice),
                    "-vf", f"ass={ass}", "-c:v", "libx264", "-crf", "24",
                    "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-t", f"{total:.2f}", "-movflags", "+faststart",
                    str(out)], check=True)
    print(f"Done: {out}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--captions", choices=sorted(STYLES),
                    default="bottom")
    ap.add_argument("--video", default=None,
                    help="one continuous silent video (skip concat)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--reuse-voice", action="store_true")
    args = ap.parse_args()
    combine(args.slug, caption_style=args.captions,
            video_path=args.video, out_name=args.out,
            reuse_voice=args.reuse_voice)
