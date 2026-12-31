"""Build Harbor Watch in a new directory. Requires Python 3.10 or later."""

import argparse
import base64
import json
import shutil
import struct
from collections import defaultdict
from math import cos, radians, sin, tau
from pathlib import Path

# These names link material slots in glTF to Shader objects in the package.
PALETTE = {
    "Enamel": (18, 107, 115),
    "Copper": (199, 121, 48),
    "Brass": (255, 199, 108),
    "Iron": (52, 53, 58),
    "Porcelain": (220, 225, 215),
    "Lamp": (255, 92, 25),
}
ORIGIN = (0, 0, 0)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def gltf(position):
    x, y, z = position
    return (-x, z, -y)


def rotation(axis, angle):
    half = radians(angle) / 2
    x, y, z = (sin(half) if i == axis else 0 for i in "xyz")
    return (x, -z, y, cos(half))


class Model:
    """Make an unscaled glTF skin with joint positions in Unreal units."""

    def __init__(self, name):
        self.name = name
        self.nodes = []
        self.joints = {}
        self.pivots = {}
        self.materials = {}
        self.meshes = []
        self.actions = []
        self.views = []
        self.accessors = []
        self.data = bytearray()
        self.roots = [0]
        self.physics = []

    def stream(self, rows, kind, fmt="f"):
        index = len(self.views)
        start = len(self.data)
        for row in rows:
            self.data.extend(struct.pack("<" + fmt * len(row), *row))
        self.views.append({"buffer": 0, "byteOffset": start, "byteLength": len(self.data) - start})
        accessor = {
            "bufferView": index,
            "type": kind,
            "componentType": 5121 if fmt == "B" else 5126,
            "count": len(rows),
        }
        if kind in ("VEC3", "SCALAR"):
            accessor.update(min=list(map(min, zip(*rows))), max=list(map(max, zip(*rows))))
        self.accessors.append(accessor)
        return index

    def bone(self, name, parent, offset):
        self.joints[name] = len(self.nodes)
        self.pivots[name] = add(offset, self.pivots.get(parent, ORIGIN))
        self.helper(name, parent, offset)

    def helper(self, name, parent, offset, size=None):
        if parent:
            self.nodes[self.joints[parent]].setdefault("children", []).append(len(self.nodes))
        node = {"name": name, "translation": gltf(offset)}
        if size:
            x, y, z = size
            node.update(scale=[x, z, y], extras={"bio_hit_material": "HarborWorks.HarborFinish.HarborIron"})
        self.nodes.append(node)

    def body(self, bone, parent, offset, size, mass, region):
        """Attach one detailed hit volume and a centered physical body."""
        self.helper("SKBOX_" + region + "_" + bone, bone, offset, size)
        vector = lambda xyz: " ".join(map(str, xyz))
        self.physics.append(
            f"Body {bone} {bone} {parent} {vector(offset)} 0 0 0 1\n"
            f"Mass {mass} 0 0 0\nInertia 0 0 0\nMaterial .45 .1\nShapes 1 Box {vector(size)}\n"
        )
        if parent >= 0:
            pivot = vector([-a for a in offset])
            self.physics[-1] += f"Joint Ball {pivot} 0 0 0 1 1 -25 25 55 -35 35\n"
        return len(self.physics) - 1

    def clip(self, name, duration, tracks, **extras):
        times = self.stream([(duration * i / 32,) for i in range(33)], "SCALAR")
        channels, samplers = [], []
        for bone, axis, curve in tracks:
            rows = [curve(i / 32) for i in range(33)]
            if axis == "move":
                path = "translation"
                origin = self.nodes[self.joints[bone]]["translation"]
                out = self.stream([add(origin, gltf(delta)) for delta in rows], "VEC3")
            else:
                path = "rotation"
                out = self.stream([rotation(axis, angle) for angle in rows], "VEC4")
            channels.append({"sampler": len(samplers), "target": {"node": self.joints[bone], "path": path}})
            samplers.append({"input": times, "output": out})
        self.actions.append({"name": name, "channels": channels, "samplers": samplers, "extras": extras})

    def level(self, lod, draw):
        self.lod = lod
        self.parts = defaultdict(list)
        draw()
        primitives = []
        for material, triangles in self.parts.items():
            points, uvs, joints = zip(*triangles)
            attrs = {
                "POSITION": self.stream(points, "VEC3"),
                "TEXCOORD_0": self.stream(uvs, "VEC2"),
                "JOINTS_0": self.stream(joints, "VEC4", "B"),
                "WEIGHTS_0": self.stream([(1, 0, 0, 0)] * len(points), "VEC4"),
            }
            index = self.materials.setdefault(material, len(self.materials))
            primitives.append({"material": index, "attributes": attrs})
        self.roots.append(len(self.nodes))
        extras = {"bio_display_factor": [1, 0.52, 0.24][lod], "bio_hysteresis": 0.025}
        self.nodes.append({"name": self.name + "_LOD" + str(lod), "mesh": lod, "skin": 0, "extras": extras})
        self.meshes.append({"primitives": primitives})

    def lathe(self, bone, material, center, profile, axis="z", flat=1, sides=None):
        """Spin (axial position, radius) pairs about a local joint axis."""
        count = sides or (16, 10, 6)[self.lod]
        pivot = add(center, self.pivots[bone])
        joint = (self.joints[bone], 0, 0, 0)
        verts = self.parts[material]

        def point(k, row):
            h, r = profile[row]
            a = tau * ((k % count) + 0.5) / count
            p, q = r * cos(a), r * flat * sin(a)
            offset = {"z": (p, q, h), "x": (h, p, q), "y": (q, h, p)}[axis]
            return gltf(add(pivot, offset)), (k / count, row / (len(profile) - 1)), joint

        for row in range(len(profile) - 1):
            for k in range(count):
                a, b = point(k, row), point(k + 1, row)
                c, d = point(k + 1, row + 1), point(k, row + 1)
                # Conversion to glTF reflects the basis. Reverse the winding.
                if profile[row][1]:
                    verts.extend((a, c, b))
                if profile[row + 1][1]:
                    verts.extend((a, d, c))

    def drum(self, bone, material, center, radius, half, axis="z", flat=1, sides=None):
        profile = [(-half, 0), (-half, radius), (half, radius), (half, 0)]
        self.lathe(bone, material, center, profile, axis, flat, sides)

    def save(self, directory, draw):
        for i in range(3):
            self.level(i, draw)
        matrices = []
        for name in self.joints:
            x, y, z = gltf(self.pivots[name])
            matrices.append((1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -x, -y, -z, 1))
        binds = self.stream(matrices, "MAT4")
        materials = []
        for name in self.materials:
            color = [(x / 255) ** 2.2 for x in PALETTE[name]] + [1]
            pbr = {"baseColorFactor": color, "metallicFactor": 0.35, "roughnessFactor": 0.42}
            materials.append({"name": "Harbor" + name, "pbrMetallicRoughness": pbr})
        uri = "data:application/octet-stream;base64," + base64.b64encode(self.data).decode()
        document = {
            "asset": {"version": "2.0"},
            "scene": 0,
            "scenes": [{"nodes": self.roots}],
            "nodes": self.nodes,
            "materials": materials,
            "meshes": self.meshes,
            "skins": [{"joints": list(self.joints.values()), "skeleton": 0, "inverseBindMatrices": binds}],
            "animations": self.actions,
            "accessors": self.accessors,
            "bufferViews": self.views,
            "buffers": [{"byteLength": len(self.data), "uri": uri}],
        }
        (directory / (self.name + ".gltf")).write_text(json.dumps(document, indent=2), encoding="ascii")
        if self.physics:
            layout = (
                "RagdollV1\nMotor -150 150 .8 1 5 .2\nCollision 0 1 0\n"
                f"Bodies {len(self.physics)}\n" + "".join(self.physics) + "Automatic\n"
            )
            (directory / (self.name + ".txt")).write_text(layout, encoding="ascii")


