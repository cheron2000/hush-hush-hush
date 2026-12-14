"""Execute a compiled scene-plan manifest using approved Blender helpers only.

Run:
  blender --background --python scripts/render_scene_plan.py -- --plan scene_commands.json --output outputs/scene.mp4

The manifest is data, not Python. Unknown operations and values are rejected.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from build_first_scene import (  # noqa: E402
    build_throne_room,
    clear_scene,
    keyframe_point,
    keyframe_walk,
    make_character,
    material,
)

PALETTES = None
CHARACTERS = {}


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True, help="JSON command manifest produced by the backend")
    parser.add_argument("--output", required=True, help="Operator-selected output MP4 path")
    return parser.parse_args(argv)


def build_environment(environment):
    global PALETTES
    if environment != "throne_room":
        raise ValueError("Unsupported environment")
    PALETTES = {
        "floor": material("Stone | floor", (0.16, 0.17, 0.20)),
        "wall": material("Stone | wall", (0.10, 0.12, 0.17)),
        "gold": material("Royal | gold", (0.83, 0.52, 0.12), 0.65, 0.28),
        "red": material("Royal | crimson", (0.38, 0.035, 0.055)),
        "king_torso": material("King | royal blue", (0.06, 0.16, 0.48)),
        "guard_torso": material("Guard | dark steel", (0.12, 0.17, 0.23), 0.35),
        "skin": material("Character | skin", (0.78, 0.56, 0.39)),
        "legs": material("Character | dark trousers", (0.07, 0.08, 0.12)),
        "metal": material("Character | polished metal", (0.72, 0.74, 0.78), 0.7, 0.25),
    }
    build_throne_room(PALETTES)


def create_character(command):
    character_id = command.get("character_id")
    role = command.get("role")
    position = command.get("position")
    if not isinstance(character_id, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,31}", character_id):
        raise ValueError("Invalid character_id")
    if character_id in CHARACTERS:
        raise ValueError("Duplicate character_id")
    if role not in {"king", "guard"}:
        raise ValueError("Unsupported character role")
    if not isinstance(position, list) or len(position) != 3:
        raise ValueError("Character position must contain three coordinates")
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or abs(value) > 8 for value in position):
        raise ValueError("Character coordinates must be finite and within -8 and 8")

    palette = {
        "skin": PALETTES["skin"],
        "torso": PALETTES["king_torso"] if role == "king" else PALETTES["guard_torso"],
        "legs": PALETTES["legs"],
        "metal": PALETTES["gold"] if role == "king" else PALETTES["metal"],
    }
    CHARACTERS[character_id] = make_character(
        character_id.upper(),
        tuple(float(value) for value in position),
        palette,
        crowned=role == "king",
        helmeted=role == "guard",
    )


def animate_character(command):
    character_id = command.get("character_id")
    action = command.get("action")
    start = command.get("start_frame")
    end = command.get("end_frame")
    if character_id not in CHARACTERS:
        raise ValueError("Animation references an unknown character")
    if action not in {"walk", "point", "turn"}:
        raise ValueError("Unsupported animation action")
    if isinstance(start, bool) or isinstance(end, bool) or not isinstance(start, int) or not isinstance(end, int):
        raise ValueError("Animation frames must be integers")
    if start < 1 or end <= start or end > bpy.context.scene.frame_end:
        raise ValueError("Animation frame interval is outside the scene")

    character = CHARACTERS[character_id]
    if action == "walk":
        keyframe_walk(character, start, end)
    elif action == "point":
        keyframe_point(character, start, end)
    else:
        root = character["root"]
        root.rotation_euler.z = 0.0
        root.keyframe_insert(data_path="rotation_euler", frame=start)
        root.rotation_euler.z = math.radians(-18)
        root.keyframe_insert(data_path="rotation_euler", frame=end)


def set_camera(preset):
    presets = {
        "wide": ((8.5, -13.5, 7.0), (0, 1.8, 1.5), 42),
        "medium": ((6.0, -10.0, 5.0), (0, 1.5, 1.5), 50),
        "close": ((3.8, -7.0, 3.8), (0, 1.8, 1.8), 58),
    }
    if preset not in presets:
        raise ValueError("Unsupported camera preset")
    location, target, lens = presets[preset]
    bpy.ops.object.camera_add(location=location)
    camera = bpy.context.object
    camera.name = "CAMERA_MASTER"
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = lens
    bpy.context.scene.camera = camera


def set_lighting(preset):
    if preset != "warm_torch":
        raise ValueError("Unsupported lighting preset")
    bpy.ops.object.light_add(type="AREA", location=(0, -3, 7))
    key = bpy.context.object
    key.name = "KEY_LIGHT"
    key.data.energy = 1500
    key.data.shape = "DISK"
    key.data.size = 7
    key.rotation_euler = (Vector((0, 2, 1.5)) - key.location).to_track_quat("-Z", "Y").to_euler()


def configure_render(command, output):
    duration_frames = command.get("duration_frames")
    fps = command.get("fps")
    resolution = command.get("resolution")
    if isinstance(duration_frames, bool) or not isinstance(duration_frames, int) or not 150 <= duration_frames <= 5400:
        raise ValueError("duration_frames must be between 150 and 5400")
    if fps != 30:
        raise ValueError("Only 30 FPS is currently supported")
    if not isinstance(resolution, list) or len(resolution) != 2:
        raise ValueError("Resolution must contain width and height")
    width, height = resolution
    if any(isinstance(value, bool) or not isinstance(value, int) for value in resolution):
        raise ValueError("Resolution values must be integers")
    if not (320 <= width <= 2160 and 320 <= height <= 3840):
        raise ValueError("Resolution is outside supported bounds")

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = duration_frames
    scene.world.color = (0.035, 0.035, 0.035)
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.filepath = str(output)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "Medium High Contrast"


def execute_manifest(commands, output):
    if not isinstance(commands, list) or not 1 <= len(commands) <= 100:
        raise ValueError("Manifest must contain between 1 and 100 commands")
    expected_keys = {
        "build_environment": {"op", "environment"},
        "create_character": {"op", "character_id", "role", "position"},
        "animate_character": {"op", "character_id", "action", "start_frame", "end_frame"},
        "set_camera": {"op", "preset"},
        "set_lighting": {"op", "preset"},
        "render": {"op", "duration_frames", "fps", "resolution"},
    }
    if any(not isinstance(command, dict) for command in commands):
        raise ValueError("Every manifest command must be an object")
    if commands[0].get("op") != "build_environment" or commands[-1].get("op") != "render":
        raise ValueError("Manifest must start with environment setup and end with render")
    for required_op in ("build_environment", "set_camera", "set_lighting", "render"):
        if sum(command.get("op") == required_op for command in commands if isinstance(command, dict)) != 1:
            raise ValueError(f"Manifest must contain exactly one {required_op} command")
    render_commands = [command for command in commands if isinstance(command, dict) and command.get("op") == "render"]
    if len(render_commands) != 1:
        raise ValueError("Manifest must contain exactly one render command")
    configure_render(render_commands[0], output)

    seen_render = False
    for command in commands:
        if not isinstance(command, dict) or not isinstance(command.get("op"), str):
            raise ValueError("Each command must be an object with an op")
        op = command["op"]
        if op not in expected_keys or seen_render:
            raise ValueError("Unknown operation or command after render")
        if set(command) != expected_keys[op]:
            raise ValueError(f"Unexpected or missing fields for {op}")
        if op == "build_environment":
            build_environment(command.get("environment"))
        elif op == "create_character":
            create_character(command)
        elif op == "animate_character":
            animate_character(command)
        elif op == "set_camera":
            set_camera(command.get("preset"))
        elif op == "set_lighting":
            set_lighting(command.get("preset"))
        elif op == "render":
            seen_render = True
    if not seen_render:
        raise ValueError("Manifest is missing the render command")


def main():
    args = parse_args()
    plan_path = Path(args.plan).resolve()
    output_path = Path(args.output).resolve()
    with plan_path.open("r", encoding="utf-8") as handle:
        commands = json.load(handle)

    clear_scene()
    CHARACTERS.clear()
    execute_manifest(commands, output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.frame_set(1)
    bpy.ops.render.render(animation=True)
    print(f"SCENE_PLAN_OUTPUT={output_path}")


if __name__ == "__main__":
    main()
