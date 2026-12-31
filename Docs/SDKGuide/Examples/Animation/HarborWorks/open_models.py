r"""Create editable Blender 5.0 projects for Harbor Watch.

Run with --background --factory-startup --python-exit-code 1 --python
open_models.py -- <HarborWorks\Art>. Each project uses one glTF skin.
"""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Quaternion


def prepare(source):
    doc = json.loads(source.read_text(encoding="ascii"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 32
    if "FINISHED" not in bpy.ops.import_scene.gltf(filepath=str(source), bone_heuristic="BLENDER"):
        raise ValueError(f"Could not import {source}")
    (arm,) = (obj for obj in scene.objects if obj.type == "ARMATURE")
    if len(arm.data.bones) != len(doc["skins"][0]["joints"]):
        raise ValueError("Joint count changed on import")
    for action in doc["animations"]:
        clip = bpy.data.actions[action["name"]]
        clip.use_fake_user = True
        for key, value in action.get("extras", {}).items():
            clip[key] = value
    scene.frame_start = 0
    scene.frame_end = max(int(a.frame_range[1]) for a in bpy.data.actions)
    scene.frame_set(0)
    for obj in scene.objects:
        if obj.type == "MESH":
            obj.hide_set(not obj.name.endswith("_LOD0"))
            obj.hide_render = obj.hide_get()
        if obj.name.startswith("SKBOX_"):
            obj.empty_display_type = "CUBE"
            obj.empty_display_size = 1
            obj.hide_set(True)
        if obj.name.startswith("SOCKET_"):
            obj.empty_display_type = "ARROWS"
            obj.empty_display_size = 3
    arm.hide_set(True)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.region_3d.view_rotation = Quaternion((0.707107, 0.707107, 0, 0))
            space.region_3d.view_distance = {"Watch": 32, "Sentry": 220, "Beacon": 145}[source.stem]
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(source.with_suffix(".blend"))):
        raise ValueError("Could not save project")


if __name__ == "__main__":
    if not bpy.app.background or bpy.data.filepath or "--" not in sys.argv:
        raise SystemExit("Run from the command line with --background --factory-startup and a new project.")
    (folder,) = sys.argv[sys.argv.index("--") + 1 :]
    files = [Path(folder).resolve() / (name + ".gltf") for name in ("Sentry", "Beacon", "Watch")]
    for path in files:
        if not path.is_file():
            raise FileNotFoundError(path)
        if path.with_suffix(".blend").exists():
            raise FileExistsError(path.with_suffix(".blend"))
    for path in files:
        prepare(path)
