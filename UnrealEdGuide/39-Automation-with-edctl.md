# Automation with edctl: the agent playbook

Read this before you build or change a BioShock map through `edctl`. It holds what you cannot
guess: how to talk to the editor, the numbers of this game's maps, the commands for each kind
of work, the rules of T3D text, and the loop that tells you whether the map is right.

`edctl` is the command-line client of the editor's command server. With it a program sends
the commands of the editor's command box to a running editor, and reads the results as text
and pictures. This document is written for an AI agent that builds a map this way: "you" is
the agent. Give it to your agent as its first reading. Automation is a new part of the SDK:
section 16 lists the faults that are known.

It is a digest. `edctl --help` has the full reference of the client. The subject matter is in
the other documents of this guide ("Guide: 07" is document 07). Read the document before you
do a kind of work for the first time.

Every command block and every T3D block in this document was run against the editor: rooms,
portals, lights, a door, paths, a script, a spawner, a build, a bake.

Scope: level authoring. Brushes, surfaces, actors, properties, lights, paths, scripts, build,
map check, bake. Not the material, particle and animation editors. No playtest verb exists yet: your work ends with a bake, and a person plays the map.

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

- **A command is the text of the editor's command box.** The stock verbs (`MAP`, `BRUSH`,
  `POLY`, `ACTOR`, `TRANSACTION`, ...) and the `BIO` verbs made for a client.
- **Reply:** first line `OK` or `ERR <reason>`, then `key=value` lines and tables (a header
  line that starts with `#`, then tab-separated rows), then `LOG <event>: <text>` lines (what
  the command wrote to the editor log). `--json` gives one object:
  `{"ok","status","error","prompts","values","rows","text","log"}`. Every value is a string.
- **Exit codes:** 0 `OK`; 1 `ERR`; 2 no editor is listening; 3 no reply in time (the command
  can still be running); 4 the pipe closed (the editor went down); 5 `OK`, but a question got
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
`BIO IMPORT`), `LIGHT APPLY` (it crashes the editor on some maps; the lighting
step is `BIO BUILD LIGHTING`), `PREFAB ADD` (not in the build), stock `SET` (it writes class
defaults and every instance; use `BIO SET`).

## 2. Keep the work safe

| Need | Command |
| --- | --- |
| Start a map | `MAP NEW`, or `MAP LOAD FILE="<path>.unr"` |
| Save | `MAP SAVE FILE="<path>.unr"` (once with a name; `BIO PING` shows it as `map=`) |
| A restore point | `BIO CHECKPOINT <name>` (1 to 40 letters, digits, `_`, `-`) |
| Go back to it | `BIO RESTORE <name>`; list them with `BIO CHECKPOINTS` |
| One step back | `TRANSACTION UNDO` (`TRANSACTION REDO`) |
| The state in numbers | `BIO LEVEL` (`changed=1`: unsaved changes) |

- **Checkpoint before each stage** (geometry, zones, lights, paths, scripts) and before any
  import. A checkpoint is a copy of the map in `Maps\_agent\`; it does not change the map's
  file name, its undo history or its unsaved state. Checkpoints belong to the map's file
  name: save the map under its name first, then make checkpoints.
- **Undo is not complete.** A reply's `undo=0` says that the change is not in the undo
  history (a field of a script action, an object inside another object). A build empties the
  undo history. Use checkpoints for anything larger than one step.
- **Save the working map as `.unr`, outside the game's folders.** Never save into the game's
  `Content\Maps`. Never save over a content library package.
- **`MAP NEW` and `MAP LOAD` drop unsaved changes without a question.** Look at `changed=`
  of `BIO LEVEL` and save first.
- **If the editor goes down** the command answers `ERR critical error: ...` and the next
  calls end with exit code 2. The process ends by itself. Start the editor again,
  `MAP LOAD` the map's file, `BIO RESTORE` the last checkpoint. The reason is in
  `System\Editor.log` as `Critical:` lines.

## 3. The world in numbers

Guide: 05 (concepts), 06 (mapping guidelines), 07 (BSP).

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

Guide: 07.

**A brush is made in three commands:** shape the builder brush, place it, apply it.

```
BIO BRUSH Cube Height=384 Width=768 Breadth=1024
BRUSH MOVETO X=0 Y=0 Z=192
BRUSH SUBTRACT
```

- `BIO BRUSH` alone lists the builders and their parameters. For `Cube`: `Breadth` is the
  size along X, `Width` along Y, `Height` along Z. The reply gives `min=`, `max=`, `size=`
  in world units: check them.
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
POLY DEFAULT TEXTURE=Gen_FloorsWallsAndCeilings.Cream_Plaster
# ... every brush added or subtracted from here on gets that material ...
POLY SELECT BRUSH=Brush6 POLY=5
POLY SELECT ADD BRUSH=Brush7 POLY=5
POLY SET TEXTURE=Gen_FloorsWallsAndCeilings.floor_walnut
POLY SELECT ALL
POLY TEXALIGN BOX
BIO DESELECT
```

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

