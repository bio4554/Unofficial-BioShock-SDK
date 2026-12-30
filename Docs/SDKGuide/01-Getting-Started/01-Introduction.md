# Introduction

[SDK Guide](../README.md) / [Getting Started](README.md)

You can use the Unofficial BioShock Software Development Kit (SDK) to
build a level, change a game rule or create a campaign. A mod can be
as small as a single setting. You only need the tools for the changes
you want to make.

## What the SDK is

The SDK includes tools for making and testing mods for BioShock (2007)
and BioShock Legacy Edition on PC. Both games use a modified Unreal Engine 2.
[Set up a workspace](02-Setup.md#choose-the-game) for your edition in
SDK Manager. Setup creates a **content library** of meshes, textures,
materials and sounds in `Content\`. It also exports the game's class
sources into each script package's `Classes\` and `Import\` folders.
These files come from your copy of the game.

| Tool | What you use it for |
| --- | --- |
| [SDK Manager](02-Setup.md#the-sdk-manager) | Set up or repair a workspace, open the editor, compile scripts and build a mod archive to share. |
| [BioShock editor (UnrealEd)](03-Interface-Tour.md) | Build levels, place actors, set up events and bake maps for the game. |
| [UCC](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md#what-ucc-is) | Compile UnrealScript classes and run other commands from a terminal. SDK Manager can run the compiler for you. |
| [BioFlash](../07-Mod-Development/07-Flash-Patches.md#choose-a-flash-component) | Inspect Flash movies, change menu commands and check the artwork a new screen uses. |
| [BioShock Script Extender (BSSE)](../08-BSSE/README.md) | Run native plugins written in C or C++ to add gameplay systems, change existing rules or extend UnrealScript. You can also reload selected settings at startup without a plugin. |
| [Mod Manager](02-Setup.md#mod-manager) | Add and combine mods, choose how to start the game, test what players receive and restore the original game files. |
| [edctl](../09-Automation/01-Automation-with-edctl.md) | Let a program control a running editor and check the result of each command. |

## What you can do

- Build a level or [edit a copy of an existing map](../02-Level-Design/07-Working-with-Retail-Maps.md).
- Add [pickups, machines, patrols and security devices](../05-Gameplay-Systems/README.md).
  Trigger events such as opening a door or starting a quest.
- [Import textures, meshes and materials](../06-UnrealScript-and-UCC/02-Importing-Assets-with-UCC.md)
  or [create animations](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md)
  with sockets, motion, hit regions and ragdolls.
- Write new UnrealScript classes or change existing ones. Give players
  [settings](../07-Mod-Development/06-Settings-and-Assets.md#ship-your-own-ini)
  they can adjust without recompiling.
- [Connect a campaign](../07-Mod-Development/03-Maps-and-Campaigns.md#connect-a-campaign)
  to **New Game** and share the levels, scripts and menu changes as one mod.

## Choose how to make a change

Consider where the change should apply and what should trigger it.

- **Turn on the lights when the player enters a room.** Set up a trigger
  and a [Script actor](../04-Level-Scripting/01-Scripting-Basics.md).
  Choose the actions in the Properties window. No programming is required.
  See [how the stair lights work](../04-Level-Scripting/04-Scripting-Examples.md#example-1-a-trigger-turns-on-the-stair-lights).
- **Reuse a custom light in several maps.** Write an UnrealScript class,
  [compile it](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md#compile-from-the-sdk-manager)
  and [make it available to the editor](../07-Mod-Development/04-Script-Packages.md#open-a-map-with-custom-actors).
- **Change a game rule across levels.** First check
  whether a [setting](../07-Mod-Development/06-Settings-and-Assets.md#choose-a-settings-file)
  controls it. Otherwise, consider a [game package change](../07-Mod-Development/04-Script-Packages.md#choose-a-package).
  To observe or modify a function as it runs, check
  [which functions BSSE supports](../08-BSSE/10-Gameplay-Hooks.md#find-another-function).

For a menu or a new interactive screen, [choose a Flash component](../07-Mod-Development/07-Flash-Patches.md#choose-a-flash-component).
You can package any of these changes in a [mod project](#package-your-work-as-a-mod).

## What you cannot do

The SDK is not a game. You play your levels on your own copy of BioShock.

- Each edition has its own file format. Use the editor and compiler from the
  matching workspace. Older Remastered builds are unsupported.
- UCC cannot build a class that needs a new native DLL. For standalone Win32
  plugins, see [when to use BSSE](../08-BSSE/README.md#when-to-use-bsse).
  BSSE requires GOG 2007 build 127339 or Steam Legacy build 29852.
- The game builds world collision when loading the map. Keep runtime
  rebuilding enabled. See [World collision](../02-Level-Design/06-Build-Save-Bake-and-Play.md#world-collision).

For common problems and editor limits, see [Troubleshooting](../10-Reference/01-Troubleshooting.md).

## What you need

Paths in this guide are relative to the selected workspace unless stated
otherwise. The 2007 workspace is the main SDK folder. The Legacy Edition
workspace is its `Legacy\` subfolder.

| Item | Description |
|---|---|
| The SDK folder | The installer defaults to `C:\BioShockSDK`. Run `System\SDKManager.exe` from this folder for either edition. |
| The game | BioShock (2007) from GOG or Steam, or Steam Legacy Edition build 29852 with English content. |
| The content library | The folder `Content\` in the selected workspace, filled with the decooked content packages (`Gen_Decor.pkg`, `Gen_Doors.pkg`, `Gen_Water.pkg`, ...). The SDK Manager makes it from your own copy of the game at the first setup. |

See [Setup](02-Setup.md) for the settings that connect these three parts.

## The level workflow

Start with a new level or a working copy of a map. Keep your editable
files outside the game folder. Before playing, [back up your settings and saves](../02-Level-Design/06-Build-Save-Bake-and-Play.md#protect-your-settings-and-saves).

1. Author the geometry with brushes. See [BSP Geometry](../02-Level-Design/02-BSP-Geometry.md).
2. Place static meshes, lights, zone infos, volumes and other actors. See
   [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md),
   [Static Meshes](../03-Art-and-Audio/01-Static-Meshes.md) and [Lighting](../03-Art-and-Audio/04-Lighting.md).
3. Run the geometry build (Build > Rebuild Geometry Only).
4. Run the lighting build (Build > Rebuild Lighting Only).
5. Run the path build (Build > Rebuild AI Paths).
6. Choose **File > Save** to keep your editable map (`.unr`).
7. To try the level, press **Ctrl+P** (**Build > Play Level**). The editor
   bakes a playable map (`.bsm`) and starts the game. Check that you
   enter at the intended start and can reach the areas you built.

To produce the game files separately, choose **File > Bake**.
To include the map in a project, choose **File > Bake for mod**.
See [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md)
for the build options and files to keep.

## The package workflow

1. Write each UnrealScript class in a `.uc` file under
   `<Package>\Classes\`. For a game class, start with a copy of the
   exported source for your edition.
2. [Build the scripts in your project](../07-Mod-Development/04-Script-Packages.md#build-scripts-outside-the-sdk)
   or [compile a package with UCC](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md).
   The compiled package has the extension `.u`.
3. For an actor you place in a level, [open the map with your classes](../07-Mod-Development/04-Script-Packages.md#open-a-map-with-custom-actors).
   For a separate package, [check how the game loads and calls it](../07-Mod-Development/04-Script-Packages.md#how-your-code-starts).

## Package your work as a mod

Use **Mod projects** in SDK Manager to save a `.bsproject` file. Keep it
with your editable inputs. **Build** creates a `.bsmod` archive for the
selected edition. Share this file and link to the
[standalone BioShock Mod Manager](https://github.com/bio4554/BioShock-Mod-Manager)
in your installation instructions. Players can use the mod without the SDK.

Back up your saves before testing. Add the archive to **Library** in
Mod Manager. Choose **Play** and check your change in the game. After
quitting, [restore the original files](../07-Mod-Development/09-Testing-with-Mod-Manager.md#restore-the-game).
This leaves saves in place. A save can still depend on a mod.

See [From project to play](../07-Mod-Development/README.md#from-project-to-play)
for the full process or [Your First Mod](../07-Mod-Development/01-Your-First-Mod.md)
to try it with a single map.

## The guide map

Use the [SDK Guide](../README.md) to choose a task or browse the ten sections.
For references in older release notes, look up the [earlier chapter numbers](../Chapter-Index.md).

## How to read this guide

- Menu paths are written with a ">" between levels: File > Bake.
- Property names, file names, class names and console commands are in code font:
  `LightRadius`, `UnrealEd.ini`, `Light`, `LIGHT BIOBAKE`.
- Keyboard shortcuts are written as Ctrl+P. "Left drag" means hold the left mouse button
  and move the mouse.
- Distances are in units. The player's collision cylinder is 136 units tall and 68 units
  wide. Use it as the scale reference. Rotations in the Properties window use 65536 per
  full turn, so 16384 is 90 degrees.
- **CAUTION:** marks a step that can lose data or crash the game.
- **NOTE:** marks a useful fact.

Procedures are numbered lists. Do the steps in order.

If you know Hammer, Radiant or a newer Unreal Engine editor, read
[Concepts for Hammer, Radiant and Unreal Engine Users](05-Concepts-for-Hammer-Radiant-and-UE-Users.md)
before you build your first level.

## What this guide does not cover

- The exact rules of AI behaviour in the game: repopulation, combat, where the alarm puts
  its bots. [Gameplay Systems](../05-Gameplay-Systems/README.md) explains what to place and set for each system, and what
  has not been tested on custom maps.
- The UnrealScript language. [UCC and Script Packages](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md)
  tells you how to compile a package, not how to write one.
- Havok physics cooking. For skeletons and animation see
  [Skeletal Meshes and Animation](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md).

## Related documents

- [Setup](02-Setup.md)
- [Interface Tour](03-Interface-Tour.md)
- [Concepts for Hammer, Radiant and Unreal Engine Users](05-Concepts-for-Hammer-Radiant-and-UE-Users.md)
- [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md)
- [UCC and Script Packages](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md)
- [Troubleshooting](../10-Reference/01-Troubleshooting.md)

---

[Getting Started](README.md) | [SDK Guide](../README.md) | [Next · Setup](02-Setup.md)
