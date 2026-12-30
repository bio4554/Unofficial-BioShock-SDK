# Maps and Campaigns

[SDK Guide](../README.md) / [Mod Development](README.md)

Use one map component for each level the player needs. For your first
bake, follow [Your First Mod](01-Your-First-Mod.md). Keep each editable
`.unr` file. The project consumes a `.bsm` for the selected edition.

## Add a baked map

If you used **Bake for mod**, the editor already added the component.
Reopen the project after each bake. Baking again with the same name
updates that row. If a bake fails, the row still points to the earlier bake.

Mod projects take the English `_int.bsm` companion. **Bake for mod**
updates the generated pair together. If the next bake needs no English
voices, it removes the previous generated companion from the row and
keeps the earlier files on disk. For a replacement with voices, choose
a retail map that already has an English companion, or use a new name.

To switch from a custom or edited companion to the generated voices,
clear **Optional _int map** in SDK Manager, save the project and bake
again. Keep the custom file if you need it later.

1. Use **New baked map** for a unique name such as `Harbor.bsm`. To
   replace a level, use **Retail map replacement** and select the
   **Retail map**. The [level name](../02-Level-Design/06-Build-Save-Bake-and-Play.md#the-level-name-rule)
   you baked must match the name the game loads.
2. Select the main `.bsm`. If you made a matching companion such as
   `Harbor_int.bsm`, select it under **Optional _int map** in the same row.
3. For an externalized bake on either edition, select that bake's merged `Catalog.bdc`
   under **Baked catalog**. Keep `HarborLevel.blk` beside the catalog.
   Start each mod bake from the clean game catalog. For an inline bake,
   leave **Baked catalog** empty. On either edition, leave it empty
   if the editor reports no new records. Keep each bake in its own folder.
4. Leave **Launch switches** empty for the usual `-nointro`. To suggest
   other options for direct launch, separate them with spaces, for example
   `-nointro -windowed`.

If two mods replace a level, the later active replacement supplies the
level, its companion and its map-specific texture data. If it omits an optional
file, the game uses the original where one exists.

Legacy map files can add new texture keys. Give each imported texture
a unique package and object name across maps you plan to use together.
If two active maps need the same new key, bake at least one with
**Stream new textures** off. To change a shared texture across the
game, use [Texture replacement](06-Settings-and-Assets.md#replace-a-texture).

## Choose how to start

On **Details**, choose **Playable** for **Mod type**. Set **How to start**
after adding the map components. Library uses this suggestion on the
first play. Players can change it in **Library options**.

| Goal | What to do |
| --- | --- |
| Open a room or replacement directly | Choose **Specific level** and select its installed name. This skips the menu. |
| Let players pick a level | Choose **Ask which level**. Add at least one directly playable level. |
| Follow the original story into an edited level | Use a retail replacement, choose **Game menu** and reach the level normally. |
| Start a campaign from New Game | Choose **Game menu**, add the opening level and [patch both New Game menus](07-Flash-Patches.md#try-the-included-menu-project). Test **Play**, then **New Game**. |

**Game menu** describes the start. You still need to supply the menu
patches or other changes that lead into your campaign. A direct map
test cannot verify that route.

For direct launch, omit the switches for `-nointro`. An explicit list
replaces that default. The supported switches are `-nointro`, `-windowed`,
`-fullscreen`, `-nosound` and `-language=int`. Choose at most one display
mode and list each switch once. Mod Manager supplies the installed map
name with `.bsm` for 2007 and without it for Legacy.

## Connect a campaign

1. Use a unique name for each new map. For **Bake for mod**, use letters,
   digits, underscores or hyphens. A name like `Harbor` works. Avoid the
   `_int` suffix. For a Legacy bake with external textures, keep the name
   within 63 characters and avoid `None`.
2. Place a default PlayerStart on the first map. Add a labelled start
   for each entrance you want to distinguish. Bake every destination
   into the same project or [require the mod](08-Dependencies-and-Groups.md)
   that supplies it.
3. Connect levels with `ActionChangeLevel`. Set `MapName` to the destination
   filename without `.bsm` and `StartLocationLabel` to the arrival PlayerStart's
   label. For revisits, use `persist=True` in both directions and
   [match each level label to its filename](#persistent-travel-and-level-labels).
   Check the [level scripting actions](../04-Level-Scripting/03-Scripting-Action-Reference.md).
4. Add the two [Flash patches](07-Flash-Patches.md#package-a-flash-patch) for your edition to the project.
   In both patches, change each replacement to `open Harbor`
   if Harbor is the first map. Leave the original selectors, hashes and
   expected commands intact. Keep Lighthouse unchanged. A menu edit
   selects the opening map. Your level scripts handle subsequent travel.
5. [Apply and play](09-Testing-with-Mod-Manager.md) from the menu. Try
   both input modes, travel to a second map, save, return and reload.
   Confirm the arrival points and any state you intended to keep.

For a native plugin, include all required maps in the plugin mod.
Follow [Start a campaign from New Game](../08-BSSE/07-Packaging-and-Launching.md#start-a-campaign-from-new-game)
for launch settings and [return and reload checks](../08-BSSE/06-Startup-and-World-Visits.md#test-a-return-and-a-reload).

### Persistent travel and level labels

For each map you revisit, match `LevelInfo.Label` to the installed filename
without `.bsm`. Case does not matter. Keep every hyphen and underscore.
The easiest way is to set **Level Properties (F6) > Scripting > Label** to
`None` before baking. The baked copy takes its label from the filename.
If scripts use an explicit level label, update those references too.

The game saves a room under its level label and looks it up by map name
on return. For example, `Port-East.bsm` with label `PortEast` saves
`Level_porteast.bsg`, but travel looks for `Level_port-east.bsg`. If that
file is missing, the room starts fresh even when the player keeps their
inventory. Use `Port-East` as the label or let the bake supply it.

Test by taking a placed pickup, travelling to the next map and returning
through the exit. The pickup should still be gone. A quickload alone
does not test the return trip.

---

[Previous · Mod Projects](02-Mod-Projects.md) | [Mod Development](README.md) | [SDK Guide](../README.md) | [Next · Script Packages](04-Script-Packages.md)
