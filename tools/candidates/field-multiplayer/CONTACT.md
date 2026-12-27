## Player and visitor foot contact

An extra pair of world-space anchors shades the floor below walking players
and their network partners. The shader uses the stronger contact at overlap
and reduces it inside a cast shadow. The effect is tied to foot height and
excluded on water, reflected geometry, figures, unlit layers and foliage.
The scene renderer sends these anchors with its ordinary uniforms. No new
draw calls or texture passes are needed. Fallback and DS frames do not use
this shader.

The December 27 PC test used matched Windows ANGLE software GPU runners.
Compile both the baseline and the patched runner, using the same bridge,
except for the scene shader and field renderer. Store paired output under
a private root in PROFILE@direct/{base,proposed} for each supported GBA or
GB scene. Use PROFILE/{base,proposed} for the native GBA fallback. Each pair
must start with identical copies named state.st. Store the exact commands
in script, both output streams in out.log and the raw images in that folder.
Use check_contact.BASE and append check_contact.GUEST for Crystal only.
The Crystal sequence introduces a test partner and then disconnects.

The direct path uses width 512, no multisampling and a 1024 shadow map.
The fallback case uses the app route and compares raw native captures.
Better Than Better Emerald 2 needs its matching derived data. The same
applies to the Fakemon FireRed fallback. Run the audit from this folder.

~~~sh
python check_contact.py /private/runs
python -m unittest test_contact
~~~

The manifest now requires scene3d/pk_scene3d_glsl.h in the Android C++ input.
The test covers fixed game checkpoints, not hardware performance.
