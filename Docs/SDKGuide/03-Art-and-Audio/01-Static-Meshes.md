# Static Meshes

[SDK Guide](../README.md) / [Art and Audio](README.md)

This document explains how to find static meshes in the content library, how to place
them, how their collision and lighting work in the game, and what you must know before you
import a mesh of your own. Read it before you decorate a map.

## Before you start

- The content library is built and the BioShock editor finds it. See [Setup](../01-Getting-Started/02-Setup.md).
- You can place and move actors. See [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md).

## What a static mesh is

A static mesh is a mesh asset that lives in a package. A static mesh actor is an actor in
the map that draws one static mesh. Many actors can draw the same mesh. Almost every
visible object in a BioShock map is a static mesh: walls, pillars, furniture, signs,
machines and debris. BSP gives the rooms their shape and their zones. Static meshes give
them their look.

If you know Hammer, a static mesh actor is a prop_static. If you know Radiant, it is a
misc_model. If you know a newer Unreal Engine, it is the same concept.

## The Static Mesh browser

Open the browser with View > Show Static Mesh Browser.

| Control | Function |
| --- | --- |
| Package list | The packages that are loaded. Select one to see its meshes. |
| Group list | The groups inside the package. Select one, or All, to filter the mesh list. |
| Mesh list | The meshes in the selected package and group. Click one to preview it. |
| Preview pane | Shows the selected mesh. Left-drag rotates the view. Right-drag zooms. |
| Property pane | The properties of the selected mesh: the Materials array, the collision settings and NeverCollide. |

| Menu item | Function |
| --- | --- |
| File > Open... | Loads a package from the content library. |
| File > Save | Saves the selected package. See the caution under "Save a package". |
| File > Import... | Imports a mesh from an `.ase`, `.gltf`, `.glb` or `.lwo` file. |
| Edit > Load Entire Package | Loads every object in the package, not only the list. |
| Edit > Add to Level | Places the selected mesh in the map at the last click point. |
| Edit > Create from Selection... | Makes a static mesh from the selected brushes. |
| Edit > Prev Group, Next Group | Steps through the groups of the package. |
| Edit > Delete, Rename... | Removes or renames a mesh in the package. |
| View > Show Collision | Draws the mesh's collision shapes. Green means the mesh also carries simple collision for traces. Orange marks physics-only shapes. The box colour marks the editor collision model. Check a placed actor's scale separately. |
| View > Lit, View > Unlit | The preview's render mode. Unlit shows the materials at full brightness. |

The right-click menu on a mesh in the list has **Sections...**. It lists the material
sections of the mesh.

## Find meshes in the content library

The content library holds about 366 packages. The shared environment kit is in the `Gen_`
packages. District art has a prefix that names the level.

### The shared kit

| Package | Contents |
| --- | --- |
| Gen_Architecture | Tunnel sections, girders, planters, the load room door and lever. |
| Gen_Archways | Modular art deco archways and pillars. |
| Gen_Stairs | Stairs, railings, catwalks, support cylinders, posts. |
| Gen_Doors | Door art: frames, sliding doors, gates, bulkheads. |
| Gen_Windows | Window frames in every size, broken variants, shutters. |
| Gen_FloorsWallsAndCeilings | Tiling surface materials: marble, concrete, wood, tin ceiling. |
| Gen_Counter_System | Modular shop counter kit. |
| Gen_Elevator | Elevator car, doors, shaft and call buttons. |
| Gen_Decor | The largest prop set: tables, benches, buckets, phones, trash cans, moulding. |
| Gen_Office | Desks, chairs, cabinets, lamps. |
| Gen_Library | Bookcases, books, ladders, globes, rugs. |
| Gen_Kitchen | Pots, pans, plates, cabinets. |
| Gen_Containers | Crates, safes, boxes, briefcases. |
| Gen_Fine_Art | Paintings and framed canvases. |
| Gen_Signs | Neon signs, bulletin boards, arrows, typeface shaders. |
| Gen_Lights | Light fixtures: sconces, chandeliers, lamps, neon, and light shaft meshes. |
| Gen_Ambience | Animated wall machinery, vents, fans, blinking lights, TV screens. |
| Gen_BattleDebris | Sandbags, barricades, rubble, blood, damage decals. |
| Gen_Water | Water materials and water jet meshes. See [Water and Fluids](05-Water-and-Fluids.md). |
| Gen_Glass | Glass materials, window glass, breakable glass. |
| Gen_Seascape | Dead fish, crabs, sharks, seaweed. |

