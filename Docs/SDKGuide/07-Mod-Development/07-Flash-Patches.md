# Flash Patches and Panels

[SDK Guide](../README.md) / [Mod Development](README.md)

BioShock uses Flash movies (`.swf` files) for menus, the heads-up
display (HUD) and interactive screens. You can change an existing
movie or add a new one that talks to your UnrealScript.

## Choose a Flash component

| Goal | Component | What goes into the archive |
| --- | --- | --- |
| Change a string or the command behind a button | [Flash action patch](#package-a-flash-patch) | A list of edits to the original movie. Other mods can [patch different places](#test-flash-patches-together) in the same file. |
| Replace artwork or rebuild an existing screen | [Media replacement](06-Settings-and-Assets.md#replace-media) | The entire movie. Preserve the [names and methods the game calls](06-Settings-and-Assets.md#include-a-flash-hud-with-a-bsse-plugin). A replacement conflicts with any patch for that movie. |
| Add a screen that your mod opens | [New Flash panel](#add-a-standalone-flash-panel) | Your own movie and its settings. Include the script that opens it and handles the player's choices. |

For a change to **New Game**, start with the [menu project](#try-the-included-menu-project).
Use `System\BioFlash.exe` from the main SDK folder to inspect or patch
strings and console commands in the movie's ActionScript. You can do this
without installing Flash or drawing a new menu. Use uncompressed Flash
version 6 movies (FWS) with ActionScript Virtual Machine 1 (AVM1) scripts.

Work on copies for the selected edition. The same menu can use different
movies for keyboard and mouse and for controller input. [Check both](#check-both-input-modes)
against that edition's originals. Leave Legacy's `.swf.gsc` caches in
place. Only install trusted movies. ActionScript can send game commands.

## Add a standalone Flash panel

Use a panel for a locker, puzzle or equipment selector. The movie draws
the screen. An UnrealScript actor decides when to open it, which actions
are valid and how they change the game. A new script package and an
original movie are enough for this workflow.

### How a panel opens and closes

1. **Make the movie available.** A panel component supplies a name and
   settings in `Gui.ini`. Both editions build their list of playable
   movies from defaults compiled into `Engine.u` before your map opens.
   Adding a name to the INI alone leaves it out of that list.
2. **Open it from script.** Include the supplied `FlashPanelHost` helper
   in your package. By default it borrows the game's idle `SmallFile`
   slot. For a dedicated name, [register the panel](#register-the-panel-with-bsse)
   with the BioShock Script Extender (BSSE).
   The helper automatically uses the registered name. Neither approach
   requires a native plugin or a change to `Engine.u`.
3. **Handle input.** The actor sends values to the movie and listens for
   choices it sends back. Provide a way to cancel immediately. A modal
   panel takes control until it closes and can pause gameplay timers.
   For custom controls that a native plugin captures and releases, see
   [Modal input](06-Settings-and-Assets.md#modal-input-availability).
4. **Close safely.** Stop the movie before travel or saving. Wait for it
   to stop before releasing the helper so it can restore the borrowed
   slot. Unloading inside a movie callback can crash the game.

Open one modal panel at a time. Test opening, choosing, cancelling and
returning to gameplay with each input mode you support. UnrealEd cannot
preview playback. [Build a working panel](#build-relay), [reuse stock artwork](#use-symbols-from-the-stock-library)
or [connect your own movie](#connect-your-own-movie) for the exact calls
and cleanup sequence.

### Build Relay

Relay is a small switch with three charges. The movie draws the lamps and
buttons. An actor keeps the charge count and triggers a named gameplay event.

1. Copy the whole `SDKGuide\Examples\Flash\Panel` folder from the selected
   workspace to a writable project folder. In the copy run
   `py -3 make_relay.py` with Python 3.10 or newer. This creates `Relay.swf`
   from original vector shapes and AVM1 instructions. The script refuses to
   overwrite a file. You only need Python for this example.
2. In SDK Manager select the edition, open the copy of `2007.bsproject` or
   `legacy.bsproject` and choose **Build**. Find
   `sample.relay-1.0.0.bsmod` in the matching `Build` subfolder. Inspect
   the archive for `packages/RelayTools.U`, `panels/FP_Sample_Relay.swf`,
   `panels/FP_Sample_Relay.ops` and `mod.json`. The project compiles and
   reloads its own package. No map is included.
3. To try it in your own level, make the [script package](04-Script-Packages.md#add-a-script-package)
   available in your editor workspace. Copy the `RelayTools` source folder
   beside `System`, compile it through SDK Manager and load the package.
   Place a `RelaySwitch` actor where the player can walk into its collision
   cylinder. Set `PulseEvent` to the Tag of a dynamic actor that handles
   `Trigger`, or replace the `TriggerEvent` line with your own gameplay call.
   [Bake and add the map](03-Maps-and-Campaigns.md#add-a-baked-map), then
   rebuild. Keep the package source identical in the project and editor.
4. With a matching Mod Manager, [apply the mod](09-Testing-with-Mod-Manager.md)
   in a test profile. Check the panel and `Gui.ini` entries under **Conflicts**
   → **All changes**. In game, walk into the switch, click **Pulse** and
   check that one lamp goes dark and your target reacts once. Try a fourth
   click. Close with **X** or Escape. Check movement, then leave and re-enter
   the cylinder. The actor keeps the remaining count. Disable the mod and
   apply again to remove its files and registration.

The supplied projects are `Panel/2007.bsproject` and `Panel/legacy.bsproject`.
They share `Panel/make_relay.py`, `Panel/stock.json`,
`Panel/RelayTools/Classes/FlashPanelHost.uc` and
`Panel/RelayTools/Classes/RelaySwitch.uc`.

### Use symbols from the stock library

Keep the supplied Relay project unchanged for a self-contained panel.
To add the game's health and upgrade icons, edit **New Flash panel**,
choose `stock.json` under **Stock layout** and build again. The layout
applies to both SWFs if you supply a controller movie. You can also add
`"layout": "stock.json"` to the `flashPanel` component with the project
closed. Reuse the same source SWF and script package.

```json
[
  { "symbol": "MapIcon_Health", "instance": "aid", "x": 202, "y": 183, "scale": 0.5 },
  { "symbol": "MapIcon_Upgrade", "instance": "upgrade", "x": 438, "y": 183, "scale": 0.5 }
]
```

- **Symbol** is an exact, case-sensitive export name for your edition.
  **Instance** gives the placed clip a unique root name you can use from
  ActionScript, such as `_root.aid._visible = false;`. Use an ASCII letter
  followed by letters, digits or underscores, up to 63 characters in all.
  Avoid names already used for clips, functions or variables.
- **x** and **y** are integer stage coordinates of the symbol's registration
  point. A clip can draw far from that point. Adjust the placement after
  checking it in game. Optional **scale** multiplies both dimensions, from
  0.01 to 64. The default is 1. Placements draw above existing artwork in
  list order. Leave room around buttons so a clip cannot cover them.
- Use a one-frame root timeline for layout files. Nested clips can animate.
  Supply 1 to 1,024 placements in a UTF-8 JSON array up to 1 MiB.
  Repeating a symbol with distinct instance names reuses its import.
- Build writes references into the packaged SWF. Keep the layout with
  your project. Leave the stock SWF, its artwork and caches out of the
  archive. A player needs the original library for their edition. Disable
  any active patch or replacement of that library when using a linked panel.

To find symbols or check an exported panel before building, open PowerShell
in the project folder. Choose `'2007'` or `'legacy'` and enter the root of
the corresponding clean game. Use an unused output filename.

```powershell
$edition = '2007'
$sdk = 'C:\BioShockSDK'
$game = Read-Host 'Game folder'
$target = "bioshock-$edition"
$content = if ($edition -eq 'legacy') { 'ContentBaked\pc' } else { 'Content' }
$library = Join-Path $game "$content\FlashMovies\sharedlibrary.swf"
$flash = "$sdk\System\BioFlash.exe"
& $flash library $target $library | Select-String 'MapIcon|Button_'
& $flash panel $target Relay.swf
& $flash link $target Relay.swf $library stock.json Linked.swf
& $flash panel $target Linked.swf $library
```

`library` checks the edition and original hash before listing names.
`panel` lists static imports and checks names when given a library.
`link` writes a new movie with the same placements as the SDK Manager
build. Append `--json` for automation. To package `Linked.swf` directly,
keep your original movie name and clear **Stock layout**.

**Already using a Flash authoring tool?** You can also publish a movie
with its own runtime imports, including a multi-frame root. Use Flash 6
`ImportAssets` at the root with the literal URL
`..\FlashMovies\sharedlibrary.swf`. Use the exported symbol name and
a free character ID local to your movie. Copying a library ID across
editions can select unrelated art. An embedded copy is no longer a runtime
link. Verify the published file with `panel` and the matching library.
The SDK checks static imports only. Custom library files, external URLs
and `ImportAssets2` are unsupported.

### Connect your own movie

Use an uncompressed FWS version 6 movie with AVM1. Start with self-contained
vector shapes. The SDK does not convert Flash artwork or generate image or
font caches. In a project choose **New Flash panel** and **Add**. Choose
the mouse and keyboard SWF as **Source file**. Give the movie a unique
name, such as `FP_MyMod_Relay`. Leave **Controller SWF** empty to share
the movie or choose a second file with the same functions and events.
Leave the group blank. The equivalent project component is

```json
{
  "kind": "flashPanel",
  "target": "FP_MyMod_Relay",
  "source": "UI/Relay.swf",
  "companion": "UI/RelayController.swf"
}
```

Pass the panel's `target` to the host. Use the same name in your project
and in the call to `Open`.

```unrealscript
// Keep Host and View in transient fields on the owner.
Host = new class'FlashPanelHost';
View = Host.Open(Level.GetFlashGUIController(), 'FP_MyMod_Relay');
```

Use the returned `FlashMovie` for calls and check for `None` before use.
Keep the helper and the listener in your own package. For fallback playback the
`SmallFile` slot must be idle and point at its stock container.
The movie uses the game's `WeaponStationUIActive`
input context, left mouse button, pointer axes and visible cursor. With
default bindings, Escape and right-click call `CancelOrExit`. Controller A
calls `AcceptOrSelect` and B calls `CancelOrExit`. Provide both functions
on the root timeline. A modal movie can suspend gameplay timers. Provide a
working cancel handler even when the panel is waiting for its first update.

Start from `RelaySwitch.uc`. The actor implements `IHandleMovieEvents`.
Before playback it registers each event with `Level.GetFlashLiaison()`.
After checking the playing movie it calls

```unrealscript
View.CallMethodStringInt("Refresh", Ticket, Charges);
```

Here is the equivalent ActionScript for a movie with three lamp clips.
Attach the Pulse button's release handler to `AcceptOrSelect()` and the
close button's release handler to `CancelOrExit()`. Change the prefix in
the listener and the SWF together.

```actionscript
function Refresh(key, remaining) {
    _root.ticket = key;
    _root.lamp0._visible = remaining > 0;
    _root.lamp1._visible = remaining > 1;
    _root.lamp2._visible = remaining > 2;
    fscommand("FP_MyMod_Relay_Ready", "Ticket=" + key);
}
function AcceptOrSelect() {
    fscommand("FP_MyMod_Relay_Pulse", "Ticket=" + _root.ticket);
}
function CancelOrExit() {
    fscommand("FP_MyMod_Relay_Close", "Ticket=" + _root.ticket);
}
```

- **Game to Flash.** Use `CallMethodVoid`, `CallMethodInt`, `CallMethodFloat`,
  `CallMethodFloatFloat`, `CallMethodString`, `CallMethodStringInt`,
  `CallMethodStringString` or `CallMethodStringStringInt`. Send changes as
  they happen. These calls return no result. Use a ready event and a timeout.
- **Flash to game.** `OnMovieEvent(name Event, MovieEventData Data)` receives
  the event name and fields. For `Ticket=R3,Item=Fuel`, read
  `Data.GetValue('Ticket')` and `Data.GetValue('Item')`. Use short ASCII
  tokens without commas or equals signs. Copy the values during the callback.
  Treat requests as untrusted. Check the current player, panel, allowed action
  and resources in script. The event carries no sender identity. Relay changes
  the ticket after each pulse to ignore delayed or repeated clicks.
- **Cleanup.** Stop only the movie you opened, clear the ticket and unregister
  your listener and call `Host.StopPanel()` on exit. Call `Host.Release()`
  after the stop has drained. Relay waits 0.25 seconds of game time.
  Unloading inside a movie callback can crash the game. Close the panel
  before travel, saving or destroying its owner. Keep movie references
  transient and reacquire them on the next open.
- **Optional native logic.** A mod already using BSSE can pass validated
  numeric choices to a [plugin service](../08-BSSE/04-Calling-a-Plugin-from-UnrealScript.md)
  and send results back through script. Keep the Flash listener in script.
  Check the service's package requirements separately.

If a panel fails to register, check its name in the build log, look for
another mod using that name or replacing the movie list, and remove edits
to the generated section. If another file already occupies a destination,
choose a fresh name. Keep a copy of any edited panel outside the game
before restoring.

### Register the panel with BSSE

Use this option when you need your own movie name in the playback list.
It requires a [supported BSSE build](../08-BSSE/README.md#how-a-bsse-mod-runs).
In **New Flash panel**, check **Engine.FlashGUIController** under
**Reload with BSSE**. Leave groups blank throughout the project.
For the Relay example, the panel component becomes

```json
{
  "kind": "flashPanel",
  "target": "FP_Sample_Relay",
  "source": "Relay.swf",
  "reloadClasses": ["Engine.FlashGUIController"]
}
```

Keep the script component in the project. Build, apply in a separate
single-mod profile and start through Mod Manager with the matching BSSE
runtime. No author DLL is required. This [startup reload](06-Settings-and-Assets.md#reload-class-defaults-with-bsse)
reads the entire merged controller section in `Gui.ini` once. One
selection registers all panels in the project. It works with either
original artwork or shared symbols.

You can now call `LoadMovie` and `PlayMovie` with the panel name.
Check that `GetPlayingMovie('FP_Sample_Relay')` returns the movie you
opened. Keep the event listener and delayed cleanup in your script.
Registration alone does not open the screen or create a gameplay actor.

## Try the included menu project

Copy `SDKGuide\Examples\Flash` from your workspace to a writable
folder outside the SDK. The projects change the ordinary New Game
destination. **Build and review the example offline.** Neither includes a
map. Before testing in game, replace `ExampleHub` in every `replacement`
command with your own map name and add your baked [new map](03-Maps-and-Campaigns.md#add-a-baked-map)
to the same project.

| Project | Mouse and keyboard | Controller |
| --- | --- | --- |
| `2007.bsproject` | `2007-mouse.json` changes three delayed commands | `2007-controller.json` changes three delayed commands |
| `legacy.bsproject` | `legacy-mouse.json` changes one direct command | `legacy-controller.json` changes four delayed commands |

The game uses `pausePC.swf` for mouse and keyboard and `pause.swf` for
controller input. Keep both patches to cover both menus. The example
leaves the extra 2007 branch and Legacy New Game Plus paths alone.
Check the intended difficulty choices, cancel and retry with each input
device you support. A successful build only verifies the movie edits.
For a project with a plugin, see [Start a campaign from New Game](../08-BSSE/07-Packaging-and-Launching.md#start-a-campaign-from-new-game).

In SDK Manager, select the matching edition, open the copied project
and choose **Build**. To do the same from PowerShell, open your copy of
the Flash folder. Set `$edition` to `'2007'` or `'legacy'`. Use your main
SDK folder and the game installation root for that edition.

```powershell
$sdk = 'C:\BioShockSDK'
$edition = 'legacy'
$game = Read-Host 'Game folder'
$workspace = if ($edition -eq 'legacy') { "$sdk\Legacy" } else { $sdk }
$target = "bioshock-$edition"
$flash = "$sdk\System\BioFlash.exe"
& "$sdk\System\SDKManager.exe" --build-project ".\$edition.bsproject" $workspace $game | Out-Host
if ($LASTEXITCODE) { throw "Menu project build failed" }
```

Find `sample.menupatch-1.0.0.bsmod` under `Build\bioshock-2007` or
`Build\bioshock-legacy`. A ZIP viewer should show `mod.json` and two
JSON files under `flash/`. To try a generated patch, run `diff` on the
matching movie and select the resulting file in place of its sample JSON.

## Check both input modes

Stay in the same PowerShell session. Start with a clean game and use a
new output folder for each run. This loop reads each patch's own movie
path, copies the original to your working folder, checks its selectors,
writes a local preview and recreates the patch from the two movies.

```powershell
$review = New-Item -ItemType Directory -Path ".\Review-$edition" -ErrorAction Stop
foreach ($mode in 'mouse','controller') {
    $patch = ".\$edition-$mode.json"
    $spec = Get-Content -LiteralPath $patch -Raw -Encoding UTF8 | ConvertFrom-Json
    $original = Join-Path $review.FullName "$mode-original.swf"
    $preview = Join-Path $review.FullName "$mode-preview.swf"
    $generated = Join-Path $review.FullName "$mode.json"
    Copy-Item -LiteralPath (Join-Path $game $spec.movie) -Destination $original -ErrorAction Stop
    & $flash inspect $target $original --json | Set-Content -Encoding UTF8 "$original.json"
    if ($LASTEXITCODE) { throw "Inspect failed for $mode" }
    & $flash validate $target $original $patch
    if ($LASTEXITCODE) { throw "Validation failed for $mode" }
    & $flash apply $target $original $patch $preview
    if ($LASTEXITCODE) { throw "Preview failed for $mode" }
    & $flash diff $target $original $preview $generated
    if ($LASTEXITCODE) { throw "Diff failed for $mode" }
}
```

Read the reports in `Review-2007` or `Review-legacy`. Compare the match
counts with the table above. Compare the generated `mouse.json` and
`controller.json` edits with their respective inputs. If you support
both games, repeat the two blocks with the other edition and game folder.

## Inspect and patch Flash actions

For example, copy `ContentBaked/pc/FlashMovies/pausePC.swf` from Legacy.
In PowerShell, set `$sdk` to your main SDK folder and run these commands
in the folder with your copy. For 2007 use `bioshock-2007` and its own copy
from `Content/FlashMovies`. Inspect each movie separately.

```powershell
& "$sdk\System\BioFlash.exe" inspect bioshock-legacy pausePC.swf | Select-String 'AcceptOrSelect|open 0-lighthouse'
& "$sdk\System\BioFlash.exe" inspect bioshock-legacy pausePC.swf --json | Set-Content -Encoding UTF8 report.json
```

Read `movie` and `sha256` in the report. A null movie means the file did
not match an original for that edition. In `sites`, find the exact operand
you want to change. For example, `b884/a59/target` means the target of
instruction 59 in block 884. Use `blocks[884]` to check the frame, function
and branches. A `p2` suffix selects the third value of a Push instruction.
Indices start at zero. Timeline frame numbers start at one. Byte offsets
are for inspection only.

This example changes the ordinary New Game command in the Legacy mouse
and keyboard menu. The other occurrence belongs to a different branch.
Save this as UTF-8 `menu.json`. Replace `ExampleHub` with the name of a
map you supply before trying the command in game.

```json
{
  "version": 1,
  "game": "bioshock-legacy",
  "movie": "ContentBaked/pc/FlashMovies/pausePC.swf",
  "originalSha256": "7bcdb816fc766a5d874e8cfcb48412533aabd6165551869ead32ab3dec5d1e12",
  "edits": [
    {
      "selector": "b884/a59/target",
      "kind": "consoleCommand",
      "expected": "open 0-lighthouse",
      "replacement": "open ExampleHub"
    }
  ]
}
```

```powershell
& "$sdk\System\BioFlash.exe" validate bioshock-legacy pausePC.swf menu.json
& "$sdk\System\BioFlash.exe" apply bioshock-legacy pausePC.swf menu.json preview.swf
& "$sdk\System\BioFlash.exe" inspect bioshock-legacy preview.swf | Select-String 'open ExampleHub|open 0-lighthouse'
```

- Copy each site's `selector` and `kind` and put its exact `value` in
  `expected`. Each selector must match once. Include one edit per use.
  Never reuse selectors across editions or assume that the controller
  menu uses the same script.
- Use `consoleCommand` for a direct `RunConsoleCommand` target or a
  recognized delayed `CommandDelay` assignment. Supply just the command.
  BioFlash preserves the direct `Command=` prefix. Use `string` for other
  text. Dynamically assembled commands may appear as separate strings.
- A site's `constant` pair identifies its pool and entry. Look up
  `pools[pool].entries[entry].references` to see how many operands share it.
  BioFlash splits shared entries when only some uses change.
- `validate` checks the edition, path, original hash, matches, sizes and
  branches, then reparses the result in memory. `apply` performs the same
  checks and creates a new file. Append `--json` for machine-readable
  output. Errors go to standard error and return a nonzero exit code.
- Review the preview locally. Keep the JSON and leave retail movies out
  of your distribution. Validation cannot test the behavior of a command
  or confirm that the game can load its destination.

The patch uses exactly the five top-level fields shown above. `movie`
uses the original case and forward slashes. Each edit has four string
fields. Copy selectors from the report, including their `pN`, `url`,
`target` or `text` suffix. Avoid duplicate keys, repeated selectors,
extra fields and embedded NUL characters.

## Generate a patch from an edited movie

If you use a separate SWF editor, start with another copy of the verified
original. Change only the script strings or commands you need and save it
as `edited.swf` in uncompressed FWS version 6 format. You can also use the
`preview.swf` from the example above as the edited input.

In PowerShell, set `$sdk` to your main SDK folder. Both editions use the
tool in its `System` folder. Run these commands in your working folder,
choosing a new name for the JSON file.

```powershell
& "$sdk\System\BioFlash.exe" diff bioshock-legacy pausePC.swf edited.swf review.json
if ($LASTEXITCODE) { throw "Check the movie and edition" }
& "$sdk\System\BioFlash.exe" validate bioshock-legacy pausePC.swf review.json
```

For 2007, use `bioshock-2007` and two copies from that edition. The report
shows each selector, kind, old value and new value. Append `--json` for a
machine-readable report. Package `review.json` after checking every use.
Changing a shared constant can affect several branches. For example,
editing the 2007 mouse menu's shared New Game command changes four uses,
including one outside the three standard difficulty choices. To narrow
the change, remove unwanted edits from the JSON and run `validate` and
`apply` again on the original.

BioFlash matches instructions and operands even when a string changes
length. It applies the inferred edits in memory, reparses the movie and
checks every byte against your edited copy. Identical inputs produce an
empty edit list, which you can use for comparison only.

- An original hash error means you should check the edition and get a
  clean original. Keep the original first on the command line.
- A layout, control flow or operand error means BioFlash cannot match the
  scripts safely. An unsupported difference gives the first byte offset
  where the reconstructed and edited files disagree. Check for changed
  artwork, imports, recompiled scripts or a rewritten constant pool.
- A failed comparison produces no patch. If your editor also rewrites
  unrelated data, use `inspect` on the original and write the intended
  edits by hand.

## Package a Flash patch

1. Save the [patch JSON](#inspect-and-patch-flash-actions) in your project
   folder. Put all edits for one movie in one file. Use separate files
   for different movies, including controller and mouse menus.
2. In SDK Manager, choose **Flash action patch**, click **Add** and
   select the JSON under **Source file**. Leave the group blank for
   a project with a native plugin. Flash patches work without a plugin.
3. Click **Build** and check the movie path and match count in the log.
   Build checks the original for the project's edition. If Mod Manager
   manages that movie, Build uses its verified backup. If the original
   is missing or changed, restore it before rebuilding.

For a text project, add this entry to `components` and use the
[project build command](02-Mod-Projects.md#build-from-powershell).

```json
{ "kind": "flashPatch", "source": "menu.json" }
```

The patch supplies the movie path and hash. Keep it within 1 MiB and
4,096 edits. Include at least one changed value. If a selector fails,
inspect the correct edition's original and compare the block, instruction,
kind and expected value. A second patch or a whole-file replacement for
the same movie in this project will fail the build.

The archive carries the JSON under `flash/` and records the target and
original hash in `mod.json`. Leave the SWF, preview, `.gsc` and BioFlash
itself out of the archive. Players need a Mod Manager that supports
`flashPatch`. The player can apply Flash patches without BioFlash or BSSE.

## Test Flash patches together

In Mod Manager, enable the mods and choose **Conflicts**, then **All
changes**. Find the movie and selector. **Details** lists the mods that
supply the edit. Check the old and new values before choosing **Apply mods**.

- Write each edit against the original movie. Independent selectors work
  together even when an earlier change moves the bytes of a later one.
  Each movie can have up to 4,096 distinct edits and 1 MiB of replacement
  text across the profile.
- Identical edits at one selector apply once. Disabling one owner keeps
  the edit if another owner is still active.
- Different edits at one selector block the combination. So does replacing
  the entire movie while a patch for it is active. Disable the affected
  group or mod, or use another profile. Changing load order cannot pick
  a winner for a Flash edit.

Apply again after disabling a mod. Check the remaining changes in game.
Use **Game files** and **Restore originals** to put back the original
movies. Keep Legacy's `.swf.gsc` files in place.

---

[Previous · Settings and Assets](06-Settings-and-Assets.md) | [Mod Development](README.md) | [SDK Guide](../README.md) | [Next · Dependencies and Groups](08-Dependencies-and-Groups.md)
