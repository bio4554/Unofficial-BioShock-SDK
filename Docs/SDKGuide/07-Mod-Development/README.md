# Mod Development

[SDK Guide](../README.md)

A mod can change one setting, replace a sound or add an entire campaign.
Use **SDK Manager** to describe and build the mod. Use **Mod Manager**
to try the result as a player would. Start with [Setup](../01-Getting-Started/02-Setup.md)
for the edition you want to change.

## From project to play

1. **Describe the mod.** In [Mod projects](02-Mod-Projects.md), save a
   `.bsproject` in a writable folder outside the SDK and game. Keep your
   source files with it. Each [component](02-Mod-Projects.md#choose-the-components)
   tells the builder what to include and how to use it. For example, to
   change a sound bank, add a [Media replacement](06-Settings-and-Assets.md#replace-media)
   and choose **Game modification** as the [mod type](02-Mod-Projects.md#describe-your-mod-for-library).
   You can skip map editing and baking.
2. **Build the archive.** Choose **Build** and check **Build results** for
   the new `.bsmod`. Test this file before sharing it. If you need new
   classes or settings while editing a map, [Build for Editor](02-Mod-Projects.md#build-for-editor)
   prepares them for UnrealEd. You still need to bake the map and build
   the archive.
3. **Add the archive.** [Back up your saves](09-Testing-with-Mod-Manager.md#test-the-archive).
   In Mod Manager, choose **Add mod** and select the archive. **Keep for
   later** adds it to **Library** without changing the game.
4. **Apply and play.** Only run native plugins you trust. Choose **Play**
   in Library and review any skipped changes. Mod Manager applies the
   mod and its requirements to the selected game folder and starts BioShock.
   Check the result where you expect the change. For a sound, trigger
   the event that plays it. For a menu edit, start at the game menu.
5. **Restore after testing.** Quit the game. [Restore originals](09-Testing-with-Mod-Manager.md#restore-the-game)
   undoes managed changes and keeps your downloads, mod sets and saves.
   You can also apply your previous set. A save can still need its mods.

To try several mods together, [create a mod set](09-Testing-with-Mod-Manager.md#check-a-combination).
A set records your choices for one game folder. In **Manage mods**, check
[Conflicts](08-Dependencies-and-Groups.md#read-conflicts-before-applying)
for changes that lose or get skipped. After changing the order or enabled
mods, choose **Apply mods**. **Play installed** starts the last applied
version. Press **F1** in Mod Manager for help with these controls.

If you change your source files, rebuild the archive, add the new copy
and apply it again. Changing only the mod set needs no rebuild.

When you share the tested `.bsmod`, include a link to
[BioShock Mod Manager](https://github.com/bio4554/BioShock-Mod-Manager).
Players can get the standalone installer and read the
[player guide](../Mod-Manager.md) there.
See [Where to send players](10-Publishing-Updates.md#where-to-send-players)
for a short note you can copy into your mod listing.

## Choose a task

- **First build** — [Pack one map](01-Your-First-Mod.md), then [test it in a fresh profile](09-Testing-with-Mod-Manager.md#test-the-archive).
- **New Game** — [Connect your maps](03-Maps-and-Campaigns.md#connect-a-campaign) and [try the BioFlash examples](07-Flash-Patches.md#try-the-included-menu-project).
- **Standalone scripts** — [Choose a package](04-Script-Packages.md#choose-a-package), [build from source](04-Script-Packages.md#build-scripts-outside-the-sdk) and [decide how your code starts](04-Script-Packages.md#how-your-code-starts).
- **Settings and controls** — [Choose where a setting belongs](06-Settings-and-Assets.md#choose-a-settings-file) before editing an INI.
- **Menus and panels** — [Choose a Flash component](07-Flash-Patches.md#choose-a-flash-component) for a menu command, artwork or a new screen.
- **Gameplay changes** — [Decide when to use the BioShock Script Extender (BSSE)](../08-BSSE/README.md#when-to-use-bsse) and [package a plugin](05-BSSE-Deployment.md) if you need one.
- **Testing** — [Choose the launch path](09-Testing-with-Mod-Manager.md#choose-the-launch-path) for your changes.
- **Existing project** — [Look up a field](11-Project-Format-Reference.md), [diagnose a build failure](02-Mod-Projects.md#if-the-build-fails) or [check conflicts](08-Dependencies-and-Groups.md#read-conflicts-before-applying).

## Reading order

1. [Your First Mod](01-Your-First-Mod.md) — Turn a saved level into a playable archive.
2. [Mod Projects](02-Mod-Projects.md) — Choose IDs, organize inputs, build in SDK Manager or PowerShell and resolve errors.
3. [Maps and Campaigns](03-Maps-and-Campaigns.md) — Add new levels, replace retail maps and choose a starting map.
4. [Script Packages](04-Script-Packages.md) — Use binary or source inputs and arrange startup.
5. [BSSE Deployment](05-BSSE-Deployment.md) — Choose a startup reload or package a plugin with maps and scripts.
6. [Settings and Assets](06-Settings-and-Assets.md) — Change INIs, replace media and supply textures.
7. [Flash Patches and Panels](07-Flash-Patches.md) — Connect a new screen to UnrealScript or edit existing menu commands.
8. [Dependencies and Groups](08-Dependencies-and-Groups.md) — Declare requirements, order mods and handle conflicts.
9. [Testing with Mod Manager](09-Testing-with-Mod-Manager.md) — Test Library starts, combine mods, use F4 and restore the game.
10. [Publishing Updates](10-Publishing-Updates.md) — Test upgrades and tell players what changed.
11. [Project Format Reference](11-Project-Format-Reference.md) — Check JSON fields, supported components and generated output.

## Related topics

- [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md)
- [UCC and Script Packages](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md)
- [BSSE](../08-BSSE/README.md)