def sentry(directory):
    model = Model("Sentry")
    model.bone("Root", None, ORIGIN)
    model.bone("Chest", "Root", (0, 0, 12))
    model.bone("Head", "Chest", (0, 0, 26))
    sides = [("L", -1, "Left"), ("R", 1, "Right")]
    for suffix, direction, _ in sides:
        model.bone("Arm" + suffix, "Chest", (0, direction * 22, 18))
        model.bone("Elbow" + suffix, "Arm" + suffix, (0, 0, -22))
        model.bone("Hand" + suffix, "Elbow" + suffix, (0, 0, -21))
        model.bone("Hip" + suffix, "Root", (0, direction * 10, -3))
        model.bone("Knee" + suffix, "Hip" + suffix, (2, 0, -28))
        model.bone("Ankle" + suffix, "Knee" + suffix, (-2, 0, -27))
        model.bone("Toe" + suffix, "Ankle" + suffix, (10, 0, -4))
    model.helper("SOCKET_Watch", "HandR", (6, 0, 0))
    model.body("Root", -1, (0, 0, 1), (9, 15, 8), 12, "Torso")
    model.body("Chest", 0, (0, 0, 11), (11, 16, 13), 19, "Torso")
    model.body("Head", 1, (0, 0, 9), (11, 11, 11), 8, "Head")
    for suffix, _, side in sides:
        a = model.body("Arm" + suffix, 1, (0, 0, -11), (6, 6, 11), 5, side + "Arm")
        model.body("Elbow" + suffix, a, (0, 0, -12), (6, 6, 12), 4, side + "Arm")
        c = model.body("Hip" + suffix, 0, (1, 0, -14), (6, 6, 13), 8, side + "Leg")
        d = model.body("Knee" + suffix, c, (-1, 0, -13), (6, 6, 13), 6, side + "Leg")
        model.body("Ankle" + suffix, d, (4, 0, -4), (10, 6, 4), 3, side + "Leg")

    def draw():
        drum = model.drum
        drum("Root", "Iron", ORIGIN, 11, 9, flat=1.55)
        drum("Root", "Copper", (0, 0, 5), 12, 2, flat=1.55)
        model.lathe("Chest", "Enamel", ORIGIN, [(-6, 0), (-6, 9), (18, 14), (24, 11), (24, 0)], flat=1.36)
        drum("Chest", "Copper", (0, 0, 23), 13, 2)
        drum("Chest", "Brass", (13, 0, 13), 7, 2, "x")
        drum("Chest", "Iron", (15, 0, 13), 5, 1, "x")
        model.lathe(
            "Head", "Porcelain", ORIGIN, [(-1, 0), (-1, 10), (3, 13), (13, 13), (18, 10), (21, 5), (21, 0)]
        )
        drum("Head", "Iron", (10, 0, 10), 10, 3, "x")
        drum("Head", "Copper", (14, 0, 10), 8, 2, "x")
        drum("Head", "Lamp", (16, 0, 10), 6, 1, "x")
        if model.lod < 2:
            for i in range(-2, 3):
                drum("Head", "Brass", (17, i * 2.4, 10), 0.4, 5.6, sides=6)
            for i in range(-1, 2):
                drum("Chest", "Lamp", (16, i * 2, 13), 0.55, 3 - abs(i), sides=6)
            drum("Head", "Brass", (0, 0, 21), 4, 1)
            drum("Chest", "Iron", (-13, 0, 9), 8, 16)
        for suffix, sign, _ in sides:
            arm, fore = "Arm" + suffix, "Elbow" + suffix
            drum(arm, "Enamel", (0, 0, -11), 6, 11)
            drum(arm, "Copper", ORIGIN, 8, 7, "y")
            drum(fore, "Brass", ORIGIN, 5, 7, "y")
            drum(fore, "Iron", (0, 0, -12), 7, 9)
            drum(fore, "Copper", (0, 0, -18), 8, 2)
            drum("Hand" + suffix, "Porcelain", (0, 0, -3), 6, 4)
            drum("Hip" + suffix, "Iron", (1, 0, -13), 7, 13)
            drum("Knee" + suffix, "Copper", ORIGIN, 7, 8, "y")
            drum("Knee" + suffix, "Enamel", (-1, 0, -14), 7, 11)
            drum("Ankle" + suffix, "Iron", (3, 0, -4), 12, 4, flat=0.66)
            drum("Toe" + suffix, "Copper", (0, 0, 0), 6, 3.75, flat=1.14)
            if model.lod == 0:
                drum(arm, "Brass", (0, 7 * sign, 0), 4, 1, "y")
                for i in range(4):
                    drum(fore, "Copper", (0, 0, -6 - 2 * i), 7.5, 0.3)
                    drum("Chest", "Brass", (9, 10 * sign, 6 + 4 * i), 1, 3, "x")
                drum("Knee" + suffix, "Brass", (5, 0, -14), 1, 10)

    model.clip(
        "Idle", 2, [("Chest", "y", lambda t: 3 * sin(tau * t)), ("Head", "z", lambda t: 20 * sin(tau * t))]
    )
    # A stride covers two steps. Bend the knee while lifting the trailing foot.
    walk = [
        ("Root", "move", lambda t: (80 * t, 0, 1.5 * sin(2 * tau * t))),
        ("Chest", "z", lambda t: 8 * sin(tau * t)),
    ]
    for suffix, sign, _ in sides:
        walk.extend(
            [
                (
                    "Hip" + suffix,
                    "y",
                    lambda t, s=sign: s * 23 * sin(tau * t) - 12 * max(0, s * cos(tau * t)),
                ),
                ("Knee" + suffix, "y", lambda t, s=sign: 30 * max(0, s * cos(tau * t))),
                (
                    "Ankle" + suffix,
                    "y",
                    lambda t, s=sign: -s * 23 * sin(tau * t) - 18 * max(0, s * cos(tau * t)),
                ),
                ("Arm" + suffix, "y", lambda t, s=sign: -s * 24 * sin(tau * t)),
                ("Elbow" + suffix, "y", lambda t: -18),
            ]
        )
    model.clip("Patrol", 1, walk, bio_motion="XY")
    model.clip(
        "Strike",
        1,
        [
            ("Chest", "z", lambda t: 26 * sin(tau * t)),
            ("ArmR", "y", lambda t: -90 * (1 - cos(tau * t)) / 2),
            ("ElbowR", "y", lambda t: -30 * sin(tau * t) ** 2),
        ],
    )
    model.clip(
        "Aim",
        1,
        [
            ("Chest", "y", lambda t: -28 * sin(2 * tau * t) if t <= 0.5 else 0),
            ("Head", "z", lambda t: -45 * sin(2 * tau * t) if t > 0.5 else 0),
        ],
    )
    model.save(directory, draw)


