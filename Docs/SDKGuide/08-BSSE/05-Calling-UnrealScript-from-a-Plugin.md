# Calling UnrealScript from a Plugin

[SDK Guide](../README.md) / [BSSE](README.md)

Use a **script helper** when your plugin decides when to act and
UnrealScript knows how to do the work. For example, the plugin can
wait until the player enters a level, then ask script to check an exit
trigger. This works with a standalone script package. You can leave the
game's player controller unchanged.

## How the call works

1. [Mark the methods](#export-your-own-methods) in a helper class in
   your own package. Generate a C or C++ function for each method.
   These functions, called wrappers, handle the arguments and result.
2. Include your package in the mod and list it in the plugin's
   [startup packages](06-Startup-and-World-Visits.md#preload-a-script-package).
   This makes the class available when gameplay begins.
3. Look up the script service in `resolve`. Call the wrapper only from
   a live [frame or visit callback](02-Plugin-Lifecycle.md#choose-a-callback).
   Pass current [actor handles](03-Objects-and-Handles.md) where needed.
   BSSE checks the world and actor type before passing objects to script.
4. [Check delivery and the script result](#check-both-results) separately.
   A successful call can return false. A change of world during the call
   can report failure even if script took effect. Avoid automatic retries.

To let script initiate a call instead, [provide a native method](04-Calling-a-Plugin-from-UnrealScript.md).
You cannot call a script helper from inside that method.

## Start script from a plugin

**Visit** calls `VisitEntry.BeginVisit` in a standalone package once
a pawn is available. The plugin passes a pawn handle and a sequence
number. Script checks for a controller and returns the number plus
100 on success, or zero if the pawn or controller is missing.

Use the [writable copy](01-Your-First-BSSE-Plugin.md#prepare-a-writable-copy) for your edition,
Python 3.10 or newer with the Windows launcher and a clean test game.
The copy already includes `Visit`. Open the project for your edition
and compare the `startupPackages` entry with the package name under
`Source`. The command below binds plugin ID 70234 to that script.

```bat
cd /d "%WORK%\Examples\Visit"
py -3 -B "%WS%\BSSE\bsse_exports.py" generate 70234 VisitBindings.h Source\VisitTools\Classes\VisitEntry.uc
cl /nologo /O2 /MT /LD /W4 /WX /DBSSE_BUILD_PLUGIN /DGAME_BUILD=%BUILD% /I"%WS%\BSSE\include" Visit.cpp /FeVisit.dll
"%TOOLS%\SDKManager.exe" --build-project "%CD%\%ED%.bsproject" "%WS%" "%GAME%"
certutil -hashfile Visit.dll SHA256
set "MOD=sample.visit"
```

[Install and play](01-Your-First-BSSE-Plugin.md#install-and-play) with the matching player. The mod
contains only its manifest, `VisitTools.U` and `Visit.dll`. Look for
`script.invoke ready` after package validation and `script receipt 101`
when gameplay starts. Travel to another level for `script receipt 102`.
The number comes back from UnrealScript. The example counts visits in
the current process only. [Restore](01-Your-First-BSSE-Plugin.md#disable-and-restore) after testing.

## Export your own methods

Read `Source\VisitTools\Classes\VisitEntry.uc` and compare it with
`VisitBindings.h`. The script source defines the interface. The
generator turns each marked class's methods into typed wrappers.

Put `// @bsse-export` on the first line of each dedicated helper class.
Use `class Name extends Object abstract;` and only `static final function`
methods with bodies. Keep state and other declarations in ordinary
classes. List each helper's `Package\Classes\Name.uc` file on the same
generator command. The package must be one of your `newPackage` entries
in `startupPackages`. No controller, ShockGame change or base class shim
is required. The comment is consumed by the generator. UCC compiles
normal script.

Methods can take 0 to 16 named inputs by value. Use `int`, `float`,
`bool`, `Actor`, `Pawn` or `PlayerController`. Return a scalar or omit the
result type for no result. Use simple ASCII names up to 48 characters,
starting with a letter and ending in a letter or underscore. Use distinct
names ignoring case. The DLL declaration can occupy up to 1 MiB.

Include the generated header in one source file. Regenerate after
signature changes, rebuild the DLL and rebuild the project. Replace
`generate` with `check` to detect a stale header. The project builder and
player check bindings against the compiled packages. The runtime checks
the loaded functions again. A failed binding disables delivery.

Pass the resolved script table first, then inputs in declaration order,
then a writable result pointer for non-void calls. Use 0 or 1 for a
boolean. Supply current actor handles from the same plugin. BSSE checks
the actor's world and class. The wrapper returns zero on failure and leaves
the output untouched. A successful dispatch can return a false script
result. Check the gameplay effect separately. There is no automatic
rollback or retry.

## Check both results

In `Visit.cpp`, `resolve` subscribes `begin` to the visit service. The
generated wrapper checks dispatch separately from the script's return
value. Inside that callback the pattern is

```cpp
int receipt;
if (!BSSE_VisitTools_VisitEntry_BeginVisit(script, visit->player, ++sequence, &receipt))
{
    core->log("BeginVisit could not be dispatched");
    return;
}
if (receipt == 0) core->log("script found no controller");
```

If you change this to a frame listener, guard repeated actions yourself.
Read [Startup and World Visits](06-Startup-and-World-Visits.md) before
granting items or restoring state.

---

[Previous · Calling a Plugin from UnrealScript](04-Calling-a-Plugin-from-UnrealScript.md) | [BSSE](README.md) | [SDK Guide](../README.md) | [Next · Startup and World Visits](06-Startup-and-World-Visits.md)
