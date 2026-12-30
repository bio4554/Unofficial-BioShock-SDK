# Working with Retail Maps

[SDK Guide](../README.md) / [Level Design](README.md)

This document explains how to open, edit, and re-bake the maps that ship with the game.
Read it when you want to change an existing level, or when you want to study how the
original levels are built.

## Before you start

- The content library exists in the SDK folder. See [Setup](../01-Getting-Started/02-Setup.md).
- Check `BulkContentPath` in `System\BioShockSDK.ini`. It should point to
  `Content\BulkContent` under the 2007 game folder or `ContentBaked\pc\BulkContent`
  under the Legacy game folder. An incorrect path can leave retail textures blank.
- You have read [Build, Save, Bake and Play](06-Build-Save-Bake-and-Play.md).

## The retail map files

Use `Content\Maps` in BioShock (2007) or `ContentBaked\pc\Maps` in
Legacy Edition. The campaign uses the main maps below. Most levels
also have an English voice companion ending in `_int.bsm`.

| Main map | Level |
| --- | --- |
| `0-Lighthouse.bsm` | Lighthouse and bathysphere |
| `1-Welcome.bsm` | Welcome to Rapture |
| `1-Medical.bsm` | Medical Pavilion |
| `2-Fisheries.bsm` | Neptune's Bounty |
| `2-SubBay.bsm` | Smuggler's Hideout |
| `3-Arcadia.bsm` | Arcadia |
| `3-Market.bsm` | Farmer's Market |
| `4-Recreation.bsm` | Fort Frolic |
| `5-Hephaestus.bsm` | Hephaestus |
| `5-Ryan.bsm` | Rapture Central Control |
| `6-Resi.bsm` | Olympus Heights |
| `6-Slums.bsm` | Apollo Square |
| `7-Science.bsm` | Point Prometheus |
| `7-Gauntlet.bsm` | Proving Grounds |
| `7-BossFight.bsm` | Fontaine |
| `Entry.bsm` | The front-end shell level |

The BioShock editor opens every main map. The `_int.bsm` companion files hold the voice-over data of
a level. The BioShock editor does not open them.

## Open a retail map

1. Click File > Open...
2. Browse to the Maps folder for your edition.
3. Select a main map, for example `1-Welcome.bsm`.
4. Click Open. Choose an unused `.unr` filename outside the game installation.
5. Wait for conversion to finish, then check the working filename in the editor.

Leave the original main map and its language companions together. Keep
the original main map name until conversion. The working copy can have
a different name. Conversion uses your edition's generated library.
If a package is missing, check SDK setup and use the matching editor.

No build runs when a map opens. The first visit can still pause while
the editor compiles shaders.

### What you see

- The BSP shell of the level, with its zones and portals.
- Thousands of static mesh actors. Most of the visible detail is static meshes, not BSP.
- One SkyZoneInfo. Every retail map has a sky zone.
- Lights, ZoneInfos, volumes, PathNodes and gameplay actors.
- Skeletal mesh actors such as corpses, drawn in the pose they were placed in.

**NOTE:** A corpse's pose comes from its StartingPose property. Select the actor, expand
StartingPose in the Properties window and pick a PoseName from the drop-down. The list holds
the pose markers of the animation named in AnimationName. The viewport updates at once.

The map loads the packages it uses, so they appear in the browsers while the map is open.
The designer class packages and the door packages also exist in the content library. A
retail map also embeds a few packages that are not in the content library, such as its
prefab package.

The level scripting actors show their action lists in the Properties window, one sentence
per action. Expand a row to edit the action. See [Interface Tour](../01-Getting-Started/03-Interface-Tour.md).

## Save a working copy

Use File > Save to keep editing the converted `.unr` or File > Save As
to make another working copy. The level keeps its own geometry, actors
and private content. Shared imports still need the content library.

Older SDK maps with embedded packages go through a one-time migration
when you open them. Restore any project packages to the search path
first. Choose a new working name and keep your old file as a backup.
After migration, open the new `.unr` directly. Check any map-specific
animation replacements before baking.

### Missing scripted animations in a BioShock (2007) bake

