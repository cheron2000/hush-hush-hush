"""Deterministic director used until an external LLM adapter is explicitly added."""
from app.api.schemas import ProjectRequest
from app.core.scene_plan import CharacterAction, CharacterPlan, ScenePlan


class MockDirector:
    """Produce a predictable king-and-guard scene without network or model calls."""

    def create_plan(self, request: ProjectRequest) -> ScenePlan:
        duration = request.duration_seconds
        walk_end = min(4.0, duration * 0.35)
        point_start = walk_end
        point_end = min(duration * 0.7, point_start + 2.0)
        turn_start = point_start
        turn_end = min(duration, turn_start + 1.0)

        return ScenePlan(
            title=request.prompt.strip()[:120] or "A royal confrontation",
            duration_seconds=duration,
            fps=request.fps,
            resolution=request.resolution,
            environment="throne_room",
            camera_preset="wide",
            lighting_preset="warm_torch",
            characters=[
                CharacterPlan(
                    character_id="king",
                    role="king",
                    position=(0.0, 2.0, 0.0),
                    actions=[
                        CharacterAction(
                            action="turn",
                            start_seconds=turn_start,
                            end_seconds=turn_end,
                        )
                    ],
                ),
                CharacterPlan(
                    character_id="guard",
                    role="guard",
                    position=(2.0, -1.0, 0.0),
                    actions=[
                        CharacterAction(
                            action="walk",
                            start_seconds=0.0,
                            end_seconds=walk_end,
                        ),
                        CharacterAction(
                            action="point",
                            start_seconds=point_start,
                            end_seconds=point_end,
                        ),
                    ],
                ),
            ],
        )
