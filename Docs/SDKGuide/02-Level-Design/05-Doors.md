# Doors

[SDK Guide](../README.md) / [Level Design](README.md)

This document tells you how to put the game's doors in a map. It covers the door classes, how
to fit a door in an opening, how a door starts locked or open, how a keypad or a switch
controls a door, and how the AI goes through a door.

**CAUTION:** None of the game's gameplay systems has been extensively tested on custom maps.
That includes the systems that the SDK's authors have run on maps of their own. Expect
behaviour that differs from the game's own maps, and test every setup in the game.

## Before you start

- You can place actors and edit their properties in the Properties window. See
  [Actors and Properties](04-Actors-and-Properties.md).
- The map has built BSP geometry with an opening for the door. The game's openings are 192
  units wide and 256 units tall. See
  [BioShock Mapping Guidelines](01-BioShock-Mapping-Guidelines.md).
- You can bake the map and start it in the game with Play Map. See
  [Build, Save, Bake and Play](06-Build-Save-Bake-and-Play.md).

## How a door works

A door opens by itself when the player or an AI comes near it. It stays open while someone
is in the doorway. Then it closes. You do not need a trigger or a script for this.

A door can start locked. A locked door stays shut. A script, a keypad or a hack unlocks it.
After it is unlocked, it opens when someone comes near.

A door is also a navigation point. The path build links it to the path nodes on both sides,
so the AI can plan a route through it.

## The door classes

The door classes are in `Content\Doors.pkg`. Each class sets the door's model, its panels
and its animations. In the Actor Class browser they sit at this path:

```
Actor
  NavigationPoint
    Door
      ShockDoor
        AccordianGateDoor
        BulkheadDoors
        ...
        ThreeStateDoor
          GathererDoorDouble
          GathererDoorSingle
```

| Class | Where the game uses it |
| --- | --- |
| `AccordianGateDoor` | Welcome to Rapture, Medical Pavilion, Farmer's Market |
| `ArcadiaGateDoor` | Arcadia |
| `BlastdoorDoor` | Smuggler's Hideout, Arcadia, Fort Frolic |
| `BulkheadDoors` | Most levels |
| `ElevatorDoor` | The lift landings of Fort Frolic, Hephaestus, Olympus Heights, Apollo Square and the Proving Grounds |
| `EngineeringDoors` | Hephaestus, Rapture Central Control |
| `FishFreezerDoorDown`, `FishFreezerDoorUP` | Neptune's Bounty |
| `FishGrateDoorSIDE` | Neptune's Bounty |
| `FishGrateDoorUP` | Neptune's Bounty, Smuggler's Hideout |
| `Gate01Door` | Rapture Central Control, Apollo Square, Proving Grounds |
| `GathererDoorDouble` | Olympus Heights, Proving Grounds, Point Prometheus |
| `GathererDoorSingle` | Point Prometheus |
| `HighRentDoor` | Fort Frolic |
| `HighRentDoorWide` | Medical Pavilion, Olympus Heights |
| `LowRentDoorsWide` | Medical Pavilion, Neptune's Bounty, Apollo Square, Point Prometheus |
| `MedicalDoor` | Medical Pavilion, Neptune's Bounty, Fort Frolic, Point Prometheus |
| `MedicalDoors`, `MedicalDoors_Solid` | Medical Pavilion |
| `PeepHoleDoor` | Neptune's Bounty |
| `ScienceDoors` | Arcadia, Farmer's Market, Point Prometheus |
| `ShojiDoors` | Arcadia, Farmer's Market |
| `SlidingStoreDoors` | Welcome to Rapture, Fort Frolic |
| `WelcomeDoors` | Welcome to Rapture, Fort Frolic, Olympus Heights, Fontaine |

`GathererDoorDouble` and `GathererDoorSingle` have a small second door that a Little Sister
crawls through. See `ActionGathererCrawlThroughDoor` in
[Scripting Action Reference](../04-Level-Scripting/03-Scripting-Action-Reference.md).

To see what a class looks like, place it in a test map. The viewport draws the door's model.
The door frames are static meshes in the `Gen_Doors` package. See
[Static Meshes](../03-Art-and-Audio/01-Static-Meshes.md).

## Place a door

1. In the Actor Class browser, expand `Actor` > `NavigationPoint` > `Door` > `ShockDoor` and
   select a door class, for example `BulkheadDoors`.
