# Reusable scenery pipeline

## Visual objective and comparative review

The art direction goal is to surpass the strongest public releases for
readable miniature worlds, motion and material detail at handheld size.
Compare like-for-like scenes and record the renderer, viewpoint and hardware.
A better shadow or a higher resolution alone cannot establish a lead.
Keep the original per-game 2D option and require working interactions,
legible characters and stable frame times. See [the current field study](sunlit-fields.md)
for the two-engine pilot and the remaining comparisons.

Patch 0880 adds matched battle replay checks in
`tools/scenery_verify_battle_replay.py`. For the five recognized grass
battle profiles, compare native pixels and the lower 48 lines across
send-out, an attack, a stat change and menu transitions. Treat the field
palette and the currently addressed OBJ palette separately. Require native
ownership at each pixel, including masked overlays and widescreen edges.
Keep the original battle text and retain a frame before, during and after
each moving pose. An in-process guest marker, loopback traffic and a desktop
replay do not establish two-device or signed-build approval.

For patch 0882, inspect the entire Tackle lunge. In the retained FireRed
Route 1 attack replay, the opposing sprite reaches x=128 at frames 675–677.
A six-frame capture interval misses this pose. Verify each intervening
frame at the 286 × 160 camera and check the dialogue strip. In Ash Gray
and Rocket, a reserved trainer slot can be invisible. Only cast a near
shadow when native pixels confirm visible art. In Red, use the 320 × 180
Pallet camera, including the character below the lab, in summer and winter.
Check that only the opaque actor pixels displace petals. The smaller host
view cuts off the character’s face.

Start with `tools/scenery_profiles.json`. The 25-game English release target
includes the original sixteen GBA cartridges, Red, Blue, Yellow, Gold, Silver,
Crystal, LeafGreen, HeartGold, and SoulSilver. The compact 19-game queue still
tracks the original library. Use the expanded release ledger for all 25.
Track actors and battle Pokémon alongside environmental scenery.

## Repeatable sequence

1. Run `python tools/scenery_pipeline.py --workspace WORK inventory --output inventory.json`.
   This records active entrypoints and source hashes for all sixteen games. Coverage
   starts unverified; finding a definition does not prove it is rendered.
2. Identify a family using ROM revision plus primary/secondary tileset plus the
   complete metatile pattern. Keep raw ROM atlases local. Add a declarative profile
   and reuse the family geometry; do not guess from collision or green pixels alone.
3. Generate from the player's verified local ROM. Check source projection, opaque
   sides, floor/wall preservation, finite vertices and geometry cost. Match generated
   room tables to their packed texture. Keep caches keyed to source and input hashes.
4. Build once, record commit and artifact SHA-256, take a fresh device backup, then
   run the same field, battle, interactions, season/weather and audio/pacing fixtures
   on the Thor. Retain failures; never rerun unchanged candidates to cherry-pick a pass.
5. Capture 2D/3D, seasonal and interaction media from that exact artifact. Review
   moving views as well as stills. Restore and verify the original device state.
   Prepare filtered restore archives in temporary workspace storage. On Windows,
   point the QA baseline junction at the verified backup to avoid a second copy.
6. Run `gate --candidate BUILD --report qualification.json --output gate.json` after
   the inventory command's global options. The gate rejects changed sources,
   changed artifacts, missing checks, or changed evidence. It does not replace the
   game-specific performance thresholds or human visual review, and never publishes.
7. Publish only eligible artifacts. Update the site, repo and release notes from
   the same qualification manifest. The 25-game release entrypoint runs
   `hd_library_release_gate.py` against the signed APK and restored-device receipt.
   Use sampled receipts for the selected source families and keep each game's
   runtime checks on the exact release artifact.

## Shared geometry rules

Gold, Silver, and Crystal share Route 29 geometry. Their native map and palette
addresses differ. Review the sign, grass and ledges while moving between the
encounter patch and the path. Stock Gold and Silver render speech without
Crystal's text-state bit. Their verified native textbox corners identify when
to display the original dialog frame. Compare both pages and the return to the
field in each display mode.

HeartGold and SoulSilver use their native DS scene geometry. New Bark upstairs
matches the verified revision, scene and floor/wall texture fingerprints
before sampling the new 2× GPU materials. Compare upstairs and first-floor
views, return to the original 1× setting, and review both screens and native
touch. Keep native saves and generated captures private.

Ash Gray's Pallet pond uses CRC `0x63478921`, map 3/66, and mixed native
metatiles `0x122`–`0x124` and `0x12a`–`0x12c`. The previous "Route 104 shore" fixture was
actually Route 12 and did not show an exposed bed. A disposable native Pallet
bank state at (12,35) now does. Exact signed `46808ee` 2D/Auto/Winter Thor
review held the 3D pond: terracotta diagonal bands in Auto and white stripes
in Winter read as a flat pattern, with no submerged bed. The existing waterbed
profile covers Ash Route 12 and pure `0x12b` only. Decode lower/upper ownership
for the mixed pond cells before admitting this map, preserve its shoreline and
wave phase, and retest a recessed bed on a new exact signed build. The native
Surf prompt and mount were reached on the host, but water movement remains a
separate unverified interaction. Retain the rejected capture. Source replay
then showed the visible lower channel comes from the south connection 3/30
(header `0x08350960`, layout `0x08782c38`), including bend cell `0x130`.
An initial Pallet-only 0585 host cut was rejected for a straight seam across
that boundary. The revised 0585 uses ROM-decoded upper transparency masks for
the six Pallet pond cells and south bend, guards the connected map identity,
and shades only exposed lower water. Matched host native 2D was byte-identical;
Auto and Winter show fine bed grain under waves without the connected-map
seam. Independent full-size host review passed, but the bed remains subtle at
480×270. The next signed Thor view must establish visible submerged depth and
clean moving shore at device resolution before the hold can clear.

Dragon's Den Celadon's apartment roof has a native street along the rear 16
source pixels. Exact signed `be5d580` still hid the actor at (46,16), so the
old whole-roof transparency treatment is a rejected route. Patch 0583 instead
anchors the registered roof to that street's collision line and tapers its
projected height toward the front facade. It keeps source UVs and lets the
ordinary per-pixel depth buffer order the opaque roof and moving actor. The
private host A/B covers eight matched fixtures and unchanged off-target
controls; independent host review passed. This is not a Thor result. Run the
exact signed 2D/Auto/Winter movement route through (46,16), (51,17), and the
north/west checkpoints, then inspect the actor, roof lip, facade, and motion at
full size before clearing the visual hold.

Yellow Route 12 uses the same `0x11` path, `0x3c` deck, `0x24` bank and `0x14`
water source signatures as Red, but CRC `0x7d527d62` has a native lime/cyan
palette. Patch 0573 admits only that CRC and the exact 10×54 Route 12 map to
the authored deck/path/bank underlay and avoids a second deck shade. Keep the
bright native 2D control; inspect full-size Auto/Winter bank joins and waterbed
depth on a signed Thor build before crediting the new 3D material. The prior
exact-7e Yellow water-edge and waterbed samples remain holds.
Exact signed `4af12a2` Thor A/B passed the center path/deck material but still
exposed bright upper bank and bridge-contact strips in Auto/Winter. Its `0x14`
waterbed atlas was sampled, yet submerged depth was not visible. Treat the path
as a scoped visual pass and the water edge/bed as separate holds; the candidate
is rejected for release. Independent hash-bound review:
`%LOCALAPPDATA%/Codex-Pokedaisy-Private/thor-rollout/independent-4af-targeted-yellow-better-red-visual-review.json`.
The bounded follow-up chain raises 11 west `0x24` bank cells beside `0x14`
water by three projected pixels (0574), exposes atlas-grained sediment through
near-shore animated water (0575), and styles 15 dry upper-bank and 12 mixed
bridge-fascia cells by exact source words (0576). Water stays at baseline
elevation; 0574 creates a shallow relative lip, not a submerged mesh. The
source profile is `yellow_route12_bank_waterbed_followup`. Keep these changes
untested until an exact signed Thor A/B confirms a clean shoreline, visible
depth, native 2D equivalence, interaction, and pacing.
Exact signed `2277aa5` A/B confirms the shallow sediment is visibly distinct
below moving water and the bank lip is grounded; its waterbed result is scoped.
Upper bright source patterns still survive near the sign and foreground roof,
so water edges and the release scene remain held. The source census maps the
sign apron to `0x30303030` at x18–19/y18–19, six roof signatures at
x14–19/y22–23, and two `0x39393939` north caps at x14–15/y9. Patch 0577 is
a guarded material follow-up for these cases; roof volume and occlusion remain
separate and need signed Thor review.
Exact signed `ffff021` independently passed scoped 0577 sign apron and roof-cap
materials in Auto/Winter; upper viewport strips and the lower foreground
facade still expose bright native source art and hold the full scene/release.
Patch 0579 treats the exact south facade `0x4b0f0a0f`/`0x4b4b0a0a`/
`0x1f4b1f0a` source cells below the roof, preserving door/window, dark joints,
water and 2D. It is material only; no wall geometry or Thor pass is inferred.
The top strip was cut off above the retained host census, so its source
ownership required a separate ROM map decode before changing it.
The verified Yellow ROM decoder matched all 440 overlapping row9–30 census
cells and identified row8 `0x11` path cells above the bank, with `0x39` caps at
x14–15. Patch 0581 extends the exact Yellow path/cap treatment to those proven
cells; bank/water and the other row8 signatures stay outside the rule. This
source check is not a signed visual pass.
Exact signed `9f039b5` passed scoped 0579 wall and 0581 row8 path/caps, but two
mixed wall/window-base cells at x16–17/y26 retained bright fill. Its upper
border fragments were independently source-traced to a native bridge rail and
live NPC; keep those gameplay cues. Patch 0582 sends only the two source-mixed
wall cells through the plaster material while retaining dark joints, blue
openings and the y27 threshold. Exact signed Thor visual review is pending.

Seaglass Route 104's exact `0x0a1` waterbed remains source-owned under patch
0554. The earlier signed view passed shore/pool/deck continuity, but exact
`2277aa5` full-size top view could not distinguish the shallow bed through a
24/256 surface blend. This is a visibility hold, not a missing source tile or
continuity regression. Patch 0578 strengthens only that admitted water pixel
blend and texture contrast; review its full-size Auto/Winter depth, waves,
mixed bank and bridge contacts, and pacing on the signed Thor build.
Exact signed `ffff021` independently passed scoped visible bed contrast in
matched Auto/Winter without a seam across sampled frames. Interaction and
pacing gates remain open; the APK is rejected for Yellow's separate hold.

Better Emerald 2 Route 219 (`0x2be557a3`, map 0/35) has generated tree sides
that can remain saturated green against fully snowy ground. Patch 0572 raises
snow exposure on those nontrunk side voxels; its ground, top canopy, autumn,
and native 2D paths are unchanged by source. Verify the tree bases in a full-size
Winter Thor view and measure field pacing before counting the visual improvement.
Exact signed `4af12a2` full-size Thor A/B passed this Route 219 underside only;
other winter tree variants and pacing remain open.
The later `be5d580` all-library still review held the same area: broad green
lower lobes remained beside fully snowy ground. An initial stronger frost
candidate was rejected at host review for dense white/green speckling. Patch
0584 uses a source-derived average leaf tint for a smooth winter side plane
and mixes low-frequency frost into the crown while retaining trunk marks and
rounded lobes. Its hash-bound A/B and independent full-size host review passed;
native 2D and nonwinter Auto were pixel-identical. This is not a Thor pass.
Retest the exact signed Route 219 Winter view and field pacing before clearing
the hold.

Red Route 12's left checker strip is source shoreline art, not a fence. Native
block `0x29` repeats tile `0x11` on the left and tile `0x24` at the water edge.
Use a separate actual fence fixture for Red's selected fence-family sample.
Exact signed `4af12a2` Pallet actual-post fixture passed scoped connected rails,
openings and snow at the base in matched Auto/Winter views. Other fence
variants and interactions remain open.

Unbound Route 17 has two distinct foliage remnants in Winter. At (56,19),
the native lower tile contains a shrub. At (57,21), foliage occupies the two
left quadrants of the upper layer over a brown cliff. Verify the map, both
tilesets, the cell's full native word, and all eight metatile entries before
checking the visible texel against the live background layer. Winter frost
then applies only to owned foliage. The right stone quadrants, transparent
openings, native 2D, and Auto (autumn fixture) remain unchanged. Retain the
two-step return walk and full-size images before pacing.

Exact signed `b4c31de` Route 17 review exposed five additional green/gray
cliff-top cap pixels that remained unchanged in Winter. A calibrated inverse
projection from the retained host trace mapped them to source-owned turf in
metatiles `0x299`, `0x28c`, `0x018`, and `0x28b`. The lower-layer turf uses
palette slots 3 and 125 across elevated mixed cells; the generic ground
classifier left those pixels on the path material. Patch 0570 adds this exact
map's live turf inks to packed Winter ground classification while preserving
native 2D, Auto, rock, water, and connected-map controls. A repeatable source
check, pinned patch application, and Android aarch64 C syntax pass. Exact signed
`5293722` passed an independently reviewed scoped Winter Thor check: all five
previously green cap probes are snowy. The one-tile west view and a source
projector check show the dark lower-bank rectangles are connected rock faces,
not holes. Other Route 17 variants, climate timing and full-game qualification
remain open.

Patch 0571 adds bounded Gaia Celanto object telemetry for a disposable QA ROM
only. It requires CRC `b9465c5a`, filename `QA-gaia.gba`, and an external
`qa-gaia-objects.enable` marker. It reads the live object table at most once
per second and logs player ID 255, NPC ID 2, and the active ID-2 slot count
on map 3,0. Normal play has no marker and performs no extra RAM read. This is
diagnostic instrumentation for the ghost-to-live NPC transition: three
attempts on exact 529 could not obtain reliable suspend or live dump state.
Before crediting a pass on a future signed build, verify fresh sequence values
and positions after each bounded move, no duplicate ID-2 slot, marker-absent
no-log control, matched 2D/3D images, and full Thor backup/restore. A source
patch and host checks do not establish an Android pass.

Projecting an elevation change can create a flat wall from the upper tile's
last row. Trace the projected pixels back to the exact upper and lower native
cells before changing the face. The Ferieman and Dresco turf cases share a
world-aligned vertical material. The authored pond lip and moving water keep
their existing geometry. Ash Gray's lower Route 12 path edge reuses the existing
source-checked ledge path. Retain the native 2D and seasonal controls for each.

HD admission records the texture dimensions, internal target dimensions and
display filtering independently. Use a coarse effective sampler as well as a
disabled control during host replays. Sparse Android logs record actual board,
rock or waterbed atlas sampling. A nonzero sample can come from a hidden or
overscan surface, so inspect the matched device still and verify that the
material is visible. A camera that misses the source art needs a closer native
fixture. Motion replays compare gameplay state and protect pixels outside each
asset's verified ownership region.

Parquet profiles bind the exact room layout and both tilesets as well as reviewed
floor masks. Keep doorway cells and foreground furniture outside the mask.
For live interactable rocks, bind the current object image table. Verify the
native Strength push and follow-through separately from Rock Smash removal and
any resulting encounter. For battle trainers, bind the live owner's exact tile
and palette identity. Review the same standing pose on the Thor and retain
native throw, slide, HUD, and opponent controls.

Dragon's Den Celadon uses an exact native-player roof-readability profile for
ROM `0xcec21496`, x `48..52`, y `13..18`. The north-step tile `y=13` is required:
the matched `ad3-field` fixture starts at `(51,14)`, and moving north once left
the player occluded when the older profile began at `y=14`. The native 2D
before/up/return control keeps the protagonist moving through the narrow path.
The exact 3bf0ed3 route reached every north/return tile, but y=14 still made the
actor read as standing on the apartment roof and y=13 masked part of the lower
sprite. Patch 0431 keeps sprite and coverage dimensions separate. Patch 0432
removed the broad ground ellipse; 0433 retained the native actor core with a
dark rim. Patch 0434's narrow live-ground strip also failed visual review
because it read as a road-colored stripe on the roof. Candidate 0435 instead
uses the exact roof coverage mask as the foreground depth rule and does not
write ground colors. `tools/test_celadon_actor_visibility.c` exercises the
shared production decision at the distinct y=14 and y=13 roof intersections,
normal-depth pixels outside the roof mask, roof/depth retention, and unchanged
non-Celadon behavior. Exact signed Auto/Winter route captures, native 2D
controls, full-size review, and an independent verdict are still required.

The initial Red/FireRed pilot was separate from the sixteen-game rollout.
The local Pallet Town proof
reads the ROM map and 2bpp tiles and shows independently drawn voxel houses,
trees, fences and flowers. Its placements are scoped to that map. Keep it out
of the publication gallery. Patch 0082 adds a live adapter using Red's WRAM
layout and exact cartridge map tables. The 3D pilot requires the verified
Pallet blockset and a matched field frame, with native presentation for other
scenes. It shares the GBA projection and depth rasterizer, decodes live GB
tiles, synthesizes a ground plane under raised geometry and repositions
actors from OAM. The preview's geometry is scoped to this map.

For local Android builds, replay the ordered patches at the workflow's pinned
upstream commit and run both game data generators before Gradle. A local debug
signer cannot update an existing preview APK signed by CI. Use an isolated
package and disposable fixtures for local hardware review, then restore the
original enabled package. A pilot build does not qualify any release.

The FireRed calendar pilot in patch 0081 uses the device's local civil date.
Automatic mode blends seasonal materials over the first 14 days of each
season, so entering or reloading a map does not restart the progression.
Weather has deterministic three-hour slots and 15-minute fades. Scoped to the
reviewed FireRed input; manual presets still support quick comparisons.
Host checks cover the transition phase and indoor/re-entry behavior.
The local d779038 pilot booted both games on Thor. Red remained 3D while walking
from (9,8) to (9,14). FireRed's November 27 automatic woodland sample matched
the manual autumn palette and was clearly distinct from manual winter. A
separate candidate initially left dark bands on Red façades because the Game
Boy flat path skipped the screen centre. A fully projected view needs all
source rows and columns. Keep the earlier captures and retest the same fixture
when changing this fast path. The scope is a two-game pilot, not release QA.

Rollout candidate `a50dad7` shares the calendar across the 16 GBA profiles and
23 verified Gen 1 cartridges. It preserves saved climate choices and defaults
new 3D choices to Automatic. Standard Game Boy overworld scenery uses matched
2-by-2 live tiles and complete roof and wall signatures. Use
`audit_gen1_house_signatures.py` and `test_gen1_projection_bounds.c` in
`scenery-completion` to replay the host checks. Other tile families retain live
tile art until they have reviewed material rules.

The isolated Thor run captured 2D, automatic 3D, and manual winter for all
39 inputs. Gen 1 hardware coverage uses Pallet Town. Fourteen localized
cartridges lack companion location telemetry. Their field views were reviewed
against exact resumed fixtures. The tested build is held for visible flat
flower outlines in Japanese Pallet Town, remaining winter plant coverage in
Better Emerald 2, and the absence of a release-signed candidate with full QA.

Gen 1 flower recognition uses the exact 2-by-2 live tile signature and a mask
of the 8-by-8 flower quadrants. Replace only those quadrants and anchor the
voxel flower to the detected tile. A fixed map coordinate list can leave flat
outlines when a localized tileset places its flower tiles differently.

For GBA flower models with animated source tiles, record exact `paletteInk`
indices for the stem, petal and center. The renderer reads the live colors at
those indices and applies seasonal tint to the stem. The source-art audit
`tools/audit_ground_prop_palette_inks.py` checks authored colors and palette
uses. Compare native 2D with 3D after the native palette settles on Thor.
The signed `4475ad3` candidate passed the targeted Japanese Gen 1 and Better
Emerald 2 reviews, then failed this check on Classic's green winter petals.
Use that capture as a regression fixture and qualify each replacement APK.

Classic's Pallet hold is a separate GBA bloom-model issue. Its exact profile is
CRC32 `e4deb9be`, primary tileset `0x084ad600`, metatile `4`, ground `17`, and
source flower tiles `0x1fc` through `0x1ff`; the reviewed live inks are
`[15,11,9]`. The old renderer made narrow, shallow petals and seasonalized only
ink 0, so the red bloom stayed flat and red in winter. Patch 0427 shares raised,
faceted petals with thicker sides across registered GBA flowers. A climate fade
adds a restrained winter tint and growing frost caps from the local winter
transition or a natural snow front. Scripted weather and indoor behavior remain
under their existing owners. The climate host checks cover both season
boundaries and snow-front blend; the solid-render check requires at least a
7x9-pixel, 40-pixel footprint against the measured 8x11-pixel, 47-pixel unit
fixture, at least 12 distinct petal shade levels, and additional winter frost
pixels. The footprint floor leaves margin below the measured projection while
still checking silhouette and volume at handheld scale. These checks are host
evidence only: require
matched native 2D, Auto 3D, and Winter 3D captures and a full-size motion review
from the exact signed Thor build before marking any affected profile passed.
The standalone solid-render test includes the climate header through the shared
botanical renderer, so define `_POSIX_C_SOURCE=200809L` before system headers
when compiling it with strict C11; this exposes the existing `localtime_r` and
`clock_gettime` declarations on Linux host builds.

The exact signed dc8ae38 Thor review remains a visual hold for Classic: winter
petal tint is visible, but the paired blooms still read as flat pixel clusters
and the frost caps are not distinct at device size. Independent review also
found that the 2D capture used a different camera pan, so compare all three
modes with the same pan on the next candidate. Patch 0428 strengthens the
raised petal facets, side thickness, and frost coverage; its host solid-render
check uses a sentinel `art[3]` color to require that winter-cap geometry samples
the dedicated material. These changes remain unverified until host CI and a new
exact signed Thor review pass.
The first 0428 CI run exposed a host-test histogram boundary: the new brightest
facet legitimately uses shade 256, so the histogram must include indices 0–256.

Exact79 passed Classic settled winter and all five pacing phases, but its wide
LetsGo Pallet showcase failed pacing (59.1 then60.3FPS; work peak26.5ms).
Retain that failure; do not average away the dip or rerun to cherry-pick.
Patch79 reuses decoded16x16 material tiles within a single source snapshot,
reducing repeated grass/ground decoding while preserving exact pixels. Reset
cache metadata every frame so native animation, palette, map and alpha changes
cannot reuse stale art. The bounded-cache test checks eviction, next-frame
refresh and100 repeated cells requiring only256 source samples. Patch80 logs
renderer stage costs every300 frames for targeted follow-up, avoiding repeated
line-by-line investigation. Actual pacing benefit and all visuals require a new
exact APK and Thor tests, starting with the failed wide LetsGo showcase.

Exact78 fixed Classic's mailbox and tree edges, but its settled winter endpoint
exposed secondary-palette grass between fence posts. A single metatile can mix
primary and secondary ground palettes. Use `tools/audit_map_ground_masks.py`
with explicit ground-reference cells to compare all map cells against registered
coverage before building. Its private atlas marks missing pixels; palette matches
are proposals and require source review, never automatic approval. Classic's
reviewed Pallet references are 1,16,17,9,0x296,0x28e,0x29e (map6,0).
`classic-pallet-ground79-proof.json` covers reviewed ground behind roof edges,
facades and fences, preserving metal posts, rails, building faces and shadows.
The existing botanical flower model remains separate. Check both fence rows at
full size after a75-second native palette settle before longer Thor queues.
Exact78 is rejected despite passing startup and timing; no passes are inherited.

Exact77's Classic winter timing run exposed palette-dependent ground gaps only
after the native day-to-night update: mailbox cap cell 0x2a5 and partial tree
border cells retained dark teal ground. Review both initial and settled palettes
before long queues. Exact-ROM palette-index masks cover only source-reviewed
ground; mailbox metal, trunks and foliage stay excluded. The reusable cell-review
pipeline transfers masks only when complete own-source RGBA and mask identities
match. `classic-night-ground78-proof.json` records the reviewed selections and
transfers. Host tests check ground coverage and protected structure pixels;
the replacement APK still needs full-size Thor day/night review and qualification.

For suspicious battle-return sprites, compare an identical saved field state in
2D and 3D before changing scenery. Exact77 Odyssey's hidden player in encounter
grass also appears in native 2D. The private `capture_battle_return_control.py`
replays retained inputs and preserves the shared state and both captures; it
never grants a game pass.

Exact76's horizontal camera pan exposed a viewport rounding boundary: a
480-pixel zoom becomes 481 pixels after floor/ceil coverage of a fractional
origin. The 3D guard must allow this extra pixel in both dimensions. The C
projection test calls the runtime guard and covers maximum padded source bounds.
Thor preflights retain separate whole-house and whole-laboratory views, with
signed vertical and horizontal camera pans recorded in each report. Every
required additional view must be explicitly reviewed before qualification.

Exact74's full-size Let's Go winter capture exposed green pixels at the rear
gable edges. Both vertical gables must use the reviewed facade crop; copying
roof vertices also copies their uncropped UVs and can project exterior grass.
Keep roof-plane UVs separate. The shared geometry regression checks both gable
triangles against synthetic exterior grass columns. Repeat the whole Pallet
house winter preflight before long timing runs; facade-rectangle audits alone
cannot prove every emitted triangle uses the crop.

Exact `459873f` projected two grass texels onto the rear ridge of Ash Gray's
Route 12 gatehouse. Source row 1 narrows the native blue roof inside the hip
corners at x8 and x56. Start this profile's roof crop at source row 2, keeping
its original wall and world geometry. The material auditor checks the sampled
UV trapezoid of reviewed hip roofs, including the sides. Review both rear
corners in full-size clear and winter Thor captures before timing.

Exact73 exposed a native-snow material mismatch in Unbound's Frozen Heights:
tree footprint reconstruction applied full-land winter whitening to existing
blue, night-lit snow. Preserve the original ground for verified native-snow
profiles using `CLIMATE_GROUND_NATIVE_SNOW`; ordinary reviewed land must still
receive winter coverage. Do not infer native snow from color. Unbound's existing
exact-ROM/primary-tileset tree recognizer identifies this material. Regression
checks preserve its color and alpha across seasons and fade levels. Keep both
field and winter full-size captures; passing timing does not erase this failure.
Run this scene before the long all-game timing queue on the next exact APK.

Exact `4fe6650` exposed a separate rock-footprint issue at Frozen Heights.
Rock cell `0x53` sits over the same striped ice as uncovered cell `0x59` in
both mapped tileset pairs. Rock cell `0x24` sits on native snow. The ground
reference must match the source layer words for each prop. Check the striped
ice around the rocks in clear 3D and manual winter against native 2D.

Exact72 exposed a shared wide-camera failure: Lazarus at zoom step2 uses a
480x271 output, but its tall building needs a padded source window wider than
800 pixels. The old viewport-sized scratch buffers silently forced flat rendering
(enabled=1, buildings=0, blocked=1000). Preserve both centered and over-panned
diagnostic captures; their timing passes are not 3D passes. Source scratch buffers
now allow1024 pixels independently of the unchanged output limits. The runtime
source-window helper is checked across all tile alignments at the largest output
size. Retest wider zoom, timing and full-size scenery on the exact new APK.
Use single-view camera probes before committing to complete gallery captures.

Exact68's wider Lazarus Acrisia review exposed ground around the round-tree
base that the earlier color-only review deliberately excluded. Ground and leaf
highlights both use palette index 0x22. The source-reviewed 0x0f mask now uses
explicit per-row protected silhouette spans; recolor only ground outside those
spans. Keep the proof's ROM, tileset pair and RGBA identity. Regression checks
distinguish a ground pixel from a leaf pixel with the same palette index and
preserve the trunk. This source correction is not a Thor pass; exact68 remains
rejected despite its clean showcase timing.

Exact69 showed that this nearby 0x0f correction did not resolve the wider
scene's round trees. Bind the failure to the map layout before choosing cells:
Acrisia map 0,57 trees at 24,4 and 25,6 use the complete 0x1d6/0x1d7/
0x1de/0x1df pattern. Its reviewed exterior-ground masks flood only edge-connected
ground pixels in the complete 32x32 source pattern; enclosed same-color leaf
highlights, trunk and shadow remain untouched. The overlapping alternate tree
proposal was not selected. Preserve exact68 and exact69 failures; the new four
cell correction still requires full-size Thor review at the wider camera.

Frame full structures before approving building captures. Keep camera framing
as per-game data, retain clipped captures, and separately measure wider zoom
settings. Verify ground fixture coordinates: Classic's full 4x2 berry plot needs
the centered Route 1 fixture at map 6,10 position 7,9. The earlier boundary
fixture at 12,1 did not show the whole plot and cannot establish full coverage.
The private preflight gate requires explicit exact-build building and required
ground reviews before the performance queue can begin; captured files alone
never grant approval.

