"""Step 4 — Render all scenes, headless.
Runs: blender --background --python projects/<slug>/blender/scene-01.py
for each scene. No Blender window. Eevee, 720x720, 24fps.
Blender path: BLENDER_PATH in .env (e.g. your Gen project path
C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe on Windows),
or `blender` on your PATH if BLENDER_PATH is empty.
If Blender is not installed: sudo apt install blender / brew install blender
"""
import os, subprocess, sys
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

def render(slug: str):
    blender = os.getenv("BLENDER_PATH", "") or "blender"
    proj = Path(f"projects/{slug}")
    (proj / "video").mkdir(parents=True, exist_ok=True)
    for scene_file in sorted((proj / "blender").glob("scene-*.py")):
        print(f"Rendering {scene_file.name} with {blender} ... (this is the slow step)")
        subprocess.run([blender, "--background", "--python", str(scene_file)], check=True)
    print(f"Videos in {proj / 'video'}")

if __name__ == "__main__":
    render(sys.argv[1])