2. Right-click the floor in the opening and click **Add BulkheadDoors here**.
3. Rotate the door around its vertical axis until it lines up with the opening.
4. Move the door sideways to the centre of the opening.
5. Press F4 and set `Label` to a name that no other actor uses, for example `LabDoor`.
   Scripts, keypads and switches find the door by this Label.
6. Run Build > Rebuild AI Paths. The path build puts the door on the floor below it. The
   door's location is then its `CollisionHeight` minus 1 above the floor: 129 units for a
   `MedicalDoor`, 121 units for `BulkheadDoors`. A door inside a frame mesh stands on the
   threshold of the frame, which is a little higher than the floor.
7. Check the door against its opening and its frame in the viewports. If the height does not
   fit, move the frame or change the opening. Do not move the door up or down.

**NOTE:** Every Build > Rebuild AI Paths puts each door on the floor below it again. A height
that you give a door by hand does not stay.

## Door properties

The properties are in the Door category of the Properties window.

| Property | Meaning |
| --- | --- |
| `bLocked` | True: the door starts locked. It does not open when someone comes near. |
| `bInitiallyOpen` | True: the door starts open and stays open. It closes when a script closes it with `ActionCloseDoor`. After that it works as a normal door. |
| `bBroken` | True: the door does not open. When someone comes near, it plays its broken animation. `ActionSetDoorBrokenState` changes this in the game. |
| `DoorPortal` | The zone portal in the doorway. While the door is shut, the game does not draw what is behind the portal. See the next section. |
| `OpenAnimationRate`, `CloseAnimationRate` | The speed of the open and close animations. 1 is the normal speed. 2 is twice as fast. |
| `StayOpenDuration` | Seconds between the door's checks for someone in the doorway. The door closes at the first check that finds nobody. |
| `DelayBeforeOpening` | Seconds that a door with a `DoorPortal` waits before it opens. 0 opens it at once. |

Leave the other Door properties at their class values. The class sets the model, the panels
and the animations of the door.

## Connect the door to a zone portal

Most doors in the game's own maps have a zone portal in the doorway and name it in
`DoorPortal`. While the door is shut, the game does not draw the room behind it.

1. Make a zone portal that closes the opening. See "Make a zone portal" in
   [Zones and Portals](03-Zones-and-Portals.md).
2. Run Build > Rebuild Geometry Only.
3. Select the door and press F4. Expand the Door category.
4. Click **Find** next to `DoorPortal`.
5. In a top or side viewport, click the wireframe of the zone portal sheet. The field shows the
   name of the portal brush.

To remove the link, click **Clear** next to `DoorPortal`.

## Locked doors

Set `bLocked` to True on the door. Then give the player a way to unlock it:

- A script with `ActionUnlockDoor`. Add `ActionOpenDoor` after it to open the door at once.
  See "Doors and keypads" in [Scripting Action Reference](../04-Level-Scripting/03-Scripting-Action-Reference.md).
- A keypad. See the next section.
- A switch and a script. See "Switches" below.

`ActionOpenDoor` does not open a locked door. Unlock the door first.

## Keypads

A keypad is a `DoorKeypadControl` actor on the wall next to a locked door. The player types a
code into it or hacks it. It is in the `ShockGame` package, which is always loaded, at this
path in the Actor Class browser: `Actor` > `StaticMeshActor` > `DoorAttachment` >
`DoorAccessControl` > `DoorKeypadControl`.

1. Set `bLocked` to True on the door. Give the door a Label.
2. Select `DoorKeypadControl` in the Actor Class browser.
3. Right-click the wall next to the door and click **Add DoorKeypadControl here**. Move and
   rotate it so that it sits flat on the wall.
4. Press F4. Set `DoorLabel` in the Door category to the Label of the door.
5. Set `Label` on the keypad, for example `LabKeypad`.
6. Make a Script with `scriptMessageClass` set to `MessageDoorKeypadUsed` and `TriggeredBy`
   set to the keypad's Label. Example 11 in [Scripting Examples](../04-Level-Scripting/04-Scripting-Examples.md)
   shows the script that checks the code and unlocks the door.
7. Type the code into `rhs` of each `Boolean Statement` of that script. The keypad itself has
   no code field. The script compares the typed code with this value.
8. Set `HackInfoName` in the Hacking category to choose the hack puzzle. See
   [Hacking](../05-Gameplay-Systems/09-Hacking.md).

The player can use a keypad only while its door is locked. A successful hack unlocks the door.
With the script of example 11, the correct code unlocks it too. For a door that opens only with the code, set `bHackable` to False on the
keypad.

## Switches

