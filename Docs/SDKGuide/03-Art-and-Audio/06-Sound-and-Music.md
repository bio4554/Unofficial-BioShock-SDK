# Sound and Music

[SDK Guide](../README.md) / [Art and Audio](README.md)

To give a room the hum of a freezer, place an `AmbientSound` and set its
`Tag`. To start a song when the player walks in, trigger a script. To let
a Little Sister speak, give her an escort and a reason to react. In each
case the game also needs a sound response that is available on this level.

**View > Audio Manager** lets you check that last condition. A response
matches a source actor, an event and, where required, a tag or another
condition. It points to one or more sound specifications. A specification
can choose among several recordings. You can make existing responses
available on a custom map while keeping its own gameplay label. The change
belongs to this map and needs no game patch or script extender.

## Mix sounds from two levels

Start with a built room, a PlayerStart and a saved working map called
`Pier.unr`. Use the SDK workspace for the edition you intend to play.
Keep a copy of the UNR before you start.

1. Open **View > Audio Manager**. Check the edition and map. Enter `Pier`
   in **Bake name** and click **Validate**. This previews the name without
   changing your bake settings. With `LevelInfo.Label` unset, the gameplay
   label follows the bake destination. An explicit label wins, even on
   a later Save As. Check any difference before using
   [persistent travel](../07-Mod-Development/03-Maps-and-Campaigns.md#persistent-travel-and-level-labels).
2. Under **From level**, choose `1-Medical` and **Little Sister speech**.
   Click **Add...** to preview the template. Review the responses and
   click **Apply change**. The editor keeps your room open.
3. Add `4-Recreation` with the **Ambience** category. Check the preview for
   overlap with your earlier choice before applying.
4. Choose **All responses** beside **Search** and enter `4_AwardMusic`.
   Select `MarkerScriptTrigger_4_AwardMusic`, click **Enable...** and
   review the preview before you click **Apply change**. The original list
   includes `4-Recreation`. Pier can now use the same cue.
5. Validate with `Pier` as the output. Review missing sounds and any
   remaining actor conditions. Add the actors and triggers described
   below. [Build, save and bake](../02-Level-Design/06-Build-Save-Bake-and-Play.md)
   to a separate folder, then test in the game.

The stock definitions give this combination 30 gatherer responses, 47
ambient responses and one music response on an unlisted label. These
counts tell you how many responses gain access to the level. A room
without a gatherer still has no Little Sister to speak.

### Change one choice

- An **inherited** response already passes the level check. This includes
  unrestricted responses. Resetting your choices preserves these.
- A template remembers the exact responses you applied. Remove a template
  to release its contributions. Another template or a manual enable can
  keep a shared response available. Refresh a template explicitly to
  compare its saved membership with newer definitions.
- **Exclude** suppresses a response across your templates. A manual enable
  clears the exclusion. Use **Clear override...** to follow the
  templates again. An exclusion cannot silence an inherited response.
- Cancel the preview to leave the map alone. An applied change is one
  undo step. **Reset all...** clears audio choices and pending reviews.

### Make the same changes with edctl

Run edctl from the matching SDK System folder. Start the editor with
`-edserver`. Check the map and any unsaved
work with `BIO LEVEL`. Target the same editor for every command.
The [audio walkthrough](../09-Automation/01-Automation-with-edctl.md#audio-choices)
lists the complete sequence, including a checkpoint. For example,
if your editor has process ID 1234, preview the first template with

~~~powershell
.\edctl.exe --pid 1234 --json exec "BIO AUDIO APPLY TEMPLATE=1-Medical CATEGORY=GathererSpeech OUTPUT=Pier PREVIEW"
~~~

Check `changed=1`, `deltaadded=30` and `valid=1` on a fresh Pier map.
Run the command again without `PREVIEW` to apply it. Use
`BIO AUDIO VALIDATE OUTPUT=Pier` after adding the other template and the
music response. Check `added=78` and `problems=0`. See the
[command reference](../09-Automation/02-Automation-Verb-Reference.md#bio-audio)
for search filters, response details and storage errors.

## Place ambience

In the Actor Class browser expand **Actor > Keypoint > AmbientSound**.
Place the actor near the source of the sound, open its properties and
set **Events > Tag**. Leave the ordinary sound property alone for these
event-driven examples.

| Tag | What to check |
| --- | --- |
| `MedicalLocal` | Already available. The room tone streams from the installed game. |
| `4_FreezerHum` | Add Recreation ambience or enable this response individually. Place it near the freezer. The response selects the inline `ambience_2_freezerhum` sound. |

Keep the listener near the actor for the first test. The freezer sound
has an inner radius of 600 and an outer radius of 1,200 editor units.
Walk away and back to check the falloff. In the viewport, press **P** for
Realtime Preview. The camera is the editor listener. A `ZoneInfo` actor's
**Sound > ReverbType** sets the room reverb.

For a single recording open **View > Show Content Browser**, select
**Audio** and filter for **Sounds**. Right-click a sound to play it.
Double-click it to open it in the Sound browser, which also offers
loop and stop controls.

**Check playback in the game.** Audio Manager previews changes to the
list of responses. To hear music, scripted voice or speech in context,
use Play Map. The viewport can preview ambience from
another level and find a stream by name. The game checks the level and
plays a stream by bank and slot. Neither preview proves that an AI event
fires, a script starts or a radio message enters the queue.

## Start and stop a music cue

1. Place a `ShockGame.Marker` where the music should originate. Set its
   `Label` to `Speaker`. A `SoundMarker` uses a different system.
2. Create a [Script](../04-Level-Scripting/01-Scripting-Basics.md).
   For a quick test set `scriptMessageClass=MessageLevelStarted` and
   `TriggeredBy=all`. For an entrance, use `MessageTriggerEnter` and
   the label of a `TriggerRadius` instead.
3. Add the following actions in order. Keep the two tags identical.

| Action | Properties |
| --- | --- |
| `ActionWait` | `Seconds=2` |
| `ActionPlayEffect` | `ActorLabel=Speaker`, `EffectTag=4_AwardMusic` |
| `ActionWait` | `Seconds=7` |
| `ActionStopEffect` | `ActorLabel=Speaker`, `EffectTag=4_AwardMusic` |

The label selects the actor. The effect tag selects its response to
`ScriptTrigger`. Allow for fades when timing the next cue. For a
short scripted voice line insert another `ActionPlayEffect` before the
music with `ActorLabel=Speaker` and `EffectTag=1_At_WatchOut`, then wait
three seconds. This response is already available on Pier.

## Give the player a radio message or diary

Use a configured `QuestLog` item so the game can manage the journal,
subtitles, queue and replay. Load `ShockDesignerClasses` if the classes
are absent from the picker. In a level-start script add
`ActionGiveItemsToPlayer` with `StackSize=1`. Set `ItemClass` to one of
the following classes.

| Item class in ShockDesignerClasses | Player experience |
| --- | --- |
| `Rec_At_AtlasRun` | A radio message starts automatically. |
| `Med_At_FindWeapon` | Give this while the first radio message plays to queue it. |
| `Med_St_WhyTwo` | A diary enters the journal. Use the player's log playback control to listen. |

For actions that must wait for the line, see
[`ActionWaitForQuestLogToFinish`](../04-Level-Scripting/03-Scripting-Action-Reference.md).
For a physical diary see [Pickups and Loot](../05-Gameplay-Systems/01-Pickups-and-Loot.md).
The item supplies its own effect tag for `ShockPlayer.LogPlayed`.
Playing a recording from a marker bypasses the journal. The Audio
Manager does not create new items or recordings.

## Diagnose a silent actor

Start with one AI encounter. For a Little Sister use a
[vent and an escort](../05-Gameplay-Systems/06-Little-Sisters-and-Gatherer-Vents.md).
For a splicer check the [spawned class and archetype](../05-Gameplay-Systems/04-Spawning-AI.md).

1. Check the actor exists in the game. Verify the spawn zone, path
   network and archetype. An unavailable source class leaves a response
   filtered. Include the actor through the normal spawning setup.
2. Find the event in Audio Manager. For a Little Sister panicking while
   her protector fights, check `SpawnedGatherer`, `PanickedSpeech` and
   `UnsavedGatherer`. A saved or player-escorted child can use different
   responses. For a `ToastyMelee` splicer, try enabling
   `ShockAIBeganAttackingSpeech_Agg_Toasty_Mesh` and let the splicer
   start an attack. Other voice types can use different responses.
   Check voice tags, mesh, chance and other conditions too.
3. Check the actual output name and original level list. Play Map can use
   another name. A donor map's filename can differ from its label.
   In Legacy, `ChallengeRoomDecoy` uses `TurretLevel`.
4. Validate and read the bake log. A specification can already be in the
   map through another response. For example, `TrappedGathererSqueal`
   can play the same clips as natural panic. Hearing that scripted cue
   proves the recording is available. Test the encounter separately.
5. If every sound is silent, compare a stock level with the same game
   settings. Fix game audio before changing the map.

## Bake, reopen and deliver

Save the UNR, then keep the main BSM and its generated companions together.
Open `Pier.bsm` under its original name and choose a new working UNR.
In Audio Manager check both saved templates. Search for
`MarkerScriptTrigger_4_AwardMusic`, choose **Clear override...** and
apply the change. Validate with **Bake name** set to `Pier`. Both
templates remain and the count drops to 77. Save the new working copy,
bake into a fresh folder and check the result.

The editor saves choices as readable text in a free level text slot.
Anyone receiving the map can read it. If all 16 slots are occupied
and no authoring record exists, the first edit fails. Keep the UNR and
inspect the existing text before freeing a slot. A map without a record
normally uses the stock rules.
If the editor finds an extra level gate it can recover the response ID.
Choose **Needs review** and inspect the response. Use **Enable...** to
keep it as a manual addition or **Dismiss...** to drop it before rebaking.
The editor cannot recover the original template. For a damaged, duplicate or
incompatible record, keep the original, check the edition and work only
on a copy. Discarding a record removes its other sections too.

The storage estimate counts each newly required embedded sound once.
Startup sounds and references to installed streaming banks add no new
audio payload. The estimate excludes package overhead and compression.
A full bake checks actual classes and package ownership. If it fails,
read the first response and specification named in the log. Check that
Setup completed for this edition and that the requested language is
installed. Select **Missing or mismatched** to find missing clips
and bank mismatches. A wrong bank slot can point to another recording
even when the slot exists. Keep each edition's content and setup files together.

Use **Bake for mod** to add the map and its generated English companion
to a saved mod project. Check both in SDK Manager before building.
Use additional language companions for manual testing.
The 2007 SDK uses English. Legacy supports English and the installed
`chn`, `cht`, `deu`, `esp`, `fra`, `ita`, `jpn` and `kor` voices.
See [Include localized voices](../06-UnrealScript-and-UCC/03-UCC-Commandlet-Reference.md#include-localized-voices)
for command options and [Maps and Campaigns](../07-Mod-Development/03-Maps-and-Campaigns.md)
for packaging. New banks and custom recordings need separate authoring tools.

---

[Previous · Water and Fluids](05-Water-and-Fluids.md) | [Art and Audio](README.md) | [SDK Guide](../README.md) | [Next · Visual Effects](07-Visual-Effects.md)