Guide: 08. A zone is a part of the map that portals close off. The game draws, lights and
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
- **One ZoneInfo in each zone,** in open space, away from walls. `BIO ZONES` after a build:
  `zones=` (one more than your rooms: zone 0 is "no zone"), `zoneinfosoutside=0` and
  `zoneinfosduplicate=0`, a ZoneInfo name in every row but zone 0, and `connected` naming
  the neighbours. Fewer zones than rooms: a portal has a gap.
- Ambient light of a zone, the retail values:

```
BIO SET ZoneInfo0 NormalPressureAmbientColorHigh=(R=32,G=44,B=53) NormalPressureAmbientColorHighMultiplier=40 NormalPressureAmbientContrastPower=2
```

- Sky: a subtracted cube that touches no playable room, a `SkyZoneInfo` in it, and the Fake
  Backdrop flag on the window surfaces that show it. One for a map. Never put the
  SkyZoneInfo into a playable zone.

## 7. Actors and properties

Guide: 09, 10.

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
  `BIO OBJ <class>` shows the class's defaults.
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
  shapes of the game's own maps.

Read the `category` column of `BIO OBJ` with care: a property with a category name is
editable; `-` is "not editable" **or** "editable, without a category". The fields
of script actions, triggers, spawners and the spawning manager are of the second kind:
`BIO SET` writes them. The fields of an action are its first rows, before `actionDisplayName`.

## 8. Find assets

`BIO ASSETS` lists the content library without loading anything. The `ref`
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
(`Gen_Decor.bench`); `BIO SET` takes the whole ref. Both load the asset. Judge a mesh you do
not know with a shot after you place it; its size is the `box` column of `BIO GEOM`.

## 9. Lighting

Guide: 14, 06. The bake stores how much of each light reaches each point; it has **no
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

## 10. AI paths

Guide: 26. AI walks only along the path network. Every node is placed by hand.

- `ACTOR ADD CLASS=PathNode X= Y= Z=` anywhere above the floor; the path build puts each
  node on the floor below it (its place is then 101 above the floor).
- A node in each room, **one on each side of every doorway**, at most 1200 units between
  neighbours, with a clear walk between them: steps up to 32, no jumps, no drops, nothing
  across furniture.
- **Keep every navigation point 128 units or more away from X=0, Y=0.** The path build
  carries a node that stands over the world origin to another place. A path row
  `This type of NavigationPoint cannot be based on Scout<n>` is that fault: move the node
  back and off the origin.
- Size classes: a corridor under 140 wide or an opening under 172 high has no path for a
  Big Daddy.
- `BIO BUILD PATHS` after the geometry is final and after every change of a node, a door or
  a GathererVent. Read `nopaths=` (nodes that no path leaves: must be 0), `reachspecs=`, and
  the rows. The plan picture draws the paths; `BIO GEOM` has them as the `paths` column.
- `FlyingPathNode`s (security bots only): 200 to 250 above a ground node, 150 or less apart.

## 11. Scripts

