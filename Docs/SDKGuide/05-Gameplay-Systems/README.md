# Gameplay Systems

[SDK Guide](../README.md)

For mappers placing pickups, machines, enemies and security devices.
Start with [Actors and Properties](../02-Level-Design/04-Actors-and-Properties.md) and a playable test map. For AI, build paths before placing
spawners and assigning patrols.

**CAUTION:** These systems have had limited testing on custom maps.
Check each setup in the game, even if it works on a retail level.

## Reading order

1. [Pickups and Loot](01-Pickups-and-Loot.md) — Place ammunition and items and choose loot tables.
2. [Machines](02-Machines.md) — Configure vending, upgrades, healing and resurrection.
3. [AI Paths](03-AI-Paths.md) — Connect PathNodes and rebuild the navigation network.
4. [Spawning AI](04-Spawning-AI.md) — Set up a spawning manager, zones and archetypes.
5. [Patrols](05-Patrols.md) — Assign PatrolPoints and patrol lists to spawners.
6. [Little Sisters and Gatherer Vents](06-Little-Sisters-and-Gatherer-Vents.md) — Connect vents, escort paths and spawn zones.
7. [Corpses](07-Corpses.md) — Set poses, register corpses and choose loot.
8. [Security](08-Security.md) — Connect cameras, turrets, alarms and flying bots.
9. [Hacking](09-Hacking.md) — Match hackable actors to puzzle settings and outcomes.

## Related topics

- [Scripting Basics](../04-Level-Scripting/01-Scripting-Basics.md)
- [Doors](../02-Level-Design/05-Doors.md)
- [Build, Save, Bake and Play](../02-Level-Design/06-Build-Save-Bake-and-Play.md)