Strength probes must distinguish boulder displacement from player follow-through.
Classic exact66's short upward input moved the rock from 7,18 to 7,17 while
the player stayed at 7,19; native 2D reproduced the same result. A separate
upward step from each retained state reached 7,18 without moving the rock
again. Preserve the failed original assertion and both continuation proofs;
do not rebuild or retry unchanged inputs merely to obtain a pass. The private
`capture_walkthrough.py` helper records explicit continuation inputs and hashes.
Native pilot reports can be adapted into shared building/indoor evidence with
`export_native_scene_evidence.py`: it checks exact APK, ROM, fixture and file
hashes and copies the original log bytes. It grants no visual approval.

Ash Gray's map 3,32 local object 6 (graphics 97) is a scripted thrown rock,
not a retail Strength puzzle. Its coordinate trigger at y=32 spawns the
three children, moves the rock, removes it, then releases player control.
Use the disposable Dark City seed at 13,33 and replay the actual script in
both modes. Exact66 paired state checks returned the player to 13,34 with
objects 3 through 6 inactive. This proves scene completion, not a Strength
push or full-game qualification. Retain the original failed static-object
probe and inspect dense motion frames for appearance before changing scope.
The other candidate rock at map 3,80 lies on water; a forced standing warp
there is not a valid walking interaction fixture. The QA preference helper
supports ORIGINAL as well as WIDE through the existing atomic recovery path.

Classic's Route 1 berry plot reuses rocky edge cells. Exact64 passed selected
Pallet and southern Route 1 winter views, but the full-size boundary view exposed
brown soil beneath the berry plants. Keep that build rejected. Reused material
needs a complete source-reviewed neighborhood, not a global cell/color rule.
`android-ground-patterns.json` and `gen_scenery_ground_patterns.py` recognize
all eight plot cells with both tileset identities; partial patterns and neighboring
cliff uses stay unchanged. Actor berry plants are separate from this ground fix.
Review boundary footage as well as stationary scenes before long timing runs.
Exact65's initial 3x2 pattern missed the right-edge 0x7f/0x7e cells: the full
plot is 4x2. Keep the partial-coverage failure, review a source neighborhood
with a one-cell margin, and bind fixture coordinates to every pattern cell.

Classic's Android Pallet retest exposed thin ground strips in fence/sign cells
after its pure path corners were corrected. Mixed-material cells need reviewed
pixel masks, not whole-cell land registration. Four own-source masks (3, 0x284,
0x287, 0x2ad; palette 13/14) preserve fence/sign pixels. The map-wide ground
inventory and source preview supply repeatable evidence; the frozen exact62
APK remains rejected until a replacement passes full-size Thor review.

Archived Better Emerald 2's exact52 Thor pilot corrected Route 212 and rendered
the reviewed town houses, but full-size winter review exposed colored earth
pixels at the edges of pale paths. That APK is rejected. Four source-reviewed
secondary cells (`2f8`, `2f9`, `308`, `309`) in tileset `083df734` are entirely
land; patch52 registers them without touching roofs, foliage or water. The
source comparison found no eligible transfers to other tilesets and explicitly
held two truncated source-art pairs. No new Thor pass is implied.

Use `tools/scenery_material_transfer.py` for future exact artwork comparisons
across a game's inventory. It uses the revision resolver and each map's declared
layer layout, compares RGBA identities instead of numeric cell IDs, and emits
unapproved metadata. Source-material review and full-size device review remain
separate requirements. The private `inspect_map_ground.py` helper records map
coordinates, palette indices and source-art hashes for diagnosing edge gaps.

Exact53 corrected those horizontal edges but exposed the same unregistered
material on the vertical path at the viewport edge. It is also rejected.
Patch53 completes the source-reviewed nine-cell path family and one identical
center cell in another tileset. Review the entire material family before
building, including both axes and corners; a narrow screenshot can hide a
partial registration. The regression check requires all nine path cells and
excludes neighboring decorative walls. Private `inspect_tileset_cells.py`
produces a revision-bound family atlas for this review.

Host stages can be expressed once as a JSON recipe and reused:
`run-host --game firered --recipe steps.json --output WORK/run --toolchain COMPILER_VERSION`.
Each stage has `name`, `kind: "host"`, a `commands` list of argument lists,
`inputs` and `outputs`. List all external inputs (local ROM, recipe, reconstructed
tree, build scripts and dependencies) in `inputs`; files and directories are
hashed without uploading their contents. The profile fingerprint covers the
scenery source, not every possible external build dependency.
Available substitutions are `{python}`, `{repo}`, `{workspace}`,
`{output}` and `{game}`. Commands run without a shell; failure stops the recipe.
Successful results are reused only when the source/profile, recipe, command,
toolchain identity and every output hash match. Device stages cannot use this
cache. Keep fixture execution and Thor qualification fresh.

The first shared recipe, `tools/scenery-recipes/native-room-volume.json`, compiles
and checks every generated plant cell for FireRed and FRLG+. It requires the
candidate's volume renderer and test sources. Reusing it for another game requires
an explicit adapter; it rejects games outside its supported list.

- Plants share closed botanical geometry with source-palette materials. Silhouette
  extrusion was rejected after rotating previews exposed striped, flattened sides.
- Preserve source backgrounds separately: grass, water, cliffs, walls and floors
  are different materials. Snow must not turn water or indoor flooring white.
- Movable/breakable objects follow live object position and visibility. Never bake
  them into static terrain or change their collision/interaction rules.
- Keep geometry and recognition separate. New games normally add profiles and
  fixtures, not another renderer implementation.

`tools/scenery-geometry/scenery_plant_geometry.h` is the shared renderer-neutral
botanical family: rounded pot, closed stem and eight solid leaves, 144 triangles,
or a rounded topiary canopy, 128 triangles.
Its adapter receives triangles in pixel units (Y is height), six material indices,
and shading. Native and Android adapters can reuse it with their coordinate and UV
conventions. The CI test checks closed edges, finite coordinates, material bounds
and positive volume. These are geometry checks, not game or Thor certification.

Do not classify by comments alone: Sea Cottage's `0x29c/0x2af` pair was described
as a plant in an old list but its actual artwork is a blue cabinet. Palette/profile
validation caught it. Keep such exclusions explicit and preserve the original asset.

`tools/scenery-profiles/android-potted-plants.json` records nine verified source
patterns across Let's Go, Radical Red and Unbound. The Android adapter matches the
ROM CRC, primary tileset and both metatiles, samples live palette colors, and keeps
the original lower floor/wall layer. Unbound's rounded topiary uses the second
shared shape. These profiles establish recognition, not complete scenery coverage.

Unbound Frozen Heights uses the shared stoneware urn with a thicker rim,
visible trunk and layered foliage. The adapter requires the exact indoor map,
tilesets and matching upper/lower metatile pairs on both sides of layout `4/8`. It samples
separate pink, trunk and foliage inks from the original art. Reuse the signed
Frozen Heights state for indoor Auto and winter comparisons, with native 2D
and walking controls. The east viewport is required to see the other four pots.
The host geometry and runtime header must match.

Safari scenery combines free-standing 3×2 canopy meshes with relief for opaque
crowns painted into native terrain. For the painted crowns, verify a complete
source-owned body and mask leaves against its layered reference. Restrict local
depth and shading to that footprint so inherited ground, borders and foreground
actors retain their ownership. Check native 2D, 3D and full-size winter captures.

The shared Kanto dining chairs use their exact mirrored source upholstery and
native floor layer. Nine verified room layouts share the chair prop geometry.
Keep each table, rug, warp tile and NPC outside the prop mask. Reuse the parquet
room fixtures and control for native walking through passable chair cells.

## Findings that must not be rediscovered

- Better Emerald 2's accepted archive is CRC32 `2be557a3`, SHA-256
  `8025d00d96a801387fe7c234475c9662b6bcf771ffaa55a29502c919238b039b`.
  It is a distinct older revision, not the current creator patch output.
  All 74 reviewed tileset pairs match the rejected input's tile, palette and
  metatile bytes; 37 live sprite/template checks also match. See
  `tools/scenery-profiles/better-archive-source-proof.json`. Recognition profiles
  can reuse those verified assets, but maps, gameplay and Thor qualification
  cannot inherit a pass. Regenerate the exact-version companion overlay: gender
  ratios and growth rates differ. The invalid `70823957` patch output remains
  rejected in historical evidence and is no longer the active supported identity.
  Exact candidate `7fdff4a` connected and defeated a wild Lumitel on the Thor,
  but its companion still labeled the archive's Route 212 as retail Route 115.
  The generator now accepts an explicit map-section table (213 entries at
  `0x085a147c` for this archive), with pointer and string-boundary checks.
  Entry 211 points into unrelated dialogue and is explicitly shown as unknown.
  The own-source town-house profile also excludes grass from its wall texture;
  full-size device review remains required. These changes do not certify the
  game or supersede the last passing public build.
- `tools/scenery_inputs.py` resolves optional private revision overrides from
  `WORK/scenery-completion/rom-inputs.json`, verifies the ROM against both its
  inventory and requested profile, and leaves historical inputs intact. Use
  this resolver for revision-specific source audits instead of renaming ROMs
  or rewriting old evidence to match a new version.
- Missing companion support is part of the expanded rollout, together with
  per-game 2D/3D scenery, calendar seasons and naturally changing weather.
  Platform-specific adapters and exact-version profiles are required; generic
  ROM playback is not evidence of companion or 3D support. Keep the original
  sixteen in regression coverage while prioritizing popular compatible hacks
  across GB/GBC/GBA/DS and original-151-focused games.
- Ash Gray's retail party Strength entry at `0x081be16e` branches to
  `0x081be179`, where this verified ROM contains erased `FF` bytes instead of
  FireRed's `setflag 0x805` script. Both inventoried graphics-97 boulders also
  have cartridge-header talk pointers. The synthetic party-move fixture cannot
  qualify Strength; do not patch RAM to manufacture a gameplay pass. Local
  `all16-thor/ash-strength-script-audit50.json` records the ROM identity and bytes.
- Reapplying Better Emerald 2's creator patch to the newly supplied clean Emerald
  with validation deliberately disabled produces exactly the previously held
  SHA-256 `2503ed1832224d280d73c2e7e6ffc4b3dc90b58b1df2cfce70d587bed3b5dca3`.
  A fresh host single-attack replay again reset to the Game Freak intro. This
  diagnostic exception does not relax publication checksum validation. The
  first game's checksum has not been established.
- The consolidated Android app retains the existing package/signing identity
  so preview saves remain available. Graphics and aspect choices are keyed by
  ROM identity. Before hiding duplicate launchers, back up all readable data;
  retain inaccessible regular-app private data in place. Never uninstall it
  merely because external saves were copied.

- Run `tools/scenery_transfer.py --manifest LOCAL/manifest.json --reference
  LOCAL/radical.gba --runtime POKEDAISY/app/src/main/cpp/pk_wide_games.h --output
  report.json` before investigating additional FireRed games. It verifies each
  local ROM hash and compares decoded pixels, transparency, palette and attributes
  for complete asset families. No ROM bytes are exported. Different art or engines
  fail closed; matching numeric IDs or even matching art without an engine mapping
  is insufficient. Regression fixtures cover palette changes, flip bits, attributes,
  secondary ownership and invalid pointers.
- The first expansion candidate adds identical indoor plants to Ash Gray, Gaia,
  Rocket Edition and Odyssey; Rocket also matches the outdoor family. They reuse
  the existing real-clock natural weather, manual weather and season controls.
  This is partial, unqualified support. It does not establish complete winter
  ground, environmental coverage or Thor performance for any new game.
- Fakemon and Better Than Better Emerald 2 pass PokeDaisy's existing retail-engine
  fingerprint proof, which supplies a derived renderer row at runtime. Fakemon
  also passes the exact artwork checks and reuses Rocket's scenery families.
  Better Than Better Emerald 2, Lazarus and Seaglass are climate/terrain candidates.
  Patch 0019 adds reviewed live-object profiles and complete tree patterns. Modern
  Emerald and Dragonsden fail the retail proof; their separate EX engine mappings
  are candidates, not device-qualified builds.
- `tools/scenery-profiles/android-capabilities.json` and the plant profiles generate
  the recognition headers with `tools/gen_scenery_registry.py --output DIR`.
  CI checks these byte-for-byte against the applied patch stack. Adding a game
  normally edits reviewed data, not renderer conditionals. Climate support includes
  the shared 15-minute real-clock fronts, seasonal weights, fades and indoor/native
  weather suppression; candidate support does not establish Thor qualification.

- Classic uses `classic_building_specs.py`; the imported Emerald definitions are
  not its active model list. Its outdoor renderer and indoor path differ from FireRed.
- Classic metatiles can have three layers. Omitting entries 8–11 drops plant leaves
  from extracted artwork; compare the composite against the live atlas/reference
  compositor before building geometry from it.
- FireRed and FRLG+ buildings use `fr_building_specs.py`; indoor objects use
  `fr_gen_rooms.py` and `voxel_room.c`. Editing generic `vb.Card` hooks alone has no
  effect on these active plant paths.
- The checked-in native room table and generated texture are a pair. FRLG+ ROM
  generation differs from vanilla FireRed; identical renderer files do not establish
  matching layouts, masks or UV slots.
- Android profiles require exact supported ROM CRCs and tileset identities.
  Unbound's water-backed conifers need water-preserving erasure; grass replacement
  beneath every conifer is incorrect.
- Preserve the established pacing gates and Reduced-effect-detail qualification
  scope. A passing geometry test or generator is not a Thor pass.

## Qualification record

### Reusable expansion findings

`scenery_inventory.py` inventories bounded map banks, tileset pairs and observed
metatile combinations from hash-verified local ROMs. Optional atlases are local
review inputs, never release screenshots. It supports two/three-layer art and
Modern Emerald's compression bitfield. Preserve and investigate inventory failures.

`android-engines.json`, `android-live-objects.json`, and `android-tree-quads.json`
generate candidate runtime headers; CI checks reproduction. Modern Emerald 3.6
uses EX objects (16-bit graphics ID at +4, sprite ID +35), not vanilla Emerald's
layout. Its exact source compiler gives SaveBlock1 templates/flags/vars at
3428/4964/5264. Dragonsden's fixture verifies EX objects, graphics table 0x08ba3760,
and save templates/flags/vars at 0x16a8/0x1ca8/0x1f6c. Its bank lists are halfword
aligned; do not reinterpret their low bit as an XOR key. It uses 24-byte,
three-layer metatiles. A 16-byte decoder produces plausible but wrong fragments;
verify complete source objects before selecting a profile.

The 38 reviewed live profiles match ROM CRC plus the actual sprite image table,
preserve visibility and movement, and sample the live palette. Let's Go's movable
slot is a metal bin; Rocket's corresponding blank slot stays blank. Source palette
indices preserve Ash Gray's yellow cut-tree canopy. Never infer semantics solely
from a numeric graphics ID.

The 85 complete 2x2 tree patterns cover Better Emerald 2, Seaglass, Lazarus,
Modern Emerald and Dragonsden. Source tiles and palettes must be primary-owned.
Lazarus patterns containing a neighboring canopy are excluded. Ground reconstruction caches one tile instead
of sampling it for every tree pixel. These counts describe partial coverage only.

Required fields: `game`, `build_commit`, `source_sha256`, `artifact_sha256`,
`device: "AYN Thor"`, `claim`, `coverage`, and `checks`. Every check named in the
profile file needs `passed: true` and nonempty `evidence`, each with a path relative
to the report and SHA-256. Use `partial_environment_update` until all families have
passed; `all_environment_assets` additionally requires every family in `coverage`
to be `passed`. Never construct a passing record from unobserved results.

### Dragonsden layout regression

The captured Celadon field matches all 1,800 live BG entries with 24-byte
metatiles and a 640 primary-metatile split; a 512 split scores only 785/1000.
Seven primary palettes match live palette RAM. The EX640 family therefore uses
Emerald u16 attributes and expansion objects with 640 metatiles, seven palettes
and sized borders. A shorter primary array is not evidence of a different global
split: unused primary IDs may remain reserved. Layout byte +24 is border width,
not a version discriminator. Device qualification remains pending.

`android-tall-trees.json` adds 21 reviewed complete 2x3 patterns for Ash Gray,
Gaia and Odyssey. Recognition requires the exact ROM, primary tileset and all six
cells; it reuses the solid tree renderer and verified ground cell. Odyssey's
stacked double-canopy patterns are excluded. This remains partial coverage.

### Night palettes and winter ground

Reviewed full land cells now use semantic recognition for winter coverage, so
blue night palettes do not make known grass lose its snow. Recognition requires
ROM CRC, primary tileset and metatile ID. Unclassified cells retain the color
filter; water, walls and indoor surfaces are not broadly classified as land.
`land` entries in `android-capabilities.json` currently cover the reviewed base
ground in all thirteen Android games, including Dragonsden's separately reviewed
Hoenn and Kanto base ground cells. This does not cover every ground variant.

`tools/scenery_state_probe.py` compares a private mGBA state against local ROM
metatiles. Supply `--rom`, `--state`, `--profiles`, `--game`, `--metatiles`, `--size`
and `--output`. It verifies the ROM hash and exports metadata only. Both Modern
Emerald (512/16) and Dragonsden (640/24) match 1,800/1,800 captured BG entries.
This is an engine diagnostic, not a release qualification.

Dragonsden's corrected source inventory also verifies both base ground cells and
its Kanto tree/grass/shrub/rock/flower family. Capabilities can now specify their
own primary tileset address instead of inheriting FireRed's address. Celadon
(1/6) stores map type NONE despite being outdoors, so an exact reviewed map
override enables climate there; other NONE maps remain unclassified because the
ROM uses that type for interiors too.

Dragonsden uses transparent BG0 tile 530 for empty UI. `textUp` now checks actual
tile transparency, caching visibility per tile for each check. It no longer
mistakes that empty layer for dialogue. Regression checks cover nonzero blank
IDs, real ink, 4/8-bit pixels and VRAM bounds. Actual menus still trigger 2D
fallback. This fix awaits the next exact Thor candidate.

### Interactive object variants

`tools/scenery_object_variants.py` scans map-object scripts against already
reviewed Cut/Strength/Rock Smash graphics. Supply the hash-matched ROM,
inventory, object profiles, template kind and output path. Shared scripts only
produce review candidates: generic scripts can also be used by actors, so this
tool never approves a model automatically. Ambiguous categories are rejected.

Dragonsden has two cut-tree graphics: 82 and 449 share script `082fcbb3` in 33
and 105 map placements respectively. Graphic 449 is the reviewed short Kanto
cut tree, now the 39th live-object profile. Its text interaction was verified on
the Thor. Its template kind byte is +1 and graphics ID is u16 at +2; Modern uses
kind +3 and graphics at +1. The explicit override also fixes offscreen objects.
The batch scan found no additional variants in the other expansion games;
Let's Go and Radical Red still have unapproved script-sharing candidates.

### Ground cells and ledge caps

`tools/scenery_cell_transfer.py` compares individual cells using the existing
layer, transparency, palette, flip and attribute signature. It consumes a
hash-checked local recipe and emits metadata, never automatic profile approval.
This avoids repeating a whole-family investigation when only tree artwork differs.

The reviewed ground registry now contains 289 full land cells across all thirteen
Android games and 43 upper-eight-row ledge caps. `android-ground-review.json`
records the ROM hashes, IDs and review image hashes. The full-cell C1 exclusion
is deliberate: its lower half is a cliff. Gaia reuses D0/D1/D2/D8/D9/DA/E0/E1/E2
for railings or water, and FE/FF/106/107 for props; those are not inherited as
ground. Unbound and Ash Gray use a different 97 ledge, also excluded from the
upper-cap family. Emerald-family water edges 123/125/12B/12C remain excluded.
Map connections use their own primary tileset when selecting ground treatment.
This improves reviewed path coverage; it does not certify every map or asset.

`android-ground-props.json` adds 28 individually reviewed flowers, tall-grass
cells, shrubs and static rocks across eight additional primary tilesets. Grass
D was checked against behavior 2 in each ROM as well as its art. Emerald-family
5 is a planter/window, and Gaia 12 is a tree/cliff fragment: neither inherits a
Kanto shrub or grass model. Flowers use explicit live-palette stem, petal and
center swatches and closed petals. Known prop floors use the same semantic snow
classification as terrain, avoiding bare night-colored patches underneath.

## Exact device evidence across expanded profiles

The Android compositor emits `scenery crc=... rendered=N/300 blocked=...` in
300-call windows. Field, winter and automatic-climate qualification must retain
at least six windows for the expected ROM CRC, with 3D enabled, a known engine,
and actual rendered frames. A static image alone cannot distinguish the shared
renderer from fallback composition. `tools/thor_renderer_evidence.py` parses this
proof; battle/menu fallback is intentional and is not a field-render failure.
The mask records disabled/unknown/centre/battle/overlay/fly/partner/nonfield/
missing-snapshot/missing-previous/text/effect/draw rejection in successive bits.
Counters are diagnostics, not frame cadence or visual-quality approval.

Keep measurement and gallery names keyed to the full candidate identity (a
12-character commit prefix in filenames plus full commit and APK SHA-256 in the
manifest). Never transfer a visual pass from a prior APK. Fixture provenance is
separate: a save loaded successfully may still place its player on water or leave
stale objects. Review source terrain and live movement before using that fixture.
Preserve raw startup logs before process-ID filtering. Verify the same advancing
active audio track at both steady measurement endpoints. Device restoration uses
a dirty marker created on every install/settings mutation; an old restoration
report does not authorize a later release.

Classic frame cadence is measured immediately after synchronized frame begin.
Post-submit background geometry work can vary between frames and distort a rate
sample taken at its completion. Keep the old work-end rate as a diagnostic; do
not clamp, smooth or substitute the target rate. The host test includes a real
stall, and exact-device thresholds remain unchanged. Source pixel review is also
mandatory for snow caps: Classic 0x97, 0xC0, 0xC1, 0xC8 and 0xC9 have land only in the
upper eight rows; lower cliff faces preserve their materials.

Use `python tools/scenery_fixture_candidates.py --game GAME --rom LOCAL_ROM
--inventory LOCAL_INVENTORY --output LOCAL_REPORT` to propose outdoor fixtures.
It verifies ROM CRC (and SHA-256 for prop profiles), reads each map's own tileset,
rejects blocked/non-land starting cells, and ranks nearby reviewed prop families.
Reports contain identifiers and coordinates, never ROM art or save data. These
proposals do not prove walkability, progression state or rebuilt live objects;
review the live target before recording a fixture as usable.


## Binary-hack companion overlays

Patch 0020 adds a reusable hash-locked local-ROM overlay generator and separate
Fakemon FireRed / Better Than Better Emerald 2 configs. A retail engine fingerprint
does not imply retail species, moves or type matchups. Check literal-pool consensus
against the GF header, inspect array ends, then record explicit counts and layouts.
Fakemon has 510 moves and types 23/24/25 (Fairy/Cosmic/Digitl); Better Emerald has
370 moves and a 16-bit effect field in its 12-byte move record. Both retain 411
species slots, with different names and types. Do not copy a base game's labels.

`scripts/gen_binary_hack_overlay.py PROFILE LOCAL_ROM OUTPUT.kt` verifies SHA-256,
table bounds, terminated names, type ranges, growth curves, item IDs (including
explicit reviewed aliases), and terminated type charts. It emits names, types,
move power/PP/accuracy/priority, gender and growth data. Custom move effects remain
UNKNOWN until their routines are mapped; a numerical effect ID is not proof that
retail advice applies. Four synthetic tests cover both move layouts, foreign ROMs,
invalid types and unterminated charts. ROMs stay local.

These profiles are candidates, not device-qualified compatibility claims. Confirm
the complete live-bus hash, party/HP/move/PP and battle state on the Thor, then use
the same exact-APK scenery, audio, pacing, interaction and startup gates as every
other game. A manually selected base profile is diagnostic only.


## Classic shared indoor plant recognition

Classic's active building generator imports `classic_building_specs`, not the
copied generic Emerald furniture list. Its plants occupy two cells: foliage may
be on layer 2 while the pot is on layer 1. Recognize the exact primary-tileset
subtile signatures across layouts instead of enumerating just the first room's
metatile IDs. Reject unrelated upper overlays; group placements by actual plant
and floor pixels so different secondary palettes and wall corners stay intact.
The verified local source contains 165 placements in 40 floor/palette variants.

`classic_botanical.py` adapts the same renderer-neutral 144-triangle plant used
by the other ports. `scenery_plant_mesh.json` is exported from the shared C header;
CI compares the export byte values and checks closed edges, positive volume,
bounds, and source-palette materials. The generator reconstructs each cell's
underlying layers, including flip bits, rather than painting a generic floor.
Botanical redesigns have an explicit geometry check; building pixel-equivalence
checks stay in place. A host preview is not a Thor pass. Check the exact generated
pack hash along with the engine; an unchanged engine does not qualify new art.

Classic's special partner cannot satisfy scripted field-move checks. Disposable
Strength/Smash fixtures must contain an eligible ordinary party member with the
move and badge. Preserve invalid fixture attempts separately; do not misdiagnose
an occluded or immovable target as a geometry defect before testing prerequisites.


For native FireRed/FRLG pacing, inspect `3ds_port/full.mk`: the active menu is
`src/fr_bottom_ui.c`. The copied `3ds_bottom_ui.c` warm-up code is not that port's
battle UI. A retained FireRed f32 active-phase failure had one 17.42 ms work frame
(bottom 5.41 ms, upload 1.70 ms), despite minimum sampled59.7 and zero advancing
track underruns. Do not relax the zero-over-budget gate. The next candidate uses
column-major exact circle spans; 2400 old/new rounded and circle raster cases and
2003 full/dirty menu transitions pass byte equivalence. Thor results must decide
whether that optimization is enough; host correctness alone is not a pacing pass.

## Encounter grass is separate from decorative foliage

Do not infer encounter grass from an inherited renderer's foliage IDs. Own-ROM
art and attributes show metatile 0x0D has tall-grass behavior 2 in Let's Go,
Radical Red, Fakemon, Rocket, Unbound and Dragonsden's Kanto tileset. Unbound
also uses 0x12 with behavior 2. The other reviewed Kanto 0x12/0x1A images are
tree fragments, not encounter grass. Patch 0021 adds seven hash-locked source
profiles using the shared solid grass mesh and each game's own material pixels.
These are candidates until their exact APK passes Thor tests.

All fifteen registered encounter-grass entries have now been checked against
their own ROM's behavior 2 attributes. The registry generator requires this
reviewed semantic field for kind 1, so decorative tree fragments cannot silently
be added as encounter grass by copying an earlier profile. This validation-only
addition leaves every generated runtime header byte-identical to patch 0021.

QA grass-route proposals must use reviewed kind-1 profiles and walkable map
cells. A patch of grass alone does not prove wild encounters are enabled there.
Retain failed route attempts; phone calls, defeated trainers, story state and
held encounter-reducing items can prevent a battle without a renderer defect.
Keep manual input notes with any subsequently captured battle fixture.

The broader used-cell audit found 68 unregistered behavior-2 primary cells,
many of which are tree fragments or mixed-ground edges. Behavior alone is not
a safe geometry classifier. Lazarus's starting region uses full grass tuft 61;
patch 0022 registers that reviewed image and removes Radical's old 0x12/0x1a
tree-as-grass fallback. Mixed ground variants need separate floor-preservation
review. The new registry has 36 ground profiles, with 16 verified grass entries.

Before preparing disposable interaction seeds, inspect each party's actual
format and sector checksums. Gaia and Odyssey use documented plaintext GAEM
parties; the other ten-game seeds validated encrypted substruct checksums.
Lazarus and Seaglass's current save files already contain their acquired starters.
Synthetic HM moves and engine-family badge flags are only test setup: verify
the game's own move names, PP, eligibility and actual scripts on the device.
Never convert successful seed generation into an interaction pass.

## Emerald-derived indoor plants

Do not scan an assumed full primary metatile range for indoor furniture.
Emerald's Building primary can contain only a few shared floor entries; furniture
belongs to the secondary tileset. Review actually used map IDs and match the
reviewed plant layers across real vertical pairs. Key secondary-owned profiles
by both tilesets, so an unrelated room cannot reuse the same metatile numbers.

