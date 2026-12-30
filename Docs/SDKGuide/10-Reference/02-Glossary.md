# Glossary

[SDK Guide](../README.md) / [Reference](README.md)

Look up a file extension, tool or term here. For help choosing a tool,
see [Choose how to make a change](../01-Getting-Started/01-Introduction.md#choose-how-to-make-a-change).

| Term | Meaning |
| --- | --- |
| `.blk` | A bulk content file. It holds the large texture data that is not stored inside a map or a package. `Catalog.bdc` indexes it. |
| `.bsm` | The baked map extension. The game loads these files. The BioShock editor opens them too. |
| `.bsmod` | A mod archive for one game edition. Give players this file to [add to Mod Manager](../07-Mod-Development/09-Testing-with-Mod-Manager.md#test-the-archive). |
| `.bsproject` | The editable [project file](../07-Mod-Development/02-Mod-Projects.md). It describes the mod and points to its inputs. Keep those files with the project. |
| `.pkg` | A content package file. Every content library package uses it. |
| `.swf` | A Flash movie. BioShock uses these files for menus, the heads-up display and interactive panels. |
| `.t3d` | The text format for brushes and maps. The BioShock editor imports and exports it. |
| `.u` | A compiled UnrealScript package. See [how the game loads and runs your code](../07-Mod-Development/04-Script-Packages.md#how-your-code-starts). |
| `.uc` | The source file for one UnrealScript class. |
| `.unr` | The saved map extension. File > Save writes it. |
| `#exec` | A directive in a `.uc` file that runs an import command when `ucc make` parses the class. It imports textures, static meshes and materials into the package. See [Importing Assets with UCC](../06-UnrealScript-and-UCC/02-Importing-Assets-with-UCC.md). |
| action | One step of a script: an object in a Script actor's `Actions` list. Each action does one thing, for example open a door, wait, or test a condition. The Properties window shows each action as a sentence. |
| Actions list | The `Actions` property of a Script actor: the ordered list of actions that run when the script receives a message. |
| actor | Any object placed in a map: a light, a static mesh actor, a PlayerStart, a ZoneInfo, a volume. Actors have properties that you edit in the Properties window. |
| animation package | The object that holds a skeletal mesh's skeleton and clips. It lives in the mesh's group; every mesh of the group shares it. See [Skeletal Meshes and Animation](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md). |
| ambient light | The light that a zone applies to every surface without a light source. The ZoneInfo sets it. |
| apply | In Mod Manager, make the changes from the chosen mods take effect in a game installation. Adding a download to Library alone leaves the game unchanged. |
| archetype | A named section of `System\Spawning.ini` that says what a spawned AI looks like: its class, mesh, skins, attachments and health. The spawning manager's `AIArchetypeNames` lists the ones a map uses. See [Spawning AI](../05-Gameplay-Systems/04-Spawning-AI.md). |
| bake (noun) | The playable output of a map build, including the baked map and any companion files. |
| bake (verb) | Convert a working map into the format the game loads. See [Bake a map](../02-Level-Design/06-Build-Save-Bake-and-Play.md#bake-a-map). |
| baked map | A `.bsm` file. Keep the editable `.unr` for further work. |
| bind pose | The rest pose of a skeletal mesh. An actor with no StartingPose draws in this pose. |
| clip | One animation of a skeletal mesh, named after the action it was exported from. Scripts and actor properties refer to a clip by its name. |
| binding | A field of an action that takes its value from a variable or from a nested action when the action runs. Type a variable's name in the field, or use the field's Use Action button for a nested action. |
| BioFlash | A tool for inspecting Flash movies, editing actions and checking shared artwork. See [Flash Patches and Panels](../07-Mod-Development/07-Flash-Patches.md). |
| Booty | The class of a corpse that a Little Sister can gather ADAM from. See [Corpses](../05-Gameplay-Systems/07-Corpses.md). |
| brush | A convex solid that you add to or subtract from the world. Brushes define the BSP. |
| BSP | Binary space partitioning: the world geometry that the CSG operations of the brushes produce. The BSP defines the zones, the collision of the world, and the lightmapped surfaces. |
| BSSE | The [BioShock Script Extender](../08-BSSE/README.md). It runs inside supported builds of the game and can reload settings or host native plugins. |
| Build for Editor | A [project build](../07-Mod-Development/02-Mod-Projects.md#build-for-editor) that lets UnrealEd use the project's scripts, settings and selected dependencies while you work. Use **Build** for the archive you share. |
| builder brush | The red brush. You shape it with the brush builders and then add or subtract it. It is not part of the world. |
| bulk content | `Catalog.bdc` and the `.blk` files in the game's `Content\BulkContent` folder. They hold the large texture data of the game. |
| callback | A function that runs when a specific event occurs. A [BSSE plugin](../08-BSSE/02-Plugin-Lifecycle.md#choose-a-callback) can receive a callback when a level becomes playable, for example. |
| class default | A value a class supplies for a property. The game can use the value compiled into the script package even after an INI edit. See [Reload class defaults](../07-Mod-Development/06-Settings-and-Assets.md#reload-class-defaults-with-bsse). |
| `Catalog.bdc` | The index of the bulk content. It maps each texture to a `.blk` file, an offset and a size. An externalized bake writes a merged copy. |
| closure | The set of every object that a map references, directly or through another object. The bake embeds the closure. |
| commandlet | One command of `UCC.exe`, for example `make` or `batchexport`. `ucc <commandlet> <parameters>` runs it. See [UCC Commandlet Reference](../06-UnrealScript-and-UCC/03-UCC-Commandlet-Reference.md). |
| component | One part of a mod project, such as a new map, a script change or a sound bank. The [component type](../07-Mod-Development/02-Mod-Projects.md#choose-the-components) determines how SDK Manager handles the input. |
| Content Browser | The browser that lists every asset of the content library and of your own packages in folders, without loading the packages. See [Interface Tour](../01-Getting-Started/03-Interface-Tour.md). |
| content library | The decooked packages in `<SDK folder>\Content\`. They hold the game's shared meshes, textures, materials and sounds. |
| corpse | A placed `Booty` actor. See [Corpses](../05-Gameplay-Systems/07-Corpses.md). |
| CSG | Constructive solid geometry: the add, subtract, intersect and deintersect operations of the brushes. |
| cutout, masked | A material that discards pixels by an alpha mask, for example a fence or a grate. |
| deploy | To copy a baked map, its `.blk` and the merged catalog into the game's install. |
| directional light | A Light actor with LightEffect set to LE_Directionallight. It is a beam of parallel rays along the rotation of the actor. The beam is a cylinder, LightWidth wide and LightRadius deep. See [Lighting](../03-Art-and-Audio/04-Lighting.md). |
| Dynamic Light view mode | The view mode that shows the game's look: textures, static lighting, normal maps and specular. |
| edctl | The [command-line client](../09-Automation/01-Automation-with-edctl.md) that sends commands to an editor running with `-edserver` and reads its replies. |
| editing format | The saved map format. It holds the map's own content and imports the rest from the content library. |
| `EditPackages` | The lines under `[Editor.EditorEngine]` in `System\BioShockSDK.ini` that list the script packages, in load order. The BioShock editor loads them at start; `ucc make` compiles the listed packages that have no `.u` file. |
| externalize | To write the large texture data of a bake into a `.blk` file instead of the `.bsm`. |
| fake backdrop | A surface flag that marks a surface as sky. The sky zone shows through it. Light rays pass through it. |
| Flash panel | A [separate interactive screen](../07-Mod-Development/07-Flash-Patches.md#add-a-standalone-flash-panel) that a mod opens from UnrealScript. |
| Flash patch | A [set of edits](../07-Mod-Development/07-Flash-Patches.md#choose-a-flash-component) to strings or commands in an existing movie. |
| FlyingPathNode | A navigation point in the air. Security bots move over them. You place them by hand. See [AI Paths](../05-Gameplay-Systems/03-AI-Paths.md). |
| game-critical action | An action with `bIsGameCritical` True. The game runs it at once, without waiting, when a level change or a save interrupts the script. |
| geometry build | Build > Rebuild Geometry Only. It runs the CSG, builds the BSP and computes the zones. |
| `Global_` variable | A script variable whose name starts with `Global_`. Every script can read it, and it survives a level change. |
| gameplay hook | A [BSSE callback](../08-BSSE/10-Gameplay-Hooks.md) that lets a plugin observe or change a supported function call. Available operations depend on the game build and how the function is called. |
| group | A named subdivision inside a package, for example `Gen_Decor.Furniture`. Objects are named `Package.Group.Name`. |
| handle | In BSSE, a [temporary identifier](../08-BSSE/03-Objects-and-Handles.md#how-long-a-handle-lasts) for a game object. A plugin must check that the object still exists and discard the handle when the world changes. |
| `HackInfoName` | The property that names the section of `System\Hacking.ini` with an actor's hack puzzle. See [Hacking](../05-Gameplay-Systems/09-Hacking.md). |
| HOM | Hall of mirrors: a view through a leak or a missing surface. Previous frames smear across the gap. |
| Label | The `Label` property of an actor, in the Scripting category. Scripts and actions name actors by Label. Several actors can share one Label. The action determines whether it uses all matches or only the first match. See [Scripting Action Reference](../04-Level-Scripting/03-Scripting-Action-Reference.md). A Label differs from `Tag` and from the level name. |
| Library | The [Mod Manager view](../07-Mod-Development/09-Testing-with-Mod-Manager.md#start-a-map-with-mod-manager) where players add downloads and choose a mod or mod set to play. The editor's content library holds assets for building levels. |
| level name | The name that the game uses for a map. It must equal the deployed file name without the extension. The Bake Map dialog sets it. |
| light shape gizmo | The wire shape that the viewports draw for a selected light. It shows the sphere, the cone or the beam that the light reaches. See [Lighting](../03-Art-and-Audio/04-Lighting.md). |
| lightmap | The per-surface texture that holds the baked light values of a BSP surface. |
| lightmap scale | The size in units of one lightmap texel on a BSP surface. A smaller value gives sharper shadows. Set in Surface Properties. |
| lighting build | Build > Rebuild Lighting Only. It runs the BioShock lighting bake. |
| lit, unlit | A lit surface receives light. An unlit actor ignores lights and shows its material at full brightness. |
| loot slot | A `LootSlot` object with a `LootSpec` that says what a pickup, a container slot or an AI holds. See [Pickups and Loot](../05-Gameplay-Systems/01-Pickups-and-Loot.md). |
| loot table | A section of `System\LootTables.ini`: a weighted list of items that a `LootTableSpecification` rolls on. See [Pickups and Loot](../05-Gameplay-Systems/01-Pickups-and-Loot.md). |
| luminance | The baked light value stored per static mesh vertex or per lightmap texel. The game multiplies it by the light colour. |
| machine | A `ShockMachine` actor that the player uses: a vending machine, the Gatherer's Garden, the Health Station, the U-Invent, the Gene Bank, Power to the People, the Bot Shutdown Panel. See [Machines](../05-Gameplay-Systems/02-Machines.md). |
| material | An object that describes how a surface is drawn: its textures, colours, blending and animation. A texture is one kind of material. |
| message | The event that starts a script. A trigger, a mover, a timer, the level start or another script sends it. It carries the sender's Label and, for some classes, extra fields. |
| message class | The class of a message, for example `MessageTriggerVolumeEnter`. A Script actor's `scriptMessageClass` selects which class it listens to. |
| message filter | The `messageFilter` property of a Script actor: a message object whose filled-in fields must match the incoming message for the script to run. |
| mod group | Components within one mod that the author [groups together](../07-Mod-Development/08-Dependencies-and-Groups.md#set-load-order-and-groups). A group can represent an optional feature. |
| Mod Manager | The player application. Use it to [test a mod](../07-Mod-Development/09-Testing-with-Mod-Manager.md), manage downloads in Library, combine mods and restore game files. Press **F1** for player help. |
| mod package | In the compiler chapters, a [script package of your own](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md#the-three-kinds-of-script-packages) (`.u`). A mod archive (`.bsmod`) can contain several packages. |
| mod set | A [named selection of mods](../07-Mod-Development/09-Testing-with-Mod-Manager.md#check-a-combination) and choices such as load order for one game installation. Also called a profile in command-line tools. |
| mover | A brush that moves between key positions, for example a door or a lift. |
| native plugin | A 32-bit Windows library (DLL) that [BSSE loads](../08-BSSE/README.md#how-a-bsse-mod-runs) into the game. It runs with your Windows permissions. Install only code you trust. |
| ortho view, orthographic view | A viewport that shows the map from the top, the front or the side without perspective. |
| package | A `.pkg` or `.u` file, or the container of objects inside a map. Objects live inside packages. |
| path build | Build > Rebuild AI Paths. It builds the path network from the PathNodes. |
| PathNode | An actor that marks a point of the AI path network. |
| perspective view | The 3D viewport. |
| pin | A [choice in Mod Manager](../07-Mod-Development/08-Dependencies-and-Groups.md#read-conflicts-before-applying) that sets the winner for one contested script entry without moving the whole mod. |
| Play Map | The editor's **Build > Play Level** command (Ctrl+P). It bakes and launches the map. Use [Play in Mod Manager](../07-Mod-Development/09-Testing-with-Mod-Manager.md#choose-the-launch-path) to test the archive. |
| PlayerStart | The actor that marks where the player enters the map. |
| portal | See zone portal. |
| private profile | The [separate settings and saves](../08-BSSE/07-Packaging-and-Launching.md#find-the-private-profile) a BSSE mod set uses by default. Switching between private and regular data leaves the saves in each location. |
| Properties window | The window that shows the properties of the selected actors (F4), surfaces (F5) or the level (F6). |
| ranged property | A numeric property with a fixed minimum and maximum, for example LightBrightness from 0 to 5. |
| realtime preview | A viewport state in which animated materials and effects play. Press P in a viewport to toggle it. |
| runtime | In BSSE, the part of the extender that runs inside BioShock. [Mod Manager](../08-BSSE/README.md#how-a-bsse-mod-runs) supplies it for each supported game build. |
| save | File > Save or File > Save As. Writes the editing format. |
| saved map | A `.unr` written by File > Save. It needs the content library to open. Keep it as the master copy. |
| script | In this guide, a level script: a Script actor's Actions list, edited in the Properties window with no code ([Level Scripting](../04-Level-Scripting/README.md)). The class code of the game's packages is called UnrealScript, and a compiled `.u` file is a script package ([UnrealScript and UCC](../06-UnrealScript-and-UCC/README.md)). |
| Script actor | The actor that holds a script: a message class to listen to, a `TriggeredBy` list of Labels, and an `Actions` list. |
| ScriptableMover | A mover that scripts drive. It listens to messages named in its `TriggeredBy` and sends mover messages when it opens and closes. |
| service | A [set of functions](../08-BSSE/02-Plugin-Lifecycle.md#declare-and-connect-services) that BSSE provides to a plugin or a plugin offers to UnrealScript. |
| security system | Cameras, turrets, security bots, the alarm and the Bot Shutdown Panel. See [Security](../05-Gameplay-Systems/08-Security.md). |
| semisolid | A brush type that adds solid geometry but does not split the BSP of other brushes. Use it for detail such as pillars. |
| shader | The Shader material class. It combines a diffuse texture, a normal map, specular, emissive and opacity inputs into one lit material. |
| sheet | A flat, one-sided brush with no volume. Zone portals and some decals are sheets. |
| skeletal mesh | A mesh with bones that animates. Characters and animated props use it. See [Skeletal Meshes and Animation](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md). |
| socket | A named point on a bone of a skeletal mesh where the game attaches things. In a glTF file, an Empty named `SOCKET_<name>` under a bone. |
| sky zone | The zone that holds the sky. A SkyZoneInfo marks it. Fake backdrop surfaces show it. |
| spawn zone | A `SpawnZoneInfo` of the spawning manager: a named logical zone that groups spawners, vents and corpses and holds the repopulation settings. Not a BSP zone. See [Spawning AI](../05-Gameplay-Systems/04-Spawning-AI.md). |
| spawner | An actor that creates an AI when the map starts or when a script asks: `AggressorSpawner`, `ProtectorSpawner`, `TurretSpawner`, `SecurityCameraSpawner`, `SecurityBotSpawner`. See [Spawning AI](../05-Gameplay-Systems/04-Spawning-AI.md) and [Security](../05-Gameplay-Systems/08-Security.md). |
| spawning manager | The `SpawningManager` object on the LevelInfo that owns the spawn zones, the patrols, the archetype names and the AI loot. See [Spawning AI](../05-Gameplay-Systems/04-Spawning-AI.md). |
| special lit | A light or a surface with a SpecialLitChannel. A light and a receiver interact only when their channels match. |
| StartingPose | The property of a corpse or other animated-mesh actor that names the animation and pose marker it is placed in. The BioShock editor draws the actor in that pose. |
| static mesh | A mesh that does not animate. Most of the visible detail of a BioShock level is static meshes. |
| static mesh actor | An actor that places a static mesh in the map. |
| surface | One polygon face of the BSP. You select surfaces and set their material and alignment in Surface Properties. |
| the BioShock editor | This modified UnrealEd. It reads and writes BioShock's file formats. |
| the game | The copy of BioShock (2007) or BioShock Legacy Edition selected for [your workspace](../01-Getting-Started/02-Setup.md#choose-the-game). |
| SDK | The Unofficial BioShock Software Development Kit. It includes the [tools for building and testing mods](../01-Getting-Started/01-Introduction.md#what-the-sdk-is) and this guide. |
| SDK Manager | The application you use to [set up a workspace](../01-Getting-Started/02-Setup.md#the-sdk-manager), start the editor, compile scripts and build mod archives. |
| the SDK folder | The installation folder (default `C:\BioShockSDK`). Run `System\SDKManager.exe` here for both editions. |
| texture | A bitmap material. Textures are the inputs of shaders and can be applied to surfaces directly. |
| transform gizmo | The colored handles on the pivot of the selected actors. Drag them to move, rotate or scale the selection, in world space or in the space of the selected actor. See [Viewports and Navigation](../01-Getting-Started/04-Viewports-and-Navigation.md). |
| trigger | An actor that sends a message when something enters it: `TriggerRadius` (a sphere) or `TriggerVolume` (a brush shape). |
| TriggeredBy | The property, in the Scripting category, that lists the Labels a Script actor or a ScriptableMover listens to. Separate several Labels with commas. |
| `UCC.exe` | The command-line tool of the SDK, `System\UCC.exe`. It runs one commandlet and exits. It reads the same `System\BioShockSDK.ini` as the BioShock editor and runs from `System\`. |
| `ucc make` | The commandlet that compiles the script packages. It compiles every `EditPackages` package that has no `.u` file and writes `System\<Package>.u`. |
| units | Unreal units. The player's collision cylinder is 136 units tall and 68 units wide. Rotation uses 65536 units per full turn. |
| UnrealScript | The script language of the engine. The game's classes are written in it. [UnrealScript and UCC](../06-UnrealScript-and-UCC/README.md) explains how to compile a package of your own; the guide does not teach the language. |
| variable | A named value that scripts create and read at run time with the variable actions. Its type follows its content: number, True/False, name or text. |
| vent | A `PlacedGathererVent` actor. The Little Sister comes out of it. See [Little Sisters and Gatherer Vents](../05-Gameplay-Systems/06-Little-Sisters-and-Gatherer-Vents.md). |
| view mode | The rendering mode of a viewport: Wireframe, Zone/Portal, Texture Usage, BSP Cuts, Textured, Lighting Only, Dynamic Light or Lit Untextured. |
| visit | In BSSE, [one stay in a game world](../08-BSSE/06-Startup-and-World-Visits.md#visit-timing). Travel or loading a save can start a new visit even if the level has the same name. |
| Vita-Chamber | A `ResurrectionStation` actor that revives the player. A script must activate it. See [Machines](../05-Gameplay-Systems/02-Machines.md). |
| volume | An actor with a brush shape that marks a region, for example a blocking volume or a fluid volume. |
| watcher | An object that a script creates to test a condition every second and send a `MessageWatcher` when it becomes true. |
| workspace | The files the SDK uses for one edition. The 2007 workspace is the main SDK folder. The Legacy workspace is its `Legacy\` subfolder. See [Choose the right workspace](../README.md#choose-the-right-workspace). |
| zone | A region of the BSP separated from other regions by zone portals. Each zone has its own ambient light, fog and sound settings. |
| zone portal | A sheet brush with the portal flag. It splits the BSP into zones. |
| ZoneInfo | The actor that sets the properties of the zone it is placed in. A zone with no ZoneInfo uses the level defaults. |

## Related documents

- [Introduction](../01-Getting-Started/01-Introduction.md)
- [Concepts for Hammer, Radiant and Unreal Engine Users](../01-Getting-Started/05-Concepts-for-Hammer-Radiant-and-UE-Users.md)
- [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md)
- [Scripting Basics](../04-Level-Scripting/01-Scripting-Basics.md)
- [UCC and Script Packages](../06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md)

---

[Previous · Troubleshooting](01-Troubleshooting.md) | [Reference](README.md) | [SDK Guide](../README.md) | [Next · Keyboard and Mouse Reference](03-Keyboard-and-Mouse-Reference.md)
