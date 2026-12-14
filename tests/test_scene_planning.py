import ast
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.api.schemas import ProjectRequest
from app.core.mock_director import MockDirector
from app.core.scene_compiler import compile_scene_plan
from app.core.scene_plan import CharacterAction, CharacterPlan, ScenePlan

ROOT = Path(__file__).parents[1]


def make_plan():
    request = ProjectRequest(
        prompt="A royal guard confronts the king.",
        duration_seconds=12,
    )
    return MockDirector().create_plan(request)


def test_mock_director_produces_valid_deterministic_plan():
    director = MockDirector()
    request = ProjectRequest(prompt="A royal guard confronts the king.", duration_seconds=12)

    first = director.create_plan(request)
    second = director.create_plan(request)

    assert first == second
    assert first.duration_seconds == 12
    assert {character.role for character in first.characters} == {"king", "guard"}


def test_scene_plan_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        ScenePlan(
            title="Invalid",
            duration_seconds=12,
            characters=[{"character_id": "king", "role": "king", "position": [0, 0, 0]}],
            execute_python="print('unsafe')",
        )


def test_scene_plan_rejects_actions_outside_duration():
    with pytest.raises(ValidationError):
        ScenePlan(
            title="Out of bounds",
            duration_seconds=10,
            characters=[
                {
                    "character_id": "king",
                    "role": "king",
                    "position": [0, 0, 0],
                    "actions": [{"action": "turn", "start_seconds": 8, "end_seconds": 11}],
                }
            ],
        )



def test_scene_plan_rejects_non_finite_coordinates():
    with pytest.raises(ValidationError):
        ScenePlan(
            title="Non-finite position",
            duration_seconds=10,
            characters=[
                {"character_id": "king", "role": "king", "position": [float("nan"), 0, 0]}
            ],
        )

def test_scene_plan_rejects_duplicate_character_ids():
    with pytest.raises(ValidationError):
        ScenePlan(
            title="Duplicate IDs",
            duration_seconds=10,
            characters=[
                {"character_id": "king", "role": "king", "position": [0, 0, 0]},
                {"character_id": "king", "role": "guard", "position": [1, 0, 0]},
            ],
        )


def test_action_interval_must_be_positive():
    with pytest.raises(ValidationError):
        CharacterAction(action="walk", start_seconds=3, end_seconds=3)


def test_compiler_emits_only_allowlisted_data_commands():
    commands = compile_scene_plan(make_plan())
    allowed = {
        "build_environment",
        "create_character",
        "animate_character",
        "set_camera",
        "set_lighting",
        "render",
    }

    assert commands[0] == {"op": "build_environment", "environment": "throne_room"}
    assert commands[-1]["op"] == "render"
    assert {command["op"] for command in commands} <= allowed
    assert all(isinstance(command, dict) for command in commands)
    assert "duration_frames" in commands[-1]


def test_compiler_converts_seconds_to_one_based_frames():
    plan = make_plan()
    commands = compile_scene_plan(plan)
    walk = next(command for command in commands if command.get("action") == "walk")

    assert walk["start_frame"] == 1
    assert walk["end_frame"] == round(4.0 * plan.fps) + 1


def test_blender_executor_is_valid_python_without_dynamic_execution():
    script = ROOT / "scripts" / "render_scene_plan.py"
    tree = ast.parse(script.read_text(encoding="utf-8"))
    forbidden = {"eval", "exec", "compile"}
    calls = {
        node.func.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }

    assert calls.isdisjoint(forbidden)


def test_existing_blender_scene_script_is_still_present():
    assert (ROOT / "scripts" / "build_first_scene.py").is_file()
