"""Step 1.5 — Plan. THE fixed step, before every other step.

Order (user's rule):
  Title mode:  research -> script -> PLAN -> voice -> blender -> render -> combine
  Script mode: PLAN -> voice -> blender -> render -> combine
  (In title mode research is first, so Plan is second after the script
  exists. In script mode the user gives the script, so Plan is first.)

What Plan does:
  1. Fully understand the script (read script.json + research.json).
  2. Make a complete plan: the video format, and per scene what shows
     up, what moves, what the camera does.
  3. Real-world reference: a search query per scene. A human (or
     chotu) CHECKS the real photo / video frame first — shape, colour,
     proportions — before anything is built. The reference is visual
     guidance only. NEVER download a 3D model; everything is built in
     Blender from real shapes.
  4. Convert the reference into a Blender image, per scene, with the
     8 look steps from the Claude + Blender alley video
     (0 downloaded models, just Claude + Blender + custom skills):
       1 model, 2 base colour, 3 texture, 4 shading, 5 lighting,
       6 fog/atmosphere, 7 effects, 8 post-processing.

Runs OFFLINE by default — no API key needed. It builds the plan from
script.json alone (blender_objects / visual / camera / narration).
Set PLAN_USE_API=1 in .env to optionally enrich it with a model call
(prompts/plan_prompt.md); if that call fails, it falls back to the
offline plan instead of crashing.
"""
import json, os, sys
from pathlib import Path

# --- Per-object knowledge: real-world reference + Blender translation.
# Each object knows what it looks like in the real world, what to
# search to check it, and how it is built in Blender (materials.py /
# diorama.py in this project). Unknown objects fall back to a generic
# entry built from the script's own words — never invented from nothing.
OBJECTS = {
    "nail": {
        "reference_query": "hammering a nail into wood close up",
        "model": "thin polished-steel cylinder (radius 0.05), head disc, sticking out of a wood block",
        "base_colour": "polished steel grey, wood block warm brown",
        "texture": "wood grain (stretched Noise) on the block; smooth steel on the nail",
        "shading": "nail shiny (roughness 0.2, metallic 1.0); wood dull (roughness 0.8)",
        "props": ["wood block", "wood offcuts", "hammer"],
    },
    "steel pile": {
        "reference_query": "steel pile foundation construction site",
        "model": "tall galvanised-steel cylinder, radius 0.6, height 6, standing in firm earth",
        "base_colour": "blue-grey galvanised steel",
        "texture": "vertical streaks (stretched Noise) + faint rust specks",
        "shading": "semi-matte steel (roughness 0.5, metallic 0.9)",
        "props": ["dirt ground", "concrete pad", "stones", "scaffold"],
    },
    "ground": {
        "reference_query": "construction site dirt ground",
        "model": "wide dirt ground plane (20x20) with a concrete pad under the pile",
        "base_colour": "tan dirt, light-grey concrete pad",
        "texture": "dirt: two-scale Noise (large patches + fine grain) + scattered dirt clods; concrete: Voronoi cracks",
        "shading": "dirt dull (roughness 1.0); concrete dull (roughness 0.9)",
        "props": ["dirt clods", "stones", "grass tufts at the edge"],
    },
    "hammer": {
        "reference_query": "claw hammer held in hand",
        "model": "steel head box + wooden handle cylinder, keyed together",
        "base_colour": "galvanised steel head, wood handle",
        "texture": "wood grain on the handle; faint wear on the head",
        "shading": "head semi-shiny (roughness 0.4); handle dull",
        "props": ["wood block", "nail"],
    },
    "ram": {
        "reference_query": "diesel pile hammer ram anvil",
        "model": "heavy rusted-steel block (box) sliding between two guide rods, above the anvil",
        "base_colour": "rusted steel: dark steel with orange rust patches",
        "texture": "rust ramp (Noise -> ColorRamp steel to orange) + bump",
        "shading": "rough rust (roughness 0.8, metallic 0.6)",
        "props": ["anvil", "guide rods", "scaffold", "dust puffs"],
    },
    "anvil": {
        "reference_query": "pile driver anvil block steel",
        "model": "lighter-grey iron block under the ram, on top of the pile",
        "base_colour": "light grey iron (0.34), not near-black",
        "texture": "fine Noise wear, darker at the strike face",
        "shading": "matte iron (roughness 0.7, metallic 0.8)",
        "props": ["steel pile", "ram"],
    },
    "guide rods": {
        "reference_query": "pile driver guide rods vertical",
        "model": "two vertical galvanised-steel rods, radius 0.16, on either side of the ram",
        "base_colour": "blue-grey galvanised steel (dark enough to read against the sky)",
        "texture": "vertical streaks (stretched Noise)",
        "shading": "semi-matte (roughness 0.5, metallic 0.9)",
        "props": ["scaffold", "ram"],
    },
    "crane": {
        "reference_query": "construction crane lifting steel block",
        "model": "yellow scaffold / crane frame with crossbeam and diagonal brace, both ends connected",
        "base_colour": "safety yellow steel",
        "texture": "light wear Noise, darker at joints",
        "shading": "painted metal (roughness 0.6, metallic 0.3)",
        "props": ["cable", "winch", "steel pile"],
    },
    "car engine": {
        "reference_query": "car engine piston cylinder cutaway diagram",
        "model": "dark-iron cylinder cutaway, brass piston inside, spark plug on top",
        "base_colour": "dark iron bore, brass piston, white ceramic plug",
        "texture": "machined rings (fine Noise) on the piston; soot darkening in the bore",
        "shading": "piston shiny brass (roughness 0.3, metallic 1.0); bore dull dark iron",
        "props": ["fuel spray", "spark flash"],
    },
    "spark plug": {
        "reference_query": "car spark plug close up",
        "model": "small white ceramic cylinder with a steel tip, lifted out of the bore",
        "base_colour": "white ceramic, steel tip",
        "texture": "smooth ceramic, no texture",
        "shading": "ceramic glossy (roughness 0.3); tip shiny steel",
        "props": ["car engine cylinder"],
    },
    "diesel": {
        "reference_query": "diesel engine fuel injector compression ignition",
        "model": "injector nozzle at the top of the cylinder, diesel spray cone, glowing compressed air below",
        "base_colour": "steel nozzle, orange glow for the hot air",
        "texture": "spray as a translucent cone; glow as an emissive sphere",
        "shading": "nozzle shiny steel; glow emissive (strength 3)",
        "props": ["ram", "anvil", "guide rods"],
    },
}

