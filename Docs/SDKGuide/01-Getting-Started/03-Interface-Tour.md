# Interface Tour

[SDK Guide](../README.md) / [Getting Started](README.md)

This document names every part of the BioShock editor's main window and tells you what each part
is for. It is a tour, not a manual. Each section links to the document that gives the
details. The Content Browser is the exception: its section in this document is its manual.
Read the document once, then use it as a map when you look for a control.

## Before you start

- The BioShock editor starts and opens a map. See [Setup](02-Setup.md).

## The main window

The main window has five areas, from top to bottom and left to right:

| Area | Position | Purpose |
|---|---|---|
| Menu bar | Top | All commands. See "The menu bar" below. |
| Toolbar | Under the menu bar | Buttons for the most used commands. |
| Button bar | Left edge | Editing modes, brush builders, CSG operations, visibility. |
| Viewports | Center | The views into the map. Four by default. |
| Bottom bar | Bottom edge | Command line, selection lock, grid controls. |

The browsers and the Properties windows are separate windows. They open on top of the
main window.

## The menu bar

| Menu | Contents |
|---|---|
| File | New, Open (map or `.bsproject`), Open standalone map, Save (Ctrl+L), Save As, Bake, Import and Export of `.t3d` map text, Export of INT localization files. |
| Edit | Undo (Ctrl+Z), Redo (Ctrl+Y), Search for Actors, Cut, Copy, Paste, Duplicate (Ctrl+W), Delete, Select None (Shift+Z), Select All Actors (Shift+A), Select All Surfaces (Shift+S), Select Surfaces submenu. |
| View | Log, the browsers, Actor Properties (F4), Surface Properties (F5), Level Properties (F6), [Audio Manager](../03-Art-and-Audio/06-Sound-and-Music.md), Advanced Options, the Viewports submenu, Background Image. |
| Brush | Brush Clip, Reset, Scale, Add (Ctrl+A), Subtract (Ctrl+S), Intersect (Ctrl+N), Deintersect (Ctrl+D), Add Mover, Add Antiportal, Add Special, Open Brush (Ctrl+B), Save Brush As, Import, Export, Batch Import. |
| Build | Play Level (Ctrl+P), Rebuild Geometry Only, Rebuild Lighting Only, Rebuild Changed Lighting Only, Rebuild AI Paths, Rebuild Changed AI Paths, Build All, Build Options. |
| Tools | 2D Shape Editor, Scale Lights, Check Map for Errors, Scale Map, Remove Existing Particles, Rotate Actors, Review Paths, Array, Particle Editor. |
| Help | What's New (the release notes of the installed version), Tip of the Day. |

**NOTE:** The Save shortcut is Ctrl+L, not Ctrl+S. Ctrl+S subtracts the builder brush from
the world. See [BSP Geometry](../02-Level-Design/02-BSP-Geometry.md).

## The toolbar

The toolbar sits under the menu bar. Hold the mouse over a button to read its tooltip.
From left to right:

| Button | Command |
|---|---|
| New Map, Open Map, Save Map | File > New, File > Open, File > Save. |
| Undo, Redo | Edit > Undo, Edit > Redo. |
| Search for Actors | Opens the search dialog. Type a part of a name and select an actor in the list. |
| Content Browser, Actor Class Browser, Group Browser, Music Browser, Sound Browser, Texture Browser, Mesh Browser, Prefab Browser, Static Mesh Browser, Animation Browser | Open one browser each. See "The browsers" and "The Content Browser" below. |
| 2D Shape Editor | Opens the 2D Shape Editor. See [BSP Geometry](../02-Level-Design/02-BSP-Geometry.md). |
| UnrealScript Editor | Opens the script editor. Not used for level work. |
| Actor Properties, Surface Properties | Open the Properties windows. Same as F4 and F5. |
| Build Geometry, Build Lighting, Build Changed Lighting, Build Paths, Build Changed Paths, Build All, Build Options | The Build menu commands. See [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md). |
| Play Map! | Bakes the map into the game install and starts the game. See [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md). |
| Context Sensitive Help | Opens an old web help page. |

