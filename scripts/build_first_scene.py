"""Build and render the first AI Video Studio Roblox-style cinematic scene.

Run:
  blender --background --python scripts/build_first_scene.py -- --output outputs/king_betrayal.mp4 --seconds 12

The script uses only Blender's bundled Python API (bpy).
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def cli_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="outputs/king_betrayal.mp4")
    parser.add_argument("--seconds", type=int, default=12)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--resolution", type=int, nargs=2, default=(720, 1280))
    return parser.parse_args(argv)


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights, bpy.data.materials):
        # Remove orphaned generated data so rerunning the script is deterministic.
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)


def material(name, color, metallic=0.0, roughness=0.65):
    mat = bpy.data.materials.new(name=name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def cube(name, location, scale, mat, bevel=0.04, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft block edges", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    if parent:
        obj.parent = parent
    return obj


def cylinder(name, location, radius, depth, mat, vertices=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Edge bevel", "BEVEL")
    bevel.width = 0.035
    bevel.segments = 1
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def make_character(name, origin, palette, crowned=False, helmeted=False):
    """Create a reusable block character; returns named body-part objects."""
    x, y, z = origin
    skin = palette["skin"]
    torso_mat = palette["torso"]
    leg_mat = palette["legs"]
    metal = palette["metal"]
    parts = {}

    parts["root"] = bpy.data.objects.new(f"{name}_ROOT", None)
    bpy.context.collection.objects.link(parts["root"])
    parts["root"].location = (x, y, z)

    def part(key, offset, scale, mat, bevel=0.035):
        loc = (x + offset[0], y + offset[1], z + offset[2])
        obj = cube(f"{name}_{key.upper()}", loc, scale, mat, bevel)
        obj.parent = parts["root"]
        obj.location = offset
        parts[key] = obj
        return obj

    part("torso", (0, 0, 1.55), (0.95, 0.48, 1.0), torso_mat, 0.06)
    part("head", (0, 0, 2.42), (0.66, 0.58, 0.66), skin, 0.035)
    part("left_arm", (-0.62, 0, 1.58), (0.30, 0.42, 0.92), torso_mat)
    part("right_arm", (0.62, 0, 1.58), (0.30, 0.42, 0.92), torso_mat)
    part("left_leg", (-0.25, 0, 0.55), (0.34, 0.44, 0.90), leg_mat)
    part("right_leg", (0.25, 0, 0.55), (0.34, 0.44, 0.90), leg_mat)
    part("belt", (0, -0.252, 1.18), (0.92, 0.045, 0.13), metal, 0.01)
    part("left_eye", (-0.14, -0.296, 2.48), (0.055, 0.025, 0.065), metal, 0.005)
    part("right_eye", (0.14, -0.296, 2.48), (0.055, 0.025, 0.065), metal, 0.005)

    if crowned:
        part("crown_band", (0, 0, 2.82), (0.72, 0.58, 0.16), metal, 0.025)
        for i, dx in enumerate((-0.24, 0, 0.24)):
            part(f"crown_point_{i}", (dx, 0, 2.96), (0.12, 0.12, 0.22), metal, 0.015)
    if helmeted:
        part("helmet", (0, 0, 2.76), (0.78, 0.68, 0.30), metal, 0.04)
        part("helmet_crest", (0, 0, 2.96), (0.12, 0.12, 0.20), torso_mat, 0.01)
    return parts


def build_throne_room(mats):
    cube("ROOM_FLOOR", (0, 0, -0.18), (12, 14, 0.35), mats["floor"], 0.08)
    cube("BACK_WALL", (0, 5.8, 3.0), (12, 0.35, 6.2), mats["wall"], 0.05)
    cube("LEFT_WALL", (-5.8, 0, 3.0), (0.35, 12, 6.2), mats["wall"], 0.05)
    cube("RIGHT_WALL", (5.8, 0, 3.0), (0.35, 12, 6.2), mats["wall"], 0.05)

    # Raised dais and a deliberately simple, reusable throne silhouette.
    cube("THRONE_DAIS", (0, 3.0, 0.18), (3.8, 2.5, 0.35), mats["gold"], 0.08)
    cube("THRONE_SEAT", (0, 3.8, 1.05), (1.8, 1.0, 0.35), mats["red"], 0.08)
    cube("THRONE_BACK", (0, 4.25, 2.0), (1.8, 0.35, 2.2), mats["red"], 0.08)
    for x in (-0.95, 0.95):
        cube("THRONE_POST", (x, 4.2, 2.05), (0.22, 0.45, 2.7), mats["gold"], 0.04)
        cylinder("THRONE_FINIAL", (x, 4.2, 3.45), 0.16, 0.28, mats["gold"])

    # Repeating wall pillars and warm practical lights.
    for x in (-4.6, -2.3, 2.3, 4.6):
        cube("WALL_PILLAR", (x, 5.45, 2.8), (0.32, 0.42, 5.5), mats["gold"], 0.04)
        bpy.ops.object.light_add(type="POINT", location=(x, 4.9, 3.8))
        lamp = bpy.context.object
        lamp.name = "WALL_TORCH_LIGHT"
        lamp.data.energy = 110
        lamp.data.color = (1.0, 0.55, 0.22)
        lamp.data.shadow_soft_size = 1.0


def keyframe_walk(character, start, end, stride=0.18):
    root = character["root"]
    initial_y = root.location.y
    for frame, y in ((start, initial_y), (end, initial_y + 1.2)):
        root.location.y = y
        root.keyframe_insert(data_path="location", frame=frame)
    for key, phase in (("left_leg", 0), ("right_leg", math.pi)):
        obj = character[key]
        for frame in range(start, end + 1, 6):
            obj.rotation_euler.x = math.sin((frame - start) * 0.75 + phase) * stride
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    root.location.y = initial_y + 1.2
    root.keyframe_insert(data_path="location", frame=end)


def keyframe_point(character, start, end):
    arm = character["right_arm"]
    gesture_frame = min(start + 8, end)
    for frame, angle in ((start, 0.0), (gesture_frame, math.radians(-68)), (end, math.radians(-68))):
        arm.rotation_euler.x = angle
        arm.keyframe_insert(data_path="rotation_euler", frame=frame)


def add_camera(name, location, target, lens=48):
    bpy.ops.object.camera_add(location=location)
    camera = bpy.context.object
    camera.name = name
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = lens
    return camera


def setup_scene(args, mats):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x, scene.render.resolution_y = args.resolution
    scene.render.resolution_percentage = 100
    scene.render.fps = args.fps
    scene.frame_start = 1
    scene.frame_end = args.seconds * args.fps
    scene.world.color = (0.035, 0.035, 0.035)

    bpy.ops.object.light_add(type="AREA", location=(0, -3, 7))
    key = bpy.context.object
    key.name = "KEY_LIGHT"
    key.data.energy = 1500
    key.data.shape = "DISK"
    key.data.size = 7
    key.rotation_euler = (Vector((0, 2, 1.5)) - key.location).to_track_quat("-Z", "Y").to_euler()

    camera = add_camera("CAMERA_MASTER", (8.5, -13.5, 7.0), (0, 1.8, 1.5), 42)
    scene.camera = camera
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.filepath = str(Path(args.output).resolve())
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "Medium High Contrast"
    return scene


def main():
    args = cli_args()
    if args.seconds < 5 or args.seconds > 30:
        raise ValueError("--seconds must be between 5 and 30")

    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    clear_scene()

    mats = {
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

    build_throne_room(mats)
    king = make_character("KING", (0, 2.0, 0), {
        "skin": mats["skin"], "torso": mats["king_torso"], "legs": mats["legs"], "metal": mats["gold"]
    }, crowned=True)
    guard = make_character("GUARD", (2.0, -1.0, 0), {
        "skin": mats["skin"], "torso": mats["guard_torso"], "legs": mats["legs"], "metal": mats["metal"]
    }, helmeted=True)

    # The guard approaches, then points toward the king; the king turns to face him.
    start = 1
    walk_end = min(args.fps * 4, scene_end := args.seconds * args.fps)
    keyframe_walk(guard, start, walk_end)
    keyframe_point(guard, walk_end, min(scene_end, walk_end + args.fps * 2))
    king["root"].rotation_euler.z = 0
    king["root"].keyframe_insert(data_path="rotation_euler", frame=walk_end)
    king["root"].rotation_euler.z = math.radians(-18)
    king["root"].keyframe_insert(data_path="rotation_euler", frame=min(scene_end, walk_end + args.fps))

    scene = setup_scene(args, mats)
    scene.frame_set(1)
    scene.render.filepath = str(output)
    bpy.ops.render.render(animation=True)
    print(f"POC_SCENE_OUTPUT={output}")


if __name__ == "__main__":
    main()
