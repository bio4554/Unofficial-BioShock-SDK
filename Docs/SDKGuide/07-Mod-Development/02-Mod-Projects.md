# Mod Projects

[SDK Guide](../README.md) / [Mod Development](README.md)

A project records which files to build for one edition and how players
will see the mod in Library. Keep the project and its inputs together
so you can rebuild after a change. See [From project to play](README.md#from-project-to-play)
for the steps between editing a file and seeing the result in game.

In SDK Manager, select the game, open **Mod projects** and choose **New**.
Fill in **Details**, then **Save** the project before adding files.
Use **Open...** to return to it. Saving records your choices. **Build**
also reads the inputs and creates the player archive.

## Keep the inputs together

A small project can start with just a `.bsproject` and one file. For a
larger mod, give each kind of input a folder. For example, Harbor might
look like this after a bake and a build.

```text
Harbor\
  Harbor.bsproject
  Maps\Pier.unr
  Maps\Harbor.unr
  Content\NewProtectorBouncer.pkg
  Source\HarborCode\Classes\HarborRules.uc
  Menu\legacy-mouse.json
  Menu\legacy-controller.json
  Bakes\bioshock-legacy\...
  Build\bioshock-legacy\myname.harbor-1.0.0.bsmod
```

`Maps`, `Menu` and `Source` are names you choose. Adding files to a folder
doesn't add them to the project. **Bake for mod** writes to `Bakes` and
updates the project. Keep each bake folder the project points to,
including its local `.sdk-bake` receipt. SDK Manager uses it to detect
changes to a generated voice companion. The receipt stays out of the mod.
`Build` holds generated archives and any validated script builds.

For two editions, keep separate project files and bakes. Share only
sources that work with both. The target controls which game files,
compiler and original hashes the build uses.

## Share content between maps

In UnrealEd, choose **File > Open** and select `Harbor.bsproject`.
In **Choose a map**, select `Maps\Pier.unr` and click **Open**, or
double-click the row. Paths are relative to the project, so you can
distinguish two maps named `Pier.unr`. Cancel leaves your current map
and unsaved edits in place.

By default, the list includes working maps in the project folder and
its `Maps` folder. For a first map, save a new `.unr` in one of those
folders. For nested maps, extra art folders and compiled actor packages,
set [editorSearchPaths](11-Project-Format-Reference.md#editor-search-paths).
Choose the project for the edition you are editing.

The selected project stays active for **File > New**, **Open**, **Save As**
and bakes. To switch, open another `.bsproject` or choose **File > Open
standalone map** and pick a working map. Save changes when prompted.
UnrealEd restarts to load the selected packages in a fresh process.
Starting UnrealEd with just a `.unr` opens it standalone.

With the default paths, put complete `.pkg` files in your project's `Content`
folder. A map's external references use that folder first, then
the edition's SDK library. Keep the package filename, group paths
and object classes that your maps reference. A project package replaces
the whole package. The editor cannot fill individual missing objects
from a second copy or replace assets supplied by startup scripts.
You can use this layout for [skeletal meshes](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md#add-an-action-to-the-bouncer-or-hands),
ordinary textures, materials and static meshes.

For example, `Pier.unr` and `Harbor.unr` can both use
`Content\NewProtectorBouncer.pkg`. Close the editor before replacing
the file. Reopen the project and choose either map to see the revision.
The maps keep their external references. You can move the project package
aside to restore the library version if it supplies all the objects you use.
Rebuild affected level data and bake **each** map for players.
A bake includes the assets that map needs. Keep your sources and
working maps together for editing.

## Build for Editor

Use this workflow when a map depends on edits to game classes, a new
script package or project-specific configuration. A project with only
search paths still opens directly.

1. Save your project outside the SDK and game. Add the
   [script components](04-Script-Packages.md#build-scripts-outside-the-sdk) or
   gameplay INI changes. If the mod supplies a level, declare its map
   component and final filename now. You can enter the planned path in
   JSON before the first bake. Keep the working map in the project.
2. In **Mod projects**, choose **Build for Editor**. SDK Manager checks
   the originals, compiles in a private folder and merges the changes
   with your [selected dependencies](11-Project-Format-Reference.md#editor-build-settings).
   You can do this before the map is ready. The game and installed mod
   set stay unchanged.
3. In UnrealEd choose **File > Open**, select the project, then the map.
   Check the project name and build ID in the title bar. Find the
   edited class in the actor browser. Try changing an editable property,
   save the working map and reopen it through the
   same project to check the value.
4. After editing scripts or configuration, save your sources and map.
   Choose **File > Build Project Scripts and Restart**. If you already
   built in SDK Manager, choose **File > Reload Project**. Save changed
   packages when prompted. Cancelling leaves the current session open.
5. Rebuild the level data your edits affect. Test with [Play Map](../02-Level-Design/06-Build-Save-Bake-and-Play.md#play-a-project-build).
   For delivery, use **File > Bake for mod**, reopen the project in SDK
   Manager and choose **Build**. Test the resulting archive with its
   required mods in Mod Manager.

A successful editor build selects a new folder under
`Build\<target>\Editor\<project name>`. Keep the entire folder together,
including the private Play Map files. A failed build leaves the previous
folder intact. If sources, defaults, dependencies, order, groups, pins or
map names change, rebuild and reload. Changing a map's kind or group also
requires a rebuild. Baking to another folder with the same map identity
keeps the current script selection. Close the editor before removing old
builds. To move a project, take the project file and its relative inputs
and run **Build for Editor** again.

Distribute the final `.bsmod` only. Its script changes come from the
validated build. The project settings and dependency archives stay local.
List required mods in [Rules](08-Dependencies-and-Groups.md#set-load-order-and-groups)
so players can reproduce the intended combination.

### Try a portable class

Create a writable folder named `Pier`. Save this as `2007.bsproject`.
For Legacy, make a copy named `legacy.bsproject` and change `target` to
`bioshock-legacy`. The two projects can share this source.

```json
{
  "projectVersion": 1,
  "target": "bioshock-2007",
  "id": "sample.pier",
  "name": "Pier Marker",
  "author": "Harbor team",
  "editorPackageOverrides": {},
  "components": [
    { "kind": "packageChange", "source": "Source/ShockGame", "compile": ["HarborMarker"] }
  ]
}
```

Save the following as `Source\ShockGame\Classes\HarborMarker.uc`.

```uc
class HarborMarker extends Actor placeable;

var() int PierNumber;

defaultproperties
{
    PierNumber=7
}
```

Choose **Build for Editor**. Save a new working map as `Maps\Pier.unr`
if you don't have one. Open the project, choose that map and find
`HarborMarker` under `ShockGame`. Place one and open its properties.
Change `PierNumber` from 7 to 12 and save. After reopening the project,
check that the placed marker still reads 12. This example adds a class
and a property. It has no visible game behavior by itself.

## Choose an ID and version

Use 3 to 64 characters for the ID. Use lower-case letters `a` to `z`,
digits, hyphens and at least one dot. Start and end with a letter or digit.
Keep the same ID when you update the mod. Give a separate mod a different
ID, even if it changes the same level.

Use three numbers for the version, such as `1.0.1` for your first fix.
You can add a **Description**, **Website** and a **Preview** image
(PNG or JPEG, up to 2 MiB). Library uses the preview as the cover.
Choose a clear image that also works as a small thumbnail.

## Describe your mod for Library

On **Details**, choose **Mod type** beside **Preview**. This helps
players find your mod and tells them how to start. It grants no
permissions and leaves dependencies and conflict rules unchanged.

| Mod type | When to choose it |
| --- | --- |
| **Playable** | Your mod is a level, campaign or conversion. Choose [How to start](03-Maps-and-Campaigns.md#choose-how-to-start) after adding its maps. |
| **Game modification** | Players start BioShock normally to use a gameplay, graphics or sound change. |
| **Utility** | Another mod or a combination needs your content. Players can find it in **Manage mods** and under **Show utilities** when creating a set. |
| **Unspecified** | Leave the choice to the player. Mod Manager asks how to play when it finds a level, even a single one. |

Earlier SDK Managers cannot open a project with Library settings.
When adding them to an existing project, **Save a copy** puts a second
project beside the original and continues editing the copy. Both point
to the same input files. Back up your sources and packed archives too.
Open the copy in UnrealEd to work with its settings.
Choose **Update original** only if everyone editing the project uses a
compatible SDK. **Unspecified** omits the optional field.

When you rename, replace or remove a map, check the starting level
before saving. See [Library fields](11-Project-Format-Reference.md#library-fields)
to edit the project in a text editor.

## Choose the components

A component is one part of your mod. On **Components**, choose the kind,
click **Add...**, select the **Source file** and fill in the other fields
for that kind. Click **Add**. Repeat for each part. Use **Edit...** to
change an existing entry.

| What you made | Kind to choose |
| --- | --- |
| A level with a new name | [New baked map](03-Maps-and-Campaigns.md#add-a-baked-map) |
| A Win32 BSSE plugin | [Edit the project JSON](05-BSSE-Deployment.md#add-a-native-dll) |
| A new version of a level in the game | [Retail map replacement](03-Maps-and-Campaigns.md#add-a-baked-map) |
| A separate script package with your own name | [Own package](04-Script-Packages.md#add-a-script-package) |
| Changes to a game package such as `ShockGame` | [Game package](04-Script-Packages.md#add-a-script-package) |
| Editable options for your own scripts | [Mod settings INI](06-Settings-and-Assets.md#ship-your-own-ini) |
| Changes to game rules such as difficulty | [Edited gameplay INI](06-Settings-and-Assets.md#change-settings) |
| Start code in a separate script package | [Preload the package and call its entry point](04-Script-Packages.md#start-a-separate-script-package) |
| An ordinary mod's key binding or startup setting | [Player INI fragment](06-Settings-and-Assets.md#change-settings) |
| An original interactive SWF | [New Flash panel](07-Flash-Patches.md#add-a-standalone-flash-panel) |
| Individual Flash strings or commands | [Flash action patch](07-Flash-Patches.md#package-a-flash-patch) |
| A movie, Flash interface or sound bank | [Media replacement](06-Settings-and-Assets.md#replace-media) |
| New artwork for an existing texture | [Texture replacement](06-Settings-and-Assets.md#replace-a-texture) |

## Build from PowerShell

Open PowerShell in the folder with your saved project. Set `$sdk` to the
main SDK folder and `$game` to the root of the matching game installation.
For example, to build a Legacy project named `Harbor.bsproject`, run the following command.

```powershell
$sdk = 'C:\BioShockSDK'
$game = Read-Host 'Legacy game folder'
& "$sdk\System\SDKManager.exe" --build-project .\Harbor.bsproject "$sdk\Legacy" "$game" | Out-Host
if ($LASTEXITCODE) { throw "Build failed" }
```

For 2007, pass `"$sdk"` as the workspace and the 2007 game root as the
last argument. Both games use the same manager. Piping to `Out-Host`
makes PowerShell wait for it. A successful build prints `Built` and the
archive path. Nothing is installed or applied by this command.

For a prepared project, run `--build-for-editor` first. Use
`--check-editor-build` to verify the current build without compiling.
For the [portable class](#try-a-portable-class), open PowerShell in
`Pier` and run the following commands after setting `$sdk` as above.

```powershell
$game = Read-Host '2007 game folder'
& "$sdk\System\SDKManager.exe" --build-for-editor .\2007.bsproject "$sdk" "$game" | Out-Host
if ($LASTEXITCODE) { throw "Editor build failed" }
& "$sdk\System\SDKManager.exe" --check-editor-build .\2007.bsproject "$sdk" "$game" | Out-Host
if ($LASTEXITCODE) { throw "Editor build needs attention" }
```

For Legacy use `.\legacy.bsproject`, `"$sdk\Legacy"` and its game root.
The manager executable stays in the main `System` folder.

For source builds and native plugins, edit the [project JSON](11-Project-Format-Reference.md)
in a text editor with the project window closed. Reopen the project after
editing or baking. If you move a project, check every path, including any
absolute paths to files outside the project folder.

## If the build fails

Read **Build results**. Correct the first error and build again.

| Message | What to check |
| --- | --- |
| `Wrong project target` | Select the matching game in SDK Manager and reopen the project. |
| `The project changed on disk` | Reopen the project to pick up the new bake. Check the map row before building. |
| `Missing input` | Select the component, click **Edit...** and browse to the file. Check that the bake folder still exists. |
| `No changes found` | Check that you selected the edited INI or recompiled the script after editing. Check the clean compile too. |
| `Missing or modified Mod Manager original` | Open Mod Manager and check the backup for the selected game. See [Using a game with mods installed](../01-Getting-Started/02-Setup.md#using-a-game-with-mods-installed). |

---

[Previous · Your First Mod](01-Your-First-Mod.md) | [Mod Development](README.md) | [SDK Guide](../README.md) | [Next · Maps and Campaigns](03-Maps-and-Campaigns.md)
