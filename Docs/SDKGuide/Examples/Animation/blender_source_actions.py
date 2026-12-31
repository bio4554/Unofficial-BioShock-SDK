"""Animation-only Blender 5 bridge for UCC content sources in both editions.

See Skeletal Meshes and Animation in the SDK Guide. Run in Blender 5.0.
Use -- prepare source.glb rig.blend to create a project. Open the saved
blend in Blender before running -- write source.glb revision.glb.
The original UCC GLB supplies geometry and unchanged samples. The blend
stores fingerprints to identify edits. Both commands require new output paths.
"""
from array import array
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import struct
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Quaternion, Vector


def require(ok, why):
    if not ok:
        raise ValueError(why)


class Source:
    def __init__(self, path):
        data = path.read_bytes()
        self.digest = sha256(data).hexdigest()
        tag, version, size, length, kind = struct.unpack_from("<4sIII4s", data)
        require((tag, version, size, kind) == (b"glTF", 2, len(data), b"JSON"), "Expected a GLB")
        # Preserve negative zero in reference transforms through JSON rewriting.
        self.doc = json.loads(data[20:20+length], parse_int=lambda n: -0.0 if n == "-0" else int(n))
        self.bin = bytearray(data[28+length:])
        skin, = self.doc["skins"]
        self.joints = {self.doc["nodes"][i]["name"]: i for i in skin["joints"]}
        self.actions = {a["name"]: a for a in self.doc["animations"]}
        require(len(self.joints) == len(skin["joints"]) and len(self.actions) == len(self.doc["animations"]),
                "Ambiguous GLB names")

    def offset(self, index):
        acc = self.doc["accessors"][index]
        view = self.doc["bufferViews"][acc["bufferView"]]
        require(acc["componentType"] == 5126 and "byteStride" not in view, "Expected packed UCC keys")
        return view.get("byteOffset", 0) + acc.get("byteOffset", 0)

    def timeline(self, action):
        index = action["samplers"][0]["input"]
        count = self.doc["accessors"][index]["count"]
        return struct.unpack_from(f"<{count}f", self.bin, self.offset(index))

    def add(self, values, kind):
        data = array("f", values)
        start = len(self.bin)
        self.bin.extend(data.tobytes())
        views, accessors = self.doc["bufferViews"], self.doc["accessors"]
        views.append(dict(buffer=0, byteOffset=start, byteLength=len(self.bin)-start))
        acc = dict(bufferView=len(views)-1, componentType=5126, type=kind,
                   count=len(data)//{"SCALAR": 1, "VEC3": 3, "VEC4": 4}[kind])
        if kind == "SCALAR":
            acc.update(min=[data[0]], max=[data[-1]])
        accessors.append(acc)
        return len(accessors)-1

    def save(self, path):
        self.doc["buffers"][0]["byteLength"] = len(self.bin)
        doc = json.dumps(self.doc, allow_nan=False, separators=(",", ":")).encode()
        doc += b" " * (-len(doc) % 4)
        with path.open("xb") as out:
            out.write(struct.pack("<4sIII4s", b"glTF", 2, 28+len(doc)+len(self.bin), len(doc), b"JSON"))
            out.write(doc)
            out.write(struct.pack("<I4s", len(self.bin), b"BIN\0"))
            out.write(self.bin)


def rig_state(src):
    rig, = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
    require(set(rig.data.bones.keys()) == set(src.joints), "Missing or renamed joint")
    require(rig.animation_data and not rig.animation_data.drivers and not rig.constraints, "Bake rig drivers and constraints first")
    state = sha256()

    def record(value):
        state.update(repr(value).encode())

    for name in sorted(src.joints):
        bone = rig.data.bones[name]
        pose = rig.pose.bones[name]
        require(not pose.constraints and pose.rotation_mode == "QUATERNION", f"{name}: bake to quaternion keys")
        record((name, bone.parent.name if bone.parent else None, tuple(bone.head_local), tuple(bone.tail_local),
                tuple(tuple(row) for row in bone.matrix_local)))
    for obj in sorted(bpy.context.scene.objects, key=lambda x: x.name):
        record((obj.name, obj.type, obj.parent.name if obj.parent else None, obj.parent_bone,
                tuple(tuple(row) for row in obj.matrix_basis)))
        if obj.type == "MESH":
            mesh = obj.data
            record([slot.name for slot in obj.material_slots])
            record([g.name for g in obj.vertex_groups])
            for v in mesh.vertices:
                record((tuple(v.co), [(g.group, g.weight) for g in v.groups]))
            for face in mesh.polygons:
                record((face.material_index, tuple(face.vertices)))
            for layer in mesh.uv_layers:
                for loop in layer.data:
                    record(tuple(loop.uv))
    return state.hexdigest()


# The GLB importer puts each action into one slot on the armature. Group
# by name rather than the order of bones, slots or F-curves in the file.
def channels(action, src):
    require(len(action.layers) == 1 and len(action.slots) == 1 and len(action.layers[0].strips) == 1,
            f"{action.name}: expected a single armature action")
    bag, = action.layers[0].strips[0].channelbags
    groups = {}
    for curve in bag.fcurves:
        match = re.fullmatch(r'pose\.bones\["([^"]+)"\]\.(location|rotation_quaternion|scale)', curve.data_path)
        require(match and match[1] in src.joints, f"{action.name}: unsupported {curve.data_path}")
        name, prop = match.groups()
        path = {"location": "translation", "rotation_quaternion": "rotation", "scale": "scale"}[prop]
        group = groups.setdefault((src.joints[name], path), {})
        require(curve.array_index not in group and not curve.mute and not curve.modifiers and curve.keyframe_points,
                f"{action.name}: duplicate, muted, empty or modified curve")
        group[curve.array_index] = curve
    for (_, path), curves in groups.items():
        require(sorted(curves) == list(range(4 if path == "rotation" else 3)),
                f"{action.name}: key every component of {path}")
    require(groups, f"{action.name}: no pose curves")
    return groups


def fingerprint(curves):
    digest = sha256()
    for i in sorted(curves):
        points = curves[i].keyframe_points
        digest.update(struct.pack("<II", i, len(points)))
        for field, code, n in (("co", "f", 2), ("interpolation", "i", 1)):
            values = array(code, [0]) * (len(points)*n)
            points.foreach_get(field, values)
            digest.update(values.tobytes())
    return digest.hexdigest()


def prepare(path, blend):
    require(blend.suffix.lower() == ".blend" and not blend.exists(), "Choose a new .blend path")
    src = Source(path)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start = 0
    # Blender 5.0 can mix up VEC2 and VEC4 custom attributes on import.
    # They are collision-sensitive source data, unused by pose editing.
    with TemporaryDirectory() as tmp:
        preview = Path(tmp) / path.name
        for mesh in src.doc["meshes"]:
            for prim in mesh["primitives"]:
                attrs = prim["attributes"]
                for name in list(attrs):
                    if name.startswith("_BIO_"):
                        del attrs[name]
        src.save(preview)
        bpy.ops.import_scene.gltf(filepath=str(preview), bone_heuristic="BLENDER", guess_original_bind_pose=False)
    require(set(bpy.data.actions.keys()) == set(src.actions), "Blender renamed or dropped an action")
    signatures = {}
    for action in bpy.data.actions:
        action.use_fake_user = True
        signatures[action.name] = {f"{i}/{p}": fingerprint(c) for (i, p), c in channels(action, src).items()}
    scene["bio_source"] = json.dumps(dict(source=src.digest, rig=rig_state(src), actions=signatures))
    scene.frame_end = math.ceil(max(a.frame_range[1] for a in bpy.data.actions))
    require("FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(blend)), "Could not save blend")


def evaluate(curves, node, prop, times):
    # BLENDER bone heuristic and guess_original_bind_pose=False give each
    # bone its glTF local axes. Pose rotations and locations are relative
    # to the edit bone. Scale keys already carry the absolute local scale.
    x, y, z, w = node["rotation"]
    rest = Quaternion((w, x, y, z)).normalized()
    previous = None
    for t in times:
        v = [curves[i].evaluate(t*30) for i in range(len(curves))]
        require(all(map(math.isfinite, v)), "Nonfinite pose")
        if prop == "translation":
            yield from Vector(node["translation"]) + rest @ Vector(v)
        elif prop == "rotation":
            q = rest @ Quaternion(v)
            require(q.magnitude > 1e-6, "Zero rotation")
            q.normalize()
            if previous and q.dot(previous) < 0:
                q.negate()
            previous = q
            yield from (q.x, q.y, q.z, q.w)
        else:
            yield from v


def write(path, dest):
    src = Source(path)
    scene = bpy.context.scene
    old = json.loads(scene["bio_source"])
    require((scene.render.fps, scene.render.fps_base) == (30, 1), "Keep the 30 fps time base")
    require(src.digest == old["source"], "Expected the original source GLB for this blend")
    require(rig_state(src) == old["rig"], "Rig, mesh or socket changed in an animation-only export")
    require(set(src.actions) <= set(bpy.data.actions.keys()), "Missing or renamed original action")
    for action in bpy.data.actions:
        name = action.name
        groups = channels(action, src)
        original = src.actions.get(name)
        if original:
            times = src.timeline(original)
            targets = {(c["target"]["node"], c["target"]["path"]): original["samplers"][c["sampler"]]
                       for c in original["channels"]}
            require(groups.keys() == targets.keys(), f"{name}: changed original binding")
            require(abs(action.frame_range[0]) < 1e-4 and abs(action.frame_range[1]-30*times[-1]) < .001,
                    f"{name}: keep the original duration")
            output = original
        else:
            require(re.fullmatch("[A-Za-z0-9_]+", name), f"{name}: use letters, digits and underscores")
            start, end = action.frame_range
            require(start == 0 and 0 < end <= 54000, f"{name}: key from frame 0 to a positive end frame")
            count = max(1, round(end))
            times = [i*end/(30*count) for i in range(count+1)]
            output = dict(name=name, samplers=[], channels=[])
            src.doc["animations"].append(output)
            timeline = src.add(times, "SCALAR")
        if "bio_notifies" in action:
            events = json.loads(action["bio_notifies"])
            require(isinstance(events, list), f"{name}: expected a JSON array in bio_notifies")
            output.setdefault("extras", {})["notifies"] = events
        for (node, prop), curves in groups.items():
            if original and fingerprint(curves) == old["actions"][name][f"{node}/{prop}"]:
                continue
            values = list(evaluate(curves, src.doc["nodes"][node], prop, times))
            if original:
                offset = src.offset(targets[node, prop]["output"])
                struct.pack_into(f"<{len(values)}f", src.bin, offset, *values)
            else:
                index = src.add(values, "VEC4" if prop == "rotation" else "VEC3")
                output["channels"].append(dict(sampler=len(output["samplers"]), target=dict(node=node, path=prop)))
                output["samplers"].append(dict(input=timeline, output=index, interpolation="LINEAR"))
    src.save(dest)


if __name__ == "__main__":
    op, path, output = sys.argv[sys.argv.index("--")+1:]
    {"prepare": prepare, "write": write}[op](Path(path).resolve(), Path(output).resolve())
