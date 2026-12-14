"""Compile validated scene plans into a small allowlisted command manifest."""
from app.core.scene_plan import ScenePlan


def compile_scene_plan(plan: ScenePlan) -> list[dict[str, object]]:
    """Return data-only commands. Never emits Python, expressions, or Blender code."""
    commands: list[dict[str, object]] = [
        {"op": "build_environment", "environment": plan.environment}
    ]

    for character in plan.characters:
        commands.append(
            {
                "op": "create_character",
                "character_id": character.character_id,
                "role": character.role,
                "position": list(character.position),
            }
        )
        for action in character.actions:
            start_frame = max(1, round(action.start_seconds * plan.fps) + 1)
            end_frame = max(start_frame + 1, round(action.end_seconds * plan.fps) + 1)
            commands.append(
                {
                    "op": "animate_character",
                    "character_id": character.character_id,
                    "action": action.action,
                    "start_frame": start_frame,
                    "end_frame": end_frame,
                }
            )

    commands.extend(
        [
            {"op": "set_camera", "preset": plan.camera_preset},
            {"op": "set_lighting", "preset": plan.lighting_preset},
            {
                "op": "render",
                "duration_frames": plan.duration_seconds * plan.fps,
                "fps": plan.fps,
                "resolution": list(plan.resolution),
            },
        ]
    )
    return commands
