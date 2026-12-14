from pathlib import Path
import ast


SCRIPT = Path(__file__).parents[1] / "scripts" / "build_first_scene.py"


def test_blender_scene_script_is_valid_python():
    ast.parse(SCRIPT.read_text(encoding="utf-8"))


def test_scene_script_exposes_expected_build_steps():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    functions = {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    assert {"make_character", "build_throne_room", "keyframe_walk", "keyframe_point", "setup_scene", "main"} <= functions