Patch 0023 adds 85 exact-layer profiles: Better Emerald 12, Modern Emerald 15,
Lazarus 15, Dragonsden 33, and Seaglass 10. Together with the original 19,
all thirteen Android games now have recognized indoor plant profiles. Their
own colors feed the shared closed botanical/topiary meshes. This is recognized
family coverage, not a claim that every decorative plant or room was remodeled.

Lazarus and Dragonsden can put foliage on raw layer 2 and the pot on layer 1.
The runtime composites all other layers, preserving each cell's floor and wall
pixels, transparency and flips. The actual C sampler matches independent
own-ROM composites for 170 cells / 43,520 pixels; all 104 models pass the solid
geometry checks. These host checks do not qualify the new APK on the Thor.

`tools/scenery_snapshot.py LOCAL_RESUME.companion` reads the versioned location
and party-count header without touching the device. Check this before calling
a fixture a field or battle scene: the retained Rocket seed is a partyless
hideout, not an outdoor field. Preserve it, then prepare and review a separate
disposable scene. Never expose these snapshots or saves in public artifacts.

`tools/scenery_gallery.py --media RELEASE_MEDIA_DIR --output gallery.html`
checks every selected image hash and requires build references before rendering
the shared 2D/3D, season, weather, motion and battle sections. Run it only after
the release gate selects passing media; it is a media integrity check, not an
independent device qualification. It preserves published games in the manifest
and replaces stale candidate panels with their actual selected-build references.

`tools/scenery_interaction_candidates.py` combines the hash-locked map inventory
with reviewed live-object graphics. Supply the engine's actual template-kind
and banking settings. It proposes a walkable cell below each target, retaining
the local object ID, visibility flag, interaction-script pointer and nearby
same-kind count. It does not edit saves or grant an interaction pass. Check the
game's own HM/item/badge requirements before testing removal or movement, and
keep unreadable-map failures visible. This avoids repeating object-layout and
coordinate discovery for every new game.

For winter boundary probes, inspect each own-ROM map's connection list and
require walkable source, approach and destination cells. Prefer the already
reviewed field map; unused vanilla maps can survive inside a hack and are poor
default test scenes. Retain unreadable connection pointers in the local report.
Verify the actual post-walk map from the versioned companion snapshot before
reviewing snow continuity. Fixture generation alone proves neither traversal
nor visible coverage. Capture summer again to check that winter coverage clears.

Active battle qualification must retain both a connected battle and a return
to the field in the measured log. An immune first move or a status-only first
slot can make a valid encounter unsuitable for an A-only replay. Preserve the
idle encounter, then prepare a separate active fixture through normal in-game
party or move selection. Never count a stable but unfinished battle as a return.

The first Emerald-family room pass exposed an important scope trap: Lazarus
retains old Emerald rooms, but Acrisia's actual doors lead to custom rooms.
Resolve the reviewed town's warp events before selecting an indoor fixture.
Patch 0025 adds nine exact-layer palm, topiary and laboratory-plant profiles
from those rooms (113 total); the independent floor check now covers 188 cells,
48,128 pixels. Distinct source foliage midtones keep the brightest leaf sample
from washing out the model. These host checks still require device review.

For an intermittently black scene with a live HUD, retain native output-pixel,
camera and palette diagnostics; renderer activity and FPS alone do not prove
visibility. Exclude the HUD from screenshot visibility checks. Camera reset
(UI thread) and frame calculation (emulator thread) must share a transaction:
an interleaved tween reset can produce a zero denominator and persistent NaN
coordinates. Patch 0026 serializes reset, mode changes and frame calculation;
the concurrent-reset test requires finite, nonempty windows throughout.
This fixes the identified race; exact-build Thor startup/scene testing remains
necessary before attributing or closing the observed black-screen failure.

The local Kotlin before/after harness reproduced invalid coordinates in the
old camera (zero scale and NaN offsets), then completed two million concurrent
reset/frame calculations with the fixed class and no invalid window. Keep this
host result separate from the exact-APK Thor visibility and performance gates.

Disposable save loaders must stop advancing buttons once connected field
telemetry and actual field rendering appear. A fixed sequence of extra A
presses can remove the facing Cut tree before the "before" capture, invalidating
the interaction setup. Preserve each load capture under a unique name.
Select indoor and HM evidence explicitly after review; verify their exact build
and file hashes before copying room comparisons or interaction GIFs into the
shared website/repository gallery. A generated seed is never an interaction pass.

The gallery command also accepts `--repository --output README.md`; both HTML
and Markdown use the same hash-verified media manifest. Replace obsolete status
and download sections when publishing, including the builder's supported-game
list and its linked ROM-identity instructions. For seasonal comparisons, use
naturally green terrain rather than a map whose original art is permanently snow.

Seaglass reuses Emerald plant metatile numbers for framed bamboo room screens.
The Thor 2D comparison exposed this semantic mismatch despite exact layer hashes.
Patch 0027 assigns those ten profiles shape 2: closed shallow furniture retaining
the full source motif on its faces and frame colors on its sides. Shapes 0/1
remain botanical geometry. Match artwork identity, not just inherited slot IDs;
require a 2D/3D room comparison before approving any new asset family.
Patch 0028 crops the eight transparent rows above the 24-pixel screen rather
than sampling the wall underneath them. A contrasting-color render regression
ensures no face samples that padding.

Reuse checksum-linked disposable HM starting states after their target is visibly
confirmed. Stop dialogue inputs when fresh native scene telemetry returns to the
field; repeated A presses can reopen Strength's completion text. Rock Smash may
start a wild encounter: capture normal escape and return to the cleared path.
Retain failed probes separately. The sequential QA queue records job failures,
resumes only under the same APK hash, and never grants visual approvals itself.
Winter-boundary evidence must hash the clip and summer restoration, and the
actual destination must match the planned neighboring map before publication.

Select interaction fixtures from the game's connected world when possible,
not simply the lowest inherited map number containing that graphics slot.
The QA map-graph audit follows own-ROM door warps and map connections from
the reviewed field. It found better targets in Lazarus's actual starting town,
Dragonsden's connected region, and Fakemon/Rocket's active Kanto towns. Keep
seed-set overrides separate and checksum-linked so old probes remain auditable.
Missing graph paths are unknown, not proof of an unused map: Odyssey uses
scripted travel that the structural graph does not resolve. Malformed legacy
edges must also remain explicit unknowns instead of invented connections.

A collision-clear connection can still be water. Unbound's first proposed
boundary started beside its bridge and produced water-heavy footage. Probe
neighboring connection coordinates, preserve the native offset, and inspect
source artwork before creating a replacement fixture. A color filter can reject
obvious water for this fixture search; it is not an asset-recognition rule or a
visual pass. Require the actual land crossing and the same destination restored
to summer, retaining the rejected attempt separately.

Dragon's Den uses map type zero for both outdoor routes and some interiors.
The Celadon-only override lost winter on entering Route 16. Patch 0029 uses
140 explicit outdoor entries from a local visual review of all 176 type-zero
maps; 36 interiors, caves or ambiguous scenes remain excluded. The metadata-only
`android-outdoor-review.json` retains ROM and source-map hashes. The generator
requires exact agreement between approved entries and capability overrides.
The climate regression crosses Celadon to Route 16, then enters an excluded
room; winter persists outdoors and clears inside. These source reviews are not
140 Thor passes. Keep the exact-build boundary and indoor checks mandatory.

Live grass effects are separate sprites from the terrain underneath. Rocket's
short-grass effect remained green in a winter boundary replay because the old
sprite whitelist covered only the original three Android games. Patch 0030 adds
48 exact ROM/template/image matches across the ten additional hacks, using the
existing seasonal leaf shader and preserving live position and alpha. Two Ash
Gray white ground-like replacements remain excluded from foliage treatment.
`tools/scenery_effect_inventory.py --manifest MANIFEST --rom-directory ROMS
--output REPORT` locates candidate field-effect tables after validating ROM hashes.
It emits metadata, never approvals or ROM art. Review each effect's frame artwork,
including changed palette tags (Gaia), before adding it to
`android-grass-effects.json`. The registry rejects unreviewed profiles; tests
reject mismatched ROM, template or image pointers. Exact Thor grass movement
and actor-color checks remain required.

HM eligibility differs even between related engines. Lazarus and Seaglass
object scripts check bag possession of HM01/HM04/HM06 (682/685/687), so adding
moves and badges alone is insufficient. Before repairing a disposable test save,
read its own script prerequisites and corroborate pocket offsets in two live
snapshots. Their TM pockets differ (1776 versus 1936), as do SaveBlock2 quantity
keys (+0xB0 versus +0xAC). Preserve both bank checksums, original probes and
personal saves. Shared fixture preparation still requires actual use, movement
or removal, and return-to-field review on the final APK.

Ash Gray uses tools instead: its Cut script checks Hatchet (269), and its
breakable-rock script checks Pickaxe (278). Two live snapshots corroborate the
key-item pocket at 952 (30 slots), with quantity key at SaveBlock2 +0xF20.
Preserve existing key items when adding prerequisites to disposable fixtures.
Its two inventoried movable-rock entries point to the ROM header rather than a
valid talk script. A live snapshot confirms the selected rock is active, visible,
and uses the reviewed image table; it is partly occluded by the actor. Test the
legitimate party-menu Strength activation instead of calling that placeholder.
This remains unresolved coverage until the actual push is reviewed.
The shared interaction-candidate tool now excludes null, cartridge-header,
out-of-ROM and immediate-end pointers into an explicit metadata list, while
retaining unreadable maps as unknowns. Synthetic regression tests cover these
cases and ensure valid pointers remain proposals requiring gameplay review.

Rock Smash can start a wild encounter after its animation. Wait for that delayed
transition before asserting a cleared field. Let’s Go's directional command-menu
inputs selected Pokémon instead of Run; the observed companion Run button
successfully escaped. Use the shared companion control for the current Thor
layout, validate display geometry, and retain both the encounter and subsequent
field/walkthrough footage. A battle-start clip alone is not a Smash pass.

Push probes need a free destination, not merely a nearby boulder. Unbound's
initial position had a cliff north of one rock and an NPC beside another.
`scenery_push_routes.find_push_routes` accepts normalized live object positions
and collision cells, then proposes reachable approaches with unoccupied push
destinations. It does not grant eligibility or a gameplay pass. Also verify the
actual starting tile: short stick taps can turn without stepping. The reviewed
Unbound setup uses down/left 0.18-second inputs and a captured snapshot confirming
(60,8) before pushing the rock at (60,7) north. Preserve blocked attempts, and
approve only observed rock displacement plus normal field movement.

Native-clock frames must be presented on cartridge deadlines, not as soon as
scene-dependent work ends. Radical Red's battle-to-field transition changed
work from roughly 2 ms to 12–14 ms; immediate publication produced a retained
59.4 fps window despite no dropped audio or overwritten frames. Patch 0031
defers native-speed publication until its existing frame deadline, writes audio
before waiting, and excludes that intentional wait from CPU-work telemetry.
An inexpensive frame can wait up to one cartridge frame (16.74 ms) before
publication; this bounds the extra presentation latency.
Late frames remain visible and are never skipped; other pacing modes retain
their original path. Deterministic clock tests exercise battle/field work changes,
early wakes and overdue frames. The unchanged Thor timing/audio gates must pass
on the resulting APK before publication; a host clock test is not a Thor pass.

An active battle probe can lose and enter lengthy healer dialogue. Preserve that
outcome rather than assuming victory. Use B to dismiss post-battle text and allow
enough inputs for all pages; A can reopen the conversation. Require positive
scene-0 rendering in the latest two consecutive samples after connected
non-battle telemetry. Unbound briefly returns to the field before another story
dialogue; an earlier field sample cannot qualify the final state. Regression
tests in `tools/test_scenery_battle_observation.py` reject this transient return.
The reusable parser is `tools/scenery_battle_observation.py`.
Record each probe's duration in provenance
(Unbound needs a longer story-completion replay), preserving the same timing
and audio thresholds. Keep failed attempts and
select any corrected replay explicitly with its reason; recheck every original
timing/audio gate on that replay instead of accepting a screenshot alone.

Reject any post-battle connected telemetry with a zero-sized party: resetting
to the title and choosing Continue can otherwise mimic a successful return.
The battle parser has a regression for that sequence. Better Emerald 2 exposed
this during exact-candidate testing; its attack reset also reproduced on an
earlier APK and in standalone mGBA. Retain the failed evidence and investigate
the cartridge and disposable party/save compatibility before changing rendering
or accepting another fixture. A clean timing measurement does not qualify a
resetting battle.

Audit patch inputs before generating profiles or starting device tests.
RomPatcher JS uses `requireValidation`, not `validateChecksum`; unrecognized
options are silently ignored. Independently verify all three embedded BPS/UPS
checksums (source, target and patch) with `scenery_patch_audit.py`. IPS lacks these
checksums and needs separately reviewed base/patch hashes and deterministic
output verification. Do not mark `embedded_checksums: true` as validation.
The earlier Better Emerald 2 preparation used a source CRC of `1f1c08fb` where
its BPS requires `b7aca3ff`; its resulting `70823957` also differs from the
expected `5b5e4ecb`. This invalid input is held from qualification. Its retained
screenshots and failed attack probes do not establish compatibility or a bug
in the author's correctly patched game. The other six BPS/UPS expansion inputs
and outputs matched their embedded checksums in the independent audit.

Run `python tools/scenery_patch_audit.py BASE PATCH OUTPUT` as a reusable
preflight. It prints only hashes/checksum results and exits unsuccessfully for
a mismatch or an IPS patch without separate provenance. For IPS, verify the
known clean-base hash and compare a fresh deterministic patch application with
the candidate bytes. Keep invalid inputs explicitly held, preserve their failed
evidence, and list only independently qualified games in release counts. A held
game must appear in the report and public release scope; it must not inherit a
pass or disappear from the requested-game accounting.

Rocket Edition exposed a cold-start audio deficit after the steady-state pacing
checks were clean. Retained startup logs show UI/JIT work and blocking GC, two
underruns before measurement, and no further endpoint underruns during the
65-second field run. Keep that run failed: startup counters must not be reset
or ignored to manufacture a pass. Patch 0032 fills the actual AudioTrack buffer
with real PCM before native playback starts, replacing the three-quarter start
reserve. On the Thor this adds at most about 40 ms to startup priming, using
the same 7,688-frame capacity. Short writes remain queued; audio samples are
not fabricated or discarded. The existing half-buffer restart threshold still
applies once playback advances. Steady-state pacing and buffer capacity are
unchanged. Recheck repeated cold starts and every exact-APK gate; earlier APK
results cannot qualify this change.

Do not rely on the live green-hue mask for town ground at sunset. Fakemon's
Pallet Town boundary exposed secondary grass/path cells that stayed dark while
the primary terrain became snowy. Patch 0033 adds full-land recognition scoped
to ROM CRC, primary tileset, secondary tileset and metatile ID. The reviewed
source atlas excludes mixed roofs, walls, fences, mailboxes and water. Exact
RGBA plus native-behavior matches transfer only explicitly reviewed art across
Radical Red, Fakemon, Dragon's Den, Ash Gray and Rocket Edition; this is source
recognition, not device qualification. Evidence is in
`android-secondary-land-review.json`.
The registry generator rejects missing or mismatched proof, and the compiled
lookup test rejects another ROM/tileset and explicit roof/water IDs. Current
and connected-map tilesets both participate. Every resulting APK still needs
fresh Thor timing, night-boundary and media checks.

The patch33 pilot fixed the broad gap but exposed rectangular remnants in mixed
roof/fence cells. Patch34 supersedes its coarse list: 90 full secondary cells,
70 visible-ground masks and five matching primary-ground registrations. Derive
mask candidates from the visible source palette indices of unambiguous ground,
including tile flips and overlay transparency; then review the masked pixels
against the original artwork. Matching RGB colors alone can confuse structural
highlights with land. Store only reviewed row bitmasks and source hashes, scoped
to both tilesets. Preserve roof faces, fence posts, mailbox pixels and water.
The source helper is `tools/scenery_material_masks.py`; provenance lives in
`android-land-mask-review.json`. Tests reject a mask expanded into a roof and
check compiled lookups against explicit roof/fence/mailbox pixels. Do a targeted
night-boundary pilot before another full device suite; neither pilot APK is
qualified by its successful compilation or timing results on an earlier build.

Rocket Edition's Viridian Forest uses secondary tile `0x286` for a dirt path
curving around a shrub. The two bare patches in the Winter view at `(13,14)`
come from native placements `(22,25)` and `(25,25)`. The shared ground-mask
generator uses the palette indices of adjacent native path tiles for the dirt
and its edge, leaving the shrub's three foliage inks outside the mask. The
matched host replay preserves native 2D, summer Auto, state, and saves. December
Auto blends only the same path pixels that receive full coverage in Winter.

Never infer a movable-rock pass from a menu accepting Strength. The retained
Ash Gray fixture left the target at (13,31), rather than (13,30), in both 3D and
native 2D on the Thor. Its injected move produced the same stuck field pose.
That fixture cannot qualify the interaction; keep the game explicitly held
until a legitimate working fixture is established. This observation does not
establish a renderer defect or a bug in the author's normal game progression.

Use the approved native FireRed 3D build as the visual benchmark across games,
per the user's November 20 request. Compare actual device captures for plant
volume, rock silhouettes, building depth, contact shadows and seasonal ground
continuity. Shared geometry does not establish equal visual quality: the native
GPU renderer and Android software projection have different camera and raster
characteristics. Keep remaining differences explicit and require exact-build
pacing and interaction checks after renderer changes.

Patch35 follows the full-primary-ground atlas audit. Modern Emerald's path/tree
join and doorstep exposed missed secondary ground, while Lazarus's custom paving
was only partly covered by generic Emerald IDs. Add its 30 reviewed paving cells
and the exact Modern mixed-cell masks. Metatile 0x11c contains water-edge pixels
in Modern Emerald, Lazarus and Seaglass; remove it from full-land recognition and
mask its ground pixels only. Metatile 0x124 is plain sand and remains valid land.
The same proof-checked lookup supports primary mixed cells, retaining both
tileset identities. Coverage is now 91 full secondary cells, 89 mixed masks and
35 explicit primary registration proofs. Keep source atlases private; retain
hashes and row masks in the registry. The earlier candidate's timing passes do
not qualify these changes. Review targeted Modern/Lazarus winter captures and
the water-edge mask before starting another complete device suite.

Patch36 extends the reviewed source-material lookup to Kanto primary ground
behind signs and fence ends. The boundary pilot alone missed these in Fakemon's
central town scene at night. Exact artwork/native-behavior matching adds 42
full-primary registrations and 671 mixed-primary masks, for 77 primary proofs
and 760 mixed masks overall. Vegetation candidates in the private atlas are
excluded from this transfer; modeled plants keep their own rendering path.
Merge cells into an existing tileset mask group: its default case returns null,
so a second group with the same identity would otherwise be unreachable.

Before long exact-build timing runs, capture 2D, 3D and winter views of every
eligible game's reviewed scene, plus targeted boundary/interior regressions.
Review those actual device images first. A successful boundary or host atlas
does not qualify the rest of a town; the 2a6 candidate's central Fakemon and
Modern/Lazarus winter gaps remain rejected despite clean timing. This visual
preflight prevents repeated full timing suites for a known asset defect.

Building volume pilot (patch37): the native FireRed benchmark exposed Android
building artwork still lying on the terrain plane. `scenery_building_geometry.h`
emits closed hip-roof or flat-roof meshes through a renderer callback; the Android
adapter samples each live ROM's original facade and roof, with shaded sides and
contact shadows. `scenery_buildings.py` generates exact CRC/tileset/full-pattern
identities from reviewed references, with source hashes rather than bitmap data.
The first pilot covers Fakemon's two identical Pallet houses with one pattern,
plus its laboratory. It is not an all-game building rollout or a device pass.
Unknown/partial patterns retain original artwork. Verify the rendered-building
telemetry, camera-edge behavior, actor occlusion, door alignment, winter and
native-clock pacing before transferring families to other games. The closed-mesh
test checks nondegenerate faces, shared edges, height and UV bounds; the software
raster test checks clipping guards and foreground occlusion.

The exact patch37 Thor pilot rendered all three Fakemon Pallet buildings and
held 59.7 FPS in all 32 field samples, with zero application/endpoint underruns
or unshown frames. Actual movement captures confirmed stable house volume.
This is a targeted pilot, not an all-game qualification. Central-town winter
ground was continuous, but the northern dense tree rows exposed ground pixels
around unmatched canopy edges. Patch38 adds source-reviewed tree-edge masks:
1,866 mixed masks overall. Preserve foliage and trunks; flowers and shrubs are
not included in that transfer. Tests check ground and canopy pixels separately.

Patch39 extends the shared mesh to front gables, including offset peaks and
different front/back ridge heights. Eighteen exact building patterns cover
reviewed families in the eleven eligible Android games. Lazarus's cathedral is
three adjoining source rectangles, retaining its two wings and sloping central
entry roof. These are source identities, not eighteen device passes or full-map
coverage claims. The larger source capture margin needs fresh timing tests.
Keep flat-roof machinery, roof trim and unrecognized architecture limitations
explicit. Test doors, camera edges, actors, winter and battle returns before
publication. The private extraction pipeline retains source rectangles and
hashes; the public registry contains geometry, IDs and hashes, never ROM pixels.

Patch39's first all-game visual preflight exposed gable-face pixels stretched
onto Let's Go's roof slopes. Patch40 separates roof-only UV rows from the vertical
gable triangle and source-reviews the corresponding roof bands in Let's Go,
Unbound and Odyssey. Geometry tests reject facade-row UVs on either slope.
Modern Emerald's Petalburg Center is an additional reviewed pattern, bringing
the building registry to nineteen patterns. None inherits patch37's timing pass.

The latest user preference is matching 2D/3D screenshots and full-size 3D views,
not new GIF deliverables. Preserve timing, audio, battle, weather and interaction
checks. The private publication gate requires reviewed, hash-bound building
screenshots and current-process mesh telemetry for every eligible game. Device
videos can remain test evidence; public galleries and builder cards emphasize
paired stills. Use shared profile registration and reversible patch export tools
instead of repeatedly hand-editing generated headers for another game.

Patch40's Fakemon building-scene probe held 59.7 FPS after startup but retained
three audio underruns from its first two seconds. The process log also recorded
allocation GC blocking the emulation thread while parallel ROM scanners ran.
`FileLittleEndian` was allocating and copying a fresh 64 KiB temporary array on
every window refill. Patch41 reads directly into its existing window, preserving
look-behind and short-read semantics. A host allocation-budget regression scans
16 MiB after warmup and rejects the former cart-sized allocation churn. This is
a shared scanner fix, not a game-specific timing exception. Keep the failed
device evidence, test cold starts on the exact new APK, then rerun qualification;
do not reset counters, increase allowed underruns or inherit patch40 passes.

