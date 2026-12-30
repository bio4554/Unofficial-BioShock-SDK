# Packaging and Launching

[SDK Guide](../README.md) / [BSSE](README.md)

To package your own DLL, use [BSSE Deployment](../07-Mod-Development/05-BSSE-Deployment.md)
and the [project fields](../07-Mod-Development/11-Project-Format-Reference.md#native-plugin-fields).
Check your [service bits](09-Native-API-Reference.md#draft-contract) against the declaration. Keep
one plugin per archive. Build the archive for the same target as
the DLL. **Play starts the applied plugin without asking by default.**
Only install native code you trust. You can [require approval](#require-approval-on-every-launch)
before playing.

For the following examples use the [writable copy](01-Your-First-BSSE-Plugin.md#prepare-a-writable-copy)
for your edition. Restore originals before building.

## Try scripts and a bake

1. In the copied `Mixed` folder inspect the matching project and
   `Source`. `SampleProbe` calls `SampleRules.Adjust` in ShockGame.
   With a clean game, [build the scripts](../07-Mod-Development/04-Script-Packages.md#build-scripts-outside-the-sdk).

   ```bat
   cd /d "%WORK%\Examples\Mixed"
   "%TOOLS%\SDKManager.exe" --build-project "%CD%\%ED%.bsproject" "%WS%" "%GAME%"
   ```

2. Check for `new Class SampleRules`, a clean and edited ShockGame,
   `Edited\SampleTools.u` and `sample.mixed-1.0.0.bsmod` under
   `Build\<target>`. To run this code at startup, follow
   [Script Packages](../07-Mod-Development/04-Script-Packages.md#start-a-separate-script-package).
3. To add a map, open a working copy of your own level in the matching
   editor. Build it, fix errors and save the .unr. Choose
   [File > Bake for mod](../02-Level-Design/06-Build-Save-Bake-and-Play.md#bake-for-mod),
   select the copied Mixed project and use a new name such as `Harbor`.
   Check the bake log. Reopen the project in SDK Manager and verify one
   `Harbor.bsm` entry. Rebuild and [test the archive](../07-Mod-Development/09-Testing-with-Mod-Manager.md#test-the-archive)
   with **Play** in Library. Choose Harbor if asked how to play.
   Keep your editable map and source files.

## Play your map with Monitor

Start with a clean game after [removing Monitor](01-Your-First-BSSE-Plugin.md#disable-and-restore).
Keep the [Monitor DLL](03-Objects-and-Handles.md#build-monitor) you built for this edition.
Start with an unmodified copy of Mixed. Copy your inline `Harbor.bsm` into Mixed and
follow [BSSE Deployment](../07-Mod-Development/05-BSSE-Deployment.md#combine-a-map-scripts-and-a-plugin)
to save `Harbor.bsproject` there. Check for four components in one mod.
`SampleRules` changes ShockGame, `SampleProbe` builds into SampleTools,
`Harbor.bsm` supplies the new map and `Monitor.dll` observes possession.

```bat
cd /d "%WORK%\Examples\Mixed"
copy "..\Monitor\Monitor.dll" .
"%TOOLS%\SDKManager.exe" --build-project "%CD%\Harbor.bsproject" "%WS%" "%GAME%"
certutil -hashfile Monitor.dll SHA256
set "MOD=sample.harbor"
start "" /wait "%PLAYER%" --target %TARGET% --retail "%GAME%" --data "%DATA%" --install "%CD%\Build\%TARGET%\%MOD%-1.0.0.bsmod"
start "" /wait "%PLAYER%" --target %TARGET% --retail "%GAME%" --data "%DATA%" --apply
start "" "%PLAYER%" --retail "%GAME%" --data "%DATA%"
```

The last command opens Mod Manager. Choose **Manage mods**, select
the same game folder and check that the mod set menu shows **Default**.
Select **Harbor Monitor** and click **Play map**. Choose Harbor if asked.
The map and its switches
replace the entire `launch.txt` line for this launch.
Look for `monitor ready`, `map=Harbor`
and `possessed ShockPlayer` in the same new session log. This checks the
callback on your map. To exercise SampleTools, reference it in gameplay.
Quit the game and close Mod Manager before [restoring](01-Your-First-BSSE-Plugin.md#disable-and-restore).

Running the game executable directly or using UnrealEd's **Play Level**
starts the game without BSSE.

## Start a campaign from New Game

Follow [Connect a campaign](../07-Mod-Development/03-Maps-and-Campaigns.md#connect-a-campaign)
and the [menu example](../07-Mod-Development/07-Flash-Patches.md#try-the-included-menu-project).
Keep all maps, both menu patches and any startup package in the same
ungrouped mod as your plugin. A menu edit alone needs no DLL.

Set **Mod type** to **Playable** and **How to start** to **Game menu**.
Build the mod and add it to Library. With **Game menu**, Library keeps
valid switches such as `-nointro` from the private `launch.txt` and skips
the optional test map. For command-line Play or **Play installed**, remove
the map name or omit the file to reach the menu. Choose **Play**, then **New Game** and
a difficulty. **Play map** skips
the menu. Check that the first playable visit uses your default
PlayerStart. Save on a second map, return, then load that save and
check the destination. Follow the [return and reload checks](06-Startup-and-World-Visits.md#test-a-return-and-a-reload)
to verify one-time grants.

## Combine independent mods in the early access player

Use the player with the matching BSSE runtime for your edition. The
standalone and SDK players share the default manager data folder.
Back up your campaigns before changing the combination.

Build Logger, Monitor and Mixed separately for one edition. Add all
three archives to Library. Choose **Create mod set**, select all three,
review the order, choose the game menu and save. Choose **Play** on
the set. The review should list both DLLs. Look for both ready messages
in the same session log. Quit and use **Edit mod set** to remove Monitor.
Review the changed setup. Only Logger should report ready on the next launch.

Each DLL needs its own plugin ID. Each generated service needs its own
service ID and provider class. Put dependencies in the mod requirements.
Keep startup packages in the archive that owns them. A pin can choose a
compatible function body, but a generated provider must still own its
class. Ordinary mods can keep their optional groups. Leave groups blank
in each BSSE archive, including those with only class reload requests.

In **Manage mods**, select the game folder and use the mod set menu.
Select the set, choose **Use regular data** and apply to opt into compatible
Windows settings and saves. Choose **Use private data** and apply to return
to the private campaign. Switching never moves saves. Keep a separate
backup. If the manager reports different providers, restore their builds
and the original order, pins and groups before loading the save.

## Require approval on every launch

In Library, choose **Manage mods** > **Settings** and enable
**Ask for plugin approval at every launch**. The choice covers **Play**,
**Play map** and `--play` for both editions and every mod set using this
manager data folder.
A remembered Library review never replaces plugin approval.

For a command-line test, use the same `--data` folder when opening
Settings. You can also close Mod Manager and edit `settings.json` at
the root of that folder. The default folder is `%LOCALAPPDATA%\BioShockModManager`.
Add the following field to the existing object or use this complete
example for a new file.

```json
{
  "requireBsseApproval": true
}
```

Compare the edition, mod ID,
plugin ID, services, DLL path and full SHA-256 with your build.
Choose **No** on any DLL to cancel the whole launch and leave the profile applied.

Set the field to `false` or remove it to play without the prompt.
Use a JSON boolean. A quoted value like `"true"` stops the launch.
The launcher always checks the applied files, DLL hash and plugin
declaration. Windows permission prompts are unchanged.

## Find the private profile

After Apply, open `ModManagerState.ini` in the game folder without
editing it. Find the folder listed under `Store`, open its `BSSE`
subfolder, then open the folder named by `PrivateKey`. It contains
`R` for settings and `D` for saves. Put any local `launch.txt` beside
`R`. After Play, check the newest `session-*.log` in this same folder.
Match the time and plugin messages to your test.

## Keep ordinary play separate

Before testing, [back up both player folders](../02-Level-Design/06-Build-Save-Bake-and-Play.md#protect-your-settings-and-saves).
A private `--data` keeps manager files separate. BSSE redirects game
settings and saves to the private profile folder only on a BSSE
launch with private data selected. A DLL still runs with your permissions. Keep the private folder
after the test if you need those saves.

Applying Vanilla changes the installed files. Playing Vanilla, starting
the executable directly and using Play Level can all reach your regular
profile. For a vanilla check, use a separate test account or the
[temporary INI copies](../02-Level-Design/06-Build-Save-Bake-and-Play.md#protect-your-settings-and-saves)
for a menu-only check. Compare both Roaming and Documents against the
backups after exit. Keep any changed versions before recovering individual
bindings, display settings or saves.

---

[Previous · Startup and World Visits](06-Startup-and-World-Visits.md) | [BSSE](README.md) | [SDK Guide](../README.md) | [Next · Debugging a Plugin](08-Debugging-a-Plugin.md)
