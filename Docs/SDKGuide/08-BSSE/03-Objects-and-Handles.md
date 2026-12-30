# Objects and Handles

[SDK Guide](../README.md) / [BSSE](README.md)

Use **object discovery** to find the current world, the character the
player controls (the **pawn**) or another actor in the level. The plugin
receives a **handle**, a temporary identifier it can pass back to BSSE.
The service can tell you an object's name, class and owning world.
It does not expose arbitrary actor properties.

## How long a handle lasts

A handle belongs to one plugin during one [world visit](06-Startup-and-World-Visits.md#visit-timing).
A value of zero means no valid handle. When the world's generation
number changes, discard all handles, even if the map has the same name.
An actor can also disappear during a visit. Call `describe` to check a
handle before using the information it returns.

For a task that runs once on entry, take the pawn handle from the visit
callback. To follow the player over time, call `player()` in a frame
listener. The player can lose control of one pawn and take control of
another without changing levels. For other actors, [enumerate the current world](#inspect-other-actors).

## Build Monitor

**Monitor** shows how to [follow the pawn](#follow-the-pawn) using logging,
frame notifications and object discovery. Use the [same setup](01-Your-First-BSSE-Plugin.md#prepare-a-writable-copy)
and [restore the game](01-Your-First-BSSE-Plugin.md#disable-and-restore) before changing examples.

Monitor uses `bsse.hpp` for typed lookup.

```bat
cd /d "%WORK%\Examples\Monitor"
cl /nologo /O2 /MT /LD /W4 /WX /DBSSE_BUILD_PLUGIN /DGAME_BUILD=%BUILD% /I"%WS%\BSSE\include" Monitor.cpp /FeMonitor.dll
"%TOOLS%\BioMod.exe" check-plugin Monitor.dll %TARGET% 70231 7
"%TOOLS%\SDKManager.exe" --build-project "%CD%\%ED%.bsproject" "%WS%" "%GAME%"
certutil -hashfile Monitor.dll SHA256
set "MOD=sample.monitor"
```

[Install and play](01-Your-First-BSSE-Plugin.md#install-and-play) again with these variables.
Look for `monitor ready` and then `visit 3 possessed ShockPlayer`
(the visit number can vary). A menu or loading screen may have no pawn.
Travel to another level. After possession in the first level, expect
`player and world expired` and another possession line with a new visit.
On Quit look for `monitor stopped`. [Restore](01-Your-First-BSSE-Plugin.md#disable-and-restore)
before switching examples.

## Follow the pawn

Open `Monitor.cpp`. During `resolve`, Monitor finds the two tables and
subscribes `tick`. Trace a tick in the session log against these steps.

1. Compare `frame->generation` with the last one you saw. On a change,
   drop the old world and player handles. Monitor probes the old handles
   once to show that `describe` rejects them. Acquire the new world with
   `current()`. If it is zero, wait and try again on a later frame.
2. Ask `player()` for the pawn. Zero can mean a menu, loading or loss of
   possession. Clear the cached pawn and poll again. A replacement pawn
   can appear in the same generation.
3. Use `describe` on the pawn. Read the copy only if it succeeded and
   its `world` matches the current world. Describe `item.type` to get
   the class display name, such as `ShockPlayer`.
4. Log changes only. A handle can go stale between ticks in the same
   visit. Revalidate before using it. Never write handles to saves or
   use display names as persistent identifiers.

## Inspect other actors

For a loaded class use `findClass("Engine.Actor")`. For a list use
`next` with a fresh cursor in a single frame or visit callback. This
example assumes a resolved `objects` table and a valid `world` handle.

```cpp
unsigned cursor = 0;
BSSE_Object actor;
int status;
while ((status = objects->next(BSSE_ACTOR, world, &cursor, &actor)) == 1)
{
    // Inspect this copy before the next call overwrites it.
}
if (status < 0) core->log("actor traversal failed");
```

A zero status means you reached the end. Avoid scanning everything
each tick. See [object discovery](09-Native-API-Reference.md#object-discovery)
for other kinds and the lifetime of each field.

---

[Previous · Plugin Lifecycle](02-Plugin-Lifecycle.md) | [BSSE](README.md) | [SDK Guide](../README.md) | [Next · Calling a Plugin from UnrealScript](04-Calling-a-Plugin-from-UnrealScript.md)