SDK 0.1.12 and earlier could drop level-specific clips from shared packages.
In Welcome to Rapture the camera could move while the player's hands missed
the plasmid injection. Keep your working copy. After updating the SDK, let
SDK Manager finish rebuilding the 2007 library, restart the editor, open the
working copy and bake it again. Rebuilding geometry, lighting or paths alone
cannot restore a missing clip.

If Check Map for Errors reports missing `AttachTag` targets on markers or
turnstiles in an old Welcome save, check for the movers named `RisingSplashes`
and `ShadowsMove`. Older editors removed them on save. Recover missing actors
from a backup or the original level before baking.

## Edit the map

You edit a retail map in the same way as your own map:

- Move, add and delete actors. See [Actors and Properties](04-Actors-and-Properties.md).
- Place static meshes from the content library. See [Static Meshes](../03-Art-and-Audio/01-Static-Meshes.md).
- Add and change lights. See [Lighting](../03-Art-and-Audio/04-Lighting.md).
- Change materials on surfaces. See [Materials and Textures](../03-Art-and-Audio/03-Materials-and-Textures.md).

### Rebuilds on a retail map

| Build step | Effect on a retail map |
| --- | --- |
| Rebuild Geometry Only | Rebuilds the BSP from the map's brushes. The result is a new BSP tree. Run it after any brush change. |
| Rebuild Lighting Only | Replaces the retail static lighting with a new lighting bake. Run it after any light change. |
| Rebuild AI Paths | Rebuilds the path network. Run it after any PathNode change. |

For actor-only edits, keep the retail BSP. Skip Geometry, BSP and Build All.
Deleting a physics volume, including a TriggerVolume, updates the actors
that referred to it. Undo restores the volume and those links together.

If Map Check finds links to deleted physics volumes in an older working
map, save a backup. Enter `BIO BUILD VOLUMES` by itself in the editor
command box. Check the map again, save, reopen and bake. The command
repairs missing links and preserves live ones. It leaves zones and actor
regions alone. It cannot restore a BSP already replaced by a rebuild or
recalculate membership after moving a volume.

After a brush edit, rebuild geometry and BSP. Start with all brushes,
Optimal, balance 15 and portal bias 70. The BSP step updates room assignments
after it merges nearby vertices. Check the rooms on both sides of each
portal, especially where a mesh or particle effect extends through a wall.
Compare the actor's `Region.Zone`, the ZoneInfo's `MapUIRegion` and the
actor's `PhysicsVolume` with your backup. Also check the materials on
sky surfaces before baking.

When rebuilding an existing map, the editor checks the original brush
planes or point regions for rounding differences at room boundaries.
If the original data is missing or inconsistent, it uses the edition's
default precision. Check room labels again after a brush edit. Particle
effects can reach another room as their preview bounds grow.

Geometry and BSP builds recalculate volume membership. If you move a
volume or change its `Priority`, rebuild and check the affected actors.
Higher priorities win. Give overlapping volumes different priorities
because the two editions can resolve ties differently. In the 2007
editor an actor can reach a shallow water volume below its origin. The
Legacy editor checks the origin when saving the assignment.

Each edition uses a fixed rounding rule when rebuilding volume links.
An actor exactly on a trigger or water boundary can end up with a
different `PhysicsVolume` than in the original map. If a script reads
that field directly, place the actor clearly inside or outside the
volume and check the result after rebuilding.

**NOTE:** A lighting build on a retail map takes minutes. The map has hundreds of lights and
thousands of meshes.

## Bake a retail map into its own slot