The game's own maps open many locked doors with a switch on the wall and a short script. The
switch classes are in `Content\ShockDesignerClasses.pkg`, at this path in the Actor Class
browser: `Actor` > `ReactiveActor` > `NonPhysicalReactiveActor` > `Switch` > `DoorSwitch`.
`DoorSwitch_Button` is a variant with the model of a light switch.

1. Set `bLocked` to True on the door. Give the door a Label, for example `ClosetDoor`.
2. In the Actor Class browser, expand `Actor` > `ReactiveActor` > `NonPhysicalReactiveActor` >
   `Switch` and select `DoorSwitch`. Add it to the wall next to the door.
3. Press F4 and set `Label` on the switch, for example `ClosetSwitch`.
4. Make a Script with `scriptMessageClass` set to `MessageRAReacted` and `TriggeredBy` set to
   `ClosetSwitch`.
5. Add `ActionUnlockDoor` with `DoorLabel` set to `ClosetDoor`.
6. To open the door at once, add `ActionOpenDoor` with the same `DoorLabel`.

The switch sends `MessageRAReacted` when the player uses it. See the message table in
[Scripting Basics](../04-Level-Scripting/01-Scripting-Basics.md).

**NOTE:** The `ShockGame` package also has `DoorButtonControl`, a button that opens its door
without a script. A door with such a button does not open when a pawn comes near. The game's
own maps do not use it. Its model is a placeholder cube.

## The AI and doors

A door is part of the path network. Build > Rebuild AI Paths links it to the path nodes near
it.

1. Place a path node on each side of the door. See [AI Paths](../05-Gameplay-Systems/03-AI-Paths.md).
2. Run Build > Rebuild AI Paths.
3. Right-click the caption bar of a viewport and click **View** > **Show Paths**. Lines run
   from the path nodes to the door and through it.

AI open a door the same way as the player: the door opens when they come near.

## Lifts are not doors

A lift is a `ScriptableMover`, not a door. The game's lifts have an `ElevatorDoor` at each
landing. The lift's script closes and locks the door that the car leaves, moves the car, then
unlocks and opens the door where it stops. The buttons of a lift are the classes
`ElevatorButton` and `ElevatorCallButton`. A script that `MessageRAReacted` starts, with the
button's Label in `TriggeredBy`, runs the lift. Example 12 in
[Scripting Examples](../04-Level-Scripting/04-Scripting-Examples.md) shows that script. For movers, see
"Movers" in [Actors and Properties](04-Actors-and-Properties.md).

Do not use the door actions on a mover. Use `ActionSendTriggerMessage`.

## Troubleshooting

| Symptom | Cause | Correction |
| --- | --- | --- |
| The door classes are not in the Actor Class browser. | `Content\Doors.pkg` is missing. | Press Repair library in the SDK Manager. Then start the BioShock editor again. |
| After Build > Rebuild AI Paths the door no longer fits its frame. | The path build puts every door on the floor below it. | Move the frame or change the opening. Do not move the door up or down. |
| The door does not open in the game. | `bLocked` or `bBroken` is True. | Unlock the door with a script, a keypad or a switch, or set the property to False. |
| `ActionOpenDoor` does nothing. | The door is locked, or `DoorLabel` does not match the door's Label. | Add `ActionUnlockDoor` before it. Check the Label. |
| The keypad shows no prompt. | The door is not locked, or `DoorLabel` on the keypad does not match the door's Label. | Set `bLocked` to True on the door. Check the Label. |
| Nothing happens when the player uses the switch. | The script's `TriggeredBy` does not match the switch's Label, or its `scriptMessageClass` is not `MessageRAReacted`. | Correct the script. |
| The AI does not go through the door. | No path node on one side, or the paths were not built after the door was placed. | Add the path nodes and run Build > Rebuild AI Paths. |

## Related documents

- [Zones and Portals](03-Zones-and-Portals.md)
- [Actors and Properties](04-Actors-and-Properties.md)
- [Scripting Basics](../04-Level-Scripting/01-Scripting-Basics.md)
- [Scripting Action Reference](../04-Level-Scripting/03-Scripting-Action-Reference.md)
- [Scripting Examples](../04-Level-Scripting/04-Scripting-Examples.md)
- [AI Paths](../05-Gameplay-Systems/03-AI-Paths.md)
- [Hacking](../05-Gameplay-Systems/09-Hacking.md)

---

[Previous · Actors and Properties](04-Actors-and-Properties.md) | [Level Design](README.md) | [SDK Guide](../README.md) | [Next · Build, Save, Bake and Play](06-Build-Save-Bake-and-Play.md)