def beacon(directory):
    model = Model("Beacon")
    model.bone("Base", None, ORIGIN)
    model.bone("Ram", "Base", (0, 0, 12))
    model.bone("Crown", "Ram", (0, 0, 26))
    model.helper("SOCKET_Watch", "Crown", (11, 0, 8))
    model.body("Base", -1, (0, 0, -7), (13, 13, 21), 17, "MachineFuse")
    model.body("Ram", 0, (0, 0, 13), (6, 6, 12), 5, "Generic")
    model.body("Crown", 1, (0, 0, 8), (9, 9, 8), 4, "Generic")
    model.clip(
        "Signal",
        4,
        [("Crown", "z", lambda t: 360 * t), ("Ram", "move", lambda t: (0, 0, 7 * (cos(2 * tau * t) - 1)))],
    )

    def draw():
        drum = model.drum
        model.lathe(
            "Base", "Enamel", ORIGIN, [(-28, 0), (-28, 19), (-23, 19), (-14, 12), (12, 12), (12, 0)]
        )
        drum("Base", "Copper", (0, 0, 12), 14, 2)
        drum("Ram", "Iron", (0, 0, 12), 7, 14)
        drum("Crown", "Brass", ORIGIN, 13, 2)
        drum("Crown", "Lamp", (0, 0, 8), 7, 7)
        model.lathe("Crown", "Copper", ORIGIN, [(14, 0), (14, 14), (17, 11), (22, 4), (22, 0)])
        if model.lod < 2:
            for i in range(6):
                a = tau * i / 6
                drum("Crown", "Iron", (10 * cos(a), 10 * sin(a), 8), 1, 7, sides=6)
                drum("Base", "Brass", (0, 0, 4 - 3 * i), 12.5, 0.5)

    model.save(directory, draw)


