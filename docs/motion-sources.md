# Field motion and battle atmosphere

The patch uses optional visual layers. The original 2D setting, battle logic,
save data and story weather stay under the game’s control.

## Sources

[Dramatic Shape Voxel Mod](https://github.com/scottcandy34/DramaticShapeVoxelMod-latest/tree/33dea39d52a36641bca9499ad8ad59774ac183ae/lib)
by scottcandy34 is the source for the following adaptations. The maintainer
provided written permission for reuse, modification and republication of code.

| Source | How the Android renderer uses it |
|---|---|
| StadiumRig.lua and StadiumPack.lua | 30 Hz sampling, shortest rotation around a joint, loop starts and discontinuity handling |
| DayNight.lua and ForestAtmos.lua | Six sets of ambient and distant forest colors, with an original local time schedule |
| ShinyFx.lua | Star count, lifetime, growth and lift of the entrance ring on a matching shiny front |

The two short joint tracks, actor outlines and material response are original
to this project. Field figures use the player’s own game art. The importer
reads pinned numeric declarations without running external scripts. No Stadium
pack, third-party character art, proprietary animation files or game data ship
with this code. Other reference projects, including Gen1Recomp, Voxel Diorama,
PotatoVoxel and FireRed 3DS, contribute no new asset files to this patch.

## Rebuild the animation table

Use a local copy of the linked revision and the C++ directory from a replay
of the ordered patches. Run the commands from the builder repository.
Replace uppercase paths with local paths. The ledger and report stay private.

```sh
python tools/scenery_animation_profiles.py --dramatic DRAMATIC --cpp CPP --ledger LEDGER --report ROUTES --check
python tools/test_motion_pipeline.py
cc -std=c11 -I CPP tools/test_motion_rig.c -o motion-check
./motion-check
```

Omit `--check` to rebuild the numeric header after an intentional recipe change.
Each source file is checked against a pinned digest. Review and repin changes
before importing another revision. Pair each new ROM and image identifier with
its existing actor profile. A mismatch leaves the actor on the existing path.
Give special movers their own entries in the skip list. Keep the live slot
order identical to the field actor registry.

## Check a new route

* In Red, Blue and Yellow, start at Pallet Town. Compare the player and the
  two visible NPCs. Inspect their eyes, feet, sign overlap and flowers while
  walking. Yellow uses different graphics slots. Retain its follower renderer.
* The GBA rig attaches to registered human sprites by ROM, source image and
  local ID. Check the extreme step and resting poses at full size. Text and
  native 2D should be identical with the rig enabled and disabled.
* Meadow weather targets FireRed, FRLG+, LeafGreen, Ash Gray and Rocket Edition.
  Compare a matching battle in 2D, clear 3D, rain, snow and Auto. Keep the HP
  display, attacks and text clear. Test entering a cave or indoor map and
  setting a native weather flag. Both must suppress the cosmetic layer.
  Return to the field with weather disabled and check for leftover snow.
* The routing report lists every family in the supplied ledger, including
  unsupported routes. Registration is a source match. Require independent
  review of the signed hardware capture before assigning device credit.

## Wi-Fi Adventure

Trainer Trail adds a paired three-fight challenge. One player invites the other.
Both select an action, then the host resolves the turn. The next trainer unlocks
on a shared win. Lazarus uses its own opponent roster. Saving joint progress is
optional and requires a supported, validated pair. This feature leaves native
story flags unchanged. Test mismatched selections, disconnects and reconnects
on both peers before a release. Map sharing and the availability of a drawable
guest are separate capabilities.

## Importing an authorized field clip

For a local DSM3 model you created or are allowed to use, put its relative path,
owner number, lowercase SHA-256, permission record, zero-based joint index,
clip name, target slot and integer subpixels per source unit in a private JSON
array. The importer reads one joint per slot. Run it in a private directory.

```sh
python tools/test_clip_bridge.py
python tools/scenery_clip_bridge.py MANIFEST tools/scenery_motion.json OUTPUT
python tools/scenery_animation_profiles.py --dramatic DRAMATIC --cpp CPP --recipe OUTPUT/scenery_motion.json
```

Use `tools/test_clip_bridge.py` as a worked example of the manifest. It creates
an original one-joint rig, one triangle, a small material and two short loops.
The parser follows the DSM3 layout of the linked StadiumPack.lua. It binds
rotation, elevation and horizontal reach at 30 Hz. The Idle slot stretches
each key over nine ticks. Stride uses one tick per key. Each clip must begin
its loop at zero and have 2 to 120 keys. Review the motion before enabling it.

The local inventory records offsets and digests for geometry and materials.
Only the selected field joint tracks enter the numeric header. This importer
does not render the original mesh, transfer a full skeleton, import a
commercial animation library or override Pokémon attack selection. Never
commit private manifests, generated packs or unapproved tracks.
