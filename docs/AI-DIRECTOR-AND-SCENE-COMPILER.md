# AI Director and Scene Compiler — Phase 1/2

## Scope

This milestone adds a deterministic planning path without an external LLM, worker queue, or API-triggered Blender process:

`ProjectRequest → MockDirector → validated ScenePlan → command manifest → Blender executor`

The existing `scripts/build_first_scene.py` remains available as the original POC. The new renderer reuses its procedural room and character helpers.

## Contracts

- `ScenePlan` is versioned (`schema_version=1.0`) and rejects unknown fields.
- Character IDs, roles, positions, actions, duration, resolution, and camera/lighting presets are bounded.
- Actions use seconds in the plan; the compiler converts them to one-based Blender frame intervals.
- The compiler emits JSON-compatible data commands only. It never emits Python or Blender expressions.
- The Blender executor accepts a fixed operation allowlist and maps each operation to an approved helper.

## Generate and render a test scene

From the repository root:

```powershell
python scripts/compile_mock_scene.py --prompt "A royal guard confronts the king" --seconds 12 --output outputs/king_scene.json
blender --background --python scripts/render_scene_plan.py -- --plan outputs/king_scene.json --output outputs/king_scene.mp4
```

The manifest is an intermediate artifact. The output path is selected by the local operator, not supplied by the scene plan.

## Current limitations

- `MockDirector` is deterministic and currently produces a king/guard throne-room scene; it does not semantically interpret the prompt.
- Supported environment, character roles, actions, camera presets, lighting presets, and FPS are deliberately narrow.
- The renderer is a local CLI tool. It is not invoked by FastAPI and does not run in a worker.
- Blender runtime rendering must be verified on a machine with the supported Blender version.
- No generated Python, shell command, arbitrary Blender operator, asset path, or executable expression is accepted from a plan.

## Next work

1. Add contract-version migration policy and richer scene-plan validation.
2. Add renderer integration tests on a Blender-enabled runner.
3. Add an isolated worker and job progress lifecycle.
4. Add a provider interface for an LLM director only after the deterministic path is stable.