Guide: 20 (model, triggers, messages), 21 (flow, variables), 22 (every action), 23
(examples). Scripts run only in the game: the editor checks no Label, no message class, no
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
| The level starting | `MessageLevelStarted` | `all` (the level's Label is the map's file name, which differs under a test name) |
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

**The actions you need most** (fields in brackets; chapter 22 has all 250):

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
| Door | `Doors.<class>`: `MedicalDoor`, `BulkheadDoors`, `HighRentDoor`, ... (26) | nothing: it opens when a pawn comes near. A `Label` if anything refers to it. A PathNode on each side | guide 12 |
| Pickup | `ShockDesignerClasses.WrenchPickup`, `PistolPickup`, ... | `ItemClass` of its loot specification (below) | guide 24 |
| Machine | `PlaceableVendingStation`, `PlaceableHealthStation`, `PlaceableGrowthStation`, `ResurrectionStation`, ... | names of ini sections: `VendingTableName=DeckOneVendingTable1`, `HackInfoName=VendingStationDeck1` | guide 25, 32 |
| AI | `AggressorSpawner`, `ProtectorSpawner`, and a SpawningManager in the LevelInfo | below | guide 27 |
| Patrol | `PatrolPoint`, the manager's `Patrols` | the spawner's `InitialPatrol` | guide 28 |
| Little Sisters | `PlacedGathererVent`, a ProtectorSpawner in the same spawn zone | `SpawnZones`; a path build with the vent in its final place | guide 29 |
| Corpse | `AggToastyBooty`, `CorpseMaleBooty`, ... | centre 20 above the floor; the ZoneInfo of its zone lists the spawn zone in `SpawnZones` | guide 30 |
| Security | `SecurityCameraSpawner`, `TurretSpawner`, `SecurityBotSpawner`, `PlaceableSecurityStation` | the type class, `SpawnZones`, `HackInfoName` | guide 31 |

- **A door** stands in its opening, turned to it, with a frame mesh from `Gen_Doors` around
  it. The path build puts it on the floor; do not set its height by hand. Map check has a
  warning `NULL static mesh reference (DT_StaticMesh)` for each door: expected, a door gets
  its model in the game (a viewport and a shot draw it).
- **A pickup** comes with a loot slot and an empty loot specification. `BIO OBJ <pickup>`
  shows the slot's name, `BIO OBJ <pickup>.<slot>` the specification's name; then
  `BIO SET <pickup>.<slot>.<specification> ItemClass=Class'ShockDesignerClasses.WrenchPickupItem'`
  (`PistolPickup` takes `PistolPickupItem`; guide 24 has the others). Without an
  `ItemClass` the player gets nothing.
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

  The LevelInfo's name differs from map to map: take it from the first command. A spawn zone
  is a name, not a BSP zone. `AIArchetypeNames` are sections of `System\Spawning.ini`. Use
  the `ShockAIClasses.Spawned*` classes, never the base classes of `ShockAI`. The bake's log
  then has `Bake: registered AggressorSpawner0 in spawn zone 'MainZone' ...`.
- **Ini names are typed, and a wrong one fails without a word** in the game
  (`VendingTableName`, `HackInfoName`, `AIArchetypeNames`, loot table names). Copy them from
  the object's guide document or from `System\LootTables.ini`, `Hacking.ini`, `Spawning.ini`.

## 13. T3D text

T3D is the text form of actors. Use it to add many actors in one step (a room's props, a
row of lights, a whole script), and to read the map back as text.

```
BIO IMPORT FILE="C:\work\side_room.t3d"
BIO EXPORT FILE="C:\work\map.t3d"
BIO EXPORT FILE="C:\work\sel.t3d" SELECTED
```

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
  exported has these lines; you write none of them.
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

