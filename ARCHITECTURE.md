# Architecture

```
kdp-finder (research)          Hermes agents                 Local GPU
---------------------          -------------                 ---------
Amazon niche data   ──MCP──►   scout      finds niches
SQLite cache                   compliance veto (ROUGE/ORANGE/VERT)
Brave extension                director   scores /10, owns the book sheet
                               scribe     scenes, prompts, listing text
                               critic     QC every page, redo gates
                                        │
                                        ▼
                               ComfyUI (RTX 3070) ──► pages ──► critic QC
                                        │
Brain dashboard ◄── live state ─────────┘
(owner gates: niche, pilot style, cover, manual KDP upload)
```

Rules the system enforces:

- No written evidence = 0 points in niche scoring (see `examples/niche_scoring.py`).
- Pilot first: 4 pages, owner approves the style before the other 36.
- Critic alone judges images; the director cannot change QC thresholds.
- Rejected pages are redone (max 2 prompt repairs, then the scene is replaced).
- KDP upload is always manual by the owner, never automatic.
- The dashboard always shows the model each agent is actually running.