# Setting queries per scene — what the real place looks like, so the
# surroundings are checked too, not just the hero object.
SETTING_QUERIES = {
    1: "carpenter hammering nail wood workshop",
    2: "pile driver crane construction site dropping weight",
    3: "diesel pile hammer construction site",
    4: "pile driver guide frame construction",
    5: "car engine cylinder cutaway animation",
    6: "diesel engine combustion chamber ignition",
    7: "pile driver working construction site wide shot",
}

# Scene-specific lighting / effects, on top of the default warm sun +
# cool fill. The alley video's step 5 is a street lamp + blue window;
# ours is sun + cool sky fill, with one scene light added per scene.
LIGHTING = {
    1: "warm sun + cool sky fill; soft shadow under the wood block",
    2: "warm sun + cool fill; crane shadow across the dirt",
    3: "warm sun + cool fill; impact flash (orange point light, 2 frames)",
    4: "warm sun + cool fill; rods catch a bright edge highlight",
    5: "dark cutaway: warm interior point light inside the bore + cool rim light; spark flash (white point light)",
    6: "warm sun + cool fill; growing orange glow light under the falling ram, ignition flash",
    7: "warm sun + cool fill, wide hero shot; title light — slightly brighter sun on the pile",
}
EFFECTS = {
    1: "hammer tap: tiny wood-chip dust puff per tap; pile growth has no flash, just scale",
    2: "impact flash + dust puff at the pile base on the drop; slow winch rise, no flash",
    3: "impact flash + dust puff on every blow; pile sinks a little per hit",
    4: "small dust puff per blow; figure steps sideways",
    5: "fuel spray cone + spark flash + piston push; hard cut to the hammer set",
    6: "air glow grows as the ram falls; ignition flash; ram blasts up",
    7: "flash + dust on each cycle; final wide shot, title on screen",
}


