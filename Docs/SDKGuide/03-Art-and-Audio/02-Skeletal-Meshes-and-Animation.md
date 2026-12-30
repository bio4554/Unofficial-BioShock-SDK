# Skeletal Meshes and Animation

[SDK Guide](../README.md) / [Art and Audio](README.md)

This document tells you how to put a character or an animated prop of your own into the
BioShock editor. It explains what a skeletal mesh is in BioShock. Then it tells you how to:

- [build the Harbor Watch example](#build-the-harbor-watch-example)
- prepare and export the model in Blender
- import it in the Animation browser
- [edit and check individual clips](#edit-individual-clips)
- [rebuild a skeletal package from editable files](#rebuild-a-skeletal-package-from-editable-files)
- [edit levels of detail and material slots](#edit-levels-of-detail-and-material-slots)
- [edit the Bouncer mesh](#edit-the-bouncer-mesh)
- [add an action to the Bouncer or hands](#add-an-action-to-the-bouncer-or-hands)
- place it in a map.

It also lists what the importer does not support.

## What a skeletal mesh is in BioShock

A skeletal mesh is three objects that live together in one package group:

- The mesh: the vertices, the skin weights, the sockets and the material slots.
- The animation package: the skeleton (the bones, their order and their bind pose) and the
  clips. A clip is one animation. Each clip has a name. The game and the scripts refer to a
  clip by that name.
- The metadata: one record per skeleton and one per clip. They hold the pose markers, the
  notifies and the playback settings. A new clip can carry
  [timed notifies in glTF](#store-notifies-in-gltf) or start with an empty list.

One skeleton per group. Every mesh in a group shares the group's animation package. Put each
character or prop in a group of its own.

The game's own characters and weapons have this structure. A mesh imported from a glTF file is
the same kind of object as a mesh of the game.

## The Animation browser

Open the Animation browser from the View menu, the toolbar or the Master Browser. It has three
lists at the top: Package, Mesh and Animation Set. The Animation Set list is for the animation
sets of the original Unreal Engine. A BioShock mesh does not use it. The list on the right
holds the clips of the selected mesh. Each line is one clip, with its number of frames in
brackets.

The 2007 and Legacy Edition content libraries each combine animation groups
from all levels in their own game. The 2007 preview and glTF export
read both wavelet and interleaved clips. For example, the Rosie package
includes the interleaved action `MG_Fidget_A_agg_mid`. Legacy Edition
uses spline clips.
For example, open `Content\NEWPlayerHands.pkg` and look for
`CS_PlasmidInjection` from Welcome to Rapture. Each level still decides which
groups the game keeps loaded. See [Spawning AI](../05-Gameplay-Systems/04-Spawning-AI.md) for
`RequiredAnimationGroups`.

| Control | Effect |
| --- | --- |
| Package list | Selects a loaded package. Use File > Open to load a package from `Content\`. |
| Mesh list | Selects a mesh of the package. The viewport shows it. |
| Clip list | Selects a clip. The viewport plays it. |
| Play/pause, Goto start frame, Goto last frame, advance one frame, back one frame, toggle looping | The playback controls under the viewport. |
| The scrub bar | Drags to a time in the clip. The marks on it show the clip's notifies and pose markers. You cannot edit them here. |
| View > RefPose | Shows the mesh in its bind pose. |
| Cycle through the LOD mesh levels | Forces level zero, then each lower detail in order. Cycle once past the last level to return to automatic selection. |
| View > Rig tools | Inspect joints and settings, change clips and edit the rig. |
| View > Influences, Bounds, Wireframe | Show skin weights, bounds or mesh edges. |
| View > Lit, View > Unlit | Lit draws the mesh with a light that follows the camera and a grey ambient. Unlit draws the textures without shading. |
| View > Sync Level Actors | Plays the selected clip on every actor in the map that uses the selected mesh. Turn it off to return those actors to their placed pose. |
| Mesh > Mesh properties | The mesh's properties, among them the Materials slots. |

### Inspect and edit a rig

Open **View > Rig tools** with a BioShock mesh selected. **Mesh and
sockets** lists the levels, section counts, display factors, surface
slots, socket parents, hit regions and physical shapes. **Skeleton and
bind poses** shows joint indices, parents and local transforms. **Animation
clips** shows group membership, frame counts, compression and track
bindings. Use **Timed notifies** to check event times. Select a clip
under **Gameplay metadata** to see its flags and keywords. Use
**Ragdoll bodies** to inspect masses, filters and joint types.

To make a slower test clip, choose **Duplicate clip**, pick an existing
clip and enter `NAME=SlowWalk DURATION=2` in **Settings**. Click **Apply**.
The list updates after a successful edit. Switch to **Edit clip metadata**,
choose the new clip and enter `KEYWORDS=Locomotion`. Check it again with
**Gameplay metadata**. The settings field takes just the arguments of
the [clip](#edit-individual-clips), [notify](#add-timed-notifies) or
[metadata](#set-up-gameplay-metadata) command. Use the file field
for replacement clips, complete layouts and bulk metadata edits.
Close the dialog to play the result.

All users of a skeleton share its clips and rig settings. Keep a backup.
Use **File > Save** for your own package. For a script package, keep
the model, layout and import directives with the class sources and
compile again. For library content, work on a private copy and use
the [project's Content folder](#bake-a-map-with-the-edited-body).

Use the **View** menu to check one overlay at a time. The switches can
be combined. **Hide rig overlays** clears them.

| Overlay | What to check |
| --- | --- |
| Bones and BoneNames | Blue lines join the animated joints. Turn on both to label them. |
| Sockets | A yellow marker and local axes follow the attachment. Red, green and blue show X, Y and Z. |
| Bone hit boxes | Red edges follow the moving hit regions and attached hit meshes. |
| Rigid body | Green edges show the independent rigid collision at rest. |
| Ragdoll and joints | Orange shapes and pale joint guides show the physical layout at rest. |
| Bone mappings | Violet links connect the physical and detailed skeletons in the reference pose. |
| Root movement | The turquoise path shows extracted movement. Scrub to follow the position and direction. |

The browser samples animation and draws the stored physics layout. Test
contacts, tracking, player damage and recovery in the game.

## Build the Harbor Watch example

[Harbor Watch](../Examples/Animation/HarborWorks/build_models.py) makes
a clockwork guard, a telescoping signal beacon and a pressure gauge.
All three have their own joints, actions, surfaces and three levels of
detail. The generator includes the model dimensions and animation curves.
It needs Python 3.10 or later with no extra packages.

1. Complete SDK setup and close UnrealEd. Open PowerShell. Set `$sdk`
   to your main SDK folder. For Steam Legacy Edition set `$work` to
   `"$sdk\Legacy"` instead. Start with no existing HarborWorks package.
2. Run the generator once per workspace.

```powershell
$sdk = 'C:\BioShockSDK'
$work = $sdk
$sample = "$sdk\SDKGuide\Examples\Animation\HarborWorks"
py -3 "$sample\build_models.py" $work
```

3. In SDK Manager choose the matching game. Use **Compile scripts** for
   `HarborWorks`. The class [HarborGauge](../Examples/Animation/HarborWorks/HarborGauge.uc)
   gets the import commands when the generator writes it. Check the build
   log for missing materials, invalid joints or class errors. The compiled
   file is `System\HarborWorks.u`.
4. In the Actor Class browser open the compiled package. Choose a clear,
   flat floor with a PlayerStart. Place [HarborSentry](../Examples/Animation/HarborWorks/HarborSentry.uc)
   about 300 units from the start, with its origin 67 units above the
   floor. Place [HarborBeacon](../Examples/Animation/HarborWorks/HarborBeacon.uc)
   beside the guard's route, with its origin 30 units above the floor.
5. Build, check and save the map. [Bake a playable map](../02-Level-Design/06-Build-Save-Bake-and-Play.md).
   Keep the classes and art together for changes or for another installation.
   Compile the package there before opening the map.

The guard closes on the player using the 80-unit stride in `Patrol`.
It tracks a visible target and swings an arm at close range. The four
foot events set planting times. [Patrol.txt](../Examples/Animation/HarborWorks/Patrol.txt)
sets the head, aim poses, legs, linked joints, hit reaction and clip
keywords. Use the **Harbor** category in actor properties to change
reach, damage, detection distance and charge. The guard is intended
for a clear corridor. It does not plan a route around walls.

A head hit costs two charges. Other hits cost one. The guard falls,
then rises after three seconds if it has any charge left. The beacon
lifts and rotates its lamp. Send it a Trigger event to knock it over
and a second one to reset it. Watch the two gauge needles move while
the gauges stay attached to the hand and lamp.

### Open the models in Blender

The generator writes the source glTF files, ragdoll layouts, shader
settings and textures to `HarborWorks\Art`. To make three editable
projects, use [open_models.py](../Examples/Animation/HarborWorks/open_models.py)
in Blender 5.0. Run this from PowerShell using the same variables as
above. Adjust the Blender path for your installation.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe'
& $blender --background --factory-startup --python-exit-code 1 --python "$sample\open_models.py" -- "$work\HarborWorks\Art"
```

Open `Sentry.blend`, `Beacon.blend` or `Watch.blend` in the Art folder.
Use the Outliner to reveal the hidden armature, hit boxes and lower
detail levels. The script refuses to replace existing projects.
Use **Custom Properties** on export to keep the clip and LOD settings.
Keep the external layout and metadata files with your changes and
check the imported skeleton before reusing a physics layout.

## Prepare the model in Blender

For a new Legacy Edition rig, import into a new package. The
editor writes a Havok 2012.2 skeleton and normal-blend spline clips. Choose
unique clip names and use printable ASCII for joint, clip and group names.
The Animation browser's file import replaces the clip set, so include every
clip you want to keep and use the same joint order. For one action, use
[the clip commands](#edit-individual-clips). A stock Legacy level retains its own
animation packs when you save or bake it. Adding a clip to the library
alone will not add it to a stock level.

Legacy playback checks covered timed events and a scripted prop with a
512-pose clip at 30 fps. For longer clips, watch the prop in game as it
crosses frames 255 and 510 (8.5 and 17 seconds at 30 fps). These are the
first two boundaries between compression blocks. Check the last pose too.
Supply [a physics layout](#build-an-articulated-ragdoll) to create a ragdoll.
The mesh alone supplies neither extracted motion nor a physics cache.

The importer reads glTF 2.0. Blender exports it directly with File > Export > glTF 2.0. Other
tools that write glTF 2.0 work the same way. The rules below apply to the file, not to
Blender.

The scene:

- Use one armature and an Armature modifier on each mesh. For automatic
  detail reduction, use one mesh object with a name such as `Body`.
  To supply your own levels of detail (LODs), use one to four objects
  named `Body_LOD0`, `Body_LOD1` and so on without gaps. Use the same
  prefix, object transform and skin on every level. The highest detail
  is level zero. A single `Body_LOD0` gives you one level without automatic
  reductions. Join separate parts of the same detail level before export.
- To specify transitions on named LODs, use numeric Blender object custom
  properties `bio_display_factor` and `bio_hysteresis`. Enable Custom
  Properties at export. A higher display factor switches to the next
  lower detail sooner as you move away. Hysteresis separates the outward
  threshold from the return threshold. Display factors decrease from level zero. The
  defaults are 1, 0.5, 0.3 and 0.17, with hysteresis 0.02. Use nonnegative
  values. Test the transitions in game with your intended actor scale.
- Apply the rotation and the scale of the mesh and of the armature (Object > Apply). The
  importer takes the bind pose from the skin's bind matrices. It takes the vertices as they are
  in the bind pose. When the rest pose of the file does not agree with the bind matrices, the
  importer writes a warning in the log.
- Faces of any size. The exporter triangulates.

The skeleton:

- One root bone. The skeleton takes its name from the root bone.
- Bone names use letters, digits, `_` and `-`. A space becomes `_`. The importer drops any
  other character. After that, every name must be different from every other name.
- At most 255 bones.

The skin:

- Give every vertex one to four nonzero weights that sum to one. In
  Blender, use Limit Total with 4 and Normalize All before export. A
  single influence gives a rigid vertex. The importer rejects extra
  influence sets, invalid joint indices and unweighted vertices.
- Use a single UV set. Export normals and tangents to preserve the shading
  at seams. The importer builds the missing axes if you omit them.
- Each level supports 65,535 vertices and 65,535 triangles. Material
  boundaries can split vertices. A section's first index also needs
  to fit in 16 bits. If UCC reports an offset above the limit, reduce
  the earlier sections or use fewer material slots.

Sockets:

- A socket is a point on a bone where the game attaches things. To make one, add an Empty,
  parent it to a bone, and name it `SOCKET_<name>`. It becomes the socket `<name>` on that
  bone.

Materials:

- Each material of the mesh becomes one material slot. The importer looks for a loaded material
  with the Blender material's name. Then it tries the name of the base colour texture. Then it
  tries that texture's file name without path and extension. Open the package that holds your
  materials before you import. A slot that finds nothing stays empty. Set it afterwards in
  Mesh > Mesh properties.

Animations:

- Set the scene frame rate to 30. Every action in the file becomes one clip with the name of
  the action. You write the clip names in the actor's properties later. Choose them as you
  would type them there.
- A clip plays for the length of its keys. The game decides whether a clip loops. The file does
  not.
- Movement stays on the root unless you [extract it](#extract-movement-from-a-root-joint).
- Blender timeline markers do not automatically become game events. You can
  [store notifies in glTF](#store-notifies-in-gltf) or add them after import.

Size:

- One glTF unit is one Unreal unit. To change this, set a Scale in the import dialog. Blender's
  exporter writes the numbers you modelled with. The player's collision cylinder is 136 units
  tall. Compare the imported mesh with a mesh of the game in the Animation browser before you
  decide on a scale.

The importer does not support morph targets or Draco
compression. When you supply more than one skinned object, name and
order them as detail levels of the same mesh.

## Add collision boxes to a new character

Both editions build collision from the same glTF file as your character.
Import the file separately in each edition. You can skip this step for
a mesh that needs no collision.

1. In Blender, put the armature in its rest pose. Add an **Empty > Cube**
   and leave its display size at **1**. Blender omits the display size
   from glTF. Use object scale to size the box.
2. Parent the Empty directly to the bone that should register a hit.
   Name it `SKBOX_Torso` for a chest or `SKBOX_Generic` for a general hit.
   The name sets the hit region. The parent selects the bone.
3. Move, rotate and scale the Empty to fit. Scale gives the half sizes.
   With import Scale 10, a Cube Empty scaled to (1, 2, 0.5) spans
   20 by 40 by 10 Unreal units along its own axes. Mirroring a helper
   is fine. Keep the bones at unit scale in the bind pose.
4. Duplicate the Empty for more boxes. For example, `SKBOX_LeftArm_upper`
   and `SKBOX_LeftArm.001` can share a bone. Include the Empties in the
   export selection. Animate the bones and leave the Empties unkeyed.
5. Import the file with **File > Mesh import** in the Animation browser
   or with `SKELETALMESH IMPORT` in UCC. Both build the boxes automatically.

Use one of `None`, `Generic`, `Head`, `Torso`, `LeftArm`, `RightArm`,
`LeftLeg`, `RightLeg` or `MachineFuse` after `SKBOX_`. You can add a
label after an underscore or dot. Use one shared skin across the LODs, unique bone
names of up to 63 characters and up to 256 boxes. Give each box three
perpendicular axes and a half size of at least 0.1 Unreal units on
each axis. Keep sockets and collision bones differently named.

The package stores bone hit boxes, triangle lists for projected effects
and a rigid physics shape in the bind pose. The helpers add no visible
geometry. This workflow creates no ragdoll. To assign a hit material, add
a string custom property named `bio_hit_material` on the Empty. Use a
material name in the destination group or a full path to a loaded material.

A browser GLB export includes the boxes. Enable **Custom Properties** on
export from Blender to retain their order, hit materials and independent
rigid shape. An unbound box exports as a detached Empty with the original
name in `bio_unbound_joint`. Parent it to the intended joint before import.
The mesh object's `bio_collision` string stores any static hit links and
rigid shapes in Unreal units at import scale 1. Keep these properties when
adjusting the hit boxes alone. To regenerate a matching rigid body, replace
the part starting with `Proxy` with `Proxy Auto`. Without that custom property
the importer generates a rigid box for each helper. Without helpers or the
custom property, import removes collision. Keep your Blender file.

In both games, a bone trace follows the animated boxes. A loose
physics object keeps its rigid shape as the limbs move. Set the actor
up for the interaction you need. Test near misses with the limb bent
and extended. Keep moves that extend the reach in the file used for
mesh import. The importer expands the mesh bounds from the collision
boxes at the sampled poses. Reimport the mesh if you later add a clip
that reaches farther. Check the silhouette at a distance too.

## Build an articulated ragdoll

Use a ragdoll for connected rigid bodies that can take over from
animation. The detailed skeleton drives the skin. The smaller physics
skeleton carries the bodies. Two mappings transfer poses between them.
A package can share one rig across multiple meshes. A ragdoll change
applies to every user of that rig. Keep a saved copy before editing.

For a three-part signal, make a chain of three joints named `Base`,
`Beam` and `Tip` with identity rotations. Place the first at the origin,
the next 24 Unreal units up and the last 24 units above that. Use one
Unreal unit per imported unit. Save the following layout as `Body.txt`.

```text
RagdollV1
Motor -100 100 0.8 1 5 0.2
Collision 0 1 1
Bodies 3
Body Base Base -1 0 0 0 0 0 0 1
Mass 4 0 0 0
Inertia 0 0 0
Material 0.3 0.2
Shapes 1 Box 8 5 10
Body Beam Beam 0 0 0 0 0 0 0 1
Mass 2 0 0 0
Inertia 0 0 0
Material 0.3 0.2
Shapes 1 Capsule 0 0 -6 0 0 6 4
Joint Limited 0 0 -12 0 0 0 1 1 -60 60
Body Tip Tip 1 0 0 0 0 0 0 1
Mass 1 0 0 0
Inertia 0 0 0
Material 0.3 0.2
Shapes 1 Sphere 0 0 0 6
Joint Ball 0 0 -12 0 0 0 1 1 -20 20 60 -35 35
Automatic
```

In Blender, add a string custom property named `bio_ragdoll` to the
skinned object at the highest detail level. Set its value to the layout
text. You can put it on one line with spaces between fields. Export
with **Custom Properties** enabled and import at scale 1. Keep the
layout with your source. An ordinary browser GLB export does not
reconstruct the ragdoll description.

Alternatively, after importing the mesh, run the command in the editor
or use a `#exec` line in a script package. Replace the sample mesh path.
The file path below is relative to the workspace's `System` folder.

```text
SKELETALMESH RAGDOLL MESH=MyMod.Signal.Body FILE=..\Body.txt
SKELETALMESH RAGDOLL LIST MESH=MyMod.Signal.Body
```

Use **Save Package** after verifying the result. To replace an existing
ragdoll, supply a complete layout. To remove it, use a file containing
only `Remove`. For a rig edit that moves a mapped joint, remove the old
ragdoll first, edit the rig, then build the new ragdoll. Keep these
operations together in [an ordered package build](#keep-edits-with-a-rebuilt-package).

### Read the body and joint fields

Use Unreal X, Y, Z axes and Unreal units for distances. A transform
has three translation values followed by a unit quaternion in X, Y, Z,
W order. Keep rest scales at one. Write angles in degrees.

- `Motor` sets minimum and maximum force, tau, damping, proportional
  recovery velocity and constant recovery velocity. `Collision` sets
  the layer (0-31), system group (1-65535) and self-collision switch.
  With 1, adjacent bodies ignore each other. With 0 all bodies in the
  group ignore each other.
- Use 1 to 31 bodies. `Body` sets the physics joint name, the detailed
  joint used to place it, the parent body index and an offset transform
  in the detailed joint's frame. Number bodies from zero, parent first.
  The root alone has parent -1.
- `Mass` gives kilograms and the body-local center of mass. `Inertia`
  supplies the three principal moments in kg m^2 along the local axes.
  Three zeros estimate them from a uniform box enclosing the shapes.
  `Material` sets friction and restitution.
- After `Shapes`, supply the number of shapes and that many definitions,
  up to 64. `Box` takes half sizes. `BoxAt` takes half sizes and a
  transform. `Sphere` takes a center and radius. `Capsule` and
  `Cylinder` take two endpoints and a radius. For `Hull`, give a count
  and 4 to 64 XYZ points enclosing a volume. All are in body space.
- After each non-root body, write `Joint`, its type and a transform
  locating the joint in the child body. The cooker derives the matching
  parent frame. A `Hinge` turns freely about the joint X axis. A
  `Limited` hinge adds friction torque and minimum and maximum angles.
  A `Ball` joint takes friction torque, minimum and maximum twist, cone
  angle, then minimum and maximum plane angles. Include zero in the
  permitted angle ranges.
- `Automatic` pairs each body with its placement joint in both directions.
  To choose other links, replace it with `Forward N` and N mapping rows,
  then `Reverse M` and M rows. Forward goes from detailed to physics
  joints and Reverse goes back. Use `Simple Source Target` or
  `Chain SourceStart TargetStart SourceEnd TargetEnd`. Each end must
  descend from its start. A joint may participate in several links.
  Unmapped destination joints retain local motion.

### Edit an existing physics rig

Use `RAGDOLL LIST` to find physics joint names. For small changes, keep
the original mapping, body order and clip data. A file beginning with
`RagdollEditV1` and a count applies that many changes. For example, after
checking the Bouncer's joint names, try these two changes.

```text
RagdollEditV1 2
Mass Bip01_Pelvis 125
Limits Bip01_R_Thigh -20 20 48 -15 28
```

For a named body, `Mass` takes kilograms and rescales the existing inertia.
`Inertia` takes three positive principal moments. `Center` sets a local XYZ
center of mass. `Radius` resizes a direct sphere or capsule. Check inertia
after a shape change. `Material` takes friction and restitution. `Filter`
takes layer, group, subsystem and ignored subsystem numbers. `Limits`
sets angles on the child's joint in the order above. Use each operation
once per body.

### Check the actor in game

A plain Actor needs to request ragdoll support. Override its animation
capabilities event and include the original flags.

```uc
event int GetDesiredAnimationCapabilities()
{
    return Super.GetDesiredAnimationCapabilities() | kDAC_Ragdoll;
}
```

Test `GetRagdoll()` after play begins. Check the starting pose and any
equipment sockets. Use `SetMotorsEnabled(false, 0)` and `Fall(false)`
on the ragdoll. For a drop from rest, wake the actor with
`HavokActivate(true)` and give it an initial velocity with
`HavokSetLinearVelocityAll(vect(0,0,-110))`. This avoids immediate sleep
in Legacy. Check the fall and the settled pose before using
`SetMotorsEnabled(true, 0.5)` and `Rise(true)` for an immediate return.
A character that plays a get-up action also needs its own pose and
animation setup.

Both games replace the stored motor with a runtime motor. They also set
body quality, damping, friction and collision filtering during play.
Check `Physics.ini` defaults and any skeleton-specific overrides. Use the
actor's strength and state controls for the live movement test. Changing
a stored motor does not tune the game's rise behavior.

## Export from Blender

In File > Export > glTF 2.0 (the option names are Blender's, and a newer version can group
them differently):

1. Format: glTF Binary (`.glb`).
2. Include: Selected Objects when the scene holds other things. Enable Custom
   Properties for collision helpers, LOD settings and action notifies.
3. Transform: +Y Up (the default).
4. Mesh: Apply Modifiers on. Compression off.
5. Skinning: Include All Bone Influences off, so that the file holds four weights per vertex.
6. Animation: on, with sampling of every frame on (Always Sample Animations). Blender exports
   the active action of the armature and the actions on its NLA tracks. Push each action you
   want as a clip down to an NLA track.

## Import a skeletal mesh

Start with a working map in a [mod project](../07-Mod-Development/02-Mod-Projects.md#share-content-between-maps).
Create a `Content` folder beside the `.bsproject` file for your packages.

1. Open the packages that hold your materials, in the Texture browser.
2. Open the Animation browser.
3. Click File > Mesh import.
4. Select a `.glb` or `.gltf` file. A `.gltf` needs its `.bin` file beside it.
5. In the Import Skeletal Mesh dialog, enter a new package name and a mesh name.
   Use Group to organize rigs in the same package. For example, Package
   `MyMod`, Group `Machines.Rig` and Name `Body` give the mesh the path
   `MyMod.Machines.Rig.Body`. Leave Group blank to put the mesh directly
   in the package. The mesh name defaults to the file name.
6. Set Scale, Clip group and Rate when the defaults do not fit. Scale multiplies the file's
   units on the way in. Clip group is the name the game uses to group the clips of a skeleton.
   The game's own weapons use `Default`. Rate applies only to a file with keys that are not
   evenly spaced. A file with one key per frame plays with one frame per key.
7. To import the mesh and the skeleton without clips, clear "Import the file's animations as
   clips".
8. Click OK.

The browser shows the new mesh in its bind pose. The clip list shows the file's animations.
Select one and press Play/pause.

9. Click Mesh > Mesh properties and expand Materials. Set each empty slot with the Use button
   and a material selected in the Texture browser.
10. Click File > Save and keep the suggested package name and `.pkg`
    extension. Save the file in your project's `Content\` folder. The
    example above creates `Content\MyMod.pkg`. Keep the file there so the
    editor can find the mesh when you reopen a working map.

The log window lists what the importer read: the vertices, the triangles, the bones, the
sockets and the clips. It also lists every warning.

## Edit the skeleton and sockets

Load a copy of your complete package. In the command box, list the
hierarchy, local bind transforms, mesh users and socket names.

```
SKELETALMESH RIG LIST MESH=MyMod.Robot.Body
```

Bone changes apply to **every mesh sharing this skeleton**. Socket
changes apply to the selected mesh. Put the edits in a text file. For
example, for a three-bone prop with Root, Arm and an unused Spare, save
these lines as `Rig.txt`.

```
RENAME Arm Rotor
ADD Pivot Root 0 0 10 0 0 0 1
PARENT Rotor Pivot
BIND Rotor 0 0 6 0 0 0 1
REMOVE Spare
ORDER Root Pivot Rotor
SOCKET SignalPoint Rotor 2 0 0 0 0 0 1
```

Apply the file, using your own path. Use the same command after a
skeletal mesh import in a script package with a leading `#exec`.

```
SKELETALMESH RIG MESH=MyMod.Robot.Body FILE=..\Rig.txt
```

- The last seven values in `ADD`, `BIND` and `SOCKET` give the local
  translation in Unreal units and a unit quaternion in X Y Z W order.
  The example uses identity rotations. `BIND` preserves scale.
- `PARENT` keeps the local transform, so the joint moves with its new
  parent. Use `ORDER` to list all bones once with every parent before
  its children and the original root first. Use up to 256 bones.
- `SOCKET` creates or replaces an alias and its transform. Use
  `UNSOCKET SignalPoint` to remove one. Check any scripts and maps that
  use old names, including maps outside the current editor session.
- Keep bones referenced by skin weights, clips, attachments and physics.
  Keep the parent and bind chain of mapped ragdoll bones, and keep
  linked paths connected to their common ancestor. If validation
  fails, correct the text file and apply it again. The mesh and its
  shared users keep the previous data on failure.

Save the package and reopen it. Inspect the hierarchy, sockets and
animations on each mesh. A bind change preserves the existing animation
keys. To adapt motion to a new rest pose, transfer the original action.

### Transfer an action from a different skeleton

Keep the original glTF file with its source rest pose. Create a text file
with one source and target bone per line. Use the names from `RIG LIST`
and replace spaces in glTF joint names with underscores. Include every
animated source joint. Use each source and target at most once. You can
skip helper joints, provided the remaining parent relationships match.

```
Base Root
Tip Rotor 0 0 0.70710678 0.70710678 2
```

The optional five numbers rotate the motion axes from the source's local
rest frame into the target's frame, then scale the translation distance.
This example rotates Tip's motion 90 degrees about Z and doubles the travel.
Omit all five for matching axes and distance. The importer rejects shear.
For a normal action the importer applies the change from the source rest
pose to the target rest pose. An additive action already contains deltas.

```
SKELETALMESH CLIP ADD MESH=MyMod.Robot.Body CLIP=Slide FILE=..\Vane.glb ACTION=Sweep MAP=..\Bones.txt
```

## Set up gameplay metadata

Work on a complete source package. These settings belong to the shared
rig and its clips. An actor still needs the corresponding game behavior.
For example, an actor can request an aim pose tracker or foot IK in
`GetDesiredAnimationCapabilities()`.

Enter these commands in UnrealEd, or add `#exec` after the mesh import
in a script package. Use the ordinary mesh path with `LIST` to inspect
an older map's level-owned rig. For external rigs, save edits to the
project package. Close the editor before replacing it with a new build.

~~~
SKELETALMESH METADATA LIST MESH=MyMod.Robot.Body CLIP=Walk
SKELETALMESH METADATA MESH=MyMod.Robot.Body CLIP=Walk KEYWORDS=Locomotion,Walk REFERENCE=Stand
SKELETALMESH METADATA MESH=MyMod.Robot.Body FILE=..\Gameplay.txt
~~~

Quote an entire argument containing spaces, for example
`"FILE=C:\My Project\Gameplay.txt"`. For a source build place the
text file under `Actions` and add
`METADATA MESH=MyMod.Robot.Body FILE=Gameplay.txt` to `ClipEdits.txt`.
Apply the file with [the same rebuild command](#keep-edits-with-a-rebuilt-package).
A failed metadata edit leaves the previous settings in place.

### Choose bones and transitions

Use actual bone names from `SKELETALMESH RIG LIST`. A setup file for
a rig with shoulders, hands, a head and a common chest bone could
contain the following lines.

~~~
HEAD Head 1.25
MATCH Root HandL HandR
HIT Chest Head 0.05 0.12 0.4 24 30 55
IMPACT 1 0.15
EASE 0.05 0.8 0 0.4 0 0.7 24 0 0.6 2
LINK Grip Chest HandL HandR
DEFAULTLINK Grip
~~~

- `HEAD` selects the tracked joint and an optional angular limit in radians.
  Use `HEAD None` to clear it. A newly imported skeleton with no
  `Bip01_Head` starts without a designated head.
- `MATCH` selects three distinct high bones for matching a recovery
  pose, the root and two references. Choose references that define a
  stable orientation. Use `MATCH None` to clear them. Recovery also
  needs the actor's ragdoll, movement and get-up clips.
- `HIT` selects the inclusive chain for quick hit reactions. Put the
  ancestor first. The example also sets the initial time, two random
  timing bounds and three angles in degrees. Omit all six to keep the
  existing tuning. `HIT None` disables this chain. `IMPACT` sets a
  force scale and a positive application time in seconds.
- `EASE` sets per-track transition times. Enter the minimum and maximum
  in seconds for the whole transition, the pair for rotation from zero
  to half a turn, then the pair for translation and the distance in
  Unreal units, then the pair for scale and a scale ratio above one.
  The largest contribution sets the time within the overall limits.
- `LINK` names a setup, a common ancestor and one or more distinct
  descendants. During per-track easing the connected joints use the
  longest time in their set. The editor derives the paths and indices
  after reordering. Select a setup with `DEFAULTLINK`. To remove this
  one, use `DEFAULTLINK None` and `REMOVE LINK Grip`.

### Ground contact and aiming

For each foot, enter a zero-based index followed by a connected hip,
knee and ankle. Give the toe joint or `None`. Use the next index to
append a foot. Set the placement controls and at least one foot together.

~~~
FOOTSET 160 0.7 60
FOOT 0 Hip Knee Ankle Toe 1 0 0 0 6 -4 0 4 12 75 -55 0.6 0.1 0.35 0.75 0.25 -0.8 0.9 40 95
~~~

`FOOTSET` gives the vertical correction limit, the ground adjustment gain
from zero to one, and the limit for that adjustment. The twenty numbers
after the toe on each `FOOT` line are in solver order.

| Values | Meaning |
| --- | --- |
| 1–3 | Unit hinge axis in the knee's local coordinates |
| 4–6 | Foot endpoint in ankle-local coordinates |
| 7–9 | Reference ground, planted ankle and raised ankle heights |
| 10–11 | Upper and lower signed limits |
| 12–16 | Five solver gains between zero and one |
| 17–18 | Two additional tuning values. Preserve them when adjusting an existing foot. |
| 19–20 | Upward and downward ground probe distances |

Keep foot indices in sync with the `FootIdx` values of
`Engine.AnimNotify_FootIK` events. Use `FOOTSET None` to clear the
definitions after removing those events.

An aim setup names a joint and reference action. The next three
numbers give the local origin offset and the last two configure the
tracker. A pose names the setup, a unique pose label, an animation,
the sample time in seconds and signed pitch and yaw in Unreal rotation
units. Use distinct directions. This example samples five positions.

~~~
AIM Sight Chest Stand 4 3 2 16384 32768
POSE Sight Center Aim 0 0 0
POSE Sight High Aim 0.25 8192 0
POSE Sight Low Aim 0.5 -8192 0
POSE Sight Left Aim 0.75 0 -8192
POSE Sight Right Aim 1 0 8192
~~~

Apply the setup by name on the actor's aim pose tracker. Repeating a
label updates that pose. `REMOVE AIM Sight` removes the setup. Renaming a
clip updates these links. Retiming moves the sample times proportionally.

### Classify and select clips

~~~
CLIP Walk KEYWORDS=Locomotion,Walk REFERENCE=Stand WEIGHT=2.5 REPEATS=2,4 POOL=1
CLIP Swing UNWEIGHTED=1
GROUP Gestures OPTIONAL
~~~

- `KEYWORDS` replaces the ordered tag list. `REFERENCE` names the
  alternate clip used at low throttle. `LIST` shows the current lookup
  and time scale. For a missing or omitted alternate the original clip
  remains available. `RELATED` preserves a second clip link, including
  reciprocal references. It does not schedule a playback sequence.
  Use `None` to clear a field.
- `POOL` chooses one of two alternating locomotion pools, 0 or 1.
  `WEIGHT` is a positive selection weight and `REPEATS` gives the
  inclusive repeat range. `UNWEIGHTED=1` enables unweighted root motion.
  Use 0 to clear the flag. Both switches preserve unrelated flags.
  For an exact copy from another clip, `CLASSIFICATION` accepts the
  full flags value from 0 to 7 shown by `LIST`. Use it on its own
  instead of either switch.
- `GROUP` takes a group name and `ALWAYS` or `OPTIONAL`. The
  [level requests](#request-optional-groups-in-a-level) decide which
  optional groups travel with the map. Check that a needed fallback
  or aim clip will be present in each target level.

## Edit individual clips

Load your own package in UnrealEd and keep a backup. A clip edit applies
to **every mesh sharing that rig**. Enter one command at a time in the
bottom command box and check View > Log. For a script package, use the
same commands with `#exec` after importing the mesh. Substitute your mesh
path, clip names and file location in these examples.

```
SKELETALMESH CLIP LIST MESH=MyMod.Arms.HandMesh
SKELETALMESH CLIP DUPLICATE MESH=MyMod.Arms.HandMesh CLIP=Cast NAME=FastCast DURATION=0.8
SKELETALMESH CLIP RENAME MESH=MyMod.Arms.HandMesh CLIP=FastCast NAME=QuickCast
SKELETALMESH CLIP EDIT MESH=MyMod.Arms.HandMesh CLIP=QuickCast GROUP=Gestures UNLOAD=1
SKELETALMESH CLIP ADD MESH=MyMod.Arms.HandMesh CLIP=Wave FILE=..\Wave.glb ACTION=WaveAction RATE=30
SKELETALMESH CLIP REPLACE MESH=MyMod.Arms.HandMesh CLIP=Wave FILE=..\NewWave.glb ACTION=WaveAction
SKELETALMESH CLIP LIST MESH=MyMod.Arms.HandMesh CLIP=Wave
SKELETALMESH CLIP DELETE MESH=MyMod.Arms.HandMesh CLIP=QuickCast
```

- Use short identifiers for new clips and groups. Quote a whole argument
  containing spaces, for example `"FILE=C:\My Work\Wave.glb"`.
- `ADD` creates a clip. `REPLACE` keeps its name and imports the new motion.
  `ACTION` selects one animation in the file and defaults to `CLIP`. Use
  the same joint names and parent hierarchy or supply a
  [bone map](#transfer-an-action-from-a-different-skeleton). Only animated joints get
  tracks. Use linear keys and start at zero. An evenly spaced timeline
  keeps its samples. Otherwise UCC samples at 30 fps. Specify `RATE` to
  choose a new sampling frequency on import. For a clip with extracted
  movement or stored pose corrections, supply [the replacement tracks](#extract-movement-from-a-root-joint)
  along with the action.
- For existing tracks, `RATE` sets the speed by keeping the keys and
  changing the duration. Alternatively use `DURATION` in seconds. Existing
  notifies and track annotations move proportionally. Keep the default
  `BLEND=Normal` for absolute poses. Use `BLEND=Additive` only with motion
  prepared as a relative layer and test it over the intended base pose.
- `TRACKS=1,0` binds two tracks to bone 1 and bone 0, in that order.
  Use one distinct zero-based bone index per track. Inspect `LIST` first.
  This changes the binding without converting the motion to a new bind pose.
- `GROUP` chooses a clip's group. `UNLOAD=1` allows **the whole group**
  to be omitted when unused. `UNLOAD=0` keeps it resident. Check the
  groups requested by your map before relying on optional clips.
- Duplication copies the clip's notifies under new IDs. Renaming updates
  alternate clip links in the rig. Check scripts and actors for uses of
  the old name before renaming or deleting a clip. Save the package,
  reopen it and inspect the edited and unchanged clips.

### Extract movement from a root joint

Author a normal action with the root keyed on the first track. A walk
can move this joint forward 80 Unreal units over one second. Use one
of these commands with your own rig and file. The example creates three
versions so you can compare the pose with the movement.

```text
SKELETALMESH CLIP ADD MESH=MyMod.Robot.Body CLIP=Walk FILE=..\Stride.glb ACTION=Stride MOTION=XY
SKELETALMESH CLIP ADD MESH=MyMod.Robot.Body CLIP=March FILE=..\Stride.glb ACTION=Stride MOTION=InPlace
SKELETALMESH CLIP ADD MESH=MyMod.Robot.Body CLIP=RawWalk FILE=..\Stride.glb ACTION=Stride MOTION=Raw
```

- `MOTION=XY` puts horizontal movement in the clip's reference frame
  and retains vertical movement on the root. Select any combination
  of X, Y and Z in Unreal space. Use `XYZ` for a jump or lunge.
- Add `YAW=1` to extract the turn as well. For rotation alone use
  `MOTION=Yaw`. Supply enough keys for less than a half turn between
  samples. This preserves turns spanning multiple revolutions.
- `UP=0,0,1` and `FORWARD=1,0,0` are the default axes. Use perpendicular
  unit vectors to change the frame. Keep the forward axis away from
  vertical throughout a turn. `DISTANCESCALE=0.8` shortens extracted
  movement by 20 percent. It leaves the remaining pose unchanged.
- `MOTION=InPlace` removes horizontal travel and yaw without making a
  reference track. `MOTION=Raw` leaves movement on the root. A plain
  action without any extraction settings imports as Raw.

The same options work with `REPLACE`. To store the settings in a glTF
file instead, put them under the animation's `extras`. For example,
`{"bio_motion":"XY","bio_yaw":true,"bio_distance_scale":1}`.
The optional `bio_up` and `bio_forward` fields each take a three-number
array. Use either file settings or command settings for one action.
A browser export keeps the residual pose and the sampled reference frame
separately. Each `bio_motion_samples` row is XYZ displacement followed by
unwrapped yaw in radians. The first row is zero. Keep one row per pose.

Track-zero corrections adjust the pose independently of actor movement.
For example, put three lines in `Shift.txt` to raise the root 12 units at
the midpoint and return it at the end. Each line contains local XYZ,
a unit quaternion in XYZW order and XYZ scale.

```text
0 0 0 0 0 0 1 1 1 1
0 0 12 0 0 0 1 1 1 1
0 0 0 0 0 0 1 1 1 1
```

```text
SKELETALMESH CLIP EDIT MESH=MyMod.Robot.Body CLIP=Walk CORRECTIONS=..\Shift.txt
```

Use at least two rows for interpolation. Samples span the duration
uniformly. You can also supply these rows as an array of arrays under
`bio_corrections`. To remove the track, use `CORRECTIONS=None`. If the
clip previously had extracted movement or corrections, supply the
corresponding replacement settings explicitly. Avoid moving track zero
to a different bone.

Test both the actor and the skeleton. The animation browser displays the
pose. Actor travel depends on the game's locomotion and physics setup.
In a script use `GetAnimationAbsoluteMotion` at the midpoint and the end.
For the example Walk, expect 40 and 80 units of forward motion. Check the
actor's position during a loop, a turn and a transition to March.
Applying the reference displacement a second time doubles travel.

For a new scripted prop, include `kDAC_AnimationLocomotion` in
`GetDesiredAnimationCapabilities()` along with the parent class flags.
Use `SetPhysics(PHYS_RootMotion)` before playing a movement action on
channel zero. Keep normal pawn control separate from this scripted
movement. A blended turn can end at a different heading than a turn
played at full weight. Compare yaw modulo 65,536 Unreal rotation units.

### Request optional groups in a level

An animation group belongs to the rig. For example, if two actors use
`MyMod.Machines.Rig.Body`, open each actor's Animation properties and
put `Gestures` in `RequiredAnimationGroupsEditable` on whichever actors
need those actions. The lookup key is `Rig`, the package or subgroup
directly containing the mesh. Keep that name distinct across rigs when
using group requests in one level.

Save the working level. Run [editor.BioContentBake](../06-UnrealScript-and-UCC/03-UCC-Commandlet-Reference.md#editorbiocontentbake)
and check the log. Each `Animation request` identifies the package,
group and source. The baker combines level declarations, placed actors,
class defaults, direct scripted reactive spawns and the prepared AI
archetypes. An archetype's mesh overrides its class mesh. Check other
sources in the log if an optional group remains after you remove one
request. A declaration with no matching clip section can still appear
in the summary.

The baker includes permanent clips and each requested optional group
with its events. The full package remains available for editing. If an
older working map lacks a requested optional group, check whether the
rig is [embedded in that map](#keep-older-map-edits) before you change packages.

### Keep edits with a rebuilt package

After [exporting editable sources](#rebuild-a-skeletal-package-from-editable-files),
put `ClipEdits.txt` beside `Package.txt`. Use the commands above without
the leading `SKELETALMESH`. The builder reads `RIG`, `RAGDOLL`, `METADATA`, `CLIP` and `NOTIFY`
commands, one per line in order. Put rig edit files, bone maps and
animation files in the source folder's `Actions` subfolder and pass
their filenames. For example, use `RIG MESH=MyMod.Robot.Body FILE=Rig.txt`.
For example, in an exported AccGateAnim source folder, use these lines.

```
CLIP DUPLICATE MESH=AccGateAnim.AccGateAnimMesh CLIP=AccGateAnim_OPEN NAME=Turn GROUP=Door UNLOAD=1 DURATION=6
NOTIFY MESH=AccGateAnim.AccGateAnimMesh CLIP=Turn ID=GateMark CLASS=Engine.AnimNotify_PoseMarker PoseName=Open TIME=0.5
```

From the workspace's `System` folder, run the following command, replacing
`Gate` with your source folder. Move any previous build out of `Built` first.

```
ucc editor.BioExportPackage --build ..\Gate --clip-edits
```

UCC checks the original package, applies the edits and reloads the result
before publishing the package in `Built`. Keep the source manifest unchanged.

## Add timed notifies

A notify tells the actor playing a clip to do something at a particular
point in the animation. For example, the hands can use the selected ability
as the fingers open. The Animation browser shows the timing marks. The
game runs the action.

Import your own mesh and clips first. Enter each line in the editor's
bottom command box and press Enter. Open View > Log for the result.
For a script package, put the same commands after the import with
[`#exec`](../06-UnrealScript-and-UCC/02-Importing-Assets-with-UCC.md#import-a-skeletal-mesh).

### Store notifies in glTF

You can keep the events with the motion in a `.gltf` or `.glb` file.
Put `notifies` inside the **animation's** `extras` object. For example,
merge this object into the extras for a weapon reload clip.

```json
{
  "notifies": [
    {
      "id": "HideAmmo",
      "class": "ShockGame.AnimNotify_SetAmmoVisible",
      "time": 0.25,
      "properties": { "Show": false }
    },
    {
      "id": "ShowAmmo",
      "class": "ShockGame.AnimNotify_SetAmmoVisible",
      "frame": 15,
      "properties": { "Show": true }
    }
  ]
}
```

At 30 frames per second the model disappears at 0.25 seconds and returns
at 0.5 seconds. Use one timing field per event. Count frames from zero
on the imported clip. Time starts at the clip's first key. An event
without parameters, such as a hands ability, can omit `properties`.

- Use a unique `id` per rig and include the full class name on every
  event. Write booleans and numbers without quotes and names as strings.
- Mesh import and Animation import read the same format. Keep all the
  clips you need when replacing animations. A matching ID updates that
  event. Omitting an event or using an empty array preserves existing
  events. Use `REMOVE` to delete one.
- GLB export writes named events with times in seconds. Older events
  listed as `OBJECT` stay in the original package. Keep that package
  and check `LIST` after moving clips through another tool. Other tools
  may discard these SDK-specific extras.

### Add a track annotation

A Havok annotation is text on a particular joint track. Use a UE notify
to trigger gameplay. You can store both in an animation's `extras`.

```json
{
  "annotations": [
    { "joint": "Tip", "time": 0.4, "text": "Ready" },
    { "joint": "Tip", "time": 0.8, "text": "Release" }
  ]
}
```

Choose a joint with an animation track and use printable ASCII. Keep
entries in time order per joint, in seconds from the start of the clip.

### Use Blender timeline markers

For a reload animation, add two timeline markers named `HideAmmo` and
`ShowAmmo`. Use the action's original key range and one sample per frame.
Select the armature, make the reload action active and run this in Blender's
Text Editor. It adds or updates those two IDs on the active action.

```python
import bpy

action = bpy.context.object.animation_data.action
markers = bpy.context.scene.timeline_markers
start = int(action.frame_range[0])
ids = ("HideAmmo", "ShowAmmo")
keep = [e.to_dict() for e in action.get("notifies", []) if e["id"] not in ids]
action["notifies"] = keep + [
    {"id": name, "frame": markers[name].frame - start,
     "class": "ShockGame.AnimNotify_SetAmmoVisible",
     "properties": {"Show": name == "ShowAmmo"}}
    for name in ids
]
```

Run it again after moving a marker. In Blender 5.0, export glTF with
**Custom Properties** enabled and **Animation Mode** set to **Actions**.
Keep the exported frame range aligned with the action. If you trim or
resample the action, use `LIST` to check the resulting times.

### Trigger an ability

Replace `MyMod.Arms.HandMesh` with your package, group and mesh name.
Use your clip name in place of `Cast`. Avoid dots in clip names. For a
name with spaces, quote the whole argument, as in `"CLIP=Quick Cast"`.
Start by checking the clip's duration, frame range and existing events.

```
SKELETALMESH NOTIFY LIST MESH=MyMod.Arms.HandMesh CLIP=Cast
```

For a clip played by `Hands`, add one event 0.375 seconds from the start.

```
SKELETALMESH NOTIFY MESH=MyMod.Arms.HandMesh CLIP=Cast ID=Release CLASS=ShockGame.AnimNotify_UseAbility TIME=0.375
```

To move that event to frame 12, use its ID again. The first imported
frame is 0. Use either `TIME` in clip seconds or `FRAME` in the imported
clip's frame range. The command stores seconds, so recheck timing if
you replace the animation.

```
SKELETALMESH NOTIFY MESH=MyMod.Arms.HandMesh CLIP=Cast ID=Release FRAME=12
```

### Hide and show ammunition

Use these events only on a clip played by a `Weapon` with an ammo model.
This example hides the model at a quarter second and shows it again at
three quarters of a second.

```
SKELETALMESH NOTIFY MESH=MyMod.Gun.GunMesh CLIP=Reload ID=Hide CLASS=ShockGame.AnimNotify_SetAmmoVisible TIME=0.25 Show=False
SKELETALMESH NOTIFY MESH=MyMod.Gun.GunMesh CLIP=Reload ID=Reveal CLASS=ShockGame.AnimNotify_SetAmmoVisible TIME=0.75 Show=True
SKELETALMESH NOTIFY LIST MESH=MyMod.Gun.GunMesh CLIP=Reload
```

- Choose a unique ID per rig using letters, digits and underscores.
  Reusing an ID on the same clip updates only the fields you supply.
  The command rejects a second event of the same class at the same time.
- Use the full name of a loaded, concrete `AnimNotify` subclass. Check
  its `Notify` function for the expected owner. New events inherit class
  defaults. Use `True` or `False` for booleans, unquoted numbers for
  integers and floats, and the declared names for enum values. Supply
  vectors as `X,Y,Z`, for example `AttachmentVelocity=1.2,-2,3`. In JSON,
  use a string for the vector or enum value.
- To change the class, remove the event first. `LIST` shows a zero-based
  `INDEX` for each event. Use `INDEX` instead of `ID` to edit or remove an
  older event listed by object name. List again after changing times.
  Shared events need an independent copy before editing.

To name a pose, enter a marker at the desired time. The marker name is
what the actor's pose selector uses.

```
SKELETALMESH NOTIFY MESH=MyMod.Arms.HandMesh CLIP=Cast ID=Peak CLASS=Engine.AnimNotify_PoseMarker PoseName=Pose42 TIME=0.4
```

For `Engine.AnimNotify_FootIK`, use `FootIdx=0` or `FootIdx=1` and
`FootIKEnabledState=kFootIK_Enable` or `kFootIK_Disable`. On an AI rig,
`ShockAI.AnimNotify_AIEventNotification` creates its own event. Supply
`NotificationType=AIEvent_GetAttention`, `Height`, `Radius` and a
`ReactionChance` from 0 to 1. Use `ShockGame.AnimNotify_SetOrUnsetInputContext`
for input context changes. The older `ChangeInputContext` class is deprecated.

To remove just the ability event, run this command. Skip it if you want
to test the cast below.

```
SKELETALMESH NOTIFY REMOVE MESH=MyMod.Arms.HandMesh CLIP=Cast ID=Release
```

### Check the result

1. Run `LIST` for each edited clip. Check the count, class, time and
   property values. Reselect the clip to refresh its scrub bar.
2. Save the package, reopen it in a fresh session and repeat `LIST`.
   Check another clip and any pre-existing events too. Keep the package
   and the source file or commands you used to build it.
3. Bake a map that uses the imported rig. Make sure the intended actor
   actually plays the clip. On a single, non-looping cast, check that the
   ability fires once at the chosen point. Interrupt a second cast before
   that point and check that it never fires. Watch the ammo model through
   both reload events.

If the game reports a valid clip length but playback returns handle 0,
try assigning the skeletal mesh in the actor's defaults before spawning it.
Setting the mesh on a previously meshless actor can leave it without an
animation channel.

## Rebuild a skeletal package from editable files

Start with a **standalone skeletal package** from the content library of
the edition you are using. You can rebuild a complete package without a
map. For a first test, try the accordion gate. In PowerShell, start in
the SDK's `System` folder with a new, short work path.

```powershell
$work = 'C:\Work\Gate'
.\UCC.exe editor.BioExportPackage '..\Content\AccGateAnim.pkg' $work --content-source
if ($LASTEXITCODE) { throw 'Source export failed' }
.\UCC.exe editor.BioExportPackage --build $work
if ($LASTEXITCODE) { throw 'Build failed' }
.\UCC.exe BioCheckPackage "$work\Built\AccGateAnim.pkg"
```

Look for `Verified` and `BioCheckPackage OK`. The builder checks a
temporary save before publishing the new file under `Built`. Move it
elsewhere before the next build. Keep the SDK's original library intact.

Keep `Package.txt` and the entire `Import` folder together. The manifest
records object names, classes, ownership and imports. The gate uses a
material in `Gen_Doors.pkg`. Keep that dependency available on the
SDK's package search path. If UCC reports an ambiguous provider, remove
the duplicate from your project's search path. Do not copy the material
into the gate package or rename the texture to work around a missing file.

- A mesh GLB contains its skin, rendered levels of detail and sockets.
  The matching `.glb.mesh` file holds the material slots, bone palettes,
  section settings, collision and links. Some doors have animation and
  collision with no render geometry.
- Each rig has one XML graph, skeleton metadata and one metadata file
  per clip. If several meshes share a rig, only its **first skeletal
  mesh in the manifest** carries the shared GLB actions. The other GLBs
  retain their individual geometry, bind poses and sockets. Keep the
  original group folders, including groups with the same mesh names.
- Embedded textures, material properties and static attachments have
  their own source files. Keep their names and links together. A normal
  Blender export can drop the custom vertex attributes needed to rebuild
  the original mesh.

For supported edits, see [Edit the Bouncer mesh](#edit-the-bouncer-mesh)
and [Add an action](#add-an-action-to-the-bouncer-or-hands). Rebuilding
a package does not install it, replace assets already embedded in a
map or change the game scripts. Test map deployment separately.

## Edit levels of detail and material slots

Use a copy of your [exported package](#rebuild-a-skeletal-package-from-editable-files).
Create an `Edits` folder alongside `Import`. Prefix each edit file with the
mesh name. For a mesh in a group, include its full path inside the
package, for example `Machines.Rig.Body.glb`. Keep the GLB object names
short, such as `Body_LOD1`. Leave the source manifest unchanged.

- To replace geometry, export the selected LOD objects and armature in
  a single GLB with animations disabled and transforms applied. Use one
  material per desired section. Match existing slot names, or use
  `Material0`, `Material1` and so on to select a slot by number.
  UCC cooks the new geometry and retains untouched levels.
- To edit settings independently, create a plain text `.render` file.
  All settings are optional. Run `UCC.exe editor.BioExportPackage --build`
  with the project folder and `--mesh-edits`. Move any previous build
  out of `Built` before the next revision.

Here is an example for `SeaKelpAnim.pkg`. Put these lines in
`Edits\SeaKelpMesh.render` and supply `Edits\SeaKelpMesh.glb` with
the new level named `SeaKelpMesh_LOD1`.

~~~text
Materials 2
Slot -1 Kelp_Diffuse
Slot 0 =
LODs 3
LOD 0 1 0.02
LOD -1 0.4 0.02
LOD 3 0.15 0.02
~~~

Each `Slot` names an original slot number and the material to assign.
Use `=` to retain the original material, `-` for an empty slot and
`-1` as the number for a new slot. Choose a material already present
in the package. To keep a slot bound to an imported material, use `=`.
The new slot order is
the line order. The example moves the old slot 0 to slot 1 and remaps
untouched sections to it. A slot still used by a retained section
cannot be dropped.

Each `LOD` gives the original level, display factor and hysteresis.
Use `-1` to add a new level, and index the GLB mesh names by their
**new** positions. This example retains the original levels 0 and 3
and inserts an authored middle level. For automatic reductions instead,
supply just the new level zero and write `AutoLODs` in place of the
`LODs` list.

You can also set `Scale 1 1 1`, `Origin 0 0 0` and `Rotation 0 0 0`.
The rotation uses pitch, yaw and roll in Unreal units. A `Bounds` line
takes the minimum XYZ and maximum XYZ, for example
`Bounds -550 -550 -550 550 550 550`. Keep space for animation. UCC
expands the box to include edited geometry and bind-pose collision.
It does not sample all clips to estimate the largest animated pose.

## Edit the Bouncer mesh

Follow [Prepare the rig](#prepare-the-rig) for the Bouncer in the edition
you are targeting. Keep separate work folders for 2007 and Legacy. Use
the prepared blend because Blender 5 can fail to read the extra vertex
attributes directly. Keep the exported `Import` tree intact. Make a
copy for this build in the same PowerShell session.

```powershell
Copy-Item "$work\Source" "$work\Body" -Recurse -ErrorAction Stop
New-Item -ItemType Directory "$work\Body\Edits" -ErrorAction Stop
```

Put only the changes you want in `Body\Edits`. The following files
can be used separately or together.

- **Body.** In the blend edit one or more meshes named
  `ProtectorBouncerMESH_LOD0` through `_LOD3`. Select just those objects
  and their armature. Export a single `ProtectorBouncerMESH.glb` with
  Selected Objects, UVs, materials, skinning and Rest Position enabled.
  Turn off animation, custom attributes, shape keys and compression.
  Use identity object transforms, matching material slot names, one
  UV set, and up to four normalized weights per vertex. Keep the joint
  names and hierarchy. UCC rebuilds the selected levels including normals
  and tangents. It keeps the other levels, so check the transitions
  yourself. Each level supports up to 65,535 vertices and triangles.
  Bind edits are limited to rigid transforms on end bones without a
  skeleton mapping, socket or hit box. Changing a bind leaves keyed
  animation tracks unchanged. Legacy also checks that the high skeleton
  copies in the ragdoll mappings agree before changing a bind.
- **Hit boxes.** Use a plain text `ProtectorBouncerMESH.boxes`. Find
  the `Model` name immediately below the desired `BoneBox` in
  `Import\ProtectorBouncerMESH.glb.mesh`. Write one line per changed box,
  for example `Box Model174 30 -60 0 30 17 22` in 2007 or
  `Box Model23 30 -60 0 30 17 22` in Legacy. After the name come
  the bone-local center and the three half sizes in Unreal units.
  Each half size must be at least 0.1. This preserves the original
  bone, hit region and axes. Verify the name in your own export.
- **Attachments.** Copy `Import\ConeDrill.ase` to `Edits` and keep its
  material slots. In 2007 copy `Import\Havok\ConeDrill.proxy` alongside it.
  In Legacy, open `Package.txt` and find the `Object HkMeshProxy` line
  ending in `ConeDrill`. Copy the file listed there (for example,
  `Import\Havok\HkMeshProxy12.proxy`) to `Edits\ConeDrill.proxy`.
  Always name the edit after the attachment. Leave the manifest unchanged.
  Fit the proxy too, or reuse it if it still fits. A proxy alone also
  works. Box dimensions here are full sizes.

```powershell
.\UCC.exe editor.BioExportPackage --build "$work\Body" --mesh-edits
if ($LASTEXITCODE) { throw 'Mesh build failed' }
.\UCC.exe BioCheckPackage "$work\Body\Built\$pkg.pkg"
```

Use a new build folder for each revision. Without `--mesh-edits` UCC
ignores `Edits`. To try your geometry, put the complete rebuilt package
in [your project's Content folder](#bake-a-map-with-the-edited-body).

### Edit hit regions and rigid shapes separately

For complete control over collision, copy the exported
`Import\ProtectorBouncerMESH.glb.collision` file to
`Edits\ProtectorBouncerMESH.collision`. For grouped objects, join the group
and mesh names with dots in the edit filename. Choose either `.collision`
or `.boxes` per mesh. Run the same `--mesh-edits` build above. UCC rebuilds
the brushes, projected triangle lists and bounds. The original `.mesh` file
contains the exact collision for a build without edits. Leave it unchanged.

Each `Box` has a unique name, joint, region number and optional material.
Use a material from the same group, a matching imported material token
from the source or `-` for the default. The numbers that follow are the
bone-local center, half sizes and three perpendicular unit vectors in X,
Y, Z order. These axes must form a right-handed frame. Use the region
names above in order from 0 (`None`) to 8 (`MachineFuse`).

For example, the following layout assigns the head and torso to separate
joints. It uses a box and a capsule for the rigid body. Substitute your own
joint names, sizes and positions.

```text
Hits 2
Box Skull HeadJoint 2 - 0 0 5 6 5 7 1 0 0 0 1 0 0 0 1
Box Chest SpineJoint 3 - 0 0 0 12 8 16 0 1 0 -1 0 0 0 0 1
StaticHits 0
Proxy Custom
BodyBoxes 1
BodyBox 0 0 25 12 8 16 1 0 0 0 1 0 0 0 1
BodySpheres 0
BodyCapsules 1
Capsule 0 0 40 0 0 50 6
BodyHulls 0
```

- Update the counts when adding or removing shapes. Use `Hits 0` with no
  box rows to remove all hit boxes. A local static mesh can also act as a
  bone trace target. For example, follow `StaticHits 1` with
  `StaticHit HandJoint 5 Drill -` to place a mesh called Drill directly
  in HandJoint's frame. It needs its own collision. Keep a box on the
  character for point checks and projected effects.
- For the rigid body choose `Proxy Keep`, `Proxy None`, `Proxy Auto` or
  `Proxy Custom`. Only Custom takes the four shape counts and rows shown
  above. Auto generates one box per hit box using the bind pose and
  requires unit bone scales. Use Keep or Custom for scaled joints.
- Author custom body shapes in mesh space. A `BodyBox` uses the same
  center, half sizes and axes as a hit box. A `Sphere` uses its center
  and radius. A `Capsule` uses two distinct endpoints and a radius. Use
  positive radii. For a convex shape write `Hull N`, then N rows of
  `Point X Y Z`. Supply 4 to 64 points that enclose a volume.
  You can combine up to 256 rigid shapes.

After a collision change, rebuild and bake the working map. Check hits
while the joint moves, then drop a physics actor separately to check
the rigid shape.

### Bake a map with the edited body

Save a [mod project](../07-Mod-Development/02-Mod-Projects.md#share-content-between-maps)
for this edition, for example `C:\Mods\Harbor\Harbor.bsproject`.
Put a copy of your working level in `Harbor\Maps`. Close UnrealEd and
put the complete rebuild in `Harbor\Content`. For example, the new body
goes in `C:\Mods\Harbor\Content\NewProtectorBouncer.pkg`.

Open `Harbor.bsproject` and choose the map. Check the mesh, its attachments and the actors that use
it. Keep the original group paths and classes, and check that attached
actors still have their named sockets. Build the level data affected
by geometry, lighting or collision changes. Save your map and
[bake it](../02-Level-Design/06-Build-Save-Bake-and-Play.md#bake-a-map)
to a new file. Repeat the checks on every map that uses this body.

### Keep older map edits

An older working map can contain a private rig with local clips and
notifies. It may include only the animation groups the map used.
Those edits stay with the level. A project package with the same name
only supplies external references. It cannot fill missing groups in a
level-owned rig.

1. Keep the original map and its source files. Work on a copy. If
   prompted, [bring it forward](../06-UnrealScript-and-UCC/03-UCC-Commandlet-Reference.md#bring-forward-an-older-working-map)
   under a new name. Check the actors, clips and event times before
   saving, reopening and baking.
2. To share the edit, rebuild a **complete** package from the original
   editable sources, including your changes. Check your local clip
   list, notifies, physics and attachments against the rebuild.
3. Start from a separate copy of the map from before the rig was
   embedded, or from a fresh conversion of the original level.
   Reapply later level edits in that copy. Open it in the project
   with the rebuilt package and verify the same actors and events.
   Keep the old map for comparison until you have tested both bakes.
4. If you only have the embedded data, keep editing that map with its
   existing groups. Recover the missing source actions before requesting
   additional groups. A partial set cannot reconstruct the whole rig.

## Add an action to the Bouncer or hands

Use this workflow for a new map or a working copy of a retail map that needs extra clips on
`NewProtectorBouncer` or `NEWPlayerHands` in **BioShock 2007 or Legacy Edition**.
It keeps the stock clips, groups, events, sockets, extracted motion and
existing physics.
Every map that references the rig externally can use the same project
package. Use the normal importer for a new rig.

The editions use different Havok formats. Use the same edition for the
content library, [UCC](../06-UnrealScript-and-UCC/03-UCC-Commandlet-Reference.md#editorbioexportpackage),
editor and game. To support both editions, export from each edition's
library into separate work folders. Legacy rebuilds can be larger because UCC
re-encodes the original motion as new splines.

### Prepare the rig

Run SDK Manager after updating and let it regenerate the library and
set up the script packages. Export again if you used an older library.
Close the editor. Use PowerShell in the selected workspace's `System`
folder (`Legacy\System` for Legacy Edition) and Blender 5.0 with its glTF
importer enabled. Use a short, new work folder. For hands,
change `RigWork` to `HandsWork` and set **both** `$pkg` and `$mesh` to
`NEWPlayerHands`. Keep each rig's source folder separate. The two
finished packages can go into the same project.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe'
$helper = (Resolve-Path ..\SDKGuide\Examples\Animation\blender_source_actions.py).Path
$work = (New-Item -ItemType Directory 'C:\Work\RigWork' -ErrorAction Stop).FullName
$pkg = 'NewProtectorBouncer'
$mesh = 'ProtectorBouncerMESH'
$glb = "$work\Source\Import\$mesh.glb"
.\UCC.exe editor.BioExportPackage "..\Content\$pkg.pkg" "$work\Source" --content-source
if ($LASTEXITCODE) { throw 'Package export failed' }
& $blender -b --factory-startup --python-exit-code 1 -P $helper -- prepare $glb "$work\Rig.blend"
if ($LASTEXITCODE) { throw 'Blender import failed' }
```

### Author and build

Open `Rig.blend`. Select the armature. In the Action Editor, create a
single-slot action, give it a unique name such as `SignalWave` and turn on
Fake User so it survives saving. Use letters, digits and underscores.
Keep 30 fps. Key the pose from frame 0 through a positive end frame.
Key every component of each location, quaternion rotation or scale you use.
Bake constraints and drivers to keys first. The helper reads action curves
directly and ignores NLA mixing. Keep the mesh, bones, sockets and original
actions intact. Only keyed joints get tracks. Unkeyed components on those
joints come from the rest pose. A new action uses normal blending in
`Default` and has no extracted motion.

For an optional [timed event](#store-notifies-in-gltf), add a **string**
custom property called `bio_notifies` to the action. For a one-second
action ending at frame 30, this example requests an effect at 0.5 seconds.
Choose an effect your game logic handles.

```json
[{"id":"WaveCue","class":"IGEffectsSystem.AnimNotify_EffectEvent","frame":15,"properties":{"EffectEvent":"Wave"}}]
```

Keep IDs unique within a rig. Existing events stay in the exported
sidecars. If you repeat an ID on the same clip, its class, time and
supplied fields must agree. Save the blend and continue in the same shell.
Use the helper to preserve the original geometry, vertex attributes and
sample times. Blender's ordinary GLB export can change these.

```powershell
& $blender -b "$work\Rig.blend" --python-exit-code 1 -P $helper -- write $glb "$work\Revision.glb"
if ($LASTEXITCODE) { throw 'Blender export failed' }
Copy-Item "$work\Source" "$work\Edit" -Recurse -ErrorAction Stop
Copy-Item "$work\Revision.glb" "$work\Edit\Import\$mesh.glb" -ErrorAction Stop
.\UCC.exe editor.BioExportPackage --build "$work\Edit"
if ($LASTEXITCODE) { throw 'Build failed' }
.\UCC.exe BioCheckPackage "$work\Edit\Built\$pkg.pkg"
```

Look for `Verified` and `BioCheckPackage OK`. With the game's script
packages you may see a warning about `Engine.LevelInfo.CameraAnimationEffect`
during script loading. This also occurs on an unchanged export. Check any
other warning before continuing. Keep `Source` unchanged.
For another revision use new names for `Revision.glb` and `Edit`. The
builder refuses to replace an existing package. Keep the original clip
and rig names, mesh geometry and collision shapes. The default build
preserves the collision data. The optional
[`--recook-collision` switch](../06-UnrealScript-and-UCC/03-UCC-Commandlet-Reference.md#editorbioexportpackage)
rebuilds the triangle lists for projected effects. Animation edits
alone do not need it.

### Share the action and bake each level

1. [Create a project](../07-Mod-Development/01-Your-First-Mod.md#pack-your-first-map)
   for this edition. For this example save it as
   `C:\Mods\Harbor\Harbor.bsproject`. Put the working copies
   `Pier.unr` and `Wharf.unr` under `C:\Mods\Harbor\Maps`.
   For a new Bouncer encounter, include `Bouncer` in the spawning
   manager's `AIArchetypeNames`. The normal player setup uses the hands.
2. Close UnrealEd. In the same PowerShell session copy the verified
   package to the project. Keep the SDK's own `Content` folder intact.
   Repeat this step with the corresponding variables for the other rig.

   ```powershell
   $content = 'C:\Mods\Harbor\Content'
   New-Item -ItemType Directory -Force $content | Out-Null
   if (Test-Path "$content\$pkg.pkg") { throw 'Back up the previous project package first' }
   Copy-Item "$work\Edit\Built\$pkg.pkg" $content -ErrorAction Stop
   ```

3. Open `Harbor.bsproject` in UnrealEd and choose `Maps\Pier.unr`. In the Animation browser select
   the mesh and play `SignalWave`. If the mesh is not loaded, open the
   project package in the browser. Check the frame range and the
   optional `WaveCue` event in **Rig tools** or use the command box.

   ```text
   SKELETALMESH NOTIFY LIST MESH=NewProtectorBouncer.ProtectorBouncerMESH CLIP=SignalWave
   SKELETALMESH NOTIFY LIST MESH=NEWPlayerHands.NEWPlayerHands CLIP=SignalWave
   ```

4. Open `Wharf.unr` and check the same revision. Save any level edits.
   [Bake each map](../06-UnrealScript-and-UCC/03-UCC-Commandlet-Reference.md#editorbiocontentbake).
   The baker keeps permanent groups, including the hands' weapon clips,
   plus the requested optional groups. The new `Default` action travels
   with its rig.
5. For the next revision close UnrealEd, move the previous package
   outside the project's `Content` folder and put the new build there
   under the same name. Reopen the maps in a fresh session. Neither
   working file needs another save just to pick up the revision. Bake
   each map again to update what players receive.

For a level that already owns the rig, [keep the older edits](#keep-older-map-edits)
before moving to an external project package.

For playback on the live Bouncer, test `PlayAnimationOnChannel(5, 'SignalWave')`.
For the player's hands, call `StartScriptedHandAnimationSequence()` on
`GetHands()`, wait for the `PlayingScriptedHandAnimation` state, then call
`PlayScriptedHandAnimation('SignalWave', 'None', 4, 0.05)` on the hands.
Read `ScriptedHandsAnimationHandle`. On both actors, check for a nonzero
handle and use `StopAnimation(handle)` to interrupt. The weapon idle loop can replace a
clip started directly on channel zero. Call `StopScriptedHandAnimationSequence()`
after playback or interruption to restore normal weapon controls.

## Replace the animations

To bring new or changed animations to a mesh without importing the mesh again:

1. Select the mesh in the Animation browser.
2. Click File > Animation import.
3. Select a `.glb` or `.gltf` file exported from the same rig.
4. Set Scale, Clip group and Rate as for the mesh import. Click OK.

The file's animations replace every clip of the mesh's skeleton. The file's skeleton must have
the same bones in the same order as the mesh. When it does not, the editor shows a message that
names the first difference. The new clips then do not pose the mesh. Export the animations from
the rig the mesh came from.

To keep the rest of the set intact, use **View > Rig tools > Add clip**
or **Replace clip** instead. **File > Animation append** opens the Add
clip operation on a BioShock rig.

## Place a skeletal mesh in a map

An actor that draws a skeletal mesh needs `DrawType` `DT_Mesh` and the mesh in its `Mesh`
property. Two kinds of actor use the clips:

- A `ReactiveAnimatedMesh` and its subclasses, such as `AnimatedContainer`, play clips from an
  authored sequence. Expand `ScriptedSequence` and add a set. Add a `ScriptedAnimation` to the
  set and set its `Animation` to a clip name. `RunNext` names the set that plays after this one.
  `-1` stops the sequence. Set `bPlayOnStartup` to start the sequence when the map loads. A
  script can also start it with `ActionControlScriptedSequence` (see
  [Scripting Action Reference](../04-Level-Scripting/03-Scripting-Action-Reference.md)).
- Any actor with a mesh can hold a still pose in `StartingPose`. Set `AnimationName` to a clip
  name. With no `PoseName`, the pose is the first frame of the clip. See
  [Working with Retail Maps](../02-Level-Design/07-Working-with-Retail-Maps.md) for the poses of the game's
  corpses.

A script can also play a clip on any actor with a mesh by Label, with `ActionPlayAnimation`.

The map uses the package that holds the mesh. Save it in your project's `Content\` folder before you save
the map, and keep it there. The bake embeds what the map needs from it.

## Import at compile time

A script package can also import a skeletal mesh. The compiler then builds the mesh again from
its glTF file each time it compiles the package. See "Import a skeletal mesh" in
[Importing Assets with UCC](../06-UnrealScript-and-UCC/02-Importing-Assets-with-UCC.md).

## Related documents

- [Interface Tour](../01-Getting-Started/03-Interface-Tour.md)
- [Static Meshes](01-Static-Meshes.md)
- [Materials and Textures](03-Materials-and-Textures.md)
- [Scripting Action Reference](../04-Level-Scripting/03-Scripting-Action-Reference.md)
- [Importing Assets with UCC](../06-UnrealScript-and-UCC/02-Importing-Assets-with-UCC.md)
- [Troubleshooting](../10-Reference/01-Troubleshooting.md)

---

[Previous · Static Meshes](01-Static-Meshes.md) | [Art and Audio](README.md) | [SDK Guide](../README.md) | [Next · Materials and Textures](03-Materials-and-Textures.md)
