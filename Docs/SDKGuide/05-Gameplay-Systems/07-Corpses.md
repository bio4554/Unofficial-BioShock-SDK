# Corpses

[SDK Guide](../README.md) / [Gameplay Systems](README.md)

This document tells you how to place a corpse that a Little Sister can gather ADAM from: the
corpse classes, the placement height, the pose, the spawn zone registration through the
ZoneInfo, what the bake writes to the log, and the optional loot for the player. Read it
after [Little Sisters and Gatherer Vents](06-Little-Sisters-and-Gatherer-Vents.md).

**CAUTION:** None of the game's gameplay systems has been extensively tested on custom maps.
That includes the systems that the SDK's authors have run on maps of their own. Expect
behaviour that differs from the game's own maps, and test every setup in the game.

## Before you start

- You can place actors and edit their properties in the Properties window. See
  [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md).
- You know what a BSP zone and a ZoneInfo are. See
  [Zones and Portals](../02-Level-Design/03-Zones-and-Portals.md).
- The map has a path network. See [AI Paths](03-AI-Paths.md).
- The map has a spawning manager, a spawn zone, a `ProtectorSpawner` and a vent. See
  [Spawning AI](04-Spawning-AI.md) and
  [Little Sisters and Gatherer Vents](06-Little-Sisters-and-Gatherer-Vents.md).

## How a corpse works

A gatherable corpse is a `Booty` actor: a ragdoll with a skeletal mesh, and a `Container`
that the player can search. When a Little Sister is out of her vent, she looks through the
corpses that are registered in her Big Daddy's spawn zones, walks to one, extracts ADAM and
returns to the vent.

A corpse has no `SpawnZones` property of its own. It is registered by the BSP zone that
contains it: the ZoneInfo of that BSP zone carries a `SpawnZones` list, and the corpse joins
every spawn zone that the list names. The bake writes the initial registration. The game
keeps it up to date when a ragdoll is dragged into another zone.

**NOTE:** Two kinds of zone meet here. A BSP zone is a region of the built geometry, closed by
zone portals, with one ZoneInfo actor. See [Zones and Portals](../02-Level-Design/03-Zones-and-Portals.md).
A spawn zone is a logical zone of the spawning manager, a `SpawnZoneInfo` with a name. A
spawn zone can cover many BSP zones, and a BSP zone can belong to several spawn zones. The
`SpawnZones` list on a ZoneInfo is the link between the two.

## Place a corpse

1. In the Actor Class browser, expand `Actor` > `ReactiveActor` > `ReactiveAnimatedMesh` >
   `Booty` > `PlacedBooty` and select a class. `PlacedBooty` itself is the generic corpse; the
   preset corpses are one level below it:

| Class | Corpse |
| --- | --- |
| `AggToastyBooty`, `AggBabyJaneBooty`, `AggDoctorBooty` | Splicer corpses. The mesh is preset. |
| `CorpseMaleBooty`, `CorpseFemaleBooty` | Civilian corpses. The mesh is preset. |
| `ProRosieBooty` | A Rosie corpse. The mesh is preset. |
| `PlacedBooty` | A generic corpse. Set `Mesh` yourself. |

2. Right-click the floor and click **Add <class> here**.
3. Check the height. See below.

### Placement height

Fit the visible body to its support. The 20-unit collision height of a human corpse
describes the collision cylinder. The posed mesh can be completely below the floor
even when that cylinder clears it. Wireframe shows through the floor.

