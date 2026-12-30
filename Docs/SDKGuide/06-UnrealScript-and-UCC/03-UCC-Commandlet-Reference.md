# UCC Commandlet Reference

[SDK Guide](../README.md) / [UnrealScript and UCC](README.md)

This document lists the `UCC.exe` commandlets that the SDK supports, with the syntax
and the output of each. Read it when you need to run one of them by hand.

## Before you start

- You know what `UCC.exe` is and how to run it from `System\`. See
  [UCC and Script Packages](01-UCC-and-Script-Packages.md).
- The SDK Manager's setup has run. See [Setup](../01-Getting-Started/02-Setup.md).

## The general form

```
ucc <commandlet> <parameters>
```

- Run UCC with `System\` as the working directory. Paths are relative to `System\`.
- Every run writes `System\UCC.log`. `make` also copies its console text to
  `System\StdOut.log`.
- A run ends with `Success - N error(s), M warning(s)` or `Failure - N error(s), M warning(s)`.
  The exit code is 0 on success and 1 on failure.
- A commandlet that stops on a fatal error prints the message, a `History:` line and
  `Exiting due to error`.

**NOTE:** `ucc help` lists more commandlets than this document. The others are stock engine
tools that the SDK does not support. Some of them write into `System\`. Do not use them.

## help

```
ucc help
ucc help <commandlet>
```

`ucc help` prints the SDK's build label and the list of commandlets. `ucc help <commandlet>`
prints the syntax and the parameters of one commandlet, for example `ucc help make` or
`ucc help batchexport`. A name that is not a commandlet prints `Commandlet <name> not found`.

## BioCheckPackage

Run this read-only diagnostic with a path to a package.

```
ucc BioCheckPackage "C:\Games\BioShock\Builds\Release\Engine.U"
```

The 2007 SDK expects BioShock packages at version `141/56`. A package at
`142/56` belongs to Remastered or Legacy Edition. Keep it outside the 2007 SDK.
If the versions match, UCC reads the package tables and compares the bytes
returned by the package loader and the texture streaming reader. The
`BioCheckPackage OK` line reports the version, flags, compression, imports,
exports and uncompressed size. The exit code is 0 for a match and 1 for
failure. This check skips object creation and script execution.

## make

```
ucc make [-silentbuild]
```

Compiles every package in the `EditPackages` list that has no `.u` file. See
[UCC and Script Packages](01-UCC-and-Script-Packages.md) for the full description. The
output is one heading per package, then `Analyzing...`, `Parsing <Class>`, `Compiling <Class>`
and `Importing Defaults for <Class>` for each compiled class, then the trailer. `-silentbuild`
leaves out the `Parsing` and `Compiling` lines.

## batchexport

```
ucc batchexport <package> <Class> <ext> <folder>
```

Writes every object of the given class in a package to one file each. `<Class>` is the class
of the objects, `<ext>` the file extension, `<folder>` the output folder. The folder is
created when it does not exist. Write the folder with backslashes.

| Command | Result |
| --- | --- |
| `ucc batchexport Engine.u Class uc C:\Export\Engine` | One `.uc` file per class of `Engine.u`: `Actor.uc`, `Light.uc`, and so on. |
| `ucc batchexport ShockGame.U Class uc C:\Export\ShockGame` | One `.uc` file per class of one of the game's packages. Each file holds the class's UnrealScript source with the comments removed and a `defaultproperties` block made from the class's defaults. |
| `ucc batchexport Engine.u Texture bmp C:\Export\EngineTex` | One `.bmp` file per texture of `Engine.u`. |

The output for a class export:

```
Loading package Engine.u...
Exported Class Engine.Engine to C:\Export\Engine\Engine.uc
Exported Class Engine.Actor to C:\Export\Engine\Actor.uc
...
Success - 0 error(s), 0 warning(s)
```

Use the class export to read what a class of the game does before you extend it. The SDK
Manager runs this export for every game package at setup, into `<SDK folder>\<Package>\Classes\`,
where `ucc make` compiles from; see *Compile a game package from its sources* in
[UCC and Script Packages](01-UCC-and-Script-Packages.md).

## analyzecontent

```
ucc analyzecontent <map>
```

Prints the texture and static mesh statistics of a map: the number of textures per format
with their video memory, and the number of meshes with their triangle counts.

```
ucc analyzecontent ..\Maps\DepartmentStore.unr
```

```
Texture Stats

   24  RGBA textures consuming         167 KByte in video memory
   23  PAL8 textures consuming         456 KByte in video memory
  804  DXT1 textures consuming      101463 KByte in video memory
   66  DXT3 textures consuming       12273 KByte in video memory
   70  DXT5 textures consuming       13821 KByte in video memory

 1020 total textures consuming      128181 KByte in video memory


