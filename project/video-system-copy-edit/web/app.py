"""Front end for the video system — a simple web page, no terminal needed.

Run:
    pip install -r requirements.txt
    python web/app.py          (Windows: python web\\app.py)
Then open: http://localhost:5000

Flow on the page (same stops as pipeline.py, but with buttons):
  1. Type a title, click "Research" — shows the chain found.
  2. Check it, click "Make script" — shows the 7-scene script.
  3. Check it, click "Make plan" — the fixed Plan step: format, what
     shows up per scene, real-world reference to check, and the 8 look
     steps that turn the reference into a Blender image. Offline, no key.
  4. Check the plan, click "Make video" — voice + Blender + render +
     combine. This is the slow step. The page shows live progress.
     (If plan.json is missing, Make video runs the Plan step first —
     it never overwrites a plan you already checked.)
  5. Watch / download the final video from output/<slug>-final.mp4

Script mode: paste a script.json in the form, or upload it, and
start at step 3 — research and script are skipped.
"""
import json, subprocess, sys, threading
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_from_directory

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

app = Flask(__name__, template_folder="templates", static_folder="static")
JOBS = {}  # slug -> {"status": "...", "step": "...", "log": [...], "video": "..."}


def slugify(title: str) -> str:
    return "".join(c.lower() if c.isalnum() else "-" for c in title).strip("-") or "video"


def job_log_text(slug: str, limit: int = 6000) -> str:
    """Captured log for a job, newest tail only, as one string."""
    return "\n".join(JOBS.get(slug, {}).get("log", []))[-limit:]


def run_cmd(slug: str, args: list, step: str):
    # Bug fix: Research / Script never created a job record before
    # calling this, so JOBS[slug] raised KeyError on the first click.
    # Create it here so every step works, not just Make video.
    JOBS.setdefault(slug, {"status": "running", "step": "", "log": [], "video": None})
    JOBS[slug]["step"] = step
    JOBS[slug]["log"].append(f"$ python pipeline.py {' '.join(args)}")
    r = subprocess.run(
        [sys.executable, "pipeline.py", *args],
        cwd=ROOT, capture_output=True, text=True)
    if r.stdout:
        JOBS[slug]["log"].append(r.stdout[-4000:])
    if r.stderr:
        JOBS[slug]["log"].append("ERROR:\n" + r.stderr[-4000:])
    if r.returncode != 0:
        # Surface the real failure in the exception itself, so the
        # API error is never just "Step failed" with no detail.
        tail = (r.stderr or r.stdout or "").strip().splitlines()[-5:]
        detail = " | ".join(t.strip() for t in tail if t.strip())
        raise RuntimeError(
            f"Step '{step}' failed (exit code {r.returncode})."
            + (f" {detail}" if detail else " See the log below for details."))


def make_video_job(slug: str):
    try:
        JOBS[slug]["status"] = "running"
        # Plan is the fixed step before anything is built. Run it here
        # only if the user never made/checked one — never overwrite a
        # plan that was already checked (it may have hand edits).
        steps = []
        if not (ROOT / "projects" / slug / "plan.json").exists():
            steps.append(("plan", "plan"))
        steps += [("voice", "voice"), ("blender", "blender"),
                  ("render", "render"), ("combine", "combine")]
        for step, only in steps:
            run_cmd(slug, ["--slug", slug, "--only", only], step)
        JOBS[slug]["status"] = "done"
        JOBS[slug]["step"] = "done"
        JOBS[slug]["video"] = f"{slug}-final.mp4"
        JOBS[slug]["log"].append("Done! Final video ready below.")
    except Exception as e:
        JOBS[slug]["status"] = "error"
        JOBS[slug]["log"].append(str(e))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/research", methods=["POST"])
def research():
    data = request.get_json(force=True)
    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "Type a title first."}), 400
    slug = slugify(title)
    proj = ROOT / "projects" / slug
    proj.mkdir(parents=True, exist_ok=True)
    try:
        run_cmd(slug, ["--title", title, "--slug", slug, "--only", "research", "--yes"], "research")
    except Exception as e:
        # Include the captured log so the UI can show the real error.
        return jsonify({"error": str(e), "log": job_log_text(slug)}), 500
    try:
        research_json = json.loads((proj / "research.json").read_text())
    except Exception as e:
        return jsonify({"error": f"Research finished but research.json could not be read: {e}",
                        "log": job_log_text(slug)}), 500
    return jsonify({"slug": slug, "research": research_json})


@app.route("/api/script", methods=["POST"])
def script():
    data = request.get_json(force=True)
    slug = data.get("slug", "").strip()
    if not slug:
        return jsonify({"error": "Do research first."}), 400
    try:
        run_cmd(slug, ["--slug", slug, "--only", "script", "--yes"], "script")
    except Exception as e:
        return jsonify({"error": str(e), "log": job_log_text(slug)}), 500
    proj = ROOT / "projects" / slug
    try:
        script_json = json.loads((proj / "script.json").read_text())
        script_md = (proj / "script.md").read_text()
    except Exception as e:
        return jsonify({"error": f"Script finished but the output could not be read: {e}",
                        "log": job_log_text(slug)}), 500
    return jsonify({"slug": slug, "script": script_json, "script_md": script_md})


@app.route("/api/plan", methods=["POST"])
def plan():
    """The fixed Plan step: script -> plan (offline, no key needed)."""
    data = request.get_json(force=True)
    slug = data.get("slug", "").strip()
    if not slug:
        return jsonify({"error": "Do research + script first."}), 400
    proj = ROOT / "projects" / slug
    if not (proj / "script.json").exists():
        return jsonify({"error": "No script.json yet — make the script first."}), 400
    try:
        run_cmd(slug, ["--slug", slug, "--only", "plan", "--yes"], "plan")
    except Exception as e:
        return jsonify({"error": str(e), "log": job_log_text(slug)}), 500
    try:
        plan_json = json.loads((proj / "plan.json").read_text())
        plan_md = (proj / "plan.md").read_text()
    except Exception as e:
        return jsonify({"error": f"Plan finished but the output could not be read: {e}",
                        "log": job_log_text(slug)}), 500
    return jsonify({"slug": slug, "plan": plan_json, "plan_md": plan_md})


@app.route("/api/make-video", methods=["POST"])
def make_video():
    data = request.get_json(force=True)
    slug = data.get("slug", "").strip()
    if not slug:
        return jsonify({"error": "Do research + script first."}), 400
    JOBS[slug] = {"status": "running", "step": "voice", "log": [], "video": None}
    threading.Thread(target=make_video_job, args=(slug,), daemon=True).start()
    return jsonify({"slug": slug, "status": "running"})


@app.route("/api/status/<slug>")
def status(slug):
    job = JOBS.get(slug, {"status": "idle", "step": "", "log": [], "video": None})
    return jsonify(job)


@app.route("/output/<path:filename>")
def output_file(filename):
    return send_from_directory(ROOT / "output", filename)


if __name__ == "__main__":
    print("Open http://localhost:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)