**`Label` is not in exported text.** The importer reads a `Label="..."` line, and you write
one for every actor that needs a Label. The exporter does not write the line: a
text that the editor exported has no Labels, and neither has a duplicated actor. After you
import exported text, or duplicate an actor, set the Labels again with `BIO SET`, and check
the `label` column of `BIO ACTORS`.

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
          Begin Polygon Texture=Gen_FloorsWallsAndCeilings.Cream_Plaster
             Vertex   -256,-256,-128
             Vertex   -256,-256,+128
             Vertex   -256,+256,+128
             Vertex   -256,+256,-128
          End Polygon
          Begin Polygon Texture=Gen_FloorsWallsAndCeilings.Cream_Plaster
             Vertex   -256,+256,-128
             Vertex   -256,+256,+128
             Vertex   +256,+256,+128
             Vertex   +256,+256,-128
          End Polygon
          Begin Polygon Texture=Gen_FloorsWallsAndCeilings.Cream_Plaster
             Vertex   +256,+256,-128
             Vertex   +256,+256,+128
             Vertex   +256,-256,+128
             Vertex   +256,-256,-128
          End Polygon
          Begin Polygon Texture=Gen_FloorsWallsAndCeilings.Cream_Plaster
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
          Begin Polygon Texture=Gen_FloorsWallsAndCeilings.Cream_Plaster Flags=67108873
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
| `nopaths=` | 0 |
| `reachspecs=` | above 0 once the map has two nodes |
| `info` rows of the lighting step | `unsupported materials=0`; a `Cubemap bake:` row for each probe |

Build one step alone when only it changed: `BIO BUILD GEOMETRY BSP`, `BIO BUILD LIGHTING`,
`BIO BUILD PATHS`. Before a bake, build everything once more.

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
- `dark=` near 100 in a lit room: no light reaches it, no ambient, or no lighting build.
- `BIO DESELECT` first: selected actors are tinted green in the picture.

Take one shot from the PlayerStart, one of each room from a corner at eye height (Z = floor
+ 120), and one of each thing you placed for a purpose. Open the PNG and look at it.

**6. Fix and repeat.** `TRANSACTION UNDO` for the last step, `BIO RESTORE` for more.

| Symptom | Usual cause |
| --- | --- |
| `zones=` too low, two rooms one colour | a portal does not fill its opening |
| `outside=` above 0 | an actor in a wall or below the floor; a room without a ZoneInfo is not this (that is a `-` in `BIO ZONES`) |
| `Navigation point imbedded in level geometry` | a node in the solid |
| `... cannot be based on Scout<n>` | a node over the world origin (section 10) |
| `May be too close to other navigation points` | two nodes at one place |
| `nopaths=` above 0 | a node that no walk reaches: a step above 32, a gap, a door without nodes |
| A mesh is black in a shot | no lighting build since it was placed; `MaxLightsStatic=0`; no light in reach |
| A room is black | no ZoneInfo in its zone, or no ambient colour |
| A brush you made is not in the plan | not in the geometry: `BIO BUILD GEOMETRY BSP` (or `--brushes`) |
| `ERR ... has no surface` | the polygon is covered or cut away; list the brush with `POLY SELECT BRUSH=` |

## 15. Save and bake

Guide: 18. The saved map (`.unr`) is the master copy. The baked map (`.bsm`) is what the
game runs; it holds everything the map uses.

```
BIO BUILD
BIO MAPCHECK
MAP SAVE FILE="C:\work\MyMap.unr"
MAP SAVE FILE="C:\staging\MyMap.bsm" BAKE=1
BIO LOG 2000 FIND="Bake:"
```

- **Build everything, then save, then bake.** A bake runs no build step, and the game skips
  lights and paths that were changed after their build.
- Bake to a staging folder, never into the game. The level name is the file name: bake to
  the name the map will have in the game. A bake with AI is hundreds of megabytes and takes
  minutes: `--timeout 1800`.
- Read the log lines of the bake: `BIO LOG 2000 FIND="Bake: WARNING"` must find nothing.
  The lines `Bake: registered ...` name each spawner, vent and corpse that the bake put into
  the spawning manager.
- Putting the map into the game and playing it is a person's step (guide 18, "Deploy a
  baked map"). Say what to look at: the PlayerStart, each script's trigger, each door.

## 16. Known faults that touch your work

