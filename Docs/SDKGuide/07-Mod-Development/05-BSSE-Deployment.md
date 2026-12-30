# BSSE Deployment

[SDK Guide](../README.md) / [Mod Development](README.md)

Use the **BioShock Script Extender (BSSE)** to reload selected settings
at startup or run a native plugin during play. First check
[when to use BSSE](../08-BSSE/README.md#when-to-use-bsse). A map or
menu edit alone needs no plugin.

If you only need to [reload class defaults](06-Settings-and-Assets.md#reload-class-defaults-with-bsse)
or [register a Flash movie](07-Flash-Patches.md#register-the-panel-with-bsse),
select **Reload with BSSE** on the relevant component. Leave groups
blank and build the mod. You can skip the DLL steps below.

For both approaches, give players the `.bsmod` archive and tell them
which game build and Mod Manager version you tested. Link to
[BioShock Mod Manager](https://github.com/bio4554/BioShock-Mod-Manager)
for the standalone installer and player guide. Players need to
[launch through Mod Manager](../08-BSSE/README.md#how-a-bsse-mod-runs)
for BSSE to run.

## Add a native DLL

To start your own script package on gameplay entry, follow the [Visit example](../08-BSSE/05-Calling-UnrealScript-from-a-Plugin.md#start-script-from-a-plugin).
If you previously started the same code from a controller callback,
remove that call when switching to Visit to avoid double initialization.

The [Logger walkthrough](../08-BSSE/01-Your-First-BSSE-Plugin.md) covers the recommended
Visual Studio 2026 x86 build, the `nativePlugin` project entry and player
checks for GOG 2007 build 127339 and Steam Legacy 29852. You can combine one DLL with
your script changes, new packages, [new and replacement maps](03-Maps-and-Campaigns.md#add-a-baked-map),
[texture replacements](06-Settings-and-Assets.md#replace-a-texture),
[gameplay settings](06-Settings-and-Assets.md#change-settings),
[private settings](06-Settings-and-Assets.md#private-settings-with-bsse),
[Bink movies, Flash interfaces and sound banks](06-Settings-and-Assets.md#replace-media)
and [Flash patches](07-Flash-Patches.md#package-a-flash-patch).
Leave these components ungrouped. Edit the plugin entry in a
text editor and reopen the project in SDK Manager. Keep the shared runtime
out of the archive. Test the mod by itself first. Play runs
the plugin with your Windows permissions without asking by default.
Only install code you trust. To review the DLL hash each time,
[enable approval](../08-BSSE/07-Packaging-and-Launching.md#require-approval-on-every-launch).
For multiple UnrealScript methods, follow the
[Tally example](../08-BSSE/04-Calling-a-Plugin-from-UnrealScript.md#tally-with-multiple-methods).
List every generated class and your caller in the ShockGame change.
Use `script.scalar@1.0` with `core.log@1.0` in the DLL entry. The archive
contains `mod.json`, `changes/ShockGame/changes.bpc`, its `objects.u`
and `plugins/Tally.dll`. Keep generators, headers and sources in your
workspace. For a single integer call, follow the
[Tripler example](../08-BSSE/04-Calling-a-Plugin-from-UnrealScript.md#tripler-with-one-integer-call).

## Combine a map, scripts and a plugin

For a local test, copy the Mixed example for your edition. Put your inline
bake `Harbor.bsm` beside its project. The commands in [the mixed example](../08-BSSE/07-Packaging-and-Launching.md#play-your-map-with-monitor) copy
the matching example build of `Monitor.dll` there too. Save a copy of the
project as `Harbor.bsproject`. Set `id`
to `sample.harbor` and `name` to `Harbor Monitor`. Keep the target and
version. Replace the `components` array with this one.

```json
[
  { "kind": "packageChange", "source": "Source/ShockGame", "compile": ["SampleRules"] },
  { "kind": "newPackage", "source": "Source/SampleTools", "compile": ["SampleProbe"] },
  { "kind": "newMap", "source": "Harbor.bsm", "args": "-nointro -windowed -nosound -language=int" },
  {
    "kind": "nativePlugin", "source": "Monitor.dll", "pluginId": 70231,
    "abi": 1112735746, "context": "game-thread",
    "services": ["core.log@1.0", "frames.listen@1.0", "objects.discover@1.0"]
  }
]
```

Keep the map name you used when baking. The project takes switches as
one string. Use [Play your map with Monitor](../08-BSSE/07-Packaging-and-Launching.md#play-your-map-with-monitor)
to build, apply and launch this project. For distribution, choose your
own mod and plugin IDs and rebuild the DLL to match.

## Build Beacon

Beacon adds a gold and turquoise marker to the keyboard and mouse HUD
and a pink marker to the controller HUD. Start with the HUD and Logger
alone or build two rooms with the Storage panel. All examples use your
local files. Keep the generated projects and archives private. They
contain data from your game.

Use a clean game and a configured workspace with the same edition.
Finish setup including the library and script export. Follow
[Set up Visual Studio 2026](../08-BSSE/01-Your-First-BSSE-Plugin.md#set-up-visual-studio-2026)
for the x86 developer prompt, Python 3.10 or later and the variables
`WS`, `TOOLS`, `WORK` and `GAME`. Use a new, short working folder without
spaces for each edition. In the same command prompt run

```bat
set "BEACON=%WS%\BSSE\examples\Beacon"
py -3 -B "%BEACON%\create.py" "%WS%" "%GAME%" "%WORK%\Hud"
"%TOOLS%\SDKManager.exe" --build-project "%WORK%\Hud\Beacon.bsproject" "%WS%" "%GAME%"
certutil -hashfile "%WORK%\Hud\Logger.dll" SHA256
```

Stop if a command fails. Add the archive below `Hud\Build` to Library.
Check the DLL hash and plugin ID 70230 before playing.
Choose **Play** on the mod and start a new game. Check
the diamond above the crosshair once the HUD is visible and look for
`logger ready` in the private session log. To change the artwork, copy
the four Beacon scripts to your working folder, edit the colors or
polygon coordinates in `hud.py` and run your copy of `create.py` with a
new output folder. The generator checks the original movies and keeps
their scripts and imports. It adds vector shapes before the first frame.
See [Replace media](06-Settings-and-Assets.md#replace-media) for rendering
limits. A [Flash patch](07-Flash-Patches.md) is enough for an existing
command or string. It cannot draw this marker.

### Build the two rooms

Use a fresh profile and a **separate test game**. This example changes
New Game and replaces Medical Pavilion while applied. Do not load an
existing save or use the test saves in an ordinary game.

1. Finish or save your editor work. From `%WS%\System` start
   `UnrealEd.exe -edserver=beacon`. Wait for a new, empty editor.
   Find its PID in Task Manager under Details. Set `EDITORPID` below to
   that number. The script checks the editor and makes checkpoints in
   `Maps\_agent`. Move earlier BeaconHall and BeaconBay checkpoints
   somewhere safe before another run.
2. Build and reopen the maps, check them and bake both in a new folder.
   The room sources are `BeaconHall.unr` and `BeaconBay.unr`. The second
   bakes to the existing `1-Medical` slot. Close the editor after both
   bakes succeed.

```bat
set "EDITORPID=1234"
py -3 -B "%BEACON%\rooms.py" "%WS%" %EDITORPID% "%GAME%" "%WORK%\Rooms"
```

3. Generate the campaign and its ordinary comparison project. Add
   `--signals` to either `create.py` command for a moving title pattern
   and a three-note new-plasmid cue. This optional sound bank substitutes
   short tones for all nine recordings.

```bat
py -3 -B "%BEACON%\create.py" "%WS%" "%GAME%" "%WORK%\Campaign" --rooms "%WORK%\Rooms"
"%TOOLS%\SDKManager.exe" --build-project "%WORK%\Campaign\Beacon.bsproject" "%WS%" "%GAME%"
certutil -hashfile "%WORK%\Campaign\Storage.dll" SHA256
py -3 -B "%BEACON%\create.py" "%WS%" "%GAME%" "%WORK%\Control" --rooms "%WORK%\Rooms" --ordinary
"%TOOLS%\SDKManager.exe" --build-project "%WORK%\Control\Beacon.bsproject" "%WS%" "%GAME%"
```

4. Choose the archive under `Campaign\Build`. Choose **Game menu** when
   asked how to play. Verify Storage plugin ID 70236 and the hash.
   **New Game** opens Beacon Hall. Press F7
   to travel between rooms. Press F6 to check the gate price, select
   Cloth with Down, press E to select and E again to take one. Close
   with Escape. The quantities reset on a new game process.
5. Quit and restore before trying `Control\Build` alone in a separate
   profile. The ordinary project uses the Mixed scripts and the same
   content and travel key. It has no DLL, modal panel or private profile.
   See [player settings](06-Settings-and-Assets.md) before applying it.

### Compatibility with one plugin

Each row uses ungrouped components in Beacon. To test other archives
alongside it, use the [included Mod Manager](../08-BSSE/07-Packaging-and-Launching.md#combine-independent-mods-in-the-early-access-player).

| Component | Beacon campaign | What to check |
| --- | --- | --- |
| `packageChange` and `newPackage` | Controller, HUD and StorageTools | F7 travels and Down moves the selection |
| `newMap` and `mapReplacement` | Beacon Hall and Beacon Bay | Cool and warm lighting on opposite trips |
| `gameplayIni` | Medical gate cost in Hacking.ini | Panel reads GATE 37 |
| `playerIni` and `inputContext` | F6, F7 and two modal contexts | Escape backs out of confirmation |
| `textureReplacement` | Plaster panel surface | Teal tile with a gold border |
| `mediaReplacement` | HUD movies and optional video and sound bank | Check the chosen artwork and sound in game |
| `flashPatch` | Mouse and controller pause menus | New Game points to Beacon Hall |

Use one owner for each movie. The sample replaces HUD files and patches
different menu files. The manager checks the original paths and hashes.
The included example targets the two supported builds. Verify controller
rendering separately on your device. Keep the original Legacy caches.

### Restore after Beacon

Quit the game and [restore originals](09-Testing-with-Mod-Manager.md#restore-the-game). Check the game
files before removing the mod from your library. Keep any private saves
you need. Launch without a mod to check the original menu, HUD and
controls. If Apply was interrupted, reopen the same game with the same
manager data and let recovery finish before changing profiles. Keep
the manager's originals until restoration is complete.

## Verify the package

Build the project and check the exact DLL, plugin ID and service list
against your [project declaration](11-Project-Format-Reference.md#native-plugin-fields).
In Mod Manager, add the archive and choose **Play** on its tile.
Check the settings and saves in the
[private profile](../08-BSSE/07-Packaging-and-Launching.md#find-the-private-profile). See
[Diagnose a rejection](../08-BSSE/08-Debugging-a-Plugin.md#diagnose-a-rejection)
if launch stops before the plugin starts.

---

[Previous · Script Packages](04-Script-Packages.md) | [Mod Development](README.md) | [SDK Guide](../README.md) | [Next · Settings and Assets](06-Settings-and-Assets.md)
