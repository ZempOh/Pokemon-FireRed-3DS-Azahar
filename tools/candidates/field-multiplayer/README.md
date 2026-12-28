# PokeDaisy field views and multiplayer

This review series targets the local QA 28 development tree with the 4D renderer and
multiplayer recovery changes. The main Android patch series in this branch ends at
0904 and lacks those prerequisites. This series is kept separate from automatic
builds. The manifest identifies each input and result by its SHA-256 with LF
line endings. Null denotes a new file.

## December 28 · Choosing a progression track

Start from the library, save in-game, then choose Multiplayer and either
Co-op or Shared Map. The label above the play area identifies the active
save. A normal game launch uses Single Player. Opening the partner menu
during play keeps the current track.

- **Single Player** uses the regular save, even when a partner joins.
- **Co-op** starts with a private copy of this device's last in-game save.
  It has separate resume states. Return through the same menu with the
  same ROM at the same path. Changing ROM paths creates another slot.
- **Story sharing** is optional on the Co-op track. Both players enable
  it in the partner menu. The player who is behind reviews the supported
  milestones and saves in-game after applying them. Teams, items and
  complete saves are never merged by this feature. Supported story
  rewards may include badges, HMs and key items.
- **Copy Co-op to Single Player** replaces the whole local in-game save
  after confirmation and backup. The next launch boots from the new
  save. Old manual states still contain the earlier timeline. Loading
  one can bring that progress back. Use **Restore last Single Player
  backup** to undo a copy. Save in-game before switching tracks.
- **Partner battles** reject guest team members above the highest level
  among the host's first three healthy Pokémon. Reorder the guest party
  and try again. This guard leaves opponent stats and rewards alone.
  Co-op Challenge remains a separate option. The rule does not imply
  equal difficulty in every encounter.

The December 28 ARM64 QA package has SHA-256
`3ec5dac1c18360416822639c032a65ee62c95e872e9be3073db911bd5d942f5f`.
See `progress_tracks.json` for per-ROM rule matches and paired device
checks. The checks used isolated QA trainers. Never promote a real save
for a test.

The 846-case JVM run initially had 40 failures. Repeating the seven
affected suites with the JSON library, test phone package name, synthetic
save fixtures and source working directory resolved all but the battle
figure index case. The newer QA source supports species through 4095.
This APK retained the earlier 1023 limit. All ten original loader tests
passed against the packaged classes after rebinding the test caller's
internal Kotlin method name to the app module. No game code or assertions
were changed for that rerun. Counts include each regression once.
Six new save and balance tests ran separately. The 30,000 level and slot
combinations form one test. These checks do not quantify difficulty.

## December 27 QA follow-up

The standard Trade screen is restored. Keep link-receipt.patch in the series.
The earlier two-device exchange evidence belongs to 0b23185172fd.
The signed ca444bc670b1 build retains the same native link object and adds
a smooth transition for foot shadows near the ground-normal cutoff.
Both Thors reached pairing without a warning and exchanged the second
party members on ca444bc670b1. Both saved teams passed reciprocal identity
checks. All 794 protected files matched after restoring the prior QA APK.

## GBA light contour checks

The 3D and 4D renderer now requires a continuous opening that tapers toward
both ends. Detached transparent slits and pinched masks keep the original
screen placement. This prevents the camera from moving unrelated openings
in a dark overlay. Normal 2D and 2D+ do not use this detector.

Run the field light test below against the prepared overlay. It covers all
69 integer radii from 8 through 76 pixels, split masks and dialogue separation.
For the private control, take the captured Seaglass gym mask in 240 by 160
RGBA format. Check the clean mask, then reset it before each of nine edits.
At each zero-based row 53, 54 and 106, clear the pixels from 120 minus r
through 119 plus r for r of 1, 2 and 3. Both versions recognized the clean
mask. The earlier detector accepted all nine detached slits. The patch
rejected all nine. This is an offline classification check.

