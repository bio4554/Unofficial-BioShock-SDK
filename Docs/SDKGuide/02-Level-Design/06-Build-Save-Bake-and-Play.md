# Build, Save, Bake and Play

[SDK Guide](../README.md) / [Level Design](README.md)

This document explains the Build menu, the difference between a saved map and a baked map,
the Bake Map dialog, the deployment procedure, and Play Map. Every mapper needs this
document. Read it before you test a map in the game for the first time.

[Deploy a baked map](#deploy-a-baked-map) with
Mod Manager on either edition. The manual deployment paths and catalog
chaining instructions below apply to BioShock 2007.

For Steam Legacy Edition 29852, use the Legacy workspace and a disposable game
copy for Play Map. Check `[Play] GameDir` in `Legacy\System\UnrealEd.ini` first.
The game reads `ContentBaked\pc\Maps\EdPlay.bsm`. Keep the original bulk catalog
and all 201 chunks for Play Map. The default Legacy bake reuses matching stock
texture data and keeps new data and level lightmaps in the map. To stream new
textures, use [Bake for mod](#bake-for-mod). Verify materials in game.

### World collision

Keep `RebuildMoppWhenMissingOrOld=1` in the `[Havok]` section of the
game's `Bioshock.ini` on both editions. This is the shipped default.
Play Map and Mod Manager check for a disabled setting before launching
your map. If a launch names a different settings file, check that file.

Maps created by [BioContentBake](../06-UnrealScript-and-UCC/03-UCC-Commandlet-Reference.md#editorbiocontentbake)
let the game generate collision from the current BSP, placed meshes and
proxies. This can add time to loading. After editing a wall, moving a
blocker or changing a proxy, test it with a loose physics object. A chair
or another thrown prop should stop or bounce where you expect. Check the
player's movement separately. The game can start and let you walk even
when loose objects fall through the floor.

### Black walls in Legacy

A lit BSP wall can look correct in the editor and render black in the game
when the DX11 cache lacks a matching shader. After rebuilding geometry, use
**Tools > Check Map for Errors**. Look for **may render black on lit BSP**.
Each warning names one material and a surface that uses it. The same
warning appears in the bake log. Baking continues with your material intact.

For `Gen_FloorsWallsAndCeilings.Cream_Plaster`, try
`Hyd_FloorsWallsAndCeilings.Plaster_Panel`. It uses the same plaster textures
with a different tint and shine. For other flagged materials, try a different
material or set **SpecularBrightness** to 0 on a copy. Apply the replacement
to all affected surfaces, rebuild, check the map again, save and bake.

This check covers a known combination of normal mapping and specular lighting
on BSP. Always verify the result in the game, even if the check is clear.
Keep the game's original shader cache.

## Before you start

- The BioShock editor opens and shows your map.
- The SDK Manager's setup has run. It sets `BulkContentPath` in `System\BioShockSDK.ini` to
  the game's `Content\BulkContent` folder and `GameDir` in `System\UnrealEd.ini`. See
  [Setup](../01-Getting-Started/02-Setup.md).
- You know where your working folder is. Keep it separate from the game's `Content\Maps` folder.

### Protect your settings and saves

A second game folder still uses your Windows account. Before testing,
close the game and both managers. Back up **both** game folders below
to a new, private location outside the game, SDK and mod project.
Use your actual Documents folder, even if Windows moved it.

| Edition | Roaming | Documents |
| --- | --- | --- |
| 2007 | `%APPDATA%\Bioshock` | `Documents\Bioshock` |
| Legacy | `%APPDATA%\BioshockHD\Bioshock` | `Documents\BioshockHD\Bioshock` |

For full separation use a separate Windows test account with its own
Documents folder. Check cloud sync before starting. Keep Steam signed in
for Legacy. Direct launches, **Play Level** and ordinary Vanilla play
can update your usual display settings, bindings and saves. A separate
Mod Manager data folder keeps its library, profiles and backups apart.
It does not redirect the game. For a mod with a native plugin, use
[BSSE Play map](../08-BSSE/07-Packaging-and-Launching.md#play-your-map-with-monitor).

For a short direct test **without saving or loading**, you can keep the
two main INIs separate in the same account. In the edition's Roaming
folder, copy `Bioshock.ini` to `SdkGame.ini` and `User.ini` to
`SdkKeys.ini`. Use unused names and edit only the copies. Pass both
filenames on every test launch. For example, in Command Prompt from
the test game's executable folder, use the matching line.

```bat
rem 2007 in Builds\Release
Bioshock.exe Harbor.bsm -nointro -windowed -ini=SdkGame.ini -userini=SdkKeys.ini
rem Legacy in Build\Final
BioshockHD.exe Harbor -nointro -windowed -ini=SdkGame.ini -userini=SdkKeys.ini
```

For a vanilla menu check, restore the game first and omit the map name.
For **Play Level**, put the two switches in `[Play]` under `Args` in the test
editor's `UnrealEd.ini`. These switches leave saves and other files
shared. Keep them out of Mod Manager map switches and BSSE `launch.txt`.

After the game exits, compare the full file lists, including additions
and deletions, and SHA-256 hashes against each backup. Check display
settings in `Bioshock.ini`, bindings in `User.ini` and the contents of
`SaveGames`. Legacy can write `ShaderErrors` reports in Roaming
and update `Promo` counters in Documents even when those files match. Check game restoration separately. Move
your test copies aside. If a personal file changed, keep both versions
and compare them before restoring any settings or saves. Preserve later
edits. Restoring game files alone cannot recover a player profile.

## The two map formats

The BioShock editor writes two kinds of map file. A saved map is a `.unr` file. A baked map is a `.bsm` file.

| Format | Command | Contents | Use |
| --- | --- | --- | --- |
| Saved map | File > Save, File > Save As | The map's geometry, actors and level-owned assets, plus references to external packages. | Editing. Keep this file as your master copy. |
| Baked map | File > Bake, File > Bake for mod, Play Map | The level, its selected assets and references to startup packages. Keep any voice or texture files the baker also writes. | Playing in the game. |

To move a working map, keep the [project and its packages](../07-Mod-Development/02-Mod-Projects.md#share-content-between-maps)
together. Set up the matching edition's SDK library on the other computer.

A baked map opens in the BioShock editor too. Keep the saved map as the master copy. Bake again from
the saved map after each change.

**CAUTION:** File > Bake overwrites the output file. It does not merge into an existing file.

## The Build menu

The Build menu runs the build steps that turn brushes, lights and path nodes into the data
the game uses.

| Menu item | What it does |
| --- | --- |
| Play Level (Ctrl+P) | Bakes the map into the game's install and starts the game. See "Play Map" below. |
| Rebuild Geometry Only | Runs the CSG operations of all brushes, builds the BSP tree, builds the bounds, and computes zones and portal visibility. Run this after any brush change. |
| Rebuild Lighting Only | Runs the BioShock lighting bake, then bakes the cubemaps of every CubemapProbe. This writes the static light data and the reflections that the game reads. See [Lighting](../03-Art-and-Audio/04-Lighting.md) and the Cubemaps section of [Materials and Textures](../03-Art-and-Audio/03-Materials-and-Textures.md). |
| Rebuild Changed Lighting Only | Runs the same full lighting bake. There is no changed-only lighting mode in the BioShock editor. |
| Rebuild AI Paths | Builds the path network from the placed PathNodes. See [AI Paths](../05-Gameplay-Systems/03-AI-Paths.md). |
| Rebuild Changed AI Paths | Rebuilds only the paths that changed. |
| Build All | Runs geometry, BSP, lighting, paths and fluids in that order. |
| Build Options... | Opens the Build Options window. See below. |

### Which build step you must run

Run every build step that applies to your changes. Run geometry before lighting, and lighting before paths.

| After this change | Run this |
| --- | --- |
| Any brush added, moved, deleted or edited | Rebuild Geometry Only, then Rebuild Lighting Only |
| Any zone portal or ZoneInfo change | Rebuild Geometry Only, then Rebuild Lighting Only |
| Any light added, moved, deleted or edited | Rebuild Lighting Only |
| Any static mesh actor added, moved, rotated, scaled, deleted or assigned a different mesh | Rebuild Lighting Only. Receivers need updated lighting even if they do not block light. |
| MaxLightsStatic or SpecialLitChannel changed on an actor | Rebuild Lighting Only |
| Surface lightmap scale changed | Rebuild Lighting Only |
| bCastStaticShadow, bCollideActors or bBlockZeroExtentTraces changed on a static mesh actor | Rebuild Lighting Only |
| A material change affects whether a mesh blocks baked light | Rebuild Lighting Only |
| Materials, textures or other appearance settings change the scene in cubemap captures | Rebuild Lighting Only |
| Any CubemapProbe added, moved or deleted | Rebuild (the zone build assigns probes to BSP leaves), then Rebuild Lighting Only |
| Any PathNode added, moved, deleted or edited | Rebuild AI Paths |
| Geometry, static meshes or collision settings change where AI can move | Rebuild AI Paths after the other required builds |
| Any GathererVent added, moved, rotated, scaled, deleted or edited | Rebuild AI Paths after the other required builds |

Generated data includes geometry, static lighting, cubemap captures and path data. Actor property changes can affect this data.
Bake directly only if your changes affect none of this data. If you are not sure, run the required builds before you bake.

**Repairing bright reflections from an earlier build.** If the Kashmir Restaurant
pool or windows in 1-Welcome look washed out after a rebuild, reopen the working
`.unr` in the updated editor. Choose Build > Rebuild Lighting Only, then save and
bake again. If only the reflections need updating, run `LIGHT BIOCUBEMAPS` in the
command box with a perspective viewport open, then save and bake. Both methods
replace the stored reflections while keeping the moving light patterns on the statue.

The path build updates vent socket positions and the FrontPathNode used by Little Sisters.
See [AI Paths](../05-Gameplay-Systems/03-AI-Paths.md) and [Little Sisters and Gatherer Vents](../05-Gameplay-Systems/06-Little-Sisters-and-Gatherer-Vents.md).

The first bake of a new map always needs a geometry build. The geometry build creates the
leaf data, the zone masks and the per-leaf bounds that the bake writes.

**CAUTION:** The lighting bake clears the "light changed" state on every light. The game skips
a light that still has this state set. Run Rebuild Lighting Only after any light edit, before
you bake.

### The Build Options window

Build > Build Options... opens a window with two pages.

**Options page.** The controls, top to bottom:

| Control | Meaning |
| --- | --- |
| Configuration | A named set of build options. Select one from the list. |
| Save | Saves the current options under the name in the Configuration box. |
| Delete | Deletes the selected configuration. |
| Geometry | When checked, the Build button runs the geometry step. |
| Only Rebuild Visible Actors? | When checked, the geometry step uses only the brushes that are visible in the viewports. |
| BSP | When checked, the Build button runs the BSP step. |
| Optimization: Lame, Good, Optimal | The BSP build quality. Optimal gives the fewest cuts and the smallest tree. Keep it on Optimal. |
| Minimize Cuts ... Balance Tree slider | The BSP balance value, 0 to 100. The default is 15. |
| Ignore Portals ... Portals Cut All slider | The portal bias value, 0 to 100. The default is 70. |
| Lighting | When checked, the Build button runs the lighting bake. |
| Format, Dither?, Save as BMP? | Stock lightmap options. The BioShock lighting bake ignores them. |
| Define Paths | When checked, the Build button runs the path build. |
| Only Build Changed | Runs the path build for changed paths only. |
| Report Errors? | When checked, the build shows the map-check window when it finds a problem. |
| Build | Runs every checked step in order. |

**Stats page.** Shows the brush count, the zone count, the BSP polygon and node counts, the
tree ratio and depth, and the light count. Click Refresh to update the values.

Leave Optimization on Optimal. The three levels date from much slower computers. On a
current computer an Optimal build of a large retail map takes seconds.

## Open a map

Use **File > Open** or choose a recent file. An ordinary working map
opens directly. For a game map or an older project with embedded
packages, choose a new `.unr` file when prompted. Use a folder outside
the game installation and keep the entire path under 200 characters.
The editor converts or migrates the level, then opens the new file.
Cancel the picker to stay on the current document. Save any changed
packages named in an error before trying again.

You can also pass a file on the command line from the SDK's `System`
folder. A game map needs its original input name.

```
UnrealEd.exe "C:\Games\BioShock\Content\Maps\0-Lighthouse.bsm" -working="D:\My Levels\Harbor.unr"
UnrealEd.exe "D:\My Levels\Harbor.unr"
```

Omit `-working` to let the editor create a new file in the SDK's `Maps`
folder. It adds `-Working` to the original name and a number if needed.
For an ordinary working file, omit `-working`. Use the opened working
file for subsequent edits. See [Working with Retail Maps](07-Working-with-Retail-Maps.md).

## Save a map

1. Click File > Save As...
2. Select a folder outside the game's install.
3. Type a name for the working map with the extension `.unr`. Use File > Bake for game output.
4. Click Save.

For a project map, use **File > Open**, select the `.bsproject` and
choose a working map. New maps, conversions and **Save As** keep the
active project. Save your working copies in one of the project's map
folders so you can select them in **Choose a map**. The
[project search paths](../07-Mod-Development/02-Mod-Projects.md#share-content-between-maps)
apply to the map, browser previews, Play Map and bakes.

To change projects, open another `.bsproject`. To work without project
packages, choose **File > Open standalone map**. Save your changes when
prompted. UnrealEd restarts when you switch projects or enter or leave
standalone mode.

The BioShock editor removes brush clip markers and polygon markers before it writes the file.

Working maps keep unfinished static mesh actors. A 2007 bake omits a
static mesh actor or ordinary mover that has no mesh and reports it in
the log. Assign the mesh before baking. A ScriptableMover can move its
attachments without a mesh of its own.

**CAUTION:** Never save into the game's `Content\Maps` folder. The game does not run a
saved map. A saved map with a retail file name replaces a level of the game.

## Bake a map

The bake writes a playable copy. It uses the level label you set in
Level Properties. If you leave the label empty, the baked copy takes
its name from the output file. The working map keeps its original label.

The baker reads the saved content packages and game settings, prepares
spawners, selects animation groups and registers effects, sounds and
other objects the game needs. It writes lighting bounds and marks the
output as a cooked map. Save changes to any referenced packages before
baking. Run the level builds your edits need separately.

### Bake for mod

You can send the open map straight to a
[mod project](../07-Mod-Development/01-Your-First-Mod.md#pack-your-first-map).

1. Save a `.bsproject` in SDK Manager for the same edition as the editor.
   Keep it outside the game folder. Save any pending project edits.
2. Build the level and save your working map. Choose **File > Bake for mod**.
3. Keep the active project, or browse to a project for a standalone map.
   To change projects, open the destination `.bsproject` and choose the working copy there.
   Enter the in-game map name without `.bsm`. Use letters, digits, hyphens
   and underscores. A retail name creates a
   **Retail map replacement**. A new name creates a **New baked map**.
4. For BioShock 2007, leave **Externalize textures** checked to use the
   verified retail catalog. The SDK checks the Mod Manager backup when
   there is one. It ignores the ordinary Bake dialog's source catalog.
   If the backup fails verification, repair it in Mod Manager.
   On Legacy, **Stream new textures** starts off. Check it to put the
   large mips of new streamable textures in a separate level file. The
   SDK checks the original Steam catalog or its verified backup.
5. Click **Bake**. Check the result and read the editor log for warnings.
   Reopen the project in SDK Manager and check the map under **Components**.
   The editor includes the English `_int.bsm` companion when needed. A bake
   with no new texture records leaves **Baked catalog** empty. Click **Build**.

Mod projects support English voice companions. If a map already uses a
[custom companion](../07-Mod-Development/03-Maps-and-Campaigns.md#add-a-baked-map),
choose which version to keep before switching to the generated voices.

Each bake uses a new folder under `Bakes\<game target>` beside the project.
Baking to the same map name updates the existing component and keeps its
group and launch options. A failed bake leaves the previous component
in place. Older folders may be large. Before deleting one, check that
no project still uses it. Keep the paths short and avoid `=` and `%` in
the project and catalog paths.

### Bake procedure

1. Run the build steps that your changes need. See "Which build step you must run".
2. Save any edited content packages. Click File > Bake...
3. Set the fields in the Bake Map dialog. See the table below.
4. Click Bake.
5. Read `System\Editor.log`. See "Read the log after a bake".

### The Bake Map dialog

The editor writes a temporary copy with your latest level edits. UCC
opens it in a separate process, uses the matching edition's packages
and checks the results. The original file, unsaved state and undo history
stay with the editor. Save referenced packages first. The worker can only
read their saved contents.

If the Sir Prize sign appears black in **Legacy Edition**, run
**Build > Rebuild Lighting Only** in the updated editor, save the map
and bake it again. The lighting build selects which lights affect each
mesh. Baking alone keeps the saved selection.

If only the floor stays blurry up close on a converted Legacy map,
bake the saved map again. The baker reconnects BSP surface groups to
streamed textures. Deploy the new map and matching voice files together.

| Field | What to enter |
| --- | --- |
| Output .bsm | The final filename in a writable staging folder. Keep the path shorter than 190 characters. |
| Voices | Use `int` for English. In Legacy, list installed language codes such as `int,fra` for English and French. |
| Externalize streamable textures | Check this for a level texture file and a catalog. Legacy calls this **Stream new textures**. |
| Source Catalog.bdc | The clean catalog for your edition. You can also select a verified backup. |
| Keep DynamicBulkFileTextures.blk entries | In 2007, reuse matching pixels in the installed dynamic file. Legacy checks its own shared chunks automatically. |

### The level name rule

The output filename sets the deployment name. To deploy as
`1-Welcome.bsm`, use that name in the staging folder too. The texture
keys and companion names follow it. Changing the filename after baking
can break those lookups. If the original level has a gameplay label,
its scripts and effects still use that label.

To check which sound responses the level can use, open **View > Audio
Manager** and validate with the intended output name. A template can
add speech or ambience from another level while keeping your own label.
See [Sound and Music](../03-Art-and-Audio/06-Sound-and-Music.md).

For [persistent travel](../07-Mod-Development/03-Maps-and-Campaigns.md#persistent-travel-and-level-labels),
match `LevelInfo.Label` to the filename without `.bsm`, including punctuation.
Leave it at `None` to let the bake do this. A mismatch can reset the room
on return.

### Externalized bakes

For a level named Pier, keep these files together.

| File | Contents |
| --- | --- |
| `Pier.bsm` | The game level and its inline content. |
| `Pier_int.bsm` | English voices, when used. Other languages have their own suffix. |
| `PierLevel.blk` | The new external texture data, when needed. |
| `Catalog.bdc` | A checked catalog for this level. With no new records this is a copy of the clean catalog. |
| `Pier.bsm.sdk-bake` | Local record of the generated files. Keep it in staging. It does not go in the game. |

Legacy leaves changes to stock textures inline. A project asset that
conflicts with a startup package needs its own name and updated references.

### Bake several maps for the same install

Give each externalized bake its own staging folder. Use
[File > Bake for mod](#bake-for-mod) for each component of the same
project. The mod tools combine the texture records at installation.
Copying a second standalone catalog over a first one loses the first
level's additions. A previous bake's merged catalog cannot serve as the
clean source for a new bake.

### The console command

The Bake Map dialog runs one editor console command. You can type the command yourself in
the command box at the bottom of the BioShock editor window.

```
MAP SAVE FILE="C:\Staging\MyMap.bsm" BAKE=1
MAP SAVE FILE="C:\Staging\MyMap.bsm" BAKE=1 BLK=1 LEVELNAME="MyMap" CATALOG="C:\Games\BioShock\Content\BulkContent\Catalog.bdc" REUSEDYNAMIC=1
```

| Argument | Meaning |
| --- | --- |
| `FILE=` | The output path. |
| `BAKE=1` | Bake instead of save. |
| `BLK=1` | Externalize textures. |
| `LEVELNAME=` | Optional. Must match the output filename without the extension. |
| `LANGUAGES=` | Voice language codes separated by commas. Defaults to `int`. |
| `CATALOG=` | The source catalog. |
| `REUSEDYNAMIC=1` | Keep the shared dynamic texture entries. `0` rewrites them. |

The related build commands:

| Command | Same as |
| --- | --- |
| `LIGHT BIOBAKE` | Build > Rebuild Lighting Only |
| `PATHS DEFINE` | Build > Rebuild AI Paths |
| `MAP REBUILD` | The geometry step of Build > Rebuild Geometry Only |

### Read the log after a bake

The BioShock editor writes `System\Editor.log`. Open it after a bake.

1. Search for lines that start with `Bake:`. Each line reports one bake step.
2. Search for `Bake: WARNING`. Each warning names a problem in the map.
3. Confirm that this run logged `Content bake: wrote` for the expected map. A failed run can leave an earlier output in place.

One warning that every mapper can see:

```
Bake: WARNING: 12 reachspecs, none with size-class bits: the path network was built by an older editor. Run Build > Rebuild AI Paths, or no AI will find paths in the game.
```

Run Build > Rebuild AI Paths and bake again.

Other warnings concern the spawning system. See [Spawning AI](../05-Gameplay-Systems/04-Spawning-AI.md) and the
documents that follow it.

## Deploy a baked map

Use Mod Manager to install the map and its texture
data together. You can enable several maps in one profile.

1. Use [Bake for mod](#bake-for-mod) or
   [add an existing bake](../07-Mod-Development/03-Maps-and-Campaigns.md#add-a-baked-map) to a project.
2. In SDK Manager, open the project and click **Build**. Find the `.bsmod`
   path on **Build results**.
3. [Test the archive](../07-Mod-Development/09-Testing-with-Mod-Manager.md#test-the-archive) in Mod Manager.
   Add the archive, enable the mod and click **Apply mods**. Select the mod
   and click **Play map**. Share the archive with
   [installation instructions for players](../07-Mod-Development/10-Publishing-Updates.md#where-to-send-players).

### Manual deployment for BioShock 2007

For a separate test install without Mod Manager, use the
steps below. Use a new map name. To replace a retail map, follow the
[backup steps for a retail level](07-Working-with-Retail-Maps.md#bake-a-retail-map-into-its-own-slot)
first.

**CAUTION:** Do not copy a bake or a merged catalog over files managed
by Mod Manager. Applying a profile can discard those manual changes.

1. Back up `<game>\Content\BulkContent\Catalog.bdc`. Copy it to a safe folder.
2. Copy `<Output>.bsm` and its `<Output>_int.bsm` companion, if present, to `<game>\Content\Maps\`.
3. For an externalized bake, copy `<LevelName>Level.blk` to `<game>\Content\BulkContent\`.
4. For an externalized bake, copy the merged `Catalog.bdc` to `<game>\Content\BulkContent\`.
   Replace the original.
5. Open a command prompt in `<game>\Builds\Release\`.
6. Start the game on the map:

   ```
   Bioshock.exe MyMap.bsm -nointro
   ```

The game resolves its configuration and content relative to `Builds\Release`. Start the game
from that folder.

**CAUTION:** Files in the game's install can be read-only. Clear the read-only attribute on
`Content\Maps` and `Content\BulkContent` before you copy.

**CAUTION:** Keep the original `Catalog.bdc`. Restore it to return the game to its original state.

## Play Map

Play Map bakes the open map into the game's install and starts the game. Use it for quick
tests. It is available as Build > Play Level, as Ctrl+P, and as the toolbar button.

### Configure Play Map

1. Open `System\UnrealEd.ini`.
2. Find the `[Play]` section. Add it if it does not exist.
3. Set the values:

   ```ini
   [Play]
   GameDir=C:\Games\BioShock
   MapName=EdPlay
   Args=-nointro
   ```

| Key | Meaning |
| --- | --- |
| `GameDir` | Required. For 2007, choose the game folder containing `Builds\Release\Bioshock.exe`. For Legacy, use a disposable copy containing `Build\Final\BioshockHD.exe`. |
| `MapName` | The file name of the quick-play map, without the extension. The default is `EdPlay`. |
| `Args` | Extra arguments for the game. The default is `-nointro`. |

Reserve `EdPlay` for testing. A successful bake can replace files in that
slot. Keep your working level and any delivery you want to share elsewhere.

### Play a project build

If the editor title shows a project and build ID, **Ctrl+P** uses that
[prepared build](../07-Mod-Development/02-Mod-Projects.md#build-for-editor).
Check `GameDir` first. Back up your saves and use a separate test save.
Close the game and Mod Manager. If another mod set is installed there,
restore originals in Mod Manager before testing.

1. Save changes, build geometry, lighting and paths as needed, and check
   the map. When the project declares several maps, match the working
   filename to the desired game map name. The other declared bakes and
   companions must be available. With a single map, Play Map uses its
   declared name. With no map component, it uses `MapName`. Declare maps
   before testing [added effects](../07-Mod-Development/04-Script-Packages.md#add-effect-responses).
2. Choose **Build > Play Level** and confirm the game folder. The editor
   bakes the open map privately with English voice data. A map's `args`
   field takes precedence over `[Play] Args`. Use only the
   [supported launch switches](../07-Mod-Development/03-Maps-and-Campaigns.md#choose-how-to-start).
3. Mod Manager checks the ordered archives, script packages and gameplay
   configuration against the loaded build before installing anything.
   It applies a private mod set and launches this map. Windows settings
   and saves for the game are still shared. For mods or dependencies
   requiring BSSE, player settings, mod settings or Flash panels, use
   [Mod Manager](../07-Mod-Development/09-Testing-with-Mod-Manager.md#test-the-archive)
   to test the archive.
4. Exit the game and allow Mod Manager to restore the original files.
   Review any save warning. Keep the player and its backup files intact.
   If interrupted, close the game and retry Play Map. An interrupted
   project session restores first. Run Play Map again to launch it.

If files or group choices changed, use **File > Build Project Scripts and
Restart** and repeat the bake. If SDK Manager already built the changes,
choose **File > Reload Project**. Closing the editor after launch does
not stop the separate player process.

### What Play Map does

For standalone maps and projects with only search paths, Play Map
checks the launch settings, then bakes an inline copy to the
configured map slot. It also writes the voice companion for the selected
language when needed. The game starts only after a successful bake.
`EdPlay` is the reusable scratch slot. For another name, choose an
unused slot so an existing game level is safe.

The editor stays open. Play Map does not run any build steps. Run the
geometry, lighting and path builds your changes need first.

### If Windows requires administrator approval

For a direct launch without a prepared build, start UnrealEd normally. If Windows reports error 740 after the bake,
Play Level shows the game path and arguments. Check both and continue
only if you trust the executable and installed mods. **Yes** asks
Windows to start just the game as administrator. **No** or cancelling
Windows approval leaves the bake on disk and records the cancellation
in the editor log. The editor keeps its permissions. Running the editor
as administrator can prevent [edctl](../09-Automation/01-Automation-with-edctl.md)
from connecting.

### Play Map messages

| Message | Cause |
| --- | --- |
| `Play Map: set [Play] GameDir=<BioShock install root> in UnrealEd.ini first` | `GameDir` is empty or missing. |
| `Play Map: game executable not found: ...` | `GameDir` is not the install root. |
| `Play Map: choose an unused short map name or use the EdPlay scratch slot.` | The output path is too long or a file already uses that name. Try `EdPlay` and a shorter game folder. |
| `Play Map: bake did not produce ...` | The bake failed. Run File > Bake on the same map and read the log. A read-only `Content\Maps` folder also causes this. |
| `Play Map: could not start ...` | Windows refused to start the game. Check the path and the permissions. |

## File size

An inline bake of a small map is tens of megabytes. An externalized bake is smaller because
the texture data moves into the `.blk`. Retail maps are externalized. A character or
animation package embeds all of its skins, so a map with characters grows by the size of
those packages.

## Working folder layout

Keep three folders apart:

| Folder | Contents |
| --- | --- |
| Working folder | Saved maps. Your master copies. |
| Staging folder | Baked maps, `.blk` files and merged catalogs. |
| `<game>\Content\Maps` | Deployed baked maps only. |

Saved maps are `.unr` files and baked maps are `.bsm` files. Keep them in separate folders anyway.

## Related documents

- [Setup](../01-Getting-Started/02-Setup.md)
- [Lighting](../03-Art-and-Audio/04-Lighting.md)
- [AI Paths](../05-Gameplay-Systems/03-AI-Paths.md)
- [Working with Retail Maps](07-Working-with-Retail-Maps.md)
- [Troubleshooting](../10-Reference/01-Troubleshooting.md)
- [Keyboard and Mouse Reference](../10-Reference/03-Keyboard-and-Mouse-Reference.md)

---

[Previous · Doors](05-Doors.md) | [Level Design](README.md) | [SDK Guide](../README.md) | [Next · Working with Retail Maps](07-Working-with-Retail-Maps.md)
