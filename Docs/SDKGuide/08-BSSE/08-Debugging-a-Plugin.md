# Debugging a Plugin

[SDK Guide](../README.md) / [BSSE](README.md)

Start with the newest `session-*.log` in the
[private profile](07-Packaging-and-Launching.md#find-the-private-profile).
Match it to this launch. If no new log appears,
start with the build and manager messages. A cancelled approval leaves
the applied files in place.

## Find the last successful step

| Evidence | What to check next |
| --- | --- |
| `BIOMOD check-plugin ok` | This inspects the DLL on disk. Build the matching project and verify the archive timestamp and contents. |
| Optional approval prompt | Compare the entire SHA-256 with `certutil -hashfile` on your DLL. Decline if anything differs. |
| `logger ready` or `monitor ready` | The plugin activated. For a player check, look for `possessed ShockPlayer` after loading a level with Monitor. |
| `script.scalar ready`, `script.int ready` or `script.invoke ready` | Check the matching [Tally](04-Calling-a-Plugin-from-UnrealScript.md#tally-with-multiple-methods), [Tripler](04-Calling-a-Plugin-from-UnrealScript.md#tripler-with-one-integer-call) or [Visit](05-Calling-UnrealScript-from-a-Plugin.md#start-script-from-a-plugin) receipt. |
| `waiting for gameplay` | Visit reached `ready`. Check package validation and wait for [an eligible tick](06-Startup-and-World-Visits.md#visit-timing). |
| `script.invoke unavailable` | Check that every exported class compiled into a listed startup package. Run the generator's `check` command and rebuild the DLL and project together. |
| `script.scalar refused` or `script.int refused` | Check the linked method, arguments and provider against the generated declarations. A method can fail after registration. |
| `BeginVisit could not be dispatched` | Verify the generated header, argument types, current handles and callback context. Discard the result. |
| `shutdown pending=0` | Check the plugin's stop message if it emits one and verify the game actually exited. |

## Diagnose a rejection

* **Compiler missing or wrong target.** If `where cl` finds nothing,
  check the C++ workload and open a fresh [cross tools prompt](01-Your-First-BSSE-Plugin.md#set-up-visual-studio-2026).
  If the target is `x64`, switch to the **x64_x86** prompt. Repeat the
  path and edition commands, then rebuild the DLL and the archive.
* **Plugin check fails.** Run the corresponding
  `check-plugin` command again. Match build number, plugin ID, ABI and
  service mask with the project. Reopen after editing JSON. A failed
  rebuild can leave an earlier archive on disk.
* **Stale binding.** The manager checks the generated class inside the
  packed ShockGame changes. If a parameter or return field differs,
  regenerate the class and header together. Rebuild the DLL and the mod
  for the same edition before replacing the installed copy.
* **No approval prompt.** This is the default. To review each DLL,
  [require approval](07-Packaging-and-Launching.md#require-approval-on-every-launch)
  in the data folder used for Play.
* **Launch refused.** Read the manager's error. Check the listed owners and dependencies. Try the plugin
  with only its required mods enabled and applied. Restore originals, verify the game and reapply.
  Use Mod Manager and the files in `System\BSSE\<target>` from the same
  release. Mod Manager checks that the launcher and runtime match.
  Keep Core and Engine original and remove unmanaged script additions.
* **Activation fails.** Read the session log. Check for a changed DLL,
  missing export, rejected descriptor or failed registration or resolve.
  Recompile with the matching headers. After changes rebuild the mod,
  repeat Install with `--replace`, then Apply and Play. Replacement
  affects the library for that edition. Never patch an installed DLL.

## Isolate a gameplay failure

Start with [Logger](01-Your-First-BSSE-Plugin.md#build-logger) for the same edition. Then add one
service at a time. Log entry, generation and return status around the
first call that fails. Keep the messages short and log changes instead
of every frame. Check the script's own result even on successful delivery.
Do not retry a state change just because delivery reported failure.

## Break in Monitor

In the [Monitor build](03-Objects-and-Handles.md#build-monitor), replace
`/O2` with `/Od /Zi` and append `/link /DEBUG /INCREMENTAL:NO` to the
compiler command. Keep `/MT` and the x86 target. Incremental linking
can cause `Invalid or repeated BSSE_PREVIEW declaration` even with a
single declaration. Check the DLL, rebuild the archive and verify the
new hash.

Attach Visual Studio's native debugger to the running game and load the
matching PDB for your DLL. Break in a frame or visit callback
and inspect the generation and the copied object data. Pausing there
also pauses the game thread. Keep symbols outside the archive.

After quitting, [disable and restore](01-Your-First-BSSE-Plugin.md#disable-and-restore) before
switching examples or editing the test install. For a startup INI error,
see [private startup settings](06-Startup-and-World-Visits.md#private-startup-settings).

---

[Previous · Packaging and Launching](07-Packaging-and-Launching.md) | [BSSE](README.md) | [SDK Guide](../README.md) | [Next · Native API Reference](09-Native-API-Reference.md)
