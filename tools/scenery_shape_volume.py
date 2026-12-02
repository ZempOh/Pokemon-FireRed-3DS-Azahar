"""Source-art silhouette volumes for cartridge-owned scenery profiles.

This is a host-side mesh recipe. It never reads a ROM or embeds source art;
callers pass a decoded opacity mask and material coordinates from the user's
own cartridge. Adapters can translate the emitted quads to each renderer.
"""

from __future__ import annotations

from collections import deque

def classify_mask(rows: list[str]) -> tuple[tuple[bool, ...], ...]:
    """Keep every opaque source pixel and leave enclosed gaps transparent."""
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("opacity mask must be a nonempty rectangle")
    if any(char not in ".#" for row in rows for char in row):
        raise ValueError("use # for solid source pixels and . for transparency")
    return tuple(tuple(char == "#" for char in row) for row in rows)


def classify_source_art(rows: list[str], ground_seeds: list[tuple[int, int]]):
    """Separate open air from enclosed light art by map-connected ground.

    Adapted from the background ownership approach in Dramatic Shape Voxel
    Mod's Structures.lua with permission supplied by the user. A pale window
    enclosed by ink stays material; pale pixels connected to mapped walkable
    ground become air. `rows` and `ground_seeds` come from a private ROM decode.
    """
    classify_mask(rows)  # validate dimensions and alphabet
    width, height = len(rows[0]), len(rows)
    if not ground_seeds or not any(0 <= x < width and 0 <= y < height and rows[y][x] == "."
                                   for x, y in ground_seeds):
        raise ValueError("at least one seed must touch mapped open ground")
    air = set()
    queue = deque(ground_seeds)
    while queue:
        x, y = queue.popleft()
        if not (0 <= x < width and 0 <= y < height) or (x, y) in air or rows[y][x] != ".":
            continue
        air.add((x, y))
        queue.extend(((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
    return tuple(tuple((x, y) not in air for x in range(width)) for y in range(height))


def volume_quads(rows: list[str], depth: float, atlas_x: int = 0, atlas_y: int = 0,
                 ground_seeds: list[tuple[int, int]] | None = None,
                 max_quads: int = 4096):
    """Emit closed top, base and boundary faces with source-pixel UVs.

    Each record is (face, four xyz vertices, four source-atlas uv vertices).
    Interior side faces are culled. The caller can merge coplanar runs and
    cache the result by source fingerprint, palette and geometry recipe.
    """
    if depth <= 0:
        raise ValueError("volume depth must be positive")
    if max_quads <= 0:
        raise ValueError("quad budget must be positive")
    mask = classify_source_art(rows, ground_seeds) if ground_seeds is not None else classify_mask(rows)
    height, width = len(mask), len(mask[0])
    faces = []
    def solid(x, y):
        return 0 <= x < width and 0 <= y < height and mask[y][x]
    for y in range(height):
        for x in range(width):
            if not mask[y][x]:
                continue
            uv = ((atlas_x + x, atlas_y + y), (atlas_x + x + 1, atlas_y + y),
                  (atlas_x + x + 1, atlas_y + y + 1), (atlas_x + x, atlas_y + y + 1))
            faces.append(("top", ((x, depth, y), (x + 1, depth, y),
                                  (x + 1, depth, y + 1), (x, depth, y + 1)), uv))
            faces.append(("base", ((x, 0, y + 1), (x + 1, 0, y + 1),
                                   (x + 1, 0, y), (x, 0, y)), uv))
            for label, nx, ny, corners in (
                ("north", x, y - 1, ((x + 1, 0, y), (x, 0, y), (x, depth, y), (x + 1, depth, y))),
                ("south", x, y + 1, ((x, 0, y + 1), (x + 1, 0, y + 1), (x + 1, depth, y + 1), (x, depth, y + 1))),
                ("west", x - 1, y, ((x, 0, y), (x, 0, y + 1), (x, depth, y + 1), (x, depth, y))),
                ("east", x + 1, y, ((x + 1, 0, y + 1), (x + 1, 0, y), (x + 1, depth, y), (x + 1, depth, y + 1))),
            ):
                if not solid(nx, ny):
                    faces.append((label, corners, uv))
            if len(faces) > max_quads:
                raise ValueError("source-art volume exceeds quad budget")
    return faces
