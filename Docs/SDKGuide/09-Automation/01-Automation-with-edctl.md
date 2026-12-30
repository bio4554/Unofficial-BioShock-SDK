# Automation with edctl: the agent playbook

Read this before you build or change a BioShock map through `edctl`. It holds what you cannot
guess: how to talk to the editor, the numbers of this game's maps, the commands for each kind
of work, the rules of T3D text, and the loop that tells you whether the map is right.

[SDK Guide](../README.md) / [Automation](README.md)

`edctl` is the command-line client of the editor's command server. With it a program sends
the commands of the editor's command box to a running editor, and reads the results as text
and pictures. This document is written for an AI agent that builds a map this way: "you" is
the agent. Give it to your agent as its first reading. Automation is a new part of the SDK:
section 16 lists the faults that are known.

The [Automation Verb Reference](02-Automation-Verb-Reference.md) describes each command, its arguments, replies and
errors. `edctl --help` has the full reference of the client. Follow the links to the
relevant chapters of the SDK Guide before trying a task for the first time.

Every command block and every T3D block in this document was run against the editor: rooms,
portals, lights, a door, paths, a script, a spawner, a build, a bake.

Scope: level authoring. Brushes, surfaces, actors, properties, lights, paths, scripts, build,
map check, bake. Not the material, particle and animation editors. No playtest verb exists yet: your work ends with a bake, and a person plays the map.

## For the person who starts the agent

This section is for you, the person. "You" in every later section is the agent.

1. Make a work folder outside the game's folders and outside the SDK folder. If the agent
   is to change a map that you have, put a copy of the map there. The agent works on the
   copy.
2. Start the editor with the command server. Open a command prompt in the selected workspace's `System`
   folder and run `UnrealEd.exe -edserver`. The editor looks and works as it does without
   the switch.
3. Give the agent these things:
   - this document and [Automation Verb Reference](02-Automation-Verb-Reference.md) as its first reading;
   - the path of the guide folder (`SDKGuide` in the selected workspace), for the other
     documents;
   - the path of `System\edctl.exe`;
   - the path of the work folder, and the file name of the map;
   - what to build.
4. When the agent has made a baked map, [deploy it](../02-Level-Design/06-Build-Save-Bake-and-Play.md#deploy-a-baked-map) and play it.
   The agent cannot play the map. Tell it what you saw.

What you must know:

- **The agent needs two abilities:** to run a command-line program, and to look at PNG
  pictures. An agent that cannot look at pictures cannot judge its own work.
- **Only programs on your computer can send commands.** The command server does not
  listen on the network.
- **A command can do what you can do in the editor.** It can save a map over any file that
  you can write. Tell the agent which folder is its work folder.
- **The title bar of the editor shows `[agent]`** while commands come in. You can look at
  the map and move the camera. Do not change the map or the selection while the agent
  works.
- **The editor shows no message box for a question that an agent's command raises.** The
  agent gets the question as text.
- **An editor that was started with `-edserver` shows no crash window.** After a critical
  error it closes, and the reason is at the end of `System\Editor.log`. Start the editor
  again and tell the agent.
- **The agent's restore points are map files** in `Maps\_agent` in the SDK folder, not in
  the work folder. Delete them when the work is done.
- **One agent for one editor.** Two agents that send commands to one editor change each
  other's selection and answers.
- Section 16 lists the faults that are known.

## 1. Talk to the editor

The editor must run with the command server: `System\UnrealEd.exe -edserver`, started from
the `System` folder.
The client is `System\edctl.exe`.
`edctl --help` has its whole reference.

```
edctl exec "BIO PING"                    one command
edctl run build_rooms.txt                a file, one command a line, # = comment
edctl --json exec "BIO ACTORS CLASS=Light"
edctl --timeout 900 exec "BIO BUILD"
edctl plan plan.png                      the map from above
edctl shot view.png ACTOR=PlayerStart0   the map as a viewport shows it
```

If `BIO PING` fails, first check the instance and the message.

- **No editor is listening** (exit 2). Start with `-edserver`, let the
  editor finish loading and check the pipe or PID.
- **Access is denied** (exit 4). Check that both processes run under the
  same Windows account and at normal privileges. Check **Properties >
  Compatibility** on `UnrealEd.exe` for **Run this program as an
  administrator**. Clear it if enabled and restart the editor normally
  after saving your work. An elevated editor can deny both the default
  and PID pipes. Play Level can request elevation for the game alone.
- **Timeout** (exit 3). A large bake can keep the editor busy even after
  writing the map. Check for dialogs and log progress. Wait for a ping
  to succeed and inspect the result before repeating any changes.

### Running commands

- **A command is the text of the editor's command box.** The stock verbs (`MAP`, `BRUSH`,
  `POLY`, `ACTOR`, `TRANSACTION`, ...) and the `BIO` verbs made for a client.
- **Reply:** first line `OK` or `ERR <reason>`, then `key=value` lines and tables (a header
  line that starts with `#`, then tab-separated rows), then `LOG <event>: <text>` lines (what
  the command wrote to the editor log). `--json` gives one object:
  `{"command","ok","status","error","prompts","values","rows","text","log"}`. Every value is
  a string.
- **Exit codes:** 0 `OK`; 1 `ERR`; 2 no editor is listening; 3 no reply in time (the command
  can still be running); 4 access denied or other pipe failure; 5 `OK`, but a question got
  the default answer, so the command has probably done nothing; 6 `plan` made no picture.
- **`run` stops at the first `ERR`.** Put a stage of work in one file and run it; read the
  replies for the names of the new actors.
- **Names are given by the editor.** `Brush6`, `Light2`, `Script0.ActionIf0` in this
  document are examples: the number is the first one that is free in the session. Every
  verb that makes something answers with `name=`. Take the name from the reply, never from
  a count of your own. So a command file ends where the next command needs a name that
  you do not have yet.
- **Quotes.** A value with a blank is in double quotes, and object references hold single
  quotes (`StaticMesh'Gen_Decor.bench'`). Put such commands in a file for `run`, or send them
  with `edctl exec -` on stdin. Shell quoting is the usual source of a command that the editor
  reads differently from what you meant.
- **Time limit.** 120 s by default. A build of a large map, a bake and a big `MAP LOAD` take
  minutes: give `--timeout`.
- **Paths.** A file name without a folder is in the editor's `System` folder, not in yours.
  Give whole paths (`FILE="C:\work\room.t3d"`). The folder must exist.
- **Questions.** The editor shows no message box while your command runs. It answers with
  the choice that changes nothing and tells you with a `PROMPT` line (exit code 5). To answer
  on purpose: `BIO ANSWER YES` (or `NO`, `CANCEL`), then the command again.
- **A typing mistake is `ERR`,** never "no filter": an unknown key, word, class or name
  fails. A build with errors is still `OK` (section 14).
- **A person can be at the editor.** The title bar shows `[agent]` while you work. Do not
  assume that the selection, the builder brush or the current material are as you left them
  two commands ago, unless you set them in the same file.

