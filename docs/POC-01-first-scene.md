# POC-01: First Blender Scene

The first procedural scene is generated directly in Blender using reusable block-character construction helpers.

## Generate the cinematic

Requires Blender 4.x with Eevee Next.

```powershell
blender --background --python scripts/build_first_scene.py -- --output outputs/king_betrayal.mp4 --seconds 12
```

The output is an H.264 MP4. The current scene is a single continuous camera shot; multi-shot editing and dialogue/audio are later pipeline stages.

## Included

- Reusable block character builder with named body parts
- King with crown and royal palette
- Guard with helmet and steel palette
- Procedural throne room, dais, throne, pillars, and lighting
- Keyframed guard walk and point gesture
- King turn reaction
- Configurable duration, FPS, resolution, and output path

## Design boundary

This script is a deterministic Blender scene builder, not an AI-generated Blender script. Future scene-plan JSON will be validated by the backend and passed as data to approved scene-building functions. Do not execute raw LLM-produced Python.
