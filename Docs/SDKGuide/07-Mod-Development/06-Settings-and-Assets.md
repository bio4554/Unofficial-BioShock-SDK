# Settings and Assets

[SDK Guide](../README.md) / [Mod Development](README.md)

Use a settings file to change a value that a script or the game reads.
To change artwork or sound, skip to [media](#replace-media) or
[textures](#replace-a-texture). For a single menu command, use a
[Flash patch](07-Flash-Patches.md#choose-a-flash-component).

## Choose a settings file

An INI file groups settings under section names in square brackets.
Each setting takes the form `Key=Value`. Choose the component in
**SDK Manager > Mod projects > Components** according to who reads the
setting. Keep the original and edit a copy in your project folder.

| What you want to change | What to supply | When it takes effect |
| --- | --- | --- |
| A preference for your mod | [Mod settings INI](#ship-your-own-ini) with your defaults | Mod Manager puts the active file beside the game executable. Your UnrealScript reads a section when it creates a named object. |
| A game rule such as difficulty | [Edited gameplay INI](#change-settings) with the complete edited file | Mod Manager merges the changes into the game's `ConfigINI.IBF` bundle on apply. Named objects can read these settings when created. |
| A class that still uses its compiled default | [Reload with BSSE](#reload-class-defaults-with-bsse) on the gameplay edit | The BioShock Script Extender (BSSE) makes the selected class read its entire configuration at startup. |
| A key binding or player setting | [Player INI fragment](#player-settings-and-key-bindings) with just the affected sections and keys | Mod Manager applies the fragment to `User.ini` for controls or `Bioshock.ini` for game settings before launch. |

Only the class reload needs a [compatible BSSE player](../08-BSSE/README.md).
All four options work without writing a plugin. For a project file, see
[Component fields](11-Project-Format-Reference.md#component-fields)
and [Optional BSSE reloads](11-Project-Format-Reference.md#optional-bsse-reloads).

### How changes combine

- Each mod settings file needs a unique name. Mod Manager keeps a copy
  per game folder and mod set, with separate copies for private and
  regular BSSE data. **Restore originals** removes the active file and
  keeps the player's copy for next time.
- Gameplay edits and player fragments combine in load order. If two
  enabled mods set the same key to different values, the later one
  normally wins. List additions can coexist. Check [Conflicts](08-Dependencies-and-Groups.md#read-conflicts-before-applying)
  for skipped changes before applying.
- Ordinary mods share the player's settings for that edition. BSSE
  defaults to [private settings](#private-settings-with-bsse). This
  choice affects player files and saves. Gameplay edits still change
  the selected installation.

Close the game before applying or restoring. After editing your project
inputs, rebuild, install and apply the new archive. If you edit a player's
copy through **Mod settings**, apply again and relaunch. To undo
managed changes to the bundle and player files, [restore the game](09-Testing-with-Mod-Manager.md#restore-the-game).

## Ship your own INI

Choose **Mod settings INI** to let players change your mod without
recompiling scripts. Both editions can read a loose INI through a named
UnrealScript object. This needs no plugin. For changes to a game file
or a player's key bindings, see [Change settings](#change-settings).

1. Put a complete defaults file such as `Mod_Harbor.ini` in your
   writable project folder. Keep it out of the SDK's `System` folder
   so the compiler doesn't pick up your test values.
2. In SDK Manager open **Components**, choose **Mod settings INI**,
   click **Add...** and select the file. The **UnrealScript** field
   shows the declaration to use. Choose a [unique filename](11-Project-Format-Reference.md#mod-settings-files)
   for every mod. Keep the same name across updates.
3. Add a reader to your [script package](04-Script-Packages.md#build-scripts-outside-the-sdk).
   Use the filename without `.ini` in `config` and give the reader
   a fallback for each option. The game normally uses compiled class
   defaults, so reading `class'HarborOptions'.default.Rings` alone
   misses the player's edits.

For example, save these lines in `Mod_Harbor.ini`.

```ini
[Harbor_Bell]
Rings=3
```

In `HarborOptions.uc`, declare the setting and its fallback.

```unrealscript
class HarborOptions extends Object perobjectconfig config(Mod_Harbor);

var config int Rings;

defaultproperties
{
    Rings=1
}
```

In the actor that uses the setting, create the object with exactly the
section name between the brackets. Read the value from that instance.
Check the range in your own code. Here a missing setting gives one ring,
and the actor accepts up to eight.

```unrealscript
local HarborOptions Options;
local int Count;

Options = new(, "Harbor_Bell") class'HarborOptions';
Count = 1;
if (Options != None)
    Count = Clamp(Options.Rings, 1, 8);
```

### Try the harbor bell

1. Copy `SDKGuide\Examples\ModSettings` from your edition's workspace
   to a writable folder. Open `2007.bsproject` or `legacy.bsproject`
   in SDK Manager and choose **Build**. Check the matching `Build` folder
   for `sample.harborbell-1.0.0.bsmod`. It contains `packages/HarborSettings.U`
   and `settings/Mod_Harbor.ini`. The example supplies a timer and a
   reader. You supply the level and the effect that responds to each ring.
2. To place the actor, copy the `HarborSettings` source folder beside
   `System`, [compile it in SDK Manager](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md#compile-from-the-sdk-manager)
   and load the package in the editor. Place one `HarborBell`. Set its
   `Event` to the `Tag` of a dynamic actor that handles repeated `Trigger`
   events, for example by switching a light on and off. Keep the editor
   and project sources identical. [Bake and add the map](03-Maps-and-Campaigns.md#add-a-baked-map)
   and rebuild the project.
3. [Test the archive](09-Testing-with-Mod-Manager.md#test-the-archive)
   with the matching Mod Manager. Start the level fresh. Expect three
   events, two seconds apart. Exit the game. In **Manage mods**, select
   the enabled mod and choose **Mod settings**. Use **Edit settings**
   to open `Mod_Harbor.ini`.
   Set `Rings=6`, save the file, apply the changes and launch the same
   level fresh. Expect six events with the same compiled package.

Mod Manager places the active INI beside the game executable. Edit the
copy available through **Mod settings**. Keep a separate copy of your
author defaults. Use the matching Mod Manager when testing and tell
players to update their manager before installing the archive.

## Change settings

For **Edited gameplay INI**, start with the full file from the SDK's
`System` folder, such as `Difficulty.ini`. Edit a copy. Select the matching
**Retail INI**. Build compares your file with the game's original. Keep
existing list entries in order and append new entries so other mods can
add to the list too.

Check where the game reads the setting. Both editions load many class
defaults from compiled script packages. A merged INI can still supply
settings for objects created by name. For example, a new Flash movie
can read its filename from its own section in `Gui.ini`, but appending
`MovieName` alone won't register it for playback. For a new movie, follow
[Add a standalone Flash panel](07-Flash-Patches.md#add-a-standalone-flash-panel).

For BSSE, leave groups blank and use one component per gameplay file.
Use [private settings](#private-settings-with-bsse) for controls and
`startupPackages` on a plugin for script preloads.

### Player settings and key bindings

For an ordinary mod, choose **Player INI fragment**. Write only the sections and
keys the mod needs. For example, to load `HarborCode.u` at startup, save
the following text in a file named `Bioshock.ini` in your project folder.
Select it as **Source file** and choose `Bioshock.ini` under **Player INI**.

```ini
[Startup]
PersistentPackages=HarborCode
```

For key bindings, choose `User.ini`. Include the binding under each
context that needs it, such as `[Default]` and `[RadialActive]`.
Back up your player settings before testing. Steam and GOG 2007 share
these files. Restore the settings from one install before applying
settings from the other.

Keep `BioShockModManager.settings.json` beside the managed files.
Mod Manager uses it to undo mod changes while keeping later player
edits. If a list change is ambiguous, the manager shows the original,
applied and current values. Close the game and back up the INI and
its settings backup. Save your edits separately, return the named
key to its applied values and choose **Restore originals**. Put your
personal edits back afterwards.

### Reload class defaults with BSSE

Use this when the merged INI has the right value but the game still
uses a compiled class default. Both GOG 2007 build 127339 and Steam
Legacy build 29852 support this option with a matching BSSE player.
You can use it without writing a native plugin.

1. Copy `System\Difficulty.ini` from the workspace for your edition.
   Under `[ShockGame.DifficultyStatsManager]` change `SnapshotRate=0` to
   `SnapshotRate=7` in the copy. Keep the rest of the file intact.
2. Add **Edited gameplay INI**, select that copy and choose
   **Difficulty.ini** under **Retail INI**. In **Reload with BSSE**
   check **ShockGame.DifficultyStatsManager**. Leave all component
   groups blank. Save and build the project.
3. Install the archive in a separate profile with only this mod enabled.
   Check the class list in the mod details. Apply, then use **Play** in
   Mod Manager. BSSE defaults to private settings and saves. A mod with no
   author DLL needs no plugin approval.
4. Find the latest `session-*.log` under
   `installs\<install>\BSSE\<profile>` in the manager data for that edition.
   Look for `config reloaded class=ShockGame.DifficultyStatsManager`.
   That line confirms the reload ran. Check the result in your script
   with `class'DifficultyStatsManager'.default.SnapshotRate`. This example
   changes an internal value and has no on-screen indicator.

The equivalent component in the project's `components` array is

```json
{
  "kind": "gameplayIni",
  "source": "Difficulty.ini",
  "target": "Difficulty.ini",
  "reloadClasses": ["ShockGame.DifficultyStatsManager"]
}
```

The picker lists retail classes with a matching config file and section
for this edition. Use the exact spelling shown. Named objects such as
`HackInfo` already read their own sections and have no checkbox.
Leave the list unchecked to keep the usual behavior.

BSSE reloads each selected class once after startup packages load and
before the game driver starts. **The entire class reads its config.**
Other keys in the same section can override compiled defaults too.
Select only the classes you need, up to 32 distinct names across the whole profile.
Existing instances, previously copied values and saved objects can keep
their old settings. Restart through Mod Manager after rebuilding and
applying. Leave `SeekFree` enabled.

If the session log says `config unavailable`, check the edition and any
script changes affecting that class. BSSE validates all selected classes
before applying the first reload. Remove the incompatible selection or
correct the script and rebuild. To stop using BSSE, clear every selection
and remove any native plugin. Restore originals before switching back to
an ordinary profile. Keep a backup of the private saves.

### Private settings with BSSE

In a BSSE mod, leave **Player INI fragment** components ungrouped.
Mod Manager applies `User.ini` and `Bioshock.ini` changes to the
[private profile](../08-BSSE/07-Packaging-and-Launching.md#find-the-private-profile)
by default. If the player selects **Use regular data** and applies the
set, changes go to the ordinary player files instead. [Back up your settings and saves](../02-Level-Design/06-Build-Save-Bake-and-Play.md#protect-your-settings-and-saves)
before switching.

This `User.ini` fragment registers a context and binds F9 inside it.
Replace `CheckTriple` with an `exec` command your mod provides. The
context only responds while your script has it active.

```ini
[Engine.Input]
Contexts=SamplePanel

[SamplePanel]
F9=CheckTriple
```

BSSE builds append context names to the existing list. Include only
your new names. Test what happens when a player holds a key while the
context changes. A release can still reach gameplay.

For BSSE, declare preloads on the plugin. A fragment that edits
`[Startup] PersistentPackages` will fail the build. See
[Preload a script package](../08-BSSE/06-Startup-and-World-Visits.md#preload-a-script-package).

### Modal input availability

A key binding runs a command in an active input context. If you need
a [custom panel](07-Flash-Patches.md#add-a-standalone-flash-panel) to take
control of input until it closes, a BSSE plugin can capture and release
the controls. This requires a native plugin even when an action calls
UnrealScript. [Build Storage](../08-BSSE/04-Calling-a-Plugin-from-UnrealScript.md#build-storage)
to try both callback types.

Include an ungrouped `inputContext` in your project.
Use a matching SDK, Mod Manager and runtime with `input.modal@1.0`.
Controller support is experimental on both editions. Edit the project
file with SDK Manager closed. This component assumes a generated scalar
service with a `static final function Choose(int Code)` stub in
`ShockGame.PanelPort` and a corresponding native implementation.

```json
{
  "kind": "inputContext",
  "input": {
    "version": 1, "mode": "modal", "requires": "input.modal@1.0",
    "id": "Panel", "displayName": "Storage",
    "actions": [
      {
        "id": "Accept", "displayName": "Take", "trigger": "press",
        "handler": {"native": "ShockGame.PanelPort.Choose", "code": 1},
        "keyboard": ["E", "Enter"], "mouse": ["LeftMouse"], "controller": ["XENON_A"]
      },
      {
        "id": "Cancel", "displayName": "Close", "trigger": "press",
        "handler": {"native": "ShockGame.PanelPort.Choose", "code": -1},
        "keyboard": ["Escape"], "mouse": ["RightMouse"], "controller": ["XENON_B"]
      }
    ]
  }
}
```

For an UnrealScript action, replace `native` with `script` and give the
qualified name of a [startup export](../08-BSSE/06-Startup-and-World-Visits.md)
taking one integer and returning void. Each action has one handler.
Keep all three device lists. Use empty arrays for unused devices.
Reserve Escape and XENON_B for Cancel. The manager installs the bindings
in the selected profile. Leave names starting with `BSI_` to the manager.

[Capture the panel](../08-BSSE/09-Native-API-Reference.md#modal-input) when
the player uses your object. The raw fragment above works independently
and leaves your script responsible for releasing held controls.

## Replace media

Choose **Media replacement**. Select your `.bik` movie, `.swf` interface
or `.fsb` sound bank and the matching **Retail file**. Replace each file
once per mod. With a BSSE plugin, leave each component ungrouped and
match the retail path exactly, including case. In ordinary profiles the
last enabled replacement for each file wins.

- **Bink movies.** For BSSE use `BIKi` on either edition or `KB2j` on
  Legacy. Small clips can stall Legacy, so a Legacy BSSE movie must be
  at least 144 KiB. If needed, re-encode with more frames or a higher
  resolution. Match the original framing and audio tracks. Play the
  movie in game and check that it finishes or loops as intended.
- **Sound banks.** Use FSB3.1 for 2007 and FSB5 version 1 for Legacy.
  Keep the sample count, names and order. The game selects sounds by
  position. Trigger each changed sound in game to check that the right
  recording plays. A name check cannot catch audio in the wrong slot.
- **Flash interfaces.** Keep the names the game uses to call the
  controls. Test the affected menus and HUD in game.

### Include a Flash HUD with a BSSE plugin

For new vector artwork, add an ungrouped **Media replacement** to the
project containing your DLL. Use the exact game path, including case.
For example, the keyboard and mouse HUD on Legacy uses this component.

```json
{
  "kind": "mediaReplacement",
  "source": "HUDPC.swf",
  "target": "ContentBaked/pc/FlashMovies/HUDPC.swf"
}
```

For 2007 use `Content/FlashMovies/HUDPC.swf`. The controller HUD uses
`HUDRadial.swf` in the same folder. Give each movie its own component
and use inputs for the selected edition. You can include a
[Flash patch](07-Flash-Patches.md) for a different movie, such as
`pausePC.swf`, in the same project.

Supply an uncompressed FWS version 6 movie up to 128 MiB. Build and
import check its structure. They cannot tell whether the HUD still
works. Preserve the instance names, ActionScript methods, frame labels,
shared symbols and game-specific bitmap records the original uses.
The SDK does not convert a Flash editor export into a game movie.
Leave Legacy's `.swf.gsc` files in place. New vector shapes can render
with those caches present. Test any changes to existing cached artwork
separately.

Test with the matching Mod Manager and BSSE runtime. Check your plugin
log, the new artwork and the original controls in one session. Relaunch
and test each input mode you support. Restore originals and check that
the stock HUD returns. A whole replacement puts the entire movie into
the archive. Keep tests based on retail movies local and distribute
only content you have permission to share.

## Replace a texture

1. Choose **Texture replacement**. Under **Retail texture**, type or
   select `Package.Object`. Only listed textures can be replaced this way.
   The change affects every map that uses the same texture.
2. Check the size, format and minimum number of mip levels. For example,
   `Int_Lighthouse.Door_DIF` needs `1024x1024-DXT1-6` on 2007 and
   `2048x2048-DXT1-5` on Legacy. Count the largest image as the first level.
3. Export a single 2D DDS with those dimensions and format. A full mip
   chain works. DXT1, DXT3 and DXT5 correspond to BC1, BC2 and BC3.
   Use unsigned BC5 for 3DC and BGRA channel order for 32-bit color.
4. Select the DDS as **Source file**. Add one component per texture.
   Test it close up and at a distance. The small images stored in the
   map stay original and can appear at a distance or during loading.

The later texture replacement wins for each matching record. A 2007
replacement map with its own texture data can override the change.

If you already have a `.bcf` fragment, you can select it instead of a DDS.
Keep its `.blk` files at the relative paths it lists. Each append item
needs the exact `layout=` value shown for the texture. Rebuild older
fragments before use.

## Check the result

Build the project for the same edition as the source assets. In a
[test profile](09-Testing-with-Mod-Manager.md), check the setting, sound
or texture in game. Disable the mod, apply again and compare. For
a key binding, try every input context you changed and check that
restoring the profile keeps unrelated settings.

---

[Previous · BSSE Deployment](05-BSSE-Deployment.md) | [Mod Development](README.md) | [SDK Guide](../README.md) | [Next · Flash Patches and Panels](07-Flash-Patches.md)
