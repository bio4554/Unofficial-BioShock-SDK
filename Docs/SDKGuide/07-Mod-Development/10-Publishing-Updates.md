# Publishing Updates

[SDK Guide](../README.md) / [Mod Development](README.md)

For a first release, build from the project you tested. Copy the resulting
`.bsmod` to a release folder and keep a copy of that version. For each
edition, distribute the archive from its own `Build\<target>` folder.
Use separate download labels if both files have the same name.

## Where to send players

Include the standalone BioShock Mod Manager link next to your `.bsmod`
download. Tell players which version of Mod Manager you tested, especially
if your mod uses BSSE. You can copy this note into your mod listing.

> Download and run the standalone setup program (`.exe`) from
> [BioShock Mod Manager on GitHub](https://github.com/bio4554/BioShock-Mod-Manager).
> You'll find a link to the player guide there too. You don't need the SDK.
>
> Close BioShock and back up your saves. In Mod Manager, choose
> **Library > Add mod** and select the `.bsmod` file without unpacking it.
> Check the game edition and any required mods, then choose **Play**.

## Give players enough to test

- State the edition, language or build restrictions, mod version and required
  mods with their minimum versions. Identify optional groups and conflicts.
- Set the [mod type](02-Mod-Projects.md#describe-your-mod-for-library).
  Describe the first visible change. Say whether **Play** opens a level
  directly or players should choose **New Game**. For menu changes,
  list the input modes and difficulty paths you tested.
- State any save compatibility limits. Ask players to back up saves and
  use **F1** in Mod Manager for installation, mod sets and recovery.
- For a native plugin, identify the matching BSSE kit and the
  DLL hash players should verify. Keep the shared runtime out of the mod.

## Share an update

1. Keep your project ID and increase **Version**. Bake changed maps and
   compile changed scripts again. Reopen the project after a mod bake.
   **Build** compiles classes listed in `compile`. For prebuilt inputs,
   update the selected `.bsm` or `.u` file before building.
2. Build and test the new archive with just its requirements enabled.
   Check that each level starts and each change works. Switch back and
   check that the original game still works.
3. Share the tested `.bsmod`. Tell players the edition, version, required
   mods, known conflicts and how to see the changes. For a new map, give
   the name to choose if prompted. Keep the `.bsproject`, sources,
   clean compiles and bake folders for the next update.

## Check the upgrade

Test an upgrade from the previous archive as well as a clean install.
Replacing the mod changes the shared library for that edition. Choose
**Play** again. Check the new review, starting point, groups and
dependencies. Even a same-version replacement can change the files.
Restore the original setup after testing. If you need to roll back,
reinstall the earlier archive and apply again.

For a [mod settings INI](06-Settings-and-Assets.md#ship-your-own-ini),
change one option as a player before installing your update. Leave a
second option untouched. Check that the player's edit survives and
that the second option picks up its new default. Document removed
keys, renamed settings and valid ranges.

Keep the `.bsproject`, sources, bake inputs and any original verification
files private. A player archive cannot recreate the editable project.

---

[Previous · Testing with Mod Manager](09-Testing-with-Mod-Manager.md) | [Mod Development](README.md) | [SDK Guide](../README.md) | [Next · Project Format Reference](11-Project-Format-Reference.md)