StaticMesh Stats

  224 static meshes with a total of  33120 triangles
  147 average triangles per mesh
    1 average sections per mesh
```

## editor.LoadPackage

```
ucc editor.LoadPackage <file> [<file> ...]
```

Loads each package and reports the result. Use it to test that a package you compiled or
saved loads outside the BioShock editor.

```
ucc editor.LoadPackage MyMod.u
```

```
Loading MyMod.u
Success - 0 error(s), 0 warning(s)
```

## editor.ClassFlag

```
ucc editor.ClassFlag <file> [<file> ...]
```

Prints one line per class in each package, with the class's flags. Use it to check that a
class of yours is placeable.

```
ucc editor.ClassFlag MyMod.u
```

```
MyLight   : CLASS_Config,CLASS_Placeable,CLASS_NoCacheExport
MyPistol  : CLASS_Config,CLASS_Localized,CLASS_NoCacheExport
MyTextures:
Success - 0 error(s), 0 warning(s)
```

## editor.BioFxExtract

```
ucc editor.BioFxExtract <maps folder> <output folder> [<map.bsm> ...]
```

The SDK Manager runs this command during **Extract effects database**. It reads
the installed game's script packages and gameplay maps, then writes four files
in `System\`.

| File | Contents |
| --- | --- |
| `SoundEffects.ini` | Ordered sound response list and response settings |
| `SoundDefs.ini` | Sound specifications, including repeated sound entries |
| `VisualEffects.ini` | Ordered visual response list, response settings and specifications |
| `ModEffects.ini` | Ordered modifier response list, response settings and specifications |

The order of the `EventResponse=` lines in each subsystem section matters.
When a response names a specification absent from the selected maps,
the command keeps the reference and adds a `; Missing` comment. Check for
a matching definition before enabling that response. For example, in both
editions the `[SlidingBrokenDoorsSparks]` section in `VisualEffects.ini`
contains a response. The visual specification it requests has the same
name, and none of the shipped gameplay maps contains that specification.

Setup names the gameplay maps explicitly. Without map names, the command
scans the folder and skips Entry, EdPlay and localized voice companions.
To inspect a subset, use a separate output folder so you keep the complete
setup files. For example, from the 2007 workspace's `System\` folder, run

```
ucc editor.BioFxExtract C:\Games\BioShock\Content\Maps C:\Work\Effects 1-Welcome.bsm 1-Medical.bsm
```

The log shows one `BioFxExtract: map N/M <file>` line per map and a summary
for each subsystem. A conflict names both maps. The command stops before
writing the files if it cannot recover the response list or if two maps give
different definitions for the same object.

## editor.BioDecookLibrary

```
ucc editor.BioDecookLibrary - <maps folder> <output folder> [<map.bsm> ...]
ucc editor.BioDecookLibrary --level <game map.bsm> <new working copy.unr> [-project=file.bsproject]
ucc editor.BioDecookLibrary --migrate <older map.unr> <new working copy.unr> [-project=file.bsproject]
ucc editor.BioDecookLibrary --validate <library folder> <manifest>
ucc editor.BioDecookLibrary --write-manifest <library folder> <manifest>
```

The commandlet behind the content library. The SDK Manager runs it for you in the steps
"Decook content library" and "Validate content library". The manual forms exist to repeat one
step:

| Form | What it does |
| --- | --- |
| `ucc editor.BioDecookLibrary - C:\Games\BioShock\Content\Maps ..\Content 1-Welcome.bsm` | Reads one map and writes its shared content into `..\Content`. The first parameter `-` stands for no map list file. The SDK Manager runs one such command per map. |
| `ucc editor.BioDecookLibrary --validate ..\Content ..\Manifests\library_manifest.txt` | Compares the content library with the description that ships with the SDK. Prints one `BioDecookLibrary: validate N/M <package>` line per package and ends with `BioDecookLibrary: validate N packages, N failures`. |
| `ucc editor.BioDecookLibrary --write-manifest ..\Content <file>` | Writes a description of your content library to the given file. |

`BulkContentPath` in `System\BioShockSDK.ini` must be set. Without parameters, the commandlet
prints its usage lines and stops.

### Convert a game map to a working copy

Run setup first. From the matching edition's `System` folder, give UCC
the original main map and a new filename in an existing project folder.
Keep the project outside the game. For example, for BioShock 2007, run

~~~powershell
.\UCC.exe editor.BioDecookLibrary --level "C:\Games\BioShock\Content\Maps\1-Welcome.bsm" "C:\Work\Welcome.unr"
~~~

For Steam Legacy Edition, use the Legacy workspace and the main file under
`ContentBaked\pc\Maps`. Keep the original map name and leave its English
voice companion beside it. A file ending in `_int.bsm` holds voices and
cannot be opened as the level. UCC needs the original name to find the
companion and the map's texture data.

Look for `Level: wrote` and a successful exit. UCC refuses to overwrite
an existing working copy. If it reports missing content or different
pixels, check the edition, package search paths and installed library.
Keep any modified packages safe before repairing the library.

Open the resulting `.unr` directly in UnrealEd. You can rename and save
it again without repeating conversion. Keep the same content library
available. The working copy keeps the level's gameplay label, actor and
script links and existing build data. Conversion does not rebuild paths,
lighting or collision. It does not install a playable map.

### Bring forward an older working map

If a working map saved by an earlier SDK contains embedded packages,
run the command below from the matching edition's System folder. Choose
a new output name and keep the original until you have checked the copy.

~~~powershell
.\UCC.exe editor.BioDecookLibrary --migrate "C:\Work\OldMap.unr" "C:\Work\MyMap.unr"
~~~

For `--level` and `--migrate`, append `"-project=C:\Work\Harbor.bsproject"`
to use the project's package folders, prepared scripts and configuration.
For a [prepared project](../07-Mod-Development/02-Mod-Projects.md#build-for-editor)
run **Build for Editor** first. Migration preserves embedded data
and needs any external packages the map references. It never requires the original game map.
If the working file already uses ordinary references, the command reports
that you can use it directly and creates no copy.

Private content stays with the new working map. Open that copy, inspect
your animations and events, then use the bake command below. An older
map may contain only the clips it used. A same-named project package
cannot add missing clips to an embedded rig. See [keeping older edits](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md#keep-older-map-edits).
If two incompatible versions claim the same name, keep a single definition
or rename one package and update its references before trying again.

## editor.BioContentBake

~~~powershell
.\UCC.exe editor.BioContentBake "C:\Work\Welcome.unr" "C:\Work\Bake\1-Welcome.bsm"
~~~

Run this command from the edition's `System` folder after setup. Use a
working map from **File > New** or [convert a game map](#convert-a-game-map-to-a-working-copy)
first. Save your map and its project packages before starting UCC. The
command reads files on disk and cannot see unsaved changes in UnrealEd.
To use [project packages](../07-Mod-Development/02-Mod-Projects.md#share-content-between-maps),
pass the project file explicitly. Quote the entire option for paths
with spaces. Without `-project`, UCC uses the edition's SDK paths.

```powershell
.\UCC.exe editor.BioContentBake "C:\Work\Harbor\Maps\Pier.unr" "C:\Work\Bake\Pier.bsm" "-project=C:\Work\Harbor\Harbor.bsproject"
```

For a prepared project, the command verifies and loads that edition's
current build before opening the map. Use `--check-editor-build` in
[SDK Manager](../07-Mod-Development/02-Mod-Projects.md#build-from-powershell)
to diagnose missing or stale inputs. Rebuild after changing scripts,
configuration, dependencies or map identities. Keep the build selected
until the worker finishes.

Choose an existing output folder outside the game. The second filename
is the deployment name. The baker uses it as the gameplay label only if
the map has no label. It leaves the working file unchanged.

At startup the game loads script packages that also contain meshes,
materials, sounds and other objects. A map can refer to these objects
without carrying its own copies. If a project object conflicts with one
of them, the log identifies the package and the caller. Give the project
object its own name and update its references, or restore the matching
package. Keep the SDK scripts and the target installation in sync.

The baker selects effects for this map from the edition's
[effect definitions](#editorbiofxextract) or the project's
[configured files](../07-Mod-Development/11-Project-Format-Reference.md#project-configuration). A response can depend on the
gameplay label, a class used by the level or a placed static mesh. If an
active response names a missing specification, the log identifies the
response, definition and INI file. Supply that definition or correct the
request before baking again. For a missing inline sound, check the sound
package on the search path. Streaming sounds still need the game's banks.

Check the exit code and look for `Content bake: wrote` in the log. Review
the warnings before testing the map. The command checks the output's
package tables before replacing an existing file. If Windows reports
an access error, close any program using the old file and retry.

### Stream map textures

By default the baker writes new pixels inside the map. Use a separate
output directory for each level when baking external texture data.

~~~powershell
.\UCC.exe editor.BioContentBake "C:\Work\Pier.unr" "C:\Work\Pier\Pier.bsm" -bulk
~~~

The command starts from the clean game catalog for this edition. To
use a verified backup, supply the full path as
`"-catalog=C:\Game Backup\BulkContent\Catalog.bdc"`. In 2007, the
baker checks the pixels before reusing shared dynamic records. Add
`-no-dynamic` with `-bulk` to put those pixels in the new level file.
Legacy reuses its original chunks for matching assets. A change to a
stock Legacy texture stays inside the map.

The command checks the staged pixels against their source before
publishing the files. Keep the local `.bsm.sdk-bake` receipt with the
output. The next successful bake uses its checksums to remove obsolete
files that have not been edited. If a bake is interrupted during file
replacement, keep the pending file and staging folder and repeat the
command. Use the mod project workflow to combine levels. Each level
can have its own catalog in its bake directory.

### Include localized voices

For a level with localized sounds, the default bake writes the map and
an English voice companion beside it. For example, `1-Welcome.bsm` needs
`1-Welcome_int.bsm`. Keep the two together. A map with no localized sounds
needs no companion.

To include another installed language in Legacy, list all the languages
you want. For example, this command writes English and French voices.

~~~powershell
.\UCC.exe editor.BioContentBake "C:\Work\Welcome.unr" "C:\Work\Bake\1-Welcome.bsm" -languages=int,fra
~~~

Setup recovers English voices into `Content` and other installed languages
into `Voices` in separate subfolders such as `Voices\fra`. If you keep
those folders elsewhere, add `"-voices=C:\My Project\Voices"`. If a voice
is missing, install the language through the game client and run setup
again. The baker also checks the sound names at the requested positions
in the installed streaming banks. If the check fails, use the response
name and row number in the log to check the sound unit, Windows index
and sample name in `SoundDefs.ini`. A warning about a known original mismatch
keeps the game's existing slot for an inherited response. The baker
rejects a new addition that would play the wrong clip. Use
[Audio Manager](../03-Art-and-Audio/06-Sound-and-Music.md) to review the
response, change your selection and save the working map before retrying.

The map components in the current mod format accept the English companion.
Use the other languages for manual testing. Do not rename a translation to
make it look like English. The command uses existing build data. It does
not rebuild geometry, lighting or paths or install a map into the game.

## editor.BioExportPackage

```
ucc editor.BioExportPackage <package> <folder> [--into <Package>] [--nohosts]
```

Two additional forms export and rebuild a standalone skeletal content
package, including grouped rigs and meshes that share one wrapper. Use UCC and a regenerated content library
from the same edition. Keep the two editions' sources and builds separate.

```
ucc editor.BioExportPackage ..\Content\NewProtectorBouncer.pkg ..\RigSource --content-source
ucc editor.BioExportPackage --build ..\RigSource
```

Export to a new folder. Keep `Package.txt` and the complete `Import`
tree, including the GLB, mesh data, Havok XML, clip and skeleton text,
materials, textures and attachments. Leave the manifest unchanged.
The second command uses that folder, the SDK script packages and the
external material packages named in the manifest to create
`..\RigSource\Built\NewProtectorBouncer.pkg`. Use a source path up to
140 characters. Move earlier builds out first. See
[Rebuild a skeletal package](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md#rebuild-a-skeletal-package-from-editable-files)
for shared actions, material providers and a gate example. See
[Add an action to the Bouncer or hands](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md#add-an-action-to-the-bouncer-or-hands)
for Blender and map setup.

Add `--clip-edits` to the build command to apply an ordered list of
rig, [ragdoll](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md#build-an-articulated-ragdoll), clip and notify edits from `ClipEdits.txt` in the source
folder. This option can be combined with `--mesh-edits` or
`--recook-collision`. See [Keep edits with a rebuilt package](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md#keep-edits-with-a-rebuilt-package).

In both editions, you can force UCC to rebuild the data that selects triangles
for projected effects on the Bouncer. Run the following command in
place of the usual build command.

```
ucc editor.BioExportPackage --build ..\RigSource --recook-collision
```

Keep the complete source folder, including the original `.glb.mesh`.
UCC validates the sources, discards the saved split points and triangle
lists in memory, then regenerates them for every level of detail.
The bone boxes, collision Models and Havok physics shapes stay unchanged.
The hands have no bone boxes and keep empty lists. Leave the option off
for animation edits.

For a Bouncer mesh revision, put the replacement files in
`Edits` beside `Import` and use `--mesh-edits` in place of
`--recook-collision`. See [Edit the Bouncer mesh](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md#edit-the-bouncer-mesh)
for file names and Blender settings. UCC regenerates the affected
geometry and collision before it verifies and publishes the package.
For a new set of hit boxes, bone-attached static meshes or an independent
physics body, copy the exported `.glb.collision` layout to `Edits` as a
`.collision` file. See [Edit hit regions and rigid shapes separately](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md#edit-hit-regions-and-rigid-shapes-separately).

The standard export writes a package's classes and content as source files: `Classes\*.uc` (and
`Classes\<Group>\*.uc` for the classes it embeds), the content under `Import\` (textures,
property files, `.ase` meshes, `.glb` files for the skeletal meshes with their skeletons and
clips, the collision and animation metadata as text, one carved package for the skeletal mesh
bodies) and the generated `<Package>*Content.uc` classes whose `#exec` lines import it all at
`ucc make`. The SDK Manager runs it for you in step 8, *Export retail sources*, once per game
package (see [UCC and Script Packages](01-UCC-and-Script-Packages.md)).

