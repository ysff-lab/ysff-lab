# KDP AI Pipeline

Solo-built automated publishing pipeline for Amazon KDP coloring books, running locally in Morocco.

## Screenshots

![Brain control room](images/brain-control-room.png)

Sample pages generated locally and passed by QC:

![Moth page](images/page-moth.png)
![Hamster page](images/page-hamster.png)

See [ARCHITECTURE.md](ARCHITECTURE.md) and [examples/niche_scoring.py](examples/niche_scoring.py).

## What it does
- Niche research: kdp-finder, a custom Amazon market-research tool (Python engine, Brave extension, SQLite) that scores coloring-book niches by demand, competition and feasibility.
- Multi-agent production (Hermes): director, scout, scribe, compliance and critic agents plan each book, write scenes and prompts, and enforce quality gates.
- Local GPU generation: ComfyUI on an RTX 3070 generates bold-and-easy line-art pages; every page passes automated + vision-model QC, rejects are redone.
- Brain dashboard: one-page control room showing every agent, the model it is actually running, production progress and approval gates.
- Also built: lkwamanji, a Discord music bot (YouTube playback + soundboard) used daily by a community server.

## Tools

`tools/page_qc.py` — quality gate for line-art pages: checks resolution, white background, grey shading, ink coverage and border cropping before vision-model QC.

```bash
pip install pillow
python tools/page_qc.py images/page-moth.png images/page-hamster.png
```

MIT licensed — see [LICENSE](LICENSE).

## Stack
Python, FastAPI, SQLite, ComfyUI, local LLMs + API models, Discord.py

## Status
First gothic bold-and-easy coloring book in production (40 pages, strict QC). Source code is private for now; this page documents the project.
