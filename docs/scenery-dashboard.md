# Pokédaisy progress dashboard

From the workspace root, run:

```powershell
python work/pokedaisy-build/tools/scenery_dashboard.py --port 17465
```

Open [the local dashboard](http://127.0.0.1:17465/). It refreshes every five
seconds while open. Use the search box and status filter to find a game.
Expand a cartridge to inspect its asset families, release checks, and
hash-checked scene reviews. A scene review covers only its named fixture and
build, including any recorded hold.

The dashboard reads the live ledger and checkpoint from
`work/scenery-completion`. It follows the existing batch planner for the queue.
The Thor counts use the release gate for the recorded exact candidate. The HD
scenery and HD Pokémon counts show the historical representative milestones.
Each metric shows its denominator. A documented absence is excluded from the
applicable asset denominator.

The dashboard also shows exact-build scoped sample passes separately from
complete asset coverage. It checks the independent review file hash and exact
APK identity before counting a sample. The overall percentage is a planning
estimate weighted 10% for representative HD evidence, 50% for selected asset
samples, 30% for per-profile Thor qualification, and 10% for publication.
Remaining hours are a rough range based on 0.75–1.5 hours per remaining sample
and 2–4 hours per unqualified profile. New defects can increase that range.

Record a batch and CI state with the existing checkpoint helper:

```powershell
python work/scenery-completion/checkpoint_current_android.py --owner root --active-batch "GBA grass source inventory" --next "Review exact grass fixtures" --ci-run 46487672712 --ci-status Running
```

Use `--snapshot` on the dashboard command for one machine-readable view. Use
`python work/pokedaisy-build/tools/test_scenery_dashboard.py` from the workspace
root to verify refresh, bad records, and stale APK receipt handling with
disposable files. The dashboard binds to this computer and uses the existing
release artifacts without serving them.

## Android 0898 development checks, 2026-12-21

Open **Android compatibility and replay checks** in the existing dashboard.
For a separate worktree set the POKEDAISY_COMPLETION environment variable to
the absolute scenery-completion directory before launching the server.
Run `python tools/android_matrix.py PATH_TO_PATCHED_ANDROID` to refresh the
declared feature tables and graphics profiles. Keep the evidence fields in
`tools/scenery-dashboard/android.json` tied to the tested revision. Clear
replayed and timings before recording a new candidate.

### Changes

- 4f95b07e integrates rounded field and battle details, shared weather and the
  FireRed joint badge pilot. Both partners need field6.
- 7675690b adds per-row mist weights, directional depth shadows and lighter
  shading on sculpted surfaces. The selector now says 4D Mode and keeps the
  existing saved preference keys.
- 522aee8b adds standalone C checks. Compile tools/check_field_lighting.c
  with the patched app/src/main/cpp include directory and PK_SCULPT_TEST
  set to 0 and 1. Run the calendar and battle checks with it set to 1.

### Verification scope

Comparison with the preceding local 3D lighting build covered 3,800 original
frames and 1,680 additional leftward movement frames. Gameplay traces matched.
The original 2D controls and standard 3D output matched. The 4D lighting
changed as intended. Yellow, Crystal and FireRed each had 920 frame
comparisons. Red, Blue, Gold and Silver each had 680. Only corresponding
English profiles were exercised. Thumbnails of outdoor scenes were inspected
for obvious new clipping. No game images or saved states are distributed.

The leftward timing sample was taken during compilation. GB values are mean
host times and FireRed values are medians. Variation includes slowdowns.
Do not extrapolate to device performance. Confirm dense foliage, doorway
occlusion, battle motion, mode switching, DS scenes, paired trainer saves and
reconnection on hardware. The 28% figure measures host profile coverage only.
The separately tracked release qualification remains unchanged.

## Isolated Thor QA build, 2026-12-21

Apply the optional overlay only in a fresh copy of the Android source through
0898. Keep it outside the normal ordered patch series. From that copy run
`git -c core.autocrlf=false apply /path/to/tools/qa898-isolated.patch`,
then Gradle 8.10.2 with JDK 17 and `:app:assembleDev`. Use the file under
`app/build/outputs/apk/dev/`. Verify the signature, label, permissions and
package before use. Local development signatures and hashes can differ.

The launcher is **PokeDaisy QA 0898** and the package is
`com.pokedaisy.app.qa898`. It has private saves, a separate provider,
no shared-storage permissions, no co-op link handler and no external
game launch entry point. Use imported copies for testing. Do not uninstall,
replace or clear the standard app. Wait until both devices have finished
transferring files and updating paths before running device tests.

### PC coverage

With Python, pyelftools and Unicorn installed, run
`python tools/check_arm64_profiles.py path/to/app-dev.apk`.
The check runs the ARM64 selector in memory, supplies the Android logging
stub, verifies acceptance, rejection and reset, and reports native feature
lookups. Static lookups omit derived address registrations and DS rendering.
The 25 registered profiles passed on both APKs. The packaged QA APK and
the earlier renderer build have separate hashes in android.json.

The additional 2,520 frame comparisons cover Ash Gray, Gaia, Odyssey,
FireRed & LeafGreen+, Radical, LeafGreen and Dragon's Den. Each ran 120
frames in each mode. Native gameplay traces matched. The four RR cases
did not activate the camera lens. The LR cases compare the 2D control and
both enhanced paths with identical input. Timings are individual host
samples. They do not establish handheld performance.

The dashboard reads the Android results without private ledger modules.
Full release qualification still requires the original private evidence
and verification tools. Set POKEDAISY_QA_RECEIPT to an optional local JSON
file with stage and sha256 fields for the device status. The dashboard
shows the status only if its hash matches the QA build. Never include
device serials, saves or private paths in the checked-in matrix.

### Additional configuration and DS checks

For a local Fakemon FireRed v2.0 ROM (5e704d77), use Java 17 with the shared
debug Kotlin classes and Kotlin standard library on the classpath to run
`tools/CheckDerived.java` with the ROM path. Redirect stdout to a private
text file and supply that file as the second argument to
`tools/check_arm64_profiles.py` after the QA APK. The ROM-derived row
enabled Wide and field lookups. The initial replay without that row failed
during setup. Gameplay remains unverified.

The registered HeartGold and SoulSilver revisions each ran 1,110 frames
in New Bark on the earlier PC renderer ds-new-bark-flowers-f06bc94.
Native and 2x captures were inspected and disposable saves remained
unchanged. The isolated APK selector recognized both registered CRCs and
rejected the distinct US CRCs ffd28f00 and ebb387e7. Those host runs are
excluded from the 8,000 comparisons because the Android GL wrapper differs.

## QA 0900 · 2026-12-22 · 063ceda

Apply the numbered patches through 0900. For a disposable QA build only, apply tools/qa898-isolated.patch followed by tools/qa900-import-only.patch in the Android source root. The QA app keeps its separate package ID. Install only when that package is absent.

With JAVA_HOME and GRADLE_USER_HOME pointing to the build environment, run python tools/check_ds_scale.py <android-root>. The pre-0899 harness lost the 1 to 2 transition. The patched selector passed 16 cases. With Unicorn and pyelftools installed, run python tools/check_arm64_lighting.py <apk> <matching-unstripped-library>. Both builds matched the reference across 849,888 pixels. Output writes fell from 1,530,024 to 726,060 bytes. This measures synthetic buffer traffic only.

The 0900 APK passed 25 selector checks. Keep 0898 replay evidence separate until new gameplay captures are available. Thor validation is pending both transfers.

## QA 0901 · 2026-12-22

Renderer aff7793 and PC runner 864b9a5. The 0901 diagonal lighting taps require an unbroken contact between samples. The signed ARM64 APK passed the 25 selector checks, 48 lighting cases and 300 synthetic profile transitions. The 48-case suite wrote 727,244 output bytes compared with 726,060 on 0900. These are synthetic memory writes. Hardware timings remain open.

Build the isolated variant with the numbered series through 0901 followed by tools/qa898-isolated.patch and tools/qa900-import-only.patch. The second overlay now supplies the QA 0901 launcher label. Check the matching unstripped ELF with check_arm64_lighting.py, then repeat with --all-profiles. For comparison against 0900, use --legacy-0900.

### Portable routes

Use a separate host build of the same patched sources. The runner uses mGBA, disables save files and samples the native and expanded frame buffers every 15 frames. The fixed calendar and effects clock are for repeatability. Do not benchmark this target. Example for GCC or Clang with CMake and Ninja in a configured environment

```sh
cmake -S tools/pc-route -B build/pc-route -G Ninja -DCMAKE_BUILD_TYPE=Release -DANDROID_SOURCE=/absolute/path/to/patched/android
cmake --build build/pc-route --target route route4
python tools/run_pc_route.py build/pc-route/route build/pc-route/route4 /private/game.gba
```

Fakemon also takes --derived with its private two-line CheckDerived output. The runner rejects unregistered CRCs. A visual difference is evidence the render paths diverged, with no automatic judgment of artistic quality.

The final run compared 21,160 native frame fingerprints across 14 games. All matched across modes. A previous run showed seven mismatches in the Fakemon intro. After pinning both clocks, two runs of Fakemon, FireRed and Unbound produced byte-identical trace files for each mode. The clock change is confined to tests. Captures from the exploratory routes were reviewed locally. Full visual, battle, multiplayer and save testing remains open.

HeartGold and SoulSilver each ran 1,110 frames twice in the PC nds_dump interpreter, with Expand off and on. The first and last native screenshots matched within each pair. Both produced wide frames. These checks exclude Android GPU scaling and DS gameplay progression.

The Android table marks missing inputs per game. A different hack revision cannot establish a result for a registered CRC. Preserve the older 0898 evidence separately from current checks. Keep game files, screenshots, save data and derived rows private.

## QA 0902 · 2026-12-22

PC route changes 05ad25b and shadow cache 4f40be1. Build the isolated APK using the numbered patches through 0902, followed by tools/qa898-isolated.patch and tools/qa900-import-only.patch. The latter sets the QA 0902 label. Only install into an unused QA package after transfers finish.

The PC binaries now compile the field camera and actor overlay, configure the GBA field table and exercise the miniature export used by Android. Rebuild both route binaries together. The runner accepts a raw game or a ZIP with one matching cartridge. It reads the selected entry in memory. Fourteen titles produced 21,560 aligned native checkpoints. All 42 CSV traces were identical before and after caching with this updated runner. Compare camera and actor counters separately from output differences. Zero means no activation was observed on that route. This run recorded 456 projected camera frames per mode across seven titles. All 14 exercised 4D actor export. Only 11 exercised 3D actor export. DS smoke runs matched the native captures with Expand off and on at frames 120 and 1,110.

The renderer stores 5,160 model-space weights (20,640 bytes) and still calculates live color and visibility. To test, compile tools/check_pc_actors.c together with app/src/main/cpp/pk_miniature.c using the patched C include directory. Pass -DPK_SCULPT_TEST=0, then 1, and compare the fingerprints across builds with the same compiler. Six alternating timed runs on this PC measured 3,000 warmed-up draws per run. Standard mode went from 184.65 to 53.70 microseconds and sculpted mode from 188.50 to 53.30. The test includes 576 pose, mirror and lens combinations in each mode and checks protected pixels. These timings cover a single actor on the PC. Thor frame time, GPU performance, thermal load and battery use are pending.

### Every-frame verification

Rebuild both PC runners and add `--every-frame` to `tools/run_pc_route.py`. Store the summary by profile CRC in `pcChecks.everyFrame`. The dashboard gives it precedence over the older `portable` sample for the same game. For QA 0902 all 323,400 native frame fingerprints agreed across Normal 2D, 3D and 4D Mode on 14 games. This includes the 21,560 sampled checkpoints. The projected camera activated on 6,876 frames per mode in seven games. Changed output shows that the rendering paths differed. Clipping, shadows and occlusion still need visual review.

Run `python tools/check_ds_frames.py PATH_TO_NDS_DUMP PRIVATE_ROM_OR_ZIP` with Pillow installed. This creates disposable blank saves, compares the two native screens with Expand off and on and requires a 352 × 192 expanded frame at every step. HeartGold and SoulSilver matched 1,110 native frame pairs each. Their expanded views changed 156 and 160 times respectively. Store these summaries in `pcChecks.dsFrames`. They cover startup and intro animation only. The two DS checks plus 14 three-mode routes give 16 of 25 profiles with PC runs (64%). This measures profile coverage, not overall feature completion.

## QA 0903 · 2026-12-22

The isolated build now uses patches through 0903 followed by the two QA patches above. Its SHA-256 is `9603af4398f15adf1ce606343accca0c46a476f9c695bb2fa6066e7c55e34f31`. The packaged ARM64 library recognized 25 profiles and passed 48 lighting checks plus 300 synthetic mode checks. The Kotlin scale test passed 16 transitions. The dashboard reports device verification separately, tied to the APK hash.

Change `22a4e8e` uses the existing map checks for Pallet Town in both FireRed and LeafGreen. The exact ROM, terrain, map header, guest and viewport restrictions remain in place. The projected field camera now appeared on eight PC routes, with 7,996 frames per enhanced mode. Across 323,400 checkpoints all native fingerprints agreed. Compared with 0902, only LeafGreen's 1,120 projected frames per enhanced mode changed. Local stills showed the doorway fade in both builds, followed by the projected buildings, tree line and player. The other thirteen titles matched their prior output fingerprints. Both DS startup comparisons repeated the earlier results.

Change `3d1b13c` adds `--check-state` to the portable runner. For each mode this saves an in-memory core state at the end of the route, runs 120 frames, restores the state and repeats the same inputs. Every native pixel matched on all 42 runs (5,040 replayed frames). Battery saves, Android process restarts and cloud saves remain untested. Use both `--every-frame` and `--check-state` for future full runs. Store `restoredPerMode` with the corresponding run. Avoid adding the sampled and every-frame counts together.

The PC suite passed 75 of 76 tests. One private ledger test was skipped. Nine profile revisions still require matching inputs. Full visual review, routes beyond those exercised, multiplayer, battery saves and device performance remain open.

## QA 0904 · 2026-12-22

Patch `485b056` prevents different snapshots taken within one second from overwriting one another. A regression test creates twelve versions at one timestamp with retention set to three. The two-save trade rollback test also passed. Other fixes cover Windows replacement of finished temporary files, linked folder boundaries, delayed frame presentation checks, local profile registration and the translated QA import notice. These file tests use disposable fixtures.

Apply the numbered patches through 0904, then `tools/qa898-isolated.patch` and `tools/qa900-import-only.patch` for the isolated build. The latter includes the launcher label, QA-only translations and a test to keep DS saves in the QA folder. The dev APK SHA-256 is `968c8196903e012650d0decd159d857e87ff306b35bfcc05672134edcc04b706`. Its ARM64 renderer matches 0903 byte for byte. Packaged selector, lighting, synthetic switching, signature and Kotlin DS scale checks passed again. The 0903 route evidence is carried forward without counting it as another replay.

Run Gradle tasks `:app:testDevUnitTest :shared:testDebugUnitTest :app:assembleDev --continue`. After each complete run use `python tools/report_android_unit.py PATH_TO_CHECKOUT` to capture aggregate counts before the next run replaces Gradle's XML. Keep the app, shared and scenery counts in `pcChecks.unitTests`. The report excludes file paths, game data and assertion text. The standard run passed 4,019 app tests, 996 shared tests and 77 scenery tests. There were no failures and 356 skips, including a private Thor ledger test.

A separate shared test run with 35 local files passed 1,103 tests, failed six and skipped 196. This repeats the shared suite. The six failures occurred at collection-size assertions. EXP Share and level caps each checked 9 of 15 required builds. HM access, Pokémon Centers and reusable TMs each checked 21 of 30. Field items checked 13 of 40. Leave the thresholds intact. These regional builds do not count as new dashboard profiles.
