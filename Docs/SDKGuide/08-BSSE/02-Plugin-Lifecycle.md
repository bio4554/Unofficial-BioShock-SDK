# Plugin Lifecycle

[SDK Guide](../README.md) / [BSSE](README.md)

A plugin can stay loaded for the whole game session, through many levels
and many player characters. BSSE calls functions in your DLL at specific
times. These functions are **callbacks**. Use startup callbacks to set up
the plugin and [gameplay callbacks](#choose-a-callback) for work that
depends on the current level or player.

## What loads where

SDK Manager builds a mod archive. BioMod reads the DLL's declaration
without loading the code. Mod Manager installs the archive, applies
the selected profile and starts the plugin when you play.
Mod Manager includes the launcher and runtime. The launcher checks the
DLL on every launch. You can also [require approval](07-Packaging-and-Launching.md#require-approval-on-every-launch).
Keep the runtime out of the mod.

## Declare and connect services

A **service** is a set of related functions. The BSSE runtime acts as the
host. It supplies services such as logging, frame notifications and
object discovery. Your plugin can also provide functions to UnrealScript.

1. **Declare what you need.** Match the plugin ID and services in your
   project and DLL. Build the DLL for the project's game edition.
   For a small example, compare `Logger.c`
   with [its project](01-Your-First-BSSE-Plugin.md#build-logger).
   It needs only logging, which the host supplies directly through
   `BSSE_Core`.
2. **Offer your own methods** during `stage` if script will call the
   DLL. Register the generated service with the host. Keep the table
   of functions valid until `stop`.
3. **Connect to the host** during `resolve`. Use `core->find` to get a
   table of functions for each additional host service you need. Specify
   its ID, compatible version, size and required capabilities. Then
   register the callbacks you want. Return zero from `resolve` if a
   required lookup or registration fails.

For example, a plugin that follows the player declares logging, frames
and object discovery. It looks up the frames and objects tables once,
subscribes to ticks and uses the objects table during each tick. The
[service reference](09-Native-API-Reference.md#draft-contract) lists
the declaration bits and the separate values to use for lookup.

## Follow a launch

Every callback runs synchronously on the game thread. A slow callback
delays the game. Keep work short and call the host only within the
[callback allowed for each operation](09-Native-API-Reference.md#callbacks-and-lifetime).

| Phase | What your plugin does |
| --- | --- |
| `BSSE_Query` | Validate the core and return a static descriptor. Decline before acquiring resources if the checks fail. |
| `stage` | Set up local resources and offer a provider table if needed. Logger simply returns 1. |
| `resolve` | Find required tables and subscribe. A failed lookup or subscription should return 0 and cancel startup. |
| `ready` | Setup has succeeded. The world, pawn and script bindings can still be unavailable. |
| Gameplay | Receive subscribed callbacks. The runtime checks linked methods as packages load. Verify script readiness separately. |
| `stop` | Release resources and drop cached pointers. Logger writes `logger stopped`. |

A failure after entering `stage` can call `stop` even if `ready`
never ran. Make cleanup safe for partial setup. Delivery has stopped
and only logging remains. A crash or forced exit can bypass normal
cleanup.

## Choose a callback

| When should your code run? | Use |
| --- | --- |
| Once when the DLL has finished setup | `ready`. Wait for a gameplay callback before accessing a player. |
| Once when a world becomes playable | A [visit listener](06-Startup-and-World-Visits.md#visit-timing). It runs before the frame listener on that tick. |
| Repeatedly, such as when tracking which character the player controls | A [frame listener](03-Objects-and-Handles.md). Paused ticks count too. |
| When your UnrealScript needs a native calculation | A [method provided by the plugin](04-Calling-a-Plugin-from-UnrealScript.md). |
| When your plugin needs to run its own UnrealScript | A [script helper](05-Calling-UnrealScript-from-a-Plugin.md) called from a frame or visit listener. |
| When the game reaches an existing function you want to observe or change | A [gameplay hook](10-Gameplay-Hooks.md) if the function and operation are supported. |

Keep per-world state separate from process state. A single DLL can see
a return to the same map or a loaded save. Neither the map name nor
`ready` can tell you whether the player just chose New Game.

---

[Previous · Your First BSSE Plugin](01-Your-First-BSSE-Plugin.md) | [BSSE](README.md) | [SDK Guide](../README.md) | [Next · Objects and Handles](03-Objects-and-Handles.md)