| Fault | What you do |
| --- | --- |
| the path build carries away a navigation point over the world origin | keep nodes 128 units from X=0, Y=0 |
| exported T3D text and duplicated actors have no `Label` | write Labels in your own text; set them again after an export + import or a duplicate |
| `BIO CHECKPOINT` with the name of the checkpoint that you restored last: every later save and checkpoint fails | give each checkpoint a new name. After the fault: `BIO BUILD LIGHTING`, then save or checkpoint under another name |
| `BIO OBJ` shows `-` as the category of some editable properties | `BIO SET` is the test; the fields of an action are its first rows |
| `BIO OBJ` and `BIO SET` have a property whose name ends in `_<number>` without the `_` (`WaterMesh_1` is `WaterMesh1`) | use the name that `BIO OBJ` shows |
| `BIO OBJ` of a static mesh does not give its size | add the mesh, read its box with `BIO GEOM`, then move it |
| with `--json`, the `selected=` line of `POLY SELECT BRUSH=` is the last row of `rows` | skip a row that has no `normal` |
| after a full build, `lightchanged=` of `BIO LEVEL` counts the map's CubemapProbes | a count equal to the number of probes is a clean build |
| `LIGHT APPLY` can crash the editor | `BIO BUILD LIGHTING` |
| no verb for the Group browser's check marks | `Group=` with `BIO SET`; a new group is shown |
| no playtest verb | end with a bake |

When you meet a fault that is not in this table: say what you sent, what came back and what
you expected, with the `LOG` lines. Do not work around it without a word.

## 17. Verb sheet

| Work | Verbs |
| --- | --- |
| Session | `BIO PING`, `BIO LEVEL`, `BIO LOG [<lines>] [FIND=]`, `BIO ANSWER YES\|NO\|CANCEL` |
| Map | `MAP NEW`, `MAP LOAD FILE=`, `MAP SAVE FILE= [BAKE=1]`, `BIO CHECKPOINT`, `BIO RESTORE`, `BIO CHECKPOINTS`, `TRANSACTION UNDO` / `REDO` |
| Brushes | `BIO BRUSH [<builder> <param>=...]`, `BRUSH MOVETO X= Y= Z=`, `BRUSH ADD [FLAGS=]`, `BRUSH SUBTRACT`, `BRUSH ADDVOLUME CLASS=`, `BRUSH ADDMOVER CLASS= STATICMESH=`, `BRUSH ADDANTIPORTAL`, `BRUSH FROM INTERSECTION` / `DEINTERSECTION` |
| Surfaces | `POLY SELECT [ADD\|REMOVE] BRUSH= [POLY=]`, `POLY SELECT ALL` / `NONE`, `POLY DEFAULT TEXTURE=`, `POLY SET TEXTURE= [LIGHTMAPSCALE=] [SETFLAGS=] [CLEARFLAGS=]`, `POLY TEXALIGN DEFAULT\|PLANAR\|BOX\|FACE`, `POLY TEXPAN U= V=`, `POLY TEXSCALE UU= VV=` |
| Actors | `ACTOR ADD CLASS= X= Y= Z=`, `STATICMESH ADD NAME= X= Y= Z=`, `BIO SET <object> <prop>=<value> ...`, `BIO SELECT`, `BIO DESELECT`, `ACTOR DUPLICATE`, `ACTOR DELETE` |
| Objects inside actors | `BIO NEW <object> <slot> [CLASS=]`, `BIO BIND <action> <field> [VARIABLE=\|ACTION=\|NONE]` |
| Text | `BIO IMPORT FILE= [PARTIAL]`, `BIO EXPORT FILE= [SELECTED]` |
| Reports | `BIO ACTORS`, `BIO SURFS`, `BIO ZONES`, `BIO LIGHTS`, `BIO GEOM`, `BIO OBJ`, `BIO PKG`, `BIO CLASSES`, `BIO ASSETS` |
| Views | `BIO CAMERA`, `BIO LOOKAT`, `BIO SHOT` (`edctl shot`), `edctl plan` |
| Build | `BIO BUILD [GEOMETRY] [BSP] [LIGHTING] [PATHS]`, `BIO MAPCHECK` |
