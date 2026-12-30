# UnrealScript and UCC

[SDK Guide](../README.md)

UCC compiles UnrealScript classes into packages the editor and game can
load. It can also import assets while compiling. Run [Setup](../01-Getting-Started/02-Setup.md)
for your edition first. Keep the compiler, sources and packages from
that workspace together.

- To set up an event without writing code, use [level scripting](../04-Level-Scripting/01-Scripting-Basics.md).
- If you already write UnrealScript, start with [the compiler](01-UCC-and-Script-Packages.md#what-ucc-is)
  or [build from a mod project](../07-Mod-Development/04-Script-Packages.md#choose-a-package).
- If a package builds but nothing happens in the game, check
  [how your code starts](../07-Mod-Development/04-Script-Packages.md#how-your-code-starts).

## Reading order

1. [UCC and Script Packages](01-UCC-and-Script-Packages.md) — Compile your own or a game package and interpret failures.
2. [Importing Assets with UCC](02-Importing-Assets-with-UCC.md) — Use `#exec` for textures, meshes, animations and materials.
3. [UCC Commandlet Reference](03-UCC-Commandlet-Reference.md) — Look up supported commands, arguments and logs.

## Related topics

- [Your First Mod](../07-Mod-Development/01-Your-First-Mod.md)
- [BSSE](../08-BSSE/README.md)
- [Troubleshooting](../10-Reference/01-Troubleshooting.md)
