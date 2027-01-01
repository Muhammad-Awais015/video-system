"""Step 0 — Research.
Paid mode: Responses API with the built-in web_search tool.
Free mode: free DuckDuckGo search in code (with a Wikipedia fallback
when DuckDuckGo blocks the request), then the local model
turns the results into research.json. No key, no payment.
If the search comes back empty, research stops instead of guessing.
It CAN search the web. It CANNOT watch a YouTube video like chotu can.

Best practice: get research.json from chotu first (he watches the
video and verifies the chain). Use this file only when you have no
chotu research, and ALWAYS check its chain by hand before Step 1.

Output: projects/<slug>/research.json
"""
import json, sys, urllib.parse, urllib.request
from pathlib import Path
from api_client import get_client, get_model, provider, chat

RESEARCH_INSTRUCTION = """Research this video topic and return STRICT JSON only.
Find the REAL evolution, step by step. Do not invent history.
Start with the most basic problem. How was it first fixed?
What NEW problem did that fix create? How was that fixed?
Repeat until you reach the final system in the title, still used today.
Each fix must create the next problem.
Also find: the ordinary object to open with, 2-4 hard facts with numbers,
and how the story ends. Return JSON with keys:
title, basic_problem, chain, facts, opening, ending.
chain is a list of {step, problem, fix, new_problem, result}.
"""

def _free_web_search(query: str) -> str:
    # Free, no key: DuckDuckGo HTML search, top results only.
    # DuckDuckGo often answers a script with a bot challenge and no
    # results, so if it comes back empty, fall back to Wikipedia
    # (free API, no key, no challenge) instead of feeding the model
    # nothing — an empty search is how invented chains happen.
    try:
        url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
        import re
        texts = re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', html, re.S)
        clean = [re.sub(r"<[^>]+>", "", t).strip() for t in texts[:8]]
        out = "\n".join(f"- {t}" for t in clean if t)
        if out:
            return out
    except Exception as e:
        print(f"DuckDuckGo search failed ({e}), trying Wikipedia instead.")
    return _wikipedia_search(query)


def _wikipedia_search(query: str) -> str:
    # Free Wikipedia API: search, then take the intro of the top pages.
    import re
    api = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query", "list": "search", "srsearch": query,
        "srlimit": 5, "format": "json",
    }
    req = urllib.request.Request(
        api + "?" + urllib.parse.urlencode(params),
        headers={"User-Agent": "video-system/1.0 (free research)"})
    data = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
    titles = [r["title"] for r in data.get("query", {}).get("search", [])]
    lines = []
    for title in titles[:3]:
        p2 = {"action": "query", "prop": "extracts", "exintro": 1,
              "explaintext": 1, "titles": title, "format": "json"}
        req2 = urllib.request.Request(
            api + "?" + urllib.parse.urlencode(p2),
            headers={"User-Agent": "video-system/1.0 (free research)"})
        d2 = json.loads(urllib.request.urlopen(req2, timeout=20).read().decode("utf-8"))
        for page in d2.get("query", {}).get("pages", {}).values():
            text = (page.get("extract") or "").strip()
            if text:
                lines.append(f"- {title}: {text[:600]}")
    return "\n".join(lines)

def research(title: str, slug: str, source_url: str = "") -> Path:
    q = f"{RESEARCH_INSTRUCTION}\n\nTopic: {title}"
    if source_url:
        q += f"\nSource video / link: {source_url}"
    if provider() != "meta":
        # OpenRouter and Ollama have no built-in web search, so do the
        # free web search in code first, then give the results to the model.
        print(f"Research via {provider()}: free web search + model")
        search_text = _free_web_search(f"{title} history how it works invention")
        if not search_text.strip():
            raise RuntimeError(
                "Free research found nothing on the web for this title. "
                "Do not let the model guess — get research.json from chotu "
                "in Muse first, or try a different title spelling.")
        text = chat("You are a careful researcher. Return STRICT JSON only.",
                    q + f"\n\nWEB SEARCH RESULTS (use these, do not invent):\n{search_text}")
    else:
        client = get_client()
        resp = client.responses.create(
            model=get_model(), input=q, tools=[{"type": "web_search"}])
        text = ""
        for item in resp.output:
            if item.type == "message":
                for part in item.content:
                    if part.type == "output_text":
                        text += part.text
    if text.strip().startswith("```"):
        text = text.strip().split("\n", 1)[1].rsplit("```", 1)[0].strip()
    data = json.loads(text)
    out = Path(f"projects/{slug}/research.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2))
    print(f"Research saved: {out}")
    print("CHECK IT BY HAND before running --only script. A wrong chain = a wrong video.")
    return out

if __name__ == "__main__":
    research(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
