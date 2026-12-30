# Calling a Plugin from UnrealScript

[SDK Guide](../README.md) / [BSSE](README.md)

Use a plugin when your UnrealScript needs to pass values to C or C++
code and continue with the answer. Your script calls a static method
on a generated class in ShockGame. BSSE connects that method to a
matching function in your DLL. The call runs on the game thread.
Script waits for the function to finish, so keep the work short.

If the DLL needs to initiate the call, [call a script helper](05-Calling-UnrealScript-from-a-Plugin.md)
from a frame or visit instead.

## Choose a service

Most plugins can use the **scalar service**. It accepts individual
integers, floating-point numbers and booleans. It supports multiple
methods and a separate check for whether the call succeeded. The
simpler **integer service** suits one calculation where you can
reserve zero to mean the service was unavailable. Choose one per DLL.

| What you need | Example | Details for your own mod |
| --- | --- | --- |
| Several methods, a result that can legitimately be zero, or a method that returns nothing | [Tally](#tally-with-multiple-methods) | [Define scalar methods](#define-your-own-methods) |
| One integer in and one integer out | [Tripler](#tripler-with-one-integer-call) | [Define an integer call](#define-your-own-call) |
| A panel that takes control of input while open | [Storage](#build-storage) | [Modal input](09-Native-API-Reference.md#modal-input) with a scalar service |

Define the methods in a `.bsservice` file. Generate the script classes
and native header together, implement the callbacks in the DLL and
include the classes in the same ShockGame change. Rebuild both sides
when a signature changes. During play, check delivery before using the
answer. A failed call may already have changed state in the DLL.

Each example builds a separate mod. Tally and Tripler add controller
commands to test calls with a key. Your own script can call the
generated methods directly.

## Tally with multiple methods

**Tally** uses one Win32 DLL and two ShockGame classes. Each class has
a `ReadTotal` method. `TallyPort` counts points and returns an integer.
`ScorePort` scales a score and returns a float. Its `SumSelected` method
takes eight pairs of numbers and switches, using all 16 input slots.

Use the tools from your SDK installation and Python 3.10 or newer with the
Windows launcher. [Copy the examples](01-Your-First-BSSE-Plugin.md#prepare-a-writable-copy) for
your edition. Restore a clean game before building. In a fresh copy
run these commands once.

```bat
cd /d "%WORK%\Examples\Tally"
py -3 -B "%WS%\BSSE\bsse_scalar.py" generate Tally.bsservice Source
py -3 -B example.py "%WS%"
```

Open `Source\BSSE_TallyPort.h` and both generated classes under
`Source\ShockGame\Classes`. Compare the function declarations with
`Tally.cpp`. The helper `example.py` adds `CheckTally` to a project copy of
your workspace's `ShockPlayerController.uc`. Keep the SDK copy intact.

For each build, check for stale files, compile the DLL and pack the mod.

```bat
py -3 -B "%WS%\BSSE\bsse_scalar.py" check Tally.bsservice Source
cl /nologo /O2 /MT /LD /W4 /WX /DBSSE_BUILD_PLUGIN /DGAME_BUILD=%BUILD% /I"%WS%\BSSE\include" Tally.cpp /FeTally.dll
"%TOOLS%\BioMod.exe" check-plugin Tally.dll %TARGET% 70233 17
"%TOOLS%\SDKManager.exe" --build-project "%CD%\%ED%.bsproject" "%WS%" "%GAME%"
certutil -hashfile Tally.dll SHA256
set "MOD=sample.tally"
```

### Check the score in the game

1. [Install and apply](01-Your-First-BSSE-Plugin.md#install-and-play) Tally alone.
   Before Play, [find the private folder](07-Packaging-and-Launching.md#find-the-private-profile).
   Create `launch.txt` there with
   `1-Medical -nointro -windowed -nosound -language=int`.
2. With the game closed, back up `R\BSSEUser.ini`. Set its
   existing `F8=` bindings to `F8=CheckTally`. Choose **Play**.
   Look for `script.scalar ready` in the new session log.
3. In Medical Pavilion, wait for the HUD and press **F8** once.
   Expect **Tally passed 149**. The script checks that one void call
   added exactly one point and that `AtLeast(2)` delivered false.
   It sums 1, 4, 16 and 128 and checks the half-weight score of 74.5.
   Only the success branch sends the receipt. Look for one `added point`
   and one `Tally receipt 149` after `world-start`. If you miss the brief
   HUD message, the receipt confirms the script completed the checks.
   A ready message alone only confirms setup.
4. Travel to another level and repeat the check. Quit and look for
   `tally stopped` and `shutdown pending=0`. Restore the private bindings
   and [remove the mod](01-Your-First-BSSE-Plugin.md#disable-and-restore).

### Define your own methods

Start with `Tally.bsservice`. Each `call` belongs to the class named in
the preceding `service` or `class` line. For example, this smaller
definition generates one header and two classes.

```text
service ShockGame.TallyPort 1.0 0x54414C59 provider sample.tally 0x11259 using script.scalar@1.0
call void AddPoint()
call int ReadTotal()
class ShockGame.ScorePort
call float ReadTotal(in int Points, in float Weight, in bool Enabled)
```

- Choose fresh class names, a mod ID, a service ID above 8 and a
  plugin ID. Use hex IDs in the definition. Match the mod ID and
  decimal plugin ID in your project. Here `0x11259` is 70233.
  Request `core.log@1.0` and `script.scalar@1.0` (mask 17). The `1.0`
  after the first class is your own service version. Choose a major
  from 1 to 65535 and a minor from 0 to 65535. Keep the transport
  version `script.scalar@1.0` unchanged.
- Use one declaration per line and at least one method per class.
  Use legal UnrealScript names of up to 48 ASCII characters, starting
  with a letter and ending with a letter or underscore. Avoid the
  `BSSE_` prefix and `BSSECallSucceeded`. Include all generated classes
  in the same ShockGame `packageChange`.
- Pass zero to 16 `in` values of type `int`, `float` or `bool`.
  Return one such value or `void`. Strings, arrays, object references
  and writable arguments are unavailable. Keep the combined method and
  class declarations within the 1 MiB metadata limit.
- Include the generated header in one source file and implement every
  `BSSE_Impl_` declaration. With multiple classes the names include the
  class, as in `BSSE_Impl_TallyPort_ReadTotal`. With one class the same
  method uses `BSSE_Impl_ReadTotal`. Use `BSSE_Bool` (0 or 1) for bools.
  Declare `BSSE_LOG_1 | BSSE_SCRIPT_SCALAR_1` in `BSSE_PREVIEW`.
  Return `BSSE_OfferScalar(offer)` from `stage`.
- After a change, generate in a fresh directory. Replace the generated
  header and classes together, preserving your other sources. Update the
  callbacks, callers and project list, run `check` and rebuild both sides.
  Even reordering methods changes the signature. The shared runtime
  stays the same.

Call during gameplay. Read the status immediately after the call.

```uc
Points = class'TallyPort'.static.ReadTotal();
if (!class'TallyPort'.static.BSSECallSucceeded())
    ClientMessage("Tally unavailable", 'Important');
```

All classes share the last delivery status. Travel clears it. The
inactive script fallback returns zero, false or no action. A failed
delivery can also follow a side effect in the DLL. Never automatically
retry a call that changes state.

## Tripler with one integer call

**Tripler** needs the matching SDK tools, Mod Manager and BSSE runtime, plus
Python 3.10 or newer with the Windows launcher. It uses only the standard
library. [Prepare a writable copy](01-Your-First-BSSE-Plugin.md#prepare-a-writable-copy) for your
edition and restore the clean game before building.

The two lines in `Tripler.bsservice` define both sides of the call.

```text
service ShockGame.NumberPort 1.0 0x4E554D42 provider sample.tripler 0x11258
call int Triple(in int Value)
```

The header gives the package and class, version, service ID, owning mod
and plugin ID. Here `0x11258` is plugin 70232. Generate once in a fresh
copy. The generator creates `Source\BSSE_NumberPort.h` and
`Source\ShockGame\Classes\NumberPort.uc`. The example script copies
your installed controller into the project and adds `CheckTriple`.
It leaves the SDK copy alone. Review the added command in `example.py`.

```bat
cd /d "%WORK%\Examples\Tripler"
py -3 -B "%WS%\BSSE\bsse_service.py" generate Tripler.bsservice Source
py -3 -B example.py "%WS%"
```

For every build, check the generated files, compile the DLL and pack
the project. SDK Manager compiles both classes and checks the packed
function against the DLL. Only the mod manifest, ShockGame changes
and your DLL belong in this archive.

```bat
py -3 -B "%WS%\BSSE\bsse_service.py" check Tripler.bsservice Source
cl /nologo /O2 /MT /LD /W4 /WX /DBSSE_BUILD_PLUGIN /DGAME_BUILD=%BUILD% /I"%WS%\BSSE\include" Tripler.cpp /FeTripler.dll
"%TOOLS%\BioMod.exe" check-plugin Tripler.dll %TARGET% 70232 9
"%TOOLS%\SDKManager.exe" --build-project "%CD%\%ED%.bsproject" "%WS%" "%GAME%"
certutil -hashfile Tripler.dll SHA256
set "MOD=sample.tripler"
```

### Verify the return value

1. [Install and apply](01-Your-First-BSSE-Plugin.md#install-and-play) Tripler alone.
   Before Play, open the [private folder](07-Packaging-and-Launching.md#find-the-private-profile) and create
   `launch.txt` with `1-Medical -nointro -windowed -nosound -language=int`.
2. With the game closed, back up `R\BSSEUser.ini`. Set the
   existing `F8=` bindings to `F8=CheckTriple` there. Keep personal
   settings untouched. Choose **Play**.
3. In Medical Pavilion, wait until the HUD appears. Press **F8** once.
   Look for **Triple passed 17 -> 51**. In the private session log,
   look for `script.int ready`, then the following messages after
   `world-start`. The negative input comes only from the success
   branch after UnrealScript verifies the returned number.

```text
Triple received 17, returning 51
Triple received -51, returning -153
```

4. Quit and check `tripler stopped` and `shutdown pending=0`.
   [Disable and restore](01-Your-First-BSSE-Plugin.md#disable-and-restore). In the project's
   `ShockPlayerController.uc` change `Value = 17;` to `Value = 29;`.
   Repeat the build, install, apply and play steps. Expect 87 and
   a second input of -87. Restore the private key bindings afterwards.

### Define your own call

Use a fresh class in ShockGame, which loads at startup. Call it from
your own gameplay code during play. The example's key binding and
controller edit are optional. This expression returns 51 with the
sample provider.

```uc
Answer = class'NumberPort'.static.Triple(17);
```

- For `script.int@1.0`, use one synchronous `int` input and
  one `int` result. Reserve zero for the inactive script fallback.
  Do not depend on dispatch during startup, level loading or shutdown.
- Pick your own mod ID, service ID above 8, plugin ID, DLL name, class,
  method and argument. IDs in the definition use hexadecimal. Use
  ASCII identifiers of up to 48 characters starting with a letter.
  End class and method names with a letter or underscore.
- Include the generated header in one source file. Declare
  `BSSE_SCRIPT_INT_1` with your other bits. Offer a static, immutable
  `BSSE_IntCall` in `stage` as in `Tripler.cpp`. Keep the callback
  short and use the generated signature unchanged.
- In the project, match the provider mod ID and decimal plugin ID.
  Include `script.int@1.0` and `core.log@1.0`. List the generated
  class alongside your changes in the same ShockGame `packageChange`.
- After editing the definition, generate in a fresh directory and
  replace both generated files. Keep your other sources. Run `check`
  and rebuild both sides. A stale binding, wrong provider or mismatched
  integer signature can prevent import or activation. For a linked
  function rejection, read the expected and observed fields in the
  session log. Check the first input, result type and static final
  declaration against a fresh copy.

## Build Storage

**Storage** opens a list with a second panel for confirmation. It changes
three sample counts in memory. Restart the game to reset them. Your
inventory and saves are independent of the sample. Gameplay continues
while the list is open, so pick a safe spot.

Use the SDK with its bundled Mod Manager and matching BSSE runtime. Follow
[Prepare a writable copy](01-Your-First-BSSE-Plugin.md#prepare-a-writable-copy)
in the Visual Studio 2026 x64_x86 prompt. Set the variables for your
edition and use Python 3.10 or newer. In a fresh example copy, run these commands once.

```bat
cd /d "%WORK%\Examples\Storage"
py -3 -B "%WS%\BSSE\bsse_scalar.py" generate Storage.bsservice Source
py -3 -B "%WS%\BSSE\bsse_exports.py" generate 70235 StorageBindings.h Source\StorageTools\Classes\StorageEntry.uc
py -3 -B example.py "%WS%"
```

The helper uses the two local scripts exported by SDK setup. It adds
`OpenStorage` to the project copy of `ShockPlayerController.uc` and
`DrawStorage` to `ShockHUD.uc`. Keep your workspace originals intact.
Regenerate the respective bindings after changing a service or export.
Check both sets of bindings on each build.

```bat
py -3 -B "%WS%\BSSE\bsse_scalar.py" check Storage.bsservice Source
py -3 -B "%WS%\BSSE\bsse_exports.py" check 70235 StorageBindings.h Source\StorageTools\Classes\StorageEntry.uc
cl /nologo /O2 /MT /LD /W4 /WX /DBSSE_BUILD_PLUGIN /DGAME_BUILD=%BUILD% /I"%WS%\BSSE\include" Storage.cpp /FeStorage.dll
"%TOOLS%\SDKManager.exe" --build-project "%CD%\%ED%.bsproject" "%WS%" "%GAME%"
certutil -hashfile Storage.dll SHA256
set "MOD=sample.storage"
```

### Try the two panels

[Install and apply](01-Your-First-BSSE-Plugin.md#install-and-play)
with only Storage enabled. If you [enable approval](07-Packaging-and-Launching.md#require-approval-on-every-launch),
check the hash, plugin ID 70235 and modal input on the prompt.
For a direct test, put
`1-Medical -windowed -nosound -nointro -language=int` in the private
`launch.txt` beside `R` before Play. Once you can move, press **F6**.
This example assigns F6 in the private profile through `User.ini`.
Back up existing settings and check any conflicts before applying.

| Action | Keyboard | Mouse | Controller (experimental) |
| --- | --- | --- | --- |
| Previous or next item | Up / Down or W / S | Wheel up / down | D-pad up / down |
| Select, then take one | E or Enter | Left button | A |
| Back, then close | Escape | Right button | B |

1. Hold W, open Storage and release W. Copper should remain selected.
   Scroll down once to Cloth. Hold E. The count should stay at two
   until you release and press again. Right-click to go back.
2. Click once to select Cloth and again to take one. Its count should
   drop to one. Check the session log for `storage selected 1` and
   `storage slot 1 remaining 1`. Escape closes the list. Movement
   should stay stopped until a new press.
3. Open the confirmation again, switch away from the game and return.
   Both panels should be gone. Resume gameplay if paused. Open the list
   again and check the count. Close with Escape, then use a separate
   Escape press to pause the game.
4. Quit, apply again and repeat. Existing gameplay bindings outside the
   example should still work. [Disable and restore](01-Your-First-BSSE-Plugin.md#disable-and-restore)
   before moving to another project. Vanilla should have no Storage panel.

### Adapt Storage to your mod

- For a usable object, call the capture code from your existing Use path
  only when that object is the target. Omit the F6 component. Leave the
  original Use path available for other objects. Skip opening if capture
  returns zero.
- The two [input contexts](../07-Mod-Development/06-Settings-and-Assets.md#modal-input-availability)
  supply defaults. Navigation goes to `StorageTools.StorageEntry.Navigate`
  in the preloaded script package. It passes a new slot to the plugin.
  The other actions go directly to `ShockGame.StoragePort.Action`.
  Change the project and static hints together. Players do not need to
  edit settings. Controller bindings are experimental on both editions.
- The controller owns Storage. The plugin captures Confirm on the pawn
  and releases it before changing the count. Cancel releases its own
  panel automatically. Check [ownership and interruption](09-Native-API-Reference.md#modal-input)
  before drawing. Reuse only the parts you need in your own HUD and
  plugin. Each archive supports one native plugin.

---

[Previous · Objects and Handles](03-Objects-and-Handles.md) | [BSSE](README.md) | [SDK Guide](../README.md) | [Next · Calling UnrealScript from a Plugin](05-Calling-UnrealScript-from-a-Plugin.md)
