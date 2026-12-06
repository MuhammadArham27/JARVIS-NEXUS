# Changelog — HORIZON 13.0

- Retained ECLIPSE v12 modules, desktop assets and earlier version screens.
- Added `backend/nexus_horizon.py` with local briefing, prioritization, media metadata/clips, offline audio captions, multi-format document comparison, ICS export, email drafts, learning records, deterministic content outlines, HTTPS change checks, encrypted offline handoff, bounded storage scan, basic accessibility review, performance sampling, model evaluation, recovery drill, JSON skills scan, network metadata, and installation preflight.
- Registered 28+ HORIZON `/nexus/horizon/` API routes in FastAPI and extended browser-Origin protection.
- Added five HORIZON pages, Canvas Hyper-Reactor, draggable spatial cards, opt-in browser camera/head preview, gamepad navigation, local avatar designer and performance chart.
- Added `HORIZON_INSTALLER.iss` and `BUILD_HORIZON_INSTALLER_WINDOWS.bat` as a Windows Inno Setup *source installer builder* (not a signed bundled runtime installer).
- Included `tests/test_horizon_smoke.py`, `tests/test_horizon_ui.py` and `tests/test_horizon_browser.py`.
- Updated Windows scripts, app version, HUD navigation titles and command palette entries.
- New v13 runtime data is stored separately under `data/horizon.db` and `data/horizon_exports/`; files are excluded from the distributable archive.
