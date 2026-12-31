# BioShock Mod Manager

Play a downloaded mod, combine several mods or switch back to the original
BioShock. You need the game on your PC and a `.bsmod` file for your edition.
You can play without installing the SDK.

**[Get BioShock Mod Manager from Releases](https://github.com/bio4554/BioShock-Mod-Manager/releases)**.
Under **Assets**, download and run `BioShockModManager-<version>-Setup.exe`.
The SDK already includes Mod Manager, so you can skip the download if
you have it. Open **BioShock Mod Manager** from the Windows Start menu.

[Play your first mod](#play-your-first-mod) ·
[Play without mods](#play-without-mods) ·
[Combine mods](#combine-mods) ·
[Change settings](#change-mod-settings) ·
[Update or remove a mod](#update-or-remove-a-mod) ·
[Check plugins](#before-running-a-plugin) ·
[Find your saves](#find-your-saves) ·
[Fix a problem](#fix-a-problem)

## Play your first mod

### Check your game and back up your saves

Get the `.bsmod` from a source you trust. Check the edition on the download
page, along with any required mods and instructions for starting the game.
If the download came in a ZIP, extract the `.bsmod` file. Leave the
`.bsmod` itself packed.

**Close BioShock and copy your save folder somewhere safe.** Open
**Documents** in File Explorer and find the folder for your game.
Ordinary mods share your usual saves. Keep a spare save slot for your
modded game. Restoring game files cannot undo an overwritten save.

| Game | Save folder under Documents | Look for these folders inside the game installation |
| --- | --- | --- |
| BioShock (2007) from GOG or Steam | `Bioshock\SaveGames` | `Builds` and `Content` |
| BioShock Legacy Edition from Steam, build 29852 with English content | `BioshockHD\BioShock\SaveGames` | `Build` and `ContentBaked` |

For Steam, keep Steam running and use the installation it manages.
Older Remastered builds are unsupported. Mod Manager requires x64-compatible
Windows 10 version 1803 or later, including Windows 11, and Direct3D 11
feature level 10.1 or higher.

If you've customized controls or edited files, [back up your settings](#back-up-settings-and-private-campaigns)
and keep a copy of your edits outside the game folder before playing.
If the mod includes a plugin, [check the approval setting](#before-running-a-plugin)
first. Plugins can run without a separate prompt.

### Add the download and start the game

1. In **Library**, choose **Add mod** and select your `.bsmod`, or drop
   it onto the window. If you land back in Library, point to the mod's
   tile and choose **Play**.
2. If you see a list of games, check the path and choose **Play** beside
   the copy you use. If yours is missing, choose **Browse for game** and
   select the folder described above.
3. If the mod needs another download, get the required `.bsmod` for
   the same edition. Use the **Add** button in the message to select it.
4. If asked how to play, follow the mod's instructions. Choose **Game menu**
   for normal startup or a campaign that begins through **New Game**.
   Choosing a level opens it directly and skips the menu. Even a single
   level can be part of a campaign.
5. Review the first launch. **Details** shows the folder and mod versions.
   Stop if a [save warning](#if-you-see-a-save-warning) names a save you
   need or you don't recognize a [plugin](#before-running-a-plugin).
   **Keep for later** leaves the download in your library.
6. Choose **Play** to apply the mods to the game folder and start BioShock.
   If the campaign starts from the menu, choose **New Game** in BioShock.
   Look for the starting location or change described on the download page.
   Leave Mod Manager open until you quit BioShock so it can track new
   and overwritten saves.

**Active** shows which setup is installed for that game folder. Quitting
BioShock or closing Mod Manager leaves those files in place.

### Play again or change where you start

Choose **Play** on the same tile to return to that setup. To switch,
quit BioShock and play another tile. Clicking a tile can start a previously
reviewed setup immediately. Use the **three dots** to see details without
launching. Updates and new warnings can bring back the review.

If you landed in the wrong place, open the three dots and choose
**Library options**. Change the start for that game folder or choose
**Use default**. For a mod set, choose **Start options** instead.
To load a saved campaign through the menus, choose **Game menu** and
load your save in BioShock.

> **Want to make your own mod?**
> [Download the Unofficial BioShock SDK](https://github.com/bio4554/Unofficial-BioShock-SDK/releases)
> to build a new level, change how the game plays or give a familiar
> part of Rapture a new look. The included guide walks you through
> making your first mod and sharing it as a `.bsmod` file.

## Play without mods

Quit BioShock. In Library, choose **Play original game**. If asked, choose
your game folder. When mods are installed, review the changes and choose
**Restore and play**. Your downloads, mod sets and saves stay available.
Load a save you know works with the original game.

To restore without launching, choose **Manage mods**, open the game
folder and choose **Game files > Restore originals**. This restores
files and settings changed by Mod Manager and removes its additions.
Files you installed by hand can remain. Choose **Check all files**.
Look for **Files verified** and **0 modded**. The manager can also
verify a modded game, so check both.

**Before moving the game or uninstalling Mod Manager**, restore every
game folder you've changed. Uninstalling the app leaves applied mods
in place. Keep your [manager data](#back-up-settings-and-private-campaigns)
if you want to keep your library, backups and private campaigns.

## Combine mods

Playing a second tile switches setups. To play two mods together, save
them as a **mod set**. For example, to play a campaign with a texture
pack, add both downloads, then play the set each time you return to
that campaign.

1. In **Library**, choose **Create mod set**. Select the campaign, then
   the texture pack for the same edition. Mod Manager includes required
   mods automatically if available. **Show utilities** reveals supporting
   mods you can add yourself.
2. Choose **Review combination** and select the game folder if asked.
   Check **Included mods** and choose where to start. If the campaign
   uses **New Game**, choose **Game menu**.
3. Choose **Name mod set**, enter a name you'll recognize and choose
   **Save mod set**. Saving leaves the game unchanged.
4. Choose **Play** on the new set. Review the included mods and any
   skipped changes. To change the selection later, open the three dots
   on the set and choose **Edit mod set**.

**Changes pending** means your edits haven't reached the game yet.
Play the set to use them. In **Manage mods**, **Apply mods** writes
your selection without launching. **Play installed** starts the last
applied setup while your edits are still pending.

### When two mods change the same thing

Open **Manage mods**, choose the game folder and select your set from
the **Mod set** menu. Open **Conflicts** to see which changes win.
Use **All changes** to see what each mod contributes.

- **Wrong replacement.** Mods load from top to bottom. If two packs
  replace the same texture, move the one you want lower with **Move down**.
  Keep required mods above the mods that need them.
- **One script change should win.** If **Pin** is available, pick the
  winner for just that entry. **Use load order** removes the pin.
- **A feature is missing.** A mod can group changes that need to work
  together. Losing one change can skip the entire group. Check **Optional
  groups** on the mod and the skipped changes in **Conflicts**. Only
  choose **Apply with skips** if you can play without the listed changes.

Check **Conflicts** again after edits. If two changes can't work together,
disable one mod or optional group, or put the mods in separate sets.

## Change mod settings

Some mods let you edit a settings file (`.ini`). Play or apply the setup
once to create your copy, then close BioShock.

1. Open the three dots on the mod or set in Library and choose
   **Mod settings**. Choose the file if asked.
2. Use **View defaults** to see the original values. Choose **Edit
   settings**, change the values described by the mod's author, save
   as plain ASCII text and close the editor.
3. Play the same tile again, or choose **Apply mods** or **Reapply mods**
   in **Manage mods**.

Each game folder and set keeps its own copy. Edit the copy opened by
Mod Manager. Editing a second copy beside the game can create a conflict.
Use **Show folder** to back up your changes before **Reset to defaults**.

## Update or remove a mod

**Keep the old `.bsmod` before replacing it.** The standalone and SDK
copies of Mod Manager share downloads. Replacing a mod changes the
library for every set and game folder of that edition, including both
Steam and GOG 2007. This also applies when the version number stays the same.

To see removal options, click the **three dots** or right-click the mod's
tile. Choose **Remove mod** under the game folder you use. For a hidden
mod, open **Manage mods**, select the game folder and the mod, then choose
**Remove mod** near the top of its details.

| What you want | What to do |
| --- | --- |
| Update a mod | Back up your saves. Use **Add mod** with the new file, check the affected sets and choose **Replace**. Play the intended set and review the changes. To go back, add the old file the same way. |
| Stop using one mod in a set | In **Manage mods**, choose the set and disable mods that require it first. Select the mod, choose **Remove mod > Disable in this set**, then **Apply mods**. If nothing is left enabled, choose **Restore originals**. |
| Uninstall all applied mods in one game folder | For an applied mod, choose **Remove mod > Restore originals**. Review the changes before confirming. Your downloads, sets and saves stay available. |
| Hide a tile | Choose **Library options > Hide from Library**. Find the download in **Manage mods** and use **Library options > Show in Library** to bring it back. |
| Delete a set | Switch away from it or restore originals first. Use the set's three dots and choose **Delete mod set**. Downloads and saves remain. Read about [private campaigns](#find-your-saves) before deleting a set. |
| Remove the shared download | Restore or switch away from the mod in each affected game folder. Choose **Remove mod > Remove download**. This disables the mod in every set in the selected folder and leaves installed files in place. |

If another folder still uses the download, open that folder in
**Manage mods**. Remove the mod from sets that use it. If you played
it on its own, select the mod and choose **Release automatic setup**
after switching away or restoring. This keeps your choices and saves.

## Before running a plugin

Some mods use the **BioShock Script Extender (BSSE)**. The early access
version supports GOG 2007 build 127339 and Steam Legacy Edition build
29852. Steam 2007 supports ordinary mods only. Start BSSE mods through
Mod Manager. Launching BioShock directly skips BSSE.

A native plugin (`.dll`) runs with your Windows permissions and can
change or delete files. **Play runs plugins without a separate approval
prompt by default.** Only run plugins from authors you trust.

To check every launch, choose **Manage mods > Settings** and enable
**Ask for plugin approval at every launch**. This applies to both editions
and all sets using the same manager data. Check the mod, edition, plugin
ID and DLL against the download information. If the author provides a
SHA-256 checksum, compare it with the one shown. Choosing **No** for any
plugin cancels the launch. The applied files remain installed.

## Find your saves

Ordinary mods use the [regular save folder](#check-your-game-and-back-up-your-saves)
for your edition. Separate mod sets still share those saves.

BSSE uses private saves and settings by default. If your usual saves
seem to be missing, check the game folder and play the same tile you used
when you saved. **Rename** keeps the private campaign. **Duplicate mod set**
copies your choices and starts a separate private campaign. Reusing a
deleted set's name won't reconnect its saves.

To use compatible regular saves with BSSE, back them up first. On GOG,
run the original game once and quit normally. In **Manage mods**, open
the **Mod set** menu, select the set, choose **Use regular data** and
apply. Choose **Use private data** and apply to switch back. Switching
leaves both collections of saves where they are.

### If you see a save warning

Cancel and back up the listed saves before continuing. To resume that
playthrough, use the same mod versions, order, optional groups and pinned
changes. A different plugin or map can prevent a save from working.
If you need to set saves aside, move them to a safe folder outside
`SaveGames` with BioShock closed. Keep the backups until you've loaded
the right game and saved successfully in a different slot.

Mod Manager tracks saves made while it watches the game. Cloud sync,
older saves and launches outside Mod Manager can leave gaps. A missing
warning doesn't guarantee compatibility.

### Back up settings and private campaigns

Close the game and wait for save tracking to finish. Close Mod Manager.
Paste the appropriate path into the File Explorer address bar.

| What to keep | Where to look |
| --- | --- |
| Regular 2007 settings | `%APPDATA%\Bioshock` |
| Regular Legacy settings | `%APPDATA%\BioshockHD\BioShock` |
| Library, mod sets, original file backups and private campaigns | `%LOCALAPPDATA%\BioShockModManager` or your custom manager data folder |

Copy `Bioshock.ini` and `User.ini` with `BioShockModManager.settings.json`
if present. That last file helps the manager undo settings changes. Steam
and GOG 2007 share settings. Restore one before applying settings from
the other.

Back up the **whole manager data folder** and your
[regular saves](#check-your-game-and-back-up-your-saves) separately.
To locate one private campaign while it's applied, open
`ModManagerState.ini` in the game folder without editing it. Browse to
the path after `Store=`, open `BSSE` and find the folder whose name
matches the value of `PrivateKey`. Keep its `R` settings and `D\SaveGames`
together.

If you need an earlier save, look for `save-backups` beside
`save-history.json`. BSSE launches can create backup copies there.
With the game closed, move the current save somewhere safe and copy the
matching backup into its place. Load it with the same mods and save in
a different slot.

## Fix a problem

Press **F1** for offline help with the current task. Press **Esc** to
return. Use **Tab** to move between controls, the arrow keys to move
between tiles and **Enter** to activate the selected control.

| What happened | What to try |
| --- | --- |
| Double-clicking a `.bsmod` opens another app | Use **Library > Add mod**. Setup's optional **Open with** entry preserves an existing default. |
| A download is missing from Library | Clear any search or edition filter. Check **Manage mods** for hidden mods and utilities. If you added several files, read the report. Successful imports stay in the library. |
| A mod needs an update or a requirement | Check the requested name and minimum version. Download the matching edition and add it. If the archive format is too new, update Mod Manager from [Releases](https://github.com/bio4554/BioShock-Mod-Manager/releases). |
| The game didn't start | Quit any running copy normally. For Steam error `0x02`, start Steam and select its registered game folder. Choose **Try again** to recheck the installed files. |
| A file or folder is busy | Close the program using it and retry. If an import failed, add the `.bsmod` again. |

### Recover an interrupted change

Leave the backups and temporary files in place. Close BioShock and reopen
the same installation in **Manage mods**. Under **Game files**, choose
**Review recovery**. If writing never started, choose **Discard preparation**.
If writing started, choose **Finish recovery**. Wait for it to finish,
then choose **Check all files** before you play.

### Repair changed or missing files

1. Quit BioShock. Open **Manage mods > Game files** for the affected
   installation and choose **Check all files**. Back up any manual edits
   before continuing. Applying or restoring can overwrite them.
2. If the backups are intact, choose **Restore originals** to play
   without mods. To keep your mods, go back to **Manage mods**, check
   the selected set and choose **Reapply mods**. Stop here if the
   file check now passes.
3. If a backup is damaged or missing, restore originals if possible,
   then close Mod Manager. In Steam, use **Properties > Installed Files >
   Verify integrity of game files**. In GOG Galaxy, use **Manage
   installation > Verify / Repair**.
4. After repair, reopen the same folder, check all files again and
   restore originals to finish cleanup before playing your mod again.
