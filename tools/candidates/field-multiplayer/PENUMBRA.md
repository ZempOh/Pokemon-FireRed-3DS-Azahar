## Player and visitor contact refinement

The outdoor depth build is the baseline. Apply field-penumbra.patch to
blend a tighter shadow core and a broader soft edge in the existing floor
shader. Both terms vanish at the original vertical cutoff. The core retains
the original peak directly below the feet. There are no extra draw calls.

Follow [the paired replay procedure](CONTACT.md) with the two builds above.
Recompile pk_scene3d_gl.cpp after the shader header changes. Compare
`python check_penumbra.py /private/runs` against field_penumbra.json.
The lighter and darker counts measure RGB channels with a shift larger
than one level. Peak measures the largest absolute channel difference.

On December 27, 2026 all 72 PC replay checkpoints passed. Of 42 enhanced
frames on 13 profiles, 41 had lighter channels and 34 had darker channels.
The largest shift was five levels. A roof concealed the first overhead
Better Than Better Emerald 2 contact. Both Crystal visitor captures showed
both directions of change. All 30 fallback frames on 10 profiles remained
byte-identical. No DS or device claims follow from these checks.