def _object_entry(name: str, title: str) -> dict:
    """Knowledge for one blender object, or a safe generic fallback."""
    info = OBJECTS.get(name.lower())
    if info:
        return info
    return {
        "reference_query": f"{name} {title} real photo",
        "model": f"simple Blender primitive shape for '{name}', built from the script's visual",
        "base_colour": "one flat colour per part — check the real reference first",
        "texture": "procedural Noise / Voronoi to match the real reference",
        "shading": "roughness / metalness set from the real reference (shiny metal vs dull surface)",
        "props": [],
    }


def _look(scene: dict, objects: list, title: str) -> dict:
    """The 8 look steps for one scene, from its objects + scene number."""
    n = scene["scene"]
    entries = [_object_entry(o, title) for o in objects]
    models = "; ".join(e["model"] for e in entries)
    colours = "; ".join(e["base_colour"] for e in entries)
    textures = "; ".join(e["texture"] for e in entries)
    shadings = "; ".join(e["shading"] for e in entries)
    return {
        "1_model": f"Real shapes, 0 downloaded models: {models}.",
        "2_base_colour": f"One flat colour per object: {colours}.",
        "3_texture": f"Procedural Noise / Voronoi in Blender (materials.py): {textures}.",
        "4_shading": f"Wet, shiny or dull per object: {shadings}.",
        "5_lighting": LIGHTING.get(n, "warm sun + cool sky fill"),
        "6_fog_atmosphere": (
            "Light dust haze over the dirt so the sun is visible; "
            "world sky blue, strength 0.6. In the dark cutaway (scene 5) "
            "the haze is inside the bore, not the sky."
        ),
        "7_effects": EFFECTS.get(n, "dust puff on impact"),
        "8_post_processing": (
            "Blender compositor: Glare on the impact/spark flash, "
            "ColorBalance for contrast; film grain via ffmpeg noise "
            "at combine time if the compositor pass is skipped."
        ),
    }


def build_plan_offline(script: dict, research: dict | None) -> dict:
    """Build the whole plan from script.json alone. No key needed."""
    title = script.get("title", "video")
    total = script.get("total_seconds") or sum(
        s.get("duration_sec", 0) for s in script.get("scenes", []))
    chain = ""
    if research:
        chain = research.get("basic_problem", "") or ""
    scenes = []
    for s in script["scenes"]:
        objects = list(s.get("blender_objects", []))
        # The script's blender_objects list is short — the real subject
        # of a scene is often in its visual / narration instead (scene 5
        # lists only ram + anvil, but it IS a car engine; scene 6 IS
        # diesel ignition). Enrich the objects from the script's own
        # words, so the reference and the look steps match the scene.
        text = f"{s.get('visual', '')} {s.get('narration', '')}".lower()
        for keyword, extra in [
            ("car engine", ["car engine", "spark plug"]),
            ("diesel", ["diesel"]),
            ("spark plug", ["spark plug"]),
        ]:
            if keyword in text:
                for o in extra:
                    if o not in objects:
                        objects.append(o)
        entries = [_object_entry(o, title) for o in objects]
        props = []
        for e in entries:
            for p in e["props"]:
                if p not in props and p not in objects:
                    props.append(p)
        shows_up = objects + props + ["dirt ground", "concrete pad",
                                       "small worker figure", "blue sky"]
        # De-duplicate, keep order; "ground" is the dirt ground plane.
        shows_up = list(dict.fromkeys(shows_up))
        if "dirt ground" in shows_up and "ground" in shows_up:
            shows_up.remove("ground")
        n = s["scene"]
        # Main reference: the scene's real subject, not just the first
        # object in the list.
        if "car engine" in text:
            main_query = OBJECTS["car engine"]["reference_query"]
        elif "diesel" in text and "inject" in text:
            main_query = OBJECTS["diesel"]["reference_query"]
        elif "spark plug" in text:
            main_query = OBJECTS["spark plug"]["reference_query"]
        elif entries:
            main_query = entries[0]["reference_query"]
        else:
            main_query = f"{title} real photo"
        scenes.append({
            "scene": n,
            "duration_sec": s.get("duration_sec"),
            "on_screen_text": s.get("on_screen_text", ""),
            "narration": s.get("narration", ""),
            "shows_up": shows_up,
            "moves": s.get("blender_animation", ""),
            "camera": s.get("camera", ""),
            "reference": {
                "query": main_query,
                "setting_query": SETTING_QUERIES.get(n, f"{title} construction site real photo"),
                "status": "unchecked",
                "note": (
                    "CHECK FIRST: look at a real photo / video frame for "
                    "this query and note shape, colour, proportions. "
                    "Visual guidance only — never download a 3D model. "
                    "Tick status to 'checked' in plan.json after checking."
                ),
            },
            "look": _look(s, objects, title),
        })
    return {
        "title": title,
        "total_seconds": total,
        "format": {
            "resolution": "720x720",
            "fps": 24,
            "engine": "Eevee",
            "style": "textured miniature diorama, warm sun, blue sky",
            "arc": chain or "ordinary object -> problem -> fix -> new problem -> final system in the title",
        },
        "scenes": scenes,
    }