Never send: `EDIT COPY` / `EDIT CUT` / `EDIT PASTE` (they use the person's clipboard),
`MAP IMPORTADD` (it replaces the builder brush and the LevelInfo and renames actors; use
`BIO IMPORT`), `LIGHT APPLY` (use `BIO BUILD LIGHTING` for the whole map),
`PREFAB ADD` (unavailable), stock `SET` (it writes class defaults and every instance,
so use `BIO SET`).

## 2. Keep the work safe

| Need | Command |
| --- | --- |
| Start a map | `MAP NEW`, or `MAP LOAD FILE="<path>.unr"` |
| Select a project and map | `MAP LOAD FILE="<path>.unr" PROJECT="<path>.bsproject"` |
| Open a standalone map | `MAP LOAD FILE="<path>.unr" PROJECT=standalone` |
| Convert a game map | `MAP LOAD FILE="<original>.bsm" WORKING="<new>.unr"` |
| Save | `MAP SAVE FILE="<path>.unr"` (once with a name; `BIO PING` shows it as `map=`) |
| A restore point | `BIO CHECKPOINT <name>` (1 to 40 letters, digits, `_`, `-`) |
| Go back to it | `BIO RESTORE <name>`; list them with `BIO CHECKPOINTS` |
| One step back | `TRANSACTION UNDO` (`TRANSACTION REDO`) |
| The state in numbers | `BIO LEVEL` (`changed=1`: unsaved changes) |

- **Checkpoint before each stage** (geometry, zones, lights, paths, scripts) and before any
  import. A checkpoint is a copy of the map in `Maps\_agent\`; it does not change the map's
  file name, its undo history or its unsaved state. Checkpoints belong to the map's file
  name. Save the map under its name first, then make checkpoints. Each
  project uses its own subfolder. Read `dir=` from `BIO CHECKPOINTS`.
  Timer autosaves are separate. Project maps autosave into `Autosaves`
  beside the project file. Open a snapshot with its project and save it under a new name.
- **Undo is not complete.** A reply's `undo=0` says that the change is not in the undo
  history (a field of a script action, an object inside another object). A build empties the
  undo history. Use checkpoints for anything larger than one step.
- **Save the working map as `.unr`, outside the game's folders.** Never save into the game's
  `Content\Maps`. Never save over a content library package.
- **Check `changed=` with `BIO LEVEL` and save first.** `MAP NEW` and a load within
  the same project can replace the open map without asking. `MAP NEW`,
  `MAP SAVE` and `MAP LOAD` without `PROJECT=` keep the current project.
- **Check `project=` with `BIO PING`.** It names the active `.bsproject` or is
  empty for standalone. `projectBuild=` identifies the loaded Build for
  Editor folder and is empty without a prepared build. For an unattended
  start, supply both files, for example
  `UnrealEd.exe -edserver -project="C:\Mods\Harbor\Harbor.bsproject" "C:\Mods\Harbor\Maps\Pier.unr"`.
  Passing only the project opens the interactive map picker. Passing only a map
  starts standalone.
- **Save changed packages before switching.** A `MAP LOAD` that selects a
  different project or enters or leaves standalone mode restarts UnrealEd.
  After running SDK Manager with `--build-for-editor`, issue `MAP LOAD`
  with the explicit `PROJECT=` again, even if the path is unchanged. A new
  build of the same project also restarts UnrealEd. A default Cancel keeps
  the current session.
- **On `ERR restarting UnrealEd`, stop sending commands.** Read `reconnect=`
  and `target=` from the reply. Run `edctl --pipe NAME exec "BIO PING"`,
  replacing NAME with the reconnect value. Allow time for startup and retry
  only the ping. Check `pid=`, `edserver=`, `project=`, `projectBuild=`
  and `map=` against the intended session and target before continuing.
  Never repeat the command that triggered the restart. If startup fails, check
  `System\Editor.log` and open the target manually with the original options.
- **Open a game map under its original name.** Use `WORKING=` to set a fresh
  `.unr` path outside the game installation. The same option migrates an older
  working map with embedded packages. Omit it for ordinary opens. Without a
  destination, conversion and migration choose an unused name in the SDK's
  `Maps` folder. Keep each path shorter than 200 characters. Check the new
  name with `BIO LEVEL` and use it for later opens. Allow extra time for the
  conversion worker. Save any changed packages named in an error.
- **After any other `MAP LOAD` error, check `map=` and `changed=` with `BIO LEVEL`.**
  If the file is missing or the editor rejects it before replacing the map, the open map
  keeps its name, unsaved changes and undo history. A failure during replacement clears
  the file name. Reload your saved copy before continuing in that case.
- **Read the `LOG` lines of `MAP LOAD` when the map is not your own.**
  `Failed to load '<package>'`: the map uses a package that the editor does not have. Its
  materials and meshes are `None`, and map check lists `NULL material reference(s)`. Ask the
  person for the package file, and load the map again before any work.
  `Missing Class Class <Package.Name>`: the map has actors or values of a class that the
  editor does not have. They are gone in the open map, and a save loses them in the file.
  Stop and tell the person.
- **In a map that a person made, know which actors are yours.** Actor names are numbers that
  the editor uses again, so "the low numbers are the person's" is wrong. Keep the `name=` of
  each reply, or give your actors names with a prefix of your own (section 13):
  `BIO ACTORS NAME=<prefix>*` then lists them.
- **If the editor goes down** the command answers `ERR critical error: ...` and the next
  calls end with exit code 2. The process ends by itself. Start the editor again,
  `MAP LOAD` the map's file, `BIO RESTORE` the last checkpoint. The reason is in
  `System\Editor.log` as `Critical:` lines.

## 3. The world in numbers

See [Concepts for Hammer, Radiant and Unreal Engine Users](../01-Getting-Started/05-Concepts-for-Hammer-Radiant-and-UE-Users.md), [BioShock Mapping Guidelines](../02-Level-Design/01-BioShock-Mapping-Guidelines.md), [BSP Geometry](../02-Level-Design/02-BSP-Geometry.md).

- **Axes and units.** X and Y are the floor plane, Z is up. The Top view and the plan
  picture show X to the right and Y down. A rotation is `Pitch,Yaw,Roll` with 65536 for a full
  turn: 16384 = 90 degrees. Yaw 0 looks along +X, yaw 16384 along +Y. Pitch -16384 points
  straight down.
- **The world starts solid.** You subtract rooms from it and add solid blocks inside them.
  A room is a subtracted solid cube; a wall between two rooms is the solid left between two
  subtractions, or an added block.
- **BSP is the shell only:** rooms, corridors, floor levels. Stairs, pillars, door frames,
  trim, furniture and lamps are static meshes from the content library. The kit meshes have
  their own collision.
- **Grid.** Block out on 64 units. Keep every brush vertex on a grid of 4 or more, rooms on
  16 or 32. Do not rotate or scale brushes: build the shape you need.

| Thing | Size |
| --- | --- |
| Player | 136 tall, 68 wide (crouched 80 tall) |
| Room height | a multiple of 128; 384 is the standard; halls 512 or 768 |
| Door opening | 192 wide, 256 tall |
| Corridor (kit tunnel sections) | 384 wide, about 336 clear height |
| Stair step | 16 rise, 32 run (stairs are meshes: `Gen_Stairs`) |
| Floor level differences | multiples of 128 |
| Big Daddy path | needs 140 of width and 172 of height (section 10) |

| Largest retail map | Count |
| --- | --- |
| Brushes | 1100 |
| Static mesh actors | 5300 |
| Lights | 890 |
| Zones | 112 |
| PathNodes | 750 |

## 4. Order of work

1. Rooms and corridors (section 5), a PlayerStart, `BIO BUILD GEOMETRY BSP`, a plan picture.
2. Zone portals and ZoneInfos (section 6), build again, `BIO ZONES`.
3. Surface materials (section 5), kit meshes and props (sections 7 and 8).
4. Lights and CubemapProbes (section 9), `BIO BUILD LIGHTING`, shots.
5. Volumes, PathNodes, doors (sections 5, 10, 12), `BIO BUILD PATHS`.
6. Scripts and game objects (sections 11 and 12).
7. `BIO BUILD` (everything), `BIO MAPCHECK`, plan and shots, fix, repeat (section 14).
8. Save, bake (section 15).

## 5. Geometry

See [BSP Geometry](../02-Level-Design/02-BSP-Geometry.md). Verbs: [Automation Verb Reference](02-Automation-Verb-Reference.md).

**A brush is made in three commands:** shape the builder brush, place it, apply it.

```
BIO BRUSH Cube Height=384 Width=768 Breadth=1024
BRUSH MOVETO X=0 Y=0 Z=192
BRUSH SUBTRACT
```

- `BIO BRUSH` alone lists the builders and their parameters. For `Cube`: `Breadth` is the
  size along X, `Width` along Y, `Height` along Z. The reply gives `size=` in world units:
  check it. Its `min=` and `max=` are for the place where the builder brush stands at that
  moment, which is the place of the brush before: `BRUSH MOVETO` comes next.
- The shape is centred on the brush's location. A room with its floor at Z=0 and a height
  of 384 has its brush at Z=192.
- `BRUSH SUBTRACT` cuts a room, `BRUSH ADD` makes a solid block. The reply has the new
  brush's name (`name=Brush6`): keep it, the surfaces are named by it.
- `Hollow=False` always. Subtract solid cubes for rooms.
- Two rooms join where their subtractions touch or overlap. A doorway is a small subtraction
  (192 x 256, as deep as the wall) between two rooms.
- `BRUSH ADD` and `BRUSH SUBTRACT` put the brush into the map's geometry at once. After any
  other change of a brush (moved with `BIO SET <brush> Location=`, deleted, imported), run
  `BIO BUILD GEOMETRY BSP`. Later brushes cut earlier ones.

**`BRUSH ADD FLAGS=<n>`** makes a special brush. The numbers add up:

| Brush | `FLAGS=` |
| --- | --- |
| Zone portal (section 6) | 67108873 (Portal 67108864 + Invisible 1 + NotSolid 8) |
| Semisolid: detail that must not cut the walls around it; must not touch another brush | 32 |
| Nonsolid: no collision | 8 |
| Invisible collision block | 33 (Invisible 1 + Semisolid 32) |

**Volumes and movers** come from the builder brush too: `BRUSH ADDVOLUME CLASS=<class>`
(`BlockingVolume`, `TriggerVolume`, `PhysicsVolume`, `FluidVolume`, `PathBlockingVolume`),
`BRUSH ADDMOVER CLASS=ScriptableMover STATICMESH=<Package.Name>`, `BRUSH ADDANTIPORTAL`. A
volume makes no zone and cuts nothing.

Deleting a physics volume also updates links to it. On an older working map,
run `BIO BUILD VOLUMES` alone to repair links to deleted volumes. Check
`volumes_remaining=0`, then save, reopen and run `BIO MAPCHECK`. This repair
preserves the BSP and actor regions. It takes one undo step when it changes
the map. Moving a volume requires a separate membership check.

**A room that is not a box** is a cylinder with flat sides. This is a room with 8 walls,
1024 from wall to wall, the walls square to the axes:

```
BIO BRUSH Cylinder Height=384 OuterRadius=512 Sides=8 AlignToSide=True
BRUSH MOVETO X=0 Y=4096 Z=192
BRUSH SUBTRACT
```

- With `AlignToSide=True`, `OuterRadius` is the distance from the centre to a wall, and the
  walls at the ends of the X and Y axes are square to them. The reply's `size=` shows it.
- The polygons are the walls (0 to `Sides` - 1), then the ceiling, then the floor. The
  `normal` column of `POLY SELECT BRUSH=` shows which wall is which.
- A box that you subtract across a flat wall makes a doorway, as for a box room.
- The geometry step can have the warnings `FPoly::Fix: Collapsed a point` and
  `FPoly::SplitWithPlane: Ignored front sliver` for such a room. Check the zones and a shot;
  if they are right, the warnings need no action.

**A floor inlay** (a carpet, a field of tiles) is an added brush 8 units thick, in the solid
below the floor, with its top in the floor plane (Z from floor - 8 to floor). It takes over
that part of the floor surface, and you give it its own material. On an upper storey keep it
thinner than the slab, or its underside shows in the ceiling below.

**Very large surfaces.** A build warning `Node side limit reached` comes from one very large
floor or ceiling polygon that touches many other pieces (the floor of a hall with many
doorways). The `points` column of `BIO GEOM` shows the corners of each polygon. Split the
surface with a floor inlay.

**Surfaces.** A surface is named by its brush and the brush's polygon index, which stay
through a rebuild. `POLY SELECT BRUSH=<brush>` selects all of a brush and lists them with
the direction each one faces; `BIO SURFS` lists every surface of the map. For a cube made by
`BIO BRUSH Cube` and subtracted:

| `POLY=` | Surface of the room |
| --- | --- |
| 0 | wall at the low X end (faces +X) |
| 1 | wall at the high Y end (faces -Y) |
| 2 | wall at the high X end (faces -X) |
| 3 | wall at the low Y end (faces +Y) |
| 4 | ceiling |
| 5 | floor |

For an added cube 4 is its top and 5 its bottom. A polygon that other geometry covers or
cuts away whole has no surface (the end of a corridor that opens into a room): `POLY SELECT`
of it is `ERR`.

```
POLY DEFAULT TEXTURE=Hyd_FloorsWallsAndCeilings.Plaster_Panel
# ... every brush added or subtracted from here on gets that material ...
POLY SELECT BRUSH=Brush6 POLY=5
POLY SELECT ADD BRUSH=Brush7 POLY=5
POLY SET TEXTURE=Gen_FloorsWallsAndCeilings.floor_walnut
POLY SELECT ALL
POLY TEXALIGN BOX
BIO DESELECT
```

- On Steam Legacy Edition, use the plaster material above for lit BSP walls.
  `Gen_FloorsWallsAndCeilings.Cream_Plaster` can look correct in the editor
  and draw black in the game. If `BIO MAPCHECK` warns about a material on lit
  BSP, use `BIO SURFS MATERIAL=Gen_FloorsWallsAndCeilings.Cream_Plaster`
  with the reported material name to find all its surfaces. See [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md)
  for replacement steps.
- Set the current material with `POLY DEFAULT TEXTURE=` **before** you make the rooms; then
  change the floors and ceilings.
- A material is always a full name, `Package.Name` or `Package.Group.Name`. Find one with
  `BIO ASSETS CLASS=Shader PACKAGE=Gen_FloorsWallsAndCeilings` (section 8). The game's content
  uses Shader materials, almost never a bare texture.
- `POLY TEXALIGN BOX` aligns a whole room. `POLY TEXALIGN PLANAR TAXIS=Z` is for floors,
  `TAXIS=WALLS` for walls; `UTILE=` / `VTILE=` with `FACE` repeat the material.
- `POLY SET LIGHTMAPSCALE=<n>`: world units for one lightmap texel. 32 is the default; 8 to
  16 for a floor under a lamp; never below 16 on a large surface.
- `POLY SET SETFLAGS=<n>` / `CLEARFLAGS=<n>` for surface flags; `BIO SURFS` shows them as
  names and as `flagbits`. Fake Backdrop (a sky surface) is 128, Unlit 4194304, Two Sided 256.

## 6. Zones and portals

See [Zones and Portals](../02-Level-Design/03-Zones-and-Portals.md). A zone is a part of the map that portals close off. The game draws, lights and
fogs by zone, and a ZoneInfo gives a zone its ambient light. A map without a ZoneInfo is
black where no light reaches.

- **A portal** is a sheet that fills an opening exactly: its edges on the edges of the
  opening or inside the solid, no gap. A portal in open space closes nothing.
- Put one in every doorway, at each end of a corridor, at the top and bottom of a stairwell.
  One zone a room or corridor segment.

```
BIO BRUSH Sheet Height=256 Width=192 Axis=AX_XAxis
BRUSH MOVETO X=512 Y=0 Z=128
BRUSH ADD FLAGS=67108873
ACTOR ADD CLASS=ZoneInfo X=640 Y=64 Z=200
BIO BUILD GEOMETRY BSP
BIO ZONES
```

- `Axis=AX_XAxis`: the sheet stands across X (it closes an opening that you walk through
  along X); `Width` is its size along Y, `Height` along Z. `AX_YAxis`: across Y, `Width`
  along X. `AX_Horizontal`: flat, `Width` along X and `Height` along Y. The reply's `size=`
  shows it.
- Allow up to 127 zones separated by portals or solid space. Zone 0 is
  reserved. If the build reports more zones, reduce the number of isolated
  spaces or portals and rebuild. Map Check and bake detect the overflow
  even after you save and reopen the working map.
- **One ZoneInfo in each zone,** in open space, away from walls. `BIO ZONES` after a build:
  `zones=` (one more than your rooms: zone 0 is "no zone"), `zoneinfosoutside=0` and
  `zoneinfosduplicate=0`, a ZoneInfo name in every row but zone 0, and `connected` naming
  the neighbours. Fewer zones than rooms: a portal has a gap.
- Ambient light of a zone, the retail values:

```
BIO SET ZoneInfo0 NormalPressureAmbientColorHigh=(R=32,G=44,B=53) NormalPressureAmbientColorHighMultiplier=40 NormalPressureAmbientContrastPower=2
```

- The ambient colour sets most of the strength. A ZoneInfo with a colour and the
  multiplier's default of 1 gives almost no light: set the multiplier and the contrast power
  as above.
- Distance haze for a long hall:
  `BIO SET <ZoneInfo> bDistanceFog=True DistanceFogColor=(R=14,G=34,B=30) DistanceFogStart=600 DistanceFogEnd=7000`.
  It shows in a `MODE=lit` shot of a hall 6000 long and makes no difference in rooms. It is
  not tested in the game.

**The sky** (the ocean and the city behind a window) is a box of its own, far from the
rooms, with the sky mesh in it. One for a map.

```
BIO BRUSH Cube Height=1536 Width=1536 Breadth=1536
BRUSH MOVETO X=0 Y=-7000 Z=0
BRUSH SUBTRACT
STATICMESH ADD NAME=gen_skyboxmoses.skybox_city X=0 Y=-7000 Z=0
BIO SET StaticMeshActor9 bUnlit=True Rotation=(Yaw=49152)
ACTOR ADD CLASS=SkyZoneInfo X=0 Y=-7000 Z=0
POLY SELECT BRUSH=Brush8 POLY=1
POLY SET SETFLAGS=128
BIO DESELECT
```

- The sky box touches no room. The mesh is a sphere with its pivot in its centre; the
  SkyZoneInfo stands in the centre of the sphere. The sphere has the same picture two times
  around: a yaw and that yaw + 32768 look the same.
- **The player sees the sky through surfaces with the Fake Backdrop flag** (128). Make a
  chamber behind the window: a subtracted box as large as the view needs, with the flag on
  its far wall, its side walls and its ceiling (the last three lines of the block set it on
  one wall). The floor of the chamber, rocks and other props, and lights in the chamber are
  the near part of the view.
- The chamber is a zone: a portal in the window opening and a ZoneInfo in the chamber.
- Never put the SkyZoneInfo into a playable zone.
- A shot shows the sky only with `SHOW=Backdrop` (section 14).

## 7. Actors and properties

See [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md), [Static Meshes](../03-Art-and-Audio/01-Static-Meshes.md). Verbs: [Automation Verb Reference](02-Automation-Verb-Reference.md).

```
ACTOR ADD CLASS=PlayerStart X=-256 Y=0 Z=80
STATICMESH ADD NAME=Gen_Decor.bench X=1152 Y=128 Z=0
BIO SET StaticMeshActor0 Rotation=(Yaw=16384)
BIO SET Light2 LightBrightness=0.7 LightRadius=500 LightColor=(R=255,G=235,B=174)
```

- **The reply names the actor** (`name=`) and says where it is (`location=`). The editor
  does not put an actor that collides into geometry: it moves or lifts it. A PathNode asked
  for at Z=48 stands at Z=103. Read `location=`; `BIO SET <actor> Location=(...)` moves it
  to an exact place.
- **A class** is found by its name when it is loaded (`BIO CLASSES PARENT=<class>
  PLACEABLE`), and loaded by `Package.Name` when it is not (`ACTOR ADD
  CLASS=Doors.MedicalDoor`; `BIO ASSETS KIND=Class SEARCH=<words>` finds the package).
- **A value is written as T3D writes it:** `Location=(X=16,Z=-32)` (members that you do not
  name keep their value), `Skins(0)=Shader'Pkg.Name'`, `bHidden=True`,
  `LightEffect=LE_Spotlight`, `Tag=Lift1`, a whole array `SpawnZones=(ZoneA,ZoneB)`, a text
  with a blank in quotes. No blank on either side of `=`. One bad value and nothing is
  written. The reply shows each value as it was read back.
- **Look before you write:** `BIO OBJ <actor>` shows what differs from the class,
  `BIO OBJ <actor> PROP=<a>,<b>` shows named properties with the names of an enum's values,
  `BIO OBJ <class>` shows the class's defaults. The `edit` column says what `BIO SET` does
  with a property: `yes`, it writes it; `no`, it refuses it; `elements`, the array has a
  fixed number of elements and `BIO SET` writes one that is there.
- **A property name that ends in a number has two spellings.** The script source and some
  documents write `WaterMesh_1`, `Slot_1`; the Properties window, the `BIO` reports and
  exported T3D text write `WaterMesh1`, `Slot1`. The `BIO` verbs and T3D text take both.
- **Lists:** `BIO ACTORS [CLASS=] [NAME=] [TAG=] [LABEL=] [ZONE=] [BOX=] [PROPS=a,b]`.
- **Select, copy, delete:** `BIO SELECT <actor> [<actor> ...]` (patterns with `*`),
  `ACTOR DUPLICATE` (the copy is the selection afterwards, a little off the original:
  `BIO SELECT` alone gives its name, `BIO SET` moves it), `ACTOR DELETE` (the selected
  actors), `BIO DESELECT`.
- **Three names.** `Name` is the object's name (`Light2`): what the `BIO` verbs take. `Tag`
  is the stock Unreal link, used by movers and attachments. **`Label` is how scripts,
  keypads, switches and spawned AI find an actor.** Give a Label to every actor that
  something refers to.
- **PlayerStart:** one for a map, above the floor, yaw = where the player looks. It must
  come out in a zone, not in zone 0.
- **Static meshes:** uniform `DrawScale` on props only; rotate in steps of 16384 where you
  can. `Skins(n)=` replaces material slot n. Use library meshes: they have the collision
  shapes of the game's own maps. `BIO SET <actor> StaticMesh=StaticMesh'<Package.Name>'`
  gives a placed actor another mesh. `BIO ACTORS CLASS=StaticMeshActor PROPS=StaticMesh`
  lists the actors with their meshes: use it to find the actors of one mesh.
- **Actor scaling is uniform.** Use `DrawScale`. On an older or imported map, an
  **Uneven scale** warning from `BIO MAPCHECK` means the game skips collision shapes.
  Inspect the actor with `BIO OBJ <actor> PROP=DrawScale,DrawScale3D`. To clear both
  factors, select just that actor with `BIO SELECT <actor>`, run `ACTOR RESET SCALE`,
  then apply the size you need with `BIO SET <actor> DrawScale=1.5`. Check the
  [mesh and its collision](../03-Art-and-Audio/01-Static-Meshes.md#scaling-a-mesh-without-losing-collision)
  before rebuilding AI paths.
- **Small props have collision** (stools, rope poles, carpets, bottles). A prop in the way of
  a path or of the PlayerStart counts as a wall (section 10).
  `BIO SET <actor> bCollideActors=False bBlockActors=False` takes its collision away.
- **A placeable class that shows a skeletal mesh** (`ShockDesignerClasses.AnimatedSlotMachine`)
  is added and turned like any actor. `BIO GEOM` has its box.
- **A changed property of a volume, a mesh or a light raises `lightchanged=`:** build the
  lighting again before the save.

The `category` column of `BIO OBJ` is the category of the Properties window. `None` is a
property that the window shows without a category name: the fields of script actions,
triggers, spawners and the spawning manager. `-` is a property that the window does not
show. The fields of an action are its first rows, before `actionDisplayName`.

## 8. Find assets

`BIO ASSETS` lists the content library without loading anything ([Automation Verb Reference](02-Automation-Verb-Reference.md)). The `ref`
column is the text a property takes.

```
BIO ASSETS PACKAGES FOLDER=Generic
BIO ASSETS KIND=StaticMesh SEARCH="lamp wall -broken" LIMIT=40
BIO ASSETS CLASS=Shader PACKAGE=Gen_FloorsWallsAndCeilings
BIO ASSETS KIND=Class PARENT=Pickup
BIO OBJ StaticMesh'Gen_Decor.bench'
```

| Package | Holds |
| --- | --- |
| `Gen_FloorsWallsAndCeilings` | tiling surface materials |
| `Gen_Architecture`, `Gen_Archways`, `Gen_Stairs`, `Gen_Doors`, `Gen_Windows` | the building kit: tunnels, arches, pillars, stairs, door frames, windows |
| `Gen_Decor`, `Gen_Office`, `Gen_Library`, `Gen_Kitchen`, `Gen_Containers` | props |
| `Gen_Lights` | light fixtures, light beam meshes, neon |
| `Gen_Signs`, `Gen_Glass`, `Gen_Water` | signs, glass, water |
| `Wel_`, `Med_`, `Fis_`, `Hyd_`, `Mar_`, `Rec_`, `Eng_`, `Res_`, `Sci_`, `Gau_` | art of one district |
| `ShockDesignerClasses`, `ShockAIClasses`, `Doors` | the placeable game classes |

`STATICMESH ADD NAME=` and `POLY SET TEXTURE=` take the path inside the ref
(`Gen_Decor.bench`); `BIO SET` takes the whole ref. Both load the asset. Effects are
`KIND=Emitter`, not `KIND=Class` (section 12).

**Learn a mesh before you use it.** The name does not tell the size, the place of the pivot
or the front. The pivots of the library are at a corner, at the back, in the middle or at
the top.

1. `BIO OBJ StaticMesh'<Package.Name>'` has the line `box=x1,y1,z1,x2,y2,z2`: the mesh
   around its pivot at yaw 0 and `DrawScale` 1. `size=` is its width along X, Y and Z.
   Nothing is added to the map. Keep the six numbers.

   ```
   box=-129.208,-106.883,-0.016,129.445,1.554,130.665
   size=258.653,108.437,130.682
   ```

   This is `Gen_Decor.bench`: 259 wide along X and 108 deep. Its pivot is at the middle of
   one long side (Y goes from -107 to 2) and at the bottom (Z starts at 0). A mesh with Z
   from -90 to 0 hangs from its pivot; a mesh with equal numbers on both sides of 0 has its
   pivot in the middle.
2. Place by the footprint, not by the pivot: from the six numbers, work out the location
   that puts the centre of the footprint at the X, Y you want and the bottom at the floor.
   For a yaw of 16384, 32768 or 49152 turn the six numbers first (a quarter turn carries
   +X to +Y, +Y to -X).
3. The box does not show what the mesh is or which side is its front. After you add the
   mesh, take a shot with `MODE=unlit ACTOR=<name>`.

To look at many meshes that you do not know, add them in rows in a map of their own (a
large lit room) and take the shots there. `MAP NEW` drops the open map, so save your map
first and load it again afterwards.

These rules held for the kit meshes that were used so far. Check each new mesh with a shot.

| Mesh | Rule at yaw 0 |
| --- | --- |
| Wall mesh (`Med_`, `Gen_` panels, most wall signs and neon signs) | its back is at Y=0 of the pivot and its front looks along -Y. On a wall at high Y: yaw 0; at low Y: 32768; at low X: 16384; at high X: 49152 |
| Ceiling mesh | its top is at Z=0 of the pivot |
| Prop | most look along -Y. `Res_Decor.fridge` and `Gen_Library.BookShelfLarge` look along +Y; `med_furniture.med_cabinet_01` looks along -X |
| Door actor (`Doors.<class>`) | the passage is along X |
| `Gen_Doors.Medical_Door_Frame` | 356 wide, 391 high; the arch is 104 deep and its threshold on the floor is 196 deep (the `box` has the 196); the passage is along Y; made for a wall 96 thick with an opening 256 x 256 |
| `Gen_Windows.Window_256_512` | 512 wide, 256 high, pivot at the bottom centre; the pane stands in the plane of X and Z (it closes an opening in a wall at high or low Y) |
| `Gen_Windows.interior_window_256x256` | 256 wide, 16 thick, 256 high, pivot at the bottom centre, the pane in the plane of X and Z; it has its glass |
| `Gen_Lights.Light_Wall_02` | it sticks out along -X, not -Y. `Gen_Lights.light_ceiling` hangs 90 below its pivot |
| `Rec_Mall.store_front_small` | the door opening is 224 wide and 256 high, its centre 8 units to +X of the pivot |
| `Gen_Stairs.stairs` | carries AI paths (section 10); `Gen_Water.FX_StairWater_C` goes at the same location and rotation |
| `Gen_Library.BookShelfLarge` | the books are meshes of their own (`Gen_Library.BooksShelved01` to `06`) at the same location and rotation |
| `ShockDesignerClasses.AnimatedSlotMachine` | the front looks along -Y; the actor's place is 10 above the floor |
| `PlaceableVendingStation` | the front looks along -Y; its place is about 12 above the floor. The front of `PlaceableVendingStationAlt` and of `PlaceableHealthStation` looks along +X |

A wall mesh on a wall that is not on an axis: the yaw is the angle that turns the direction
(0, -1) to the direction that points from the wall into the room.

Names that mislead: `Gen_Signs.ad_01`, `ad_large` and `frame_and_light` are frames without a
picture. `Gen_Decor.Small_Stage` is a round drum (`Rec_Mall.sculpture_base`, 566 wide and 56
high, is a platform). `Gen_Lights.light_chandelier_wide` is 374 high: it hangs into a
walkway. `Gen_Decor.Palm_Tree` is shiny yellow in a lit shot.

## 9. Lighting

See [Lighting](../03-Art-and-Audio/04-Lighting.md), [BioShock Mapping Guidelines](../02-Level-Design/01-BioShock-Mapping-Guidelines.md). The bake stores how much of each light reaches each point; it has **no
bounce light**. A room with one lamp has black shadows and a black ceiling. Fill comes from
the zone's ambient colour (section 6) and from extra dim lights.

| Property | Class default | What retail maps use |
| --- | --- | --- |
| `LightBrightness` (0 to 5) | 0.35 | point 0.6 to 0.75, spot 1.3 to 1.5 |
| `LightRadius` | 1024 | point 300 to 500, spot 600 to 800 |
| `LightEffect` | `LE_Pointlight` | `LE_Spotlight` for 1 in 4; `LE_Sunlight` only outdoors |
| `LightCone` (spot) | 128 (120 degrees) | 50 to 60; a narrow beam 25 to 32 |
| `LightColor` | white | fill `(R=170,G=255,B=210)`; accent `(R=255,G=235,B=174)`; white is rare |
| `LightType` | `LT_Steady` | `LT_Flicker`, `LT_SubtlePulse`, `LT_Pulse` on 1 in 8 |

- The light is full at its place and zero at `LightRadius`; half of it is gone at half the
  radius. A spot, sun or directional light shines along its rotation:
  `Rotation=(Pitch=-16384)` is straight down.
- **A static mesh takes its 3 strongest lights** (`MaxLightsStatic`), a BSP surface takes
  all. Keep radii small: one point light for a bay, 6 to 15 lights for a zone. Delete lights
  you do not need: a light with `LT_None` still takes a slot.
- Put a fixture mesh from `Gen_Lights` at every light, and the Light just outside the mesh:
  a light inside a closed mesh is blocked by it.
- **One `CubemapProbe` for a room** with reflecting surfaces, at eye height, away from
  walls. After you add or move one: geometry build, then lighting build.
- **Every light edit needs `BIO BUILD LIGHTING` before a bake** (a moved, added or deleted
  light, mesh or brush; a changed radius, cone, colour, brightness or lightmap scale). The
  game skips a light that was changed after the last lighting build. `BIO LEVEL` shows the
  count as `lightchanged=`.
- Read the `info` rows of the lighting step: `unsupported materials=0`, and one
  `Cubemap bake:` row a probe.
- **A large hall needs more lights than a room.** A store floor of 8192 x 4096 had 44 to 61
  lights in a zone, and the editor built it. What the game does with that many is not
  tested.
- **A mesh that glows lights nothing.** A fixture with a glowing bulb glows also without a
  Light (`Rec_Architecture.zoo_column` has a glowing capital). Keep a Light beside each one,
  or the glow stands in a dark room.
- A light inside an open mesh (a fireplace with arches) shines through the openings only;
  the mesh itself stays black. `Gen_Lights.Light_Beams` with `bUnlit=True` makes shafts of
  light for a tall room.

**A dark, dirty room** (the look of most of the game) is made with less light, not with dark
materials:

- no fill lights; point lights at brightness 0.4 to 0.6 and radius 380 to 440;
- amber `(R=255,G=196,B=120)` and sick green `(R=170,G=215,B=140)` in place of near-white;
- one strong spot (brightness 2.2, cone 64) as the only bright place of the room;
- the lights at fixtures small and warm (0.8, radius 520, `(R=255,G=205,B=140)`), so that
  each fixture makes a pool of light;
- `LT_Flicker` on a lamp that is meant to look broken, `LT_SubtlePulse` on some spots;
- no Light without a fixture, apart from the dim fills of a large hall (0.45, radius 560).

**To change the lights of a map that a person made,** sort the rows of `BIO LIGHTS` by
effect, brightness, radius and height into kinds (fills, fixture lamps, key spots), and
change a kind as a whole. Take a shot from the same place before and after.

## 10. AI paths

See [AI Paths](../05-Gameplay-Systems/03-AI-Paths.md). AI walks only along the path network. Every node is placed by hand.

- `ACTOR ADD CLASS=PathNode X= Y= Z=` anywhere above the floor; the path build puts each
  node on the floor below it (its place is then 101 above the floor).
- A node in each room, **one on each side of every doorway**, at most 1200 units between
  neighbours, with a clear walk between them: steps up to 32, no jumps, no drops, nothing
  across furniture.
- Size classes: a corridor under 140 wide or an opening under 172 high has no path for a
  Big Daddy.
- `BIO BUILD PATHS` after the geometry is final and after every change of a node, a door or
  a GathererVent. Read `nopaths=` (nodes that no path leaves: must be 0), `reachspecs=`, and
  the rows. The plan picture draws the paths; `BIO GEOM` has them as the `paths` column.
- `FlyingPathNode`s (security bots only): 200 to 250 above a ground node, 150 or less apart.
- **After each path build, read the Z of every node** (`BIO ACTORS CLASS=PathNode`). A node
  that is not 101 above its floor stands on a prop or on a railing, and links only to other
  such nodes. Move it 60 or more away from the prop, or take the prop's collision away
  (section 7).
- **Read the PlayerStart's location too.** A prop on the PlayerStart lifts it by the prop's
  height, and the build has the row `PlayerStart is not useable`.
- **A large room needs a ring of nodes,** not one node at each doorway: two nodes more than
  1200 apart have no path, also with a clear walk between them.
- **Stairs** made of `Gen_Stairs.stairs` meshes carry paths: one node at the foot, one on the
  flight, one at the top.
- **Check the network as a graph.** `nopaths=0` does not say that the network is one piece.
  Read the `paths` column of `BIO GEOM` and count the parts that have no path between them:
  the count must be 1. The usual causes of more parts: a lane behind a row of props, a
  planter in a narrow lane, a node on a prop.
- **Plan the nodes of a room full of props before the build.** Take the `box` of every mesh
  from `BIO GEOM` and grow it by 38 (58 for a lane that must be safe). A node and each
  straight line between two neighbours must stay out of every grown box. The box of a mesh
  that is turned by 45 degrees, and of a column with a wide capital, is larger than the
  mesh: take a column as a circle. For a floor with many aisles, make the nodes as a lattice
  on the aisle lines, drop the ones that fail this test, and import the rest as T3D
  (section 13).

## 11. Scripts

See [Scripting Basics](../04-Level-Scripting/01-Scripting-Basics.md), [Scripting Logic and Variables](../04-Level-Scripting/02-Scripting-Logic-and-Variables.md), [Scripting Action Reference](../04-Level-Scripting/03-Scripting-Action-Reference.md), [Scripting Examples](../04-Level-Scripting/04-Scripting-Examples.md). Scripts run only in the game: the editor checks no Label, no message class, no
target. Be exact.

**The model.** A `Script` actor holds a list of action objects (`Actions`) that run top to
bottom. It starts when it gets a message that passes three tests: the sender's `Label` is in
the script's `TriggeredBy` (a text, names with commas; `all` is any sender), the message's
class fits `scriptMessageClass`, and `messageFilter` (if set) matches. **The receiver names
the sender.** Actions name their targets by `Label`.

| Sender | `scriptMessageClass` | `TriggeredBy` |
| --- | --- | --- |
| `TriggerRadius` (an actor; set `CollisionRadius`, `CollisionHeight`: the default 40 x 40 is smaller than the player) | `MessageTriggerEnter` / `MessageTriggerExit` | the trigger's Label |
| `TriggerVolume` (a volume, section 5) | `MessageTriggerVolumeEnter` / `...Exit` | the volume's Label |
| The level starting | `MessageLevelStarted` | `all` (the level's Label is the file name of the bake, which differs under a test name; section 15) |
| Another script's `ActionSendTriggerMessage` | `MessageTrigger` | that script's Label |
| A timer (`ActionStartTimer`) | `MessageTimerExpired` | the Label of the script that owns the timer |
| A switch or other reactive object used | `MessageRAReacted` | the object's Label |
| A hack finished | `MessagePlayerFinishedHacking` | the object's Label |
| A keypad code typed | `MessageDoorKeypadUsed` | the keypad's Label |
| The player picks an item up | `MessageReceivedInventory` | `Player` |

**Build one with commands:**

```
ACTOR ADD CLASS=TriggerRadius X=640 Y=0 Z=96
BIO SET TriggerRadius0 Label=HelloTrigger CollisionRadius=128 CollisionHeight=96 MaxEnterCount=1
ACTOR ADD CLASS=Script X=640 Y=64 Z=96
BIO SET Script0 Label=HelloScript TriggeredBy=HelloTrigger scriptMessageClass=Class'Scripting.MessageTriggerEnter'
BIO NEW Script0 Actions CLASS=ActionPrintClientMessage
BIO SET Script0.ActionPrintClientMessage0 MessageText="Hello from HelloTrigger" MessageType=Important
BIO NEW Script0 Actions CLASS=ActionIf
BIO NEW Script0.ActionIf0 testsOr CLASS=BooleanStatement
BIO SET Script0.ActionIf0.BooleanStatement0 lhs=Global_Visits logicOp=LOGICOP_GREATER rhs=2
BIO BIND Script0.ActionIf0.BooleanStatement0 lhs VARIABLE=Global_Visits
BIO NEW Script0.ActionIf0 trueActions CLASS=ActionWait
BIO BIND Script0.ActionIf0.ActionWait0 Seconds ACTION=ActionRandomNumber
BIO SET Script0.ActionIf0.ActionWait0.ActionRandomNumber0 minimum=1 maximum=3
```

- `BIO NEW <object> <slot> CLASS=<class>` adds an action at the end of a slot (`Actions`,
  and inside actions `trueActions`, `elseActions`, `loopActions`, `forActions`, `testsOr`).
  Without `CLASS=` it lists the classes that the slot takes.
- **Use the `name=` of the reply for the next command.** An object inside an action has the
  action in its name: `Script0.ActionIf0.ActionWait0`, not `Script0.ActionWait0`. The
  number at the end is the editor's choice (the second script of a session gets
  `ActionIf1`).
- `BIO BIND <action> <field> VARIABLE=<name>`: the field reads a script variable.
  `BIO BIND <action> <field> ACTION=<class>`: a nested action gives the value at run time.
  `BIO BIND <action> <field>` alone lists what the field takes.
- Read a script back with `BIO OBJ Script0` (the `Actions(n)` rows), then `BIO OBJ` of each
  action; or `BIO SELECT Script0`, `BIO EXPORT FILE=... SELECTED` and read the text.
- A script with many actions is quicker to write as T3D (section 13).

**The actions you need most** (fields in brackets; [Scripting Action Reference](../04-Level-Scripting/03-Scripting-Action-Reference.md) has all of them):

| Work | Actions |
| --- | --- |
| Flow | `ActionIf` (`testsOr`, `trueActions`, `elseActions`), `ActionLoop` (`loopActions`) with `ActionExitLoop`, `ActionWait` (`Seconds`), `ActionExitScript`, `ActionStartTimer` (`Seconds`), `ActionScriptNote` (`Note`) |
| Tests | `BooleanStatement` (`lhs`, `logicOp`, `rhs`), `TruthStatement` (`Value`), `AndStatement` / `OrStatement` (`lhs`, `rhs`), `NotStatement` (`rhs`) |
| Variables | `ActionVariableAssign`, `ActionVariableAssignIfNotExist` (`lhs`, `rhs`), `ActionVariableIncrement` (`Target`) |
| Other scripts | `ActionSendTriggerMessage`, `ActionBlockingExecuteScript` / `ActionNonBlockingExecuteScript` (`targetScript`) |
| Any actor | `ActionSetProperty` (`Object`, `Property`, `NewValue`), `ActionGetProperty`, `ActionHideOrShowActor` (`ActorLabel`, `HideActor`), `ActionDestroyActor` (`Target`), `ActionSetLightProperties` |
| Doors | `ActionUnlockDoor`, `ActionLockDoor`, `ActionOpenDoor`, `ActionCloseDoor` (`DoorLabel`) |
| AI | `ActionSpawnAI` (`AITypeToSpawn`, `SpawnLocationLabel`, `SpawnedAILabel`), `ActionAttackTarget` (`AILabel`, `TargetLabel`), `ActionSetAIPatrol` |
| Player | `ActionPrintClientMessage` (`MessageText`, `MessageType`), `ActionGiveItemsToPlayer` (`ItemClass`, `StackSize`), `ActionChangeLevel` (`MapName`, `StartLocationLabel`) |
| Sound and effects | `ActionPlayEffect` (`EffectTag`, `ActorLabel`) |

**Rules that cost a playtest when broken:**

- A script with an empty `TriggeredBy` never starts from a message.
- `MessageTriggerEnter` is for a TriggerRadius, `MessageTriggerVolumeEnter` for a
  TriggerVolume. They do not stand in for each other.
- `ActionPrintClientMessage` shows nothing unless `MessageType=Important`.
- A script has no "once" switch. Run-once is a last action `ActionSetProperty`
  `Object=<the script's own Label> Property=enabled NewValue=False`, or `MaxEnterCount=1` on
  the TriggerRadius, or `TriggerOnlyOnce=True` on the TriggerVolume.
- An `ActionLoop` needs an `ActionWait` inside, and `bIsGameCritical=False` on the loop and
  on its actions.
- A variable is made by the first `ActionVariableAssign`; its type comes from the first
  value. `Global_<name>` is seen by every script and kept through level changes; another
  name belongs to its Script actor. Make a variable (`ActionVariableAssignIfNotExist`)
  before a test reads it: a test of a variable that does not exist is false without a word.
  Never give a variable the name of a Label.
- Actions that need a target stop the game with an error box when no actor has that Label.
  Check every Label you wrote: `BIO ACTORS LABEL=<label>` must list the actor.
- Doors are not movers: door actions for doors, `ActionSendTriggerMessage` for a
  `ScriptableMover` whose `TriggeredBy` names the script.
- Retail doors start locked (`bLocked=True`): unlock, then open.

## 12. Game objects

Each kind of object has its own document in this guide, with the properties and the values.
Read it before you place the object.

| Object | Classes | Must be set | Read |
| --- | --- | --- | --- |
| Door | `Doors.<class>`: `MedicalDoor`, `BulkheadDoors`, `HighRentDoor`, ... | nothing: it opens when a pawn comes near. A `Label` if anything refers to it. A PathNode on each side | [Doors](../02-Level-Design/05-Doors.md) |
| Pickup | `ShockDesignerClasses.WrenchPickup`, `PistolPickup`, ... | `ItemClass` of its loot specification (below) | [Pickups and Loot](../05-Gameplay-Systems/01-Pickups-and-Loot.md) |
| Machine | `PlaceableVendingStation`, `PlaceableHealthStation`, `PlaceableGrowthStation`, `ResurrectionStation`, ... | names of ini sections: `VendingTableName=DeckOneVendingTable1`, `HackInfoName=VendingStationDeck1` | [Machines](../05-Gameplay-Systems/02-Machines.md), [Hacking](../05-Gameplay-Systems/09-Hacking.md) |
| AI | `AggressorSpawner`, `ProtectorSpawner`, and a SpawningManager in the LevelInfo | below | [Spawning AI](../05-Gameplay-Systems/04-Spawning-AI.md) |
| Patrol | `PatrolPoint`, the manager's `Patrols` | the spawner's `InitialPatrol` | [Patrols](../05-Gameplay-Systems/05-Patrols.md) |
| Little Sisters | `PlacedGathererVent`, a ProtectorSpawner in the same spawn zone | `SpawnZones`; a path build with the vent in its final place | [Little Sisters and Gatherer Vents](../05-Gameplay-Systems/06-Little-Sisters-and-Gatherer-Vents.md) |
| Corpse | `AggToastyBooty`, `CorpseMaleBooty`, ... | fit the posed body to the surface (below) and list the spawn zone in the owning ZoneInfo's `SpawnZones` | [Corpses](../05-Gameplay-Systems/07-Corpses.md) |
| Security | `SecurityCameraSpawner`, `TurretSpawner`, `SecurityBotSpawner`, `PlaceableSecurityStation` | the type class, `SpawnZones`, `HackInfoName` | [Security](../05-Gameplay-Systems/08-Security.md) |
| Effect | `FXClass.<name>`: `MistLow`, `Drips_Gen`, `Fire_Mid`, `Flies`, ... | nothing | [Visual Effects](../03-Art-and-Audio/07-Visual-Effects.md) |
| Water | a sheet brush, `FluidVolume`, `CascadingWaterVolume`, the meshes of `Gen_Water` | below | [Water and Fluids](../03-Art-and-Audio/05-Water-and-Fluids.md) |

- **A door** stands in its opening, turned to it, with a frame mesh from `Gen_Doors` around
  it. The path build puts it on what is below it; do not set its height by hand. Its place
  is then its `CollisionHeight` minus 1 above that surface: on a bare floor a `MedicalDoor`
  is at floor + 129 and `BulkheadDoors` at floor + 121. A frame mesh has a threshold, and the
  door stands on it: a `MedicalDoor` in `Gen_Doors.Medical_Door_Frame` is at floor + 140. Map check has a
  warning `NULL static mesh reference (DT_StaticMesh)` for each door: expected, a door gets
  its model in the game (a viewport and a shot draw it).
- **A pickup** comes with a loot slot and an empty loot specification. `BIO OBJ <pickup>`
  shows the slot's name, `BIO OBJ <pickup>.<slot>` the specification's name; then
  `BIO SET <pickup>.<slot>.<specification> ItemClass=Class'ShockDesignerClasses.WrenchPickupItem'`
  (`PistolPickup` takes `PistolPickupItem`; [Pickups and Loot](../05-Gameplay-Systems/01-Pickups-and-Loot.md) has the others). Without an
  `ItemClass` the player gets nothing.
- **For a human corpse lying on the floor**, try the supporting surface's Z plus 83 as a
  starting point. Check the actual `Location` after adding or importing the actor. The
  collision cylinder can clear the floor while the body is buried. Take a low side shot
  in `MODE=unlit` and another in `MODE=lit`. Adjust Z until the body rests on the surface,
  clear of nearby props. Wireframe shows through floors. Check again after changing
  `StartingPose`. Fit seated and hanging poses to their own supports.
- **AI needs a spawning manager,** or nothing ever spawns:

```
BIO ACTORS CLASS=LevelInfo
BIO NEW LevelInfo0 SpawningManager CLASS=SpawningManager
BIO NEW SpawningManager0 SpawningZones CLASS=SpawnZoneInfo
BIO SET SpawningManager0.SpawnZoneInfo0 SpawnZoneName=MainZone
BIO SET SpawningManager0 AIArchetypeNames=(ToastyMelee,LadySmithMelee)
ACTOR ADD CLASS=AggressorSpawner X=1300 Y=-200 Z=101
BIO SET AggressorSpawner0 InitialAITypes=(Class'ShockAIClasses.SpawnedMeleeThug') SpawnZones=(MainZone)
```

  The LevelInfo's name differs from map to map, and a save gives it a new name (the editor
  saves the map by itself every few minutes): take it from the first command each time. A spawn zone
  is a name, not a BSP zone. `AIArchetypeNames` are sections of `System\Spawning.ini`. Use
  the `ShockAIClasses.Spawned*` classes, never the base classes of `ShockAI`. The bake's log
  then has `Bake: registered AggressorSpawner0 in spawn zone 'MainZone' ...`.
