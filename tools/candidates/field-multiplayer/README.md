# PokeDaisy field views and multiplayer

This review series targets the local QA 28 development tree with the 4D renderer and
multiplayer recovery changes. The main Android patch series in this branch ends at
0904 and lacks those prerequisites. This series is kept separate from automatic
builds. The manifest identifies each input and result by its SHA-256 with LF
line endings. Null denotes a new file.

## Changes

- Anchor round darkness masks to the projected player in 3D and 4D. Keep dialogue,
  battle wipes, clipped holes and other overlays in the original screen rectangle.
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
The artifact uses the existing QA identifier and QA certificate. It would update
that same QA package if installed. It was never deployed by this run.

The native checks exercised 384 classic and 1,025 DS movement paths, with
additional checks for turns, adjacent maps, invalidation, reconnection and
teleports. The 22 lighting checks include dialogue, unusual aspect ratios and
battle transition controls. PC comparisons used the software renderer at
512 by 288. The graphics runner excluded tag battles. The control game used a
fixed time step. These checks do not establish frame rate or battery impact
on a handheld.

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

Next, perform a clean integration build, test Shared Map and disconnects between
two QA devices, and inspect mixed dialogue overlays in dark rooms. Keep the
existing production app and player data separate.
