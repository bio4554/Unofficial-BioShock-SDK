# Automation: the verb reference

[SDK Guide](../README.md) / [Automation](README.md)

This document is the reference for the commands that a client sends to the editor with
`System\edctl.exe`: the arguments of each verb, its reply and its errors. Read the
[agent playbook](01-Automation-with-edctl.md) first to learn which commands to use and in what order.
Both chapters address the agent directly.

The verbs with `BIO` in front were made for a client. The other verbs (`MAP`, `BRUSH`,
`POLY`, `ACTOR`, `STATICMESH`, `TRANSACTION`) are the verbs that the editor's menus and
tools send. This document has only the forms of them that a client needs.

In a syntax line, `<text>` is a value that you give, `[text]` is optional, and `a|b` is one
of the two.

## 1. Rules for every verb

**The reply.** The first line is `OK` or `ERR <reason>`. Then come the `PROMPT` lines
(questions, see `BIO ANSWER`), the output of the verb, and the `LOG <event>: <text>` lines:
what the command wrote to the editor log. The output is `key=value` lines and tables. A
table is a header line that starts with `#` and has the column names with tabs between
them, then one row a line with tabs between the cells, up to the next empty line. A cell is
never empty: `-` is "none". `edctl --json` gives the reply as one object: the command in
`command`, the keys in `values`, the table rows in `rows`, the `LOG` lines in `log`. Every
value is a string.

**`ERR`.** A command that the editor does not know, a verb that cannot do what you asked, a
critical error, and an empty line are `ERR`. A verb that is `ERR` changed nothing, unless
its section says otherwise. A command without `BIO` in front must be shorter than 512
characters. An unknown `BIO` command names the unrecognized verb in the
error. To undo the last change, use `TRANSACTION UNDO`. Sending `BIO UNDO`
returns `ERR` and leaves the undo history intact.

**`LOG` lines.** A reply has the first 100 and the last 100 log lines of its command. A
line between them names the log file, which has all of them. `BIO PING` gives the file as
`log=`.

**Arguments** are `KEY=<value>` pairs and words, in any order. A value with a blank is in
double quotes. No blank on either side of `=`. A key or a word that the verb does not know
is `ERR`, and so is a class that is not loaded, or a name that fits nothing where a name is
needed. A typing mistake never works as "no filter".

**Numbers.** In the tables of the report verbs a place is `X,Y,Z` in world units, and a
rotation is `pitch,yaw,roll` with 65536 for a full turn. The verbs that make or change
something give `location=`, `rotation=`, `min=`, `max=` and `size=` as T3D text:
`(X=1024.000000,Y=896.000000,Z=192.000000)`. The `normal` column of `POLY SELECT` is T3D text
too; `BIO SURFS` and `BIO GEOM` give a normal as `0,-1,0`.

**Patterns.** `NAME=`, `TAG=`, `LABEL=` and the names of `BIO SELECT` take `*` (any text)
and `?` (one character). The case of letters does not count.

**Objects.** `<object>` is an object of the open map: an actor (`Light0`), or an object
inside an actor (`Script0.ActionWait0`). `myLevel.` in front is allowed (`myLevel.Light0`).

**Values** are written as T3D text has them: `Location=(X=16,Z=-32)`,
`Skins(0)=Shader'Package.Name'`, `bHidden=True`, `LightEffect=LE_Spotlight`, `Tag=Lift1`.
The verbs that write values check them: a number that is not a number, an object that is
not found, an object of the wrong class and a struct member that does not exist are `ERR`.

**Undo.** A verb that changes the map makes one step of the undo history. A reply with
`undo=0` says that this change is not in the history. A build, a map load and a save empty
the history.

**Reports change nothing.** No report verb marks the map as changed.

## 2. Session

### BIO PING

A connection failure has no verb reply. If no editor is listening,
check startup with `-edserver` and the selected instance. For access
denied, run both tools normally under the same account and check
UnrealEd's administrator compatibility setting. A timeout after a bake
can mean the editor is still busy. Check the log and dialogs before
retrying. See [Automation with edctl](01-Automation-with-edctl.md).

`BIO PING`

