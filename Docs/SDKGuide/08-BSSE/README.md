# BSSE

[SDK Guide](../README.md)

The **BioShock Script Extender (BSSE)** lets you build new gameplay
systems and change how existing ones work while BioShock is running.
BSSE loads **native plugins** into the game. Each plugin is a Windows
dynamic-link library (DLL) written in C or C++. It can work on its own
or alongside your UnrealScript classes.

## What a plugin can do

- **Change gameplay rules.** A [gameplay hook](10-Gameplay-Hooks.md)
  lets your plugin respond when the game calls an existing function.
  You can change how the game calculates maximum health or whether a
  particular enemy can detect the player during an attack check.
  Several mods can [modify the same function](10-Gameplay-Hooks.md#register-and-compose)
  without replacing its script.
- **Run your own systems across levels.** Start your code when a
  [level becomes playable](06-Startup-and-World-Visits.md), find
  [actors in the world](03-Objects-and-Handles.md) and update your
  logic each frame. Your plugin can keep track of events across level
  changes during a game session.
- **Extend UnrealScript.** Give your scripts [new functions written in C or C++](04-Calling-a-Plugin-from-UnrealScript.md).
  Your plugin can also [call functions in your own script packages](05-Calling-UnrealScript-from-a-Plugin.md)
  and pass them the player or another actor to work with.
- **Give custom screens their own controls.** [Capture input](04-Calling-a-Plugin-from-UnrealScript.md#build-storage)
  while a panel is open, handle selections and return control to the
  game when the player closes it.

BSSE can observe calls to more than 6,000 UnrealScript functions in
each supported edition. Depending on the function and how the game
calls it, a plugin can also change inputs, replace the result or skip
the original call. Use the [offline Hook Reference](10-Gameplay-Hooks.md#find-another-function)
to check which operations your game build supports.

## When to use BSSE

| What you want to do | Where to start | What the player needs |
| --- | --- | --- |
| Trigger a door, light or quest in a map | Set up [level scripting](../04-Level-Scripting/01-Scripting-Basics.md) in UnrealEd. | The map. |
| Add an actor or change a gameplay rule in script | Compile [UnrealScript classes](../07-Mod-Development/04-Script-Packages.md) and arrange for the game to use them. | The mod with its script changes. |
| Make the game read an edited class default or register a new Flash movie at startup | Select **Reload with BSSE** for the [class](../07-Mod-Development/06-Settings-and-Assets.md#reload-class-defaults-with-bsse) or [panel](../07-Mod-Development/07-Flash-Patches.md#register-the-panel-with-bsse). | The mod and a matching BSSE player. You can skip writing a DLL. |
| Run native code or intercept a gameplay calculation | Choose a [callback or script call](02-Plugin-Lifecycle.md#choose-a-callback). For an existing calculation, check [hook support](10-Gameplay-Hooks.md#find-another-function) first. | The mod including your DLL and a matching BSSE player. Gameplay hooks require a player that reads format 4. |

Level scripting and ordinary UnrealScript mods work without BSSE.
You can combine both with BSSE in the same project.

You can also use BSSE **without writing a plugin**. If the game ignores
an edited INI setting, check whether SDK Manager lists the class under
**Reload with BSSE**. A reload reads the whole selected class section
once at startup. A gameplay hook can respond each time a supported
function runs.

## How a BSSE mod runs

The early access BSSE runtime supports **GOG 2007 build 127339** and
**Steam Legacy build 29852**.
Steam 2007 supports ordinary mods only. Both BSSE builds use 32-bit x86
plugins. The native interface is a draft. Use tools, headers and examples from
the same SDK installation and build separately for each edition.

1. **Build the mod.** Choose the reloads or add a [native plugin](../07-Mod-Development/05-BSSE-Deployment.md)
   to your `.bsproject`. The `BSSE` folder in your workspace contains
   the author kit, including headers, generators and examples. SDK Manager
   builds the `.bsmod` archive. Give players the archive and a
   [link to the standalone Mod Manager](../07-Mod-Development/10-Publishing-Updates.md#where-to-send-players).
   Mod Manager supplies the BSSE launcher and runtime.
2. **Apply the mod.** Add the archive to Mod Manager and review the
   selected mods. Each BSSE archive can supply one plugin. You can
   [combine compatible archives](07-Packaging-and-Launching.md#combine-independent-mods-in-the-early-access-player).
   By default BSSE uses a [private profile](07-Packaging-and-Launching.md#find-the-private-profile)
   for game settings and saves. [Back up your campaign](07-Packaging-and-Launching.md#keep-ordinary-play-separate)
   before changing the setup.
3. **Play through Mod Manager.** The launcher checks the applied files
   and any plugin declarations. Inside the game, BSSE reloads
   the selected settings and provides services to plugins. Starting
   the game directly or using UnrealEd's **Play Level** bypasses BSSE.

**Install only native code you trust.** A plugin runs with your Windows
permissions. **Play** starts applied plugins without prompting by default.
You can [require approval on every launch](07-Packaging-and-Launching.md#require-approval-on-every-launch).

To try a first plugin, [build Logger](01-Your-First-BSSE-Plugin.md) and
check its start and stop messages in the session log. Use a fresh test
profile for each example before combining mods.

## Reading order

1. [Your First BSSE Plugin](01-Your-First-BSSE-Plugin.md) — Build and test Logger, read the log and restore the game.
2. [Plugin Lifecycle](02-Plugin-Lifecycle.md) — Declare services and choose when your code runs.
3. [Objects and Handles](03-Objects-and-Handles.md) — Find the player, inspect actors and detect expired handles.
4. [Calling a Plugin from UnrealScript](04-Calling-a-Plugin-from-UnrealScript.md) — Pass values to native methods and check the result.
5. [Calling UnrealScript from a Plugin](05-Calling-UnrealScript-from-a-Plugin.md) — Expose a helper in your script package to native code.
6. [Startup and World Visits](06-Startup-and-World-Visits.md) — Run code on level entry and handle travel and save loading.
7. [Packaging and Launching](07-Packaging-and-Launching.md) — Launch a map, start a campaign and combine mods.
8. [Debugging a Plugin](08-Debugging-a-Plugin.md) — Trace a failed build, activation or script call.
9. [Native API Reference](09-Native-API-Reference.md) — Look up declarations, services, arguments, lifetimes and failure values.
10. [Gameplay Hooks](10-Gameplay-Hooks.md) — Observe or change a function and predict the order of edits from multiple mods.

## Related topics

- [Build Storage and test modal controls](04-Calling-a-Plugin-from-UnrealScript.md#build-storage)
- [Combine scripts, a map and a plugin](../07-Mod-Development/05-BSSE-Deployment.md)
- [Connect a campaign](../07-Mod-Development/03-Maps-and-Campaigns.md#connect-a-campaign)
- [Build script packages](../07-Mod-Development/04-Script-Packages.md)
- [Test with Mod Manager](../07-Mod-Development/09-Testing-with-Mod-Manager.md)