## The button bar

The button bar is the column of buttons on the left edge. It has five groups. Click a
group header to collapse or expand the group.

### Modes

One mode is active at a time. The mode changes what a mouse drag in a viewport does. Space
cycles the three gizmo modes, and Shift + Space switches the gizmo handles between world
space and the selected actor's own space.

| Button | Mode | Use |
|---|---|---|
| Camera Movement | The normal mode. | Move the camera. Select actors, and move them with the gizmo or with Ctrl. See [Viewports and Navigation](04-Viewports-and-Navigation.md). |
| Vertex Editing | Vertex edit. | Move single brush vertices. See [BSP Geometry](../02-Level-Design/02-BSP-Geometry.md). |
| Actor Scaling | Scale. | Resize actors uniformly or reshape selected brushes with the gizmo or Ctrl drags. This button selects `MODE ACTORSNAP`. |
| Actor Rotate | Rotate. | Rotate actors with the rotate gizmo, or with Ctrl and a mouse drag. |
| Texture Pan | Texture pan. | Slide the texture on the selected surfaces. |
| Texture Rotate | Texture rotate. | Rotate the texture on the selected surfaces. |
| Brush Clipping | Brush clip. | Cut brushes with a clip plane. |
| Freehand Polygon Drawing | Polygon. | Draw a brush polygon by placing markers. |
| Face Drag | Face drag. | Drag one face of a brush. |
| Terrain Editing | Terrain. | Not tested with BioShock content. |
| Matinee | Matinee. | Camera path tool inherited from the base engine. Not tested with BioShock content. |

### Clipping

Clip Selected Brushes, Split Selected Brushes, Flip Clipping Normal, Delete Clipping
Markers. These act on the clip markers you place in Brush Clipping mode. See
[BSP Geometry](../02-Level-Design/02-BSP-Geometry.md).

### Builders

Each builder button reshapes the builder brush. Left-click applies the last settings.
Right-click opens the settings dialog.

| Builder | Shape |
|---|---|
| Cube | A box. |
| Cylinder | A cylinder with a chosen number of sides. |
| Cone | A cone. |
| Sheet | A flat plane with no thickness. |
| Linear Staircase | A straight staircase. |
| Curved Staircase | A staircase that turns around a center. |
| Spiral Staircase | A staircase that turns around a column. |
| Tetrahedron (Sphere) | A sphere made from a subdivided tetrahedron. |
| BSP Based Terrain | A subdivided sheet for BSP terrain. |
| Volumetric (Torches, Chains, etc) | Crossed sheets for flames and chains. |

### CSG

Add, Subtract, Intersect, Deintersect, Add Special Brush, Add Static Mesh, Add Mover
Brush, Add Antiportal, Volume. These create world geometry or actors from the builder
brush. Right-click Add Mover Brush and Volume to pick a class. See
[BSP Geometry](../02-Level-Design/02-BSP-Geometry.md) and [Zones and Portals](../02-Level-Design/03-Zones-and-Portals.md).

### Misc

Show Selected Actors Only, Hide Selected Actors, Show All Actors, Invert Selection, and
Change Camera Speed. The camera speed button cycles through 1, 4 and 16.

## The viewports

The center of the window holds the viewports. The default layout has four: three
orthographic views (Top, Front, Side) and one perspective view. Each viewport has a
caption bar with a menu. See [Viewports and Navigation](04-Viewports-and-Navigation.md).

- View > Viewports > Configure opens the "Viewport Config" dialog. Pick one of the layouts.
- View > Viewports > Floating turns each viewport into a free window. View > Viewports >
  Fixed puts them back into the main window.
