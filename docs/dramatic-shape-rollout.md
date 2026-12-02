# Dramatic Shape renderer rollout

## Source and permission

Reference: Dramatic Shape Voxel Mod, pinned at `33dea39d52a36641bca9499ad8ad59774ac183ae`.
The user reports written permission from the author. Keep the private reference
clone and the permission record separate from public assets. Before publishing
copied source, retain the permission text, confirm that it covers this fork's
rights and public redistribution, and credit the author as specified. The mod
runs inside Gen1Recomp/LÖVE; Pokédaisy's Android C renderer cannot load it as a
plug-in. Port rendering stages, not the launcher or private ROM data.

## Implementation sequence

1. **Gen 1 starter:** Map Dramatic's tile-art classification and connected
   silhouette volumes to the existing Red, Blue and Yellow source profiles.
   Port the atlas-preserving side materials, bounded mesh construction, roof
   segmentation, water depth and contact shadows behind each game's 2D/3D
   switch. Begin with a matched Route 23 shrub and a building/shore/battle
   fixture. Preserve native text, interactions and actor depth ordering.
2. **Shared adapter:** Express source fingerprint, metatile/shape role,
   transparent foreground mask, material atlas region and geometry recipe as
   data. Feed the existing families for terrain, cliffs, shores, buildings,
   interiors, foliage, grass, flowers, fences, signs, stumps, rocks,
   interactive objects, people and front/rear Pokémon. Keep source-specific
   overrides and a bounded mesh cache; never ship extracted ROM art.
3. **GBA:** Map the sixteen English GBA profiles by shared tileset family.
   Compare FireRed controls and representative exceptions, then run the same
   adapter across all existing games.
4. **Johto and LeafGreen:** Gold, Silver and Crystal are located; Gold and
   Silver are recognized by the GBC companion,
   but the custom Gen 1 voxel gate needs Gen 2 mapping. HeartGold and
   SoulSilver are located and have recognized DS companion support and native
   DS 3D; their custom upgrade requires a separate DS graphics and climate
   adapter that preserves both screens and touch input. LeafGreen is located
   and needs a FireRed-family source profile. Add these six to the
   signed release matrix only after an on-device fixture and save round trip.

## Faster QA, with the release safeguard retained

Patch 0586 connects the source-silhouette pilot to the Android Gen 1 Route 23
shrub crowns behind the existing cartridge, map and block guards. A host check
passes the source shape and fallback paths; matched signed Thor views and pacing
remain required. Patch 0587 closes Gaia Celanto's source-owned flower heads.
Its host A/B changes only the six authored clusters in Auto and Winter, with
native 2D and FRLG+ controls unchanged. It also needs exact signed Thor review.
The first signed 0586 adapter compiled but live Yellow pixels exposed a 0/1
background checker that caused a complete fallback. Patch 0588 classifies the
2/3 leaf inks and adds a tiered crown; actual Red, Blue and Yellow host fixtures
now reach the callback, with unchanged 2D and emulator state. The a6 build was
not installed on the Thor. A new signed visual and pacing run is still required.
Signed CI candidates must run on `graphics/pokedaisy-upgrade`, where the
existing signing identity is available. The isolated development branch keeps
source and host checks but does not produce a Thor APK.

Signed d7eedc9 subsequently captured matched 2D/Auto/Winter Route 23 scenes
for Red, Blue and Yellow, plus Gaia Celanto, on the Thor. All twelve scene
modes reported field telemetry without a runtime fault (57.6-59.7 FPS spot
samples). The earlier opaque-crown failure is absent in the full-size views.
These are scoped observations, not full pacing, interaction, asset-family or
release qualification. The regular app and 716 internal plus 487 external
personal files were restored and hash-verified. Private evidence is under
`thor-rollout/hd-expanded-d7eedc9ede12-fixture-map-wide` and
`all16-thor/d7eedc9ede12-restored-original.json`. Exact APK SHA-256:
`91a56e296e03bdc1d45badaf631bd3605663b2e15e424537e9afd16f8989a3eb`.

## Upstream fidelity gap and color direction

The pinned Dramatic source has connected structure flood fills, source-art
8-pixel side bands and internal-face culling, per-corner ambient occlusion,
directional shadow maps, reflective wave-heightfield water, and an adjustable
camera. The current Route 23 adapter supplies a bounded source-derived crown
only. It must not be described as feature-equivalent or the most detailed
available renderer. Next, port source-owned side bands and neighbor lighting
to one matched scene before scaling the shared adapter. Preserve the original
2D path and frame budget.

Gen1Recomp uses separate BG/OBJ palette paths, map/zone assignments and
tile-role colors. The first Pokédaisy 3D-only ground tint trial preserved 2D
pixels but washed Yellow's Pallet ground into flat olive, so it was rejected.
Derive roof, foliage, water and actor material roles from the user's live ROM
colors instead of recoloring the whole ground. Keep this as original code and
review Gen1Recomp's GPLv3 conditions before any direct code reuse.

Use a seeded sample of each shared source family plus known outliers and
interactions. A passing representative can cover the same source group if
its source signature and APK hash match; exceptions remain individual. Run
short host checks first, group scenes into a single signed Thor session, and
measure long field/battle pacing only after visual and interaction blockers
clear. Minor polish findings can remain tracked after a scoped pass. Broken
2D switching, saves, story interaction, text, blocking visual occlusion,
startup audio or pacing still reject the exact APK. A fresh Thor baseline and
verified restore remain mandatory. Do not call host checks or older APK
captures a release pass. Do not publish any APK until its exact signed
artifact clears the release gate.

## Dashboard data

The dashboard polls local records every five seconds with no model calls.
`tools/expansion_games.json` tracks Gold, Silver, Crystal, LeafGreen, HeartGold and SoulSilver
separately from the existing 19-game qualification ledger. `qa_progress.py`
and the signed receipts remain authoritative for the existing games. Move
the Johto profiles into that ledger only when input, rendering and Thor
fixtures are ready; do not inflate existing qualification totals.
