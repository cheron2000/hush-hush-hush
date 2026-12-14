# AI Video Studio

Automated cinematic video production using cloud AI, Blender, and FFmpeg.

## Architecture

- FastAPI backend and SQLite job persistence
- Provider-neutral cloud LLM and TTS adapters (implementation in progress)
- Validated story and scene contracts
- Hybrid asset strategy: reusable Blender assets plus procedural geometry
- Headless Blender scene construction and rendering
- FFmpeg post-production

## POC-01

Generate a 10–15 second Roblox-inspired medieval cinematic scene from a story prompt.

### Current foundation

- [x] Repository initialized
- [x] FastAPI health endpoint
- [x] Project creation and job lookup API
- [x] SQLite job persistence
- [x] Job state transition rules
- [x] Pydantic request validation
- [x] Headless Blender smoke-test script
- [ ] Cloud LLM integration
- [ ] Scriptwriter and director
- [ ] Roblox-style king and guard assets
- [ ] Animation and camera engine
- [ ] Cloud TTS
- [ ] FFmpeg composition and final MP4

## Setup

Requires Python 3.11+, Blender with Eevee Next, and FFmpeg.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

## Blender smoke test

```powershell
blender --background --python scripts/smoke_test.py -- --output outputs/blender_smoke.png
```

## Tests

```powershell
pytest
```

The API currently persists jobs but does not yet execute the production pipeline. The worker and AI integrations are the next implementation slice.

## Deterministic AI Director and scene compiler

The first planning milestone uses a deterministic mock director; it does not call an external AI provider.

```powershell
python scripts/compile_mock_scene.py --prompt "A royal guard confronts the king" --seconds 12 --output outputs/king_scene.json
blender --background --python scripts/render_scene_plan.py -- --plan outputs/king_scene.json --output outputs/king_scene.mp4
```

The backend validates a versioned `ScenePlan`, compiles it into a data-only JSON command manifest, and the Blender executor maps a fixed allowlist of commands to existing procedural scene helpers. The manifest is not executable Python. See [the Phase 1/2 design notes](docs/AI-DIRECTOR-AND-SCENE-COMPILER.md) for supported fields, boundaries, and limitations.
