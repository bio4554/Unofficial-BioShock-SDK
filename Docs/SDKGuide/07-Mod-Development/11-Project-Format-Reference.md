# Project Format Reference

[SDK Guide](../README.md) / [Mod Development](README.md)

A `.bsproject` is a UTF-8 JSON file you maintain with your inputs.
SDK Manager reads it and writes the player archive, `.bsmod`. Build
generates the archive's `mod.json`, including payload paths, hashes and
the SDK version. Keep those generated fields out of the source project.
The project reader rejects unknown fields.

## Complete example

Save this as `MenuPair.bsproject` next to a **writable copy** of the
[Flash examples](07-Flash-Patches.md#try-the-included-menu-project).
The two menu edits belong to the same group. To build the 2007 version,
change `target` to `bioshock-2007` and both `legacy-` filename prefixes
to `2007-`. Select that edition in SDK Manager, open the file and click
**Build**. Look for `sample.menupair-1.0.0.bsmod` in the target's build folder.

```json
{
  "projectVersion": 1,
  "target": "bioshock-legacy",
  "id": "sample.menupair",
  "name": "New Game menus",
  "version": "1.0.0",
  "author": "SDK sample",
  "rules": [
    { "kind": "groups", "id": "menus", "detail": "Both input modes" }
  ],
  "components": [
    { "kind": "flashPatch", "source": "legacy-mouse.json", "group": "menus" },
    { "kind": "flashPatch", "source": "legacy-controller.json", "group": "menus" }
  ]
}
```

This is an offline build example. The patches point to `ExampleHub`.
Before playing, [supply your own opening map](03-Maps-and-Campaigns.md#connect-a-campaign)
and adjust both patches. If you add a plugin, remove the group declaration
and both `group` fields.

## Project fields

| Field | Value |
| --- | --- |
| `projectVersion` | Required integer `1`. |
| `target` | `bioshock-2007` or `bioshock-legacy`. Must match the SDK workspace and game root. |
| `id` | Stable [mod ID](02-Mod-Projects.md#choose-an-id-and-version) such as `myname.harbor`. |
| `name`, `author` | Display strings, each 1 to 80 characters. |
| `version` | String such as `1.0.0` (default). Three numbers with an optional label, such as `1.0.0-beta1`. A labelled version sorts before the same version without a label. |
| `description`, `url` | Optional plain text and website strings. |
| `preview` | Optional path to a PNG or JPEG no larger than 2 MiB. |
| `editorSearchPaths` | Optional [editor search paths](#editor-search-paths) for working maps, art and compiled scripts. |
| `editorPackageOverrides` | Select [prepared game packages](#editor-build-settings). Use `{}` to derive them from components. |
| `editorConfig` | [Project INI files](#editor-build-settings) for compilation, loading and baking. |
| `editorProfile` | [Dependency archives, order, pins and groups](#editor-build-settings) to test in the editor. |
| `library` | Optional [Library settings](#library-fields) for the player. Omit for Unspecified. |
| `rules` | Optional array of [rule objects](08-Dependencies-and-Groups.md#write-rules-in-a-project). Each takes `kind`, `id` and optional `detail`. Use `detail` for the minimum version, conflict reason or group description. Omit it for ordering hints. |
| `components` | Array of inputs. A build needs at least one entry. Order new source packages after their dependencies. |

Use the spelling shown here. Relative paths start at the project folder.
Use forward slashes in JSON or escape each backslash as `\\`. Keep inputs
in the project tree when possible so that a copy builds elsewhere.

## Editor search paths

Close the project in SDK Manager. In a text editor, add `editorSearchPaths`
at the top level of your `.bsproject`, alongside `components`. For example,
this project lists working maps from two folders and loads custom actor
classes from `Intermediate\Editor`.

```json
{
  "projectVersion": 1,
  "target": "bioshock-legacy",
  "id": "sample.harbor",
  "name": "Harbor",
  "author": "Harbor team",
  "editorSearchPaths": {
    "maps": ["Maps", "Maps/Modified"],
    "content": ["Art/Shared", "Content"],
    "scripts": ["Intermediate/Editor"]
  },
  "components": []
}
```

| Array | Files | Default if omitted |
| --- | --- | --- |
| `maps` | Working maps in **Choose a map** | `[".", "Maps"]` |
| `content` | Complete art packages (`.pkg`) | `["Content"]` |
| `scripts` | Compiled editor packages (`.u`) | `[]` |

Use relative folders inside the project. A single dot means the project
folder. List each folder directly, including nested ones. Subfolders are
not searched automatically. Use forward slashes, avoid links and junctions,
and keep full file paths under 200 characters. Each array replaces its
default. An empty array disables that search.

UnrealEd and UCC search package folders in the order shown in each array
before using the edition library. The first matching package wins. Keep
art and script names distinct and leave SDK script names reserved.
Use separate outputs for each edition. Build the editor `.u` files before
opening a map that uses them. A script source folder alone cannot supply
the compiled classes.

Open the saved project in UnrealEd and choose the working map. Restart
UnrealEd after changing paths or replacing packages. SDK Manager preserves
these settings when you save. Search folders are for authoring only.
Add the [components](#component-fields) you want to ship separately.

## Editor build settings

Any one of these three objects selects [Build for Editor](02-Mod-Projects.md#build-for-editor).
Running that command for the first time adds `"editorPackageOverrides": {}`
to a project without these settings. Projects with only `editorSearchPaths`
keep their ordinary search behavior. Keep `projectVersion` at `1`.

Use paths relative to the project folder for scripts, baselines, INI files
and dependency archives. Do not use absolute paths, `..`, links or junctions.
SDK Manager saves the fields with the project. None enter the player manifest.

For example, add the following fields to a project that already has
a `packageChange` for `Source/ShockGame`, a `gameplayIni` component for
`Config/Spawning.ini` and a dependency on `harbor.base`. Replace the
sample class, property, group and file names with yours.

```json
{
  "editorPackageOverrides": { "ShockGame": "Source/ShockGame" },
  "editorConfig": {
    "Ai.ini": "Config/Ai.ini",
    "Spawning.ini": "Config/Spawning.ini"
  },
  "editorProfile": {
    "order": ["Dependencies/Base.bsmod", "$project"],
    "drops": ["harbor.base:optional"],
    "pins": [
      { "mod": "harbor.base", "package": "ShockGame", "entry": "default HarborRules.Distance" }
    ]
  }
}
```

### Package selection

All `packageChange` and `newPackage` components participate. An explicit
override must name one of the [ten game packages](#script-fields) and point
to the same source directory or edited binary as its `packageChange`.
A binary still needs its clean compile. SDK Manager checks the change
against the original files and prepares the merged package. UnrealEd and
UCC load this exact file before searching the usual folders. Leave
`Core`, `Engine`, `Editor` and `UnrealEd` in the SDK.

Use `editorSearchPaths.scripts` for additional new packages. Keep their
names distinct from prepared and SDK packages. Give each package one
provider. A second copy cannot supply missing classes or defaults.

### Project configuration

Start with complete files from the selected edition's `System` folder.
Copy them into the project before editing. Keep repeated keys in order.
Omitted files use the generated defaults unless the merged game
configuration supplies that file.

| `editorConfig` key | How the change reaches the game |
| --- | --- |
| `Ai.ini`, `Weapons.ini` | The compiler reads your copies after the clean compile. Deliver the affected classes in the script changes or through the map. For runtime INI edits, add a [gameplay INI component](06-Settings-and-Assets.md#change-settings). |
| `Spawning.ini` | Include a `gameplayIni` component pointing to that same file. The editor uses the resolved spawning table, including dependency changes. |
| `VisualEffects.ini`, `SoundEffects.ini`, `ModEffects.ini` | The compiler reads the response lists. The baker uses the relevant definitions. Deliver [new response names](04-Script-Packages.md#add-effect-responses) in the matching package changes and bake the affected maps. |

The editor uses complete project files in preference to generated copies.
Spawning uses the merged runtime file. The three response lists follow
the final package defaults. The editor keeps other mods' map-specific
names in the global list without requiring those definitions locally.

### Dependency selection

`order` defaults to `["$project"]`. Include `$project` exactly once.
List each dependency archive explicitly. Put requirements before their
dependents. For source compilation SDK Manager makes earlier providers
available for packages the project does not rebuild. It compiles your
own changes against a clean baseline and merges contributions afterward.
A later archive cannot supply a compile-time dependency.

Use `drops` for `mod.id:group` choices. Each `pins` entry names a mod ID,
package and script entry as shown in **Conflicts**. Omit both arrays
to use normal load order without manual group exclusions. Check the final
group and conflict results after building. [Distribution rules](08-Dependencies-and-Groups.md#set-load-order-and-groups)
tell players which other mods they need. The player chooses its own order
and pins.

## Library fields

Use one of these objects as the value of `library`. The SDK packs the
same object as `x-library` in `mod.json`. Omit the entire field to let
the player decide. Keep a [project copy](02-Mod-Projects.md#describe-your-mod-for-library)
for teammates who need an earlier SDK.

| Value | Start |
| --- | --- |
| `{"type":"playable","start":"map","map":"Harbor"}` | Open Harbor directly. |
| `{"type":"playable","start":"game"}` | Start from the game menu, including New Game campaigns. |
| `{"type":"playable","start":"choose"}` | Ask the player to choose. Requires a playable level. |
| `{"type":"modification"}` | Start BioShock normally with this mod. |
| `{"type":"utility"}` | Provide supporting content for other mods and sets. |

For `map`, match the unique `newMap` filename stem or `mapReplacement`
target in this project. Case is ignored for the stem. Omit the folder
and `.bsm` extension. Avoid `_int` companions, display titles and names
starting with `-` or `.`. For example, `Maps/Harbor.bsm` supplies `Harbor`.
Keep launch switches on the map component. The SDK rejects unknown fields,
missing targets and ambiguous starts. The player ignores an unsupported
suggestion in an otherwise valid archive and explains why in Details.

## Component fields

Every component takes `kind`. Supply `source` except for `inputContext`.
For ordinary components, `name` is an optional display label and `group`
selects one declared group. A component's `target` names a game resource. The top-level
`target` selects the edition. Use one component per target.

| `kind` | `source` | Other inputs |
| --- | --- | --- |
| `newMap` | Main `.bsm` with a unique name | Optional map fields below. The filename supplies the installed level name. |
| `mapReplacement` | Main `.bsm` baked for the retail level | `target` is the retail name without `.bsm`, defaulting to the source stem. Same optional map fields. |
| `newPackage` | Your own compiled `.u` or a package folder | For a folder, supply `compile`. Keep the name distinct from game and toolchain packages. |
| `packageChange` | Edited game `.u` or a package folder | For a binary, `baseline` is the clean SDK compile with the same filename. For a folder, supply `compile` and omit `baseline`. |
| `modIni` | Complete [mod settings file](#mod-settings-files) | The source filename sets the target. Omit `target` and `reloadClasses`. |
| `gameplayIni` | Complete edited INI | `target` is the **Retail INI** name. Defaults to the filename. Legacy also supports `NarrativeCollectible.ini`. |
| `playerIni` | INI fragment | `target` is `Bioshock.ini` or `User.ini`. Defaults to the filename. |
| `mediaReplacement` | A `.bik`, `.swf` or `.fsb` | `target` is the matching **Retail file** path relative to the game root, including its extension. |
| `textureReplacement` | DDS or prepared `.bcf` | For a DDS, set `target` to the listed `Package.Object`. A fragment identifies its own records and references local `.blk` files. |
| `flashPanel` | [New Flash panel](07-Flash-Patches.md#add-a-standalone-flash-panel) in FWS v6 format | Optional `target` is the movie name. Optional `companion` is a controller SWF. Optional [`layout`](07-Flash-Patches.md#use-symbols-from-the-stock-library) places stock clips on both movies. Leave `group` out. |
| `flashPatch` | [BioFlash patch JSON](07-Flash-Patches.md#inspect-and-patch-flash-actions) | The patch identifies the movie. Only `name` and `group` are optional. Omit `target`. |
| `inputContext` | Omit | Supply the [modal input declaration](06-Settings-and-Assets.md#modal-input-availability) in `input`. |
| `nativePlugin` | Your Win32 DLL | One plugin per archive. Use the [native plugin fields](#native-plugin-fields) below. |

### Mod settings files

```json
{ "kind": "modIni", "source": "Mod_Harbor.ini" }
```

- Start the filename with `Mod_` and finish with `.ini`. Between them
  use 1 to 48 ASCII letters, digits or underscores, starting with a
  letter. Two active files cannot share a name, even with different case.
- Use plain ASCII up to 64 KiB per file, LF or CRLF line endings and
  at most 1,024 characters per line. Blank lines, horizontal tabs and
  whole-line comments starting with a semicolon are allowed.
- Include at least one `[Section]` and a `Key=Value` entry. Start section
  and key names with a letter or underscore. Continue with letters,
  digits, underscores or periods, up to 63 characters in total.
  Repeated keys keep their order.
- Build writes the complete file under `settings/`. Other components in
  the same mod can affect the [archive format](#check-the-output).

See [Ship your own INI](06-Settings-and-Assets.md#ship-your-own-ini)
for the matching reader and a sample project.

### Optional BSSE reloads

On `gameplayIni` or `flashPanel`, `reloadClasses` is a nonempty array of
exact `Package.Class` names from **Reload with BSSE**. Omit the field
to opt out. A panel accepts only `["Engine.FlashGUIController"]`.
Each component lists a class at most once. The player combines requests
for up to 32 distinct classes. Leave groups blank in BSSE archives.
The early access player combines reloads across enabled archives. A native plugin is optional.
See [Reload class defaults](06-Settings-and-Assets.md#reload-class-defaults-with-bsse).

### Map fields

`companion` points to the matching `_int.bsm`. `catalog` points to the
merged `Catalog.bdc` from the bake, with its block alongside it. Omit
unused paths. `title` is the display title. `args` is **one string**
such as `"-nointro -windowed"`. See [launch options](03-Maps-and-Campaigns.md#choose-how-to-start).

### Script fields

`compile` is a nonempty array of unique class names without `.uc`.
For example, `"source": "Source/HarborCode"` and `"compile": ["HarborRules"]`
read `Source/HarborCode/Classes/HarborRules.uc`. The last folder names the
package. Start names with a letter and use up to 64 letters, digits or
underscores. List each package once. See [source builds](04-Script-Packages.md#build-scripts-outside-the-sdk).

The game packages eligible for changes are `ShockGame`, `ShockAI`,
`Tyrion`, `VengeanceShared`, `Scripting`, `FMODAudio`, `IGEffectsSystem`,
`IGModEffectsSubsystem`, `IGSoundEffectsSubsystem` and `IGVisualEffectsSubsystem`.

To carry referenced classes in baked maps, add `"embedInMap": true`
to an ungrouped `newPackage` with a `compile` list in a prepared project.
The editor loads the compiled package. The archive omits the separate
`.u` and needs a map component. Include every class the map needs through
a reference the baker can follow. For classes loaded by name alone, use
a separate package and arrange [startup](04-Script-Packages.md#start-a-separate-script-package).

### Native plugin fields

Use `pluginId` (a positive 32-bit unsigned integer matching your DLL,
excluding the reserved `0x42535345`), `abi` (decimal `1112735746`),
`context` (`"game-thread"`) and `services` (an array of versioned service
names including `core.log@1.0`). Optional `startupPackages` lists this
mod's new packages once each, without `.u`. Use the declarations from
the [native API reference](../08-BSSE/09-Native-API-Reference.md#draft-contract).

For [gameplay hooks](../08-BSSE/10-Gameplay-Hooks.md), include
`game.hooks@1.0` with logging, frames and discovery. Set `hooks` to the
relative path of your `.bshooks` definition. Keep the generated header and
lock file beside it. Build checks all three and the DLL. Hook users require
archive format 4. The project itself remains version 1.

Only ungrouped `newMap`, `mapReplacement`, `newPackage`, `packageChange`,
`textureReplacement`, `gameplayIni`, `modIni`, `flashPatch`, `flashPanel`,
[`mediaReplacement`](06-Settings-and-Assets.md#replace-media),
[`playerIni`](06-Settings-and-Assets.md#private-settings-with-bsse) and `inputContext` entries
may accompany the plugin. See [BSSE Deployment](05-BSSE-Deployment.md)
for a project combining a map, scripts and a DLL.

For `flashPanel`, use a unique movie name up to 48 ASCII characters.
Start with `FP_` and a letter. Continue with letters, digits or underscores.
Omit `target` to use the source filename without its extension. Build adds
`FP_` if needed when deriving the name. Set it explicitly if the filename
could change. Each SWF must be at most 128 MiB. A layout
is a JSON list of placements used only at build time. Leave it out for
self-contained movies and files with existing runtime links. A second project cannot
claim the same movie name in one profile, even with different letter case.

For a retail map replacement with a plugin, keep the retail filename
on the baked map and its optional companion. For example, bake
`1-Medical.bsm` for target `1-Medical` and use `1-Medical_int.bsm`
for its companion. Renaming a bake can leave its bulk data under
the wrong level name.

Build and Test check this combination before compiling scripts. If an
error names a group, remove the component's `group` only if it can safely
stand alone. Use a whole movie for new HUD artwork. Use a
[Flash patch](07-Flash-Patches.md) to edit existing commands or strings.
Choose one method per movie. For Bink and sound bank formats, see
[Replace media](06-Settings-and-Assets.md#replace-media).

Keep executables out of the payload. The only permitted DLL is the one
declared by `nativePlugin`. Install the matching BSSE runtime with the SDK.

## Check the output

Open `Build\<target>\<id>-<version>.bsmod` with a ZIP viewer. Check
`mod.json` for the edition, ID, version and payload. The builder turns
`rules` into separate manifest lists, splits map switches into an array
and writes a native plugin under `plugins`. To make changes, edit the
project or its sources, then [build again](02-Mod-Projects.md#build-from-powershell).

Keep `projectVersion` at `1` in the editable project. SDK Manager sets
`formatVersion` in the archive automatically. The first matching row
determines which format the player's Mod Manager must support.

| What the archive contains | Format |
| --- | --- |
| [Gameplay hooks](../08-BSSE/10-Gameplay-Hooks.md), even alongside other changes | 4 |
| [Effect response additions](04-Script-Packages.md#add-effect-responses) | 3 |
| A [mod settings file](#mod-settings-files) (`modIni`) | 2 |
| Other combinations | 1 |

Test with the Mod Manager you recommend to players. An older reader can
reject an archive even if it accepts the individual files.

---

[Previous · Publishing Updates](10-Publishing-Updates.md) | [Mod Development](README.md) | [SDK Guide](../README.md) | [Next · Your First BSSE Plugin](../08-BSSE/01-Your-First-BSSE-Plugin.md)
