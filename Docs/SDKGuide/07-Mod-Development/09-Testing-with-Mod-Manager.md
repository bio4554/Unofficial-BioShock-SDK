# Testing with Mod Manager

[SDK Guide](../README.md) / [Mod Development](README.md)

Test the finished archive in **Library** to check what players get.
Use the exact archive from **Build results**.

- To check a menu, setting or sound, use **Play** in Library and try
  the affected feature. For a map, choose the level to test it directly.
- To test with other mods, use a **mod set**, a named combination for one
  game folder. The command line and SDK test confirmation call it a
  profile. Use **Manage mods** to check order, groups and conflicts.
- [Play Map in UnrealEd](../02-Level-Design/06-Build-Save-Bake-and-Play.md#play-a-project-build)
  tests a working map temporarily. For the archive test, match the
  dependencies, groups, order and pins you used in the editor build.

Use a Mod Manager that supports your [archive format](11-Project-Format-Reference.md#check-the-output).
Gameplay hooks require format 4, for example.

## Test the archive

Back up your saves first. Ordinary mod sets share saves within each
edition. Under Documents, copy `Bioshock\SaveGames` for 2007 or
`BioshockHD\BioShock\SaveGames` for Legacy to a safe folder. Keep a copy
of any earlier mod archive you need. Replacing a mod updates the library
for every mod set and installation of that edition, including both GOG
and Steam 2007.

Close the game. Reuse a separate test installation where possible. For Steam 2007
use the registered game folder. A copied executable can stop with Steam
error `0x02`. Keep Steam running for either Steam game.

### Start a map with Mod Manager

For a mod without a map, follow the same steps and skip the level choice.

1. Open `System\BioShockModManager.exe` from the main SDK folder for
   either edition. Press **F1** for help with the current step.
2. Choose **Add mod** or drop the `.bsmod` onto Library. Setup also
   offers optional Windows **Open with** integration. Double-click opens
   the archive when Mod Manager is your default for `.bsmod`. If another
   app is your default, Setup keeps it. Finish a pending review or file
   operation in the open player before expecting another import.
3. Check the cover and edition. If the game folder picker opens, choose
   **Play** beside the installation you want. Add any missing requirements.
   If asked how to play, choose the level for a direct test or **Game menu**
   to reach a campaign through **New Game**. Use **Keep for later** to
   leave the download in Library without applying it.
4. Review the first start. Check any skipped changes, native DLLs and
   affected saves. Choose **Play** and verify the opening location,
   controls and first visible change. Leave the manager open until you quit.
5. Choose **Play** on the same tile. An unchanged, reviewed setup can
   start immediately after fresh checks. Switch to another setup and
   back. Verify the destination each time and check **Active** for that
   installation. Changed downloads or requirements need another review.

With three or more tiles, choose **All games** to filter by edition.
Point to a tile or focus it with the keyboard to reveal **Play**.
Click anywhere on the tile to play. Use the three dots to open details
without launching. **Library options** lets you try
another start or hide the tile for one installation. Choose **Show in
Library** in **Manage mods** to bring a hidden download back. Removing a
download affects the shared library. Keep the packed file for rollback.

### Choose the launch path

| Action | What it checks |
| --- | --- |
| **Play** in Library | The selected mod or set, its requirements and [chosen start](03-Maps-and-Campaigns.md#choose-how-to-start). |
| **Play installed** in Manage mods | The last applied files. To test pending edits, choose **Apply mods** first. |
| **Play map** in Manage mods | A specific applied map and its launch switches. This skips the menu, so it cannot verify a New Game patch. |
| **Test in game** in SDK Manager | A new build followed by an optional install, apply and normal launch in the SDK test profile. |

For a native plugin, start with the mod and its required dependencies.
In the [early access player](../08-BSSE/07-Packaging-and-Launching.md#combine-independent-mods-in-the-early-access-player)
test with the other mods you expect players to use. Play runs the DLLs
without asking by default. You can [require approval on every launch](../08-BSSE/07-Packaging-and-Launching.md#require-approval-on-every-launch).
Check the [private save location](../08-BSSE/07-Packaging-and-Launching.md#find-the-private-profile)
after Apply if you use private settings and saves.

Ordinary mods use the edition's shared saves. Mod Manager tracks saves
created or overwritten while it monitors play. Keep your own backups.
A matching set name alone cannot guarantee save compatibility.

### Check a combination

Choose **Create mod set** and select mods for one game folder. Use **Show
utilities** to include supporting mods by hand. Review **Included mods**
and confirm each required mod appears once before its dependents. Choose
the start independently of order. Name and save the set, then play it.

Open **Manage mods**, choose the game folder and use the mod set menu
to select the same set. Try **Move up** or **Move down**, then check
[Conflicts](08-Dependencies-and-Groups.md#read-conflicts-before-applying).
Apply the desired result. Recheck the winner and start after an update.
Renaming preserves a private BSSE campaign. Duplicating copies choices
and starts a separate private campaign. Deleting a set keeps downloads
and saves. Recreating its name does not reconnect the earlier campaign.

### Test in game with F4

For repeated tests that start the game normally, close the game and
Mod Manager. In **Mod projects**, press **F4** (**Test in game**).

1. The SDK saves and builds the project. Check the game folder, ID and
   profile in the confirmation. The example uses `SDK myname.harbor`.
   Long profile names are shortened.
2. Choose **No** to keep just the archive. If you need other mods, use
   **Manage mods** to create or select that mod set and enable the
   required mods there. Close Mod Manager and press **F4** again.
3. Choose **Yes** to install and enable the mod. The SDK creates or reuses
   the profile, applies the entire profile and starts the game normally,
   even if **How to start** suggests a specific level in Library.
4. The profile stays applied after you quit. Open Mod Manager to use
   **Play map** or to reapply your previous profile.

If the test stops, read **Build results**. **Stop after step** waits for
the current step to finish. Completed steps stay in effect. Check the
same game folder in Mod Manager before you try again.

## Restore the game

With the game closed, choose **Play original game** in Library, check the
installation and review **Restore and play** if prompted. To restore
without starting the game, open **Manage mods** for that folder and
choose **Game files** > **Restore originals**. Restoring puts back game
files and keeps downloads, sets and saves. Saved games can still need the
mods that created them.

If interrupted, reopen the same installation and choose **Review recovery**.
Discard a preparation if writing never started. Otherwise finish recovery
before playing. Keep backups and temporary files intact. Restore each
installation before uninstalling Mod Manager.

To return to a previous set, select it and choose **Apply mods**.
If you replaced a library entry, install the saved earlier archive first
to get that exact version back. Back up saves before accepting any warnings.
Check that your test changes are gone.

## When a test fails

| Symptom | Next check |
| --- | --- |
| The build failed | Read the first message in [Build results](02-Mod-Projects.md#if-the-build-fails). A previous archive can still exist. |
| Apply stops | Check the edition, required versions, order, dropped groups and [conflicts](08-Dependencies-and-Groups.md#read-conflicts-before-applying). |
| The game starts without your changes | Check the selected game folder, installed archive version and applied profile. Apply again after replacing an archive. |
| The map is missing from **Play map** | Enable the mod and group, check the winning replacement, then reapply. |
| New Game starts on the original map | Check the active input mode, its movie and difficulty branch. Launch with **Play** and check both patches. |
| The manager reports changed game files | Stop and review **Game files** before attempting a repair. Preserve personal changes and read the recovery instructions in **F1**. |

---

[Previous · Dependencies and Groups](08-Dependencies-and-Groups.md) | [Mod Development](README.md) | [SDK Guide](../README.md) | [Next · Publishing Updates](10-Publishing-Updates.md)