def gauge(directory):
    model = Model("Watch")
    model.bone("Case", None, ORIGIN)
    model.bone("Needle", "Case", (4, 0, 0))
    model.clip("Pressure", 2, [("Needle", "x", lambda t: 60 * sin(tau * t))])

    def draw():
        drum = model.drum
        drum("Case", "Brass", ORIGIN, 8, 2, "x")
        drum("Case", "Porcelain", (2, 0, 0), 6, 1, "x")
        drum("Needle", "Lamp", (0, 0, 2), 0.7, 3, sides=6)
        drum("Needle", "Iron", ORIGIN, 1, 1, "x")

    model.save(directory, draw)


def materials(directory):
    """A small baked highlight and edge shading keep unlit surfaces legible."""
    commands = []
    for name, color in PALETTE.items():
        shader, texture = "Harbor" + name, "Tile" + name
        pixels = bytearray(struct.pack("<BBB5xHHHHBB", 0, 0, 2, 0, 0, 64, 64, 24, 32))
        for y in range(64):
            for x in range(64):
                v = (
                    0.74
                    + 0.13 * cos(tau * x / 64)
                    + 0.10 * sin(tau * y / 128)
                    + 0.12 * cos(3 * tau * x / 64) ** 12
                )
                if name == "Lamp":
                    v = 1
                pixels.extend(min(255, round(c * v)) for c in reversed(color))
        (directory / (texture + ".tga")).write_bytes(pixels)
        ref = f"Texture'HarborWorks.HarborFinish.{texture}'"
        props = f"Diffuse={ref}\nEmissive={ref}\nEmissiveBrightness=1\nSpecularCubeMapBrightness=0\nTwoSided=True\n"
        (directory / (shader + ".props")).write_text(props, encoding="ascii")
        commands.append(
            f"#exec TEXTURE IMPORT PACKAGE=HarborWorks GROUP=HarborFinish NAME={texture} FILE=..\\HarborWorks\\Art\\{texture}.tga MIPS=1"
        )
        commands.append(
            f"#exec NEWMATERIAL CLASS=Shader PACKAGE=HarborWorks.HarborFinish NAME={shader} PROPS=..\\HarborWorks\\Art\\{shader}.props"
        )
    return commands


