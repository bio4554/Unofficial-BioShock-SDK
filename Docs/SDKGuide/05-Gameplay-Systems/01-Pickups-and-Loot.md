# Pickups and Loot

[SDK Guide](../README.md) / [Gameplay Systems](README.md)

This document tells you how to place a weapon, ammunition or item pickup that the player can
take, and how loot is specified: on a pickup, in a corpse or a container, and on the AI that
the spawning manager creates. The "Loot specifications" section is the reference that
[Little Sisters and Gatherer Vents](06-Little-Sisters-and-Gatherer-Vents.md) and
[Corpses](07-Corpses.md) point to.

**CAUTION:** None of the game's gameplay systems has been extensively tested on custom maps.
That includes the systems that the SDK's authors have run on maps of their own. Expect
behaviour that differs from the game's own maps, and test every setup in the game.

## Before you start

- You can place actors and edit their properties in the Properties window. See
  [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md).
- The map has built BSP geometry. Pickups rest on it. See
  [BSP Geometry](../02-Level-Design/02-BSP-Geometry.md).
- You can bake the map and start it in the game with Play Map. See
  [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md).

## Which classes to place

The placeable pickups are the preset classes in `ShockDesignerClasses.pkg`. The weapon pickups
sit at this path in the Actor Class browser:

```
Actor
  ReactiveActor                 (VengeanceShared)
    PhysicalReactiveActor       (ShockGame)
      Pickup                    (ShockGame)
        WeaponPickups           (ShockDesignerClasses)
          WrenchPickup
          PistolPickup
          ShotgunPickup
          ...
```

`WrenchPickup`, `PistolPickup`, `ShotgunPickup`, `GrenadeLauncherPickup` and
`ResearchCameraPickup` are the world actors: each has its world mesh preset. The package
holds more groups under `Pickup` for the other item kinds: `AmmoPickups`,
`ConsumablePickups`, `HypoPickups`, `PlasmidPickups`, `CraftingComponentPickups`,
`LiquorPickups`, `QuestPickups` and others. Expand a group to see its classes, for example
`PistolAmmoPickup` and `MachineGunBulletPickup` under `AmmoPickups`.

**CAUTION:** Do not place `ShockGame.WeaponPickup`. It is the inventory-side item, not a
world actor. The classes whose name ends in `PickupItem`, for example `WrenchPickupItem` and
`PistolPickupItem`, are inventory items too. They are what you put inside a loot slot, not what
you place in the map.

The models of the ammunition pickups are in the weapon packages of the content library:
`WP_Pistol.pkg` holds the pistol rounds and `WP_Shotgun.pkg` the shotgun shells.

## Place a pickup

1. In the Actor Class browser, expand the path shown in "Which classes to place" and select
   the pickup class, for example `WrenchPickup`.
2. Right-click the floor and click **Add WrenchPickup here**.
3. Press F4 and set the loot slot. See the next section.

### The loot slot

The class of a pickup does not say what the player receives. The pickup draws its item from
its `LootSlot`. Without a loot slot, the game shows the use prompt, but the use does nothing.

1. Click the `LootSlot` row. Click its `New` row, pick `LootSlot` and click **New**.
2. Inside it, click the `LootSpec` row. Click its `New` row, pick `LootItemSpecification` and
   click **New**.
3. Set `ItemClass` to the matching inventory item, for example
   `Class'ShockDesignerClasses.WrenchPickupItem'`.
4. Set `MinStackSize` to 1 and `MaxStackSize` to 1.

A `LootTableSpecification` works in a loot slot too. See "Loot specifications".

### bShowHudElements

`bShowHudElements`, in the HUDDisplay category, must be True for the pickup to show its use
prompt. It is True on a placed pickup. A pickup whose `bShowHudElements` is False shows no
prompt and cannot be used. Scripts in the game's own maps switch it off and on with
`ActionSetProperty` during the intro. See [Scripting Examples](../04-Level-Scripting/04-Scripting-Examples.md).

### Physics

A pickup is a Havok rigid body. On built BSP geometry it rests on the floor. On geometry
that has no Havok shape it falls through the floor when the map starts. When that happens,
set `Physics` in the Movement category to `PHYS_None`. The pickup then stays where you
placed it.

### Weapon models

The first-person and third-person models of a weapon are not in the map. They are in the
game's own packages and the weapon class finds them. The map only needs the pickup's world
mesh, which the pickup class references and the bake embeds. There is nothing to embed by
hand.

### Test

Save the map and run Build > Play Level (Ctrl+P). Walk to the pickup and use it. The item
enters the inventory. A weapon can be equipped from the weapon wheel and used.

## Loot specifications

A loot specification says what a slot holds. Two classes exist. Both are used in the same
places: the `LootSlot` of a pickup, the three `LootSlots` of a `Container`, and the
`LootContainer` of an AI's loot entry.