### Naming conventions

| Prefix | Meaning |
| --- | --- |
| `Gen_` | Shared art used in every level. |
| `Wel_`, `Bat_` | Welcome to Rapture, bathysphere. |
| `Int_` | Intro: lighthouse, plane crash, seascape. |
| `Med_` | Medical Pavilion. |
| `Res_` | Residential, Apollo Square. |
| `Rec_` | Fort Frolic. |
| `Fis_` | Neptune's Bounty. |
| `Hyd_`, `Mar_` | Arcadia, Farmer's Market. |
| `Eng_` | Hephaestus. |
| `Sci_` | Point Prometheus, Fontaine Futuristics. |
| `Gau_` | Proving Grounds. |
| `*_MESH`, `*Anim` | One animated prop with its skeletal mesh and its clips. |
| `MA_` | Interactive machines. |
| `WP_`, `PU_` | Weapons and world pickups. |

### Find a mesh with the Content Browser

The Content Browser lists the static meshes of every package. You do not open a package
first.

1. Click View > Show Content Browser.
2. Select a folder in the folder tree: Generic for the shared kit, a folder under Districts
   for the art of one level, or All Content.
3. Click the Static Meshes filter button in the toolbar of the Content Browser.
4. Type a part of the mesh name or of the package name in the Search box.
5. Click a mesh to see it in the preview pane. Double-click it to make it the current
   static mesh. The Static Mesh browser then shows the mesh in its package.

See "The Content Browser" in [Interface Tour](../01-Getting-Started/03-Interface-Tour.md).

### Open a package in the Static Mesh browser

Open a package with File > Open... in the Static Mesh browser. The file dialog starts in
the content library folder and lists its `.pkg` packages. Select one.

## Place a static mesh

1. In the Static Mesh browser, select the package, the group and the mesh.
2. In a viewport, right-click on the surface where the mesh must stand.
3. Click **Add Static Mesh**.

The BioShock editor places a StaticMeshActor with the mesh at the click point. Move and rotate it as
described in [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md).

As an alternative, drag the mesh from the Content Browser into a viewport. The BioShock
editor places the StaticMeshActor at the point where you drop the mesh. See "Drag an asset
into a viewport" in [Interface Tour](../01-Getting-Started/03-Interface-Tour.md).

To place another copy of a mesh that is already in the map, select the actor and press
Ctrl + W. To change the mesh of an actor, select the mesh in the browser, open the
Properties window and click the Use button next to StaticMesh in the Display category.
To find the mesh of an actor in the content library, right-click the actor and click the
Find in Content Browser command.

**Select > Matching Static Meshes** on the right-click menu selects every actor that uses
the same mesh.

## Static mesh actor properties

The defaults of StaticMeshActor fit a wall or a piece of furniture. The table lists the
properties you change most.

