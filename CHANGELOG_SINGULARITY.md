# J.A.R.V.I.S. NEXUS SINGULARITY v6.0 — Changelog

Built as an incremental upgrade of v5 (which already included v3 and v4), without removing old routes, UI screens or integrations.

## New screens

1. **Singularity Core:** cinematic boot animation, reactive holographic reactor, draggable spatial tiles, app topology map, virtual touch keyboard, ambiance controls, experimental WebXR gateway, customizable safe gesture mappings.
2. **Project Forge:** AI architecture planner, real starter-project generation, selected-file context, dry-run workflow simulator, SQLite schema and read-only query console, AI SQL suggestion, editable PowerPoint outline export, documentation generator, local Git status, flashcards and quizzes, shallow local search, download organizer with hash-checked undo.
3. **Aegis Command:** permission switches for v6 routes, read-only diagnostics, action journal, factual usage counts, one-frame camera/vision analysis, phone notes and remote review intent, validated JSON extensions, links to the existing rollback and session-stop systems.

## Backend and integrations

- `backend/nexus_singularity.py` — new bounded local-first services with safe-folder and approval controls.
- `backend/nexus_singularity_routes.py` — versioned FastAPI routes under `/nexus/singularity`, included from `backend/main.py`.
- `desktop/singularity-ui.js`, `desktop/singularity.css` — application interface, command widgets, WebXR experiment and visual effects.
- Extended `backend/nexus_phone.py` to include paired phone `GET /pending`, `POST /vote`, and `POST /note` while preserving separate desktop approval. Updated `desktop/nexus-ui.js` to honor user-defined gesture-to-navigation mappings.
- Added `python-pptx` to `requirements.txt`, one safe sample manifest, extension documentation, and v6 test suite.
- Version strings updated to 6.0.0 in Electron, startup scripts and the main UI.

## Explicit non-features

This release **does not** provide an unrestricted autonomous computer agent, continuously watched desktop/camera, arbitrary code sandbox, public internet phone pairing, live GitHub PR management, autonomous app construction, physical holograms, or a production-grade MR experience. See `FEATURE_MATRIX_SINGULARITY.md` for a point-by-point explanation.
