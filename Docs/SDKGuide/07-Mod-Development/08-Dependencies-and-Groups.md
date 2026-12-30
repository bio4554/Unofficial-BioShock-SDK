# Dependencies and Groups

[SDK Guide](../README.md) / [Mod Development](README.md)

Use a rule to describe a relationship with another mod. Use a group
to keep parts of your own mod together. Build can check the syntax of
a rule. Check the combination in a mod set with the actual downloads.

## Set load order and groups

Skip this tab if your mod works on its own and needs no groups. Otherwise,
open **Load order and groups** and enter one rule per row. Use the other
mod's ID once, even if you also want it to load first.

| Rule | Mod or group ID | Details |
| --- | --- | --- |
| `requires` | A mod your project needs, such as `myname.harborcode` | Optional minimum version, such as `1.2.0`. The required mod loads first. |
| `loadAfter` | A mod that should load before yours if both are enabled | Leave empty. |
| `loadBefore` | A mod that should load after yours if both are enabled | Leave empty. |
| `conflicts` | A mod that cannot work with yours | Explain why the player must choose one. |
| `groups` | A name you choose, such as `harbor` | Describe the parts that must work together. |

The player can override load order hints. Use `requires` when the other
mod is essential. Library includes compatible requirements automatically
when the downloads are present. A utility still needs an explicit
`requires` rule if your mod depends on it. Give players the download
location and minimum version for each requirement.

For example, if Harbor needs a separate package that you include in the
same mod, add a `groups` row with ID `harbor`. Edit the map and the package
on **Components** and select `harbor` under **Optional group** for each.
If you include a startup entry just for that package, give it the same
group. The player can turn the group off as a unit. Check **Conflicts**
for groups left out because a change lost to another mod.

## Write rules in a project

The `rules` array below makes another mod mandatory, requests an order
relative to an optional mod and declares one group. Replace the example
IDs before using it. Give each grouped component `"group": "harbor"`.

```json
[
  { "kind": "requires", "id": "myname.harborcode", "detail": "1.2.0" },
  { "kind": "loadAfter", "id": "myname.lighting" },
  { "kind": "groups", "id": "harbor", "detail": "Harbor map and menu entries" }
]
```

Leave the mod's own ID out of dependency and order rules. Each other ID
can appear only once across those rules and `conflicts`. A group ID is local
to your mod. Use a unique name with ASCII letters, digits, `-`, `.` or `_`.
A component can belong to one declared group. Keep components within
each BSSE archive ungrouped. In the [early access player](../08-BSSE/07-Packaging-and-Launching.md#combine-independent-mods-in-the-early-access-player)
ordinary mods in the same set can still have group choices.

## Read conflicts before applying

Open **Manage mods**, choose a game folder and select your mod set.
In **Conflicts**, check the winner and the changes it displaces.
For a contested script entry, **Pin** overrides that entry only.
**Use load order** clears the override.
If a grouped change loses, the manager can drop the whole group.
Check whether the other parts of that feature are still active.

| Overlap | What to check |
| --- | --- |
| Different functions or defaults in a game package | Changes can merge. For the same entry, check load order and any winner pinned by the player. |
| [Effect response additions](04-Script-Packages.md#add-effect-responses) | Choose **All changes** and expand **Details** to see added names and shared owners. A whole-list replacement competes with the combined additions. Pin a contributor to keep the additions or pin the replacement to use its list alone. |
| Two replacements of a retail map | The last active replacement supplies the map and its companion data. Test the winning set together. |
| Two new maps or packages with the same name | Give independent content unique names. Update references and rebuild. |
| Whole media files or matching texture records | Check the later active replacement and any map-specific texture data. |
| Menu edits | [Compare selectors](07-Flash-Patches.md#test-flash-patches-together). Different values for the same selector block the combination. |

Try the mod alone with its requirements, then enable the other mod and
apply again. Repeat with the optional group disabled. If two mods can
never work together, add a `conflicts` rule with a reason the player can
act on. For player controls, open Mod Manager and press **F1**.

---

[Previous · Flash Patches and Panels](07-Flash-Patches.md) | [Mod Development](README.md) | [SDK Guide](../README.md) | [Next · Testing with Mod Manager](09-Testing-with-Mod-Manager.md)