## Changes

- Anchor round darkness masks to the projected player in 3D and 4D. Keep a separate
  opaque dialogue box in its native screen rectangle when a black gap separates
  it from the light. Leave bent battle wipes, clipped apertures, translucent
  messages and other unrecognized overlays in the original screen rectangle.
  This detector runs only on 240 by 160 overlays. Normal 2D and Painted Light
  have no new lighting code.
- Keep a shared-map visitor on the same path when a new report changes facing
  mid-step. The GB, GBC and GBA renderers use the original movement timing.
- Pass the DS guest heading through the Android and native boundaries. Walk one
  axis at a time, use the shortest turn, and reset on large jumps and new maps.
  This applies to the existing melonDS field guest. DSperate remains unchanged.
- Preview the existing room policy in the multiplayer menu. Closed rooms disable
  trade and battle rows. Shared Map and Co-op remain selectable. Existing checks
  on launch, mixed games, link recovery and saving still apply.
- Exercise Windows socket shutdown one direction at a time and simulate save
  replacement through the production helper in the save test. Both fixes affect
  fixtures only. No user saves, networking formats or app settings are migrated.

## Check the source and tests

Run from this directory with Python 3.10+, Git, Zig and a matching QA source tree.

~~~sh
python prepare.py /path/to/qa28 --overlay /path/to/new-overlay
python test_partner_motion.py /path/to/new-overlay
c++ -std=c++17 -O2 -I /path/to/new-overlay/app/src/main/cpp/scene3d \
  /path/to/new-overlay/app/src/main/cpp/test/field_light_test.cpp -o field_light_test
./field_light_test
~~~

Without the overlay option, preparation does a dry run. The command never writes
to the input project. The overlay contains only the changed files. Review and
merge it into a separate matching Android source tree for a full build. Rebuild
both Kotlin and native code together because pkNdsGuest now takes six integers.
Keep the normal Android application and its data separate from the QA package.

