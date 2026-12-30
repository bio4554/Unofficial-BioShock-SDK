# Gameplay Hooks

[SDK Guide](../README.md) / [BSSE](README.md)

A **gameplay hook** lets a native plugin respond when the game calls
an existing function. You can observe a calculation, such as the price
a machine quotes, or change the value the caller receives. You can do
this without replacing the function's script. The hook runs only when
the game takes the route you selected.

If you control the code that should call your plugin, a
[direct call from UnrealScript](04-Calling-a-Plugin-from-UnrealScript.md)
may be simpler. To run code when a level becomes playable, use a
[visit callback](06-Startup-and-World-Visits.md#visit-timing).

## Choose what to observe or change

1. [Check the offline Hook Reference](#find-another-function) for the
   game build, function and way the game calls it. Check the exact
   operation you need. Being able to read a result does not mean you
   can replace it.
2. **Observe first.** Subscribe to the supported calls in a `.bshooks`
   file. Generate the header, implement the callbacks and
   [register them](#register-and-compose) in your plugin. Count calls
   during the action you care about. Check whether unrelated actions
   also trigger the callback.
3. **Change only what you need.** An input edit changes what the
   function receives. Replacing the result changes what the caller
   sees after the function runs. Suppression skips the original call
   and its effects. Check each operation separately for support.
4. **Test other mods together.** Several plugins can affect one call.
   At equal priority the first plugin in the resolved order gets the
   first input edit and the last result edit. Compare the
   [price calculations](#what-to-measure) to see why order matters.

Hook archives require a player that reads format 4. Use a private
campaign and play through Mod Manager. Only install DLLs you trust.

## Build the two examples

**Capacity** adds 25 to the player's maximum health calculation.
**QuietStep** denies new attack checks for one melee splicer.
Each plugin also changes the same machine price. Try them separately,
then combine them to see which modifier runs first.

[Prepare a writable copy](01-Your-First-BSSE-Plugin.md#prepare-a-writable-copy)
with the x64_x86 Visual Studio prompt and Python 3.10 or later.
Use the variables for **one** edition. Repeat in a different working
folder for the other edition. Keep the two sets of binaries separate.

~~~bat
set "KIT=%WS%\BSSE"
set "EDFLAGS="
if /I "%ED%"=="legacy" set "EDFLAGS=/DLEGACY_EDITION"

cd /d "%WORK%\Examples\Capacity"
py -3 -B "%KIT%\bsse_hook_author.py" generate "%ED%.bshooks"
cl /nologo /O2 /MT /LD /W4 /WX /DBSSE_BUILD_PLUGIN %EDFLAGS% /I"%KIT%\include" Capacity.c /FeCapacity.dll
certutil -hashfile Capacity.dll SHA256
"%TOOLS%\SDKManager.exe" --build-project "%CD%\%ED%.bsproject" "%WS%" "%GAME%"

cd /d "%WORK%\Examples\QuietStep"
py -3 -B "%KIT%\bsse_hook_author.py" generate "%ED%.bshooks"
cl /nologo /O2 /MT /LD /W4 /WX /DBSSE_BUILD_PLUGIN %EDFLAGS% /I"%KIT%\include" QuietStep.cpp /FeQuietStep.dll
certutil -hashfile QuietStep.dll SHA256
"%TOOLS%\SDKManager.exe" --build-project "%CD%\%ED%.bsproject" "%WS%" "%GAME%"
~~~

Stop on any error. Each project writes its own `.bsmod` below
`Build\%TARGET%`. Follow [Install and play](01-Your-First-BSSE-Plugin.md#install-and-play)
with `sample.capacity` or `sample.quietstep`. To test both, add the two
archives to [one mod set](07-Packaging-and-Launching.md#combine-independent-mods-in-the-early-access-player).
The game, SDK and player must agree on the edition. Hook archives require
a format 4 reader. Other mods keep their own formats.

## What to measure

- **Capacity** selects the possessed player and `MaxHealth_Bonus` at
  `ShockGame.ShockPawn.UpdateMaxHealth#0`. The game adds its upgrade
  first, then applies its percentage multiplier after this hook. Check a
  fresh recalculation, such as a health upgrade, against the same starting
  state without the mod. Current health and cached capacity are separate.
  Enabling the DLL alone does not recompute either value.
- **QuietStep** looks for a living actor whose class name contains
  `MeleeThug` once per possession. Check the selected actor in the log.
  The example leaves everyone else alone, including when that actor dies.
  Compare new attacks from this splicer with a second enemy. The attack
  action checks `CanDetectPlayer` on the selected AI and player. Only a
  true result can be denied. Hearing, pursuit, hostility, ongoing swings,
  security cameras and other detection callers can still work.
- **Both** require execution of `ShockGame.ShockMachine.GetCostToUse`.
  At an unhacked station with an original cost of 16, compare the
  displayed price **and** the credits deducted after a purchase. Start
  with enough money and missing health. Reset the encounter between tests.

| Applied order at equal priority | Price calculation | Expected credits spent |
| --- | --- | ---: |
| Neither | Original price | 16 |
| Capacity | Subtract 2 | 14 |
| QuietStep | Halve | 8 |
| Capacity then QuietStep | Halve, then subtract 2 | 6 |
| QuietStep then Capacity | Subtract 2, then halve | 7 |

These are return edits. They unwind in reverse order. Each example
preserves very low prices. A different machine, upgrade, override or
additional mod can change the starting price or skip this method.
Disable the examples and [restore originals](01-Your-First-BSSE-Plugin.md#disable-and-restore)
when finished.

## Find another function

Open `BSSE\HookReference.html` in your SDK workspace. It works offline.

1. Choose **Game build**. Search **Function or type** by package, class
   or function. Select the declaration and check its argument types
   and result.
2. Choose **Dispatch path** to match how the game reaches the function.
   **Request** sees an engine request, including one the game declines.
   **Script body** sees execution in the interpreter, even for a nested
   call with no separate request. **Named native** and **Indexed native**
   use different handlers in the script engine. **Direct C++** calls
   bypass these hooks.
3. For a native function, select the exact site under **Approved callers**.
   Check the receiver (the object the method runs on) and any group
   restrictions. Use the full site ID. Its ordinal starts at zero for
   that target within that caller.
4. Check **Operations** for the input position, result or action you need.
   Check the conditions on each row. For a second edition, repeat the
   check. Look up
   `ShockGame.AwardAchievementsManager.FinishedHacking` to see a
   script body on one build and a named native on the other.

| Coverage revision 3 | GOG 127339 | Steam Legacy 29852 |
| --- | ---: | ---: |
| Retail UnrealScript declarations | 7,751 | 7,883 |
| Eligible script bodies | 6,462 | 6,587 |
| Bodies with no edit or suppression | 1,791 | 1,821 |
| Individually supported native functions | 5 | 5 |

A rule covers matching declarations even when the test exercised a
different function of the same kind. A directly tested operation is
stronger evidence about that particular example. Neither tells you
how often your map will call it. A profile can change the body, callers
and available providers. A subscription to a base body follows that
implementation on a subclass. To observe an override, subscribe to its
own declaration too. A call through `Super` can reach both.

For a first observation, copy a project under a new mod and plugin ID.
Change the DLL declaration through its `.bshooks` definition and update
the [project fields](../07-Mod-Development/11-Project-Format-Reference.md#native-plugin-fields).
Use one record like this inside `subscriptions`. Check the selected
target in the reference and implement only the generated AFTER callback.

~~~json
{
  "id": "HealthUpdate",
  "target": "ShockGame.ShockPawn.UpdateMaxHealth",
  "path": "script",
  "receiver": "player",
  "phases": ["after"],
  "required": true
}
~~~

Check the effects of each call in isolation. For example, changing
the answer to a machine's credit query leaves the stored balance
alone. A separate supported `RemoveCredits` subscription can edit the
amount or suppress that debit. Calls from resurrection and other
unrelated systems remain outside the machine sites.

## Hook a provider from another mod

1. Ask the provider for a declaration file from its actual build. To
   create one from a compiled package, run the following commands beside
   that package. Include any packages needed to resolve its types.

   ~~~bat
   py -3 -B "%KIT%\bsse_hook_author.py" export "%TARGET%" Provider.json Provider.u
   py -3 -B "%KIT%\bsse_hook_author.py" list Scale --target "%TARGET%" --declarations Provider.json
   ~~~

2. Copy the file beside the consumer definition. Use the full function
   path from the list. Add `"declarations": "Provider.json"` and, to
   require one specific provider, `"provider": "example.supply"`.
   Omit `provider` to allow a different winner with the same declaration.
   Use `"required": false` for a feature that can be missing. A required
   mod dependency is a separate [load-order choice](../07-Mod-Development/08-Dependencies-and-Groups.md#set-load-order-and-groups).
   The optional `signature` field pins the hash shown by the list command.
3. Regenerate, compile and build as above. Keep the definition, header,
   lock file and declaration inputs together. `check` in place of
   `generate` verifies them without rewriting anything. Share just the
   mod archive with players. A declaration input describes the expected
   signature. It does not select the winner.
4. Apply the whole set. Check the active providers and conflict choices
   in the player. Apply checks the final merge and winning new packages.
   A changed body or local variable layout with the same signature can
   still work. For example, an edit calling `Scale` twice will produce
   two events. A changed native caller can lose permission even with the
   original target signature. A missing required operation prevents
   activation. The player skips a partial optional match as a whole.
5. For a required class in a standalone package, have its provider
   [arrange startup](06-Startup-and-World-Visits.md#preload-a-script-package).
   Required bindings must exist at persistent preload. Merely installing
   a file and calling `DynamicLoadObject` can return no class on both
   builds. An optional, approved script can become active at a safe
   boundary after the game links it. Calls before that point pass
   through. BSSE never loads a package to satisfy a hook.

## Register and compose

Use `game.hooks@1.0` plus logging, frames and object discovery. Declare
each row once. Each DLL supports up to 64 rows with at most 16 inputs
per function. Include the generated header in one source file and use
its plugin and build constants. Capacity shows C table lookup.
QuietStep uses `bsse::gameHooks(core)`. Call `BSSE_SubscribeHooks` in
resolve, including optional rows, and fail resolve if it returns zero.
See the [API reference](09-Native-API-Reference.md#gameplay-hooks) for
status, handle lifetime and pair selection.

| Phase | What the callback can do |
| --- | --- |
| BEFORE | Observe the original inputs requested with `read:N`. |
| ENTER | Propose a supported `edit:N` or `suppress`. Input positions start at zero. |
| LEAVE | Use `replace` to propose a new result. Request `result` to read its current value. |
| AFTER | Observe final values, original count and any winning veto. |

Only request the values you use. Ask for `receiverHandle` if the
callback needs a handle to the instance. A name input is a comparison
against the declared group, including its numeric suffix. Newly
constructed names may take several frames to match after travel.
Select the player, a living AI or a pair only where supported.

Lower signed priorities run first on entry. Equal priorities follow
resolved plugin order. Later edits see earlier edits. The first valid
veto skips the original and supplies its required return value. A veto
prevents later entry decisions and result edits. AFTER still observes
the outcome. Normal result edits run in reverse order. An unrelated
nested target can run its own chain. Recursive entry into the same
active route bypasses listener delivery. Keep all decisions short,
synchronous and on the game thread. Never call script, wait, throw or
retain borrowed pointers from a hook.

For a performance check, repeat the same save and route with the plugin
disabled, with callbacks that return KEEP, and with the actual edits.
Increment a counter per requested phase. During frames accumulate
`deltaSeconds` over the same number of ticks and compare that total and
the counters at stop. Keep file output and per-call timers out of the
callbacks. This measures the whole scene. Repeat with the same frame
cap, input and camera before attributing a difference to the plugin.

After a game or player update, reapply the set and check these results
again. If a path is missing, report the edition, build, full function
and caller, desired operation and a reproducible gameplay check. Keep
your previous compatible mod set and save backup.

---

[Previous · Native API Reference](09-Native-API-Reference.md) | [BSSE](README.md) | [SDK Guide](../README.md) | [Next · Automation with edctl](../09-Automation/01-Automation-with-edctl.md)
