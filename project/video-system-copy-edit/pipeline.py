#!/usr/bin/env python3
"""pipeline.py — one command, end to end.

Title mode:
  python3 pipeline.py --title "Diesel Pile Hammer" --slug diesel-pile-hammer
  Order: research -> script -> PLAN -> voice -> blender -> render -> combine

Script mode (you already have script.json):
  python3 pipeline.py --script path/to/script.json --slug my-video
  Order: PLAN -> voice -> blender -> render -> combine
  (Plan is FIRST here — the user gives the script, so the first thing
  the system does is fully understand it and plan the video.)

One step only:
  python3 pipeline.py --slug diesel-pile-hammer --only plan
  --only = research | script | plan | voice | blender | render | combine

PLAN is the fixed step, before every step that builds anything.
It reads the script, makes a complete plan (format, per scene what
shows up / moves / camera), gives a real-world reference query per
scene to CHECK first, and converts the reference into Blender images
with the 8 look steps (model, base colour, texture, shading, lighting,
fog, effects, post-processing). Offline by default — no key needed.

The pipeline STOPS after research, after script, and after plan, so
you can check them. Render is slow — do not render a plan you have
not read. Pass --yes to skip the stops (only when you trust the plan).
"""
import argparse, json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "blender"))

def run(cmd):
    print(f"\n$ {' '.join(cmd)}")
    subprocess.run(cmd, check=True)

def ask(msg):
    if args.yes:
        return True
    return input(f"{msg} [y/N] ").strip().lower() == "y"

def main():
    global args
    p = argparse.ArgumentParser()
    p.add_argument("--title")
    p.add_argument("--slug", required=True)
    p.add_argument("--script", help="script.json for script mode")
    p.add_argument("--source-url", default="", help="video link for research")
    p.add_argument("--only", choices=["research", "script", "plan", "voice", "blender", "render", "combine"])
    p.add_argument("--yes", action="store_true", help="skip check stops")
    args = p.parse_args()

    proj = ROOT / "projects" / args.slug
    proj.mkdir(parents=True, exist_ok=True)

    # --- Script mode: copy the given script in, skip 0-1 ---
    if args.script:
        shutil.copy(args.script, proj / "script.json")
        print(f"Script mode: using {args.script}")

    # Plan is the fixed step: after script in title mode, first in script mode.
    steps = ["research", "script", "plan", "voice", "blender", "render", "combine"]
    if args.only:
        steps = [args.only]
    if args.script and "research" in steps:
        steps.remove("research")
        steps.remove("script")

    for step in steps:
        if step == "research":
            from research import research
            research(args.title or args.slug, args.slug, args.source_url)
            if not ask("Research looks right? Continue to script?"):
                print("Stopped. Fix projects/<slug>/research.json and re-run --only script")
                return
        elif step == "script":
            from script import make_script
            make_script(args.slug)
            if not ask("Script looks right? Continue to plan?"):
                print("Stopped. Fix projects/<slug>/script.json and re-run --only script")
                return
        elif step == "plan":
            from plan import make_plan
            make_plan(args.slug)
            if not ask("Plan looks right? Continue to voice?"):
                print("Stopped. Fix projects/<slug>/plan.json and re-run --only voice")
                return
        elif step == "voice":
            from voiceover import make_voice
            make_voice(args.slug)
        elif step == "blender":
            from build_scene import build
            build(args.slug)
        elif step == "render":
            from render import render
            render(args.slug)
        elif step == "combine":
            from combine import combine
            combine(args.slug)

    print(f"\nDone. Final video: output/{args.slug}-final.mp4")

if __name__ == "__main__":
    main()