The menu test covers 26 policy inputs and synthetic DS headers. It cannot verify
two physical peers. See the [development dashboard](../../scenery-dashboard/index.html#fieldMultiplayer)
and the QA results beside this file for current checks and limits.

## Verification and handoff

The full Gradle daemon stopped during the shared Kotlin build. The local ARM64
candidate therefore uses an incremental build with the QA 27 resources, manifest,
external DEX files, and unchanged compiled classes. The changed app and shared
classes were compiled together with their callers. The native library was
relinked with the Android NDK. D8 9.1.57 compiled the application and shared
classes without the metadata warnings from the older bundled D8.
Both signed ARM64 builds ran on two AYN Thors under the existing QA package.
Installing one updates that package. Neither build is a production release.
The follow-up changed only the native library and retained all 236 JNI exports.
The signature, QA identity, alignment and 332 other APK entries were checked.

### December 27, 2026 device testing

- Both builds matched 26 multiplayer menu policies across the two devices.
  The retest checked 13 on each. It compared each game's name and the four
  multiplayer action rows with the first build's captures.
- In FireRed, one device hosted Shared Map and the other hosted Co-op.
  Both moved, switched views while connected, crossed a doorway and disconnected.
  The retest averaged 59.69 fps on each device over 153 samples per device.
  The different outdoor tints aligned with the two local Day and Night settings.
- On Thor 1 in Emerald Seaglass and Modern Emerald, walking worked but speaking
  to the Dewford Gym guide displaced the light in both 3D and 4D. On the new
  build the guide conversation resumed with the light on the player. The
  message still covers the lower body in 4D. Movement after closing it worked.
- All 267 pre-existing QA save and state files retained their original hashes.
  New QA-only saves, backups and suspend files are counted separately.
  Device identifiers, saves, ROMs and screenshots stay outside version control.

The movement rerun passed 384 classic and 1,025 DS paths. The detector suite
grew from 22 to 36 cases. PC replays at 512 by 288 retained the bottom 84 rows
of every dialogue comparison and the full frame of the eight no-message
controls. Earlier JVM and replay totals remain attached to the first build.
No battery-life or extended stability claims follow from these runs.

The [results file](results.json) lists each JVM suite, menu expectation, native
check counts, QA package digest and skipped case. Rerunning a suite does not
increase the total. Run the following after updating evidence.

~~~sh
python update_dashboard.py
python update_dashboard.py --check
~~~

Opening the dashboard from disk also shows pairs of private screenshots when
available under its ignored captures/field-multiplayer folder. The naming
pattern is Seaglass-3D-Before.png. The supported labels are Seaglass and
Modern-Emerald, 3D and 4D, and Before and After. No captures are required.

For local Thor dialogue pairs, prefix each image name with Thor-.
For example, Thor-Seaglass-3D-Before.png pairs with Thor-Seaglass-3D-After.png.

Next, run a clean integration build, use disposable pairs to test other games,
and compare lighting with matched settings. Live trades, linked battles and
shared story changes remain unverified.

## GBA camera regression checks

Run the local scene runner with its application checks enabled on an existing
town fixture. Use a 512 by 288 viewport and the appropriate game configuration.
The checked-in results used the PC WARP renderer. Use the following script.

~~~text
mode 3
keys 35 0
shot warm
keys 15 0
shot top
hash
mode 4
keys 35 0
shot angled
hash
mode 3
keys 30 0
shot back
hash
~~~

Keep each log as out.log in a private folder named for the profile. Run
`python check_camera.py FOLDER ...` to classify the captures. A fallback
records that the scene renderer did not draw. It says nothing about how
the older renderer looks on Android. Check camera angles and player visibility
in the images before updating townCamera. Run
`python -m unittest test_camera` and regenerate the dashboard.

Additional live sessions store modes and any limitation on each device.
Leave modes empty for an untested device. Keep link and camera results separate.

The first draw is named warm in the script. A town scene with zero figures
on that draw now fails. Use --allow-empty-first only to read historical logs.
The first-draw candidate also ran the sequence below in a fresh process.
Check that all three shots include the player, that the empty draw reports
zero bound objects and that the scene returns after GL reinitialization.

~~~text
mode 4
keys 35 0
shot initial
hash
glinit
keys 15 0
shot recovered
hash
mode 3
keys 35 0
shot overhead
hash
~~~

The new APK has a separate digest under startupRetest. The earlier device
sessions still refer to their original builds. Native hashes refer to game
output and emulator state. Rendered PC images can vary with frame timing.

## Two-device reports

Run the following checks with a completed local report and the two
corresponding frame-rate logs. Keep all input logs private.

~~~sh
python check_thor.py summary.log first.log second.log
python -m unittest test_camera test_thor
~~~

The checker recomputes frame-rate statistics and verifies that both file
groups have an integrity report for each device. It preserves reported
underruns and fatal entries. Only the aggregates belong in results.json.
Verify the file hashes and inspect gameplay separately before recording
a live session. The checker cannot establish connectivity or camera behavior.

For sessions with preflight manifests, append
`--baselines first.json second.json` to the checker command. Each private
manifest contains two objects, `private` and `external`, mapping paths to
hashes. The checker compares each reported file count with its own baseline,
excluding mutable `shared_prefs/` settings. It does not read device files
or compare their hashes. Keep both manifests local.

## Thor aspect checks

Use Pillow 9.1 or later and three private, uncropped 1920 × 1080 top-screen
captures. Keep the player stationary in a textured, well-lit GBA field with
the same graphics mode, zoom and camera. Run the following from this folder.

~~~sh
python check_aspect.py original.png stretch.png expand.png
python -m unittest test_aspect
~~~

The checker compares the center of each wide frame with both the Original
frame and its horizontally resized field. It checks that both side bars
fill in. Each wide side band must also show horizontal variation to rule
out flat or repeated edge columns. Mean absolute errors are measured per RGB channel on a 0–255 scale.
An expected match must score at most 12 and beat the alternative by at least
5. These thresholds are screening heuristics. Moving scenery, dark interiors
and broad flat areas can give inconclusive results. Inspect the edges for
clipping or incorrect tiles separately. Keep captures out of Git.

## PC movement controls

Run the first-draw s3run build twice per GBA town fixture, with identical
game, CRC, state and input commands. Use separate working folders under
a private root, named PROFILE/native and PROFILE/scene. Save the output
of the first command below as UTF-8 script.txt in each folder. Write both
output streams to out.log and retain the captures in the same folder.

~~~sh
python check_movement.py
python check_movement.py PRIVATE_ROOT
python -m unittest test_movement
~~~

Start with S3 and PKS3 overrides unset. Both runs use S3_W=512, S3_DEVICE=warp,
S3_SHADOW=0 and S3_AA=0. Set S3_OFF=1 only for native and S3_APP=1 only
for scene. Supply S3_DERIVED for Better Emerald 2 and Fakemon in both runs.
Check that every process exits successfully. Keep fixtures and raw outputs
private. The second command prints only per-profile counts.

Each run advances 240 frames including one frame for each mode command.
Eight checkpoints compare the native game output and position during
movement. For profiles with a fallback, the three native captures are
also compared byte for byte. This test does not measure Android performance
or exercise the Android 2D+ filters.

## Game Boy replay checks

Use a private GB-capable PC runner. The GBA shot writer assumes 240 × 160
and must not be used for Game Boy buffers. The December 27 run used the
first-draw PC sources with a local s3run adapter. The adapter checks state
load success, records 160 × 144 native frames and uses the 256 × 144
viewport at x = −48 and y = 0. Each input starts with a fresh process and
no battery save. Use the same ROM, fixed clock and starting state across
all three configurations. Disable the GBA GL renderer throughout.

| Folder | PC environment in addition to S3_OFF=1 |
| --- | --- |
| native | Leave S3_WIDE and S3_FLAT unset |
| flat | S3_WIDE=1 and S3_FLAT=1 |
| voxel | S3_WIDE=1 with S3_FLAT unset |

The checker reads ROOT/PROFILE for towns and ROOT/indoor/PROFILE for rooms.
Each contains the three folders above with script.txt from check_gb.SCRIPT,
out.log and view0 through view7 captures. Use .gbraw for native pixels and
.expanded for the two wide outputs, four bytes per pixel in RGBX order.
Log each shot with its native dimensions, wide dimensions and scene number
before the standard hash line. Check process exit codes separately.

~~~sh
python check_gb.py PRIVATE_ROOT
python -m unittest test_gb
~~~

Keep the local runner, inputs and captures private. A nonuniform output
that differs from flat Expand only shows that rendering changed. Inspect
the images separately for appearance. The GB host does not supply reliable
partner coordinates, so the checker makes no position or network claim.

## DS camera checks on Windows

These are separate DS30 desktop checks. They use the PC nds_dump runner
with JIT and hardware ANGLE. Do not use an existing save. The runner writes
to the supplied save path, so each process needs its own disposable blank
copy and its own working directory. Keep all screen captures, memory dumps,
logs, local game material and executables private.

For each fixture in check_ds.PROFILES, create TAG-FIXTURE folders beneath
PRIVATE_ROOT. The tags are clean1, clean2, ctrl, hw, direct3 and direct4.
Supply the same starting fixture as start.st. Write check_ds.commands(TAG)
to script.txt and create the numbered dump directories referenced by that
script. Feed the script to the runner on stdin and capture both streams
to out.log. Check every exit code before running the verifier.

~~~sh
python check_ds.py PRIVATE_ROOT
python -m unittest test_ds
~~~

The two clean runs compare independent native starts. The ctrl run
repeats the native load twice within a single process. The hw run
switches to the GPU after loading for each camera. The direct runs start
a separate process for each camera and activate the GPU before loading.
All comparisons use 24 frames per sample and scene strength 2.

The verifier counts differing bytes in main RAM, shared RAM, DTCM and
ITCM. Differences are observations requiring investigation. They do not
establish save corruption or a gameplay change. GPU activation times
come from the hw log and include PC initialization costs. They do not
measure Android frame rate or handheld startup latency.

## Return from DS 3D and 4D to Normal 2D

The DS camera patch retains the native fixed-point offset from the target
when the field camera takes over. It restores that offset only when the
camera still has the last position the renderer placed, relative to its
target. A different camera, a scripted detour or a change in angles or
distance invalidates the cached value. If no valid offset remains, the
existing camera reconstruction still applies.

Use the same PC fixture folders, tooling and save isolation described above.
Each additional process uses check_ds_return.sequence(TAG). Run cpu3 with
software only. Run nocam3 with the original PC build and DS_NO_CAMERA=1,
recording that setting in control.txt. Use restore3 and restore4 on the
original build, then fixA3 and fixA4 on the patched runner. Keep the
camera enabled for these four runs. Store the patched executable locally
at PRIVATE_ROOT/fix1/nds_dump.exe. Run the following after all jobs exit
successfully.

~~~sh
python check_ds_return.py PRIVATE_ROOT
python -m unittest test_ds test_ds_return
~~~

The comparison checks active images against the original direct starts,
counts memory differences at 1, 30 and 120 frames after returning to software
and compares both screens at frames 30 and 120. Matching images do not
establish memory equivalence. Repeat on hardware before promoting the APK.

## DS camera return after movement

Use the same three DS fixtures with the patched PC runner. Run a fresh
process for each mode in walk2-FIXTURE, walk3-FIXTURE and walk4-FIXTURE.
Use check_ds_walk.movement(FIXTURE, MODE) to generate the commands, with
MODE set to the string "2", "3" or "4". Store the same blank save and state
copies as for the stationary checks, plus the command script and output log.
The clean1 and fixA captures from those checks serve as reference frames.

~~~sh
python check_ds_walk.py PRIVATE_ROOT
python -m unittest test_ds_walk
~~~

In town the player walks left. In Platinum's bedroom the player moves down.
The runner holds the direction for 24 frames, releases for one and waits
another 23 before capturing the active view. After switching back, compare
both screens with the moving software control at 30 and 120 frames. Compare
memory separately after 1, 30 and 120 frames. Review the images to confirm
movement because animation alone can also change a screenshot.

For the longer HeartGold and SoulSilver town check, repeat in fresh
trail2-FIXTURE, trail3-FIXTURE and trail4-FIXTURE directories with
check_ds_walk.TRAIL appended to the movement commands. Call
check_walk(root, fixture, extended=True) with a pathlib.Path root.
Compare the initial measurements with the short run before recording
the additional four image comparisons and final memory difference.
Each leg lasts 120 frames including 96 frames of directional input.
A match at frame 600 does not rule out earlier discrepancies.

## Disposable QA saves

Only a debuggable com.pokedaisy.app.qa898 build routes a trial copy named
QA-trial<token>.gba (or gb, gbc, nds) into its own directory. Use a fresh
6–32 character lowercase alphanumeric token per run. Check first that the
ROM name and both trial directories are absent. Never repurpose ordinary
save folders. The ROM contents and the CRC used to choose the profile stay
unchanged. Trial battery files live under files/qa-trials/trial<token>/saves
and trial states under external files/qa-trials/trial<token>/states/<crc>.
This isolates gameplay saves and resume files. Preferences and the game
library are still shared within the QA package.

The manifest now needs the matching PokeDaisyActivity.kt and SavesLocation.kt
in addition to the earlier base files. Test the compiled pre-D8 app classes
with Python and a JDK using the command below.

~~~sh
python check_trial_storage.py app.jar kotlin-stdlib.jar --jdk-bin /path/to/jdk/bin
~~~

## December 27 field checks

The Shared Map launch request now waits for a fresh recognized sample and
opens once, even if the player stands still on resume. AdventureLaunchTest
covers deferred, cancelled and restored requests. The device comparison uses
independent disposable progress for each build and profile. Only completed
two-device sessions count toward the live profile total. Compare positions
after movement settles, since reports can arrive between the two captures.

The standard 3D outdoor renderer adds a translucent pass for hidden partner
pixels before drawing the visible guest. It skips indoor, cave, reflection,
tall grass and sculpted views. For the PC regression use guest_visibility.txt
with the same Crystal town fixture and identical runner settings on both
builds. Store raw readbacks, input script and logs outside the repository.

~~~sh
python check_guest_visibility.py /private/control /private/proposed
python -m unittest discover
python update_dashboard.py --check
~~~

The manifest also requires the matching LanLinkAdventure.kt and renderer
inputs. Trial builds share the QA ID. Avoid downgrading to a build without
trial isolation while disposable game copies are present.

## Native cable follow-up

Use fresh test identities for each paired run. Rocket and Fakemon used
three-member synthetic teams. Check both saved second-slot identities
against the opposite input and verify all four unselected members.
For Odyssey and Better Than Better Emerald 2, use separate save decoders.
The party counts in section one begin at byte 52 and byte 564 respectively
for the tested fixtures. Check slot checksums before comparing records.
Treat a forfeit separately from a match with a confirmed winner.
The latest shadow edge change was replayed on PC after the device build.

## December 28 cable and graphics follow-up

### Odyssey 4.1.1 native Trade · December 28

QA fd7900dcdaaf supports two ways to trade. Each device needs the
matching Odyssey 4.1.1 and US FireRed v1.0 in its library.

- On one device, open LINK PLAY from Odyssey, choose Add a Game, then
  Same as Game 1 (separate save). Both trainers need their own progress
  to the Trade Center. Start Link and switch players with L2 or R2.
- On two devices, select Multiplayer → Trade on both and pair.

Use the Trade Center on both games. The new Shared Map invitation opens the Trade lobby.
Pair again there. Use Battle for Colosseum. The local repair applies to exactly
two matching Odyssey slots. Mixed and larger groups are unverified.

Both Thors completed a local exchange, with trainer order reversed on
the second device. One exchange between Thors also passed. All six test
saves advanced from 1 to 3, exchanged the first party members and kept
the second members. Both temporary file paths were clear after exit.
All 1,004 protected files matched after restoration. Eight Kotlin tests
cover version matching, roster changes, peer selection and invalid input.

The original Trade Center restarted the guest and froze the host in nine
PC trials. Restoring the first damaged region alone still left a communication
failure. The working candidate reads three regions from each player's own
matching FireRed file. It checks both full input hashes and the result before
opening the temporary file in the cable cache. On the two-device route, both peers must advertise
the repaired identity. Save selection still uses the original Odyssey file.

Two PC runs with different timing and one two-Thor exchange passed with
isolated Plusle and Minun parties. Compare first-slot identities across
trainers and second-slot identities against the same trainer after exit.
Each counter advanced from 1 to 3. Missing and mismatched base files and an
existing output were rejected on PC. The earlier ec258c711d47 build covered two-device trading only.
The current build removes its generic unknown-version hint on repaired
sessions. No game data is included in the patch.

Earlier regression controls on b0ce8f6f8c40 stopped mixed Odyssey Battle
and Modern Emerald Trade with either host. A same-game Modern Emerald
trade passed. Both Library shortcuts open LinkActivity directly, which
is why the local repair checks its own roster before save preparation.

### Starting two local games

Start Link requires at least two slots. In QA 766d9564e223, select Add a Game
and choose Same as Game 1 (separate save). The picker uses the exact first
file even when multiple games share its display name. If it is no longer
listed, the shortcut is omitted. The second player uses a separate save.
For two handhelds with their own saves, choose Multiplayer instead.

On December 28 both Thors booted two local instances each of Odyssey and
Modern Emerald, one title at a time. Both screens showed gameplay intros or
titles. All four launches returned to the Library. The Modern Emerald name
truncated the save suffix on the second row. In QA 940e478885db both
Thors displayed Save 2 before the shortened title. Both disposable saves
remained unchanged and all 990 protected files matched after restoration.
Only the label changed in this build. These checks cover startup
and exit only. Five Kotlin tests include hash, roster and file selection.

Modern Emerald reached the cable desk after the rival battle, Pokedex
pickup and welcome sequence. The minimum requirements are unknown.
Two PC exchanges and two Thor exchanges preserved both second slots.
Both platforms completed a single battle and retained all four identities.
Lazarus used an innkeeper in all ten surveyed Centers. The read-only PC
check compared all direct references to the three legacy clerk scripts
with the NPC records on all 682 indexed maps. All 51 references were NPC
records on 17 maps outside the 125-map component connected to the starting
town by conventional warps and map connections. Each underlying service
entry point had one direct reference, from its corresponding clerk script.
This narrows the search for a cable desk. It cannot rule out scripted
travel, indirect calls or custom services later in the story. Native
trades and battles remain untested.

Both devices ran the graphics build in both towns. FPS samples span
menus and movement. They measure session pacing, not GPU throughput.

### Tilted-ground comparison

The PC control applies the same test-only shear to both world vertex shaders
after placement and before projection. Raise z by half the x distance from
the player and subtract half the original normal z from normal x before
normalizing. Leave character geometry unchanged. This moves vertices as
well as normals, unlike the earlier constant-normal test. Use the standard
paired replay layout for Modern Emerald, Lazarus and Crystal, with the
guest sequence for Crystal. Run `check_penumbra.audit_tilt(root)` on the
private capture directory. The comparison rejects missing effects, unexpected
darkening and shifts larger than five channel levels. Never ship the test shear.

### Camera29 on December 28

Commit 42a58c6 enables angled rendering for ten additional GBA revisions in
4D Mode. Standard 3D keeps its existing route. Town replays compared four
gameplay checksums and two standard 3D frame captures per game across 17
profiles. The map sweeps used the PC software renderer and cover 9,560 map
entries including inherited areas that may be unreachable in normal play.
See [the regression probes](qa29/README.md) and [results](camera29.json).
Run python update_dashboard.py after changes, then use its --check option.

Two paired PC trainers completed the Seaglass trade. Unbound directed both
to Unbound Cloud at its Cable Club. The Dragon's Den audit found 17 inherited
lobbies outside the 634-map connected area. No trade desk appeared on the
164-map Lazarus survey, including 14 Centers. Story-dependent access is
still unknown for both games.

### Camera29 paired qualification

Both Thors ran the isolated QA package with native camera revision 42a58c6
and Companion 418eaaf1 as the base. The installed classes passed ProfileProbe
and a separate suite of 97 story and partner battle tests on each device.
The first suite package lacked TagToy and TagToyRules. Including the test
helpers resolved all 27 class-loading failures. No production code changed
for that rerun.

In-game trades completed in Seaglass and between HeartGold and SoulSilver.
For the DS retry, SoulSilver initiated the conversation. A Potion and an
Antidote distinguished the first slots. The complete 136-byte boxed records
traded places while the two second-slot records stayed unchanged. Both
general save blocks passed CRC checks. Allow time for the black transition
before checking the save. The first conversation initiated from HeartGold
timed out, so reliable connection setup remains open.

Use the current dashboard panel for the 17 paired views and 13 Co-op launches.
These checks leave live story catch-up, long campaign difficulty and Platinum
trades open. Both devices returned to Companion QA after testing.
