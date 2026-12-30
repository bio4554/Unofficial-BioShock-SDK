# Your First Mod

[SDK Guide](../README.md) / [Mod Development](README.md)

Turn one map into an archive you can install, play and remove.
SDK Manager builds the archive. Mod Manager adds it to Library
and applies the chosen mods when you play. See the
[player guide](../Mod-Manager.md) or press **F1** in Mod Manager
for help with the current step.

In SDK Manager,
[choose the game and finish setup](../01-Getting-Started/02-Setup.md#choose-the-game) first.
Use separate projects for BioShock 2007 (GOG or Steam) and Steam Legacy
Edition (build 29852, English). Bake and compile in the matching workspace.

| File | What to do with it |
| --- | --- |
| `.bsproject` | Keep it with your work. It lists the files to pack. Back up those files and your editable sources too. |
| `.bsmod` | Test this archive and give it to players. Mod Manager reads it directly. |

## Pack your first map

This example adds a level called Harbor. Start with a saved `.unr` map
that you can open in the editor. If you already have a baked `.bsm`, use
[Add a baked map](03-Maps-and-Campaigns.md#add-a-baked-map) in place of steps 3 and 4.

1. In SDK Manager, click **Mod projects**, then **New**. On **Details**,
   enter `Harbor` for **Mod name**, `myname.harbor` for **ID**, `1.0.0`
   for **Version** and your name for **Author**. Replace `myname` with
   your own prefix.
2. Click **Save**. Save `Harbor.bsproject` in a working folder outside
   the game and SDK, for example `C:\Mods\Harbor`.
3. Close the project window. Copy your working map into the same folder
   as `Harbor.bsproject`. In UnrealEd, open `Harbor.bsproject`, choose the map and
   [build and save the level](../02-Level-Design/06-Build-Save-Bake-and-Play.md#the-build-menu).
   Choose [File > Bake for mod](../02-Level-Design/06-Build-Save-Bake-and-Play.md#bake-for-mod).
   Select `Harbor.bsproject`, enter `Harbor` for the map name and click
   **Bake**. Check the editor log.
4. In **Mod projects**, click **Open...** and reopen `Harbor.bsproject`.
   On **Components**, check that `Harbor.bsm` appears once. To check the
   path or set **Map title**, select the row and click **Edit...**.
   The same row includes any generated English voice companion and
   map-specific texture data.
5. On **Details**, choose **Playable** for **Mod type**. Set **How to start**
   to **Specific level** and choose **Harbor**. If your mod starts through
   New Game, use [Game menu](03-Maps-and-Campaigns.md#choose-how-to-start) instead.
6. Click **Build** to save and pack the project. Choose **Save a copy**
   if you want to keep the original project file. Look for
   `Build succeeded` and the archive path on
   **Build results**. Building leaves the game and mod library unchanged.
7. Check the archive name and location below before installing it.

The archive is beside the project under `Build\bioshock-2007\` or
`Build\bioshock-legacy\`. With the example ID, the file is
`myname.harbor-1.0.0.bsmod`. A failed build leaves the previous archive
in place. Check the result before you share a file that already existed.

For a mod without a map, do steps 1 and 2 with your own details. Add the
[components](02-Mod-Projects.md#choose-the-components) you need, choose the
[mod type](02-Mod-Projects.md#describe-your-mod-for-library) and continue at step 6.

## Check the result

Back up your saves. Open Mod Manager, choose **Add mod** and
[test the archive](09-Testing-with-Mod-Manager.md#test-the-archive).
Check the game folder and starting level, then choose **Play**.
Check that Harbor opens at the intended PlayerStart and that its
textures appear. Adding a map alone leaves the New Game menu unchanged.

Quit the game and play your previous setup or [restore the original
files](09-Testing-with-Mod-Manager.md#restore-the-game). Keep the project
and its inputs for the next build. Share the tested `.bsmod` and include
the [Mod Manager download link](10-Publishing-Updates.md#where-to-send-players)
in your instructions for players.

---

[Previous · UCC Commandlet Reference](../06-UnrealScript-and-UCC/03-UCC-Commandlet-Reference.md) | [Mod Development](README.md) | [SDK Guide](../README.md) | [Next · Mod Projects](02-Mod-Projects.md)