- **Loot for a spawned class** goes in the manager's `DefaultAILoot`. Follow
  [Pickups and Loot](../05-Gameplay-Systems/01-Pickups-and-Loot.md#what-an-ai-carries)
  for the commands. A new `Container` already owns three `LootSlot` objects. Read their
  names with `BIO OBJ <container> PROP=LootSlots` and create a `LootSpec` on each slot you
  want to use. The slot references themselves are read-only.
- **Ini names are typed, and a wrong one fails without a word** in the game
  (`VendingTableName`, `HackInfoName`, `AIArchetypeNames`, loot table names). Copy them from
  the object's guide document or from `System\LootTables.ini`, `Hacking.ini`, `Spawning.ini`.

**Effects** (mist, drips, fire, flies, bubbles) are ready-made emitter classes of the package
`FXClass`. `BIO ASSETS KIND=Emitter SEARCH=<words>` finds one; [Visual Effects](../03-Art-and-Audio/07-Visual-Effects.md) says which one fits
where.

```
BIO ASSETS KIND=Emitter PACKAGE=FXClass SEARCH=mist
ACTOR ADD CLASS=FXClass.MistLow X=1152 Y=0 Z=-58
```

- An effect shows in a shot only with `REALTIME=1` (section 14).
- The place is the middle of the effect. `MistLow` at floor height fills a room of 640 x 448
  to the ceiling; 32 below the floor it is a low layer; 58 to 66 below the floor it is a thin
  haze, right for a hall.
- `DrawScale` does not change the size of an effect. Choose another class: `Fire_LargeFlame`
  is about 600 wide, `Fire_Mid` fits a barrel. `DustHanging_400x400` reads as thick smoke in
  a hall; `Rec_DustMotes` is the fine dust.
- An effect that stands below the floor does not count as an actor outside the map.

**Falling water** is a water mesh, a splash and a volume that joins them. [Water and Fluids](../03-Art-and-Audio/05-Water-and-Fluids.md) has the
whole recipe, which also puts a puddle mesh at the foot (`Gen_Water.RoundPuddle`: 185 x 163,
pivot in the centre; keep it out of the wall). The three parts that must be right:

```
STATICMESH ADD NAME=Gen_Water.wallsheet_alt X=-512 Y=200 Z=112
BIO SET StaticMeshActor12 Rotation=(Yaw=49152)
ACTOR ADD CLASS=FXClass.WaterSplash_Small X=-498 Y=200 Z=2
BIO BRUSH Cube Height=384 Width=224 Breadth=48
BRUSH MOVETO X=-488 Y=200 Z=192
BRUSH ADDVOLUME CLASS=CascadingWaterVolume
BIO SET CascadingWaterVolume0 WaterMesh1=StaticMeshActor'myLevel.StaticMeshActor12' WaterSplashEffect=WaterSplash_Small'myLevel.WaterSplash_Small0'
```

- The block is for the wall at X=-512 of a room 384 high: the sheet lies on the wall, the
  splash is at its foot, the volume holds both. `wallsheet_alt` on a wall at low X has yaw
  49152: it does not follow the rule of the wall meshes (section 8).
- The reference to the splash has the splash's own class in front, not `Emitter`.
- The pivots of the water meshes: `WallSheet` bottom centre (256 wide, 512 high);
  `wallsheet_alt` and `Cascade_512` middle (from 241 below the pivot to 272 above it);
  `SmallStream` top (it hangs 527 down: Z = ceiling - 15); `Drips` and `DripsSparse` reach
  from 200 below the pivot to 315 above it. `FX_waterfall` is 2550 high: `DrawScale=0.25`
  makes a fall of 640.
- A water mesh behind another mesh is hidden. Water meshes are almost invisible in an unlit
  shot and in the dark: judge them with `MODE=lit REALTIME=1`, near a light.

**A pool** is a pit, a water surface and a volume. The surface is a sheet brush that faces up.
`BIO BRUSH Sheet` with `BRUSH ADD` makes a sheet that faces down, and no verb turns a brush
over: write the sheet as T3D text (section 13). This one is 256 x 256, in a pit 32 deep, 8
below the floor around it:

```
Begin Actor Class=Brush Name=PoolWater
    CsgOper=CSG_Add
    PolyFlags=8
    Location=(X=1344.000000,Y=192.000000,Z=-8.000000)
    Begin Brush Name=PoolWaterModel
       Begin PolyList
          Begin Polygon Texture=Gen_WaterSurface.CalmWater_LowRef Flags=8
             Vertex   -128,+128,0
             Vertex   -128,-128,0
             Vertex   +128,-128,0
             Vertex   +128,+128,0
          End Polygon
       End PolyList
    End Brush
    Brush=Model'myLevel.PoolWaterModel'
End Actor
```

The pit, the import of that text, and the volume:

```
BIO BRUSH Cube Height=32 Width=256 Breadth=256
BRUSH MOVETO X=1344 Y=192 Z=-16
BRUSH SUBTRACT
BIO IMPORT FILE="C:\work\pool_water.t3d"
BRUSH ADDVOLUME CLASS=FluidVolume
BIO BUILD GEOMETRY BSP
BIO SURFS BRUSH=PoolWater
```

- The order of the four vertices makes the sheet face up: the last command shows `normal`
  `0,0,1` and the flag `NotSolid`.
- The pit is a subtracted box below the floor. A depth of 32 is a step that AI can walk.
- The volume has the shape of the pit (the builder brush is still there). It needs no
  property.

**Rubbish and damage** make a room look used: `Gen_Crap` (`Trash_Pile`, `Trash_Pile_Barrier`,
`newspaper_old_06`, `crap_documents`), `Gen_BattleDebris` (`BrokenGlassA`, `GlassDust`,
`marble_ceiling_damage`: a bright hole in a ceiling, pivot 31 below the ceiling),
`Gen_Decor` (`Beer_Bottle`, `Cigarette_butt`, `suitcaseopen`, `Hanging_Wires`). A decal mesh
with a cut-out material (`Med_signs.Graffiti_AboveAll`) is a black rectangle in a lit shot
where no light reaches it: `bUnlit=True` with `ScaleGlow=0.8` draws it right. How the game
draws either form is not tested.

### Audio choices

A template adds matching sound responses to the level. It leaves
the gameplay label, actors and scripts alone. Inspect the current
map and make a checkpoint first. For a room you intend to bake as
`Pier.bsm`, check the donor categories and preview each addition.

~~~text
BIO AUDIO STATUS OUTPUT=Pier
BIO CHECKPOINT beforeaudio
BIO AUDIO TEMPLATES TEMPLATE=1-Medical
BIO AUDIO APPLY TEMPLATE=1-Medical CATEGORY=GathererSpeech PREVIEW
BIO AUDIO APPLY TEMPLATE=1-Medical CATEGORY=GathererSpeech
BIO AUDIO APPLY TEMPLATE=4-Recreation CATEGORY=Ambience PREVIEW
BIO AUDIO APPLY TEMPLATE=4-Recreation CATEGORY=Ambience
BIO AUDIO FIND NAME=*AwardMusic*
BIO AUDIO EXPLAIN RESPONSE=MarkerScriptTrigger_4_AwardMusic
BIO AUDIO ENABLE RESPONSE=MarkerScriptTrigger_4_AwardMusic PREVIEW
BIO AUDIO ENABLE RESPONSE=MarkerScriptTrigger_4_AwardMusic
BIO AUDIO VALIDATE OUTPUT=Pier
~~~

Check the `add` and `overlap` rows before each commit. A response
already available under the effective label stays inherited. If the
label follows the output name, pass the same `OUTPUT=` on a preview
to check a different destination. Resolve `valid=0` before baking.
The music still needs a script trigger with the right source and
effect tag. A gatherer must request speech in game.

After reopening the main BSM as a fresh working copy, inspect
`BIO AUDIO STATUS`. To remove just the individual cue, preview
`BIO AUDIO REMOVE RESPONSE=MarkerScriptTrigger_4_AwardMusic PREVIEW`,
then repeat without `PREVIEW`. Check that both templates remain.
Keep the working UNR. See the [audio commands](02-Automation-Verb-Reference.md#bio-audio)
for refresh, exclusions and recovery.

## 13. T3D text

T3D is the text form of actors. Use it to add many actors in one step (a room's props, a
row of lights, a whole script), and to read the map back as text.
Rules of the two verbs: [Automation Verb Reference](02-Automation-Verb-Reference.md).

```
BIO IMPORT FILE="C:\work\side_room.t3d"
BIO EXPORT FILE="C:\work\map.t3d"
BIO EXPORT FILE="C:\work\sel.t3d" SELECTED
```

**Bulk work goes through T3D.** A program of your own that writes the blocks of a stage
(the props of a floor, its lights, its PathNodes) and one `BIO IMPORT` places some hundred
actors in seconds. Three habits make it safe:

- Give every block a name with a prefix of your own and a number (`ds1m12`, `ds3l40`): the
  editor keeps a name that is free, and `BIO ACTORS NAME=ds3*` finds your actors later.
- Describe a wing of the map one time in its own coordinates (along the wing, across it,
  the front), and turn it by quarter turns for the other wings: each actor's yaw gets a
  multiple of 16384.
- Place meshes by their footprint (section 8), with the six numbers of each mesh in a table
  of your program.

**The file** is `Begin Map`, actor blocks, `End Map`. The blocks of this section are one
piece of work: a side room at Y 384 to 896 that opens into a room whose wall is at Y=384,
with its portal, ZoneInfo, light, bench, trigger and script. Four actor blocks:

```
Begin Actor Class=Light Name=SideLight
    LightBrightness=0.700000
    LightRadius=400.000000
    LightColor=(R=255,G=235,B=174)
    Location=(X=0.000000,Y=640.000000,Z=192.000000)
End Actor
Begin Actor Class=StaticMeshActor Name=SideBench
    StaticMesh=StaticMesh'Gen_Office.bench'
    Location=(X=128.000000,Y=800.000000,Z=0.000000)
    Rotation=(Yaw=16384)
End Actor
Begin Actor Class=ZoneInfo Name=SideZone
    NormalPressureAmbientColorHigh=(R=32,G=44,B=53)
    NormalPressureAmbientColorHighMultiplier=40.000000
    NormalPressureAmbientContrastPower=2.000000
    Location=(X=-128.000000,Y=704.000000,Z=200.000000)
End Actor
Begin Actor Class=TriggerRadius Name=SideTrigger
    Label="SideTrigger"
    Location=(X=0.000000,Y=640.000000,Z=96.000000)
    CollisionRadius=128.000000
    CollisionHeight=96.000000
End Actor
```

**Write only what you set.** One `Property=Value` a line, values as `BIO SET` takes them.
A property that you leave out has the class's value.

- **Leave out** what the editor makes: `Level`, `Region`, `PhysicsVolume`,
  `StaticMeshInstance`, `PathList(n)` (the importer does not read these five), and `Base`,
  `ColLocation`, `bLightChanged`, `bSelected`, a probe's `Cubemap`. Text that the editor
  exported has these lines; you write none of them. Exported text of selected actors ends
  with a `Begin Surface` block: the importer does not read it.
- **`Class=`** is the class name; the class must be loaded (`BIO OBJ Class'Package.Name'`
  loads one). A block whose class is not loaded fails the whole import, unless you add
  `PARTIAL`.
- **`Name=`** is the name you want. If the map has an actor of that name, the new actor
  gets another one, and references inside your text follow. The reply's table gives the name
  in the map for each block: use those names afterwards.
- **A reference to an asset** is the `ref` of `BIO ASSETS`. **A reference to another actor
  of your text or of the map** is `Class'myLevel.<Name>'`. A reference that is not found
  leaves the property `None`, counts in `errors=`, and shows as a `LOG Error:` line: with
  `errors=` above 0, `TRANSACTION UNDO` takes the whole import back.
- **A line is at most 4000 characters.**
- The map's LevelInfo, builder brush and default physics volume are not replaced: such
  blocks are reported as `ignored`.
- The new actors are the selection after the import.

**`Label` is in the text.** An actor with a Label has a `Label="..."` line, in your text and
in a text that the editor exported. An imported or duplicated actor has the Label of its
source, so two actors of the map can then share one Label. Give the copy its own Label with
`BIO SET` when an action must reach one actor only, and check the `label` column of
`BIO ACTORS`.

**A script** is an actor block with an object block for each action, before the line that
names it. A reference to an object of the same actor needs only its name:

```
Begin Actor Class=Script Name=SideScript
    Label="SideScript"
    scriptMessageClass=Class'Scripting.MessageTriggerEnter'
    TriggeredBy="SideTrigger"
    Begin Object Class=ActionPrintClientMessage Name=Say
        MessageText="In the side room"
        messagetype="Important"
    End Object
    Actions(0)=ActionPrintClientMessage'Say'
    Begin Object Class=ActionIf Name=IfVisits
        Begin Object Class=BooleanStatement Name=Test
            logicOp=LOGICOP_GREATER
            lhs="Global_Visits"
            rhs="2"
            resolveInfoList(0)=(Variable="Global_Visits",PropertyName="lhs")
        End Object
        testsOr(0)=BooleanStatement'Test'
        Begin Object Class=ActionWait Name=Pause
            Seconds=3.000000
        End Object
        trueActions(0)=ActionWait'Pause'
    End Object
    Actions(1)=ActionIf'IfVisits'
    Location=(X=64.000000,Y=640.000000,Z=96.000000)
End Actor
```

- An object inside an action is a block inside that action's block. Give each object of one
  actor its own name.
- A variable binding is the `resolveInfoList` line shown; a nested action is a block inside
  the action and `resolveInfoList(0)=(Action=<Class>'<name>',PropertyName="<field>")`.
- Do not write `parentScript`: the importer sets it.
- The same form holds for every object inside an actor: a container's loot slots, the
  spawning manager's zones (inside the LevelInfo's block, which an import into a map does
  not read: make those with `BIO NEW`).

**A brush** is an actor block with its polygons. Only the `Vertex` lines are needed: the
importer works out the plane and the material's axes. This is a room 512 x 512 x 256
(half sizes 256, 256, 128) with its centre at the brush's location:

```
Begin Actor Class=Brush Name=SideRoom
    CsgOper=CSG_Subtract
    Location=(X=0.000000,Y=640.000000,Z=128.000000)
    Begin Brush Name=SideRoomModel
       Begin PolyList
          Begin Polygon Texture=Hyd_FloorsWallsAndCeilings.Plaster_Panel
             Vertex   -256,-256,-128
             Vertex   -256,-256,+128
             Vertex   -256,+256,+128
             Vertex   -256,+256,-128
          End Polygon
          Begin Polygon Texture=Hyd_FloorsWallsAndCeilings.Plaster_Panel
             Vertex   -256,+256,-128
             Vertex   -256,+256,+128
             Vertex   +256,+256,+128
             Vertex   +256,+256,-128
          End Polygon
          Begin Polygon Texture=Hyd_FloorsWallsAndCeilings.Plaster_Panel
             Vertex   +256,+256,-128
             Vertex   +256,+256,+128
             Vertex   +256,-256,+128
             Vertex   +256,-256,-128
          End Polygon
          Begin Polygon Texture=Hyd_FloorsWallsAndCeilings.Plaster_Panel
             Vertex   +256,-256,-128
             Vertex   +256,-256,+128
             Vertex   -256,-256,+128
             Vertex   -256,-256,-128
          End Polygon
          Begin Polygon Texture=Gen_FloorsWallsAndCeilings.tinceiling01_diffuse_shader
             Vertex   -256,+256,+128
             Vertex   -256,-256,+128
             Vertex   +256,-256,+128
             Vertex   +256,+256,+128
          End Polygon
          Begin Polygon Texture=Gen_FloorsWallsAndCeilings.floor_walnut LightMapScale=16
             Vertex   -256,-256,-128
             Vertex   -256,+256,-128
             Vertex   +256,+256,-128
             Vertex   +256,-256,-128
          End Polygon
       End PolyList
    End Brush
    Brush=Model'myLevel.SideRoomModel'
End Actor
```

- The six polygons are in the order of the table in section 5 (0 to 3 the walls, 4 the
  ceiling, 5 the floor). Keep the order of the vertices: it says which side is the outside
  of the shape. For another size change the three half sizes; for an added block write
  `CsgOper=CSG_Add`.
- The model's name (`Begin Brush Name=`) is your own and is repeated in the `Brush=` line.
- For a shape that is not a box, make it once with `BIO BRUSH` and `BRUSH ADD`, export it
  with `SELECTED`, and use its polygons.
- A zone portal is a brush of one polygon with the flags of section 5, on the actor and on
  the polygon. This one closes the opening of the side room, 512 wide and 256 tall, in the
  plane Y=384:

```
Begin Actor Class=Brush Name=SidePortal
    CsgOper=CSG_Add
    PolyFlags=67108873
    Location=(X=0.000000,Y=384.000000,Z=128.000000)
    Begin Brush Name=SidePortalModel
       Begin PolyList
          Begin Polygon Texture=Hyd_FloorsWallsAndCeilings.Plaster_Panel Flags=67108873
             Vertex   -256,0,-128
             Vertex   -256,0,+128
             Vertex   +256,0,+128
             Vertex   +256,0,-128
          End Polygon
       End PolyList
    End Brush
    Brush=Model'myLevel.SidePortalModel'
End Actor
```

- A door that stands in a portal names it in its own block:
  `DoorPortal=Brush'myLevel.SidePortal'`.
- **An imported brush is not in the geometry yet:** `BIO BUILD GEOMETRY BSP`, then
  `POLY SELECT ALL` and `POLY TEXALIGN BOX` if the material's alignment matters.

**After every import:** read `actors=`, `skipped=`, `errors=` and the table; then build
(geometry when the text has brushes, lighting for lights, meshes and brushes, paths for
navigation points and doors).

**Compare two states:** export before and after a step and compare the two files. The text
of a whole map is the same as `MAP EXPORT` writes.

## 14. The verify loop

Author a stage, then run this loop until it is clean. Do not go to the next stage with open
errors: they are cheap to find now and hide behind each other later.

```
BIO CHECKPOINT <stage>
BIO BUILD                          (--timeout for a large map)
BIO MAPCHECK
BIO ZONES
edctl plan plan.png
edctl shot <view>.png ...
```

**1. `BIO BUILD`** builds geometry, BSP, lighting and paths, in that order. `OK` means "the
build ran". Read:

| Line | Good |
| --- | --- |
| `errors=`, `warnings=` and the table `step`, `type`, `actor`, `message` | 0, or only rows you can explain |
| `zones=` | your zones plus 1 |
| `outside=` | 0: no actor (but brushes, volumes, movers) is in zone 0 |
| `nopaths=` | 0 after a path build. A PlayerStart is a navigation point too: a map with a PlayerStart and no PathNode has 1 |
| `reachspecs=` | above 0 once the map has two nodes |
| `info` rows of the lighting step | `unsupported materials=0`; a `Cubemap bake:` row for each probe |

Build one step alone when only it changed: `BIO BUILD GEOMETRY BSP`, `BIO BUILD LIGHTING`,
`BIO BUILD PATHS`. Build all steps on a new map. For actor-only edits to
a converted map, keep the retail geometry and rebuild only affected steps.
See [Working with Retail Maps](../02-Level-Design/07-Working-with-Retail-Maps.md#rebuilds-on-a-retail-map).

**2. `BIO MAPCHECK`** lists what Tools > Check Map for Errors lists. Expected rows: the
`NULL static mesh reference` warning of each door. Explain or fix every other row.

**3. Text checks.** `BIO ZONES` (section 6). `BIO ACTORS ZONE=0` (who is outside).
`BIO LIGHTS` (the values you meant). The `label` column of `BIO ACTORS` against the Labels
your scripts name (`BIO ACTORS LABEL=<label>` finds the actors of one Label; a pattern with
`*` also fits the actors without one). `BIO LEVEL` for `lightchanged=0` and `pathschanged=0`
after the build.

**4. The plan** (`edctl plan`) is the best check of layout. Floors are coloured by zone,
walls are dark lines, a wall over an opening is a thin grey line, portals are magenta, paths
are lines between navigation points, each actor has a marker and a label. Look for:

- every room there, and joined where you meant (a doorway reads as open);
- a portal line in each doorway, and a different colour on its two sides;
- the PlayerStart on a floor, pointing the right way;
- a path line through every doorway, no node without a line;
- meshes inside rooms, not through walls.

`--zmin` / `--zmax` draw one storey, `--area` a part of the map larger, `--label` only the
actors you name, `--colour height` shows floor levels. `labelsleftout=` above 0: draw a
smaller area.

**5. Shots** (`edctl shot`) show what a viewport shows. `ACTOR=<name>` looks at an actor
from where the camera looks; `X= Y= Z=` with `TARGET=x,y,z` looks from a place at a place;
`MODE=lit` is the game's look, `MODE=lightingonly` shows the lights without materials,
`MODE=zone` the zones, `MODE=top` a flat view. Read the numbers before the picture:

- `zone=0` with a dark picture: the camera is in the solid. Move it.
- `dark=` near 100 in a lit room: no light reaches it, or no lighting build.
- `BIO DESELECT` first: selected actors are tinted green in the picture, selected surfaces
  blue.

- **`MODE=lit REALTIME=1 SHOW=Backdrop` is the shot that is nearest to the game.**
  Without `REALTIME=1` a pane of glass is drawn as a closed surface, and effects and moving
  water do not show. Without `SHOW=Backdrop` a Fake Backdrop surface shows nothing of the
  sky.
- `MODE=unlit` is the shot for places and fronts: every mesh shows, whatever the light.
  Water meshes are the exception: they need `MODE=lit` and a light.
- `ACTORS=hide` hides the meshes too, not only the icons.
- **Do not judge the ambient light of a zone from a shot.** With the retail values
  (section 6) the ambient adds almost nothing to the picture, and a multiplier above 3 adds
  no more than 3 does. A brighter ambient colour makes the shot brighter; what it does in
  the game is not tested. Light a room with lights.
- Two shots from one place, before and after a change, show what the change did. Keep the
  arguments of the view in a file.

Take one shot from the PlayerStart, one of each room from a corner at eye height (Z = floor
+ 120), and one of each thing you placed for a purpose. Open the PNG and look at it.
`ACTOR=PlayerStart0` is a shot **of** the PlayerStart, from behind it. The shot **from** it,
as the player sees the map at the start, is `X= Y= Z=` of its location with `PITCH=0` and
`YAW=` of its rotation. Without `FOV=` a shot has the field of view of the viewport (75 in a
new session).

**6. Fix and repeat.** `TRANSACTION UNDO` for the last step, `BIO RESTORE` for more.

| Symptom | Usual cause |
| --- | --- |
| `zones=` too low, two rooms one colour | a portal does not fill its opening |
| `outside=` above 0 | an actor in a wall or below the floor; a room without a ZoneInfo is not this (that is a `-` in `BIO ZONES`) |
| `Navigation point imbedded in level geometry` | a node in the solid |
| `May be too close to other navigation points` | two nodes at one place |
| `nopaths=` above 0 | a node that no walk reaches: a step above 32, a gap, a door without nodes |
| A mesh is black in a shot | no lighting build since it was placed; `MaxLightsStatic=0`; no light in reach |
| A room is black | no light reaches it (the ambient alone does not light a room in a shot) |
| A window is a closed grey surface | the shot has no `REALTIME=1` |
| A window shows black where the sky must be | the shot has no `SHOW=Backdrop`; no Fake Backdrop flag behind the window; no sky box |
| An effect or falling water is not in the shot | no `REALTIME=1`; water also needs `MODE=lit` and a light near it |
| A sign or decal is a black rectangle | no light reaches it: `bUnlit=True` |
| A PathNode is higher than 101 above the floor | it stands on a prop (section 10) |
| `PlayerStart is not useable` | a prop stands on the PlayerStart |
| `Node side limit reached` | a very large floor or ceiling polygon (section 5) |
| `Failed to load` / `Missing Class` after `MAP LOAD` | the map needs a package that the editor does not have (section 2) |
| A brush you made is not in the plan | not in the geometry: `BIO BUILD GEOMETRY BSP` (or `--brushes`) |
| `ERR ... has no surface` | the polygon is covered or cut away; list the brush with `POLY SELECT BRUSH=` |
| The bake's log has `LevelInfo.Label '<name>' is set in the map`, and the name is not the one you want | the map holds a level `Label`: `BIO SET <LevelInfo> Label=None`, then the file name of each bake is the name (section 15) |
| The bake reports `has no spawn zone` | Check the actor and its region's ZoneInfo. Set the required `SpawnZones` and bake again. |

## 15. Save and bake

See [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md). The saved map (`.unr`) is the master copy. The baked map (`.bsm`) is what the
game runs. Keep the generated voice companions and texture files with it in staging.

```
BIO BUILD
BIO MAPCHECK
MAP SAVE FILE="C:\work\MyMap.unr"
MAP SAVE FILE="C:\staging\MyMap.bsm" BAKE=1
BIO LOG 2000 FIND="Bake:"
```

- **Build the required steps, then save, then bake.** A bake runs no build step, and the game skips
  lights and paths that were changed after their build.
- Save changes to the packages the map uses. A working save warns if a referenced package
  has unsaved changes. To prepare a temporary copy for a separate bake process, use
  `MAP SAVE FILE="C:\staging\Preview.unr" AUTOSAVE=1 BAKEINPUT=1`. The copy includes your
  current map edits and leaves the open map's name, undo history and unsaved state alone.
  If the editor names an unsaved package and returns `ERR`, save that package and retry.
  The previous copy is still on disk. Use the copy only after a successful save.
- Bake to a staging folder, never into the game. The level name is the file name: bake to
  the name the map will have in the game. A bake with AI is hundreds of megabytes and takes
  minutes: `--timeout 1800`.
- Read the log lines of the bake: `BIO LOG 2000 FIND="Bake: WARNING"` must find nothing.
  The lines `Bake: registered ...` name each spawner, vent and corpse that the bake put into
  the spawning manager.
- **The log is the log of the whole session,** and `FIND="Bake:"` also finds the
  `Cubemap bake:` lines of every lighting build. Read `lines=` of `BIO LOG 1` before the
  bake. After the bake, use only the rows with a larger `line`.
- **A bake leaves the open map as it was.** A separate UCC process reads a temporary
  working copy. Save any packages it uses first. Only the baked file receives the
  new spawning registrations and any default level label. The same filename, undo
  history and `changed=` value are available after either success or failure.
- The worker uses the existing `LevelInfo.Label`. If it is empty, the worker sets it
  to the lower-case deployment name on the bake copy. For
  [persistent travel](../07-Mod-Development/03-Maps-and-Campaigns.md#persistent-travel-and-level-labels),
  use `BIO SET <LevelInfo> Label=None` or match the filename without `.bsm`,
  including hyphens and underscores. A different label can reset the room on
  return. For a standalone test, `BIO SET <LevelInfo> Label=MyMap` keeps
  the same gameplay label across different deployment names.
- Specify `LANGUAGES=int,fra` to include installed French and English voices on Legacy.
  Use `BLK=1` for streamed textures and a clean catalog. Give each streamed level
  a separate staging directory. See [the bake options](../06-UnrealScript-and-UCC/03-UCC-Commandlet-Reference.md#editorbiocontentbake).
- Check this run for `Content bake: wrote`. Earlier outputs can survive a failed bake.
- Have the operator [deploy the baked map](../02-Level-Design/06-Build-Save-Bake-and-Play.md#deploy-a-baked-map)
  and check the PlayerStart, each script's trigger and each door in game.

## 16. Known faults that touch your work

| Fault | What you do |
| --- | --- |
| a map or package changed on disk while the editor was open | Avoid saving over it. Close the editor and reopen the project and choose the working map to pick up rebuilt packages. |
| with `--json`, the `selected=` line of `POLY SELECT BRUSH=` is the last row of `rows` | skip a row that has no `normal` |
| after a full build, `lightchanged=` of `BIO LEVEL` counts the map's CubemapProbes | a count equal to the number of probes is a clean build |
| no verb for the Group browser's check marks | `Group=` with `BIO SET`; a new group is shown |
| no playtest verb | end with a bake |

When you meet a fault that is not in this table: say what you sent, what came back and what
you expected, with the `LOG` lines. Do not work around it without a word.

## 17. Verb sheet

[Automation Verb Reference](02-Automation-Verb-Reference.md) has the full rules of each verb.

| Work | Verbs |
| --- | --- |
| Session | `BIO PING`, `BIO LEVEL`, `BIO LOG [<lines>] [FIND=]`, `BIO ANSWER YES\|NO\|CANCEL` |
| Map | `MAP NEW`, `MAP LOAD FILE= [WORKING=]`, `MAP SAVE FILE= [BAKE=1]`, `BIO CHECKPOINT`, `BIO RESTORE`, `BIO CHECKPOINTS`, `TRANSACTION UNDO` / `REDO` |
| Brushes | `BIO BRUSH [<builder> <param>=...]`, `BRUSH MOVETO X= Y= Z=`, `BRUSH ADD [FLAGS=]`, `BRUSH SUBTRACT`, `BRUSH ADDVOLUME CLASS=`, `BRUSH ADDMOVER CLASS= STATICMESH=`, `BRUSH ADDANTIPORTAL`, `BRUSH FROM INTERSECTION` / `DEINTERSECTION` |
| Surfaces | `POLY SELECT [ADD\|REMOVE] BRUSH= [POLY=]`, `POLY SELECT ALL` / `NONE`, `POLY DEFAULT TEXTURE=`, `POLY SET TEXTURE= [LIGHTMAPSCALE=] [SETFLAGS=] [CLEARFLAGS=]`, `POLY TEXALIGN DEFAULT\|PLANAR\|BOX\|FACE`, `POLY TEXPAN U= V=`, `POLY TEXSCALE UU= VV=` |
| Actors | `ACTOR ADD CLASS= X= Y= Z=`, `STATICMESH ADD NAME= X= Y= Z=`, `BIO SET <object> <prop>=<value> ...`, `BIO SELECT`, `BIO DESELECT`, `ACTOR RESET SCALE`, `ACTOR DUPLICATE`, `ACTOR DELETE` |
| Objects inside actors | `BIO NEW <object> <slot> [CLASS=]`, `BIO BIND <action> <field> [VARIABLE=\|ACTION=\|NONE]` |
| Text | `BIO IMPORT FILE= [PARTIAL]`, `BIO EXPORT FILE= [SELECTED]` |
| Level audio | `BIO AUDIO STATUS`, `TEMPLATES`, `LIST`, `FIND`, `EXPLAIN`, `APPLY`, `REMOVE`, `ENABLE`, `EXCLUDE`, `RESET`, `VALIDATE`, `DISCARD` |
| Reports | `BIO ACTORS`, `BIO SURFS`, `BIO ZONES`, `BIO LIGHTS`, `BIO GEOM`, `BIO OBJ`, `BIO PKG`, `BIO CLASSES`, `BIO ASSETS` |
| Views | `BIO CAMERA`, `BIO LOOKAT`, `BIO SHOT` (`edctl shot`), `edctl plan` |
| Build | `BIO BUILD [GEOMETRY] [BSP] [LIGHTING] [PATHS]`, `BIO BUILD VOLUMES`, `BIO MAPCHECK` |

---

[Previous · Gameplay Hooks](../08-BSSE/10-Gameplay-Hooks.md) | [Automation](README.md) | [SDK Guide](../README.md) | [Next · Automation Verb Reference](02-Automation-Verb-Reference.md)
