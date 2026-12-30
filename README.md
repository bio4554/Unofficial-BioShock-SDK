# Unofficial BioShock SDK

Build a new corner of Rapture, rework a familiar encounter, or launch your
own campaign from **New Game**. The Unofficial BioShock SDK brings level
editing, scripting and mod packaging to **BioShock (2007)** and
**BioShock Legacy Edition** on Windows.

**[Download the SDK](https://github.com/bio4554/Unofficial-BioShock-SDK/releases)**
· [Read the SDK Guide](Docs/SDKGuide/README.md)
· [Make your first mod](Docs/SDKGuide/07-Mod-Development/01-Your-First-Mod.md)

![The entrance to Fort Frolic in UnrealEd fades from a fully lit scene on the left to wireframe geometry on the right.](Screenshots/fort-frolic.png)

## Start with the game you know

Ever wondered how Sander Cohen makes his entrance? Open a
[working copy of Fort Frolic](Docs/SDKGuide/02-Level-Design/07-Working-with-Retail-Maps.md)
in **UnrealEd** and [follow the script](Docs/SDKGuide/04-Level-Scripting/04-Scripting-Examples.md#example-13-cohens-masterpiece)
that cues the smoke, spotlight and applause. You can build a sequence of
your own by choosing triggers and actions in the editor, without writing code.

**SDK Manager** builds a searchable library of models, materials and sounds
from your copy of BioShock. Drag props into a room, try a different finish
on the walls, or import your own models and animations.

| [Content Browser](Docs/SDKGuide/01-Getting-Started/03-Interface-Tour.md#the-content-browser) | [Animation Browser](Docs/SDKGuide/03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md) |
| --- | --- |
| ![A custom collection of Fort Frolic posters with the Song Bird artwork selected.](Screenshots/content-browser.jpg) | ![A Bouncer paused mid-stride with its run sequence selected and the timeline visible.](Screenshots/animation-browser.jpg) |
| Collect posters and signs for your new district. | Scrub through a Bouncer's run frame by frame. |

## What will you make?

- **A new level.** [Build your first room](Docs/SDKGuide/02-Level-Design/02-BSP-Geometry.md),
  light it, add a security camera and give a Splicer a patrol route.
  [Bake the map](Docs/SDKGuide/02-Level-Design/06-Build-Save-Bake-and-Play.md) to play it in BioShock.
- **A gameplay mod.** Change the loot in a container or
  [write a reusable actor in UnrealScript](Docs/SDKGuide/07-Mod-Development/04-Script-Packages.md).
  With the [BioShock Script Extender](Docs/SDKGuide/08-BSSE/README.md),
  a C or C++ plugin can change how the game calculates maximum health.
- **A campaign.** [Connect your maps](Docs/SDKGuide/07-Mod-Development/03-Maps-and-Campaigns.md#connect-a-campaign)
  and use the [included BioFlash example](Docs/SDKGuide/07-Mod-Development/07-Flash-Patches.md#try-the-included-menu-project)
  to make **New Game** start in your opening scene.

Package your work as a single `.bsmod` file in SDK Manager. Use the included
**BioShock Mod Manager** to [test the same download your players will get](Docs/SDKGuide/07-Mod-Development/09-Testing-with-Mod-Manager.md#test-the-archive).

> **Just here to play a mod?** Get [BioShock Mod Manager](https://github.com/bio4554/BioShock-Mod-Manager)
> and follow the [player guide](Docs/SDKGuide/Mod-Manager.md). You can skip the SDK.

## Get started

You'll need Windows 10 or 11 and an unmodified copy of a supported game.
The SDK includes no game files.

| Edition | Supported release | Space for setup |
| --- | --- | --- |
| BioShock (2007) | GOG or Steam | About 2 GB |
| BioShock Legacy Edition | Steam build 29852 with English content | About 9 GB for the library, plus sources and working maps |

1. [Download and run the installer](https://github.com/bio4554/Unofficial-BioShock-SDK/releases).
   Choose either edition or both. When upgrading, keep your SDK folder and leave installed editions selected.
2. In **SDK Manager**, choose your game and click **Set up** to build its library.
   Each edition has its own workspace. Keep your projects separate.
3. Click **Launch UnrealEd** and take the [interface tour](Docs/SDKGuide/01-Getting-Started/03-Interface-Tour.md).
   Use **Open guide** in SDK Manager for the full offline guide.

Legacy works on its own. A verified 2007 shader pack enables the full editor
preview. Use a disposable game copy for **Play Map** on Legacy. Older
Remastered builds are unsupported. See [Setup](Docs/SDKGuide/01-Getting-Started/02-Setup.md)
for upgrade notes, preview options and requirements for individual tools.