Reply: `pong`, `version=`, `pid=` (the editor's process), `edserver=` (the name of its
pipe), `map=` (the file of the open map, empty for an untitled map),
`project=` (the active `.bsproject`, empty for standalone),
`projectBuild=` (the prepared build folder, empty when unused), `log=` (the
editor's log file), `agentmode=` (1 for a command of a client).

### BIO LEVEL

`BIO LEVEL`

The open map in numbers. Reply: `map=`, `package=`, `title=`, `changed=` (1: the map has
changes that no save has written), `actors=`, `selected=`, `selectedsurfaces=`, `brushes=`
(without the builder brush and the volumes), `volumes=`, `lights=`, `staticmeshes=`,
`navigationpoints=`, `builderbrush=`, `builderlocation=`, the geometry of the last build
(`nodes=`, `surfs=`, `verts=`, `points=`, `zones=`), what a build must do again
(`pathsbuilt=`, `pathschanged=`, `lightchanged=`: the number of actors with that mark),
`packages=`, then the table `class`, `actors`. The cameras of the viewports are not counted
as actors by any verb.

### BIO LOG

`BIO LOG [<lines>] [FIND=<text>]`

The last lines of the editor log, or the last lines that hold a text. 40 lines without a
number, 2000 at most. `FIND=` does not look at the case of letters (`FIND=Warning`,
`FIND="could not"`). Reply: `file=`, `lines=` (of the file), `found=` (with `FIND=`),
`shown=`, then the table `line`, `text`.

### BIO ANSWER

`BIO ANSWER YES|NO|CANCEL|DEFAULT`

The editor shows no message box while a command from a client runs. It gives the box the
answer that changes nothing (No for a Yes/No question, Cancel for OK/Cancel and
Yes/No/Cancel, OK for a box with one button), and the reply has a line for each box, before
the output:

`PROMPT <type> "<text>" -> <answer> (default)`

`<type>` is `OK`, `OKCANCEL`, `YESNO` or `YESNOCANCEL`. `edctl` ends with exit code 5 for a
reply in which a question got the default answer: the command has probably done nothing.

`BIO ANSWER` chooses the answer for the next command, and for that command only. The
`PROMPT` line of that command ends with `(BIO ANSWER)`. `BIO ANSWER` without a word reports
the choice. Reply: `answer=`. The choice is one value for the editor, not one for each
client.

## 3. Map files and restore points

### MAP NEW, MAP LOAD, MAP SAVE

`MAP NEW`

`MAP LOAD FILE="<path>.unr" [PROJECT="<path>.bsproject" | PROJECT=standalone]`

`MAP LOAD FILE="<source>" [WORKING="<new>.unr"]`

`MAP SAVE FILE="<path>.unr"`

`MAP SAVE FILE="<path>.bsm" BAKE=1 [LANGUAGES=int] [BLK=1] [CATALOG="<clean Catalog.bdc>"] [REUSEDYNAMIC=0]`

`MAP SAVE FILE="<path>.unr" AUTOSAVE=1 [BAKEINPUT=1]`

- Save changes first. `MAP NEW` and a load within the same project can
  replace the open map without asking. New maps, saves, restores and
  loads without `PROJECT=` keep the active project.
- To select a project, load a working map with its project file, for example
  `MAP LOAD FILE="C:\Mods\Harbor\Maps\Pier.unr" PROJECT="C:\Mods\Harbor\Harbor.bsproject"`.
  Use `PROJECT=standalone` to open a working map with the SDK paths.
  Changing the active project restarts the editor.
  This includes entering or leaving standalone mode and selecting a new
  [editor build](../07-Mod-Development/02-Mod-Projects.md#build-for-editor)
  of the same project. Pass `PROJECT=` explicitly to select the rebuilt
  scripts. Save changed packages first. A default Cancel keeps the current
  session open.
- `ERR restarting UnrealEd` means the replacement has been requested.
  Both `run` (even with `--keep-going`) and `repl` stop here. Use the
  `reconnect=` value as NAME in `edctl --pipe NAME exec "BIO PING"`.
  Allow time for startup and retry only the ping. Check for a new `pid=`,
  the original `edserver=`, the expected `project=` and `projectBuild=`,
  and a `map=` matching `target=`. Continue with that pipe or use the
  original pipe name and
  the new `--pid`. Never replay the triggering command.
- Use the original filename of a cooked main map. For that input or an older
  working map with embedded packages, `WORKING=` names a new `.unr` outside
  the game installation. Keep both paths under 200 characters. Omit `WORKING=`
  to let the editor choose an unused working name in the SDK's `Maps` folder.
  The editor opens the copy and reports its filename in `BIO LEVEL`. An
  ordinary `.unr` opens directly and rejects `WORKING=`.
- For any other `MAP LOAD` error, check `map=` and `changed=` with `BIO LEVEL`. A missing file
  or a package without a map leaves the file name, unsaved changes and undo history intact.
  If loading fails during replacement, the editor clears the file name. Reload your saved
  copy before continuing in that case.
- `MAP SAVE` writes the map and makes the file the map's file (`map=` of `BIO PING`). The
  extension is `.unr` for a working map. Save any unsaved packages the editor names
  before baking.
- `AUTOSAVE=1` writes a working copy and preserves the open map's file name, unsaved
  changes and undo history. Add `BAKEINPUT=1` to prepare a copy for a separate bake
  process. This combination rejects unsaved changes in packages the map uses and keeps
  the previous copy on failure. Save each package named in the error and retry. Use
  `BAKEINPUT=1` only with `AUTOSAVE=1` and omit `BAKE=1`.
- `MAP SAVE ... BAKE=1` writes a baked map (`.bsm`) for the game. The open map keeps its
  file name and stays as it was: `changed=` does not change. A bake runs no build step. The
  level's `Label` in the baked file is the file name in small letters, unless the LevelInfo
  of the map has a `Label` ([Playbook section 15](01-Automation-with-edctl.md#15-save-and-bake)).
- `LANGUAGES` is a comma-separated list such as `int,fra`. It defaults to English.
  `BLK=1` requests a streamed texture bake. `REUSEDYNAMIC=0` disables reuse of shared
  dynamic records on 2007. The output filename sets the level texture keys.
- A path without a folder is in the editor's `System` folder. The folder must exist.
- `MAP EXPORT FILE="<path>.t3d"` writes the whole map as T3D text, as `BIO EXPORT` does.
  `MAP IMPORT` and `MAP IMPORTADD` are not for a client: use `BIO IMPORT`.

### BIO CHECKPOINT, BIO RESTORE, BIO CHECKPOINTS

`BIO CHECKPOINT <name>`

`BIO RESTORE <name>`

`BIO CHECKPOINTS`

- A checkpoint is a copy of the open map in the folder `Maps\_agent` of the SDK, with the
  map's file name and the checkpoint's name in its file name. A name is 1 to 40 letters,
  digits, `_` or `-`. Projects use separate subfolders. Within each project
  choose distinct map names. A map without a file uses `Untitled`.
- `BIO CHECKPOINT` changes nothing of the open map: not its file name, not its undo history,
  not its unsaved state. A checkpoint of the same name is replaced. Reply: `checkpoint=`,
  `file=`, `bytes=`.
- `BIO RESTORE` loads the checkpoint as the open map. The map keeps its file name and counts
  as changed. The undo history is empty afterwards. Reply: `restored=`, `file=`, `map=`.
- `BIO CHECKPOINTS` lists the checkpoints of the open map, the oldest first: `map=`, `dir=`
  (the folder), `count=`, then the table `name`, `bytes`, `file`.
- After the editor was closed: `MAP LOAD` the map's own file first, then `BIO RESTORE`.

### TRANSACTION UNDO, TRANSACTION REDO

One step of the undo history back or forward. The reply is `OK` without output, also when
the history has no step.

### OBJ LOAD, CONTENTINDEX UPDATE

`OBJ LOAD FILE="<path>"` loads a package file. `CONTENTINDEX UPDATE` reads the content
folders again: after it, `BIO ASSETS` has a package file that another program wrote while
the editor runs.

### BIO AUDIO

Use `BIO AUDIO` to inspect sound responses or change which responses
a level can use. It never plays a clip, adds actors, saves a map or starts
a bake. A response needs a matching source, event and any other conditions
before the game can play it.

~~~text
BIO AUDIO STATUS
BIO AUDIO TEMPLATES [TEMPLATE=] [CATEGORY=]
BIO AUDIO LIST [filters] [OFFSET=] [LIMIT=]
BIO AUDIO FIND <filters> [OFFSET=] [LIMIT=]
BIO AUDIO EXPLAIN <filters> [OFFSET=] [LIMIT=]
BIO AUDIO VALIDATE [OUTPUT=]
BIO AUDIO APPLY TEMPLATE=<map> CATEGORY=<category> [REFRESH]
BIO AUDIO REMOVE TEMPLATE=<map> CATEGORY=<category>
BIO AUDIO ENABLE RESPONSE=<id>
BIO AUDIO EXCLUDE RESPONSE=<id>
BIO AUDIO REMOVE RESPONSE=<id>
BIO AUDIO RESET
BIO AUDIO DISCARD SLOT=<index>
~~~

Every form accepts `OUTPUT=<name>` to check a proposed bake destination.
Each value takes 1 to 256 characters. Keep the request under 4096 characters.
Add `PREVIEW` to any edit, including `DISCARD`, to inspect the result
without changing the level. Omit it to commit one undoable edit. An
identical edit leaves the undo history and unsaved state alone.

- **Current level.** `edition=`, `map=`, `dirty=`, `label=`,
  `labelsource=`, `labelpending=` and `travelmismatch=` describe the
  open map. An explicit `LevelInfo.Label` wins. Otherwise the output
  supplies the gameplay label. With no output, a working filename is
  provisional and an unnamed level has no inferred label.
- **Storage.** `storage=` is `default`, `audio`, `other` (other authoring
  sections only) or `invalid`. `slot=` gives the zero-based text slot
  or -1 for none. `free=` counts unused slots. `templates=`, `enabled=`,
  `excluded=`, `review=` and `added=` count saved templates, manual
  additions, exclusions, unresolved recoveries and effective additions.
  `STATUS` rows give `kind`, `template`, `category`, `response` and
  `members`. A stale member no longer has a roster entry.
- **Templates.** Rows give the donor `template`, gameplay `donorlabel`,
  `category`, current `members` count and `saved` count. To inspect
  individual saved contributions use `LIST TEMPLATE=<map>`. Applying a
  template saves a snapshot. Repeating it keeps that snapshot until you
  request `REFRESH`. Removing it preserves other contributors.
- **Search.** Filters are `RESPONSE=`, `NAME=`, `SOURCE=`, `EVENT=`,
  `TAG=`, `CATEGORY=`, `SPEC=`, `CLIP=`, `LEVEL=` (original label),
  `TEMPLATE=` (saved contributor) and `STATE=`. Combine filters to
  narrow results. All except state accept patterns. `NAME=` searches
  across names, including speech events, target classes, category names
  in Audio Manager, specifications, volume groups and sound paths.
  States are `inherited`, `added`, `excluded`, `gated`, `manual`,
  `missing` or `review`. The last three check independent conditions.
  `missing` includes bank slots with a different clip name. Use
  `EXPLAIN` to check which languages have a stock mismatch. The game
  can inherit these exceptions, but you cannot add them to a new level.
  `LIST` can run without filters. `FIND` and `EXPLAIN` require at least one.
  Results follow roster order. `OFFSET=` starts at zero. `LIMIT=` takes
  1–500 responses and defaults to 100. `total=` and `shown=` count
  responses. Pass `next=` as the next offset until it is -1.
- **Response rows** have `kind` set to `response`. Use the exact
  `response` spelling, including numbered suffixes, for edits.
  `source`, `event`, `tag`, `category`, `mesh`, `target`, `contexts`,
  `speech` and `specs` identify the route. `levels` lists its original
  eligible labels and `effective` includes any additional label. A dash
  means unrestricted. A question mark stands for an unknown destination.
  `state` accounts for the effective label and edits. `manual`, `excluded`,
  `review`, `templates` and `missing` describe its contributors and
  availability. `overlap` flags multiple contributors or an addition
  already inherited by the level.
- **Sound rows.** `EXPLAIN` adds a row for each sound choice of every
  matching response, with `kind` set to `sound`. The columns are
  `response`, `index` (zero-based specification position), `spec`,
  `chance`, `volume`, `row` (sound position), `provider`, `unit`, `clip`,
  `bankindex` (zero-based Windows slot, -1 for none), `bytes` (per
  language, -1 for missing), `fallback` (languages using the default
  bank) and `mismatch` (stock exceptions).
- **Overrides.** `EXCLUDE` suppresses template additions and removes
  a manual enable. `ENABLE` clears an exclusion. `REMOVE RESPONSE=`
  clears an override, revealing any template contributions. Inherited
  behavior always stays available. For a recovered row, use `ENABLE`
  to accept or `REMOVE RESPONSE=` to dismiss it. `RESET` clears all
  audio choices and pending reviews.
- **Validation and edits.** Read `valid=`, `problems=`, `warnings=`,
  `languages=` and `pending=`. `VALIDATE` can return `OK` with
  `valid=0`. Resolve each problem before baking. Diagnostics have
  `kind` set to `problem` or `warning`, plus a `message`. Class visibility
  and payload ownership still require a bake. Verify playback in game.
  Edits report `preview=`, `changed=` (including a prospective change)
  and `undo=`. Preview keeps the current level counts and checks the
  proposed result. `deltaadded=`, `deltaremoved=`, `overlaps=` and
  `suppressed=` compare eligibility before and after the edit.
  `VALIDATE` compares with the unmodified baseline. `bytes=` estimates
  the signed difference in embedded sound bytes per language. Rows
  have `kind` set to `add`, `remove`, `overlap`, `suppressed`, `memberadd`
  or `memberremove`, followed by the response and triggering conditions.
- **Recovery.** An unsupported or duplicate record blocks ordinary
  edits. Keep the original map. On a named `.unr` copy, inspect
  `STATUS` and preview `DISCARD SLOT=<index>` before committing.
  This preview reports the current errors because it cannot interpret
  the damaged record. Discard removes the entire record in that slot,
  including any other sections. Check `STATUS` again after each discard.
  Invalid arguments, unknown edit IDs and unavailable storage return
  `ERR` without editing the map.

## 4. Brushes

### BIO BRUSH

`BIO BRUSH [<builder> [<parameter>=<value> ...]]`

Gives the builder brush the shape that a brush builder makes. Then `BRUSH MOVETO` places
the brush and `BRUSH ADD` or `BRUSH SUBTRACT` uses it.

- `<builder>` is `Cube`, `Cylinder`, `Sheet`, `Cone`, `LinearStair`, `CurvedStair`,
  `SpiralStair`, `Tetrahedron`, `VolumetricBuilder` or another loaded builder class, with or
  without `Builder` at the end of the name.
- `<parameter>` is a field of the builder's window (`Height`, `Sides`, `Hollow`). A
  parameter that you do not name has its default, whatever an earlier command set. One bad
  value and nothing is built.
- The brush keeps its place and its rotation.
- Reply: `builder=`, `brush=`, `polys=`, `location=`, `rotation=`, then `min=`, `max=` and
  `size=` of the shape in world units, then the table `parameter`, `value` with every
  parameter that the builder ran with. `min=` and `max=` are for the place where the builder
  brush stands when the command runs, before a `BRUSH MOVETO` that follows.
- `BIO BRUSH` alone lists the builders: `count=`, then the table `builder`, `parameter`,
  `type`, `default`, one row a parameter. `type` is `int`, `float`, `bool`, `name`,
  `string`, or the value names of an enum with `|` between them.
- `ERR ... did not build a brush: <text>`: the builder refused its parameters. The brush is
  as it was.

### BRUSH MOVETO

`BRUSH MOVETO X=<x> Y=<y> Z=<z>` puts the builder brush at a place.

### BRUSH ADD, BRUSH SUBTRACT

`BRUSH ADD [FLAGS=<n>]`

`BRUSH SUBTRACT`

Make a brush of the map from the builder brush, where the builder brush is, and put it into
the map's geometry at once. `FLAGS=` are the flags of the new brush's surfaces ([Playbook section 5](01-Automation-with-edctl.md#5-geometry)). Reply: `name=`, `class=`, `location=`, `polys=`. `ERR`: the builder brush
has no polygons.

### BRUSH ADDVOLUME, BRUSH ADDMOVER, BRUSH ADDANTIPORTAL

`BRUSH ADDVOLUME CLASS=<class>`

`BRUSH ADDMOVER CLASS=<class> STATICMESH=<Package.Name>`

`BRUSH ADDANTIPORTAL`

Make a volume, a mover or an antiportal with the shape and the place of the builder brush.
Give a mover its mesh with `STATICMESH=`: without it the mover gets the mesh that is
current in the editor, which a client cannot count on. Reply: `name=`, `class=`,
`location=`; `polys=` for a volume; `staticmesh=` for a mover. `ERR`: a builder brush
without polygons (not for a mover); a class that is not there, is not a Volume or Mover
class, or is abstract; a mesh that is not there.

### BRUSH FROM INTERSECTION, BRUSH FROM DEINTERSECTION

Change the shape of the builder brush and make no actor. `INTERSECTION` keeps the part of
the brush that is in solid space, `DEINTERSECTION` the part that is in open space. Reply:
`brush=`, `polys=` (0: nothing is left).

## 5. Surfaces

A surface is named by the brush that made it and by the index of the brush's polygon. Both
stay the same through a rebuild.

### POLY SELECT

`POLY SELECT [ADD|REMOVE] BRUSH=<brush> [POLY=<n>]`

`POLY SELECT ALL` / `POLY SELECT NONE`

- Without `POLY=` the command takes every surface of the brush. With `POLY=<n>` it takes
  the surface of that polygon (0 to the number of polygons minus 1).
- Without `ADD` or `REMOVE` the named surfaces become the selection, and selected actors are
  deselected. `ADD` adds them to the selection, `REMOVE` takes them out; selected actors
  stay selected.
- A brush has surfaces after `BRUSH ADD` / `BRUSH SUBTRACT` or after a geometry build. A
  polygon that other geometry covers whole has no surface.
- Reply: `brush=`, `surfaces=` (the surfaces that the command named), then the table
  `poly`, `surf`, `nodes`, `normal`, `material`, `lightmapscale`, one row a surface, then
  `selected=` (all selected surfaces of the map). `normal` is the direction that the
  surface faces: the floor of a subtracted room has `Z=1`. `nodes=0`: nothing of the surface
  is drawn. `surf` is the index of the surface in the geometry, good until the next
  rebuild.
- `ERR`: no actor of that name; an actor that is not a brush (a mover and a volume are not);
  the builder brush; a `POLY=` past the brush's polygons; a brush or a polygon that has no
  surface; `ADD` or `REMOVE` without `BRUSH=`.
- The editor's other forms (`REVERSE`, `MATCHING ...`, `ADJACENT ...`, `ZONE`) work from
  this selection. Every form ends its reply with `selected=`.

### POLY SET

`POLY SET [TEXTURE=<material>] [LIGHTMAPSCALE=<n>] [SETFLAGS=<n>] [CLEARFLAGS=<n>]`

Writes to the selected surfaces and to the brush polygons that they came from, so the
result stays through a rebuild. One undo step.

- `TEXTURE=` is the full name of a material: `Package.Name` or `Package.Group.Name`. A
  material that is not in memory is loaded. A name without its package finds only a material
  that is in memory: send full names.
- `LIGHTMAPSCALE=` is the world units that one lightmap texel covers (32 on a new polygon;
  1 to 256). A smaller number gives sharper shadows and a larger lightmap. The change shows
  after the next lighting build.
- `SETFLAGS=` / `CLEARFLAGS=` set and clear surface flags, as numbers. `BIO SURFS` shows
  the flags of a surface as names and as a number.
- Reply: `material=`, `lightmapscale=` (each when given), `surfaces=`.
- `ERR`: a material that is not there; no selected surface; no key; a lightmap scale that
  is not a number above 0.

### POLY DEFAULT, POLY SETTEXTURE

`POLY DEFAULT TEXTURE=<material>` makes a material the current one of the editor. The
polygons of the next brush that is added or subtracted get the current material. Reply:
`material=`. A material that is not there is `ERR`, and the current material stays.
`TEXTURE=None` clears it.

`POLY SETTEXTURE` writes the current material to the selected surfaces. Reply: `material=`,
`surfaces=`. `ERR`: no selected surface.

### POLY TEXALIGN

`POLY TEXALIGN DEFAULT|PLANAR|BOX|FACE [TAXIS=AUTO|WALLS|X|Y|Z] [UTILE=<n>] [VTILE=<n>]`

Aligns the material on the selected surfaces. One undo step.

- `DEFAULT`: the alignment of a new polygon. `PLANAR`: along the world axis that the
  surface faces most. `TAXIS=WALLS` never takes Z, `TAXIS=Z` is for floors, `X` and `Y`
  force that axis. `BOX`: the two world axes that fit the surface best; use it for a whole
  room. `FACE`: the material fits the polygon one time; `UTILE=` / `VTILE=` repeat it.
- An option that is not in the command has its default.
- Reply: `align=`, `taxis=` (for `PLANAR`), `utile=`, `vtile=`, `surfaces=`.
- `ERR`: no selected surface; a word other than the four; `TAXIS=` without `PLANAR`; a
  `UTILE=` / `VTILE=` that is not a number or is 0.
- Fine placement afterwards: `POLY TEXPAN U=<n> V=<n>` (`POLY TEXPAN RESET` clears the
  pan), `POLY TEXSCALE [RELATIVE] UU=<f> VV=<f>`, `POLY TEXMULT UU= VV= UV= VU=` (flip,
  rotate).

## 6. Actors and properties

### ACTOR ADD, STATICMESH ADD

`ACTOR ADD CLASS=<class> X=<x> Y=<y> Z=<z> [SNAP=1]`

`STATICMESH ADD NAME=<mesh> X=<x> Y=<y> Z=<z> [SNAP=1]`

- Give all three of `X=` `Y=` `Z=`. Without them the actor goes to the place of the last
  click in a viewport.
- `SNAP=1` snaps the place to the grid when the grid is on. A place that you give is not
  snapped without it.
- The editor does not put an actor that collides into geometry: it moves it to the nearest
  free place, or lifts it. `location=` of the reply is where the actor is.
  `BIO SET <actor> Location=(...)` moves it to an exact place afterwards.
- `<class>` and `<mesh>` are found in memory by name (`Light`) or by full name
  (`Engine.Light`). A full name (`Package.Name`, `Package.Group.Name`) that is not in
  memory is loaded.
- Reply: `name=`, `class=` (the full class name), `location=`, and for `STATICMESH ADD`
  `staticmesh=`. The new actor is the only selected actor.
- `ERR`: no `CLASS=` / `NAME=`; a class or a mesh that is not there; a class that is not an
  actor class, or is abstract or not placeable; a place with a part missing, or outside the
  world; an actor that could not be made.

`STATICMESH DEFAULT NAME=<mesh>` makes a mesh the current one of the editor. Reply:
`staticmesh=`.

### BIO SET

`BIO SET <object> <property>=<value> [<property>=<value> ...]`

Writes properties of one object of the open map.

- `<property>` is a property that the Properties window lets a mapper change: one with
  `yes` or `elements` in the `edit` column of `BIO OBJ`.
  For actors, write `DrawScale` to resize all axes together. You can inspect
  an existing `DrawScale3D` value with `BIO OBJ`, but it is read-only.
  `Prop(<i>)=` writes one element of an array; a dynamic array grows to hold it.
  `Prop=(a,b)` writes a whole dynamic array, `Prop=()` empties it.
- A property name that ends in a number has two spellings: `WaterMesh_1` (the script
  source) and `WaterMesh1` (the Properties window). `BIO SET`, `BIO NEW`, `BIO BIND`,
  `BIO OBJ PROP=`, `BIO ACTORS PROPS=` and T3D text take both. The replies have the
  spelling of the Properties window.
- A struct value names the members that change: `Location=(X=16,Z=-32)` keeps Y.
- A text is in double quotes when it has a blank (`\"` and `\\` inside). A value ends at the
  first blank that is not inside quotes or parentheses.
- Every value is checked before the object changes: one bad value and nothing is written.
  One thing is not checked: a number inside a struct or array text. `Location=(X=abc)`
  writes X=0. Read the values of the reply.
- Reply: `object=`, `class=`, `undo=`, `count=`, then the table `property`, `value` with
  each value as it was read back. A struct member that is 0 is left out of the text, so a
  zero vector reads back as `()`. No name reads back as `None`. A whole dynamic array reads
  back as `(<n> elements)`.
- `undo=0`: the object is not kept by the undo history (a script action, an object inside
  an object). Use a checkpoint.
- `Group=` of an actor: a group that is new is shown.
- The verb does not bind a script variable to a field of a script action: `BIO BIND` does
  that.
- The editor's own `SET` verb is not this verb: it writes the defaults of a class and every
  actor of the class. Never send it.

### BIO SELECT, BIO DESELECT

`BIO SELECT [[ADD|REMOVE] <actor> [<actor> ...]]`

`BIO DESELECT`

With names (patterns are allowed), exactly these actors are the selection. `ADD` and
`REMOVE` change the selection. A name that fits no actor is `ERR`, and the selection stays.
Without a name the verb reports. Selected surfaces stay selected. `BIO DESELECT` deselects
every actor and every surface. Reply of both: `selected=`, `selectedsurfaces=`, then the
table of `BIO ACTORS` with the selected actors (`name`, `class`, `location`, `rotation`,
`tag`, `label`, `group`, `zone`, `hidden`, `selected`).

### ACTOR RESET SCALE

Select only the actors you want to resize with `BIO SELECT`, then send
`ACTOR RESET SCALE`. It sets `DrawScale` to 1 and clears any per-axis scale
on all selected actors. Check both values with
`BIO OBJ <actor> PROP=DrawScale,DrawScale3D`. Use `TRANSACTION UNDO` to
restore the previous scales in one step.

### ACTOR DUPLICATE, ACTOR DELETE

`ACTOR DUPLICATE` copies the selected actors. The copies are a little off the originals and
are the selection afterwards. An original keeps its name; `BIO SELECT` alone gives the names
of the copies. A copy has the `Label` of its original. `ACTOR DELETE` deletes the selected
actors.

## 7. Objects inside actors

### BIO NEW

`BIO NEW <object> <slot>[(<i>)] [CLASS=<class>]`

Makes an object inside an actor and writes it into a slot: a script action in a list of
actions (`Script0 Actions`, `Script0.ActionIf0 trueActions`), or an object in a property
that has a New button in the Properties window (the LevelInfo's `SpawningManager`).

- A dynamic array without an index gets the object as its last element. With an index past
  the end the array grows.
- Without `CLASS=` the verb makes nothing and lists the classes that the slot takes:
  `slot=` (`action` or `editinline`), `holds=`, `count=`, then the table `class`,
  `category`, `name` (category and name as the window's action list shows them).
- Reply: `object=`, `property=`, `name=` (the new object), `class=`, `replaced=` (the
  object that was in the slot, or `None`), `undo=`. `name=` is what `BIO SET`, `BIO NEW` and
  `BIO BIND` take as `<object>` for the new object.
- An object that a new one replaced keeps its name for some time: a command that names it
  still answers `OK` and changes nothing of the map. Use the name of the latest reply.
- `ERR`: no such object or property; a property that cannot be changed or holds no object;
  a property that is not a slot (`BIO SET` writes a reference to an object that exists); a
  class that does not exist, does not fit the slot, or is abstract. Nothing is made.

### BIO BIND

`BIO BIND <action> <field> [VARIABLE=<name>|ACTION=<class>|NONE]`

A field of a script action can get its value while the game runs.

- `VARIABLE=<name>`: the field reads a script variable. The field's own value stays; the
  game uses it when no variable of that name exists. Reply: `object=`, `field=`, `binding=`
  (`variable`), `variable=`, `undo=`.
- `ACTION=<class>`: a new action inside this action gives the value (the Use Action button
  of the window). `<class>` is an action that returns the type of the field. Reply:
  `object=`, `field=`, `binding=` (`action`), `name=` (the new action), `class=`, `undo=`.
- `NONE` takes the binding away. A field has one binding or none: a new one replaces the
  old one.
- Without a key the verb writes nothing: it reports the binding (`binding=`: `none`,
  `variable` or `action`) and lists the action classes that the field takes (`type=`,
  `count=`, then the table `class`, `category`, `name`).
- `ERR`: an object that is not a script action; a field that cannot be changed, is an array
  or is a list of actions (use `BIO NEW`); a class that the field does not take; a variable
  name that is not one word with a letter in it; `ACTION=` and `VARIABLE=` in one command.

## 8. T3D text

### BIO IMPORT

`BIO IMPORT FILE="<path>" [PARTIAL]`

Adds the actors of a T3D file to the open map, in one undo step. [Playbook section 13](01-Automation-with-edctl.md#13-t3d-text),
has the rules of the text.

- The file is `Begin Map`, `Begin Actor Class=<class> Name=<name>` blocks, `End Map`.
- The map keeps what it has. A block for the builder brush, the LevelInfo or the default
  physics volume is not used (`ignored`); a reference of the text to such a block means the
  map's own. An actor of the map keeps its name: a new actor whose name is taken gets
  another one, and the references of the text to that name go to the new actor.
- The new actors are the selection afterwards.
- Not read: an actor's `Level`, `Region`, `PhysicsVolume`, `StaticMeshInstance` and
  `PathList(n)` lines. Leave them out of text that you write.
- Reply: `file=`, `actors=` (new), `skipped=`, `ignored=`, `errors=`, then a table with a
  row for each block in the order of the text: `result` (`new`, `skipped`, `ignored`),
  `actor` (the name in the map), `class`, `name in the text`, `errors`, `note`.
- `ERR`, and the map is not changed: no file; a file that does not start with `Begin Map`;
  a line of more than 4000 characters; a block whose class is not loaded, is no actor class
  or is abstract. With `PARTIAL` such a block is left out (`skipped`) and the other blocks
  are imported.
- A reference that is not found is not `ERR`. The property stays `None`, `errors=` and the
  row count it, and a `LOG Error:` line names it. `errors=0` says that every reference of
  the text was found. When it is not 0, `TRANSACTION UNDO` takes the whole import back.
- The text holds no build output: build after an import.

### BIO EXPORT

`BIO EXPORT FILE="<path>" [SELECTED]`

Writes the open map as T3D text; with `SELECTED` only the selected actors. Text of selected
actors ends with a `Begin Surface` block, which `BIO IMPORT` does not read. Reply: `file=`,
`actors=`, `bytes=`. `ERR`: the file cannot be written (the folder must exist); `SELECTED`
without a selected actor.

### More rules of the text

- A reference to an object of the same actor needs only the name of its block:
  `Actions(0)=ActionWait'Pause'` finds the object of `Begin Object Class=ActionWait
  Name=Pause` of that actor, at any depth. The block must be before the line.
- `Begin Polygon` takes `LightMapScale=<n>`; without it the scale is 32.
- An antiportal's shape is inside its actor block, before the `AntiPortal=` line:
  `Begin ConvexVolume Name=<name>`, then for each face `Begin Face`, three or more
  `Vertex x,y,z` lines and `End Face`, then `End ConvexVolume`. The vertices are in the
  actor's own space, in the order of a brush polygon's vertices.
- The text of a whole map can have `Begin ActorGroup` blocks before the actors. They are
  data of the game's own maps: keep them as they are.

## 9. Reports

### BIO ACTORS

`BIO ACTORS [CLASS=] [NAME=] [TAG=] [LABEL=] [GROUP=] [BOX=] [ZONE=] [SELECTED] [PROPS=]`

A row for each actor that fits every filter. Reply: `actors=` (rows), `total=` (actors of
the map), then the table `name`, `class`, `location`, `rotation`, `tag`, `label`, `group`,
`zone`, `hidden`, `selected`.

- `CLASS=` takes the class and the classes below it.
- `GROUP=` is one name of the actor's group list.
- `BOX=x1,y1,z1,x2,y2,z2` is a test of the actor's location.
- `ZONE=<number>` is a zone of `BIO ZONES`. `zone` is 0 for an actor in no zone, and for
  every actor before the first geometry build.
- `PROPS=<property>[,<property>...]` (8 at most) adds a column for each property, with the
  value as T3D text. `Skins(0)` is one element; a dynamic array without an index shows its
  length; `-` is "the class has no such property". A property that no listed actor has is
  `ERR`.

### BIO SURFS

`BIO SURFS [ZONE=] [BRUSH=] [MATERIAL=] [SELECTED]`

A row for each surface of the map's geometry that fits every filter. Reply: `surfaces=`,
`total=`, then the table `surf`, `brush`, `poly`, `nodes`, `zones`, `center`, `size`,
`normal`, `material`, `flags`, `flagbits`, `lightmapscale`, `selected`.

- `brush` and `poly` are the names that `POLY SELECT` takes. `nodes` is 0 for a surface that
  other brushes cover or cut away. `zones` are the zones that the surface faces.
- `flags` are names with `|` between them: `Invisible` (1), `Masked` (2), `Translucent`
  (4), `NotSolid` (8), `Semisolid` (32), `FakeBackdrop` (128), `TwoSided` (256), `Unlit`
  (4194304), `Portal` (67108864) and others. `flagbits` is the same as one number, as
  `POLY SET SETFLAGS=` takes it.
- `BRUSH=` and `MATERIAL=` are patterns; `MATERIAL=-` is "no material".
- The geometry is that of the last build, with the brushes that `BRUSH ADD` and
  `BRUSH SUBTRACT` put in since. A brush that was moved, changed or imported is in it after
  a geometry build.

### BIO ZONES

`BIO ZONES`

A row for each zone of the map's geometry. Reply: `zones=` (rows), `zoneinfos=`,
`zoneinfosoutside=` (ZoneInfos in zone 0), `zoneinfosduplicate=` (ZoneInfos in a zone that
has another one), then the table `zone`, `zoneinfo` (`-`: none), `leaves`, `surfs`,
`actors`, `lights`, `connected` (the zones that it has a portal to).

An actor is in the zone of its location. An actor whose location is in the solid (a brush,
a mesh with its pivot in a wall) is in the first zone with a ZoneInfo that its shape
touches. Zone 0 has the rest.

### BIO LIGHTS

`BIO LIGHTS [CLASS=] [NAME=] [ZONE=] [SELECTED]`

A row for each actor that gives light: the actors of class Light, and every other actor
whose `LightType` is not `LT_None`. Reply: `lights=`, `total=`, then the table `name`,
`class`, `location`, `rotation`, `zone`, `type`, `effect`, `brightness`, `radius`, `color`
(`R,G,B`), `cone`, `dynamic`, `shadows`, `hidden`, `selected`. For other properties:
`BIO ACTORS CLASS=Light PROPS=`.

### BIO GEOM

`BIO GEOM [ZMIN=<z>] [ZMAX=<z>]`

The map as shapes; `edctl plan` draws this reply. Reply: `map=`, `zmin=`, `zmax=`,
`zones=`, `polys=`, `totalpolys=`, `actors=`, `totalactors=`, `bounds=`, then two tables.

- The first table has a row for each polygon of the geometry: `poly`, `surf`, `brush`,
  `zone`, `normal`, `flags`, `points` (its corners, `X,Y,Z` each, with a blank between
  them).
- The second table has a row for each actor: `name`, `class`, `kind`, `location`,
  `rotation`, `zone`, `box`, `outline`, `cylinder`, `paths`.
- `kind` is `builder`, `brush`, `volume`, `mover`, `start` (the PlayerStart), `nav`
  (another navigation point), `light`, `mesh` or `other`.
- `box` is `x1,y1,z1,x2,y2,z2` in world units: the corners of a brush or volume, or the box
  of a mesh as the actor is placed, turned and scaled. `outline` is that shape from above:
  the corners, `X,Y` each. `-` for an actor without a shape.
- `cylinder` is `radius,height` of the collision cylinder of an actor without a shape that
  other actors can touch (a trigger).
- `paths` is the navigation points that a path leads to from this one, with commas between
  them. The paths are those of the last path build.
- `ZMIN=` / `ZMAX=` leave out what is all below `ZMIN` or all above `ZMAX`: one storey of a
  map is `ZMIN=<floor> ZMAX=<ceiling>`.

### BIO OBJ

`BIO OBJ <object> [ALL] [PROP=<name>[,<name>...]]`

The properties of an object. `<object>` is, in this order: an object of the open map
(`Light0`, `Script0.ActionWait0`); a loaded class (`Light`), which shows the defaults of
the class; a loaded object by its full path; or a reference as T3D writes it
(`StaticMesh'Gen_Decor.bench'`, `Class'Doors.MedicalDoor'`), which loads the object when it
is not in memory.

- Reply: `object=`, `class=`, for a class `super=`, `abstract=`, `placeable=`; `defaults=`,
  `show=`, `properties=`, `rows=`, then the table `property`, `category`, `type`, `value`,
  `edit`.
- A static mesh (`BIO OBJ StaticMesh'Gen_Decor.bench'`) has two more lines. `box=` is the
  mesh around its pivot, `x1,y1,z1,x2,y2,z2`, at rotation 0 and `DrawScale` 1. `size=` is
  its width along X, Y and Z. `BIO GEOM` has the same box for an actor of the mesh, in the
  world. Both lines are `-` for a mesh that has no box.
- Without `ALL` and `PROP=` the rows are the properties whose value is not the default.
  `ALL` shows every property. `PROP=` shows the named properties whatever their value, and
  the value names of an enum in `type`.
- An element of an array is a row (`Skins(0)`). An empty array has the value `()`.
- `value` is what `BIO SET` takes.
- `category` is the category of the Properties window. `None` is a property that the
  window shows without a category name (each field of a script action). `-` is a property
  that the window does not show.
- `edit` is what `BIO SET` does with the property on an object of the open map: `yes`, it
  writes the property; `elements`, the array has a fixed number of elements and `BIO SET`
  writes an element that is there; `no`, it refuses the property (the window does not show
  it, or shows it read-only).

### BIO PKG, BIO CLASSES

`BIO PKG [<package> [CLASS=] [NAME=]]`

`BIO CLASSES [PARENT=<class>] [NAME=] [PLACEABLE]`

- `BIO PKG` alone lists the packages in memory: `packages=`, table `package`, `objects`,
  `file` (`-`: made in memory, as the open map `myLevel` before its first save). With a
  package it lists the objects of that package that are in memory: `package=`, `file=`,
  `objects=`, `total=`, table `object`, `class`. `BIO PKG myLevel` has the objects inside
  the open map. Nothing is loaded.
- `BIO CLASSES` lists the loaded classes below a class, each class before its children:
  `parent=`, `classes=`, table `class`, `parent`, `package`, `placeable`, `abstract`. A
  class of a package that is not loaded is not there: `BIO ASSETS KIND=Class,Emitter` has
  the classes of the content packages.

### BIO ASSETS

`BIO ASSETS [KIND=] [CLASS=] [PARENT=] [PACKAGE=] [FOLDER=] [NAME=] [SEARCH=] [LIMIT=] [PACKAGES]`

The assets of the content packages, as the Content Browser lists them: every package of the
content folders, also the ones that are not in memory. The verb loads nothing.

- Reply: `total=` and `totalpackages=` (the whole library), `found=` (the assets that fit
  every filter), `foundpackages=`, the found assets by kind (`materials=`, `staticmeshes=`,
  `skeletalmeshes=`, `sounds=`, `prefabs=`, `emitters=`, `classes=`), `shown=` (rows), then
  the table `ref`, `kind`, `super`, `bytes`, `folder`.
- 200 rows without `LIMIT=<rows>`. `found=` larger than `shown=` says that rows are left
  out.
- `ref` is `Class'Package.Group.Name'`: what `BIO SET` and `BIO OBJ` take; both load the
  asset. `STATICMESH ADD NAME=`, `POLY SET TEXTURE=` and `ACTOR ADD CLASS=` take the path
  inside the ref.
- `kind` is `Material`, `StaticMesh`, `SkeletalMesh`, `Sound`, `Prefab`, `Emitter` (a class
  below Emitter: the effects) or `Class` (another class). `super` is the class above a class.
  `folder` is the folder of the package in the Content Browser.
- `KIND=<kind>[,<kind>...]`. `CLASS=<class>` is the class of the asset or a class above it
  (`CLASS=Shader`, `CLASS=Material`). `PARENT=<class>` takes the classes below a class,
  never the class itself. `PACKAGE=` and `NAME=` are patterns. `FOLDER=<folder>` takes a
  folder with the folders in it (`FOLDER=Generic`, `FOLDER="Districts/Medical Pavilion"`).
- `SEARCH=<words>` is the search box of the Content Browser: each word is in the name, the
  package, the group or the class of the asset; a word with `-` in front is in none of
  them (`SEARCH="lamp wall -broken"`).
- `BIO ASSETS PACKAGES` takes the same filters and has a row for each package: `packages=`
  (rows), then the table `package`, `folder`, `file`, `state`, `assets`, and a column for
  each kind (`materials`, `staticmeshes`, `skeletalmeshes`, `sounds`, `prefabs`, `emitters`,
  `classes`). `state` is `file`, `changed`, `memory` (the package has no file yet) or
  `failed` (the file did not open).
- `ERR`: a kind that is none of the seven; a class that is not known; a `PACKAGE=` name
  without `*` and `?` that is no package; a `FOLDER=` that is no folder; `SEARCH=` without
  a word; `LIMIT=` with `PACKAGES`. A pattern that fits nothing is not an error: `found=0`.
- The assets inside the open map are not in this list.

## 10. Views and pictures

### BIO CAMERA

`BIO CAMERA [VIEWPORT=] [X= Y= Z=] [PITCH= YAW= ROLL=] [FOV=] [ZOOM=] [MODE=] [REALTIME=] [SHOW=] [HIDE=] [ACTORS=]`

Reports or sets the cameras and the view settings of the viewports. Without a setting:
`viewports=` (rows), then the table `index`, `viewport`, `mode`, `location`, `rotation`, `fov`, `zoom`, `realtime`,
`size`, `current`, `actors`, `show`, one row a viewport. With a setting it changes the
viewport that `VIEWPORT=<index>|<name>` names, or without `VIEWPORT=` each viewport that
looks through its camera, and the rows are the changed viewports.

- `MODE=`: `top`, `front`, `side`, `lit`, `unlit`, `wire`, `zone`, `polys`, `polycuts`,
  `lightingonly`, `litnotex`, `depth`.
- `REALTIME=0|1` is the Realtime Preview button.
- `SHOW=` / `HIDE=` take the Show items of the viewport's menu, with commas between them:
  `Brush`, `StaticMeshes`, `MovingBrushes`, `Volumes`, `Backdrop`, `Terrain`,
  `FluidSurfaces`, `DistanceFog`, `Paths`, `EventLines`, `Collision`, `Coords`,
  `SelectionHighlight`, `MatRotations`, `MatPaths`, `PostProcessing`.
- `ACTORS=` is `full`, `icons`, `radii`, `info` or `hide`.

A person can be at the editor: `BIO CAMERA` with a setting and `BIO LOOKAT` change what the
person sees. `BIO SHOT` does not.

### BIO LOOKAT

`BIO LOOKAT <actor> | X= Y= Z= [VIEWPORT=] [DIST=] [PITCH=] [YAW=]`

Puts an actor or a place in the middle of the picture of every viewport, or of the one of
`VIEWPORT=`. A viewport that looks through its camera keeps its direction (or takes
`PITCH=` / `YAW=`) and goes back from the target until all of it is in the picture (or to
`DIST=`). A flat view keeps its zoom. Reply: `target=`, `center=`, `radius=`, `distance=`,
`viewports=`, then the table of `BIO CAMERA` (`index`, `viewport`, `mode`, `location`,
`rotation`, `fov`, `zoom`, `realtime`, `size`, `current`, `actors`, `show`).

### BIO SHOT (edctl shot)

`BIO SHOT FILE=<png> [W=] [H=] [VIEWPORT=] [ACTOR=|TARGET=] [X= Y= Z=] [PITCH= YAW= ROLL=] [FOV=] [DIST=] [ZOOM=] [MODE=] [REALTIME=] [SHOW=] [HIDE=] [ACTORS=]`

`edctl shot <file.png> [<argument> ...]` sends this verb with the whole path of the file.

Writes a picture of the open map to a PNG file. No viewport on the screen changes, and the
selection and the map stay as they are.

- `W=` / `H=`: the size in pixels, 64 to 4096; 1024 x 576 without them.
- Selected actors are tinted green in the picture and selected surfaces blue: send
  `BIO DESELECT` first.
- **The view.** The picture starts as a viewport shows the map: the one of `VIEWPORT=`, or
  the first that looks through its camera. From it come the camera, the mode and the show
  settings. The other arguments change them for this picture only: `X=` `Y=` `Z=`,
  `PITCH=` `YAW=` `ROLL=`, `FOV=`, `ZOOM=` (a flat view: the picture is `ZOOM` / 15 units
  wide), and `MODE=`, `REALTIME=`, `SHOW=`, `HIDE=`, `ACTORS=` as `BIO CAMERA` takes them.
- **A target.** `ACTOR=<name>` or `TARGET=<x>,<y>,<z>` is what the camera looks at. The
  camera keeps its direction (or takes `PITCH=` / `YAW=`) and goes back from the target
  until all of the actor is in the picture, or to `DIST=`. For a place it goes 192 units
  back. With all three of `X=` `Y=` `Z=` the camera stands there and looks at the target.
- **An argument without a use is `ERR`:** `PITCH=`, `YAW=`, `ROLL=`, `FOV=` and `DIST=` in
  a flat view; `ZOOM=` in a view through the camera; `DIST=` without a target; `PITCH=`,
  `YAW=` or `DIST=` with a place and a target; one or two of `X=` `Y=` `Z=` with a target.
- Reply: `file=`, `bytes=`, `size=`, `map=`, `viewport=`, the view in force (`mode=`,
  `location=`, `rotation=`, `fov=`, `zoom=`, `realtime=`, `actors=`, `show=`), `target=`,
  `center=`, `distance=`, `zone=` (the zone that the camera stands in; 0: in the solid or
  outside the map; `-` for a flat view), `mean=` (the mean colour of the picture, `R,G,B`,
  0 to 255), `dark=` (the percent of pixels in which no channel reaches 16), `seconds=`.
- In the picture: the map, the actor icons, the brush wires, the highlight of the
  selection, the axes in the corner.
- Other `ERR`: no map; a file that cannot be written (the folder must exist); a screen that
  is locked.

### edctl plan

`edctl plan <file.png> [options]` sends `BIO GEOM` and draws the map from above, X to the
right and Y down. `edctl --help` has its options and its output. Exit code 6: no picture
(nothing to draw yet: `BIO BUILD GEOMETRY BSP`, or `--brushes`).

## 11. Build and map check

### BIO BUILD

`BIO BUILD [GEOMETRY] [BSP] [LIGHTING] [PATHS] [ALL] [BSPOPT=] [BALANCE=] [PORTALBIAS=] [ONLYVISIBLE=] [NOCUBEMAPS] [SS=]`

Runs the steps of the Build menu, always in this order: geometry, BSP, lighting (with the
cubemaps), paths. Without a step word, or with `ALL`, it builds all four.

- Options: `BSPOPT=LAME|GOOD|OPTIMAL`, `BALANCE=<1-100>`, `PORTALBIAS=<1-100>` (BSP step);
  `ONLYVISIBLE=0|1` (geometry step: 1 leaves the hidden brushes out); `NOCUBEMAPS` and
  `SS=<1-8>` (lighting step: no cubemaps; the size of a cubemap side, 64 times the number).
  An option that is not given has the value of the Build Options window. An option of a
  step that the command does not build is `ERR`, and nothing is built.
- Reply: `steps=`, the options in force (`bspopt=`, `balance=`, `portalbias=`,
  `onlyvisible=`, `cubemaps=`), `seconds=` and the seconds of each step (`geometryseconds=`,
  `bspseconds=`, `lightingseconds=`, `pathsseconds=`); the map as the
  build left it: `nodes=`, `surfs=`, `verts=`, `points=`, `leaves=`, `zones=`, `outside=`
  (actors in zone 0 that are no brush, volume, mover or LevelInfo), `lights=`,
  `navigationpoints=`, `reachspecs=`, `nopaths=` (navigation points that no path leaves),
  `pathsbuilt=`; then `errors=`, `warnings=`, `notes=`, `messages=` (rows), `leftout=`
  (rows over the limit of 1000), and the table `step`, `type`, `actor`, `message`.
- The rows: every warning and error that a step wrote (`type` `warning` / `error`); the
  lines in which the lighting step reports (`type` `info`: among them
  `unsupported materials=` and the `Cubemap bake:` lines); every entry that a step added to
  the map check, with its actor. The path step ends with a check of the whole map, so a
  build with `PATHS` has the rows of `BIO MAPCHECK`.
- **`OK` is "the build ran".** A build with errors is still `OK`: read `errors=` and the
  rows. Do not look for the build's messages in the `LOG` lines: a build logs more lines
  than a reply keeps.
- A build changes the map and empties the undo history.

### BIO BUILD VOLUMES

`BIO BUILD VOLUMES`

Use this command on a working map saved with references to deleted physics
volumes. The editor already repairs links when you delete a volume. For an
older map, run the command by itself before saving and baking again.
Map Check reports broken links and a bake stops until you repair them.

The editor checks actor `PhysicsVolume` and pawn `HeadVolume` links. It replaces
references to missing volumes using the surviving volumes and their priorities.
Empty fields and links to live volumes stay as they are. The command preserves
BSP, zones and actor regions. It does not update membership after moving
a volume.

- Check `volumes_checked=` (nonempty links), `volumes_repaired=` (changed
  links) and `volumes_remaining=` (expect zero). The reply also gives
  `steps=` (volumes), `zones=` and `errors=` (zero on success).
- A repair takes one undo step. Running it again on a clean map adds no
  undo step. Deleting a volume and repairing its links share one undo step.
- Combining this command with any build step or option returns `ERR`.
  If the editor cannot find a live replacement for every broken link,
  it returns `ERR` and leaves the map unchanged.

### BIO MAPCHECK

`BIO MAPCHECK`

Checks the map as Tools > Check Map for Errors does. Reply: `errors=`, `warnings=`,
`notes=`, then the table `type` (`error`, `warning`, `note`), `actor`, `class`, `location`,
`message`, the errors first. `-` for an entry that names no actor. The verb changes
nothing.

In Legacy, a warning that a material may render black on lit BSP lists one
affected surface per material. Use `BIO SURFS MATERIAL=<package.name>` to
find the others. The warning also appears in builds that include paths and
in the bake log. See [Black walls in Legacy](../02-Level-Design/06-Build-Save-Bake-and-Play.md#black-walls-in-legacy).

## 12. Verbs that a client does not send

| Verb | Why | Use |
| --- | --- | --- |
| `EDIT COPY`, `EDIT CUT`, `EDIT PASTE` | they use the person's clipboard | `BIO EXPORT ... SELECTED`, `BIO IMPORT`, `ACTOR DUPLICATE` |
| `MAP IMPORTADD` | it replaces the builder brush and the LevelInfo, and renames actors | `BIO IMPORT` |
| `SET` | it writes the defaults of a class and every actor of the class | `BIO SET` |
| `LIGHT APPLY` | the editor rejects this older lighting command | `BIO BUILD LIGHTING` |
| `PREFAB ADD` | it is `ERR`: the editor has no prefabs | |
| `POLY SELECT MEMORY INTERSECT` / `UNION` | the two words mean the opposite of what they say: `INTERSECT` adds the memorized surfaces to the selection, `UNION` deselects every surface that is not memorized | |

---

[Previous · Automation with edctl](01-Automation-with-edctl.md) | [Automation](README.md) | [SDK Guide](../README.md) | [Next · Troubleshooting](../10-Reference/01-Troubleshooting.md)
