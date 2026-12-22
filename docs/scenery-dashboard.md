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
