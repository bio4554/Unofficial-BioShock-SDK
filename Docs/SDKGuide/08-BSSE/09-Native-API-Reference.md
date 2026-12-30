# Native API Reference

[SDK Guide](../README.md) / [BSSE](README.md)

## Draft contract

The SDK supplies `BSSE\include\bsse.h` for the Win32 x86 C API.
`bsse.hpp` adds typed lookup for C++. Use the headers from your target
workspace. Rebuild against the supplied draft when changing kits.

- Compile one DLL with `BSSE_BUILD_PLUGIN` defined. Use C linkage,
  `BSSE_CALL` (`__cdecl`) and 4-byte packing for public tables.
  Keep initialization out of `DllMain` and static constructors.
- Emit `BSSE_PREVIEW(build, id, services)` once at file scope. Use
  `127339` for GOG 2007 or `29852` for Steam Legacy. `BSSE_Id` is
  unsigned 32-bit. Pick a stable, unique, nonzero plugin ID excluding
  `BSSE_RUNTIME_OWNER` (`0x42535345`).
- Match the plugin ID, `BSSE_DRAFT` (`0x42530002`, decimal `1112735746`),
  `BSSE_GAME_THREAD` (`game-thread`) and services in the DLL and
  [project](../07-Mod-Development/11-Project-Format-Reference.md#native-plugin-fields).
  Keep your mod ID, plugin ID and any generated service ID distinct.

Combine **declaration bits** with bitwise OR. Use the **lookup ID**
and **capabilities** in `find`. Those are separate values.

| Project service | Declaration bit | Lookup or registration |
| --- | --- | --- |
| `core.log@1.0` | `BSSE_LOG_1` (1) | Required. Use `BSSE_Core` directly. |
| `frames.listen@1.0` | `BSSE_FRAMES_LISTEN_1` (2) | `BSSE_FRAMES`, `BSSE_Frames` 1.0, `BSSE_LISTEN` |
| `objects.discover@1.0` | `BSSE_OBJECTS_DISCOVER_1` (4) | `BSSE_OBJECTS`, `BSSE_Objects` 1.0, `BSSE_DISCOVER` |
| `script.int@1.0` | `BSSE_SCRIPT_INT_1` (8) | Offer `BSSE_IntCall` with the generated ID. |
| `script.scalar@1.0` | `BSSE_SCRIPT_SCALAR_1` (16, generated) | Call the generated `BSSE_OfferScalar`. |
| `script.invoke@1.0` | `BSSE_SCRIPT_INVOKE_1` (32) | `BSSE_SCRIPT`, `BSSE_Script` 1.0, `BSSE_CALL_SCRIPT` |
| `frames.visit@1.0` | `BSSE_FRAMES_VISIT_1` (64) | `BSSE_FRAMES`, `BSSE_VisitFrames` 1.1, `BSSE_LISTEN` and `BSSE_VISIT` |
| `game.hooks@1.0` | `BSSE_GAME_HOOKS_1` (128) | `BSSE_GAME_HOOKS`, `BSSE_GameHooks` 1.0, `BSSE_HOOK_LISTEN` |

Discovery requires frames. Hook plugins request logging, frames and discovery
(mask 135 including hooks). Invocation and visits each require both
frames and discovery. Visit uses mask 103 (1 + 2 + 4 + 32 + 64).
Choose at most one provider, integer or scalar. You can combine it
with invocation and visits. Each archive supports one plugin. The included Mod Manager
can load [several archives](07-Packaging-and-Launching.md#combine-independent-mods-in-the-early-access-player). Messaging, tasks, general property access and native saves are unavailable.

## Callbacks and lifetime

All calls run synchronously on the game thread. Use host functions
only inside your callbacks, in the indicated phase. Keep callbacks
short. Contain exceptions and C++ objects inside your DLL. Free each
allocation in its owning module. Never pass raw engine pointers.

Export `const BSSE_Plugin *BSSE_CALL BSSE_Query(const BSSE_Core *core)`.
Check for a non-null core, `table.size >= sizeof(BSSE_Core)`, major 1,
matching `abi` and `self` and required function pointers. Return null to
decline, or a static, immutable `BSSE_Plugin` containing the table header
`{ sizeof(BSSE_Plugin), 1, 0, 0 }`, ABI, ID, context and these four
non-null callbacks in order.

| Callback | Result and allowed operations |
| --- | --- |
| `int stage(BSSE_Offer offer)` | Set up locally. Register any provider now. Return 1 for success or 0 to abort. |
| `int resolve(void)` | Look up every required host table and register listeners. Return 0 for any failure, otherwise 1. |
| `void ready(void)` | Setup succeeded. Script binding and possession can still be pending. |
| `void stop(void)` | Delivery has stopped. Only logging remains. Release even partial setup and discard host pointers before returning. |

Query acquires no resources. A normal exit or rollback after entering
stage calls stop, including on a failed stage or resolve. Host tables
belong to the runtime through stop. Plugin descriptors, offered tables
and callback code belong to your DLL and must remain valid through stop.

## Core and table lookup

- `core->log(text)` returns void. Supply one short, NUL-terminated
  ASCII line. The host copies up to 216 bytes during the call.
- `core->find(service, &minimum)` takes a declared service ID and a
  `BSSE_Table` with minimum byte size, exact major, minimum minor and
  all required capability bits. A null result means unavailable or
  incompatible. Check before casting to the corresponding table type.
- `bsse::find<T>(core, service, major, minor, capabilities)` supplies
  `sizeof(T)` and returns a borrowed `const T*` or null. For visits,
  request the extended frames table once during resolve.

```cpp
const BSSE_VisitFrames* frames = bsse::find<BSSE_VisitFrames>(
    core, BSSE_FRAMES, 1, 1, BSSE_LISTEN | BSSE_VISIT);
```

## Frames and visits

Subscribe during resolve. Each subscription takes a non-null callback
once and returns 1 on success or 0 on failure. A frames request requires
a listener unless the plugin subscribes to gameplay hooks. A visit request requires a visit listener and can run without
a separate frame listener. Both listeners return void. Their event
pointers expire on return.

- `BSSE_Frames::subscribe` takes a `BSSE_FrameListener`. The
  `const BSSE_Frame*` arrives at tick entry. `sequence` starts at one
  and counts paused ticks. `generation` identifies the world visit.
  `deltaSeconds` is the incoming interval before pause or dilation.
  For the extended table use `frames->frames.subscribe`.
- `BSSE_VisitFrames::subscribeVisit` takes a `BSSE_VisitListener`.
  The `const BSSE_Visit*` holds `generation`, `world` and the player's
  pawn handle `player`. Delivery precedes the frame listener on the
  first eligible unpaused tick with a world and local possession after
  load. Repossession does not repeat it. Travel or loading a save can
  start a new generation. See [visit timing](06-Startup-and-World-Visits.md#visit-timing).

## Object discovery

Use `BSSE_Objects` inside a frame, visit or modal action callback. A `BSSE_Handle`
is an opaque unsigned 64-bit value for one plugin in one visit. Zero
is invalid. Drop all handles on generation change. Objects can disappear
earlier. Never persist handles.

| Operation | Inputs and result |
| --- | --- |
| `findClass(qualified)` | NUL-terminated UTF-8 name such as `Engine.Actor`. Returns a loaded class handle or zero. |
| `current()` | Active world handle or zero. |
| `player()` | Locally possessed pawn handle or zero. Poll again after loss of possession. |
| `describe(handle, &output)` | Revalidate and copy a `BSSE_Object` into caller storage. Read it only on success (1). Failure returns 0. |
| `next(kind, world, &cursor, &output)` | Use the current world for `BSSE_ACTOR`, zero for `BSSE_CLASS` or `BSSE_WORLD`. Start an unsigned cursor at zero and finish in one callback. Returns 1 for a copied item, 0 at end or -1 on error. |

A copied `BSSE_Object` holds `handle`, `kind`, the owning `world` (self
for worlds, zero for classes), `type` (a class handle) and `name[256]`
(NUL-terminated UTF-8 display text). The copy belongs to you. Its
handles retain their normal expiry rules. See [Monitor](03-Objects-and-Handles.md#build-monitor).

## Gameplay hooks

Include the header generated for your plugin and edition in one source file.
For a full project and the list of allowed operations see
[Gameplay Hooks](10-Gameplay-Hooks.md). All calls below run on the game thread.

- Look up service ID 5 during resolve. In C request a table with
  `{ sizeof(BSSE_GameHooks), 1, 0, BSSE_HOOK_LISTEN }`. In C++ use
  `bsse::gameHooks(core)`. A null result fails registration.
- `BSSE_SubscribeHooks(hooks)` calls `subscribe(index, callback)` once for every
  generated row. Return zero from resolve if it fails. Every index, including
  optional indices, needs one callback through shutdown. An index belongs to
  this DLL and this ordered declaration. Resolve the frames and objects tables too.
- `status(index)` reports PENDING during resolution for a provisionally accepted
  row. ACTIVE means the live binding is available. MISSING means there is no
  applicable provider or loaded target. INCOMPATIBLE includes missing operations,
  changed callers and provider mismatches. INVALID indicates an invalid index
  or calling context. Use the `BSSE_HOOK_` constants. Status can change at a
  load or frame boundary.
- `select(index, receiver, target)` accepts a living AI handle and either zero
  or, for a pair, the possessed player. Pass two zeros to clear the selection.
  Call from a frame or visit callback. It returns 1 on success or 0 for an
  invalid request. An ACTIVE row that needs an AI stays silent until selection.
  Reacquire after travel, death or a possession change.

The callback borrows its event and proposed change through return. Inputs keep
their original zero-based positions. Unrequested positions are EMPTY.
`originalCalls` counts the original at this boundary. `suppressedBy` gives the
winning plugin ID or zero. Use the generated setters for changes. Consume
only the declared kind. Booleans are 0 or 1, names are exact comparison
results and handles belong to this plugin and world. A null reference
has handle zero. Never save raw event data, callback pointers or handles
in a file. The runtime ignores invalid decisions and reports them later.

## Modal input

[Build Storage](04-Calling-a-Plugin-from-UnrealScript.md#build-storage) for a working controller, HUD and nested confirmation.

An [inputContext](../07-Mod-Development/06-Settings-and-Assets.md#modal-input-availability)
declares the `input.modal@1.0` requirement. Leave it out of the plugin
service mask. Controller support is experimental.

**Native ownership.** Declare frames and discovery. During resolve, use
`bsse::find<BSSE_Input>(core, BSSE_INPUT, 1, 0, BSSE_MODAL)`. Check for
null. Use the returned table on the game thread inside a frame, visit
or action callback. Keep its pointer only until stop.

- `capture(owner, "Panel")` takes a live actor handle and a context ID.
  It returns a positive token on success. If zero, leave the panel closed.
- `status(owner, token)` returns 1 while active, 2 while covered or
  paused, and 0 when invalid. Check this each frame. Hide the panel on
  interruption and discard its token at zero.
- `release(owner, token)` returns 1 once. Call it on close or failed
  panel setup. It can remove a covered panel without closing the menu
  above it. Cancel releases automatically after the callback.

**UnrealScript ownership.** To open the same panel from script, include
this class in the ShockGame change set. Supply a `Capture_` method for
every declared context, using its ID after the underscore. Keep the
parameter names, zero fallbacks and class body otherwise unchanged.

```uc
class BSSEInput extends Object abstract;

static final function int Capture_Panel(Actor PanelOwner) { return 0; }
static final function int Status(Actor PanelOwner, int Token) { return 0; }
static final function int Release(Actor PanelOwner, int Token) { return 0; }
```

Call `class'BSSEInput'.static.Capture_Panel(self)` from a live actor.
Use that same actor and the returned integer with `Status` and `Release`.
Keep the token in transient state. Each owner can hold one context.
A nested panel needs another live owner and a different context ID.

Both paths deliver a press on a game tick, independently of drawing.
Keep callbacks short. Use a new press to confirm. Focus loss, owner
destruction, player death and world changes cancel capture without
requiring an action callback. The mod draws and closes its own UI.

## UnrealScript to native

Register one immutable provider in stage. `offer(service, table)`
returns 1 for acceptance or 0 for rejection. Return that status from
stage. Use a service ID above 8 in the definition and the exact generated
signature. Generate the header and script classes together and compile
the classes in the same ShockGame change. Binding failure disables
delivery for the service. Keep callbacks short and avoid nested calls.

- [Tripler](04-Calling-a-Plugin-from-UnrealScript.md#tripler-with-one-integer-call) uses `bsse_service.py`.
  Initialize a static `BSSE_IntCall` with `BSSE_CALL_HEADER`,
  `BSSE_CALL_SIGNATURE` and `int BSSE_CALL invoke(int value)`. Pass
  `BSSE_CALL_SERVICE` and the address of the table header to `offer`.
  The signed 32-bit input and result pass by value. Reserve zero for
  the inactive fallback.
- [Tally](04-Calling-a-Plugin-from-UnrealScript.md#tally-with-multiple-methods) uses `bsse_scalar.py`
  with `bsse_service.py` alongside it. Implement all generated `BSSE_Impl_`
  functions and return `BSSE_OfferScalar(offer)`. Each method takes
  0 to 16 by-value `int`, `float` or `bool` inputs and returns one scalar
  or `void`. Native booleans use `BSSE_Bool` (0 or 1). The combined
  declaration limit is 1 MiB. Read `BSSECallSucceeded()` immediately
  in script. All classes share the last status and travel clears it.
  Inactive calls return zero, false or no action. A failed call may
  already have changed state. Avoid automatic retries.

## Native to UnrealScript

Use `bsse_exports.py` for [marked helpers](05-Calling-UnrealScript-from-a-Plugin.md#export-your-own-methods)
in your own startup packages. The export declaration limit is 1 MiB.
Call the generated wrapper only from a live frame or visit. Invocation
from inside a script handler is refused.

`BSSE_Script::invoke(index, inputs, count, output)` uses the generated
method index and exactly 0 to 16 `BSSE_ScriptValue` inputs in declaration
order. Use null for no inputs. The `integer` field carries a 32-bit
integer or boolean (0 or 1), `real` a float and `actor` a current handle
of the declared `Actor`, `Pawn` or `PlayerController` type. The runtime
checks world and class. Supply writable storage for a scalar result
or null for void. The runtime retains neither inputs nor output.

Status 1 means script returned, even when its result is false or zero.
Status 0 leaves the output untouched. This can happen even after
script runs if it causes a world change. Neither status guarantees the
intended gameplay effect. There is no automatic rollback or retry.

---

[Previous · Debugging a Plugin](08-Debugging-a-Plugin.md) | [BSSE](README.md) | [SDK Guide](../README.md) | [Next · Gameplay Hooks](10-Gameplay-Hooks.md)
