# Unofficial BioShock SDK Guide

**Installing a mod?** Follow the [BioShock Mod Manager player guide](Mod-Manager.md)
to play a `.bsmod`, combine mods or restore the original game. The SDK
includes Mod Manager. You can also get the [standalone installer on GitHub](https://github.com/bio4554/BioShock-Mod-Manager).

**Making a mod?** [See what the tools do](01-Getting-Started/01-Introduction.md#what-the-sdk-is),
then [choose your game](01-Getting-Started/02-Setup.md#choose-the-game) and
run **Set up** in SDK Manager for that edition.

If you have an idea for a mod, [choose how to make the change](01-Getting-Started/01-Introduction.md#choose-how-to-make-a-change).
To see how your files reach the player, follow [From project to play](07-Mod-Development/README.md#from-project-to-play).

## What do you want to do?

| Task | Where to start |
| --- | --- |
| Build a first level | Follow [the level workflow](01-Getting-Started/01-Introduction.md#the-level-workflow), [shape a room](02-Level-Design/02-BSP-Geometry.md) and [bake and play it](02-Level-Design/06-Build-Save-Bake-and-Play.md). |
| Edit a retail map | Read [Working with Retail Maps](02-Level-Design/07-Working-with-Retail-Maps.md) before opening a copy. Keep the editable `.unr` separate from the baked `.bsm`. |
| Make something happen in a level | [Connect a trigger to a Script actor](04-Level-Scripting/01-Scripting-Basics.md) or [study a sequence from a retail map](04-Level-Scripting/04-Scripting-Examples.md). |
| Add or change a script class | [Choose a package](07-Mod-Development/04-Script-Packages.md#choose-a-package), [compile it](06-UnrealScript-and-UCC/01-UCC-and-Script-Packages.md) and [check what runs your code](07-Mod-Development/04-Script-Packages.md#how-your-code-starts). |
| Package and share a mod | [Pack a map](07-Mod-Development/01-Your-First-Mod.md), [test the archive](07-Mod-Development/09-Testing-with-Mod-Manager.md) and [share it with players](07-Mod-Development/10-Publishing-Updates.md#where-to-send-players). |
| Change a setting or add a key binding | [Choose a settings file](07-Mod-Development/06-Settings-and-Assets.md#choose-a-settings-file) or [try a player preference](07-Mod-Development/06-Settings-and-Assets.md#try-the-harbor-bell). |
| Create a new interactive screen | [Connect a Flash panel to UnrealScript](07-Mod-Development/07-Flash-Patches.md#add-a-standalone-flash-panel). [Build Relay](07-Mod-Development/07-Flash-Patches.md#build-relay) with your own artwork or [use stock symbols](07-Mod-Development/07-Flash-Patches.md#use-symbols-from-the-stock-library). |
| Change a menu | [Choose a patch or a replacement](07-Mod-Development/07-Flash-Patches.md#choose-a-flash-component), then [try a New Game patch](07-Mod-Development/07-Flash-Patches.md#try-the-included-menu-project) for both input modes. |
| Start a custom campaign | [Add your baked map](07-Mod-Development/03-Maps-and-Campaigns.md#add-a-baked-map) and [connect it to New Game](07-Mod-Development/07-Flash-Patches.md#try-the-included-menu-project). For a plugin, follow [Start a campaign from New Game](08-BSSE/07-Packaging-and-Launching.md#start-a-campaign-from-new-game). |
| Test a download or mod set | [Choose a start](07-Mod-Development/03-Maps-and-Campaigns.md#choose-how-to-start), [play it in Library](07-Mod-Development/09-Testing-with-Mod-Manager.md#test-the-archive) and [restore the game](07-Mod-Development/09-Testing-with-Mod-Manager.md#restore-the-game). |
| Extend gameplay at runtime | [Decide when to use the BioShock Script Extender (BSSE)](08-BSSE/README.md#when-to-use-bsse). To change how a function behaves, [check which hooks are available](08-BSSE/10-Gameplay-Hooks.md#find-another-function). |
| Build a native plugin | [Build Logger](08-BSSE/01-Your-First-BSSE-Plugin.md), [call UnrealScript from a plugin](08-BSSE/05-Calling-UnrealScript-from-a-Plugin.md#start-script-from-a-plugin) or look up a service in the [Native API Reference](08-BSSE/09-Native-API-Reference.md). |
| Automate UnrealEd | [Start an editor session for an agent](09-Automation/01-Automation-with-edctl.md#for-the-person-who-starts-the-agent) and look up [edctl commands](09-Automation/02-Automation-Verb-Reference.md). |
| Fix a problem | [Check symptoms and logs](10-Reference/01-Troubleshooting.md) or [recover after an upgrade](01-Getting-Started/02-Setup.md#after-an-update). |

Looking for a chapter number from an older guide? [Find its new location](Chapter-Index.md).

## Choose the right workspace

Run `System\SDKManager.exe` in the main SDK folder (default `C:\BioShockSDK`).
Select the game you plan to use. **Open guide** opens this guide in that workspace.

| Game | Workspace | Mod target |
| --- | --- | --- |
| BioShock (2007) from GOG or Steam | Main SDK folder | `bioshock-2007` |
| BioShock Legacy Edition from Steam (build 29852 with English content) | `Legacy\` under the main SDK folder | `bioshock-legacy` |

Examples use the 2007 layout unless stated otherwise. Each workspace has its own
editor, UCC and content library built from your game. Keep sources, builds and
baked maps separate by edition. Older GOG Remastered builds are unsupported.

## Browse by subject

- [01 Getting Started](01-Getting-Started/README.md) — Setup, editor controls and concepts for users of other editors.
- [02 Level Design](02-Level-Design/README.md) — Layout, geometry, doors, baking and retail map edits.
- [03 Art and Audio](03-Art-and-Audio/README.md) — Meshes, animation, materials, lighting, water, effects and sound notes.
- [04 Level Scripting](04-Level-Scripting/README.md) — Triggers, messages and actions in the Properties window.
- [05 Gameplay Systems](05-Gameplay-Systems/README.md) — Loot, machines, AI, security and hacking.
- [06 UnrealScript and UCC](06-UnrealScript-and-UCC/README.md) — Class sources, script packages, asset imports and commandlets.
- [07 Mod Development](07-Mod-Development/README.md) — Projects, Flash patches, Mod Manager and distribution.
- [08 BSSE](08-BSSE/README.md) — Runtime features, native plugins, script calls, gameplay hooks and the draft API.
- [09 Automation](09-Automation/README.md) — The edctl playbook and editor command reference.
- [10 Reference](10-Reference/README.md) — Troubleshooting, glossary and shortcuts.

## Reading the guide

If you are new to level editors, start with the [Interface Tour](01-Getting-Started/03-Interface-Tour.md).
Look up unfamiliar terms in the [Glossary](10-Reference/02-Glossary.md). Menu paths look
like `File > Bake`. **CAUTION** marks a risk of lost work or a crash.
For scale, the player's collision cylinder is 136 units tall and 68 units wide.

Gameplay systems have had limited testing on custom maps. Test each setup
in game. [Sound and Music](03-Art-and-Audio/06-Sound-and-Music.md) covers Audio Manager, ambience, music and dialogue.
For timed animation events, see [Add timed notifies](03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md#add-timed-notifies).
For physical movement, see [Extract movement from a root joint](03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md#extract-movement-from-a-root-joint)
and [Build an articulated ragdoll](03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md#build-an-articulated-ragdoll).
