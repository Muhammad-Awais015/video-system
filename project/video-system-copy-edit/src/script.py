"""Step 1 — Script.
Calls the model with prompts/system_prompt.md + research.json.
Provider is set in .env with PROVIDER=openrouter | ollama | meta.
OpenRouter (default): your OPENROUTER_API_KEY, free :free model by default.
Ollama: free local, no key. Meta: paid Muse Wonder.
Returns STRICT JSON: 7 scenes, ~85 sec, narration + on-screen keywords
+ visual + camera + blender_objects + blender_animation per scene.
The model must use ONLY the research. No invented facts.
"""
import json, sys
from pathlib import Path
from api_client import chat, get_model, is_free, provider

def load_system_prompt() -> str:
    return Path("prompts/system_prompt.md").read_text()

def make_script(slug: str) -> Path:
    proj = Path(f"projects/{slug}")
    research = json.loads((proj / "research.json").read_text())
    print(f"Script model: {get_model()} via {provider()} ({'free' if is_free() else 'paid'})")
    text = chat(
        load_system_prompt(),
        "Write the script ONLY from this research. "
        "Do not add any fact, step, or chain that is not in it.\n\n"
        f"RESEARCH:\n{json.dumps(research, indent=2)}",
        temperature=0.7,
    ).strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    data = json.loads(text)
    assert len(data["scenes"]) == 7, f"Expected 7 scenes, got {len(data['scenes'])}"
    total = sum(s["duration_sec"] for s in data["scenes"])
    assert 75 <= total <= 95, f"Total {total}s is outside 75-95s"
    (proj / "script.json").write_text(json.dumps(data, indent=2))
    lines = [f"# {data['title']} — {total}s\n"]
    for s in data["scenes"]:
        lines.append(f"## Scene {s['scene']} — {s['duration_sec']}s — {s['on_screen_text']}\n")
        lines.append(f"**Narration:** {s['narration']}\n")
        lines.append(f"**Visual:** {s['visual']}\n**Camera:** {s['camera']}\n")
    (proj / "script.md").write_text("\n".join(lines))
    print(f"Script saved: {proj / 'script.json'} ({total}s, 7 scenes)")
    print("READ script.md before voice/render. Fix it now, not after rendering.")
    if is_free():
        print("Free model used — check it extra carefully for invented steps.")
    return proj / "script.json"

if __name__ == "__main__":
    make_script(sys.argv[1])