| Category | Property | Default | Meaning |
| --- | --- | --- | --- |
| Display | StaticMesh | none | The mesh to draw. |
| Display | DrawScale | 1 | Uniform size multiplier. [Check collision](#scaling-a-mesh-without-losing-collision) on older maps. |
| Display | Skins | empty | Material overrides. Entry N replaces material slot N of the mesh. |
| Display | bStaticLighting | True | The lighting build lights the actor. |
| Display | bShadowCast, bCastStaticShadow | True | The actor blocks light in the lighting build. |
| Display | MaxLightsStatic | class default | Maximum number of static lights on this actor. |
| Display | SpecialLitChannel | 0 | Lighting channel. See [Lighting](04-Lighting.md). |
| Display | bUseDynamicLights | True | Dynamic lights in the game light the actor. |
| Display | bAcceptsProjectors | True | Decals and projected shadows draw on the actor. |
| Display | CullDistance | 0 | Distance at which the game hides the actor. |
| Collision | bCollideActors | True | The actor takes part in collision. |
| Collision | bBlockActors, bBlockPlayers | True | The actor stops actors and players. |
| Collision | bWorldGeometry | True | The actor counts as world for traces and paths. |
| Advanced | bStatic | True | The actor never moves. Read only. |

## Collision in the game

Keep [world collision rebuilding](../02-Level-Design/06-Build-Save-Bake-and-Play.md#world-collision)
enabled. The game assembles the world from BSP and eligible fixed meshes.
Each mesh has separate `HavokCollisionTypeStatic` and
`HavokCollisionTypeDynamic` settings. Keep the supplied modes unless
you are changing the collision representation. Mode 3 uses the mesh
proxy. Mode 2 asks the game to fit a convex hull. A fixed mesh in mode 1
uses its triangles. `NeverCollide` disables collision.

Every mesh the BioShock editor makes gets a collision proxy of its own:

- An imported `.ase` or glTF file takes its proxy from the collision objects in the file.
  See "Collision objects in an .ase or glTF file" below.
- A mesh without collision objects gets a box that fits its bounds. This covers
  **Convert > To Static Mesh**, **Create from Selection...**, an `.ase`, glTF or `.lwo` file
  without collision objects, and a compile-time import.

Physics objects such as thrown props and ragdolls use the selected Havok shape.
The game tests player and AI movement separately. With `UseSimpleBoxCollision` enabled,
movement uses the mesh's simple collision if present. Boxes and convex hulls can stop
movement. Spheres and capsules only participate in line traces. If simple collision
is absent or disabled, movement uses the mesh triangles. For example, a mesh with only an
automatically fitted proxy box can stop a thrown prop at the box while the player hits
the triangles.

**CAUTION:** A fixed mesh set to use a missing proxy can crash the game. Import the mesh again, or select it in the Static Mesh
browser and type `STATICMESH REBUILD` in the command box at the bottom of the editor
window. Either gives it a proxy. Save the package afterwards.

### Scaling a mesh without losing collision

Use **Display > DrawScale** to resize a placed mesh. The editor scales actors
uniformly. If you need a different width or depth, change the model and its collision
objects before importing it.

An older map or imported actor may already have unequal axis scales (`DrawScale3D`).
The editor preserves these values. Changing `DrawScale` multiplies all three axes
and keeps their proportions. The Static Mesh browser previews only the asset.
Run **Tools > Check Map for Errors** and look for **Uneven scale** on placed actors.

- If the warning mentions **collision boxes**, players and AI can walk through
  a bookcase or window whose only simple collision is a box. The game skips that
  box without falling back to the visible triangles.
- A **simple traces** warning means lines that use simple collision can pass
  through boxes, spheres and capsules. Traces that use the render triangles are
  unaffected.

The game multiplies each axis of `DrawScale3D` by `DrawScale`. Both the X–Y and
Y–Z differences in those results must be less than 0.01 in absolute value for
these shapes to count. Convex hulls and triangle groups still work with unequal
axes, including on meshes that also have skipped shapes.

To restore uniform scale, select the actor, right-click and choose **Reset > Scaling**.
This resets both scale properties. Set **DrawScale** to the size you need, check
the fit against nearby geometry and run the map check again.

To keep an existing stretched appearance, use a mesh with convex collision or fit a
[BlockingVolume](../02-Level-Design/03-Zones-and-Portals.md#volumes) around the area
that should block movement. A separate volume leaves the warning on the original
actor. Rebuild AI paths and test the barrier from both sides in game. For accurate
physics contacts, use uniform scale and test with a loose prop. Havok looks up
shapes using the X scale alone.

### Collision objects in an .ase or glTF file

The original game authored its collision in 3ds Max as extra objects in the same `.ase`,
named by shape. The BioShock editor reads the same names, in an `.ase` and in a glTF file.
Model the collision as simple closed objects around the mesh and name each one with one of
these prefixes:

| Prefix | Shape | What the editor takes from the object |
| --- | --- | --- |
| `MCDBX` or `HKCBX` | Box | The object's orientation and the size of its vertices along each axis. |
| `MCDSP` or `HKCSP` | Sphere | The centre of the vertices and the distance to the farthest one. |
| `HKCCP` | Capsule | The object's local Z axis is the length; the radius comes from the vertices. |
| `MCDCY` or `HKCCY` | Cylinder | Kept as a convex shape made of the object's faces. |
| `MCDCX` or `HKCCX` | Convex shape | The object's vertices and faces. The object must be convex. |

Any number of collision objects may share one file. A collision object is never rendered.
Prefixes are read without regard to case. An object named `MCD` with any other suffix is
ignored, as in the stock Unreal ASE importer. In a glTF file the prefix goes on the object
(the node name, which is what Blender writes for an object) or on the name of its mesh data.

Keep collision objects simple. A box or a few boxes serve most uniformly scaled props.
Use a convex shape for a closer fit and keep it under a few dozen faces.

### Editor collision

**Save Brush As Collision** stores the builder brush as a separate collision model
on the selected mesh. You can inspect it with **View > Show Collision**. This command
leaves the game's simple shapes and Havok proxy unchanged. It cannot repair an
**Uneven scale** warning. When the path builder checks whether a node can stand on
a mesh, it uses the same collision settings and scale limits as the game.

### NeverCollide

Every mesh has a **NeverCollide** property in the property pane of the Static Mesh browser. When
it is True, an actor that uses the mesh never collides, in the game or in the BioShock editor,
whatever the Collision settings on that actor say. The original levels set it on the meshes that
are only a picture: light beams and light shafts, blood splats, glass dust, damage decals,
carpets, paper trash, water spews and cascades, muzzle and ice effects. Those meshes never stop
the player, the AI, Snap to Floor or the path build, and the game builds no Havok body for
them. Leave it False for everything that has a physical shape.

## Lighting on static meshes

The lighting build stores light per vertex on every static mesh actor. The game combines
that stored value with the light colours, the normal maps and the specular settings of the
material at run time. The rules that matter when you place meshes:

- One mesh actor takes up to MaxLightsStatic lights. The default is 3. The lighting build
  picks the strongest lights that reach the actor. Raise the value on an actor that needs
  more lights, or lower it on an actor that needs fewer.
- A mesh actor shows correct lighting only after a lighting build. After you move a mesh
  or a light, the viewport shows stale lighting until the next lighting build.
- LightMapScale has no effect on static meshes. It affects BSP surfaces.
- Light beam meshes and meshes with cutout materials do not block light.

See [Lighting](04-Lighting.md) for the complete lighting model.

## Convert a mesh to a brush

**Convert > To Brush** on the right-click menu of a static mesh actor makes the builder
brush take the shape of the mesh. Use it to cut a hole that fits a door frame, or to trace
reference geometry. The result is often a brush with many polygons. Do not add such a
brush to the BSP.

## Import a custom static mesh

1. Open the Static Mesh browser.
2. Click File > Import...
3. Select an `.ase`, `.gltf`, `.glb` or `.lwo` file. A `.gltf` needs its `.bin` file beside it.
4. Enter a package name, a group name and a mesh name. Use a new package name for your own
   content.
5. In the property pane, expand Materials. Set the Material of each slot with the Use
   button and a material selected in the Texture browser.

The mesh appears in the browser and can be placed like a library mesh. Test it in the
BioShock editor.

The imported mesh has game collision from the collision objects in the file, or a box
fitted to its bounds when the file has none. See "Collision in the game" above. The
log window reports which one the mesh got.

### glTF files

glTF 2.0 is the format most current modelling tools export directly (in Blender: File >
Export > glTF 2.0). Export the mesh and its collision objects, as a `.glb` or as a `.gltf`
with a separate or embedded `.bin`, without animation. The editor reads:

- Every object with a mesh, merged into one static mesh with its scene transforms applied.
  Objects whose name starts with a collision prefix become collision instead (see
  "Collision objects in an .ase or glTF file" above).
- The normals as exported, so the mesh is as smooth or as flat as it was in the tool. A
  file without normals imports flat shaded.
- Up to eight sets of texture coordinates and the vertex colours.
- The materials. Each glTF material becomes one material slot. The editor looks for a
  loaded material with the glTF material's name, then with the name of its base colour
  texture, then with that texture's file name without path and extension, so open the
  package that holds your materials first. A slot that finds nothing gets the current
  material of the Texture browser; set it in the property pane afterwards.

Orientation and size: the mesh arrives with the same orientation an `.ase` export of the
same scene gives, so a model that faces the tool's front view faces the same way in the
editor whichever file you export. One glTF unit is one Unreal unit. A tool that exports in
metres writes the numbers you modelled with, so a 128 unit cube in Blender is a 128 unit
cube in the editor. To scale a file on import, use the command box at the bottom of the
editor window instead of the menu:

```
STATICMESH IMPORT FILE="C:\Models\Crate.glb" NAME=Crate PACKAGE=MyMeshes GROUP=Props SCALE=52.5
```

Not imported: skeletons, skin weights, animation, morph targets, cameras and lights. A rigged
model goes through the Animation browser instead; see
[Skeletal Meshes and Animation](02-Skeletal-Meshes-and-Animation.md). A file
compressed with Draco is refused; export without mesh compression.

**NOTE:** A mesh can also be imported at compile time, from a script package, so that it is
built again from its `.ase` or glTF file every time the package is compiled. See
[Importing Assets with UCC](../06-UnrealScript-and-UCC/02-Importing-Assets-with-UCC.md).

## Save a package

File > Save in the Static Mesh browser writes the selected package to disk.
Save new meshes in a package of your own, for example `MyProps.pkg`,
directly in [your project's Content folder](../07-Mod-Development/02-Mod-Projects.md#share-content-between-maps).
Check the destination before saving. Keep the package with your working maps.
A bake includes the meshes, textures and materials the map needs. Give
players the baked map and its companion files.

**CAUTION:** Save custom content to a new package with a name of your own. Do not save a
library package such as `Gen_Decor.pkg` after you changed it. Do not write any package into
the game's `Builds\Release` folder. The game loads its own `.U` files from there, and a
replaced file can stop the game from loading.

## Related documents

- [Setup](../01-Getting-Started/02-Setup.md)
- [Interface Tour](../01-Getting-Started/03-Interface-Tour.md)
- [BSP Geometry](../02-Level-Design/02-BSP-Geometry.md)
- [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md)
- [Materials and Textures](03-Materials-and-Textures.md)
- [Lighting](04-Lighting.md)
- [Water and Fluids](05-Water-and-Fluids.md)
- [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md)
- [Troubleshooting](../10-Reference/01-Troubleshooting.md)
- [Importing Assets with UCC](../06-UnrealScript-and-UCC/02-Importing-Assets-with-UCC.md)

---

[Previous · Working with Retail Maps](../02-Level-Design/07-Working-with-Retail-Maps.md) | [Art and Audio](README.md) | [SDK Guide](../README.md) | [Next · Skeletal Meshes and Animation](02-Skeletal-Meshes-and-Animation.md)
