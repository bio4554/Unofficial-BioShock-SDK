# Script Packages

[SDK Guide](../README.md) / [Mod Development](README.md)

Use a script package to add UnrealScript classes or change how the game's
classes behave. For instance, you could add a switch to one map or change
how an existing switch works wherever the game uses it. If you can do
the job with a trigger and a list of actions, start with
[Level Scripting](../04-Level-Scripting/README.md).

## Choose a package

| What you want to do | What to put in the project |
| --- | --- |
| Place a new actor in a map | [Make its class available in UnrealEd](#open-a-map-with-custom-actors). If the map can carry every class it needs, you can [embed the referenced classes](11-Project-Format-Reference.md#script-fields) in the bake. |
| Supply classes the game looks up by name | Give your package a unique name. Add it as **Own package** (`newPackage`) and [arrange for it to load](#how-your-code-starts). |
| Change a class the game already uses | Add a **Game package** change (`packageChange`) for the package that owns the class. Check [which packages you can edit](11-Project-Format-Reference.md#script-fields). |

Next choose **one input per package**. You can mix the two approaches
across different packages in the same project.

- **Source files** work well while you edit. List the classes to
  [build from source](#build-scripts-outside-the-sdk). SDK Manager runs
  the UnrealScript compiler (UCC) and builds any clean copy it needs.
- **Compiled files** work when you already have a `.u` from the
  [matching compiler](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md).
  For a game package change, [supply the clean compile too](#add-a-script-package)
  so SDK Manager can tell which parts you changed.

## How your code starts

For a switch placed in a map, the game loads the actor with the level
and calls its events. A separate package of helper functions needs a
caller. If your helper never runs, check these steps in order.

1. **Delivery.** Check that the applied mod supplies the `.u`, or that
   a required mod supplies it. Seeing the class in UnrealEd only confirms
   that the editor found it.
2. **Loading.** If code must find a class by name at startup, preload its
   package. An ordinary mod can use a [player INI fragment](06-Settings-and-Assets.md#player-settings-and-key-bindings).
   A native [BioShock Script Extender (BSSE) plugin](../08-BSSE/README.md) can list its mod's own packages in
   [`startupPackages`](../08-BSSE/06-Startup-and-World-Visits.md#preload-a-script-package).
   A dependency rule alone does not load a package.
3. **Execution.** Choose the event that should call your function. A
   [controller callback](#start-a-separate-script-package) can run each
   time a controller starts, including after travel. For one call when
   the player has a pawn in each playable world, a BSSE plugin can
   [listen for a visit](../08-BSSE/06-Startup-and-World-Visits.md#visit-timing).
   A change of pawn alone does not start a new visit.

Choose one caller for the same initialization. Have the function return
a distinctive value or display a message. Test a fresh start, a return
trip and a save load to catch missing or repeated calls.

## Build scripts outside the SDK

Keep the project and its sources together in a writable folder outside
both installs. Set up the matching SDK and
keep the original game available. For a two-edition project, use two
`.bsproject` files beside the same source tree. Use edition-specific
source folders when the game classes differ. Copy only classes you want
to edit from that edition's fresh SDK export. Keep retail sources private.

For a working example, copy `BSSE\examples\Mixed` from the selected
workspace to a writable folder. Its `2007.bsproject` and `legacy.bsproject`
use this `components` array. The script build alone needs no plugin.

```json
[
  { "kind": "packageChange", "source": "Source/ShockGame", "compile": ["SampleRules"] },
  { "kind": "newPackage", "source": "Source/SampleTools", "compile": ["SampleProbe"] }
]
```

The last folder names the package. Each entry in `compile` names one
file under its `Classes` folder, without the extension. For example,
`Source/SampleTools/Classes/SampleProbe.uc` can call a static function in
`Source/ShockGame/Classes/SampleRules.uc`. List every class you add or
replace. Omit `baseline`. Edit these lists in a text editor and reopen
the project in SDK Manager. Build normally or pipe the command output
in PowerShell so the shell waits for SDK Manager to finish. Set `$sdk` to the
main SDK folder. Run the matching pair of lines from your project folder
with `$game2007` or `$gameLegacy` set to the corresponding game root.

```powershell
& "$sdk\System\SDKManager.exe" --build-project .\2007.bsproject "$sdk" "$game2007" | Out-Host
if ($LASTEXITCODE) { throw "2007 build failed" }
& "$sdk\System\SDKManager.exe" --build-project .\legacy.bsproject "$sdk\Legacy" "$gameLegacy" | Out-Host
if ($LASTEXITCODE) { throw "Legacy build failed" }
```

These commands build ordinary projects. For a
[prepared editor project](02-Mod-Projects.md#build-for-editor), run **Build for Editor**
after script edits. **Build** then uses the verified script inputs from
that selection when it creates the archive.

The source compiler runs the matching UCC in a private workspace. It checks
original packages. For game package changes, it also checks bulk data,
exports the game sources it needs and compiles a fresh baseline. It overlays your
listed classes, recompiles changed game packages in SDK order, then
compiles new packages in component order and checks a reload. Put new
dependencies first. In an ordinary project, prebuilt components and extra
packages in the SDK System folder cannot supply dependencies. For a
prepared project, see [dependency selection](11-Project-Format-Reference.md#dependency-selection).
Use trusted sources because UCC executes compiler directives.

For a game package change, SDK Manager compares the clean and edited
compiles and validates the archive against originals. For ordinary source
projects, the log gives a fresh `Build/<target>/Scripts/<build>/` path
with your `Edited` packages and
any `Clean` baselines. Keep these for comparison or
remove older builds to save space. Share the validated `.bsmod` only.
If compilation fails, check the named file, dependency order and edition.
The previous archive and earlier script builds remain available.

## Open a map with custom actors

If your project builds the package, use [Build for Editor](02-Mod-Projects.md#build-for-editor).
To deliver only the classes referenced by a map, see [embedInMap](11-Project-Format-Reference.md#script-fields).

For a separate editor package, put the compiled file for your edition in a folder inside
the project, for example `Intermediate\Editor\HarborActors.u`. Add
`"scripts": ["Intermediate/Editor"]` to
[editorSearchPaths](11-Project-Format-Reference.md#editor-search-paths)
in the `.bsproject`. Open that project in UnrealEd and choose the map.
The editor and baker can now resolve `HarborActors` without changing
the SDK's `System` folder. Keep SDK packages such as `ShockGame.u` out
of the script search folders.

## Add a script package

A map normally carries the classes you place in it. If it loads a separate
package by name, [compile your package](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md#compile-from-the-sdk-manager)
and add the resulting `.u` as an **Own package**. If another mod provides
it, [require that mod](08-Dependencies-and-Groups.md#set-load-order-and-groups). Check whether the game
also needs a [startup entry](#start-a-separate-script-package).

To change a **Game package**, keep two builds of the same package.

1. Before editing, [compile the unedited sources](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md#compile-a-game-package-from-its-sources).
   Copy the resulting `System\ShockGame.u`, for example, to
   `Clean\ShockGame.u` in your project folder. The file that setup copied
   from the game cannot serve as the clean compile.
2. Edit the sources and compile again. Select the edited `System\ShockGame.u`
   as **Source file** and your saved copy as **Clean SDK build**.
3. Repeat for each changed package. Click **Build** and review the
   [script checks](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md#script-checks-for-game-packages).

Different functions and default properties can merge. If two mods change
the same function or default property, check **Conflicts** in Mod Manager.
The later mod wins unless the player picks a winner for that entry.
Compatible [effect response additions](#add-effect-responses) can combine
on one property.

SDK Manager checks a standalone package against the selected game.
Mod Manager checks it again against the packages in the applied
combination. If a class or member is missing or a call is incompatible,
check the authoring edition, required mods and any losing script changes.
See [Standalone script checks](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md#standalone-script-checks).

## Add effect responses

Use the matching file, package and source class from the selected edition.

| Project INI | `packageChange` source | Class to include in `compile` |
| --- | --- | --- |
| `VisualEffects.ini` | `Source/IGVisualEffectsSubsystem` | `VisualEffectsSubsystem` |
| `SoundEffects.ini` | `Source/IGSoundEffectsSubsystem` | `SoundEffectsSubsystem` |
| `ModEffects.ini` | `Source/IGModEffectsSubsystem` | `ModEffectsSubsystem` |

1. Copy the exported class into its project package's `Classes` folder.
   Include it even if the only edits are in the INI. Copy the full INI
   into the project and list it under [editorConfig](11-Project-Format-Reference.md#project-configuration).
2. In the subsystem section, add one `EventResponse=` line per new name.
   Insert lines anywhere while preserving all existing lines and their
   order. Give each addition a unique name and a matching definition
   section. Supply the source class and specifications the response uses.
   Check spelling, including numeric suffixes. Names ignore case.
3. Declare the owning maps before **Build for Editor**. Open each map
   through the project and bake it under its declared name. A missing
   required response, class or specification still needs correction.
   Every winning map from a contributor requires its additions. Split
   maps into separate mods if they need different response lists.
   Check each effect in game. For examples see [Sound and Music](../03-Art-and-Audio/06-Sound-and-Music.md)
   and [Visual Effects](../03-Art-and-Audio/07-Visual-Effects.md).
4. Build the archive and test it alone, with another contributor, then
   after disabling each mod. Test an unrelated level too. The manager
   combines the names globally, while a baked map supplies its own
   definitions. An unrelated map can omit new responses. An original
   missing response still produces the game's usual diagnostic.

Test a round trip between maps when only one uses a source class.
For example, an encounter map might embed an enemy class that the
starting map never uses. The baker can mark the enemy's responses as
filtered in the starting map and omit their effect specifications.
Mod Manager keeps those additions inactive there, even after visiting
the encounter map. You can keep both maps in the same mod.

You can combine these additions with a BSSE plugin in the same mod
or in separate mods. Mod Manager generates the shared
`IGEffectsSystem.U` during **Apply**. Declare only the subsystems you
edit. When launching a BSSE profile, **Play** checks the generated
package against a fresh merge of the selected mods. This can take a
little longer for large profiles.

If Mod Manager 0.3.0 reports an unexpected override of
`IGEffectsSystem.U` or the game crashes on return to a map, update
Mod Manager to 0.3.3 or later. Review any changed files in **Manage mods**,
then apply your profile again before choosing **Play**. You can use
the same archive and maps.

At one insertion point, names follow mod order and then their order in
each mod. A name added by several mods appears once at the first matching
position. Disabling one contributor keeps the others. Use the same
definition when deliberately sharing a name. For distinct effects, use
different names.

Removing or reordering original names, introducing ambiguous repeats,
or changing another array keeps the whole-property replacement behavior.
See [conflicts and pins](08-Dependencies-and-Groups.md#read-conflicts-before-applying).
An edit to `IGEffectsSystem.EffectsSubsystem.PreBeginPlay` conflicts
with the map-specific response checks. Remove that edit before combining
the mods.

Additions require **archive format 3**, or **format 4** if the mod also
uses gameplay hooks. [Check the archive](11-Project-Format-Reference.md#check-the-output)
and tell players which Mod Manager they need. If an older mod replaces
the whole list, rebuild it from source to turn compatible edits into
additions that can merge.

## Start a separate script package

This example calls a helper in a separate package from the player
controller. It works without a native plugin. The controller records the
result so you can check it later without calling the helper again.
To leave the game's controller class unchanged, follow the
[Visit example](../08-BSSE/05-Calling-UnrealScript-from-a-Plugin.md#start-script-from-a-plugin)
instead.

**Compile in dependency order.** Start with a writable copy of the
[Mixed project](../08-BSSE/07-Packaging-and-Launching.md#try-scripts-and-a-bake). Game packages
compile first. `SampleTools` can use `ShockGame` directly. A reference to
`class'SampleProbe'` in ShockGame fails with `Can't find Class 'SampleProbe'`
because SampleTools compiles later. Moving a component earlier in the
project does not change the order of the game packages.

For a small example, replace the two sample classes with these versions.
The first defines the method the controller can call. Keep this class
in `Source\ShockGame\Classes\SampleRules.uc`.

```uc
class SampleRules extends Object abstract;

var int VisitResult;

static function int BeginVisit()
{
    return -1;
}
```

In `Source\SampleTools\Classes\SampleProbe.uc`, supply the implementation.

```uc
class SampleProbe extends SampleRules;

static function int BeginVisit()
{
    return 173;
}
```

Copy `ShockGame\Classes\ShockPlayerController.uc` from the matching
workspace to `Source\ShockGame\Classes`. Add `ShockPlayerController`
beside `SampleRules` in the project's ShockGame `compile` list. Add the
following functions to the controller copy. Put `StartSampleVisit();`
at the end of its existing `PostBeginPlay()`, keeping the original body
and superclass call. This example runs on controller startup. Travel can
create another controller, so keep one-time setup separate.

```uc
function StartSampleVisit()
{
    local class<SampleRules> EntryClass;

    class'SampleRules'.default.VisitResult = 0;
    EntryClass = class<SampleRules>(DynamicFindObject(
        "SampleTools.SampleProbe", class'Class'));
    if (EntryClass != None)
        class'SampleRules'.default.VisitResult = EntryClass.static.BeginVisit();
}

exec function CheckSampleVisit()
{
    ClientMessage("SampleTools.SampleProbe result " $
        class'SampleRules'.default.VisitResult, 'Important');
}
```

**Choose one way to preload the package.**

- For an ordinary script mod, add the [Bioshock.ini fragment](06-Settings-and-Assets.md#player-settings-and-key-bindings)
  with `PersistentPackages=SampleTools` under `[Startup]`. Use a test
  account or back up settings before applying. These are ordinary player
  settings, even when the game folder is a copy.
- For a BSSE mod, add [startupPackages to the plugin](../08-BSSE/06-Startup-and-World-Visits.md#preload-a-script-package)
  instead. Keep `PersistentPackages` out of BSSE settings fragments.

Build, install and apply. Bind `F8=CheckSampleVisit` in the active
`User.ini` (`R\BSSEUser.ini` for BSSE) for the gameplay contexts you use.
In a new Medical Pavilion visit, wait for the HUD and press F8. The command only reads the stored
result. **173** identifies the standalone implementation, **-1** the
base method and **0** no result. For zero, check the applied profile,
the startup list, the package and class spelling, the subclass and the
gameplay callback. Calling `DynamicLoadObject` by name alone did not
make this standalone class available during controller startup on either
edition. Restore your bindings after the test.

---

[Previous · Maps and Campaigns](03-Maps-and-Campaigns.md) | [Mod Development](README.md) | [SDK Guide](../README.md) | [Next · BSSE Deployment](05-BSSE-Deployment.md)
