"""Step 2 — Voice-over.
One mp3 per scene with edge-tts (free, no key), then measure the
REAL length of each file with ffprobe. Blender scene length must
follow the voice length, not a guess.

Output: projects/<slug>/audio/scene-01.mp3 ... + timings.json
timings.json: [{"scene": 1, "duration_sec": 12.4, "file": "audio/scene-01.mp3"}]
"""
import asyncio, json, os, ssl, subprocess, sys
from pathlib import Path
import edge_tts

# edge-tts hardcodes the certifi CA bundle and takes no proxy by
# default. That breaks it behind a corporate / egress proxy, whose
# CA is in SSL_CERT_FILE (e.g. /run/hatch/egress-tls/ca-bundle.pem
# on this machine) — the error is "certificate verify failed:
# self-signed certificate in certificate chain", or, without a
# proxy, "SSL: WRONG_VERSION_NUMBER". Fix both, harmlessly:
# - if SSL_CERT_FILE is set, rebuild edge-tts's SSL context from
#   that bundle (plus certifi, so public CAs still work);
# - if https_proxy / HTTPS_PROXY is set, pass it to edge-tts.
# On a normal home network (no proxy env vars) nothing changes.
try:
    import certifi
    _ca_files = [p for p in [os.environ.get("SSL_CERT_FILE"), certifi.where()] if p and Path(p).exists()]
    if _ca_files:
        _ctx = ssl.create_default_context()
        for _ca in _ca_files:
            _ctx.load_verify_locations(cafile=_ca)
        # Communicate imported SSL_CTX by value (from .network import
        # SSL_CTX), so patch BOTH modules or the patch has no effect.
        edge_tts.network.SSL_CTX = _ctx
        try:
            edge_tts.communicate.SSL_CTX = _ctx
        except Exception:
            pass
except Exception:
    pass  # fall back to edge-tts defaults
_PROXY = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY") or os.environ.get("http_proxy")

async def _speak(text: str, out: Path, voice: str):
    await edge_tts.Communicate(text, voice, proxy=_PROXY).save(str(out))

def _speak_piper(text: str, out: Path):
    """Local fallback TTS (Piper, free, offline after the voice model
    is downloaded). Used only when TTS_ENGINE=piper in .env.
    Why it exists: edge-tts needs a WebSocket to Microsoft, which
    some proxy / corporate networks block (here: WSS handshake 101
    through the egress proxy). On a normal home network edge-tts
    is the default and this is never used.
    Setup: pip install piper-tts, then download a voice, e.g.
    en_US-lessac-medium.onnx from rhasspy/piper-voices on
    HuggingFace, and set PIPER_MODEL=/path/to/model.onnx in .env.
    """
    model = os.environ.get("PIPER_MODEL")
    if not model or not Path(model).exists():
        raise RuntimeError("TTS_ENGINE=piper but PIPER_MODEL is not set or the .onnx file does not exist.")
    wav = out.with_suffix(".wav")
    # Use the piper CLI (stable across piper 1.x/2.x API renames)
    # instead of the Python class, whose name changed between versions.
    subprocess.run(
        [sys.executable, "-m", "piper", "--model", model,
         "--output_file", str(wav)],
        input=text.encode(), check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav),
                    "-codec:a", "libmp3lame", "-q:a", "4", str(out)], check=True)
    wav.unlink(missing_ok=True)

def duration_sec(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True)
    return round(float(r.stdout.strip()), 2)

def make_voice(slug: str, voice: str = "en-US-GuyNeural") -> Path:
    import os
    voice = os.getenv("TTS_VOICE", voice)
    proj = Path(f"projects/{slug}")
    script = json.loads((proj / "script.json").read_text())
    audio_dir = proj / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    timings = []
    engine = os.getenv("TTS_ENGINE", "edge").lower()
    print(f"Voice engine: {engine} (voice: {voice})")
    for s in script["scenes"]:
        out = audio_dir / f"scene-{s['scene']:02d}.mp3"
        if engine == "piper":
            _speak_piper(s["narration"], out)
        else:
            asyncio.run(_speak(s["narration"], out, voice))
        d = duration_sec(out)
        timings.append({"scene": s["scene"], "duration_sec": d, "file": f"audio/scene-{s['scene']:02d}.mp3"})
        print(f"Scene {s['scene']}: {d}s — {out}")
    (proj / "timings.json").write_text(json.dumps(timings, indent=2))
    total = sum(t["duration_sec"] for t in timings)
    print(f"Total voice: {total}s. Use timings.json for Blender frame counts.")
    return proj / "timings.json"

if __name__ == "__main__":
    make_voice(sys.argv[1])
