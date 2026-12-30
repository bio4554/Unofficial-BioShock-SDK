# Startup and World Visits

[SDK Guide](../README.md) / [BSSE](README.md)

A **visit** begins each time the game enters a world. The same level
can have several visits in one session. Use a visit callback for work
that needs a playable world and a player, such as reconnecting a
level-specific trigger. A visit can follow a new game, travel or loading
a save. It cannot tell you which of those happened.

## From installation to execution

For a plugin to run your script on entry, three things must happen.

1. **Install the package.** A `newPackage` component supplies the compiled
   classes when the player applies the mod.
2. **Load the classes.** List the package in the plugin's
   [startupPackages](#preload-a-script-package) so the game loads it at
   startup. Loading a class does not call its methods.
3. **Run the code.** Register a callback with `subscribeVisit` and
   [call your script helper](05-Calling-UnrealScript-from-a-Plugin.md#start-script-from-a-plugin)
   from that callback. Check a result from the helper to confirm it ran.

If you already have a suitable callback in UnrealScript, you can use
[script-only startup](../07-Mod-Development/04-Script-Packages.md#start-a-separate-script-package)
instead. Choose one place to start the same work.

## What survives travel

| State | What to expect |
| --- | --- |
| Plugin variables and subscriptions | The DLL can stay loaded across visits. A counter in the DLL can keep increasing even when the player reloads an earlier save. It resets when the game exits. |
| World and actor handles | Discard them when the generation changes. Reacquire the pawn if possession changes within a visit. |
| A reward already granted in this campaign | Record it in saved game state, such as a [global script variable](../04-Level-Scripting/02-Scripting-Logic-and-Variables.md#scopes). Loading an earlier save restores the marker from that save. |

## Visit timing

Subscribe once during `resolve`, as shown in `Visit.cpp`. BSSE waits for
the map load to return and the player to take control of a pawn. It
calls the listener on the first eligible unpaused game tick, before
the frame listener. The main menu does not count. Delayed script
timers and inventory setup may still be pending.

Use `event->generation` to associate work with this visit. A controller
change or repossession in the same generation does not repeat the
callback. To follow later pawn changes, call `player()` in a frame
listener. Invoke script only in a frame or visit callback, never in
`ready`, `stop` or a native method called from script.

For a menu launch follow [Start a campaign from New Game](07-Packaging-and-Launching.md#start-a-campaign-from-new-game).

## Test a return and a reload

[Match each level label to its map filename](../07-Mod-Development/03-Maps-and-Campaigns.md#persistent-travel-and-level-labels).
Give each map a default PlayerStart and a second one with a distinct
`Label`. On `ActionChangeLevel`, set `StartLocationLabel` to the second
PlayerStart's label and keep `persist=True`. Place the arrival outside the exit radius
and leave room to walk clear on either side. Check where you landed
and which way you face before moving. Test the first crossing on each
return. If it takes a second pass, see [Reset a travel gate](#reset-a-travel-gate).

For a one-time grant in a new campaign, keep a marker in a
[global script variable](../04-Level-Scripting/02-Scripting-Logic-and-Variables.md#scopes).
Check it before the grant and set it after verifying the inventory
change. A player can spend the grant. A zero balance alone cannot tell
you whether it was issued. Define how to handle older saves that lack
the marker.

Quicksave before leaving the first room. Quit, start the second map
directly with **Play map**, and travel back and forth twice. Then load
the earlier save. Check the marker, inventory and a script-local counter
on each visit. The saved values should return on load, even in a new
process. Reacquire the pawn on every visit. This tests script state
only. Keep shared helpers in the standalone startup package and check
the bakes separately for embedded copies.

## Reset a travel gate

If a `MessageTriggerEnter` starts persistent travel while the player is
inside a `TriggerRadius`, the gate can still list the player in `Touching`
when the player returns elsewhere in the room. The first crossing then
sends no new enter message, even with `MaxEnterCount=-1`. Walking all the
way out and back in clears the old contact and triggers a new entry.

To make the first crossing work, add this function to your visit helper
and call `RefreshExit(Visitor);` once after checking possession. Replace
`ExitRing` with the unique label of your stock exit gate. Regenerate the
bindings if you add it to a class marked with `// @bsse-export`.

```uc
static final function RefreshExit(Pawn Visitor)
{
    local TriggerRadius Gate;
    local int i;

    if (!Visitor.Level.bLoadedByTravelling)
        return;

    foreach Visitor.AllActors(class'TriggerRadius', Gate)
    {
        if (Gate.Label != 'ExitRing' || Gate.Class != class'TriggerRadius')
            continue;
        if (Gate.IsOverlapping(Visitor))
            continue;
        for (i = 0; i < Gate.Touching.Length; ++i)
        {
            if (Gate.Touching[i] == Visitor)
            {
                // Outside the cylinder, stock Touch removes the stale pair silently.
                Gate.Touch(Visitor);
                return;
            }
        }
    }
}
```

Keep the overlap check. Outside the gate, stock `Touch` removes the pair
without sending an enter or exit message. Inside, it can trigger travel
immediately. The helper skips ordinary save loads and custom subclasses.
For multiple exits, check each known gate by its own label.

## Register a message listener

For a gate that changes levels, a [map Script](../04-Level-Scripting/01-Scripting-Basics.md#the-script-actor)
can listen for `MessageTriggerEnter` without spawning a listener on each
visit. If the listener needs its own UnrealScript state, use a
non-transient actor in the room. On each visit, look for the existing
actor first. Only spawn and register when it is missing.

For example, this helper assumes one `RoomListener` per map and a
`TriggerRadius` with the label `ExitRing`. Add `RoomListener.uc` to the
package and its compile list. Call
`class'RoomListener'.static.FindOrCreate(Visitor)` from your visit
function with the current pawn.

```uc
class RoomListener extends Info;

var int Entries;

event OnMessage(Message Msg)
{
    if (MessageTriggerEnter(Msg) != None)
        Entries += 1;
}

static final function RoomListener FindOrCreate(Pawn Visitor)
{
    local RoomListener Listener;

    foreach Visitor.AllActors(class'RoomListener', Listener)
        return Listener;

    Listener = Visitor.Spawn(class'RoomListener', Visitor);
    if (Listener != None)
        Listener.RegisterMessage(class'MessageTriggerEnter', 'ExitRing');
    return Listener;
}
```

Check the return value for `None`. Persistent travel and loading a save
can restore both the actor and its subscription. Registering again can
deliver the same message more than once. Use a label or another stable
identifier to distinguish multiple listeners of the same class.

A successful `Destroy()` removes the actor's registrations. There is
no separate UnrealScript call to unsubscribe. Avoid destroying a
receiver during dispatch. If the actor should stop listening, retire
it after the callback returns.

A transient receiver disappears on restore. The game can retain its
registration and crash on the next message from the same label, even
a different message type. Destroying the actor before travel cannot
protect a save made while it was registered. The updated BSSE runtime
discards registrations with missing receivers on load. It cannot
recreate the listener or recover its state. For direct game launches
and older runtimes, keep transient actors out of the dispatcher.

## Preload a script package

The BSSE player accepts `startupPackages` on the `nativePlugin`
component. It preloads classes in the private game profile. To make a
class run with the Visit tools, use [native startup](05-Calling-UnrealScript-from-a-Plugin.md#start-script-from-a-plugin).
For script-only startup see the [controller startup example](../07-Mod-Development/04-Script-Packages.md#start-a-separate-script-package).
A plugin's ready message alone cannot confirm script execution.

To check preloading independently of the visit callback, start with a
fresh copy of [Tally](04-Calling-a-Plugin-from-UnrealScript.md#tally-with-multiple-methods).
Generate the bindings and run `example.py` once. Use that project copy
of `ShockPlayerController.uc` for the [controller edits](../07-Mod-Development/04-Script-Packages.md#start-a-separate-script-package).
Use the `SampleRules` and `SampleProbe` definitions from that chapter.
Add `SampleRules` to the existing ShockGame `compile` list, keeping both
generated classes and the controller. Add the following entry to the
project's `components` array.

```json
{ "kind": "newPackage", "source": "Source/SampleTools", "compile": ["SampleProbe"] }
```

On the existing `nativePlugin` component, keep the services and add
`"startupPackages": ["SampleTools"]`. Use package names without paths or
`.u`. List dependencies first. Each name must match one `newPackage` in
the same mod. Names compare without regard to case. Repeats, missing
packages, game package names and edits to `PersistentPackages` in a
[settings fragment](../07-Mod-Development/06-Settings-and-Assets.md#private-settings-with-bsse) are rejected.

Replace `SampleProbe.BeginVisit` with this method.

```uc
static function int BeginVisit()
{
    class'TallyPort'.static.Confirm(284);
    return 284;
}
```

Rebuild as for Tally. Apply the mod with the verified DLL. Start Medical
Pavilion and check the new session log for `script.scalar ready`, then
`Tally receipt 284` on entering the level. No key press is needed.
The controller calls the standalone class, which calls the generated
ShockGame method. A new controller can produce a new receipt.

### Private startup settings

**Apply mods** prepares `R\BSSEGame.ini` and `R\BSSEUser.ini` in the
[private profile](07-Packaging-and-Launching.md#find-the-private-profile). They hold the effective
`Bioshock.ini` and `User.ini` settings, even when the startup list is
empty. Mod Manager adds the required packages once in declared order.
Changing the list keeps the same settings and saves.

When upgrading, back up the private folder and apply the profile again.
Mod Manager can reuse the previous private `User.ini`, `Bioshock.ini`
and settings from the old `BSSE-<id>.ini` startup file. If the game
settings disagree, compare the files named in the message. Copy the
version you want into `R\BSSEGame.ini`, remove old mod preloads from
that copy and apply again. Keep the originals.

If a managed key changes after Apply, back up your edits and review
the profile before applying again. Check the named file for duplicate
or reordered packages. If a package file is missing, restore originals,
check the archive and reapply. Keep INI switches out of `launch.txt`.

---

[Previous · Calling UnrealScript from a Plugin](05-Calling-UnrealScript-from-a-Plugin.md) | [BSSE](README.md) | [SDK Guide](../README.md) | [Next · Packaging and Launching](07-Packaging-and-Launching.md)