1. Choose the [pose](#pose-the-corpse) first. For a human body lying on the floor, try
   setting **Movement > Location > Z** to the floor's Z plus 83. For example, use Z = 83
   on a floor at 0 or Z = -13 on a ledge at -96. Measure the surface directly under
   the body. Fit seated or hanging poses and larger characters to their own supports.
2. Look along the surface from a low angle in **Textured** view. Raise a buried body
   or lower a floating one until it rests on the surface. Check it again in **Dynamic Light**
   view and from the player's approach. Adjust limbs that intersect furniture by
   moving or turning the actor, or choosing another pose.
3. Recheck the fit after changing the pose, mesh or nearby props. Bake the map and
   test visibility and gathering separately in the game. A good fit in the editor
   does not establish that a Little Sister can find or reach the body.

### What the placement message means

When you use **Add here**, the editor offsets the actor from the surface by its
collision extent and snaps the position to the grid. A floor click can leave the
actor at Z = 20 above a floor at zero even without a warning.

If the actor fails the fit test, the editor tries again one collision height higher.
The message `placed 20 units higher after a collision check` in `System\Editor.log`
describes this extra adjustment. If the log says `placed without collision adjustment`,
the actor may intersect geometry. Check the final pose in either case.

With edctl, read `location=` from `ACTOR ADD`. For an imported T3D actor, check its
`Location` after import. Use `BIO SET <actor> Location=(Z=83)` for the floor-at-zero
example, substituting the actor's actual name and the Z that fits your pose.

## Pose the corpse

The corpse classes come with a pose already set in `StartingPose`: the pose that most corpses
of the game's own maps use. A placed corpse needs no pose work. To give it another pose from
the `DeathPoses` animation, as the game's own maps do for variety:

1. Select the corpse and press F4.
2. Expand the ReactiveAnimatedMesh category and `StartingPose`.
3. Leave `AnimationName` at `DeathPoses`.
4. Click `PoseName` and pick a pose from the drop-down. The list holds the pose markers of
   the skeleton's `DeathPoses` animation. The splicer skeleton has 43, for example
   `SitUp_Straight`, `RightSide_Fetal`, `OnStomach_ArmsOverHead`, `hanging` and
   `SittingOnBench`.
5. Leave `PoseRagdollState` at `POSE_RAGDOLL_INACTIVE`. The game's own maps use this value on
   every placed corpse.

The BioShock editor shows the pose at once, in lit, wireframe and orthographic views. A
`PoseName` that the animation does not hold writes a `BioPose:` warning to `System\Editor.log`,
and the corpse shows the first frame of the animation instead.

## Register the corpse in a spawn zone

The Little Sister only sees corpses that are registered in her Big Daddy's spawn zones. The
registration comes from the ZoneInfo of the BSP zone that contains the corpse.

1. Find the ZoneInfo actor of the BSP zone that contains the corpse. A geometry build must
   have run since you placed the ZoneInfo, so that it is assigned to its zone.
2. Select that ZoneInfo and press F4.
3. Expand the Spawning category. Click the `SpawnZones` row and click **Add**.
4. Type the `SpawnZoneName` that your `ProtectorSpawner` uses, for example `MyZone`. Add one
   entry per spawn zone that the corpse belongs to.

**CAUTION:** Set `SpawnZones` on the ZoneInfo whose BSP zone contains the corpse. The
LevelInfo is a ZoneInfo too, but it covers only the BSP zones that have no ZoneInfo actor. A
list on the LevelInfo does nothing for a corpse in a zone that has its own ZoneInfo. The
mistake is silent in the game: the Little Sister stays with her Big Daddy. Read the bake log.

## What the bake writes

The bake registers every corpse in the `Booty` list of each spawn zone that the corpse's
ZoneInfo names. It writes one line per registration:

```
Bake: registered AggToastyBooty2 in spawn zone 'TransitHub'
```

If the zone name differs from the one you expected, check which BSP
zone contains the corpse. Move the corpse or edit that zone's ZoneInfo
and bake again. A missing assignment produces this warning:

```
Bake: WARNING: AggToastyBooty0 has no spawn zone. Check the SpawnZones on its ZoneInfo.
```

The path build does nothing for a corpse. Keep the corpse close to the path network, so that
the Little Sister can walk to it.

## Optional: loot for the player

The `Container` property of the corpse, in the Booty category, holds what the player finds
when searching the corpse. It is not needed for gathering. Click the `Container` row, pick
`Container` in its `New` row and click **New**, then fill its `LootSlots` as described in
"Loot specifications" in [Pickups and Loot](01-Pickups-and-Loot.md). An empty
`Container` gives the player nothing.

## Limits

- A corpse can be gathered one time. The ADAM that the player then gets from the Little
  Sister comes from the spawning manager's `DefaultAILoot`, not from the corpse. See
  [Little Sisters and Gatherer Vents](06-Little-Sisters-and-Gatherer-Vents.md).
- Attached models of a corpse, the `AnimatedMeshAttachments`, are not posed in the BioShock
  editor.
- A corpse with `PoseRagdollState` = `POSE_RAGDOLL_ACTIVE` shows its pose marker in the
  BioShock editor. In the game the ragdoll settles under physics, so the game's result differs
  from the editor's view.

## Related documents

- [Zones and Portals](../02-Level-Design/03-Zones-and-Portals.md)
- [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md)
- [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md)
- [AI Paths](03-AI-Paths.md)
- [Scripting Action Reference](../04-Level-Scripting/03-Scripting-Action-Reference.md)
- [Spawning AI](04-Spawning-AI.md)
- [Little Sisters and Gatherer Vents](06-Little-Sisters-and-Gatherer-Vents.md)
- [Pickups and Loot](01-Pickups-and-Loot.md)

---

[Previous · Little Sisters and Gatherer Vents](06-Little-Sisters-and-Gatherer-Vents.md) | [Gameplay Systems](README.md) | [SDK Guide](../README.md) | [Next · Security](08-Security.md)