### LootItemSpecification

A fixed item. Fields:

| Property | Meaning |
| --- | --- |
| `ItemClass` | The inventory item class, for example `Class'ShockDesignerClasses.WrenchPickupItem'` or `Class'ShockGame.ADAM'`. |
| `MinStackSize` | The smallest count. |
| `MaxStackSize` | The largest count. The game rolls a count between the two, inclusive. |

For one item, set both sizes to 1.

### LootTableSpecification

A random roll on a named table. One field:

| Property | Meaning |
| --- | --- |
| `TableName` | The name of a section of `System\LootTables.ini`, without the brackets. |

### The loot tables

`System\LootTables.ini` holds the game's loot tables. Each table is one section. A section
holds `LootSpec=` lines, one per possible result. This is the table for a Little Sister of
the fourth level of the game, and one of the three tables of a melee splicer of that level:

```ini
[Deck4GathererA]
LootSpec=(Chance=100, ItemClass=class'ShockGame.ADAM',MinStackSize=160,MaxStackSize=160)

[Deck4MeleeThugB]
LootSpec=(Chance=28, ItemClass=None)
LootSpec=(Chance=40, ItemClass=class'ShockGame.Credits',MinStackSize=4,MaxStackSize=8)
LootSpec=(Chance=6, ItemClass=class'ShockGame.Pistol_Bullet', MinStackSize=1,MaxStackSize=8)
LootSpec=(Chance=2, ItemClass=class'ShockGame.Pistol_ArmorPiercing',MinStackSize=2,MaxStackSize=4)
LootSpec=(Chance=6, ItemClass=class'ShockGame.Shotgun_00Buck', MinStackSize=1,MaxStackSize=8)
LootSpec=(Chance=2, ItemClass=class'ShockGame.Shotgun_IonicBuck', MinStackSize=4,MaxStackSize=8)
LootSpec=(Chance=6, ItemClass=class'ShockGame.ChemicalThrower_Kerosene', MinStackSize=50,MaxStackSize=100)
LootSpec=(Chance=2, ItemClass=class'ShockGame.ChemicalThrower_LiquidNitrogen', MinStackSize=40,MaxStackSize=80)
LootSpec=(Chance=6, ItemClass=class'ShockGame.MachineGun_Bullet', MinStackSize=20,MaxStackSize=40)
LootSpec=(Chance=2, ItemClass=class'ShockGame.MachineGun_FrozenBullet', MinStackSize=15,MaxStackSize=25)
```

How a table is read:

- Each `LootSpec` line is one weighted entry. `Chance` is the weight. The game picks one entry
  per roll. The `Chance` values of a table in the game's own tables add up to 100, so read
  each one as a percentage.
- `ItemClass` is the item, and the count is rolled between `MinStackSize` and `MaxStackSize`.
- `ItemClass=None` is a deliberate empty result. In `Deck4MeleeThugB`, 28 percent of the rolls
  give nothing.
- `TableName=` in place of `ItemClass` nests another table: when that entry is picked, the game
  rolls on the named table instead. Example: `LootSpec=(Chance=20,TableName=TestTableD)`.
- The section `[ShockGame.TableList]` at the top of the file lists every table by name, one
  `TableName=` line per table. Every table of the game is listed there.

The gatherer tables hold one entry with `Chance=100`, which is why a Little Sister's ADAM is
always the same amount.

**NOTE:** The game reads the loot tables from its own configuration, not from the SDK
folder. Expect a table that exists only in the SDK's `System\LootTables.ini` to be unknown
to the game. For loot that the game's tables do not offer, use a `LootItemSpecification`.

### Containers

A `Container` has three slots, `LootSlots[0]` to `LootSlots[2]`. Each slot has its own
`LootSpec`, and each slot rolls on its own. That is how the game's splicers vary: one slot
rolls a crafting components table, one a table with an empty result and money, one an
ammunition table. A slot with no `LootSpec` is empty. The container's `AllowDifficultySpawn`
and `AllowDifficultyRemove` flags are best left at their defaults.

The scripting actions that fill, empty and count containers are listed under "Containers and
inventory" in [Scripting Action Reference](../04-Level-Scripting/03-Scripting-Action-Reference.md).

## What an AI carries

Set the usual loot for each spawned class in `SpawningManager.DefaultAILoot`.
The manager matches `AIType` to the spawned class and gives the AI a copy of the
entry's container. Without a matching entry or a separate loot assignment, a
splicer may carry nothing and a Little Sister can yield no ADAM.

### Set up a class in Level Properties

1. Press F6. Expand **Spawning** > `SpawningManager`. If the manager is missing,
   [set it up first](04-Spawning-AI.md). Check `DefaultAILoot` for the class before
   adding a new entry. Reuse an existing entry to keep its other loot.