- View > Viewports > New Viewport opens one more floating viewport.
- The "Maximize Viewport" button in the bottom bar enlarges the active viewport.

## The bottom bar

From left to right:

| Control | Purpose |
|---|---|
| Command : | The console command line. Type a command and press Enter. See [Setup](02-Setup.md). |
| Show Full Log Window | Opens the log window. Same as View > Log. |
| Lock Selections? | When on, clicks in the viewports do not change the selection. |
| Toggle Vertex Snap | When on, dragged vertices snap to other vertices. |
| Toggle Drag Grid | When on, moved actors and brushes snap to the grid. |
| Drag Grid Size | The grid step in units. 1 to 4096. |
| Toggle Rotation Grid | When on, rotations snap to the rotation grid. |
| Maximize Viewport | Enlarges the active viewport to fill the viewport area. |

## The browsers

View > Show Master Browser opens the Master Browser. It holds the browsers as tabs. Each
browser also opens on its own from the View menu or the toolbar. A browser's View >
Docked item moves it into or out of the Master Browser.

| Tab | Purpose | Details |
|---|---|---|
| Content | The Content Browser. Every asset of the content library and of your own packages, in folders, with a search box. You do not open packages first. | "The Content Browser" below |
| Actor Classes | The class tree. Select a class, then add it to the map with a right-click in a viewport. Open a package with File > Open Package. | [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md) |
| Groups | Named groups of actors. Show, hide, select and rename groups. | [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md) |
| Textures | Textures and materials by package and group. Select one to make it the current material. File > Open loads a package. | [Materials and Textures](../03-Art-and-Audio/03-Materials-and-Textures.md) |
| Static Meshes | Static meshes by package and group. Select one, then place it. File > Open loads a package. | [Static Meshes](../03-Art-and-Audio/01-Static-Meshes.md) |
| Meshes | Skeletal meshes of the original Unreal Engine. View only. Use the Animation browser for BioShock meshes. | [Skeletal Meshes and Animation](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md) |
| Animation Browser | Skeletal meshes and their animations. Select a mesh to list its clips; play, loop, scrub and step through them. File > Mesh import brings in a rigged glTF file (`.glb` or `.gltf`) as a BioShock skeletal mesh with its skeleton and clips. File > Animation import replaces the selected mesh's clips from a glTF file. View > Lit or Unlit picks a shaded preview or the plain textures. | [Skeletal Meshes and Animation](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md) |
| Sounds | Sound packages. Play a sound. | |
| Music | Not used by BioShock. | |
| Prefabs | Not supported in the BioShock editor. Do not use. | |