Patch41 passed ten Fakemon cold starts, but Rocket's third retained start still
reported one audio underrun without the earlier allocation-GC stalls. Patch42
gives the native 1x audio-producing emulation worker the same Android audio-thread
priority already used by `FfMusicPlayer`, restoring default priority outside that
mode. Optional ROM-feature, level-cap and player-look scans use background
priority. See [Android thread priority definitions](https://developer.android.com/reference/android/os/Process).
No buffer enlargement, frame skipping, clock change or relaxed audio gate is
used. Verify the actual worker priority in cold-start logs, repeat startup tests
and retain presentation/UI checks to catch scheduling regressions. Patch41 stays
blocked; its ten clean Fakemon starts do not qualify another game or build.

Patch42 passed ten Rocket starts but Fakemon's seventh start still underrran
during initial UI/JIT loading. Patch43 holds the core once the existing audio
buffer is primed, preserving every queued PCM sample, while the UI settles.
It requires a three-second loading reserve and a continuous second of UI
callbacks without a gap above 40 ms. The wait is cancellable and bounded at
eight seconds; a timeout remains visible and does not qualify a release.
The game timeline resumes after this explicitly logged loading pause without
catch-up frames. Audio counters are never reset, buffers are not enlarged and
steady-gameplay thresholds remain unchanged. Unit tests cover a late first UI
callback and the reserve/quiet-window boundaries. This is a startup latency
tradeoff requiring fresh cold-start, input, UI and sustained Thor checks, not
an inherited pass or a fix for an unrelated gameplay pacing failure.

Patch43 passed ten Fakemon and ten Rocket cold starts without application or
endpoint underruns, and Radical Red passed all five timing phases, including
the 180-second active battle/return test. Full-size winter review then exposed
Unbound's custom plant-base ground still green in Dresco. Candidate43 remains
blocked despite those timing results. Inspect full-size mixed-material edges,
not just the building silhouette or reduced contact sheets, before long tests.

Patch44 reuses the source-palette mask pipeline for 90 reviewed Unbound cells.
Grass palette indices 2/3/4 are traced from its own source ground cell; explicit
masks preserve water, plant bodies, bark, roofs, fences and signs. Exact source
artwork matching registers 437 mixed cells across that ROM's tileset pairs,
plus three full secondary ground cells and three full primary ground cells.
Two ambiguous source cells stay excluded. Tests protect a plant body, roof
slope and wooden sign against recoloring. Atlas images and ROM pixels remain
private; public data contains identities, masks and evidence hashes. Verify
Dresco winter at full size and the bridge boundary on the new exact APK before
repeating all-game qualification. Startup and timing passes are not inherited.

Patch44's full-size targeted capture removed the large gaps but exposed narrow
grass strips and the statue's paving background. Patch45 includes the duplicate
grass palette31 and reviewed path materials, protecting cliff faces and statue
pixels with explicit masks. It also routes the conifer's replacement ground
through the same verified-land climate mode as other ground props; the old
hardcoded color-only mode could repaint night-tinted green after the climate
pass. Eighty reviewed edge references update 118 registrations. The combined
registry now has 2,369 mixed masks and 97 full secondary ground cells. Two
ambiguous roof details remain excluded. Tests separate cliff/grass and
statue/paving pixels. Candidate44 remains blocked; retest the corrected full-size
scene before a fresh exact-build suite. Do not hide source-material gaps with
weather particles, zoom changes or smaller gallery images.

Patch45 passed all twenty targeted Fakemon/Rocket cold starts with zero audio
underruns and corrected the reviewed Unbound winter edges. A full-size Modern
Emerald review exposed grass above three hedge cells in the night palette, so
that exact APK remains blocked. Patch46 registers source-reviewed ground masks
for 0x23c/0x23d/0x23e only in the matching Petalburg tileset. Hedge pixels remain
untouched. RGBA-identity checks found no eligible Lazarus or Seaglass transfers;
no masks were guessed for them. The registry now contains 2,372 mixed masks.
Tests protect hedge surfaces; a new exact-APK full-size Modern Emerald pilot
and fresh startup, scenery, gameplay and restoration gates remain required.

Before testing patch46, diagnostic stills on blocked45 exposed source grass
padding stretched onto Let Go house side walls and bases, with narrower edges
in other profiles. Patch47 adds reusable, validated facade texture bounds and
source-hash-bound crop reviews for nine building profiles. Roof UVs keep their
independently reviewed span; geometry, collision and actor artwork are unchanged.
The closed-mesh C test now rejects any wall UV entering synthetic grass padding.
This is a source-texture correction, not a climate repaint of building walls.
Patch46 is superseded without device qualification. Review full-size summer
and winter facade edges on patch47 before all exact-build timing/media checks.

A source-palette audit of all nine cropped facades caught fourteen grass
pixels beneath Unbound's doorway on source row62. Patch48 excludes both
bottom grass rows62/63. The audited cropped facades now contain no pixels
from their explicit source ground materials. The intermediate APK remains
unqualified; this pre-device correction avoids another long rejected retest.

Exact54 fixed the archived Better Emerald town's pale path family, but the wider
north/south Thor pilots exposed a separate beige plaza around its fountain. That
APK is rejected and its captures are retained. Patch54 adds nine reviewed full
plaza cells and ten pixel masks for paving around lamps and the fountain. The
sign at 0x2e9 lies inside the apparent path atlas rectangle and is explicitly
excluded; 0x341 contains fountain water and is excluded too. Never infer a whole
rectangular tile family from its corners. Review every source cell and adjacent
material family before device timing, including mixed-material footprints.
The source preview and exact-ROM hashes are recorded in
`tools/scenery-profiles/better-archive-plaza-proof.json`. Regression checks protect
lamp and fountain pixels. This correction has no Thor qualification yet.

The private QA queue now routes Rocket Cut through its actual Leto NPC sequence,
not the unused retail HM script. The helper checks its queue ownership before
device input; earlier diagnostic probes remain retained. Public media remains
paired screenshots only; private interaction recordings contain no new GIFs.

Exact55 passed the archived Better town's three full-size ground pilots and five
pacing phases, but is rejected: Let Go's Pallet diagonal path corners remained
yellow in winter. Wider full-size reviews also found Lazarus lamp/shrub/sign
footprints and Odyssey paving outside the ground registry. Patch55 registers
seven Let Go ground cells, seven Lazarus mixed masks scoped to Acrisia's tileset,
and nine Odyssey paving cells. Adjacent water, rocks, walls and stairs stay
excluded. The three source-proof JSON files record exact ROM and cell hashes;
these corrections still require new exact-APK Thor reviews. Earlier captures
and failures remain intact; Better's timing success does not override rejection.

For future source reviews, use `tools/scenery_cell_review.py --workspace work
--game GAME --primary ADDRESS --secondary ADDRESS --ids ID ... --output PREFIX`.
Optional `--ground-reference ID` proposes pixel masks from the reference cell's
visible palette. Review every cell and preview manually before registration;
shared palette colors can belong to structures. Output PNGs stay private, and
the tool never sets approval or Thor qualification. Fixture map atlases now keep
coordinates in a JSON sidecar and show only tile IDs on each cell, avoiding
ambiguous overlapping labels. They honor the game's configured metatile mask.

Exact56 corrected Let Go's path corners and Odyssey's paving. Lazarus's lamp,
shrub and sign footprints improved, but its facade-post cells0x248/0x249 still
showed ground in winter, so that APK is also rejected. A map-wide review now
registers17 additional mixed masks and one full ground cell in Acrisia. The
overhanging trim on0x216 and posts on0x248/0x249 stay untouched. Twelve foliage
cells share the reference palette and were explicitly excluded from this ground
approval. See `lazarus-acrisia-ground-proof.json`; fresh Thor review is required.

Use `scenery_ground_coverage.py` with `--workspace`, `--game`, `--group`, `--map`,
`--reference` and `--output` to inspect all used cells around a failure in one
pass. It subtracts already registered full ground and masks, then produces
unapproved source/preview pairs with exact ROM and map hashes. It deliberately
does not treat shared palette colors as semantic proof. Review structures and
foliage separately, preserve exclusions, and still check the final Thor image.


Exact57 passed the Lazarus post-ground and Let Go corner pilots, but a full-size
Odyssey review exposed an olive ground-shadow ring around tree bases0x40/0x41.
Patch57 masks source ground palette52/53/5e/5f while preserving trunk54/58/59.
The mask transfers to11 tileset pairs only after both rendered artwork and mask
rows match the reviewed source. Ordinary green-ground heuristics missed the
gray outer shadow; include shaded ground materials in winter audits. Exact57
is rejected, all captures remain retained, and new device review is required.

Missing Android adapters remain isolated under the private native-three-android
work area. Classic needs40-byte objects and connected-template marker255; the
nine existing families retain36-byte records and marker1. FRLG+ has19 addresses
bound to literal references inside exact-matching local-ROM functions; its
rebuilt whole ROM differs, so unmatched symbols are not authoritative. Save
offsets8e0/ee0/1000 are independently instruction-checked. Own-map extraction,
source-cell review and facade audits now prepare Classic/FRLG+ building drafts.
Own-material flower/shrub profiles are separate from failed exact-art transfers.
FireRed's verified local base has425 map headers and60 tileset pairs inventoried.
These drafts have no Android device qualification and remain outside release
scope. Reuse the shared input resolver, map/cell/building review tools and
recorded proofs instead of repeating source discovery. Runtime source stays
frozen during device capture; later fixes are prepared in isolated staging.

Native adapter60 compiled but could not update the Thor installation: its
isolated branch generated a different signing key. GitHub Actions caches are
branch-scoped; sibling branches cannot restore the established upgrade branch's
key. Integrate reviewed adapters into `graphics/pokedaisy-upgrade` for installable
diagnostics. The workflow now fails if its signing key is absent instead of
creating an incompatible replacement. Preserve both APK identities and failed
installation evidence; never uninstall user data to bypass a signing mismatch.

Exact61 installed with the established signer and booted all three native games
in Android. Its full-size Classic winter pilot exposed uncovered path-corner
ground. Patch60 adds six individually source-reviewed ground cells (8,288,28f,
290,29f,2b6 in hexadecimal) while excluding signs, fences, mailboxes and trees.
Own-source hashes are in `classic-android-path-corner-proof.json`; exact61 remains
rejected, and the correction needs a new Thor test. FRLG+ and FireRed Pallet
pilots showed 2D/3D changes and covered winter ground, but are partial checks.
CI now checks the signing certificate fingerprint before compiling, preventing
another branch's cached key from wasting a full build or blocking an update.

Native Android indoor proposals now reuse reviewed geometry only after exact
foreground RGBA matches and full source/foreground review. Twelve observed plant
pairs across Classic, FireRed and FRLG+ preserve their own floor layers. Classic's
top foreground is layer2; record `top_layer`/`bottom_layer` explicitly. The
generator rejects camelCase aliases to prevent silently reading background art.
Patch59 adds these profiles to the isolated adapter branch; no Android Thor pass
is implied. Wider indoor recognition and all device gates remain pending.

The graphics/native-android-adapters branch assembles an initial diagnostic
Android adapter for Classic, FRLG+ and retail FireRed. It adds own-source Pallet
ground/buildings, flowers/shrubs, complete tree patterns and interactive-object
art identities. Classic uses its distinct40-byte object layout and clone marker.
FRLG+ addresses are bound to independently matched code ranges, not blanket
trust in a nonmatching source rebuild. Shared season/weather rendering is enabled
for these diagnostic profiles. This is partial environmental recognition, not
whole-game coverage or a Thor pass. Interiors, wider terrain, authentic HM script
tests and per-game UI persistence still require qualification before publication.

### Disposable fixtures: save layout, obedience and occlusion

Exact63 selected native Pallet winter and indoor scenes passed full-size review;
Cut/Smash/Strength pilots retain separate visual and live-object evidence. These
partial checks are not full qualification. Keep the tested source frozen and
record further findings in the private `native63-findings.md` before integration.

Read each native ROM's own 14-entry save-slot table before editing a fixture.
Classic uses a4084-byte save-block stride; FireRed/FRLG+ use3968. Zero padding can
make the wrong full-payload checksum appear valid until a flag crosses a section
boundary. `native_save_layout.py` verifies exact section lengths and all populated
banks; `warp_fixture.py` and HM preparation share it. Preserve erased banks and
old failed seeds. Corrected FRLG+/FireRed interaction seeds use `native63r2`.
The plan generator now defaults to a fresh output label and validates inputs.

Transferred high-level parties can disobey a new trainer even when their party
checksums and moves are valid. Record player and original-trainer IDs, verify
the game's actual obedience prerequisites, and observe an attack and return to
the field before a long active run. Better Emerald2's corrected badge-only seed
passed that sequence and its exact63 active run; earlier failures remain failed.
`prepare_obedience_seed.py` preserves the party while changing explicit fixture
flags. A reviewed replacement fixture binds setup deltas, old failed inputs,
new attack/return evidence, ROM, APK and fixture hashes.

A rock hidden behind the player is not proof of missing geometry. Classic's
initial Smash framing required a native2D control and one-step side view. After
removal, `record_native_removal.py` checks absence of the target object and player
entry into its tile. Strength checks separately record the push and subsequent
walkthrough; retain an incomplete first position proof instead of overwriting it.
`native_qa.py` reuses shared runners through process-local pilot registration;
it does not enable a game's publication scope. `qa_progress.py` lists retained
timing phases without promoting them to visual or full-game passes.

Rock Smash may trigger wild encounters far above a disposable starter's level.
Treat fainting or failed escape as an incomplete interaction, never a removal
pass. If correcting the fixture, verify a guaranteed-escape held item against
that ROM's own item record, preserve party identity/moves/HP and all other data,
and recompute its encrypted party and exact save-section checksums. Retain the
failed probe and use a new seed namespace. FireRed's exact66 correction uses
Smoke Ball194 (held effect37); the live escape, object absence and walkthrough
must still pass independently. This is test setup, not an APK workaround.

LeafGreen Rev 1 uses its own CRC and image-table addresses for Cut trees,
Strength boulders and Rock Smash rocks in `android-live-objects.json`. Their
indexed artwork and palette match reviewed FireRed sources. In LeafGreen, retain
the live sprite face and build shaded depth behind its opaque mask. The exact
idle-frame check leaves the source animation and disappearance logic intact.
Check a collision before the script, the real prompt and result, and a separate
walk onto the vacated tile. For Strength, verify the destination boulder as well
as the player position. Check native 2D parity plus Original and Winter voxel
views before moving to the exact signed Thor trial.

Custom interactions need their own source-bound capability profile. Ash Gray's
retail party Strength entry jumps into erased bytes; its recognized rock is used
by a coordinate-triggered story scene. `interaction-scope-profiles.json` records
its actual Hatchet269/Pickaxe278 scripts and paired Dark City scene requirement.
`custom_interaction_gate.py` rechecks exact source, media, live object removal,
player movement and both story-scene outcomes. It explicitly retains native2D
cutscene fallback and never claims a Strength push or 3D cutscene-rock coverage.
The old failed probes stay in the hold archive. A malformed map and unreviewed
secondary water-map object remain outside the reviewed scope. Eligibility for
these corrected tests is not release qualification.

`native_interaction_gate.py` independently rechecks retained push/follow-through
chains and Cut/Smash object states. Negative checks reject failed original proofs,
wrong APKs, cross-game evidence and mismatched operations. `adopt_qa_evidence.py`
can register exact completed manual captures in the queue after rechecking their
files and timing gates; it cannot replace a prior queue result or approve visuals.
Completion accounting includes native profiles still disabled for publication,
and permanent app consolidation requires all requested profiles to qualify.

Exact63 subsequently failed Route1 winter review in all three native adapters:
yellow paths remained uncovered and the live grass effect beneath the player
stayed green. Its nine successful Pallet timing phases remain partial evidence,
and cannot override this rejection. Check route grass and path families before
long qualification runs; a town-only winter scene misses these asset classes.

Patch62 adds 36 reviewed full-ground variants per native game and 199 mixed
ground masks across 52 exact matching tileset pairs. Ledge faces remain stone;
stairs, solid rock caps, fences, hedges and water are excluded from this family.
Each transfer checks rendered source art and mask identity, and each primary
full-ground registration retains its own source hash. Fifteen own-ROM foliage
effect profiles cover tall/long grass and movement rustles. New Thor review is
mandatory. `scenery_effect_inventory.py --workspace ... --games ...` and
`scenery_effect_review.py` now reuse private input resolution for future games.
Cell review accepts multiple explicit ground references; palette coincidences
still require visual exclusion of structure materials before registration.

Exact66 failed full-size Ash Gray Route12 winter review despite native timing
passes. Ground-detail cells8/9 and mixed sign/ledge/fence backgrounds were not
covered. The same preflight sweep found Rocket forest path pixels below walls.
Patch65 adds two full cells and285 exact-art mixed masks for Ash Gray; patch66
adds nine Rocket forest masks. Both preserve source structure pixels and require
fresh Thor tests. Unsupported Ash tileset compression remains explicitly excluded
from transfer. Source proof JSON records selected cells, hashes and exclusions.

Run the full game winter preflight sweep before long timing queues. A town-only
sample misses route-specific ground and secondary building-footprint materials.
The reusable cell review supports several ground references because alternate
path palettes can differ even when their colors look similar. Review masks at
full size; never treat a palette coincidence as proof that an object is ground.
Tests now pin the preserved sign face, ledge face and Rocket wall/ground split.

The all16 coverage audit also found Ash Gray had no registered building model.
Patch67 adds its own Route12 gatehouse (map3,38; source rectangle24,6,4,3)
through the existing hip-roof geometry. Explicit facade bounds exclude source
ground corners; the private source audit passes. Use the disposable viewpoint
26,10 to review the whole model and winter footprint. This is one recognized
building pattern, not all-map building coverage, and needs exact-build Thor QA.

Exact70 passed the reviewed Lazarus round-tree winter footprint, but the all-game
preflight exposed six grass pixels at Odyssey Pokemon Center facade corners.
Patch70 uses reviewed wall bounds x2..78, y48..80 on its own source-art identity;
roof UVs are unchanged. Run the facade material audit after each new crop.
A successful earlier audit covers only profiles with wall_crop_review, not every
registered building. Review full-size winter captures for all remaining profiles
before timing. No exact70 qualification or publication is inherited.

Use audit_building_wall_materials.py --include-uncropped to inspect default
facade bounds too. This found Seaglass town-house exterior ground columns
missed by the cropped-only audit. Patch71 trims one source column per side
after full-size source review, retaining interior facade and roof UVs.
All27 registered patterns now pass source-material audit; Thor checks remain
mandatory and source palette overlap alone must never choose crop bounds.

Exact75 passed all16 building preflights and audio20, but its later Let’s Go
winter field capture exposed grass on the laboratory flat-roof edge. Wall
audits cannot certify roofs: the lab source has exterior ground at columns
0/111, rows32..47. Patch75 adds independent roof_left/roof_right profile bounds
and clips that roof to columns1..111. The expanded flat-roof material audit
also found four ground corners in Dragon’s Den apartment row8; reviewed roof
sampling now starts at row9, retaining its rim and chimney. Both source-art
identities are pinned in roof_crop_review. Never automatically choose crops
from palette overlap. Run the audit with --include-uncropped, and inspect both
Let’s Go house AND laboratory plus Dragon’s Den roof at full size before long
timing. Flat-roof audits do not certify sloped roof/gable UV interiors.
Exact75 is rejected despite passing Radical/Unbound pacing; no new build
inherits those tests. The original Thor APK and data were hash-restored.

## Gen 1 rail and grass pilot

The standard overworld blockset probe still gates conversion. Full
`52 52 52 52` cells match the cartridge's encounter-grass tile. Four free-standing
tufts now replace the projected grass pattern with three shaded blade columns
at staggered depths. The game's original movement and encounter logic remains
the source of gameplay state.

Rail cells use only the reviewed `10` vertical rail, `20` horizontal rail,
`21` post, and `23` base tile. The complete 2×2 signature must match that
family, with at least one rail or post tile. Existing timber posts now have
a broad solid base and a narrower cap. Validate wood posts at Pallet and the
pipe and encounter variants on their own fixtures. Original flat mode requires
pixel equality. Live Cut swaps in the Red overworld replace the target with
ground, so a stump must come from reviewed stump art rather than a synthetic
Cut remnant. These changes have no inherited Thor passes.

The FireRed follow-up records seven exact metal-fence and cut-timber metatiles
from Pallet Town, Route 1 and Viridian Forest in
`tools/scenery-profiles/android-small-fixtures.json`. The upper layer contains
the modeled prop and the lower layer is complete. The renderer retains that
live lower layer through the climate pass and samples two live colors from
the prop. The generator requires both tileset pointers and separate source
and floor hashes. Mixed architecture and unreviewed variants retain their
source appearance. Include a winter close-up of the original patterned ground
before timing this candidate.

Red Route 1's fixed tree border also uses the live `40 41 50 51` pattern.
The earlier renderer recognized `2a 2b 3a 3b` only, leaving two flat,
high-contrast rows beyond the new grass in the full-size Thor captures.
Patch 0099 models the second tree family with a trunk and stepped canopy.
The same Route 1 host replay retained identical 2D frames and removed the
flat bands in 3D. Keep the rejected APK and its full-size winter screenshot.

The next fixture expansion uses the same shape records for Radical Red,
Fakemon, Rocket and FRLG+ only where composite art and the original floor
both match FireRed. Let's Go's Pallet posts have their own exact wood and
floor hashes. FireRed's coastal steel posts include horizontal, vertical
and corner runs. A connected map uses the same geometry only when both
of its tileset pointers match the current map. The generated fixture table
is grouped by ROM and tileset pair, so a field frame only scans the current
pair's IDs. The source audit checks all 121 registered entries.

FireRed and FRLG+ also use metatile `0x0d` with native encounter behavior 2.
That art includes the blades in its lower layer. The replacement floor uses
the compatible local lawn material `0x11`, with matching base palette and
its own hash. The grass blade model and the original encounter mechanics
share that placement. Retest dense grass before any release.

The full-size FireRed Viridian winter comparison exposed a bare dirt strip at
the gate. Metatiles `0x199`, `0x28c`, and `0x293` have steel in their first
eight rows and path or lawn in the last eight. Apply the ground mask only
to the lower half of these exact tileset variants. The mask review stores the
source image hashes and retains the rejected signed candidate screenshot.

## Runtime roof-material pilot

Patch 0102 adds a native 256×256 authored slate relief texture to the recognized
Gen 1 Pallet roofs and the verified FireRed Pallet building volumes. World-aligned
surface coordinates keep the material fixed during movement. The GBA path checks
the triangle normal before sampling it, so vertical facades and gables use their
existing art. The texture is generated once on the render thread and uses one
byte per texel. Fixture comparisons can compile the same authored pattern at
16×16 with `VOXEL_ROOF_TEXTURE_SIZE=16`. Keep the view and display filter matched.
Record texture size, target size, and display filter independently. A roof pilot
covers only the named scene and asset family.

Patch 0103 extends the material to the complete Gen 1 house signatures and to
the generated GBA building registry. The GBA path waits for the cartridge CRC,
both tilesets, and the full building footprint before applying the material.
The material keeps the source palette and leaves vertical wall faces alone.
Review roof anchors in both 2D and 3D, including the cathedral and Seaglass
house. Track full-size roof evidence separately from the earlier outdoor smoke
captures and verify it on the exact signed APK.

Patch 0104 samples the season at the start of each automatic weather slot.
This keeps an active front stable when a calendar season begins partway through
the slot. The seasonal palette still follows the current local date. The
natural-front QA predictor selects the matching algorithm from the APK's
source revision.

Patch 0105 extends cartridge-clock presentation and buffered audio to supported
Game Boy profiles. GB and GBA have the same cartridge frame period. On the
2954bcf Thor pilot, Red stayed near 59.0 FPS when the 118 Hz display drove its
cadence. Keep the same strict field and battle gates and retest both 2D and 3D.

### Shared scenery tests for the next pass

- Join only adjacent recognized Gen 1 post cells. Two depth-tested wood rails
  connect their posts while openings and unrecognized cells keep their source
  layout. The host comparisons cover English Red, Japanese Green, and Japanese
  Yellow.
- The GBA small-fixture registry adds 526 exact tileset and metatile matches
  across the ten expansion titles. Preserve a sign's live face and opaque
  footprint. Keep fence joins and stump clearances tied to reviewed art masks.
  Re-run the source generator and inspect the resulting geometry before using
  an unrecognized variation.
- Sample 256×256 relief on known outdoor floors. The 16×16 control uses the
  same repeating pattern. GBA ground recognition checks cartridge CRC, tileset
  pair, reviewed source signature, and aligned source pixels. Mixed facade,
  shoreline, and doorway cells retain the existing material. Regenerate the
  lookup with `tools/gen_hd_gba_ground.py` and
  `tools/scenery-profiles/android-ground-surface-source.json`.
- FireRed's exact front Pidgey battle fixture has a depth-tested sprite
  volume and protected native HUD. It keeps normal output when other layers,
  clipping, or sprite changes invalidate the verified ownership checks.
- English Red's verified Charmander Fight scene uses the same volume mesh.
  Its Game Boy path verifies the final native window rows and sprite ink
  before applying the volume. Verify move selection, the attack transition,
  and return to field on the signed APK.
- The shared Pallet water effect shades only verified water pixels. Leave the
  original shoreline, animations, and collision in the cartridge. Check actual
  movement and Surf, then inspect the water at full size.
- Keep the existing camera pitch. Three 480×271 host runs of the lower pitch
  used 9.93–10.62 ms per FireRed frame, compared with 8.04–8.60 ms at the
  current pitch. The lower view exposed more of the map border.
- Both engines report the monotonic particle clock and native weather
  suppression during successful 3D field rendering. Confirm this protocol
  at 1× and 2× using a real weather boundary and exact device logs.
- Generate the type-6 ocean-route climate entries from verified local
  cartridge headers with `tools/gen_scenery_ocean_routes.py`. The runtime still
  reads the current map's weather and checks for native weather objects.
  Underwater, cave, and indoor map types keep their existing classification.

### Follow-up recognition and geometry

- The Game Boy battle registry checks exact cartridge, window ownership,
  source palette and front ink fingerprint. Charmander has a verified host
  fixture in all 23 revisions. The full 151 front species have verified
  host fixtures for English Red, Japanese Red and English Yellow. All
  remaining revisions match every compressed front source of one of these
  three groups. Share only art lookups. Keep each revision's live palette,
  ownership and text-window checks. Four native front fixtures per revision
  confirm state and 2D parity, with screen changes confined to the sprite.
  Keep tutorials, move menus, flashes and unmatched subjects on their native
  path. Use native fixtures to verify attacks and return to field separately.
- All 16 GBA opponent fixtures now have exact CRC, affine origin and
  source ink registrations. The host checks live palettes, adjacent 3D
  sides, unchanged 2D frames and battle state, and unchanged HUD pixels.
  Additional species, rear views, battle trainers and device motion are
  separate coverage items.
- World-actor contact shadows use approved floor cells at the actor's
  current elevation. Shadows stop at a material or height boundary.
- Unbound's Dresco crossing and Modern Emerald Route 104 have separately
  verified upper decks over water. The support meshes keep the native deck,
  steps and collision. Unbound's crossing and Modern Emerald's post-battle
  crossing both match native movement on the host.
- English Red and Yellow have two Route 12 boardwalk spans with under-deck
  supports. Match both live apron and deck signatures. The disposable crossing
  confirms native movement and identical 2D output.
- Rock Tunnel contact shadows are limited to source-owned bare cave floor by
  tall rock faces. Eight verified exact maps cover FireRed, FRLG+, Fakemon
  FireRed and Rocket Edition. The shadows require the native Flash flag and
  level. The unlit renderer frame and the native 2D controls remain identical.
- Lazarus's Acrisia hedge mask admits only the 13 source texels confirmed as
  grass gaps. Preserve the separate source stone and bark. Review the full
  winter frame on Thor before accepting the fix.
- Exact Game Boy scene logs report native battle state, field confidence,
  voxel draw state, coordinates, and cartridge identity. Use them to verify
  a projected return to field even where localized companion telemetry is
  unavailable.

Track large terrain and small scenery separately. Route steps, slopes and
ledges, mixed surfaces, shore and waterbeds, doorway thresholds, mailboxes,
posts, fences and decorative props each need source variant counts and
representative play evidence. A roof, field or cave sample leaves other
variants open. Map-owned and live interactive variants must be checked
separately so removed objects do not reappear in the projected view.

### Terrain and small props after the first library pass

- Active release QA covers 19 English-playable profiles. Test the 16 GBA
  titles and English Red, Blue, and Yellow. Historical localized measurements
  remain separate from this matrix and carry no release qualification.
- `tools/audit_scenery_terrain_transitions.py --workspace work --runtime <snapshot> --output <private-folder>`
  records exact map references, native map words, and the renderer's height
  delta for each east or south boundary family. The first 16-profile scan
  validated 8,989 map references, with 41 map headers still held. Classify
  the underlying art before adding geometry. A height boundary can be a
  footprint, bridge, or special movement layer.
  Add `--group-art` to index visible height changes by exact oriented tile
  art, palette, layer order, map type and native flags. The first run found
  58,238 exact art groups. 6,508 had matches across multiple GBA profiles.
  Reuse these matches to reduce source review. Each admitted family still
  needs native behavior and full-size scene checks.
- Use `--recover-layouts` for headers with invalid direct layout pointers.
  The audit requires a uniquely matching native layout-ID table checked against
  independently validated maps. These layouts restore 37 entries to the source
  inventory across Ash Gray, Better Emerald 2, and Rocket Edition. For exact
  Unbound CRC32 `4b3d4957`, the offline inventory bounds group 42 to its single
  map. Three former holds came from the following FireRed pointer vector. The
  corrected inventory retains all 645 valid Unbound map references and preserves
  its tileset and metatile counts. The initial scan figures above are historical.
  Ash Gray CRC32 `63478921` has a legacy 3/70 header whose layout pointer
  leads into event data. The exact native door route enters playable room 3/71
  and returns through the same door. Retain 3/70 in the audit as an invalid
  source row. All literal script matches were inherited from base FireRed,
  whose map bank ends before 3/70. Reopen reachability if a native script
  with a computed destination is shown to enter the row.
- Native input then confirmed both Rocket doors into layout `315` and the
  Landsend City door into layout `59` in Better Emerald 2. Keep the paired host
  warp, destination layout pointer, arrival coordinates, and state controls.
- The shared Gen 1 sign and Cut-tree profiles use exact live metatiles.
  Red and Yellow host replays used the native Pokémon menu to clear the
  tree and cross its former tile. Source audit covers all 23 revisions.
  The two Route 12 boardwalk spans also match all 23 exact sources.
- Five exact GBA Route 1 layouts admit only recorded south-jump ledge
  signatures with the original collision flags. Tested native movement
  jumps two tiles south and blocks the reverse traversal. Five GBA games
  also have physical cliff-foot relief in their two Flash-lit Rock Tunnel
  maps. The unlit cave remains under its original darkness mask.
- Reviewed GBA flower profiles use layered cupped petals and two closed
  leaf shapes with original live palette colors. Matched host replays show
  the revised bloom in Classic, FRLG+, FireRed and Emerald-derived fixtures.
  The native 2D renders stay byte-identical.
- Red, Blue and Yellow home and Viridian Mart replays verify source-matched
  doors, stair landings, beds, tables and the counter. The original routes,
  collision, and clerk sequence stay intact.
- The Acrisia cathedral benches and the Dresco monument use source-owned
  four-cell and sixteen-cell footprints respectively. Restore their native
  ground before drawing depth and keep palette, material classes, and live
  actors intact. Inspect winter at full size after restoring the underlay.

### Wall and Pokémon detail

Exact wall masks limit the 256×256 materials to source-owned surface texels.
Host fixtures cover all 19 English games with a 16×16 matched control. The
Android marker reports the source atlas, target, and count only after a visible
sample. Keep the original door and window marks and review their borders and
the winter floor in the same scene.

Pokémon Detail uses the same native opponent ownership table as the existing
volume renderer. English Red and FireRed were the signed Thor pilot. Host
replays extend the same front renderer to representative opponents in all 19
English games. Classic's reviewed alternate pose table keeps its native
animation. Each target still needs its own exact device check. HD uses a 2×
triangle raster and a 256×256 relief texture at the native battler's position.
Standard keeps the existing native-size 3D path, and 2D uses original output.
Nearest presentation is required for this pilot. Match the same APK and battle
between the three modes. Record source art size, material size, projected
target, upload size, and display size separately. Keep HUD and native fallback
frames exact and time both modes on the Thor before broader activation.

Player-side HD uses independent live art, palette, position, and ownership
guards on the six enrolled Red, Blue, Yellow, FireRed, Classic, and FRLG+
fixtures. Check outside the individual front and back regions when both
render. A visible front cannot stand in for a hidden or untested back pose.
Radical Red and Unbound share 123 exact normal-palette Kanto fronts in the
host inventory. Keep each game's native anchor and require live matches
before drawing. Distinct sprites and unreviewed palette or animation states
keep their original paths.

The field atlas also supplies exposed rock detail to exact Route 1 ledges
and Flash-lit Rock Tunnel feet. Native jump, collision, darkness, and 2D
controls remain the source of truth. Viridian Mart counters share a
limestone atlas across the three English Gen 1 games. Run handheld probes
with Android's SGB borders disabled, assert the native buffer size after
loading the fixture, and keep any text and clerk interactions intact.

The shared GBA waterbed material applies inside the existing admitted water
mask. It samples a world-aligned 256×256 sediment atlas along the shallow
band. Keep the first two native edge pixels, wave and reflection passes, and
dry-ground mask intact. Check the native Surf and dismount sequence alongside
the winter shoreline before taking device credit.

Reuse native source ownership when extending an asset family. The Viridian
fence generator registers connected steel faces and endcaps on five exact
cartridges. Tests walk both approaches and compare collisions, winter cover,
and native 2D. Radical Red's Pallet and Viridian foliage and lawn require
their own map, tileset, and native-cell matches. Unbound's Dresco turf includes
four separately framed outer faces as well as the central strip.

Gaia's submerged rock profiles distinguish isolated source formations from
the connected reef. Test the wide 480×271 crop before reviewing the standard
view. Only a water pixel immediately below a visible adjoining reef face can
receive the guarded one-pixel continuation. Keep exposed wave pixels, the pier,
and nearby formations under independent controls. Three northeast golden
outcrops use the same connected geometry with their own source boundaries.
The white shoreline junction retains its separate ownership review.

Let’s Go shares the Kanto rock-contact bevel in two native Rock Tunnel fog
maps and one weather-free cave. The exact room, tilesets, weather and event
state select the cave profile. Preserve FireRed's separate Flash gate and
check player, ladder, items, route traversal and native 2D in matched replays.
The illuminated Rock Tunnel floors on five source-matched cartridges sample
the shared 256×256 ground atlas. Verify the same room and exact Flash fixture
when reading the cave floor marker. Unlit cave and native 2D marker counts
must stay zero. Keep the wall-foot geometry and floor sampling as separate
checks.

The bridge generator now admits the source-owned Route 120 span in Modern
Emerald, Seaglass, and Better Emerald 2, plus one native Ash Gray crossing.
Validate each deck's exact approach and shoreline words and keep its native
movement, deck art, and water pixels intact. Modern Emerald and Seaglass
also share the independently matched Route 119 deck and ocean underlay.
Test the two route fixtures separately.

The Lazarus bridge pass uses the playable local crossings on maps 0/79
and 0/82. Their source has separate plank, rail, timber support, and foam
layers. Regenerate the exact profiles with
`tools/generate_layered_bridge_profiles.py --workspace <workspace> --header
<generated header> --report <private audit>`. The renderer checks the ROM,
layout, tilesets, and complete map-word rectangle before lifting the
native rails and piers. Palette slot 49 retains the native foam. Test both
crossing directions, winter foam, and the 256×256 deck material separately
from the geometry. Map 0/82's lower deck row is the verified crossing.
Stock maps 0/34 and 0/35 still lack a valid native Continue fixture.

FireRed's original 151 player-side poses use the native species slot, exact
art and palette fingerprints, and measured standing anchors. The shared batch
compares six native, Standard, and HD replays per species, including serialized
state and the untouched opponent and HUD. Pikachu and Gyarados have separately
reloaded Thor fixtures. Ash Gray, Rocket, Fakemon, and Gaia use their own
source-specific settled battle fixtures. Match the live pose as well as the
outside pixels. Gyarados has two measured settled bob positions, and its
short transition pose retains the native rendering guard.

English Red, Blue, and Yellow share source-owned field actor relief. The live
object must match a native source pose before the renderer adds edge depth.
Check the walking player and moving Pallet Girl in each game, plus Yellow's
Vermilion Gambler and native dialogue. Actor relief uses the native palette.

Native GBA player and NPC relief shares owner checks across all sixteen
cartridges in the scripted host scenes. Gate it on a live palette and pose
match, window visibility, and native object ownership. Match the native walk
index and exact source frame spacing for each engine. Retain unresolved hidden
or unsupported poses. Test same-ROM darkness and another cartridge as fallback
controls. The parquet-room exit mats use a separate
256×256 textile material for the exact red-pile footprint, keeping cream
borders, exit behavior, and indoor climate unchanged across nine games.

Interior plaster detail uses per-room north-wall masks on four cartridges.
Keep alternate trims, menu overlays, and native door exits under control. The
shared dry sand cliff profile samples the authored rock face and 256×256
ledge material across five cartridges. Match exact height, direction, map,
and metatile data. Trace Ash Gray's upper canal wall separately and preserve
the authored caps and waterbed through both automatic and winter captures.

Classic, Better Emerald 2, Modern Emerald, and Dragon's Den share the
256×256 material for source-matched Strength and Smash rocks. Require the
exact native object graphics and palette. Pair the head-on capture with a
side view when an actor or follower occludes the rock. Follow the Strength
object through its new tile, then use a separate Smash fixture to verify
the native object disappears and the player can cross its tile.

Gaia and Let's Go share source-owned Kanto opponent fronts. Require the
game's native live art, palette and anchor before drawing. Preserve the
opponent's native animation and test the HUD and player-side pixels in
matched 2D, Standard and HD frames. The three wrapped Let's Go anchors use
the native signed screen origin. Clip only after matching visible samples
and keep off-screen rows, adjacent layers and alternate palettes guarded.

Unbound's twin orange flowers share the native primary tile and turf across
sixteen reviewed tileset pairs. Preserve petal and center colors under
seasonal coverage. The separate native snow tile with the same numerical ID
has a different primary tileset and keeps its own art.

For Hoenn Routes 119 and 120, the shared high-resolution timber material
samples only source-owned deck pixels. Verify the two approaches, center
deck, source water and native movement together. Ash Gray uses a different
deck and remains a control for the Hoenn material profile.

Viridian steel rails and posts sample the metal material on five exact
layouts. Check both approaches, collision, and an unenrolled map on the
same cartridge before admitting another fence profile.

In Ash Gray's Route 12 canal, the seasonal policy follows native water
ownership through mixed green palette waves and waterfall cells. Test at
the observed local time as well as winter. On the north map connection,
the two lower rock faces must sample their native cap art and remain clear
of neighboring wave pixels.

Gaia's outer southeast rock uses a separate six-cell source shape. Check
the edge-cropped and centered views alongside the white shoreline rock, the
nearby gold edge, the pier and the connected reef.

Keep winter tint on the exact dry top fragments at Safari. The two native
terraces share sand and trim in a single metatile. Check the trim, stair
breaks, and rock-face texture separately at standard and wide zoom.
Radical Red's Kindle Road uses separate per-pixel masks for dry sand. Match
the complete source word, layout and map, and preserve the animated blue
surf and yellow wet rim.

The shared clear-cave skin uses its exact layout and native lighting state.
Verify the dry floor and wall feet, preserved stairs and rock cues, and
native walking. Keep the independent Flash-lit and unlit controls for the
other source-matched Rock Tunnel layouts.

Modern Emerald's Petalburg NPC and Let's Go's Pallet NPC need their exact
source poses layered on top of the existing live owner checks. Seal a
restart-stable native fixture before hardware review. Treat the Let's Go
roof flyer as a separate occlusion case.

The roof flyer keeps the native-visible foreground face where a roof hides
the projected geometry. Check the bevel inside that silhouette and retain
the roof's depth around its edges.

Radical Red and Unbound use exact normal-palette Kanto and Johto opponent
rows. The cartridge-specific rows use the same live source checks as the
shared set. Confirm one stable native encounter per new source cohort and
keep shiny, transformed and unreviewed Unown forms under their existing
rendering guards.

The HD GBA opponent front uses the source texel carried by each projected
surface sample. This keeps the relief texture aligned with the moving sprite.
The broader light follows the silhouette and preserves native palette ownership.
Compare Venusaur and clipped Zubat to verify the projected outline, HUD and
opposing sprites, and repeat the alternate-form guard in Unown scenes.
English Red, Blue and Yellow use a lower shading strength on the verified
opponent front only. Repeat the native palette, dark outline, battle text, rear
sprite and trainer transition checks before adding an alternate Game Boy path.

The cut-timber profiles share the source-owned bark and cut face across
the five verified cartridges. Inspect both approaches and test collision.
Keep the nearby floor, steel, and native 2D clear of the timber treatment.
For the Viridian railing, match the complete native five-word run before
joining its paired timber posts. Keep the nearby separate end post and gate
opening in their native positions.

Separate wet shoreline tiles and native foam from cliff faces in the
marine profile. Gaia's boundary rocks use their declared neighbors and
native strip words. Kindle Road shares the source-matched reef geometry
while keeping the wet beach projection at the live water level.
Gaia's northwest reefs in the native east connection use the same primary
art and palette as three registered shape families. Verify both resumed Surf
views and the native boundary guard. Keep shoreline and separate outcrops
outside those six exact owner groups.
The same ownership table covers three verified southeast reefs. Verify native
Surf across the reciprocal connection into map `3/26` from both directions of
approach. The renderer must retain the same recognized reefs after the map loads.
`tools/generate_gaia_reef_profiles.py` inventories the three shared shape
signatures against the exact private source proof. It emits the native neighbor
ring, preserves the first nine reviewed rows, and retains a list of border
footprints with incomplete rings. Check both connected map directions and
sample remote clusters before admitting generated rows.
The southwest mixed reef also requires its native rim and two lower reef
companions. Use the matched 480×270 Kindle zoom capture when reviewing the
southwest cliff foot, since a narrower viewport excludes that part of the shore.
At the dry cliff toes, sample the original indexed lower ground through the
transparent stone layer. The same RGB appears in an animated wet slot, so snow
coverage requires native layer ownership and the exact source word.

At the Fresco Isles bridge on Lazarus `0/82`, the middle pier run shares
its lower water artwork with the river tile immediately south. Match both
words before aligning their presentation heights. Retain the pier timbers, native
foam, and deck collision. Repeat the unaffected bridge `0/79` as a control.
The two bridge approaches also blend snow onto verified visible dry sand under
props. Require the live native sand pigment and the source pixel mask together
to preserve the animated water between frames. Check the outdoor walks and the
native doorway into the Pokémon Center as an indoor negative control.

Safari's wide trees use a three-column source cohort and a low, broad
canopy. Verify the six native metatile words, the lower floor, the player's
silhouette, and collision at the first canopy row. Keep separate holds for
different crown and trunk patterns and incomplete edge shapes.

The complete mixed crowns at interior column `45` use a verified layered
reference to recover floor only under native leaf, shadow, and bark pixels.
The taller canopy and trunk preserve the original neighbor strip and avatar
occlusion. Test the centered and near-east views together. The partial crown at
row `29` is a remaining source case. The native repeating border uses its own profile.

The regular central cohort at row `32` also uses a deeper crown and a raised
trunk. Only the original opaque tree footprint receives reconstructed floor,
using two ground colors from the native palette. The revealed floor is an
approximation because the source stores baked crowns. Compare with the volume
option disabled to check neighboring visible floor and collision.

The larger Safari pass uses the same closed canopy mesh for complete regular
and alternate source patterns. Match the six native cells per crown and the
repeating southern border phase before replacing the painted tree. The verified
dry path at the east fixture uses a separate exact nine-cell snow mask and
the same seasonal fade as the surrounding ground. Partial canopies and corner
periods stay open for review.

The mixed layered follow-up binds three lower-floor variants to seven exact
placements per cartridge. Compare the central, west, and north views and retain
the neighboring foliage. Baked-side substitutions have their own source art.
The final Safari map row has twelve repeated three-tile crown tops per
cartridge. The shallower mesh preserves ownership of the neighboring border.

Gaia's coastal hedge crowns and trunks use exact upper and lower source masks
and their native ground height. Confirm the hedge close-up and crossing separately.
The Sabulo reef foundation pass matches complete dry rock components and the
west mixed reef's indexed wet layer before replacing rectangular terrain
faces. The east split reef also retains its narrow, source-indexed stone wall.
Check open water motion and the individual shore variants separately.
The wet shoreline follow-up distinguishes fully wet south edges from real dry
sand ledges. The boulder and pebble profiles return the scenery to its native
land height. Use the same Surf dismount and the blocked step beside the pebble
as interaction controls.
The next pass covers all 186 complete upper-and-lower hedge pairs in Sabulo
Cross's three connected groups. Cull offscreen geometry and keep the remaining
baked and overwater art on separate masks. The 16 flattened crowns match the
layered source, and the 14 overwater tops keep native wave samples beneath.

Batch work by exact source art and renderer family. Use the source inventories
to check mapped variants and representative Thor fixtures to verify the
family in both engines. Run the complete cartridge field matrix alongside
targeted changes within one signed-app session. Keep the full release checks
on the same exact candidate.
At Kindle Road, the three reviewed corner profiles use rock-side pigment on
their extruded faces while preserving native surf colors and dry snow masks.
The eight shared woven tabletop scenes sample their HD material only on the
verified top cloth. Odyssey samples the shared texture pipeline with its own
wood mask on the rail and feet. Keep the dish and rug pixels unchanged.

English Red, Blue, and Yellow use the shared cupped flower mesh at the original
animated flower quadrant. The native 2D path and masked overlays retain their
own rendering. The source-lit Youngster and Viridian Mart's clerk and Youngster
each require their exact art and ownership checks. Keep shop dialogue, the
battle HUD, and unverified actor slots on their existing path.

At Kindle Road's four reviewed cutouts, sample the live shore under the rock
side and fade its contact shade toward the original water rim. Keep the
overhead snow mask and unaffected wave phases.

The shared 256-pixel waterbed sampler now supports native English Gen 1
overworld wave quadrants. The audited cohort covers 23 maps per cartridge.
Use Route 12 in Red, Blue, and Yellow to check visible runtime samples and the
native 2D control.

Exact floor layouts admit 88 additional parquet rooms across nine GBA titles.
Five replay scenes cover the newly admitted mask shapes. Check each native
room and warp exclusion in the registry and retain the old exit-mat guards.
The offshore reef registry shares two complete 2-by-2 shapes across seven GBA
titles. Admission requires matched source layers, palette, and a complete
native water ring. Mixed shore and boundary cases remain separate.

The Lass and six GBA battle rear bindings require exact cartridge art and
palette identity. Check native and standard controls, the visible rear
position, and the image outside the owned battle sprite regions. These scenes
can run in the same signed session as parquet, reef, and Gen 1 water fixtures.

Safari's shared junction art uses separate root and tuft masks across 19
placements in each of four cartridges. Preserve the adjacent canopy tips.
The Sabulo Cross profiles connect 96 native moving-water edges, use authored
stone on 23 cave feet, and bevel the original sand support under its island
boulder. Review the far, mid, and island approaches for clipping and surf.
For the angular indoor pot family, connect the modeled foliage and pot with
a tapered stem that remains visible at the handheld's render resolutions.
Keep the native dry top visible at Kindle Road and bevel only the source-owned
synthetic lip over the moving water.

Use three matched scenes as the art direction references. In English Gen 1,
replay Route 12 at (6,11) for the deck atlas, raised caps, and open balusters
over native moving water. Review FireRed Pallet Town at (16,14) for scale,
contacts, occlusion, and the readable path to the laboratory. Use the verified
FireRed Pikachu rear fixture to compare native, standard, and HD battle
presentation. Modern Emerald's Treecko rear uses its own native battler count
and positions with exact art and palette guards.
Modern Emerald's 27 additional rear species in patch 0580 use exact native art
and palette identities with settled idle y ranges. The old one-row send-out
position missed half the native idle frames; 1,320-frame warm traces and 48-frame
renderer replays checked the new bounds while keeping 2D, Standard, HUD and
emulated state unchanged. Species 312 remains a separate command-readiness
hold. Three representative physical battle plans for species 12, 117 and 448
must pass on the exact signed Thor APK before device or family credit.

Record texture source, render target, and display filter separately. Keep the
standard camera unless a lower view passes the handheld's readability and
pacing checks. Run these scenes together on the signed candidate and verify
the source-bound scope before transferring the art direction to other maps.

The Safari junction's baked leaf crescent uses the audited leaf palette slots
and leaves the attached lower crown rows in place. Gaia's cave apron uses the
native sand material on three owned vertical faces. The FRLG+ Kindle waterline
keeps its native sea border and mixed reef water on the water plane. The cliff
and dry beach keep their separately defined ownership rules. In battle, bind
Lazarus and Seaglass rear sprites to their individual native descriptors, art,
palettes, and positions. Use the paired runtime controls for each receipt.

The stock Kanto rear registry is shared by FireRed, Ash Gray, and Rocket
after matching all 151 art, palette, and placement records per cartridge.
FRLG+ retains its separate rear recognition and pose bounds. FireRed and
Fakemon Kindle Road use the source-checked level water plane for the same
native water and reef layout. FireRed Pallet's lab and two homes cast a
graduated contact shadow onto their source-verified receiving ground.
The shadow preserves facade and door pixels and writes no depth.

The layered Safari crown masks now clear the source-owned outer leaf ink only
where the existing crown mesh replaces it. FRLG+ Kindle uses native stone
rows on verified south faces and preserves live waves below wet beach edges.
The Gaia apron bevel exposes the original water at the lower clipped corners.
Reuse the Pallet contact shading on 11 exact matching buildings in FRLG+,
Fakemon, Radical, and Rocket Edition. Rocket's lab retains its source-specific
handling until its distinct facade has a separate match.

Rocket's Pallet lab keeps its native façade palette. Patch 0340 shares the
grounded eave shadow because the complete building footprint, indexed art,
elevation, exact receiving words and opaque native receiving surface match
FireRed. The fixture walks from (12,5) to (12,13) before comparison. Host
controls showed the lab receiver changing in Auto and Winter with the same
player movement, saved-state contents, FireRed control and Rocket native 2D
pixels. The ARM64 renderer compiled. The successor needs its own signed Thor
capture and visual review.

Patch 0341 treats the matching FRLG+ Kindle Road reef as one connected
water-level object. Its two upper metatiles each contain native shoreline
rows and part of the reef. The exact surrounding words protect the shoreline.
The shared model owns all 90 upper-layer reef texels, including the two
FRLG+-specific chamfer texels. Its lower material comes from each metatile's
native layer. Host replays compared both seasons, a later wave phase, native
2D, an unaffected FireRed control and a walk to (13,121). The previous solid
blue face cleared in the matched host view. Keep this open for exact Thor
review and retain prior holds for other Kindle Road shore cases.

Patches 0342–0345 share four verified source patterns. FRLG+ uses native
stone detail on the two south faces revealed by the lowered Kindle reef.
Lets Go uses the Pallet lab contact shade on its own seven-cell receiving
row. Gaia tapers the Sabulo apron and fades its bottom face into the live
sand and water while keeping the authored cave approach. The Safari
projection clears native ink at the edges of already modeled crowns in
FireRed, FRLG+, Fakemon, and Rocket Edition. Host pairs retain native 2D
and verify scene and movement identity. Signed Thor review is required
for the visible result and remains scoped to the tested scenes.

Patches 0346–0351 extend the English scene fixtures. Petalburg preserves
native-visible player pixels on the verified east path while retaining the
roof occlusion behind the house. Eleven Gaia reef tails use original live
waves. Four Safari profiles share source-owned crest and shrub volume and
exact winter soil masks derived from native palette slot 190. The soil
control reproduces Pokédaisy's day/night tint and preserves the original
2D pixels and summer frame.

The stock sign generator maps 79 source-matched tileset pairs across six GBA
profiles. The renderer samples the 256×256 timber atlas only on the reviewed
blank fascia and side rails. Original glyph pixels keep their native
artwork. Sparse Android logging records visible front-face sample counts.
The source size, render resolution and display filter remain separate
fields in the signed capture review. Host proof and source census stay
private. Full asset and release checks remain open.

The next readability cohort keeps source recognition local. Emerald Seaglass
reveals only the native-visible Littleroot actor at the nearby canopy. The
Lazarus and Odyssey paving masks retain cobble and pathway contrast beneath
compacted winter snow, with separate unmodified turf controls. Rocket Edition
uses a source-owned lower crown over the original forest turf. Keep Classic's
forest source separate where the lower turf cannot be recovered.

Dragon's Den reuses the reviewed rail model on Celadon's two stacked fence
cells and keeps the upper tree art at its original depth. Inspect the matched
original and closer fixtures. Unbound's Dresco monument uses native facing and
inscription pixels as the front of its deeper wings, body, and plinth. Check
both the near approach and the loop around the blocked footprint. Native 2D,
state parity, Thor visual review, and timing are distinct checks.

The later Dragon's Den Celadon source census resolves layout `0x0886af10`
on map `1/6` to primary/secondary tilesets `0x087c0e10`/`0x087c1368`.
The horizontal steel rail is metatile `0xe7` (including x46–51 at y23),
with left/right corners `0xec`/`0xed`. Cells `(52,23)` and `(53,23)` are
tree-tip overlays `0xd6`/`0xd7`, not fence. The existing shared registry
covers the rail and corner source signatures; a host source/registry check
passed. The wider fence registry has 414 recognition rows across 13 GBA
games. This census does not establish an exact-APK Thor pass or certify all
fence variants.

Ash Gray's canal mouth contains two live Cut objects. Use the recognized
image table and local event IDs before reducing winter exposure on the
lower faces of those crowns. Keep their original terrain, removal behavior,
and summer colors. The nearby cliff-backed canopy is a separate asset case.

The next foreground and contact cohort preserves native source layers. Model
the Safari backed leaf crests through their three verified upper-layer masks.
Keep the unresolved Fakemon winter tread separate. At Sabulo, taper only
reviewed stone edges and continue the approved cave-side water ray only when
its live flipped tile samples wet ink. Inspect both wet and dry Surf phases.

Better Emerald 2's Route 212 uses warm compacted snow on the source-pure sand
track. Keep the mixed shore cells and other regions' stone paving controls.
Classic's western Pallet crowns gain winter-only shaded relief in their leaf
mask. The missing buried floor holds full canopy geometry. In Seaglass, the
source-matched Littleroot crown now uses a lower physical model. The original
actor returns to the regular depth test, while Petalburg keeps its roof rule.

Fakemon's own RTC changes the Safari palette before Pokédaisy applies the
season. Source-masked turf and foliage keep winter coverage after native
night recoloring. Keep the authored bark, deep shade, paths, and neighboring
cartridge controls. When matching a signed device frame locally, copy its
viewport and native clock and pass milliseconds to mGBA's fixed RTC. Its
unixTime callback returns seconds. Wait for the requested viewport telemetry
instead of reading the first startup sample.

Safari's upper-left shrub cluster adds seven closed models at the reviewed
placements beside the existing shrub run. The exact native bottom layer
retains turf under all 222 owned leaf texels per shrub. Check original 2D,
Auto, and winter on all four cartridge profiles before broader transfer.

The remaining Fakemon stipple at the player is a separate lower tall-grass
source family under three row-29 crown tips. Snow only the owned ground ink.
Keep its authored grass shadows and the upper crown layer. Compare the same
native night clock, player pose, and FireRed control on the signed build.

Safari junctions and the eastern turf seam have separate native owners.
Keep the lower-layer shade on the mapped turf and snow only the identified
split-crown ground-shadow ink. Preserve the surrounding wood and deep roots.
Compare the matched Fakemon dusk and native-night frames against 2D, Auto,
summer, and FireRed. Off-target shrub profiles remain separate.

Classic's western Pallet crowns are closed tiered volumes. Replace only the
registered leaf mask. Known native grass remains below it and a sampled local
turf profile covers the fully concealed part. Compare the adjacent walk in
native 2D, Auto and winter. Check crown separation and shadow attachment
under midday and night lighting.

The Dragon's Den Celadon apartment projects over the original walkway. The
exact d36586d Thor capture restored the actor but made the feet read as standing
on the roof; retain that failure. The 435de82 candidate showed only hair at
y=13 after the coverage-size mismatch disabled player recognition. Patch 0431
fixes that mismatch. The exact d4b9e00 capture then showed matching route
positions, but its pale ground ellipse (snow-colored in Winter) broke the roof.
Patch 0432 removes the broad ground ellipse and leaves the registered roof
continuous. Candidate 0433 restores the native-color actor core and dark rim,
and masks only the lowest four source rows under exact roof pixels. The exact
889b771 Thor review found the upper actor readable and the roof lip continuous,
but the lower body still met the roof plane and read as roof-standing. The
renderer preserves roof depth beneath those pixels, so the player has no visible
pavement contact at the sole.

The exact 3bf0ed3 Thor review rejected 0434: its 13x2 live-ground strip appears
as a pavement-colored line on the roof, and the actor still reads as roof-
standing at (51,14); the lower sprite remains partly masked at (51,13). The
runtime cause is the fixed four-row cutoff: it restores the top 28 sprite rows
over every covered roof pixel, even where the roof mask begins around the
actor's torso. The roof mask already records the true projected edge, so the
restoration must follow that mask instead of a global source-row cutoff.

Candidate 0435 removes 0434's ground-texture writes and makes the exact Celadon
roof mask authoritative for covered player pixels. Those pixels remain at roof
depth; pixels outside the mask retain ordinary actor depth. This should expose
the upper silhouette above the roof at (51,14) while leaving only the few
mask-covered foot rows occluded at (51,13). The Clang host regression passes
with warnings treated as errors and checks these two different mask contours,
roof pixels and depth, normal uncovered drawing, the existing non-Celadon row
rule, and no source-ground mutation. Exact signed Thor review remains required;
include the full north-and-return path through y=13 and y=14, plus the west
step to (50,17), in Auto and Winter against native 2D.

Add the seven Safari end shrubs to the existing matching source family.
Check the visible west edge and both eastern shrubs in the signed fixture.
Use the shifted host viewport to check all five western placements. Keep
mixed-outline crowns and their distinct floor art separate.

The exact Safari shrub family now has a source census of 45 placements in
each of the four supported maps. Check the new north and west rows with
shifted views. Larger mixed crowns need their own source-floor treatment.

English Red, Blue, and Yellow share one native 16×16 Strength boulder sheet.
Match its loaded VRAM slot and live object state before replacing the flat
sprite with the shared rock volume. Keep the visible motion coordinates from
OAM so the boulder moves smoothly while the native map position updates.
The Warden's House check uses the real Strength prompt and push. Check the
Rare Candy beside it as a negative control. Seafoam removal and reappearance
and the Victory Road switch remain distinct interactions.

Using the same native Cavern blockset, apply raised stone caps and narrow
dividers with a separate source-palette wall body. Keep the original stairs,
water and drop markers at their native level. Audit the map warp table before
admitting a signature. Rock Tunnel stays excluded pending Flash controls
because one divider signature is also used for a native warp there.

Radical Red's Chikorita rear fixture keeps one exact sprite and palette
identity across all three movement rows. Advance the native Frisk message
before reviewing. Check the full idle cycle and preserve both battler
identities and the original HUD.

In Fakemon's settled night palette, match the remaining small turf marks
against their split-layer equivalents before snow-tinting them. Check the
same native night clock, authored dark roots, and the unrelated leaf edge.

Classic's native night palette moves exposed turf off the usual ground color
range. Snow only the confirmed slot-15 masks and verify the unchanged source
outside them. Pallet metatile 0x025 retains its three unproven specks.

English Rock Tunnel relief is active only after the original Flash palette
settles. Keep the dormant authored 1F warp tile at (15,35) at its native
level. The ordinary south exit is at (15,33). Review both floors in dark
and lit states, and cross the stairs with the original movement.

Model the two northwest Safari caps only where the source mask owns the
raised surface. Taper the front edge into the canopy above the original
roots. The checked FRLG+ layout differs and keeps its existing geometry.

Gaia Celanto and Better Emerald 2 use exact hip-roof sampling insets.
Review the crop mask against the native source before introducing a new
UV rule. Gaia's ridge inset keeps its white crest, and the eave insets
avoid receiving ground pixels. Roof dimensions and wall ownership stay
the same. Check both exact Auto and winter roof surfaces on Thor.

The Celadon walk starts at (51,17), follows the north path to (51,13), and
returns through the same tiles. At (51,14), the actor remains visible in
native 2D while the roof covers the body in projected 3D. Include that tile
in the silhouette rule. At (51,13), check that the normal actor depth
resumes. Match native, Auto, and winter movement on the signed build and
verify the settled coordinates from the new process, including the return.

At each recorded Safari mixed junction, lift the two complete disconnected
leaf bodies whose pixels match the separately authored overlays. All
immediate concealed ground contacts resolve to the same native turf palette
slot. Work inside the existing junction mesh so duplicate geometry cannot
hide the new forms. Keep the connected lower leaves and native root ink
until their own underlay can be established.

For the Seafoam route, retain the native state before the boulder push and
after the descent into B1F. Compare original 2D and projected movement with
the same save and held steps. A still from each floor verifies appearance.
Use the live native state and intermediate frames to verify the interaction.

FRLG+ shares FireRed's 151 source-verified Kanto rear art, normal palette,
and coordinate records. Keep its native relocated battle state bindings.
Bulbasaur retains the cartridge-specific final animation row. Check several
rear shapes during native send-out, palette fade, and settled motion. Keep
the opposing battler, battle HUD, and native state as comparison controls.

Gen 1 Seafoam washes the screen through all three native palette registers.
The old field can still match the tilemap during these frames. Use the
native composition while the registers are zero so relief cannot reveal
hidden geometry. Match the same fade color in original 2D and projected
mode while confirming the same B1F arrival.

Classic's adjoining Route 21 tall grass contains foreground highlights
that remain blue when the native night palette is active. Map those exact
slot-12 and slot-15 foliage pixels to the existing winter foliage
material. Keep the separate crown floor rule and the original green
laboratory door panel. Review the Pallet-side fence and doorway fixtures.

Better Emerald 2 has a still pond in Ferieman City. Its 26 interior cells
share an opaque cyan water tile with an empty upper layer. The water rule
carries the source metatile ID so this Emerald tile can use the existing
bank shading and HD bed material. Leave the mixed bank tiles and native
object reflections to their original paths. Compare Auto, winter and
native 2D at the exact Ferieman fixture, and keep the original FireRed
water IDs as regression controls.

Petalburg City in Modern Emerald shares the same 16-bit water attributes and
both source art layers. Use the 80 owned cells with the same material
rule. The disposable native replay walks from (13,15) to (22,9) for
the signed pond capture. Preserve the mixed rim and actor reflection.

Fakemon's Safari west corridor has mixed turf and packed sand in four base
tiles. The fence tile also carries an independent foreground layer. Use the
exact map cells and treat only exposed native base pixels as ground. The
winter-ground audit checks the cartridge identity, native layer hashes,
palette ownership and runtime masks for all 27 cells. Review the signed
north Safari fixture with the native night clock. This check covers the
fenced path and its transition tiles. Review adjacent crowns separately.

Four additional north Safari crown junction tiles leave exact palette-190
lower soil visible through a transparent upper layer. The source profiles
share the fully matched art. Use winter ground for these 213 texels across
the four tiles. At the Fakemon native night fixture the source pixels sit
at ordinary ground depth. Keep the root, leaf layers and existing relief.
Use the full-size north and south fixtures to check snow and silhouettes.

Classic's Route 21 North direct view uses the same authored 24 tall-grass
foliage pixels as the Pallet connection. Bind its exact map identity and
keep the Pallet turf mask restricted to Pallet. Verify the private flash
seed with both saved warp records and native section checksums. It must
boot at map 6/30 (14,4). Match original 2D, summer, winter and the already
reviewed Pallet fence. Review the separate shoreline margins on the Thor.

Kindle Road water in FireRed, FRLG+, Fakemon and Radical Red shares the
authenticated 0x12b source. Bind the four outdoor map identities and only
sample the new bed in the opaque base tile with no upper material. The
existing shore and reef geometry still use their original rules. Use the
four native Kindle fixtures at (14,122) or (17,119), match 2D, Auto and
winter, and check the shoreline in motion. The water material check
does not establish scripted-weather behavior.

Fakemon's north Safari fixture also exposes native turf under a repeating
fence strip and at two rock groups. Match the entire fence pattern and
the identified rock cells before sampling winter turf. The fence and rock
masks exclude wood and visible upper rock ink. Warm host controls match
the previous source in summer and 2D. Compare this candidate to the signed
night capture at (17,10) to establish any winter correction on the Thor.
Adjacent crown-root strips need their own source review.

The north Safari crown ring contains dark contact shade in palette slot 185
and exposed outer turf in slot 189. Match the two native rows by cell and
layer ownership. Preserve palette slot 180 bark and foliage. The source
proof and host projection cover the same 1,196 changed pixels. Check
full-size winter color and tree silhouettes on the signed Thor build.

Six Safari edge crowns share regular and alternate tree materials across
Fakemon, FireRed, FRLG+ and Rocket Edition. Check the exact six source
cells at each anchor, keep the mixed root pixels and retain visible
ground. Use the existing regular crown routine for soil that becomes
visible beneath the reshaped canopy. Verify the host ownership mask and
review the north and west views in 2D, Auto and winter on the signed Thor build.

Fakemon has exposed native grass below the north fence crown row. Check
the exact lower-layer palette slots and fourteen map cells. The host
control feeds colors sampled from the signed night capture to the renderer.
The change stays inside the 289 source-owned pixels in that control,
with matched native 2D, summer and save state.

FireRed's native shiny Pikachu rear uses the verified shiny palette and
the existing owned rear art. Read live native shiny identity before
enabling the HD rear relief. Preserve transitions and other poses when a
palette or pose witness differs. Test the signed APK with the disposable
native player-side fixture and verify both the material and personality.

### Indoor planter and Safari source families

Signed `bb216424e7d8` was reviewed at full size in North and West Safari across
four exact cartridges. The six matched crowns showed the intended volume.
Fakemon's North under-crown grass changed to snow at all 257 points where the
previous signed still showed the traced blue source colors. A separate cold
land band outside the West pond still failed visual review. The distinct flat
West crown and other root junctions remain open. FireRed's settled shiny
Pikachu rear independently passed the matched still and idle-motion review.
Its native colors, placement, HUD and battle text were preserved. The exact
candidate was rejected and the original app and all device data were restored.

The English Red, Blue and Yellow planter registry matches 97 source placements
per cartridge across five interior tilesets. It checks the cartridge, room,
tileset, dimensions and both native cell signatures. Background colors come
from the exact live tile quadrants. The projected pot and leaves use original
geometry and the shared interior material. The native door and stairs replay
covers the bedroom planter. Other mapped rooms still need visual coverage.
The private GBA room plan reuses exact cartridge fixtures from all 16 games.
It places 17 registered planter rows near the camera and retains the other
108 rows for future fixtures and variant checks.

Safari Center uses its own cartridge and layout checks for two alternate edge
crowns across FireRed, FRLG+, Fakemon and Rocket. Neither the North/West
profile nor other maps receive the Center replacements. The private fixture
uses a disposable native Continue seed followed by a verified native step.
The FRLG+ shiny rear uses its own live player data and native palette checks.
Source and host results for these additions are staged for signed Thor review.

The Fakemon West source trace isolates exposed grass to 18 checked cells at
x12–17, y21–23. The winter masks admit only lower-layer grass in palette slots
12–14 under transparent upper pixels. The trace showed 947 ordinary samples
and 12 samples shaded by the existing canopy contact layer in the matching West
view. The patch preserves contact shading, roots, foliage and pond water.
The distinct flat crown beside the junction remains outside this material fix.

### Room relief and layered planter corrections

Exact `d4186634cb51` showed the stock bedroom planter volume on the Thor in
Red, Blue and Yellow. Auto and Winter matched inside that room. The first
GBA indoor review passed 14 representative rooms and found two specific
visual holds. Dragon's Den uses 16×28 pots whose earlier narrow stem can fall
between raster samples. Lazarus has part of the foliage in the middle source
layer, in addition to the upper cap. The original device app and data were
restored after this candidate and the failed stills were retained.

The bedroom fixture also exercises the PC, desk and TV console. Their exact
English footprints admit the new geometry. The screens retain the native live
palette and the desk samples the wood atlas. The native PC and console routes
are checked against the original frames and interaction steps.

GBA planter and bamboo relief uses two original 256×256 material atlases with
model-space sampling while the game's own artwork supplies the surface colors.
Matched 16×16 and 256×256 controls change the relief in all 19 room fixtures
without affecting native 2D or indoor climate. Those controls cover 14 distinct
geometry and native-layer classes across the 16 GBA cartridges. The existing
rock face sampling retains its art-space mapping. Twelve retained outdoor
control pairs agree in pixels and native state.

Seaglass's ten bamboo screen profiles share 95 mapped vertical source pairs.
The Oldale Town room showed that the existing two-pixel-deep screen read as a
flat wall panel on the Thor. Patch 0549 gives this exact shape a five-pixel
back return and a thin raised frame while retaining the native bamboo face.
Matched host 2D is unchanged; host Auto and Winter remain identical indoors.
Other GBA room fixtures are unchanged. This change still needs full-size review
on the next exact signed Thor build; the 104 registry rows outside nearby
fixtures remain open.

Lazarus uses per-quadrant clear masks for the two additional leaf quadrants
in its Acrisia City plant. The original machinery pixels and complete lower
floor are retained. Dragon's Den's 33 matched rows use the already reviewed
wider stem profile. The source changes and their host controls are staged for
exact Thor review. Safari's matching West layered crown and the FRLG+ North
cap have separate source-owned masks and preserve the lower foliage outside
those footprints.

A Lazarus short-planter family occupies three native cells. All 49 mapped
placements use one of three exact triplets. Require the third cell before
admitting the model. Its first two quadrants carry the original gold-and-black
pot base, while the lower layer supplies the native floor and walls. Use the
full native art height and footing and sample the original gold palette from
the body. Matched host controls cover 20 indoor cases, including native room
4/5 and a separate 521/529/537 example in 1/5.

The angular planter model uses a common minimum stem width. The wider stem
already applied to 59 matching rows. This brings the six remaining Lazarus
angular rows onto the same geometry. Keep the round and bamboo silhouettes.
The Acrisia fixture checks that the pot and leaves connect at 286 by 160.
Check both indoor climate modes and compare native 2D against the same ROM
and state.

The three English Gen 1 cartridges share seven exact window placements.
Require the native window signature and its neighboring wall donor. The
continuous rear wall uses the live native stripe palette, with a recessed
window and wooden sill. The first and second Pallet home rooms are replayed
from recorded native movement. Retain the additional matching source
placement separately from on-device scene coverage.

Stock GBA home stairs are recognized by the original map heading, the
warp-adjacent cells, and the full 2 by 3 flight footprint. The six matching
cartridges keep their own room palettes. The upward flight has a solid
body and rising rail, and the descending flight uses the room's gray
recess and a connected floor-level corner rail. Preserve tiles outside
the native ownership masks, including the adjacent stair landing and
its rug. Use the verified local floor-board donor only under replaced
native tread art.

Regenerate the stair admission header with `gen_scenery_home_stairs.py`
and a private reviewed source proof. Verify both reciprocal transitions
from actual directional input. Compare the native and rendered modes
before ascending, immediately after ascending, and after descending.
The 18 bound states are the matched still fixtures. Use the live
movement scenes to check the warps and occlusion during traversal.

Sabulo's clipped western contact uses the existing exact matching pair
and receiving-water requirement. The nearby foam fin is eligible only
for its source-owned, wet upper eight rows. Preserve the earlier wave-tail
and cave-mouth light coverage during Surf and after returning to land.

The stock English Pallet ground-floor seating uses a common depth for each
complete native actor sprite group. Activate that behavior only when all
four original walkable seats match. The open chair backs preserve the
remaining 3D seat and leg geometry. Check the player's walk through a
seat, the household NPC near the table, and both native stair directions.

For 18 matching tileset 8 rooms per English Gen 1 revision, admit the shared
rear wall only when its three wall donors and five furniture footprints
match. The cabinet faces use the native shelf artwork on the front depth
plane. The picture and window retain their source colors. The representative
room39 fixture uses actual entry and the aisle north of the table. Other
room variants and active hardware interactions remain separate checks.

Classic Pallet's western border uses a closed canopy shell whose projection
is generated for the exact camera phases. Preserve the native bed behind
each model and sample only verified leaf material. Check both retained
Pallet poses and the near edge of the viewport. The optimized shell keeps
the native depth tests and changes only owned foliage. Measure the near
Pallet scene on the Thor after independent full-size review.

The shared Safari West root treatment changes the existing source-owned
columns in the two lower junctions. The imported native grass and surrounding
fringe retain their original ground coverage. Check all four exact cartridges
in both Auto and Winter and keep the fused neighboring fringe recorded.

The 18 stock English Gen 1 rooms also share the source geometry for the table
and four walkable chairs. Check all five footprints before adding those
models. The tabletop samples the board atlas. At the Pallet rival house,
use the live source-owned Town Map sprite as the raised paper model. Follow
Daisy's native script with the documented disposable Pokédex prerequisite.
Verify that the bag gains one map and the paper disappears after the pickup
in native and 3D modes.

Nine matching Gen 1 Marts share the verified rear display and freestanding
shelf footprints. The raised cabinets sample their original sale and cooler
art. A tiled rear plate uses the visible local wall palette. The freestanding
shelves use the shared native floor donors. Preserve the clerk's counter and
original parcel script. Check this cohort and keep the distinct larger store
layout as a separate variant.

The southwest Safari West dry corridor shares its exact indexed floor and
packed-sand masks across FireRed, FRLG+, Fakemon and Rocket. Reuse the existing
northwest masks at map 1/64 rows 25 through 27 only after the exact cartridge and
layout match. Keep the former northwest scope and original fence art. Compare
both corridors, the adjoining pond and the native 2D scene. Include the
Fakemon nighttime palette in the signed Winter control.

Eleven stock Pokémon Center interiors per English Gen 1 cartridge share the
verified counter spans and source-backed planter cells. Keep the native aisle
and nurse interaction. Use a disposable same-cartridge party missing HP and
prove that the native healing sequence restores it. In the exact stock Mart
layouts, use one foot depth for each verified four-part actor sprite. Check
stationary caps and eyes plus movement, and keep the parcel interaction and
original native 2D view.


The E521516 exact Thor review confirms that the southern dry corridor still
needs winter ground admission. The successor check includes both Safari West
corridors and the Fakemon night-time palette. Clinic counters and planters
require full-size review and a native healing replay. Mart actor depth needs
stationary and moving actor checks across Red, Blue and Yellow. Host comparison
images verify source and locality, not device qualification.

Host review traced the remaining tan winter floor to the packed-sand material
override. Patch 0425 applies the snow ground material to the registered floor
mask while preserving the native walkable layout. The host replay changed only
the expected floor pixels for Fakemon, FireRed, FRLG+ and Rocket with matching
runtime-state hashes; native 2D and autumn controls were unchanged. Fakemon's
northern fixture also contains the same mapped floor material, within the same
narrow ground band. Evidence is private under
`safari-southwest-winter-0425/host-review-0425.json`; exact Thor review remains
required.


### Source-owned shore handoff: patches 0436–0437

FireRed (`dd88761c`) and Fakemon (`5e704d77`) share Radical's complete Kindle
Road map words and the 61 reviewed source tiles at map 3/45. Patch 0436 admits
only the existing source-owned shore-face treatment for their exact layout,
tilesets and dimensions. Reef preparation and climate policies retain their
existing scope. Twelve paired host controls at 286×160 preserve native 2D,
native video, save state and save data; Radical and FRLG+ controls are unchanged.

Gaia (`b9465c5a`) needs the source map to remain the geometry owner across the
reciprocal Aerous City 3/3 and Sabulo Cross 3/26 connection. Patch 0437 keeps
the existing Aerous reef and water-backed cluster profiles active after entry,
and applies Sabulo's proved wet-edge continuation while that map is connected.
Every foreign footprint checks its exact reciprocal connection and visible
source owner. The full word `0x112b` also retains its native water height zero
beyond the seven-cell VMap copy; the generic eight-pixel fallback there created
new walls around otherwise restored reefs. This is a scoped height correction,
not a change to the waterbed material or a new geometry family.

The final private suite covers 36 paired Gaia stills at 286×160 and 480×270,
plus north and south native directional Surf round trips in 2D and 3D. Native
video, state and save data remain equal. The wider viewport is required: the
first draft passed the narrow view but exposed raised water outside the copied
border. Preserve that rejected host draft and the separate harness diagnostic
where an inherited 480-pixel startup zoom exceeded a 286-pixel test buffer.

Exact signed Thor review is still pending. Test both crossings and the return,
matched native/Auto/Winter views, moving surfer visibility and shoreline depth.
The local sand-backed Sabulo pedestal and foreign clipped-rock lower-only
contacts remain outside this fix. These host results neither qualify the whole
shore family nor replace the exact-build publication gate.


### Celadon actor and roof depth: patch 0438

The exact 7e8b2e6 signed Thor route exposed an actor visibility defect in
Dragon's Den: at `(51,14)` the roof hid the player's torso and at `(51,13)`
it partly masked the lower sprite. The prior roof-mask rule preserved
the roof depth, but rejecting every covered actor pixel made the player vanish
abruptly as the route crossed the roof edge. Patches 0435 through 0437 remain
recorded as exact-build holds and are not release evidence.

Patch 0438 uses the exact registered roof mask and compares each native actor
pixel's projected depth with the existing roof depth. When the roof is in
front, it blends that actor pixel against the current roof color by a bounded
weight based on the depth gap, without changing roof depth or writing ground.
When the actor is in front, the roof is uncovered, or the profile is not
Celadon, the established depth behavior remains in effect. The regression
fixture checks both depth ordering cases, mask exclusion, preserved roof
depth, and a changing blend across depth gaps. Host regression passed in CI run
46482226622. Android run 46482225910 stopped at Gradle dependency resolution
because the Paparazzi plugin was unavailable; no APK was produced. Exact Thor
release required a separate exact signed APK and Thor capture.

Android run 46487672712 produced the exact signed `0e586ef` candidate. Native
2D, Auto and Winter completed the same 15-point route through the northern
turn and the west return. The torso is readable at `(51,14)`, but the player
reads as standing on the roof at `(51,15)` and remains partly obscured near
`(48,17)`. The matched FireRed Pallet control preserved ground contact. The
exact candidate has a recorded visual rejection and the original Thor APK,
saves and states were restored and hash verified.


### Family-first batch planning

Generate a bounded work order from the live ledger before assigning asset work:

```sh
python tools/scenery_batch_plan.py --batch-size 6 --format markdown \
  --output ../scenery-completion/active-family-batches.md
```

The planner groups open work by platform and asset family, ranks groups by
runnable profile count, keeps held profiles visible, and includes each entry's
scene, acceptance check, and evidence count without exposing private paths. It
is read-only: it never edits ledger status or claims verification. Regenerate
the local report after ledger changes. Reuse successful `run-host` cache keys
for unchanged inputs, but rerun every device check on the exact frozen APK;
device evidence is never inferred from a cached host pass.

Use the [local dashboard](scenery-dashboard.md) to see the same work queue,
candidate status, and complete-library milestones. Scoped findings and
verified exact release evidence stay tied to their recorded APK.

### Dashboard batch: shoreline, flowers, and live grass

Patches 0439 and 0440 give Sabulo's three `0x04a7` sand pebbles their modeled
silhouette and sand contact, then extend the live water across the west face
of the exact southern reef card. Matched 480×270 host stills and the 420-frame
Surf round trip retain native 2D, saves and player motion. Raised reef tops
and the offshore foundation remain separate holds.

Patch 0441 shares the verified FireRed Kanto flower and turf pair with one
Fakemon tileset and two Dragon's Den tilesets. The three exact source matches
cover 3,846 placements. Fakemon and Dragon's Den host replays show raised
petals and winter frost. The alternate Dragon's Den tileset still needs its
own runtime fixture.

Patch 0442 uses one generated lookup for all 16 GBA cartridges. The source
census covered 80 native effect entries. All 78 approved ROM, template, and
image identities retained their previous behavior, including 15 moved from
the renderer's separate list. Both authored Ash Gray exclusions remain.
The sorted lookup keeps recognition cost bounded across the larger table.
The existing climate tests passed on the host.

Patch 0443 adds 1,045 matching grass placements per English Gen 1 cartridge
across Viridian Forest, Safari Zone, and Route 23. The exact blockset and
live source quadrant must agree. Mixed cells keep the original non-grass
quadrant. An English Yellow host replay showed the new geometry in Viridian
Forest and on Route 23, with matched native 2D and serialized state. The
Route 1 3D control was pixel identical.

Exact signed `21b2861` captured both Gaia outward Surf routes in native 2D
and Auto. The native checkpoints matched, the gray pebble base was absent in
the north, and the dark west seam was absent in the south. Winter contact
and the remaining reef tops require separate checks. The matched Fakemon
Pallet and Dragon's Den Route 7 stills showed modeled flowers and winter
frost. Route 7 still has uncovered yellow terrain near its gate. Yellow's
Viridian Forest and Route 23 tufts showed volume and seasonal response
while surrounding flat terrain remained open. The Thor was restored after
this session. Full-library qualification remained blocked.

Patch 0444 shares rounded Safari root geometry at the exact central
`(27,32)` and `(36,32)` footprints in Fakemon, FireRed, FRLG+, and Rocket.
Fourteen paired host replays bounded changes to both root masks while native
2D, states, and movement matched. Deep crown shade and peripheral foliage
remain open.

Patch 0445 replaces three confirmed raised Sabulo cards with reef volume.
A southern contact rule preserves the native live-water and foam layers
instead of exposing the generic wall below the adjacent shore. Twelve
matched stills and two 420-frame Surf round trips retained native video,
saves, state, and movement. The small pale toe and remaining wet transition
require exact signed Thor review.

Patch 0446 maps six mixed terrain and column cells around the Dragon's Den
Route 7 gate to exact lower ground masks. The matched 480×270 replay changed
552 Winter pixels near the gate and covered the exposed yellow ground.
Auto and native 2D were pixel identical. Native frames, movement, and save
and state hashes matched. Exact signed Thor review is pending.

Patch 0447 adds ground coverage for 513 Forest and 939 Route 23 cells
with exact matching source art in English Red, Blue, and Yellow. The
earlier disposable Yellow saves had inherited Pallet's background block.
The corrected fixtures use the source maps' own background blocks, `0x03`
and `0x0f`. In-map host replays retained native 2D and serialized state and
showed the new seasonal treatment. The compiled admission check leaves
Route 1 outside this change. Both corrected fixtures passed preflight.

Exact signed `25ec302` passed the central Safari root still check in all four
registered profiles, the Dragon Den Route 7 gate-foot repair, and the Gaia
north offshore reef foundation. The Gen 1 full-size review found mixed floor
pixels and flat trees, stumps and signs in the Forest, along with flat steps,
rocks and native underlays on Route 23. The Gaia south replay stopped on its
native 2D input because one press advanced four tiles. Keep the exact build
rejection and restore receipt. Recheck the south route using discrete pulses.

Patch 0448 covers source-owned shade ink below the two central Safari roots
in FireRed, FRLG+, and Rocket. It admits only exact lower-layer grass slots in
`0x315`–`0x317` at the documented anchors, excluding bark and upper-layer art.
Twelve paired host replays left all 2D and Auto frames, native states and all
Fakemon modes unchanged. Each affected Winter view changed 64 projected
pixels inside source masks. The rest of the crown edges and exact Thor motion
remain open.

Patch 0449 gives three English Forests 228 owned sprout quadrants, 271 modeled
stumps, and 159 complete tree quartets per cartridge. Check the exact 2-by-2
live signatures before replacing a canopy. The first visible part draws from
the native anchor, including when the anchor is clipped left or above the
source window. The compiled test covered 324 intersections, including 81
with a clipped anchor. Twelve paired host replays retained native state and
all three 2D and Route 23 control frames. The new Forest forms and actor
readability still require a signed motion and still review. Preserve the six
native signs, rare tuft and warp arrow while their separate geometry is reviewed.

Patch 0450 covers the outer yellow strip seen at the east edge of Route 7.
Projection tracing located it under the connected Saffron gate on the
`0x087c11e8` secondary tileset. The six exact lower masks match the Route 7
footing art and exclude the facade and the neighboring secondary. Host replays
changed 42 Winter pixels at the original viewport edge and 276 at each foot
in the centered view. Native 2D, Auto, state and movement remained identical.
Review the two feet together on the exact signed candidate.

Exact signed `4f3d11c` confirmed the two Safari seams cover correctly in
Winter with the nearby bark unchanged. The Saffron gate feet and the Route 7
edge witness passed scoped still review. Volumetric Forest trees, stumps and
sprouts are visible in all three English profiles. The disposable Forest state
carried stale map objects, so its occluded actors cannot verify real native
Forest cues. Rebuild the state through a native map load before retesting.
The southern Gaia replay was held before movement. The regular Thor app and
all personal data were restored after the install session.

Patch 0451 covers the six Forest boards with matching native text events and
models ten short, walkable tufts per exact English cartridge. The sign retains
its live glyph. Matched native dialogue and movement stayed intact across the
three cartridges. Patch 0452 adds a 3D retaining wall and seasonal terrace
at the central Route 23 checkpoint. Each cartridge has 18 verified source
blocks and 72 native impassable cells. The wall still blocks movement and the
side path remains available. The composed host replay matches both standalone
patches. Both changes require a fresh signed Thor retest.

Exact signed `23766e3` passed the scoped native Forest actor view, raised sign
stills, Yellow camera walk and central Route 23 wall. Kindle Road stills
confirmed the long wet lip and east steps, and retained the FRLG+ stone
control. A visible pickup from the 2D scene was absent in 3D. FireRed and
Fakemon also retained two dark footing faces. The device was restored before
staging a successor.

Patch 0453 associates two FireRed/Fakemon rock faces with their exact source
cells and `0x11fc` sand below them. The existing depth and shade checks bound
the change. Eight paired host replays preserve native state, movement and
2D video. Auto and Winter change 192 FireRed or 196 Fakemon pixels in the
two face regions. FRLG+ and Radical controls are RGB-identical. A separate
projected wet strip belongs to the connected western source map and still
requires a source-owned continuation. Exact signed retest is pending.

Patch 0454 uses the cartridge's existing off-screen template for the Kindle
item at `(18,114)` before the native sprite range reaches it. The template
uses the same collected flag and the same active-object exclusion as wide
2D. In 3D the item is projected at the terrain rise of 12. Eighteen paired
host replays across FireRed, Fakemon, and FRLG+ retain all native output and
state. Each dormant Auto view changes 76 item pixels. Active and taken
controls remain identical. Verify the matched exact signed views before
claiming on-device item coverage.

Patch 0455 continues the native west connection water at the remaining
Kindle Road screen-edge strip. The exact connected source cell `(23,2)` in
map 3/12 owns a fully wet lower row. Its next row supplies the live wave.
FireRed and Fakemon change 80 internal pixels each in Auto and Winter, with
both earlier footing regions and native controls unchanged. Confirm the
connection and water animation on the exact signed Thor candidate.

Exact signed `881ca76` confirmed the two Kindle feet, the standard view's
connected shore and the pending item cue. The closer FireRed view exposed
another dark edge from the map's own fallback water. Gaia's south Surf replay
reached the same ten native waypoints in 2D, Auto and Winter. Both 3D modes
retained a rectangular water gap at the island and dark reef lips. Keep
the movement pass and visual rejection attached to their individual scope.
Forest sign and bridge interactions require the corrected fixture and timing
plans. The regular Thor app and its personal data were restored.

Patch 0456 carries Classic's Route 21 water plane through owned border and
shore cells, and gives three exact native reef arrangements full depth.
The alternate viewpoint and native controls remain unchanged outside the
target. Review the reef and the cliff at both adjacent player positions.

Patches 0457 and 0458 use the native art for the Route 23 western stone join
and 56 grass quadrants on the north terrace in each English Gen 1 cartridge.
The paired host run preserved native frames, movement and state. Inspect
the remaining raised and flat props separately during signed Thor review.

Patch 0459 holds the Kindle west fallback ocean at water level only when the
map owns the verified fallback tile. The two closer FireRed and Fakemon
views lose their isolated dark cutoff. Both wider views, the item controls,
the live west connection and the FRLG+ and Radical controls remain intact.
The paired Classic and Kindle replay matched the isolated host fixes.
The composed candidate still requires the same exact signed device checks.

Exact signed `63e4e1e` passed the two Classic Route 21 water views, the
closer Kindle water edge in FireRed and Fakemon, and the Route 23 stone
join and north turf in Red, Blue, and Yellow. Matched Forest sign reads and
native movement over three bridges were retained separately. Route 23 still
shows flat boulders and banks. The regular Thor app and its data were restored.

Patches 0460, 0461, and 0464 repair three distinct Sabulo shore cases. Four
island faces now use their own sand and rock. The southwest reef carries
the live wave across two exact west edges. The upper reef uses only the
verified wet part of its mixed top row, so the dry sand keeps its original
material. Matched host previews and the full native Surf route preserve
native 2D and state. The far edge of the scene has a separate source hold.

Patch 0462 gives the opaque native grass effects rear depth using the
same original animation frames and draw order. Admission uses the
reviewed template and frame tables. Paired host walks in FireRed, Radical
Red, and Modern Emerald preserved exact movement and native state. A
separate source audit counted 80 effect entries, with 78 approved and two
documented Ash Gray exclusions. Verify live motion by source signature.

Patch 0463 models 5,932 exact tall-grass placements in Classic, Dragon's
Den, and Seaglass. The four new identities match both the source layers
and the turf beneath them. Full pinned host builds reproduced the
expected raised tufts in four views, with byte-identical native 2D.
Review mixed grass and slope variants with their own layer masks. Exact
signed Thor review of these source changes is pending.

Exact signed `5f55524` passed the island footing and both reef repairs in
Auto and Winter. All three Surf runs reached the same native checkpoints.
The separately owned far ocean edge remained on hold. The four static
grass views, seven live grass routes and nine Forest sign checks passed
their recorded scope. Both Unbound live runs encountered the same native
trainer before the intended endpoint. Keep those reports and use a
dedicated shorter fixture. The regular Thor app and data were restored.

Patch 0465 models 63 complete native Route 23 bank runs per English Gen 1
cartridge. All 892 admitted cells retain their original collision. The
native center wall, actor and boulder controls are unchanged. Mixed
compound terraces remain separate. Patch 0466 extends the shared native
boulder volume to 44 static source placements in each cartridge. The
stone samples exclude the original turf ink. An 80-frame Strength push
matched in both render modes in all three games. The combined host
renderer preserves the union of the two changes and leaves 2D intact.

Patch 0467 draws five small grass blades only from the owned regions of
Kanto grass wedges across seven GBA cartridges. Each source profile
keeps the full 87-pixel slope pattern and the original path behavior.
Its own generated header carries the masks and terrain source. Generator
checks, matched Dragon's Den and FireRed scenes, and native movement
agree with the independently reviewed host candidate.

Patch 0468 gives a single source-bound Seaglass tree a shorter crown.
The live item at the Route 104 far-bank viewpoint keeps its native outline
through the crown. Other placements of the same tree art and the path collision
stay intact. The collected flag continues to control the item, and the
tree keeps its height if that item is taken. Use the natural no-item
oblique view and the exact bridge endpoint as separate signed controls.

Patch 0469 treats eight related Unbound grass cells together to keep the
seasonal patch continuous into its own edges. The floor source is verified
for 2,844 placements at the applicable native elevations. Another 262
placements require a different ground source. Grass over the upper cliff
band uses two authored layers and stays outside this paint rule. Paired
host comparisons in Auto and Winter fix the flat evergreen edge and keep
native movement, video, and saves identical.

Patch 0470 keeps the exact Sabulo ocean fallback on the same water plane
as its native open wave. Six source-verified last-row tails cover the
otherwise exposed artificial faces. The existing south connection stays
under its own map, and the near and far reefs keep their source material
and shape. Review the captured Sabulo endpoint on the exact signed APK.

## Route 23 bank wings, Pallet fencing, and Gaia grass

Exact signed `fea7b6e` passed narrow checks for the complete Route 23 banks,
static boulders, Kanto grass wedges, the Seaglass bridge-end item, and the
Gaia far-ocean edge. Unbound reached the same grass entry and return points
in 2D and Winter. The winter contact at the player still needs visual work.
FireRed showed dark rises in the open water at Five Isle Meadow, and the
Seaglass side view lost the offscreen item cue. Keep the exact defective
captures. The strict gate rejected this APK and the regular Thor app and
personal data were verified after restoration.

Patch 0471 models five compound Route 23 bank wings across Red, Blue, and
Yellow. Only connected shoulders and bases ending in both original caps
are admitted. The 96 added cells per cartridge retain their original
collision, controls and 2D track. The narrower two-cap banks and other
mixed edges remain separate. Review the private native (12,54) fixture
on the signed APK.

Patch 0472 adds height to Gaia’s distinct native snow, authored rust
and naturally seasonal warm grass. The 1,443 admitted placements are
guarded by cartridge, source tilesets, native layout and elevation.
Native cold and rust colors are retained while the warm variant uses
the ordinary calendar. Four independent fixtures cover snow, the snow
alias, warm ground and rust. Host runs match the original native
movement and save data. Keep the mixed green 0xdc and layered accents
under separate review.

Patch 0473 recognizes the exact native horizontal fence before Pallet’s
original positional terrain rules. All 650 authored placements per
cartridge share the four-tile source signature. The one missed lab
section now joins its neighboring rails. Genuine Pallet fixtures show
unchanged signs and native 2D in all three games. Check the same (9,8)
scene on Thor before judging the fence fix.

Patch 0474 draws the exact Seaglass Route 104 pickup template when it
is outside the native spawn window and its original flag remains clear.
The renderer uses ordinary depth and declines a second copy while the live
object exists. Review the bridge endpoint, oblique view and a disposable
collected-state control on the same signed build.

Patch 0475 extends the original wave surface across the encoded Five Isle
Meadow border and two reef tail rows. The verified FireRed CRC and exact
map layout own the change. Host controls retain reef heads and original
lighting, field actors, native movement and Gaia geometry.

Patch 0476 separates the selected Celadon roof into a foreground pass.
Actual native actor depth smoothly changes the roof opacity at the relevant
apartments. Exposed rear faces no longer draw the front-window texture over
the walkway, and the front and side walls stay solid. Record the entire
approach and return, checking the mask, the scene composition and motion.
Native 2D and the outside-apartment controls remain byte-identical.

Patch 0477 gives the reviewed Unbound live tall grass a tapered blade
profile. Its sprite timing and source palette still come from the cartridge.
The thin blades replace the cyan screen-facing block in Winter, while
native 2D and movement are unchanged. Tiny dark pixels outside the live
sprite need a separate ground review.

Patch 0478 binds FireRed and Fakemon grass wedges to their verified ROM
identities and their adjacent same-elevation donor 0x11. FireRed already used
that donor at runtime, and Fakemon now uses it too. The edited profile data
regenerates the shipped header exactly.

## Compact banks, layered grass, and winter foliage details

Exact signed 1394a0f independently passed the checked Route 23 wings,
Pallet lab fencing, four Gaia grass scenes, Modern Emerald short-grass
motion, matched Seaglass pickup controls and the settled Celadon roof
views. Celadon pulse stills only show endpoints. Keep a continuous
recording for within-step motion. The Five Isle north and east joins and
south reef curtain passed. A separate west seam near another reef crest
kept the full release on hold.

Patch 0479 models the exact two-cap Route 23 bank courses. The complete
crown, shoulder and base must all match source before raising the bank.
All 22 courses and 176 nonwalkable cells per English cartridge share
their native collision. Four authenticated fixture sets cover the
different camera and shoreline contexts. The older central perspective
stays available as a comparison.

Patch 0480 connects the upper Route 23 stone columns with their existing
bank height. The old exclusion matched 24 nonwalkable cells in each
English cartridge. Their source material is retained with the same
shared stone and seasonal turf treatment. A material-only comparison
kept a visible projected join. Review the existing (10,44) fixture and
compare the upper stone and adjacent path in native 2D and both 3D modes.

Patch 0481 addresses three source-owned lower-slot foliage-edge strokes
in Safari West. Only the nine proven lower-layer bits at each
corresponding row enter the shared Winter palette rule. Native 2D,
Autumn colors, raised bark, and the separate lower dark fleck all stay
with their existing source. Other flat canopy shapes remain open.

Patch 0482 registers three Unbound grass variants with a complete native
lower layer and behavior 2. The shared grass generator models the upper
layer and leaves the original grass and dirt tile beneath. All 30
placements across the two related routes have exact source evidence.
Matched Route 17 host replays verify the original movement and remove the
dark foreground speckles that survived the separate live blade change.

Patch 0483 continues Five Isle Meadow’s open water up to four reviewed
reef west edges. Preserve the crest mask and the native wave donor at
the foot of each model. The two farther southern matches and the
other northern reef silhouettes need their own view.

Patch 0484 preserves the native snowy-tree palette in the exact
Windmist Summit and Edamist Heights layouts. The 28 admitted source
types keep their authored greens and snowfall cues. Native behavior,
saves and 2D stay intact. Nearby temperate terrain still changes with
the season, and the shared rock alias uses its original path.

Patches 0485 and 0486 extend the three English Route 23 views using
native camera-margin ownership and the existing detailed waterbed for
exact source water tile 0x14. Check opposite banks and the dry north
control. Authored shrubs and neighboring native maps retain ownership.

Patches 0487 and 0488 add root-owned Victory Falls fronds and five
textured crowns. The eight connected groups remain outside this scope.
Use the near and far grass fixtures to check the actor, native collision,
and masonry continuity in both seasons.

Patch 0489 gives Better Emerald 2's native long grass effect thickness
while keeping the existing coverage and lifecycle. Its live motion
fixture uses Route 219, map 0/35, and the verified entry and return.
Patch 0490 reuses the layered grass mesh on exact upper foliage and
lower soil in three Unbound forests. Patch 0493 adds a textured Redwood
crown at native (16,13) while preserving the adjoining packed root.

Patch 0491 shares one validated rear lookup across Red, Blue and Yellow.
All 453 native player-species rear poses have matching per-species
fingerprints across the three layouts. The native palette and the live
lead checks precede drawing. The matched renderer tests verify rear
detail, unchanged native 2D, untouched HUD and equal emulated state.

Patch 0492 normalizes three walkable cells of the native Unbound Route
17 west grass shelf. Compare the original stair, item, western trim
and both walkable heights. Peripheral foliage is a separate scope.

Patches 0494 and 0501 give the seven exact Route 23 shrubs solid
course extensions and light Rock Tunnel's native walkable 05 stone
stipple with directional relief. The original cave darkness, authored
path and unaffected native surfaces remain the controls.

Patches 0495–0497 use the real Route 17 stone transition, preserve
native turf beneath three partial grass cards, and resolve separate
coastal and overlap tree silhouettes. The previous false shelf fix and
both movement directions are regression cases. Patch 0498 shapes the
FireRed standing grass effect using its original owner. The separate
native landing scatter retains all of its sampled pixels.

Patches 0499–0500 add exact native rear battle-art and palette rows for
234 additional FRLG+ and 379 additional Modern Emerald species. Only
host-rendered rows that preserve control frames, HUD and game state
enter these tables. Unown forms and unsupported palettes keep native
display. Representative Thor cases each passed more than 1,280 idle
native art samples through their authentic source scripts.

Patch 0502 models the thick original Route 219 grass beds on 325
source-owned elevation-3 cells, retaining the scripted rain and the
native player cover. Patch 0504 raises the adjoining woods and
authored camera border. Review both in the same Winter and Auto scene.
Mixed grass foot cells and higher-rise canopy tips need separate tests.

Patch 0503 shares native crown ownership across Redwood, Vivill and
Grim. It resolves the joint between paired native trees and caches the
raster with depth intact. The cached Redwood host renderer matches all
942 moving frames from direct geometry. The remaining native mixed
slopes and clip groups require separate source ownership evidence.

Patch 0505 reveals the obscured native player ink where the exact
Route 23 stone bank covers the front of a near-lip pose. It retains
terrain depth and shows the full native look after retreat.

Patch 0506 applies one Winter color policy to the same native terrain
ink beside and beneath authored crowns in Redwood, Vivill, and Grim.
Preserve the unmodeled foliage and other tiled materials. Patch 0510
adds two exact snow-stone families found in Frozen Forest and Blizzard
City, using the original authored collision and ground material.

Patch 0507 builds the original Better grass foot only where backed
by a source foliage root. The native turf between and below the
selected blades retains its original paint. Patch 0511 blocks added
particles when Better's authentic rain owner remains active offscreen.
Compare native rainy Route 219 and clear Route 212 at the same time,
keeping calendar transitions and original rain independent of the gate.

Patch 0508 models all 25 Victory Falls conifers in the eight verified
stacks. The exact shared row clears only where its active neighboring
canopies own the painted texels. North and south approaches cover
distinct contact geometry. Headless and waterfront stacks stay separate.

Patch 0509 admits 234 additional exact non-Kanto FireRed rear poses.
The 221 identical observed variants reuse the FRLG+ table. The other
13 keep their own anchors or source appearance. Observe a native
FireRed alternate pose in addition to the unchanged original cohort.

Patch 0512 adds a low stone-to-water transition on the three native
Route 23 island strips. The east entry retains its original Surf cue.
Patches 0513 and 0518 cover source-owned Unbound border crowns and
remove leftover upper-layer texels when the adjoining tree has been
raised. Review Redwood, Vivill and Grim separately at their native
heights and retain the original ground layer around their bases.

Patches 0514 and 0515 extend the verified Gaia Victory Falls crowns
along the river and its dry trail end. Patch 0517 retains the original
rust-colored grass around standing and moving actors in Winter. Use the
same native 2D and Winter positions when checking actor legibility.

Patch 0516 verifies the baked turf beneath 33 small-shrub profiles in
Dragon's Den, Radical Red, Rocket Edition and Fakemon FireRed. Preserve
that turf and draw the textured foliage above it. The original collision
class guards the authored shrub cells. Use matched Auto and Winter stills
to check the ground and shadow around whole rows of shrubs.

The Android workflow packages the signed Thor test APK as an encrypted
artifact with its source revision and SHA-256. Keep the decryption key
on the QA workstation. Verify the package and its signer against the
device backup before installing. Publish the qualifying APK through the
strict exact-build release gate.

Patches 0519 and 0521 add the shared limestone floor to eleven Pokémon
Centers, nine Poké Marts, Celadon Hotel and Indigo Plateau Lobby in each
English Gen 1 cartridge. The source masks preserve the native inlay,
counter shadows, doorway mats and stair tiles. Match the original Center
healing, Mart parcel and exceptional entrance fixtures to verify the
actors and gameplay transitions with the new floor.

Patch 0520 shares native Rocket Edition rear battle art for eight exact
pose sources. The live art signature and sprite anchors gate each variant.
Compare the original 2D, Standard 3D and HD rear views in a native battle.
Patch 0524 extends that table with 203 source-equal native poses and keeps
the distinct silhouettes and anchors on the verification queue.

Patch 0522 applies Winter coverage to the native turf around Unbound's
small puddles and grass pads. Keep the original wet pixels, mud and
pickup references. Large pond walls use separate geometry and source
ownership. Patch 0523 adds 26 exact Rocket and Radical Red flower profiles
with shared closed petal geometry, original palette slots and native turf.
Use a matched walk through the blooms to verify actor visibility and
unchanged native movement.

Patch 0525 identifies native Fuchsia turf by its authored source masks.
Winter coverage follows grass through the night palette and preserves
fences, roofs and enclosure trim. Patch 0526 covers exact raised-to-wet
Unbound pond edges and keeps their native rail, water level, and pickups.
Patch 0528 restores the three Route 17 grass rims using their original
terrain masks and grounded blade positions.

Patch 0527 observes twenty-two Rocket Edition rear idle variants at both
native vertical anchors. The Rocket-specific rows preserve the original
art and palette. Repeat both anchors in a native battle fixture.

The graphics branch reuses pinned Gradle dependencies and cacheable build
tasks across candidates. Compare the first warm run to retained CI step
timings. Continue signing every tested APK and verify its exact source,
checksum, and signer before installing on the Thor.

Patch 0529 gates Rocket Edition's 28 normal Unown rear forms on the live
personality, exact art, and normal palette. Verify both native idle heights
with the same battle process. The scrambled native descriptor 408 and other
battle poses remain separate cases.

Patch 0530 lifts the 14 native Safari signboards per English Gen 1 cartridge.
The three mapped placement patterns share the Forest board art and keep the
surrounding Safari ground, original glyphs, and dialogue. Match the native
Rest House exits and include at least one interaction replay during QA.

Patch 0531 makes Fuchsia's six exact lawn aliases sample the existing HD
ground atlas in Winter. A mixed fence tile changes only its visible native
turf underlay. The roof, rail, and doorway colours stay with their native
owners. Match the Auto and 2D controls at both reviewed Fuchsia positions.

Patch 0532 adds low moss relief to the two opposed native Redwood pad
layouts. Each placement needs the exact six moss cells and their original
coverage masks. Review both orientations in Auto and Winter. The adjoining
lower-elevation crown fragments have separate source ownership.

Patch 0533 raises the verified Route 23 and cave stand signs using their
native glyphs. Route 23's reconstructed ground and the cave-specific
underlays keep their original ownership. Check Rock Tunnel with and
without native Flash, and retain separate cases for wall-mounted signs.

Patch 0534 lifts the exact Redwood hybrid crown fragments beside the
paired moss layouts. Sample the authored upper moss ink before seasonal
tinting so the native late palette does not leave blue gaps. The two
native directional sprites have separate source fingerprints. Check
both cues and actor visibility after walking onto the moss in 2D and 3D.

Patch 0535 preserves the native dark Rock Tunnel sign markings and lowers
the source-owned Seafoam rock lip at the final walkable row. Inspect the
sign in unlit Rock Tunnel and check the complete player silhouette above
the continuous stone edge in Seafoam.

Patch 0536 preserves five exact Gaia Sabulo surf-edge contacts from the
native connected shoreline. Match both cameras and retain the animated
foam and the native Surf round trip.

Patch 0537 admits Unbound's native tall-grass center in the exact forest
tileset pair. The surrounding grass stamps share native floor `0x280`.
The replacement floor uses its recorded climate class in both Auto and
Winter. Check Redwood and Vivill together and retain a nonforest control.

Patch 0538 adds shallow, grounded relief to the two Safari West lower
foliage junctions shared by four supported cartridges. Its bounds follow
the audited native leaf pixels and retain the real ground underneath.
Check both Auto and Winter, with Safari North as a layout control.

Patch 0539 retains native wet contact beside the two pale rocks north of
Sabulo. Check both sides of the native Surf crossing. Preserve the existing
shoreline foam and the independently reviewed lower sand contact.

Patch 0540 matches the eastern pale rock's full native open-water
footprint and uses the shared rounded reef base. Verify the base at the
same Aerous and Sabulo positions under Auto and Winter.

Patch 0541 matches the five-cell north reef shoulder in Sabulo Cross.
It rounds the west contact and shades the lower face from the authored
stone. The two mixed wave cells keep their separate foreground rock.
Review Sabulo (2,31) in native 2D, Auto, and Winter. Keep the existing
Aerous (79,27) shore and both native Surf crossings as controls.

Patch 0542 lets Blue and Yellow use the native unlit Rock Tunnel board
mask already reviewed in Red. The map and cave tileset must match.
Check each cartridge in native 2D, Auto, and Winter. Retain a lit control
and verify that the board opens and closes the same native dialogue.

Patch 0543 mounts the native plaques and posters on Celadon Mart's shared
rear wall. Device review should match the 1F and 3F poses in Red, Blue, and
Yellow. The roof plaques and Game Corner posters use separate supports.

Patch 0544 samples native sand through five known Ignis Valley risers.
The original depth, collision, boulders, and puzzle markers keep their
footprints. Compare the front and side rock fixtures in Auto and Winter
and retain the native 2D control.

Lazarus Wanderer's Woods (0/99) has authored weather type 3. Patch 0550
keeps the native ground palette for that exact layout in the 3D terrain
pass and in the small-fixture floor pass. Both paths previously applied
calendar snow independently, leaving a bright paving rectangle and a
smaller white tile behind the log. The map, dimensions, tilesets, layout,
and weather byte are checked together. The private matched host fixture at
(24,14) shows pixel-identical native 2D and continuous stone path in Winter;
the exact signed Thor visual check remains open. Do not generalize this
suppression to ordinary outdoor maps or to scripted foliage effects.

### Native player relief in Fakemon and Odyssey

Patch 0747 expands the rounded core of the existing player shell and
lights the native face from its silhouette depth. Both exact players use
image table `0x083a00a0`. The live event, palette, OAM, window and pose
checks still select the shell. FireRed uses the same image-table address
and provides a control for the cartridge guard. Compare Safari `(44,16)`
and Fibernia `(19,15)` in 2D, Auto and Winter, then inspect live pose and
foot contact during a short walk. The stored native art remains 16×32.

### Wanderer's Woods stone and forest floor

Patch 0748 uses the native Woods layout `0x08f92568` and 83 source-layer
masks to bind forest soil, stone and encounter cover. Only 75 fully owned
walkable stone cells can raise a three-unit cap. Mixed ruins and the bridge
retain their authored elevation. Ground grain is sampled in world space.
The low grass uses the native encounter cell `0x325b` and stays within the
source cell beside canopies. Verify the pond, viaduct, purple prop and
stone sides at full size, with an unmodified Lazarus map `0/82` bridge
control. The matched Woods Auto and Winter views preserve native weather.

## Asset verification sampling

The English-library asset gate uses a fixed-seed sample instead of reviewing
every mapped variant on the Thor. `work/scenery-completion/all16-thor/asset_sampling_policy.json`
selects one profile for each required asset family in each broad source group,
plus explicit outliers and every known visual hold. The policy currently
selects 110 of 646 profile-family pairs. Record the policy hash with the exact
build qualification so a later selection cannot silently change the gate.

A sampled pair needs hash-bound, independently reviewed exact-build evidence.
An unsampled pair may be marked `inferred` only with a link to a passing
representative in its source group and a stated reason. Inferred coverage is
never reported as an individually verified asset. Add each newly found visual
failure to the mandatory sample and keep its failed captures. Every cartridge
still needs the per-game startup, toggle, climate, audio, pacing, gameplay,
restore, and release checks. See `ASSET_SAMPLING.md` in the private completion
tools for the gate schema and current selection.

## Red Route 12 deck material

Patch 0551 shades every exact Red Route 12 `0x3c3c3c3c` deck cell with a
source-tinted wood atlas and compacted snow in Winter. The older boardwalk
shader covered only two horizontal spans, leaving long connected deck runs
bright green in 3D. The change is gated by Red's cartridge CRC, map 0x17,
tileset 0, and map dimensions; native 2D, water, rails, and other cartridges
remain outside that rule. The matched host A/B preserved native 2D pixels
and the movement trace, and independently passed a scoped deck visual review.
Route 12 path, bank, and T-junction materials remain held. Patch 0551 is not
a Thor pass or release qualification until the exact signed APK is reviewed.

Patch 0552 gives the exact Red Route 12 exposed path and north/south
T-junction cells source-tinted grain and compacted winter snow. It follows
0551 and is limited to the reviewed `0x11` path run and `0x2c`/`0x30`
junction quadrants. The matched host review kept native 2D pixel-identical
and preserved water, rails, the deck, and sign art. The south building roof
and west shoreline still need separate full-size review. Patch 0552 has no
Thor credit until the exact signed candidate is captured and reviewed.

Patch 0553 treats the exact Red Route 12 west `0x24` shoreline edge next
to the `0x11` path. It recolors only the bright fill and leaves the dark
lattice pixels, water, rails, and sign cues intact. The host A/B passed an
independent scoped review and kept native 2D identical. The south building
roof and other shoreline variants remain open; this patch awaits an exact
signed Thor review.

## Seaglass Route 104 source-owned waterbed

Patch 0554 admits only Seaglass Route 104's verified map and opaque native
`0x0a1` water. The material also follows lower-water pixels through mixed
bank and dock tiles when the upper source art is transparent, so the bed
pattern stays continuous beneath the bridge. Opaque deck and rail ink remains
native. A per-render cache stores visible water masks; overflow falls back
to an uncached cell instead of stopping the water pass. The private matched
host views preserve native 2D pixels, and independent visual review found
no dock seam. Three 130-frame host runs measured about 3.5% extra time;
the exact signed Thor visual and pacing gates remain required.

## Unbound Route 17 water elevation

Exact signed build `16c6a1c` passed independent scoped review of patch
0555's two source-owned Winter foliage remnants at `(56,19)` and `(57,21)`.
Its matched Route 17 water still failed: Auto and Winter show rectangular
dark-blue walls under western floating rocks that native 2D lacks. The same
walls appear in the prior signed `443cbfe` capture, so patch 0555 did not
introduce them. Preserve the failed captures and keep the build rejected.

The private source census for Unbound ROM `0x4b3d4957`, map `3/10`, layout
`0x0831e8d4`, found native water metatile `0x12b` on one continuous plane
with both elevation-0 and elevation-1 words. Generic `terrainRise` lifts
elevation-0 water by eight pixels, creating false walls where it meets
elevation-1 water. Patch 0556 normalizes only this exact map's resolved
elevation-0 water cells. A source check must preserve nearby shore, rock,
and land elevations; exact signed 2D/Auto/Winter full-size and motion review
remain required before any release credit.

Exact signed `762833f` reduced the central water walls, but independent
full-size Thor review still found rectangular blue faces beneath the western
rocks and along the upper border through all eight temporal frames. Its
native 2D control lacks these faces, so the candidate is rejected. A second
source census identified nine water-backed rock words with elevation zero:
their entire blue background was lifted by the generic fallback. The exact
four-cell water border was also raised outside the owned map. Patch 0557
levels only those source-confirmed cards and border water within this one
ROM/map/layout. The source census and compiled `terrainRise` assertions pass;
rock volume, exact Thor visual review, and whole-game qualification remain
open.

FRLG+ Pallet's source flower is a distinct two-blossom, 164-pixel silhouette
from metatile 4 against ground 17. The previous shared bloom volume collapsed
the pale heads in 3D. Patch 0558 gives the authored outline shallow front,
back, and exposed-edge faces with the live flower palette, scoped to ROM
`0x964763c0`. A prior analogous host replay showed native 2D parity, and the
current C++ stack passed syntax and source-projection checks. The current
patch still requires exact signed Pallet 2D/Auto/Winter Thor visual and motion
review; no whole-game flower credit follows from the host checks.

Exact signed `a7e9ae0` independently passed the Route 17 water-wall review
in native 2D, Auto, Winter, and eight temporal frames, but failed FRLG+
Pallet flower color. Its new volume read as pale pink or white caps where
native 2D has red blossoms with green bases; the build is rejected. Patch
0560 retains more of the exact source hue while mixing a smaller seasonal
tint. Syntax and source checks pass; matched signed Thor review is required
before accepting the flowers. Route 17 rock volume remains separate.

The Route 17 water in signed `a7e9ae0` passed independent 2D/Auto/Winter
review through eight temporal frames. Its native wet-rock silhouettes still
read flat. Patch 0559 separates exact source rock ink from the four water
colors on nine native cards, draws connected relief, and leaves the level
water underneath. A two-pass viewport height cache reduced measured host
cost from 0.97-2.42 ms to 0.18-0.24 ms per frame in three source windows;
this is host timing only. Exact signed Thor visual and field-pacing checks
remain required, including shoreline and winter review.

Signed `5b7ecb8` independently passed FRLG+ Pallet flowers' Auto color and
volume review but failed full Winter: petals and bases stayed vivid red and
green against complete snow for eight frames. Patch 0561 varies the exact
source flower's frost tint with the calendar transition. December 1 Auto
retains the signed Auto palette while manual full Winter adds visible frost.
Source calendar behavior, sampled color math, patch application, and Android
syntax pass; a fresh exact Thor visual review is required.

Exact `554ebe7` independently passed sampled Route 17 wet-rock and FRLG+
Pallet flower visual reviews. Route 17 also passed strict 65-second field
timing in 2D, Auto, and Winter at 59.7 FPS with no audio drops or late waits.
The independent flower review records only the Pallet sample; complete
flower-family and cartridge release gates remain open.

Gaia Celanto's blue and pink flowers share three bloom positions but place
their visible pixels in different source layers. On exact map `3/0`, blue
metatile `0x004` owns its petals in the upper layer; pink `0x280` owns the
palette variant in the lower layer. Each has 48 source-owned petal texels.
Patch 0565 uses separate masks, live palette material, three grounded stalks,
and shallow shaded sides, guarded by the ROM, map, layout and tileset pair.
The NDK syntax and exact-source checks pass. Local matched rendering is
unavailable after toolchain cleanup, so the new profile remains a visual
candidate until signed Thor 2D/Auto/Winter and motion review. Do not credit
Gaia flower coverage from the source patch alone.

Exact signed `1fbede2` restored blue and pink color but failed the independent
Celanto review: both flowers lost their native green leaf bases and still
looked like thin cups. The lower-left native NPC was also absent from Auto
and Winter stills; source-object position alone cannot distinguish movement
from culling. Keep the rejected capture. Patch 0566 derives an additional
126-pixel source leaf/base mask per variant and makes fuller petal crowns
over connected foliage. NDK syntax and source-mask checks pass; the new
geometry and NPC visibility require another exact signed Thor scene and
live-coordinate check before any Gaia flower or actor credit.

Exact signed `9d121ba` gave the petals rounder side rims, but independent
full-size 2D/Auto/Winter review still rejected both variants. The leafy pixels
looked like dark brown rings instead of connected native bases, and a native
blond NPC was absent from the 3D viewport. Source tracing found that the Gaia
flower branch never entered `sceneryMaterialTile`: its 48-row art was filled
from the already composed field texture beneath the sprite. Patch 0567 uses
the exact Celanto source tile for blue upper-layer `0x004` and pink lower-layer
`0x280`, applies bloom frost to petal pixels and a restrained seasonal leaf
tint to the separate 126-pixel leaf mask, and retains the normal path for all
other profiles. The patch applies cleanly and the Android C syntax check
passes; palette and connected-volume claims require exact signed Thor review.
The NPC remains a separate movement/occlusion diagnosis, not a flower pass.

Exact signed `e707bc3` proved that source-tile sampling changes the flower
material: the climate-off control shows green foliage and Winter frosts it.
Auto still turns the perennial flower leaves brown with the tree canopy's
Autumn palette, and the oversized petal extrusion plus separate petal/leaf
side faces reads as a cup. Independent review held both variants, while
visible Winter ground remained a scoped pass. Patch 0568 keeps the exact
source leaf hue outside frost, reduces petal thickness/bulge, moves foliage
closer to the petal surface and culls the double internal sides where the
petal and leaf masks meet. It was generated from the pinned upstream with all
prior `pk_wide.c` and prop-header patches replayed, then checked with `git
apply` and Android aarch64 C syntax. It is a candidate until full-size
exact signed Thor review. The Celanto actor remains unresolved: an assumed
object ID 2 was absent from native 2D and 3D saved states alike, so that
diagnostic cannot prove a renderer culling error.

Exact signed `01c8cd9` independently passed the sampled Celanto blue and pink
flower shapes and Winter ground: their connected green leaf bases and colored
petals replaced the earlier brown cups. This is a scoped Thor result, not
complete flower-family coverage. The same matched scene remains held because
a blond NPC at the lower-left edge appears in native 2D but not Auto/Winter.
The regular APK and 716 internal plus 487 external files were restored and
hash-verified. Live object ID 2 is absent in all modes because this actor is
beyond the native spawn area, yet still inside the widened field. The 2D wide
renderer draws unspawned map-template ghosts; the 3D path only drew two
previously reviewed pickup classes. Patch 0569 projects this one template
through the existing sprite depth path, guarded by exact Gaia ROM, map,
layout, tilesets, local ID and home coordinates. `takeGhosts` already excludes
live actors, preventing duplicates. Host patch application and Android C
syntax pass. Exact signed Thor 2D/Auto/Winter and live-spawn review remain
required before NPC or scene credit.

Modern Emerald's Rusturf Tunnel native weather 6 normally fogs green source
wall/border metatile `0x211`. The 3D path skips the weather sprites after
sampling geometry, leaving bright green margins and an overbright cave
center. Patch 0562 replays only live native fog over the exact ROM/map's
finished 3D frame. The source guard, patch application, and Android syntax
checks pass; the visual effect is experimental until exact signed Thor
2D/Auto/Winter entry, return, fog-motion, and pacing review. Other maps
must retain their original weather behavior.

Exact signed `d60ad05` cave entry/return motion matched native 2D in all
three modes, but independent full-size review rejected the fog image. The
weather replay reached the original 240x160 frame twice, washing out the
player, rock, stair treads, and strata; bright side panels also remained.
The renderer's ground-only pass had `frameTaken=false`, so that flag alone
could not protect the native frame. Patch 0563 restores ordinary weather
handling and limits the exact Rusturf replay to widened margins, regardless
of `frameTaken`. Source branch truth-table and Android syntax checks pass.
Exact signed cave color, motion, cue and pacing review remains open.

Exact signed `282305e` restored the cave center's native contrast and matched
2D/Auto/Winter entry and return positions, but independent full-size review
rejected bright side panels with hard seams. The native weather replay bypassed
OBJ pixel ownership, allowing overlapping fog tiles to blend repeatedly in
the margins. Patch 0564 starts margin-only OBJ arbitration after the volume
pass and restores one native weather sprite per pixel for the exact Rusturf
profile. The exact source fixture and Android syntax checks pass. A new signed
Thor cave review must confirm continuous fog and readable center geometry;
`282305e` remains rejected and cannot qualify for release.

Exact signed `30b5a39` restored one-sprite fog arbitration in Rusturf's wide
margins. Independent 2D/Auto/Winter full-size and motion review passed this
scoped cave scene, including entry and return coordinates; complete Modern
Emerald cave and cartridge gates remain open. The same build passed limited
Seaglass Route 104 waterbed and Lazarus Woods stump reviews. Woods map `0/99`
has scripted native weather `3`, so Auto and forced Winter correctly produced
identical frames (`native=1`, seasonal overlay hidden). For visible snow use
Lazarus Acrisia Mountains map `0/65` at `(27,29)`: an exact signed Thor
2D/Auto/Winter review passed snow coverage around the sampled trees, cliff
rims and steps while preserving readable actors and signs. Other maps and
climate timing remain unverified.

### Stock Johto asset batches

Gold and Silver have 368 matching map layouts and used metatile footprints
across 45 tileset and environment groups. The source census also checks
graphics spans, tile palette maps, and used collision data. Use those groups
to reuse geometry and choose sample fixtures. Crystal has its own source
identities and requires its own runtime evidence.

New Bark Town uses native map and connection identities to select connected
scenery. The stock Johto battle pilot checks the exact live tile layout and art
for a Sentret front pose and a Pidgey rear pose. It generates relief from each
pose and keeps the native command text and menus readable. The 256×144 host
viewport produced a 512×288 detail target. Hardware evidence is still required
for that output and its display filter.

HeartGold and SoulSilver match native texture and palette fingerprints before
sampling the four-layer 128×128 material atlas. New Bark path edges blend the
two material roles through the native dirt-to-turf indices. The first local
calendar pass applies to those outdoor ground surfaces while the native game
reports stable clear weather. It uses the shared civil date and wall-clock
weather slots. Native 1×, the lower screen, and the disposable save matched in
host comparisons. Full seasons, fast-forward, battles, and device performance
remain open for these cartridges.

The same visual climate setting also controls the sampled DS ground materials.
Original preserves the native colors at 2×. Automatic follows the local
calendar and wall-clock weather slots. Manual supplies the selected season and
weather for an admitted outdoor scene. Local host comparisons cover the native
1× display, the lower screen, and the saved game. Snow coverage in mixed turf
around building and tree bases still needs source-specific review.

New Bark's front pine and backdrop use two different 64×64 I4 sources with
the same palette. Match both source fingerprints on HeartGold and SoulSilver
before building crown relief. The backdrop repeats every 32 native texels.
Keep the clipped cards on the same texture grid so their silhouettes and
depth remain consistent when the camera moves. The host check covers the
northwest route from (690,392) to (690,393) and the southern grove from
(697,408) to (697,407). Run both routes on Thor and compare the crowns with
the native 1× view, the 2× climate presets, and the unaffected lower screen.
Check the house roofs, path edges, and visible water through movement.

Winter dusts the brighter needles of the verified front mesh. The shared
calendar and weather blend control its strength. Backdrop and clipped cards
retain their native needle colors because the repeated caps formed a pale grid
on the southern grove in device capture. Front frost requires exactly one
visible native owner of its source. The northwest host walk had one throughout
the sampled 99 frames. The southern walk had 12 or 13, and frost could transfer
between crowns as clipping changed. Compare Winter with Original at the same
2× resolution. Use the roof and west path to confirm the southern route phase
outside the top-screen minimap. Review movement, dark sides, branches and
winter ground at full size. Backdrop snow coverage and exact-build Thor
performance remain open.

### Matching field fixtures to source art

LeafGreen Route 2 shares 132 used metatiles with FireRed. The tree and fence
definitions can be reused with the verified LeafGreen source identities. Its
84 encounter-grass cells require the Route 2 layout and elevation in the grass
registry. Use the southern fixture for fences and the north fixture for grass.
Compare Viridian's frosted crowns against Route 1 under the same forced Winter
setting so a local correction preserves the earlier route's appearance.

Yellow Route 12 uses the native west bank signature to keep the stone material
continuous beside both water and docks. A shallow shelf varies the underwater
tone in the owned water strip. The host check compares the native position and
frame through the same short walk in Red, Blue, and Yellow. Use the matched
Thor viewport for the final edge and water review.

### DS resolution readiness

The in-game Display menu observes native GPU readiness while it is open.
Resolution selection becomes available after EGL, the compositor, and the
renderer finish initializing. A failed setup leaves the original CPU view
available, and loading a different cartridge gives GPU setup a fresh attempt.
Verify the renderer transition, the enabled resolution label, both displays,
and each cartridge's retained preference after relaunch on the Thor.

Modern Emerald's Route 101 meadow and ledge caps retain winter ground along
the visible Oldale connection. Match the Route 101 layout and its exact tile
masks before applying packed snow. The host comparison preserves the exposed
ledge faces and standalone Oldale views. Review the Route 101 middle and
northern views on the signed APK.

### Source-specific battle and flower depth

Gold, Silver and Crystal use native-resolution battle relief in Standard mode
for the verified Sentret and Pidgey art. The shared source masks keep the
original silhouettes and command menu intact. Compare Original, Standard,
and HD against the same Route 29 battle state on the Thor.

Gaia's Celanto petal and leaf faces share geometry at their material boundary.
Check the six source-matched blossoms in the close view and after the short
native walk in Automatic and Winter.

### Winter road and tree contact checks

Crystal's Route 29 road keeps its distinctive violet palette in Original and
Automatic views. The verified night road uses packed snow in Winter. Compare
both road sections on the Thor. Match the cartridge, map, tile and palette
before applying the winter material.

Modern Emerald's Route 101 applies loose snow to native turf where the two
tree-foot seams were visible in the north view. Review the nearby leaf and
ledge pixels at full size alongside the original middle-scene controls.

HeartGold and SoulSilver shade the source-matched New Bark flower petals and
leaves while preserving the native flower silhouettes and animation. Verify
the enhanced and Original screens in Automatic and Winter around the house.

Red's Route 12 gatehouse shares its twelve roof tiles with Yellow. Apply the
same shingle material to Red in the enhanced views and retain the native dark
edges. Check that the roof pattern remains visible under frost and the sign,
deck and shore remain intact in the gatehouse approach.

### Winter foliage and renderer references

Dramatic Shape Voxel Mod informs connected silhouettes, source-art side bands,
and contact shading. The native path uses those techniques on admitted source
profiles, including the Gen 1 Route 23 silhouettes and Crystal canopy bands.
The renderer also offers sampled shore beds and near-bank detail. Directional
shadow maps, scene reflections, and adjustable camera pitch still need matched
on-device evaluation. The pin for these comparisons is
[33dea39](https://github.com/scottcandy34/DramaticShapeVoxelMod-latest/tree/33dea39d52a36641bca9499ad8ad59774ac183ae).

Gen1Recomp provides the reference for distinguishing tiles by role and preserving
separate field and actor palettes. Pokédaisy uses its own source-aware matching
and original-game controls. The palette reference is
[cae6d0f](https://github.com/bryanthaboi/gen1recomp/tree/cae6d0f9fa350544d8856e6bfb083abf412c11c5).

The winter crown pass keeps a green leaf shadow beneath the source-owned snow
crest. The same seasonal blend applies to the admitted projected and fallback
canopies in FRLG+, Rocket Edition, and Odyssey. Review Pallet and its Route 21
border, Viridian Forest by the lab, and Fibernia. Check that the branch edge
stays connected through the transition and the ground, paths, doors, actors,
and water match their original material roles.

The three English Gen 1 Route 12 gatehouses share thirty source cells for the
roof and front wall. Blue uses the same slate roof treatment and Red and Blue
reuse the plaster material already verified for Yellow. Check that window
inks, door outlines, threshold, and bridge remain readable as the player
approaches. Verify both frost and dry materials in the enhanced view.

Modern Emerald keeps snow over the native turf bordering Oldale buildings
when they are visible from the Route 101 map connection. The eight matched
source masks keep the rear Pokémon Center strip and both foundations
continuous with the nearby ground. Verify the same positions on Route 101
and compare the unchanged direct Oldale and middle-route controls.

## FRLG+ Pallet connected lawn snow relief

The exact FRLG+ Pallet source has a south Route 21 connection inside the
fenced lawn. Patch 0654 admitted its reviewed floor cells to the shared HD
ground material. A current c19 host replay shows their Winter material is
sampled but loses visible contrast at the final 480×270 view, while the
source-owned tall-grass cell (13) is outside that material mask. Patch 0705
applies the existing 256×256 ground grain to those five source lawn cells
before projection, weighted by the live calendar winter blend. It skips
overlay holes and requires the exact FRLG+ Pallet south connection; native 2D
is unchanged. The matched host proof covers 2D, Auto and Winter at the
fence, pond and tree border. This is a host-scoped improvement pending an
exact signed Thor review and pacing check.

## Gaia Sabulo cave island sand lip

The Sabulo Cross cave island at the retained (43,23) fixture has a separate
three-cell native sand apron below its stone entrance. Its old south bevel
leaves a straight olive face about six display pixels tall. Patch 0706 keeps
the exact source guard and uses the existing shared south-bevel geometry to
taper that face to a shallow one-to-three-pixel lip. The sand top, live foam,
neighboring rocks and water stay source-owned. A current c19 matched host
replay changes only the apron at x173–220, y136–141 in the 480×270 view;
native 2D is identical. The old full-size Thor hold remains open until the
signed successor receives matched visual and motion review.
# Seaglass Route 104 waterbed contrast (0707)

The exact c19 host fixture at Route 104 (28,16) showed the 256×256 world-locked
sediment texture only faintly below the water plane. Patch 0707 increases the
existing depth-dependent sediment contrast for the source-owned Seaglass water
branch. It does not alter water masks, shore geometry, bridge holes, or native
2D rendering. The matched 2D/Auto/Winter host check and performance figures are
recorded in the private `seaglass-route104-c19-host` proof. This remains a
scoped host result until reviewed on an exact signed Thor build.

## Modern Emerald Route 120 upper-pond foam

Patch 0711 grounds the animated upper-pond foam at the Route 120 bridge
fixture (23,68). The native sprite previously sampled the raised north bank
at its sprite foot. On the voxel path, the exception requires Modern Emerald
CRC32 `263a1187`, map `0/35`, layout `0x08c52aec` and size 40×100. The native
OAM piece must be a 64×64 world object with tile 132, palette 3 and screen
Y below 64. Actors and the lower pond retain their original projection.
The owned upper foam uses rise −8 and clips to the water band at map rows
65–66, with a four-pixel inset at the top.

Run `tools/test_modern_route120_foam.py` against the replayed `pk_wide.c` for
departure from the exact source identity, the water-band bounds and the
native 2D and lower-pond bypass. Use the bridge fixture's pinned disposable
resume for paired 2D, Auto and Winter captures. The host control compares
eight stationary animation frames per mode. Review the upper pond, adjacent
cliff, bridge and lower pond on the exact signed Thor build before granting
device coverage.

## FRLG+ Pallet and Gaia Celanto petal relief

Patch 0712 deepens the existing source-owned flower profiles. FRLG+ Pallet
keeps its 164-pixel authored silhouette. Within that verified sprite, red
petal ink gets a higher, deeper front while the foliage recedes. Gaia
Celanto uses the existing authored petal masks for its blue and pink
metatile variants. Their crowns rise above a narrower leaf base. The
palette and source placement stay intact.

The paired host fixtures are Pallet (16,14) and Celanto (21,12). Compare
native 2D, Auto and Winter and verify that the change stays within the
flower groups. The exact signed Thor review still needs full-size stills,
motion across the flower beds and field pacing.

## Stock Gen 1 Viridian retaining ledges

Patch 0743 gives the mixed north and south jump-ledge metatiles a textured
turf cap and stone face. Use the stock English map-1 source placements in
tools/scenery-profiles/gen1-viridian-retaining-ledges.json. The y27
pass-through preserves native collision and stays level. It receives only
ground shading.

Replay the original Viridian Mart exterior state with matched 2D, Auto
and Winter controls at 384×216. Include the south-facing camera witness
and the original Blue Mart interior. Original 2D and the interior must be
pixel-identical. In 3D, check that changes stay within the projected ledge
bands. Review the level opening and native ledge traversal on the exact
signed Thor build before awarding interaction coverage.


## Yellow Route 12 dock and sediment depth

Patch 0745 applies to the verified English Yellow Route 12 map and tileset.
Sample the existing 256×256 sediment atlas through the live 0x14 wave
surface, using a continuous falloff to native shore and dock tiles. The lower
bed sample follows world coordinates. Model a shallow timber face on the
southern edge of an owned dock cell only where it touches source water.

Keep board grain visible across the complete 0x3c dock and the verified
crossing and sign apron. Use the existing verified rail volumes with timber
caps. Compare native 2D, Auto and Winter at the Thor's 256×144 render target.
Check the actual (6,11) to (7,11) walk and the wave phase. Retain the Red and
Blue controls and inspect the sign, player and shore at full size. Exact
signed-device review is still pending.


## Shared stock Gen 1 Route 12 docks and banks

Patch 0746 admits the same authored Route 12 docks, rails, north/west banks
and sediment across the three English cartridge revisions. A complete native
map census compared all 2,160 source cells and the 3,428 water quadrants.
This lets all three use one continuous depth grid. The 396 full dock cells
and the exact crossing, apron and rail words retain original collision.

Compare native 2D, Auto and Winter at (6,11) at the 256×144 render target.
Review the deck joins, sign, shoreline and actual timed wave frames at full
size. Compare a legal east step to (7,11) to check the actor and rail.
The matched host control checks native save-state parity and byte-identical
Yellow 0745 projection. Exact successor hardware review remains pending.

### Stock Johto New Bark night flowers

Silver and Crystal's New Bark map 24/4 places four flowers using source block
`0x04`, tile `0x03`, CGB attribute `0x01` at tile coordinates (13,37),
(15,37), (12,38), and (14,38). The existing renderer selected petal colors
using bright RGB thresholds. Those thresholds miss the night palette's dark
red and pink, leaving the small flowers visually flat. Patch 0763 reads the
same live palette's color indices 2 and 1 and gives the source-owned petals
a raised crown over a short stem. The native 2D route stays unchanged.

The isolated 480×270 host fixture for Silver and Crystal preserves the native
state and 2D frame byte-for-byte. Auto and Winter changes stay in the flower
bounds (179,130) through (209,148). A host-only night-color control uses the
two observed Thor petal RGB values; it is not a physical night test. Inspect
the exact signed successor on Thor at full size before giving flower sample
credit, including actor and tree overlap. Retain the 143ef7b A24 hold.

Ash Gray Route 12's top boundary has a second source tree pattern at exact
CRC `63478921`, primary tileset `082d4a94`: complete 2×3 crowns are
`180,181 / 30,31 / 38,39`; vertically stacked crowns replace the last pair
with `22,23`. Patch 0775 only recognized the `22,23` upper pair, so exact
bd28 A1 left broad teal and white cards along the top row and was rejected.
For a faithful host replay, bind the private Route 12 state, climate config 1,
the December 13 RTC phase, and the centered 480×270 field view. The earlier
climate 62 and November host view hid this failure. The guarded 0776 host A/B
replaces the cards with separate tiered crowns, leaves native 2D and FireRed
byte-identical, and awaits independent full-size Thor review on a successor.
The follow-on 0777 profile also accepts the `22,23 / 30,31 / 22,23`
overlap beside the companion. It keeps the lower tree's source crown and
replaces residual cyan/white fragments with separate front-facing tiers in
the matched December host view. This remains host-only evidence.

### Woodland battles and Pallet seasonal controls (0883)

The woodland stage requires the Rocket Edition cartridge, Viridian Forest
map 1/0 and the loaded layout at 0x082fe46c. Check a direct battle restore,
a map change and a return to the forest. A stale map, malformed save pointer
or other game must leave the stage on its ordinary path. The stage cache
includes this choice. The five shared meadow profiles use the opponent's
identified source silhouette to size the ground shadow. Compare the lifted paw,
roots and planted feet. Keep both empty foreground controls and the native
health and dialogue panels. Verify the registered bird's Tackle at every tick
from 663 through 702. At ticks 675–677 the object reaches x=128. Six-tick
sampling can skip the entire extension. Use the 286×160 camera and 572×320
detail buffer when matching the Thor, separately from native 240×160 controls.

In FireRed Pallet at (16,14), inspect the west sign through a walk west and
compare a flower-free diagnostic. The paired stems should leave the sign face
clear in both seasons. Check winter grain under the lower fence and across
the Route 21 connection, including the enclosed lawn. The planting profile
must leave the lab, actors and channel intact. In Red Pallet at (9,8),
the exact boundary signature permits a raised crown. The centre, face below
the lab, water and north opening must match the previous scene throughout
the breeze cycle. Run the original 2D control for each game.

These are development checks. A matched desktop replay does not qualify an
APK. Review the exact signed build on the Thor before recording a device result.


## Field motion, seasonal battles and paired challenges

See [the motion pipeline](motion-sources.md) for the pinned inputs, per-game
routes and fixture checks. Regenerate the owner table when the actor registry
changes. Keep unsupported routes visible in the report. Verify field weather
on both sides of a battle and require a native 2D control for each profile.


## 0886 · Solid field actors and real-time weather

The native pose, OAM bounds, owner, live map, source table and palette must
agree before using a solid figure. Keep the cartridge's ordinary character
renderer for unknown variants, partial native frames, palette transitions,
and roof-specific masks. The initial registry has 17 scene and owner rows
in five GBA profiles. All other games keep their existing field path.

The model is constructed at runtime from original geometric primitives and
colors read from the player's cartridge. It has separate head, body, arm
and leg transforms. Cull an interior face only when the adjacent voxel
belongs to the same joint. Check mirrored steps and opposing side views
for holes. Anchor the sole at the native depth row. A voxel overlapping a
foreground surface must lose the depth test.

The emulation thread generates 160 × 180 tiles over 32 × 36 field pixels.
The ordinary frame keeps a compact version for filters. The nearest-filter
GL path reads tiles from the same published frame. The higher density is
local to recognized figures. Check the native activation and GL draw logs
separately. Review the result at the final screen size, including menu
transitions, held frames, corner clipping and motion.

Short seasonal weather events use the same real-time clock as automatic
fronts. Test clear intervals, rain, mist and winter flurries with fixed
local timestamps. Brief snow leaves the existing snowpack unchanged.
Keep indoor and scripted weather tests separate. Trainer Trail milestones
are shared companion progress. Do not infer changes to cartridge saves
from a team goal or rematch.

Host runs and exact signed Android reviews are separate evidence.

### Field figures, battle relief and pine branches (0887)

Use the active cartridge palette and live pose for recognized figures.
For the six Game Boy profiles compare the field, walking and opening Start
in the same scene. In Gold and Silver verify no model survives over a menu.
For Radical Red include local dawn and palette transitions. The native
fallback is necessary while a sprite is only partially decoded.

Check roof edges, canopies and the ground at their bases in both seasons.
Compare silhouette, highlights and shadow on both battle poses, including
hit flashes and the original menu, across the 17 GBA profiles. On the two
DS profiles inspect the branched pines in an admitted scene, check camera
movement and snow and retain touch and menu controls. Changes on one
engine do not establish coverage on another. Use matching fixture, clock,
shader and APK identities in review.

### Perspective camera in Pallet Town (0888)

Red, Blue and Yellow share a 40-degree camera on the registered exterior.
Use the native map position to cast ground rays and project walls, sloped
roofs, windows and thresholds. Scale figures at their feet inside the
existing export tiles. A map, pose or viewport outside the supported set
keeps its existing camera. Never apply the lens to native dialogue, menus
or the original 2D view.

Compare the same start in summer and winter. Walk to the flower bed, past
the side of the lab and through its door. Check the southern resident at
the lower screen edge at 256 by 144. Watch the handoff between an offscreen
resident and its native sprite. Capture text and Start, then verify the
return to the field. Preserve the separate camera controls and baseline
frame digests.

Test the new resident, fence and flower surfaces independently in GBA.
Check that scripted overlays and snow coverage survive. In New Bark, use
the registered outdoor 2x scale and compare the player with 1x controls.
Shared boss tracking uses two-way consent, matched guides and current
session checks. It does not write story flags. A local two-peer test
cannot establish hardware multiplayer readiness.

### Camera depth in Pallet Town and New Bark Town

The field camera looks down at 40 degrees. Its near distance stops
magnification from running away. The camera never changes navigation,
interaction reach or the native position. Only accepted English map and
layout signatures use this path. Keep the original 2D display available.

In Red, Blue and Yellow, compare the sign and the yellow flower at (7,10)
in summer and winter. The earlier projected color surface dropped alternate
petal rows. Draw the actual triangles in the camera, then give the actor
pass the depth from before the flower bed. Check both the nearby player and
the resident across the street. Use a walking recording for parallax and
exclude the stationary minimap from horizontal displacement measurements.

In FireRed, use the Pallet lab scene at (16,14). Project the tree canopy,
roofs, walls and both actors at their respective ground elevations.
Test the lab door, menu, resident at the camera edge and 2D control.
In Gold, Silver and Crystal, check the four New Bark building footprints
at both supported widths, 256 and 320. Inspect the north sign and winter
canopy. Reject a failed signature instead of applying another town's layout.

For Better Emerald 2 Route 212, compare the dormant item with the collected,
changed-flag and changed-script controls. Only the registered item on its
original sand tile is eligible. Test collection separately.
A camera log confirms activation only. Device review and release remain separate.


### Camera regression checks

Bound the camera source once. The FireRed field already includes the
projected margins. Applying a second orthographic expansion increased
render time and caused audio underruns. Compare the same walk in summer
and winter. Keep the native field, actor geometry and visible map limits.

Check the eastern New Bark resident while walking right twice and back.
Keep a single ground plane for every row of one character. Inspect the
margin as the source engine loads and unloads the resident. At the lab in
Pallet, look for ground showing through either end of the roof near the
ridge and the overhang. Walk to the sign at (7,10), dismiss the text and
confirm the return to the street. At the same time check that the flowers
remain whole beside the player.

In Radical Red, test the change from live to dormant ownership during the
approach to the sign. Only known source art and positions are eligible.
Check before and after the native dialogue. Narrow viewports and other
owner flags still require independent review. No patch grants device credit.


### New Bark turn visibility

On the Gold and Silver east walk, inspect the instant the resident turns
north. Event 3 can propose a north step for one emulated frame while the
first object tile is pending. Require the home cell, same source owner,
pending direction and verified rear pose before drawing that transition.
Keep the actor at the current foot position. Compare Crystal and the
original 2D controls. Inspect every capture frame near the turn, as a
sparse contact sheet missed a 16 ms gap.

### Lower field camera and edge checks

The English Pallet and New Bark pilots share one off-axis lens. It looks
down 32 degrees from horizontal. The eye is slightly west of the player's
anchor. Roads running east and west stay level. A single projection places
the player, walls, tree crowns and foreground details. The inverse rays
include the same lateral shift on every ground elevation.

Compile tools/test_field_camera.c with the patched app/src/main/cpp include
directory and link libm. Run it with assertions enabled. It checks forward
and inverse projection at nine viewport sizes. Compare the camera marker
against the field output. Original 2D and native text must stay outside it.

At the Pallet lab, follow the player's brim as they pass the near roof.
Check both gable ends and the far right ground at the largest width.
Look toward Route 1 in Yellow and verify the registered ledges in both
seasons. For New Bark, check the small houses from the street behind them.
Keep the player visible above the roof and the door aligned to its warp.
Follow the east resident through the north turn and through natural edge
clipping. At the FireRed lab, check the western trim, treetop contact and
the resident beside the fence. Compare perspective movement on a straight
walk with the previous 40 degree camera using matching viewports and inputs.
Review stills, motion and pacing on the exact signed APK before release.

### Surface continuity at 32 degrees

Pallet's oblique pass hides parts of trunks and boughs behind their crowns.
A lower camera exposes the missing surfaces. Keep the original contact shadows,
then project the registered tree solids through the same lens as the houses.
Review the far tree line and the near corners during a turn in Red, Blue and
Yellow, both in summer and winter. Check the detailed border variety separately.

The upright New Bark resident uses one foot depth for its native front. A
second extruded layer at a different depth can pull the hair apart mid-turn.
Keep exact half-texel edges for actor pixels and leave the larger footprint for
foliage. Compare opaque pixels against the live pose and position in Gold,
Silver and Crystal. The east resident can move two pixels in Crystal. Verify
the native route and state hashes alongside any image comparisons. Retain
FireRed and the original 2D views as controls.

### Architectural relief and tree volume at the same pitch

The seven town pilots keep the 32-degree lens. Use a fixed view, pose and
season for the relief comparison. In Gen 1 Pallet, use the cartridge roof
pigment, project the porch, ridge, masonry and window surrounds as separate
surfaces and cap the foreground depth of overhanging trim at the wall plane.
Test the small houses and lab approach, east passage and return. A high flue
can clip feet in the rear lane. The lowered one sits on the front slope.
Check the new layered crowns in both seasons and sample the actor mask
separately from the contact shadow.

New Bark uses the original sheets on pitched roofs. Keep the low homes low
enough for the lane. A resident near the sign in Crystal requires one common
anchor during a pan and the transition from staged to native movement. Compare
both directions and the north approach with the original input sequence.
For FireRed check the projecting lab awnings, raised roof, skylight, vent
and pillars at the door and both side edges. A still view can miss a hat
crossing a raised lip. Desktop replays do not count as a Thor pass.
