# Sunlit fields and local Wi-Fi

Patch 0879 follows 0878. This is a development preview with desktop evidence.
The current release and its approvals stay separate.

## What to compare

Use the same saved position, time, zoom, input and output size for each run.
Record a native 2D control, the previous 3D build and the candidate. Compare the
closest public scenes where exact viewpoints differ. Keep unsupported comparisons
open. Use the pinned [Dramatic Shape](https://github.com/scottcandy34/DramaticShapeVoxelMod-latest)
and [Gen1Recomp](https://github.com/bryanthaboi/gen1recomp) references from the
scenery pipeline. Compare Voxel Diorama, PotatoVoxel and FireRed 3DS on equivalent
areas when captures are available. Record project version, platform, source
rights, date and camera differences before a public comparison. The changes in
this patch use original geometry and the existing renderer. No external game
assets, generated packs, releases or ROMs are bundled.

| Scene | What a reviewer should inspect | Current evidence |
| --- | --- | --- |
| FireRed, Pallet Town | Canopy silhouettes, readable grass, bank depth, roof detail and stable edges under motion | Matched desktop replays, fixed time, 480 × 270 |
| Red, Pallet Town | Native door location, window recess, roof clearance, guest scale and shadow direction | Matched desktop replays, fixed time, 256 × 144 |
| Red, Route 12 | Deck continuity, posts, under-deck depth, reflections and gameplay cues | New matched comparison pending |
| Forest walk | Snag-free motion, flower and grass response, foreground occlusion, seasonal boundaries | Handheld walk pending |
| Battles | Silhouette, attack readability, staging, text and motion | No new battle art approval |
| Johto and the remaining profiles | Regional identity, scripted climate, original controls and safe fallbacks | No library-wide approval for 0879 |

## Renderer

The ground shadow sweep recovers visible height from the projected depth buffer
and uses two short light gradients. It runs before actors and only darkens
low ground. The pass does not replace geometric occlusion. Keep the field-only
and native-weather tests in place. The general outdoor GBA tree path animates
connected branch rings in world coordinates. Specialized source overrides retain
their own models. The detailed Pallet water, grass and trail materials require the
matching map, layout and tilesets. Keep the source checks when adding profiles.
Gen 1 Pallet checks block signatures before attaching the porch and lab trim.

Build by replaying the entire numbered patch series on the pinned upstream with
LF endings and running the normal generators. Run the existing projection,
solid, climate and Celadon checks against the resulting native headers.
`test_voxel_solid.c` includes guest interpolation, disconnect and shadow controls.
Inspect the original and projected view at the same position. Retain early
failures. A difference between two frames demonstrates change only. A real
walk and recorded frame times are needed for animation and smoothness.

### Repeat the image checks

Run `python tools/scenery_verify_field_study.py PATH/plan.json --report PATH/results.json`
on local frames. The plan is a JSON list of scenes with `name`, `size` (width and height),
`frames` (role to relative image path), and a list of `checks`. Each check names two
frame roles and a minimum changed-pixel count. Set maximum to zero for exact
controls. An optional region limits the comparison. Use `within` to contain a
guest silhouette or `contrast` to compare mean luminance against a second crop.
Rectangles use left, top, right, bottom pixel coordinates with exclusive upper
bounds. Keep the manifest, measurements and captures in the private review folder.

## Two-player preview

For Wi-Fi Adventure, two people on the same private IPv4 network open the same
game version, go to Companion Settings, select Gameplay and choose Wi-Fi
Adventure. One hosts and one joins. Compare the connection codes on both
devices before accepting. Keep two independent, disposable profiles for QA.

* The field tracker uses fresh map reports. In supported 3D field views the
  GBA and Game Boy renderers can draw a non-interactive guest. Missing, stale,
  same-tile and off-map positions must leave the field unchanged. DS world
  projection remains open.
* Both players may consent to a shared journal. Verified Gen 3 profiles can
  retain mutually confirmed milestones on that device. Other sessions are
  temporary. Neither player's story flags, party or bag are copied.
* A guest can suggest a move in an eligible trainer battle. The host confirms
  the suggestion before input. This does not provide two allied parties.
* Lead sparring is opt-in, with normalized HP and simplified rules. It carries
  no rewards. Full native battles need a working in-game link mode.
* The separate GBA Wi-Fi option in Link Play runs two temporary game copies
  on the host and sends guest video and controls over Wi-Fi. It needs hardware
  controls and compatible link facilities. Trades and progress are discarded.

Verify pairing refusal, incompatible ROMs, dropped connections, room changes,
doors, a fence crossing, trainer prompts, battle exits and reconnects with both
host roles. Test Keystore-backed persistence on hardware. Review private stills
and motion independently. Preserve the signed-build Thor release gate across
all 25 profiles. No multiplayer feature is yet qualified on hardware.