2. To add a class, select `DefaultAILoot`, click **Add**, select the new entry's
   **New** row, pick `AIContainerInfo` and click **New**.
3. Expand the entry and set `AIType` to the spawned class, for example
   `Class'ShockAIClasses.SpawnedMeleeThug'`. Some fields are grouped under **None**.
   Widen the window and drag the divider to see the nested property names.
4. If `LootContainer` is empty, expand it, select its **New** row, pick `Container`
   and click **New**. The editor creates three slots in the new container.
5. Expand `LootSlots`, then `[0]`, then `LootSpec`. On its **New** row choose
   `LootItemSpecification` and click **New**. For three pistol rounds, set `ItemClass`
   to `Class'ShockGame.Pistol_Bullet'` and both stack sizes to 3.
6. Use `[1]` and `[2]` for additional items or tables. For a random roll, create a
   `LootTableSpecification` under `LootSpec` and set `TableName`, for example to
   `Deck4MeleeThugB`. Leave `LootSpec` empty to omit a roll.

### Set up the same entry with edctl

This example assumes a spawning manager named `SpawningManager0` and no entry yet
for `SpawnedMeleeThug`. Read `DefaultAILoot` first. Run each command separately
and substitute the actual paths from `name=` in the replies.

```text
BIO OBJ SpawningManager0 PROP=DefaultAILoot
BIO NEW SpawningManager0 DefaultAILoot CLASS=AIContainerInfo
BIO SET SpawningManager0.AIContainerInfo0 AIType=Class'ShockAIClasses.SpawnedMeleeThug'
BIO NEW SpawningManager0.AIContainerInfo0 LootContainer CLASS=Container
BIO OBJ SpawningManager0.AIContainerInfo0.Container0 PROP=LootSlots
```

Each `LootSlots` row should reference a distinct `LootSlot`. The references are
read-only. To edit slot 0, use the path inside its quotes, omitting `myLevel.`.
For example, if the row ends in `LootSlot0`, create the specification on that object.
Use the resulting `name=` for the second command.

```text
BIO NEW SpawningManager0.AIContainerInfo0.Container0.LootSlot0 LootSpec CLASS=LootItemSpecification
BIO SET SpawningManager0.AIContainerInfo0.Container0.LootSlot0.LootItemSpecification0 ItemClass=Class'ShockGame.Pistol_Bullet' MinStackSize=3 MaxStackSize=3
```

On an existing slot, check `BIO OBJ <slot> PROP=LootSpec` before using `BIO NEW`.
Creating a new specification replaces the previous one. To keep the existing
specification, edit its fields with `BIO SET`.

A `LootSlots` row with value `None` means the slot object itself is missing.
Opening the map leaves existing containers unchanged. If all three references
are missing, check the container's settings and save a copy of the map before
creating a replacement `LootContainer`. Reapply any custom settings. Keep a
partially filled container if you need its other slots.

### Check the result

Save and reopen the map. Confirm each specification still belongs to the intended
slot. Bake the map and search a defeated enemy of that class in game. Start with
a fixed item to distinguish a setup error from an empty table roll. The game can
adjust amounts, for example through the credits loot modifier.

Check for other assignments if a particular spawn has different loot. A spawner
can have its own `InitialLootContainer`. Two aggressor spawners with `InitialLabel`
set to `NorthAMimic` in `7-Gauntlet` use this field. A scripted spawn can also supply
`ActionSpawnAI.SpawnedAILootContainer`. Preserve those containers when editing
a game map unless you intend to change that encounter.

Many of the game's loot tables follow the pattern
`Deck<N><Type><A|B|C>`. Here `N` is the level number, `Type` the AI kind, and `A`, `B`, `C` are the
three slots. Examples include `Deck1MeleeThugA`, `Deck2RosieB`, `Deck3AssassinC` and
`Deck4GathererA`. Pick the tables of the level whose loot you want.

See [Spawning AI](04-Spawning-AI.md) for the spawning manager and the spawned classes,
and [Little Sisters and Gatherer Vents](06-Little-Sisters-and-Gatherer-Vents.md) for the
Little Sister's ADAM.

## Related documents

- [BSP Geometry](../02-Level-Design/02-BSP-Geometry.md)
- [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md)
- [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md)
- [Scripting Action Reference](../04-Level-Scripting/03-Scripting-Action-Reference.md)
- [Spawning AI](04-Spawning-AI.md)
- [Little Sisters and Gatherer Vents](06-Little-Sisters-and-Gatherer-Vents.md)
- [Corpses](07-Corpses.md)

---

[Previous · Scripting Examples](../04-Level-Scripting/04-Scripting-Examples.md) | [Gameplay Systems](README.md) | [SDK Guide](../README.md) | [Next · Machines](02-Machines.md)