| Form | What it does |
| --- | --- |
| `ucc editor.BioExportPackage ShockGame.U ..\ShockGame` | Exports the game's `ShockGame` package into `..\ShockGame` (the folder `ucc make` compiles from). Give the folder the way `ucc make` will see it from `System\`: the `#exec` lines in the generated classes name their files relative to `System\`. |
| `ucc editor.BioExportPackage ..\Content\FX_tex.pkg ..\FX_tex` | Exports a content-library package the same way. `ucc make FX_tex` (with `FX_tex` in `EditPackages`) then rebuilds the package from those files. |
| `ucc editor.BioExportPackage ..\Content\FX_tex.pkg ..\MyMod --into MyMod` | The same files, but the generated classes import them into the `MyMod` package, so `MyMod.u` carries that content. |
| `--nohosts` | Writes the files only, no `<Package>*Content.uc` classes. |

For 2007, the `.skel` files under `Import\Havok` preserve foot placement,
aim poses and linked bones. Keep each `AimPose` row with its `AimSetup`.
In a `LinkedBones` block, the two counts give the number of `BonePair`
and `LinkedInts` rows, in that order. Each `LinkedInts` row starts with
its own count. Preserve the spelling of pose names, including underscores
before digits. If an older export omitted these records, export the
original into a fresh folder before merging your edits.

