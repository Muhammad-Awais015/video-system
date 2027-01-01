# FREE MODE — no API key, no payment, 100% free
### Use a local model on your own computer instead of the paid Meta API

Everything else in this project is already free:
Blender = free, ffmpeg = free, edge-tts voice = free,
VSCode = free, Python = free.
The ONLY paid part was the Meta Model API for the script.
This file makes that part free too.

## What changes?
Instead of calling Muse Wonder on the internet, your computer runs
a small free model itself, with Ollama. No key, no account, no internet
needed after the first download. It is slower and a bit weaker than
Muse Wonder, so you MUST check its script more carefully — but it
follows the same system prompt and the same research file, so the
pattern stays the same.

## Setup — 3 commands

```bash
# 1. Install Ollama (free, from https://ollama.com)
#    Windows / Mac: download the installer from ollama.com
#    Linux: curl -fsSL https://ollama.com/install.sh | sh

# 2. Download a free model (one time, ~5 GB)
ollama pull qwen2.5:7b-instruct
#    If your computer is weak, use the smaller one instead:
#    ollama pull qwen2.5:3b-instruct

# 3. Tell the project to use free mode
cp .env.example .env
#    in .env set: FREE_MODE=1
#    (no MODEL_API_KEY needed)
```

## Run — same commands as before

```bash
python3 pipeline.py --title "Diesel Pile Hammer" --slug diesel-pile-hammer
python3 pipeline.py --script examples/diesel-pile-hammer/script.json --slug diesel-pile-hammer
```

Free mode is on when `FREE_MODE=1` in `.env`.
Paid mode is on when `FREE_MODE=0` (or not set) and `MODEL_API_KEY` is set.

## Free research, too
Paid research used the Responses API web_search tool, which costs per search.
Free research does this instead:
- Best + free: ask chotu in Muse for `research.json` (he watches the video).
  That costs you nothing extra in this project.
- Automatic + free: `src/research.py` in free mode does a free
  DuckDuckGo search in your code, then gives those results to the
  local model. It cannot watch YouTube — check its chain by hand.

## Honest trade-off
| | Paid (Muse Wonder) | Free (Ollama local) |
|---|---|---|
| Cost | a few cents per script | $0 |
| Script quality | best, follows pattern well | good, but check it — it may rush to the title or invent a step |
| Speed | fast | slower, depends on your computer |
| Internet / key | needs key + internet | no key, works offline after download |
| Research | web_search tool | chotu, or free DuckDuckGo search |

Tip: use free mode to learn and test, and use chotu here for the
research + a final script check. That combination is free and still
gives you the correct chain, which is the part that matters most.