The Content Browser lists [project packages](../07-Mod-Development/02-Mod-Projects.md#share-content-between-maps)
and the SDK library. When both have the same package, the project's
version supplies all its assets. The other browsers show loaded packages.
A map loads the packages it uses. To see a package the map does not use,
choose one of these methods.

- Find an asset of the package in the Content Browser and double-click it. The browser of
  that asset type then shows the package.
- Open the package in the browser of the asset type with File > Open. Select a file from
  your project's `Content\` folder or the SDK library.

**NOTE:** Every content library package is a `.pkg` file, whatever it holds. The Open and
Save dialogs of the Texture, Static Mesh, Sound and Music browsers filter for `*.pkg` and
save with that extension. Save your own packages in the project's `Content`
folder. Any browser can load any `.pkg` package. The Actor Classes browser's
Open Package dialog lists `*.pkg` and `*.u`. Pick "Legacy Packages" or "All Files" in the
file type list to see `.u`, `.utx` or `.usx` files from an older SDK; rename such a
file to `.pkg` to put it on the search path.

## The Content Browser

The Content Browser lists every asset of the content library and of your own packages. It
lists an asset without loading its package, so you do not open packages first. Use it to
find an asset. Then use the asset in the map, or continue in the browser of its type.

Open the Content Browser with View > Show Content Browser, or with the Content Browser
button of the toolbar. It is also the Content tab of the Master Browser.

The Content Browser lists these asset types: materials (textures, shaders and the other
material classes), static meshes, skeletal meshes, sounds, prefabs, emitters and classes.
It lists the assets of content packages only. It does not list what a map holds, for
example the materials in MyLevel or in a retail map. It does not list the classes of the
script packages in `System\`, for example StaticMeshActor or Light.

### The parts of the window

| Part | Position | Purpose |
|---|---|---|
| Toolbar | Top | Toggle Dock Status, Show as Tiles, Show as a List, Refresh, and one filter button for each asset type. |
| Folder tree | Left | The folders. Select a folder to see its assets. |
| Search box, tile size slider | Above the assets | The search box filters the assets by words. The slider sets the size of the tiles. |
| Assets | Right | The assets of the selected folder and of the folders in it, as tiles or as a list. |
| Preview pane | Under the assets | Shows the mesh or the material that you select. |
| Status line | Bottom edge | The selected folder, the number of its assets, the number that the search and the type filter show, and the number of selected assets. For a package, also its file. |

Drag the bar between the folder tree and the assets to change the width of the tree. Drag
the bar above the preview pane to change the height of the pane.

A tile shows a picture of the asset, or an icon of the asset type, and the name. A grey
name shows that the asset is not loaded. Hold the mouse over a tile to read the full path
of the asset, its type and its size.

View > Tiles and View > List change between tiles and a list with the columns Name, Type,
Package and Size. To change the tile size, move the slider, or hold Ctrl and turn the mouse
wheel over the tiles.

### The folders

The folders are not folders on disk. The Content Browser sorts the packages of the content
library into folders by subject. In a folder, each package is a folder. The groups of a
package are folders in the package. A folder shows its own assets and the assets of all
folders in it.

| Folder | Contents |
|---|---|
| All Content | Every asset. Select it to search the whole library. |
| Favourites, Recently Used, Collections | Your own lists. See "Favourites, collections and recently used assets" below. |
| My Packages | The packages that you made. A package that is not saved yet also shows here. |
| Animated Props | Props that are a skeletal mesh with its animations: ice, sea life and plants, plasmid effects, set pieces, machinery. |
| Audio | The sound packages: voice, ambience, scripted events, enemies, and the shared sounds. |
| Characters | Splicers, Little Sisters, Big Daddies and the other characters. |
| Designer Classes | The classes that you place or set up in a map: physics props, AI spawners, containers, audio diaries, attachments. |
| Districts | The art of each level, one folder for each district. |
| Doors | The animated doors, gates and shutters, the static door meshes and the door classes. |
| Editor | Editor icons, brush materials and placeholder shapes. |
| Effects | The particle effect classes and their materials and meshes. |
| Generic | The `Gen_` packages: the art that every level uses. |
| Machines | Vending machines and the other machines. The Security folder holds cameras, turrets and bots. |
| Pickups | The world pickups. |
| Player | The player's hands, camera animations and HUD art. |
| Weapons | The weapons, their upgrades, and the weapons that enemies hold. |
| Other | Library packages that no folder above has. |

**NOTE:** You can put packages in folders of your own. The first lines of
`System\ContentFolders.ini` tell you how to write the rules in a file
`System\ContentFoldersUser.ini`. Click the Refresh button after you change the file.

### Find an asset

1. Select a folder in the folder tree. Select All Content to search every package.
2. Type one or more words in the Search box. The Content Browser shows the assets that have
   every word in the name, the package, the group or the type. Upper and lower case are the
   same.
3. Click the filter button of an asset type in the toolbar to show only that type. You can
   set more than one button. With no button set, all types show. The Filter menu has the
   same items.

More search rules:

- A word that starts with `-` hides the assets that have the word. Example: `bench -broken`
  shows the benches that are not broken.
- A word with a period is compared with the full path. Example: `Gen_Decor.Bench`.
- Filter > Clear Search empties the search box. Filter > Show All Types releases all filter
  buttons.
- Click in the assets and type the first letters of a name. The Content Browser selects the
  next asset whose name starts with these letters.
- A search in All Content, or in a folder with many packages, shows assets from many
  packages. Right-click a tile and click Show in Folder to go to the package of the asset.

View > Refresh, or the Refresh button, reads the content packages again. Use it after you
copy a package into `Content\` while the BioShock editor runs.

### Use an asset

To use an asset, double-click its tile. As an alternative, select the tile and press Enter,
or right-click the tile and click Use. The BioShock editor loads the asset and makes it the
current asset of its type, as if you selected it in the browser of its type.

| Asset type | What you can do after you use the asset |
|---|---|
| Material | It is the current material. Apply it as [Materials and Textures](../03-Art-and-Audio/03-Materials-and-Textures.md) describes. |
| Static mesh | It is the current static mesh. Right-click in a viewport and click Add Static Mesh. See [Static Meshes](../03-Art-and-Audio/01-Static-Meshes.md). |
| Class, emitter | It is the current class. Right-click in a viewport and click Add (class) Here, where (class) is the name of the class. See [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md). |
| Skeletal mesh | It is the current mesh. The Animation browser shows it. See [Skeletal Meshes and Animation](../03-Art-and-Audio/02-Skeletal-Meshes-and-Animation.md). |
| Sound | The Sound browser selects it. |

In a Properties window, the Use button of a value takes the asset that you used, if the
asset has the type of the value.

### Drag an asset into a viewport

Drag a tile from the Content Browser and drop it in a level viewport. The cursor is a cross
where you can drop the asset. Edit > Undo takes a drop back.

| Asset type | Result of the drop |
|---|---|
| Static mesh | A StaticMeshActor with this mesh, at the point where you drop it, on the surface or the mesh under the cursor. |
| Class, emitter | An actor of this class at the point where you drop it. |
| Material, on a BSP surface | The surface gets the material. If the surface is selected, all selected surfaces get it. |
| Material, on a static mesh actor | The part of the mesh under the cursor gets the material, as an entry in the `Skins` of the actor. If the actor is selected, all selected actors with the same mesh get it. |

- To stop a drag, press Escape or click the right mouse button.
- In a 2D viewport, the new actor is at 0 on the axis that the viewport does not show. Set
  that coordinate after the drop. Drop materials in the 3D viewport.
- A drop uses only the tile that you drag, not the other selected tiles.
- You cannot drop skeletal meshes, sounds or prefabs. You cannot drop a material on a
  skeletal mesh.

### The commands of a tile

Right-click a tile to open its menu. The first group of commands depends on the asset type.

| Command | Asset types | Function |
|---|---|---|
| Use | All | See "Use an asset" above. |
| Apply to Selected Surfaces | Materials | Applies the material to the selected BSP surfaces. |
| Properties | All | Opens the properties of the asset. For a class or an emitter, the command is Default Properties. |
| Duplicate, Rename, Delete | Materials | The commands of the Texture browser. See [Materials and Textures](../03-Art-and-Audio/03-Materials-and-Textures.md). |
| Export to File | Textures | Writes the texture to an image file. |
| Rename, Delete | Static meshes | The commands of the Static Mesh browser. See [Static Meshes](../03-Art-and-Audio/01-Static-Meshes.md). |
| Play, Stop | Sounds | Plays the sound and stops it. |
| Show in (type) Browser | All | Uses the asset and opens the browser of its type with the asset selected. |
| Show in Folder | All | Selects the package of the asset in the folder tree. |
| Copy Path | All | Copies the full path of the asset to the clipboard. |
| Add to Favourites, Add to Collection, Remove from This Collection | All | See "Favourites, collections and recently used assets" below. |

The menu shows the name of the browser in place of (type): Texture, Static Mesh, Animation,
Sound, Prefab or Actor.

**CAUTION:** Rename, Duplicate and Delete change the loaded package only. The change
reaches disk when you save the package in the browser of the asset type. You cannot undo
Delete. Do not save over a content library package.

### The preview pane

The preview pane shows the static mesh, the skeletal mesh or the material that you click.
It shows a skeletal mesh in its reference pose. It does not show the other asset types.

| Action in the pane | Result |
|---|---|
| Left drag | Turn the mesh. |
| Right drag, or the mouse wheel | Go nearer or farther. |
| Drag with both buttons, or middle drag | Move the mesh. |
| Double-click | Go back to the first view. View > Reset the Preview View does the same. |

View > Preview Pane closes and opens the pane. View > Animate the Preview stops and starts
the motion of animated materials.

**NOTE:** While the pane is open, a click on a tile loads the asset. From time to time the
BioShock editor removes from memory the assets that you only looked at. This causes a short
pause. Assets that you used and assets that the map uses stay loaded. While the pane is
closed, a click loads nothing.

### Thumbnails

The tiles of textures, materials, static meshes and skeletal meshes can show a picture of
the asset, the thumbnail. The other asset types show an icon of their type. The BioShock
editor stores standalone thumbnails in `Content\Thumbnails`. A project
uses a separate temporary cache because the same mesh can look different
when a project supplies its material. Closing UnrealEd clears that cache.

- Thumbnails > Build for All Content makes the thumbnails that are missing or out of date,
  for every package.
- Thumbnails > Build for the Assets Shown does the same for the assets that the selected
  folder, the search and the type filter show.
- You can cancel a build. The BioShock editor keeps the thumbnails that it made, and the
  next build continues from there.
- An asset that is loaded gets its thumbnail without a build. A package that you save gets
  new thumbnails.

A tile whose thumbnail is not made shows the type icon. A mesh with nothing to show also
keeps the type icon: for example a mesh with an invisible material, a faint water or
effect mesh, or a helper mesh that only carries an animation.

### Favourites, collections and recently used assets

Three items of the folder tree, under All Content, hold your own lists of assets.

| Item | Contents |
|---|---|
| Favourites | The assets and the folders that you mark as favourites. A favourite asset has a star on its tile in every folder. |
| Recently Used | The last 50 assets that you used or dropped from the Content Browser. The last one is first. |
| Collections | Your named lists of assets. Each collection is an item under Collections. Select Collections to see the assets of all collections. |

To fill and change the lists:

- Right-click a tile and click Add to Favourites. Remove from Favourites takes it out.
- Right-click a folder, a package or a group in the folder tree and click Add to
  Favourites. The folder shows under Favourites and opens the same assets there. Right-click
  the folder under Favourites and click Go to This Folder to select the folder itself.
- Right-click a tile, click Add to Collection, then click a collection. New Collection asks
  for a name, makes the collection and adds the asset.
- Drag tiles from the assets to Favourites or to a collection in the folder tree.
- In a collection, right-click a tile and click Remove from This Collection.
- Right-click a collection in the folder tree and click Rename or Delete. The Collections
  menu has the same commands and New Collection.
- Right-click Recently Used and click Clear Recently Used to empty that list.

The list commands of a tile apply to all selected tiles. Ctrl + click and Shift + click
select more than one tile. The search box and the type filter apply to the lists too.

When you delete a collection or remove an asset from a list, the asset does not change.

The lists are your own. The BioShock editor keeps them in `System\ContentBrowserUser.ini`
and does not put them in a map or a package. A list keeps an asset whose package is not in
`Content\` at the moment, and shows the asset again when the package is back. An asset that
you rename with Rename in the Content Browser keeps its place in the lists. An asset that
you rename in a different browser does not.

### Find the asset of an actor or a surface

Find in Content Browser goes from an asset in the map to its tile. The Content Browser
selects the package of the asset in the folder tree, selects the tile and scrolls to it.
If the search or the type filter hides the tile, the Content Browser clears that filter.

| Where | Command | Shows |
|---|---|---|
| Right-click an actor | Find (mesh) in Content Browser | The static mesh or the skeletal mesh of the selected actors. |
| Right-click an actor | Find Class (class) in Content Browser | The class of the selected actors. |
| Right-click a BSP surface | Find (texture) in Content Browser | The material of the selected surfaces. |
| Properties window | The Find button of a value | The material, static mesh, mesh, sound or prefab of the value. |

The menu shows the name of the asset in place of (mesh), (class) and (texture). A command
is absent when the selected actors or surfaces do not all have the same asset.
It is also absent when the Content Browser does not list the asset. For example, the class
of a StaticMeshActor or a Light is in a script package, so it has no tile.

## The Properties windows

There are three Properties windows. All three use the same property grid.

| Window | Shortcut | Shows |
|---|---|---|
| Actor Properties | F4, or double-click an actor | The properties of the selected actors. With more than one actor selected, the grid shows the shared properties. |
| Surface Properties | F5, or right-click a surface | The properties of the selected BSP surfaces: material alignment, pan, rotate, scale, flags, lightmap scale. |
| Level Properties | F6 | The LevelInfo actor of the map. |

### The property grid

- The grid lists categories. Click a category name to expand or collapse it. The
  categories are named after the property groups in the class, for example Lighting,
  Display, Collision.
- Click a value to edit it. Type a number and press Enter. Pick an enum value from the
  list. Check boxes are True or False.
- A color value opens with the "Color" button. The "Pick" button takes a color from the
  screen.
- An object reference value (a texture, a static mesh, a class) has three buttons:
  "..." opens the value, "Use" takes the object that is selected in the matching browser,
  and "Clear" empties the value. A value that holds a material, a static mesh, a mesh, a
  sound or a prefab also has "Find": it shows the object in the Content Browser
  (View > Show Content Browser).
- An array value has "Add" and "Empty" on the array row, and "Insert" and "Delete" on
  each element row.
- Some values are objects that live inside the actor. They show a "New" button that
  creates the inner object. Expand the row to edit the inner object's own properties.
  An entry of a Script's `Actions` list shows a drop-down of actions instead. See
  [Scripting Basics](../04-Level-Scripting/01-Scripting-Basics.md).
- "Reset To Defaults" at the bottom sets every property back to the class default.

Ranged properties show their limits as part of the value. The grid clamps a typed value
to the range. Example: `LightBrightness` accepts 0 to 5.

Level scripting actors (Script, Trigger) show each entry of their Actions list as a one-line
sentence, such as "Trigger effect event X with tag Y", the way the original tools did. Expand
a row to edit that action's fields directly. Some name properties, such as a corpse's PoseName,
show a drop-down list of the valid names. See [Scripting Basics](../04-Level-Scripting/01-Scripting-Basics.md) to write a level script.

## The Log window

View > Log opens the log window. It shows the same text that the BioShock editor writes to
`System\Editor.log`. Keep it open while you build. Every warning from the geometry build,
the lighting build, the path build and the bake goes here.

## Related documents

- [Setup](02-Setup.md)
- [Viewports and Navigation](04-Viewports-and-Navigation.md)
- [BSP Geometry](../02-Level-Design/02-BSP-Geometry.md)
- [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md)
- [Static Meshes](../03-Art-and-Audio/01-Static-Meshes.md)
- [Materials and Textures](../03-Art-and-Audio/03-Materials-and-Textures.md)
- [Keyboard and Mouse Reference](../10-Reference/03-Keyboard-and-Mouse-Reference.md)

---

[Previous · Setup](02-Setup.md) | [Getting Started](README.md) | [SDK Guide](../README.md) | [Next · Viewports and Navigation](04-Viewports-and-Navigation.md)
