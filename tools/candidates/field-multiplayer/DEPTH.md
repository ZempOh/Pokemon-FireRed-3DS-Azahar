## Outdoor depth in 3D and 4D

Clear-air haze now follows the focus distance. The fixed camera starts
the effect 2.8 cells beyond focus at default zoom and scales that offset
with zoom. The angled camera starts three cells beyond focus. Both use
the existing atmospheric colour, including its time-of-day tint. As
weather builds, the adjustment fades back to the original weather curve.
Indoor and cave lighting are outside the new calculation.

The 2026-12-27 Windows ANGLE software GPU replay used the same procedure
and inputs as [the contact checks](CONTACT.md). Compile the baseline with
the contact patch and the proposed runner with the extra field-depth.patch.
The original contact comparison must still use the two previous builds.

~~~sh
python check_depth.py /private/runs
python -m unittest test_depth test_contact
~~~

Compare the printed JSON with field_depth.json. Each image count measures
pixels with any RGB channel differing by more than one level. The first 72
rows of the bottom-up readback serve as a foreground control for these fixed
views only. The check also compares game state, position, clock, render
counts and GL status. The 10 native fallback games require identical bytes.

All 72 pairs matched the game and rendering checks. Modern Emerald's trees
and the distant house behind the Crystal visitor softened while both players
remained distinct. These are town samples. Rain, caves, DS and device
performance have no new coverage from this test.
