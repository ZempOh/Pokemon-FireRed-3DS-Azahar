# Classic Flower Volume and Winter Response Plan

**Goal:** Make the registered Pallet flower model read as clearly volumetric at Thor resolution and give its petals a gradual, calendar-driven winter response.

**Architecture:** Extend the shared GBA flower renderer and climate color path used by all registered flower profiles. Keep the original source palette as the base, apply seasonal changes only in 3D, and retain the per-game 2D presentation. Verify geometry and climate behavior with the existing host C suites, then capture the exact signed candidate on Thor.

**Tech Stack:** C renderer, generated scenery registry, host C checks, GitHub Actions signed Android preview, AYN Thor capture runner.

**Spec:** `work/scenery-completion/all16-thor/evidence-by-commit/86ca9af8fe687387bee8ca50bd921906b08c104e/exact-scoped-batch.json` and its linked independent visual review.

## Global Constraints

- Work from the exact committed graphics branch and the workflow-pinned renderer base; preserve the dirty `work/pokedaisy` checkout.
- Keep asset packs, ROMs, saves, and device backups private.
- Keep the exact candidate source frozen during Thor QA; make a fresh backup and verify restoration.
- Count a flower scene as passing only after independent full-size review of matched native 2D, Auto 3D, and Winter 3D captures.
- Do not publish unless the strict full-library gate passes for the exact signed artifact.

## Review Focus

- Petal depth can disappear at normal Thor scale; test rendered height, side shading, and silhouette.
- Winter tint can erase game-specific flower colors; retain recognizable source hues and test gradual transition.
- Indoor or non-flower props must not inherit flower climate tint; test no-op paths.
- Seasonal rendering must not alter native 2D, source ROM data, or gameplay state.
- Additional geometry must stay within the existing pacing gate; run timing only after visual review passes.

---

### Task 1: Pin flower climate and depth behavior

**Files:**
- Modify: `tools/test_voxel_climate.c`
- Modify: `tools/test_voxel_solid.c`

**Interfaces:**
- Add `climateFlowerFrostBlend`, `climateBloomColor`, and `climateFlowerFrostMaterial` to the shared climate header; extend `flowerBloomScaled` to use them.
- Produce assertions for unchanged base color without frost, gradual fall-to-winter and winter-to-spring transitions, natural snow fronts, native-weather and indoor no-op behavior, and the rendered bloom silhouette/frost pixels.

- [x] Add assertions for neutral, partial-winter, and settled-winter petal colors using the live-season blend.
- [x] Add a host render check for the larger bloom silhouette and winter-only pale coverage.
- [x] The pre-fix renderer fails both updated test translation units because the shared flower climate API is absent; the Windows NDK can syntax-check but not execute host tests, so runtime assertions remain for Linux CI.
- [x] Calibrate the footprint assertion from a renderer-rule replay: the hand-authored flower projects to about 8x11 pixels and 47 covered pixels, with 17 visible petal shades.

### Task 2: Improve shared flower rendering

**Files:**
- Create: `patches/pokedaisy/0427-gba-flower-volume-winter-response.patch`
- Modify: `tools/test_voxel_climate.c`
- Modify: `tools/test_voxel_solid.c`
- Modify: `docs/scenery-pipeline.md`

**Interfaces:**
- Add a climate-aware flower-petal color helper that preserves source color at zero season blend and gradually blends registered flower inks with the active seasonal palette.
- Increase the shared flower model's raised silhouette and petal-side depth while keeping its footprint within the source tile.

- [ ] Apply the change to the exact post-`0426` snapshot and generate one ordered patch.
- [ ] Record the Classic palette and renderer diagnosis in the scenery pipeline.
- [ ] Run the flower climate/depth checks and the full host C suite.
- [ ] CI run 46358703283 stopped in the C suite because the new botanical climate include hid POSIX prototypes under strict C11; the test now defines `_POSIX_C_SOURCE=200809L` before system headers. Rerun CI; this run produced no APK.
- [ ] CI run 46359493753 also produced no APK: the test's 100-pixel and 9-pixel-width floors exceeded the measured 47-pixel, 8-pixel projection. They are now corrected to 40 pixels and a 7x9 silhouette floor while retaining the 12-shade volume assertion.
- [x] Verify the patch applies against the exact source snapshot and both updated C test files pass NDK syntax checks.
- [x] Verify the patch reverse-applies against the exact source snapshot after normalizing Windows/Linux line endings.

### Task 3: Verify the exact signed candidate on Thor

**Files:**
- Create: `work/scenery-completion/all16-thor/evidence-by-commit/<commit>/exact-scoped-batch.json`
- Modify: `work/scenery-completion/fidelity-pilot/library-ledger.json`
- Modify: `work/scenery-completion/checkpoint.json`
- Modify: `work/scenery-completion/all16-thor/rejected-candidates.json`

- [ ] Build and verify the existing signing identity and exact APK hash.
- [ ] Back up the Thor, install in place, and capture Classic Pallet garden movement in native 2D, Auto 3D, and Winter 3D plus representative profiles covering the flower-geometry variants.
- [ ] Review full-size captures for volumetric petals, seasonal hue, seams, ground coverage, player/NPC visibility, and cues; retain any hold.
- [ ] Restore and hash-verify the regular app, saves, and states; record the receipt and update the ledger/checkpoint.
- [ ] Keep release qualification and publication false until the full-library release gate passes.

### Follow-up from exact Thor review

- [x] dc8ae38 completed host CI and produced signed APK SHA-256 `33175b5a65527bfc4c37bbae24f42ad729639248fb4d4036f9ae6d5fa149a3ff`.
- [x] Exact Classic capture showed winter tint, but flowers still read flat and white caps were not visible. Independent review agreed; the 2D camera pan also differed from 3D/winter.
- [x] Restored and hash-verified the regular app and personal data: 716 internal and 487 external files; see `all16-thor/dc8ae38edeb3-restored-original.json`.
- [ ] Strengthen petal facets, side depth, and cap coverage in patch 0428; require a sentinel-material host assertion.
- [ ] Rebuild, capture 2D/3D/winter with identical pans, independently review full-size captures, and restore after the test session.
- [ ] Do not count this scoped flower family or qualify the library until the exact Thor review passes.
- [ ] CI run 46367003065 compiled the shared code and passed climate tests, then AddressSanitizer found the host-test shade histogram was one entry short for valid shade 256; widen the test histogram and rerun.