def enrich_with_api(plan: dict, script: dict) -> dict:
    """Optional: ask the model to enrich the offline plan (PLAN_USE_API=1).
    Returns the API plan only if it is valid JSON with 7 scenes;
    otherwise returns the offline plan unchanged."""
    try:
        from api_client import chat
        prompt = Path("prompts/plan_prompt.md").read_text()
        text = chat(prompt, "Make the plan ONLY from this script.\n\n"
                    f"SCRIPT:\n{json.dumps(script, indent=2)}",
                    temperature=0.3).strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        data = json.loads(text)
        assert len(data["scenes"]) == 7, f"API plan has {len(data['scenes'])} scenes"
        for sc in data["scenes"]:
            assert len(sc["look"]) == 8, f"Scene {sc.get('scene')} look steps != 8"
        print("Plan enriched with the model (PLAN_USE_API=1).")
        return data
    except Exception as e:
        print(f"API plan enrichment failed ({e}) — using the offline plan.")
        return plan


def make_plan(slug: str) -> Path:
    proj = Path(f"projects/{slug}")
    script_path = proj / "script.json"
    if not script_path.exists():
        raise FileNotFoundError(
            f"{script_path} not found. Run research + script first "
            "(title mode), or give a script (script mode).")
    script = json.loads(script_path.read_text())
    research = None
    research_path = proj / "research.json"
    if research_path.exists():
        research = json.loads(research_path.read_text())
    plan = build_plan_offline(script, research)
    if os.getenv("PLAN_USE_API") == "1":
        plan = enrich_with_api(plan, script)
    # --- Validate: the plan must be complete, or it is not a plan.
    assert len(plan["scenes"]) == 7, f"Expected 7 scenes, got {len(plan['scenes'])}"
    for sc in plan["scenes"]:
        assert sc["shows_up"], f"Scene {sc['scene']} has nothing showing up"
        assert sc["reference"]["query"], f"Scene {sc['scene']} has no reference query"
        assert len(sc["look"]) == 8, f"Scene {sc['scene']} look steps != 8"
    (proj / "plan.json").write_text(json.dumps(plan, indent=2))
    lines = [f"# Plan — {plan['title']} — {plan['total_seconds']}s\n"]
    f = plan["format"]
    lines.append(f"**Format:** {f['resolution']}, {f['fps']} fps, {f['engine']}, {f['style']}\n")
    lines.append(f"**Arc:** {f['arc']}\n")
    lines.append("**Reference rule:** check the real photo / video frame first, "
                 "shape + colour + proportions. Visual guidance only — "
                 "never download a 3D model.\n")
    for sc in plan["scenes"]:
        lines.append(f"## Scene {sc['scene']} — {sc['duration_sec']}s — {sc['on_screen_text']}\n")
        lines.append(f"**Shows up:** {', '.join(sc['shows_up'])}\n")
        lines.append(f"**Moves:** {sc['moves']}\n**Camera:** {sc['camera']}\n")
        r = sc["reference"]
        lines.append(f"**Reference to check:** {r['query']} | setting: {r['setting_query']} "
                     f"(status: {r['status']})\n")
        for k, v in sc["look"].items():
            lines.append(f"- {k}: {v}")
        lines.append("")
    (proj / "plan.md").write_text("\n".join(lines))
    print(f"Plan saved: {proj / 'plan.json'} + plan.md (7 scenes, 8 look steps each)")
    print("CHECK plan.md before voice/render. Fix it now, not after rendering.")
    return proj / "plan.json"


if __name__ == "__main__":
    make_plan(sys.argv[1])