def build(destination):
    source = Path(__file__).resolve().parent
    package = destination / "HarborWorks"
    package.mkdir()
    classes = package / "Classes"
    art = package / "Art"
    classes.mkdir()
    art.mkdir()
    sentry(art)
    beacon(art)
    gauge(art)
    imports = materials(art)
    for name in ("Sentry", "Watch", "Beacon"):
        group = "HarborWorks.Harbor" + name + "Rig"
        imports.append(
            f"#exec SKELETALMESH IMPORT PACKAGE={group} NAME=Body FILE=..\\HarborWorks\\Art\\{name}.gltf"
        )
        if name != "Watch":
            imports.append(
                f"#exec SKELETALMESH RAGDOLL MESH={group}.Body FILE=..\\HarborWorks\\Art\\{name}.txt"
            )
    shutil.copyfile(source / "Patrol.txt", art / "Patrol.txt")
    for name in ("HarborGauge", "HarborSentry", "HarborBeacon"):
        text = (source / (name + ".uc")).read_text(encoding="ascii")
        text = text.replace("// Insert material and model imports here.", "\n".join(imports))
        (classes / (name + ".uc")).write_text(text, encoding="ascii")
    print("Created", package)
    print("Compile the package in SDK Manager before starting the editor.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, help="Selected SDK workspace with no HarborWorks folder")
    args = parser.parse_args()
    if not args.workspace.is_dir():
        parser.error("Choose an existing workspace.")
    if (args.workspace / "HarborWorks").exists() or (args.workspace / "System/HarborWorks.u").exists():
        parser.error("Choose a workspace without a HarborWorks package.")
    build(args.workspace)