Use [Bake for mod](06-Build-Save-Bake-and-Play.md#bake-for-mod)
with the original level name. Check the
[Retail map replacement](../07-Mod-Development/03-Maps-and-Campaigns.md#add-a-baked-map) in your project.
To restore the level, disable the replacement in Mod Manager and click **Apply mods**.

The following backup, test slot and restore steps are for manual deployment
on BioShock 2007 without Mod Manager.

Keep the backup copies in a separate folder. Make all three backup copies before you replace files in the game folder.

1. Back up the original `<game>\Content\Maps\<Map>.bsm`.
2. Back up the original `<game>\Content\BulkContent\Catalog.bdc`.
3. Back up the original `<game>\Content\BulkContent\<LevelName>Level.blk`.
4. Run the build steps that your changes need.
5. Click File > Bake...
6. Set Output .bsm to a staging folder and the original file name, for example
   `C:\Staging\1-Welcome.bsm`.
7. Confirm that Level name equals the map name, for example `1-Welcome`.
8. Keep Externalize checked.
9. Click Bake.
10. Copy the baked `.bsm`, the `<LevelName>Level.blk` and the merged `Catalog.bdc` into the
    game's install. See "Deploy a baked map" in [Build, Save, Bake and Play](06-Build-Save-Bake-and-Play.md).
11. Start a new game, or start the game on the map.

The level name must equal the slot name. The game keys the map's own textures in the bulk
catalog by that name. The wrong level name loads the map with missing textures.

## Bake a retail map into a test slot

For a BSSE campaign, keep the new map's own name and use the
[New Game menu patches](../08-BSSE/07-Packaging-and-Launching.md#start-a-campaign-from-new-game).
You can also include ungrouped retail replacements in the same BSSE project.

You can bake any map into a different slot. Example: bake your edit of Fort Frolic as
`0-Lighthouse.bsm`, so that a new game starts in it.

Make backup copies of the files for the destination slot. Keep the backup copies in a separate folder.

1. Back up the original `<game>\Content\Maps\0-Lighthouse.bsm`.
2. Back up the original `<game>\Content\BulkContent\Catalog.bdc`.
3. Back up the original `<game>\Content\BulkContent\0-LighthouseLevel.blk`.
4. Set Output .bsm to `C:\Staging\0-Lighthouse.bsm`.
5. Set Level name to `0-Lighthouse`. This is the name of the destination slot.
6. Bake the map. See "Bake a retail map into its own slot" above.
7. Copy the baked files to the game folder. See "Deploy a baked map" in
   [Build, Save, Bake and Play](06-Build-Save-Bake-and-Play.md).

**NOTE:** Some mid-game maps do not start directly from the command line. The game normally
enters them through level travel from the previous level. If a map does not start with
`Bioshock.exe <Map>.bsm`, bake it into the Lighthouse slot and start a new game.

## Restore the original level

1. Copy the backed-up `.bsm` over the deployed file.
2. Copy the backed-up `Catalog.bdc` over the deployed catalog.
3. Copy the backed-up `<LevelName>Level.blk` over the deployed `.blk`.

Use the three backup copies for the destination slot. These must be the copies you made before you replaced the original files.

## File sizes

The retail maps are externalized bakes. Your bake of the same map is larger than the
original when Externalize is off, because every texture stays inline. With Externalize on,
your bake is close to the original size plus the size of any content you added. A map that
embeds a character package grows by the size of that package, because a character package
carries all of its skins.

## Limits

- The `_int.bsm` companion files do not open in the BioShock editor.
- A corpse whose in-game pose comes from ragdoll settling shows its authored marker pose, not
  the settled one. Models attached to a posed actor are not posed.
- The BioShock editor draws the game's bloom and streaks from the level's `GlowSettings` (switch
  them per viewport with the viewport menu's View > Post Processing item). Colour grading, the
  post-effect stack and scripted glow flashes are not drawn; judge those in the game.

## Related documents

- [Setup](../01-Getting-Started/02-Setup.md)
- [Actors and Properties](04-Actors-and-Properties.md)
- [Static Meshes](../03-Art-and-Audio/01-Static-Meshes.md)
- [Materials and Textures](../03-Art-and-Audio/03-Materials-and-Textures.md)
- [Lighting](../03-Art-and-Audio/04-Lighting.md)
- [Build, Save, Bake and Play](06-Build-Save-Bake-and-Play.md)
- [Troubleshooting](../10-Reference/01-Troubleshooting.md)

---

[Previous · Build, Save, Bake and Play](06-Build-Save-Bake-and-Play.md) | [Level Design](README.md) | [SDK Guide](../README.md) | [Next · Static Meshes](../03-Art-and-Audio/01-Static-Meshes.md)