For ASE attachments, keep the matching collision and property files
with the mesh. Reimporting an ASE now clears two unused triangle
colors that could vary between builds. Authored vertex colors are unchanged.

For standard export, keep the generated mesh package and any `.hkx` files referenced by the
import commands. A GLB alone cannot rebuild a stock character package.

The run prints one summary line, `BioExportPackage <package> -> <folder>: N classes with text,
N class shells, ...`. Standard export writes over an existing folder, so edit your copies after the export.

**NOTE:** `editor.BioFxExtract`, `editor.BioDecookLibrary` and `editor.BioExportPackage` need every
`EditPackages` package, like the BioShock editor. When one of the game's packages is missing from `System\`, they stop
with `Can't find edit package '<Pkg>'`. See the caution in
[UCC and Script Packages](01-UCC-and-Script-Packages.md).

## Related documents

- [Setup](../01-Getting-Started/02-Setup.md)
- [Troubleshooting](../10-Reference/01-Troubleshooting.md)
- [UCC and Script Packages](01-UCC-and-Script-Packages.md)
- [Importing Assets with UCC](02-Importing-Assets-with-UCC.md)

---

[Previous · Importing Assets with UCC](02-Importing-Assets-with-UCC.md) | [UnrealScript and UCC](README.md) | [SDK Guide](../README.md) | [Next · Your First Mod](../07-Mod-Development/01-Your-First-Mod.md)
