"""Keep Pallet lab roof behind the northern house facades at stock camera pitch."""

from pathlib import Path


def projected_y(source_y: int, height: int) -> int:
    # pk_wide_voxel.h: voxelY() without the camera-dependent constant.
    return (3 * source_y) // 4 - height


def test_lab_rear_roof_clears_northern_facade() -> None:
    source = Path(__file__).resolve().parents[1] / "patches/pokedaisy/0701-clear-gen1-pallet-northern-facade.patch"
    patch = source.read_text(encoding="utf-8")
    assert "redHouse(&view,art,labX,labY,labWidth,64,20" in patch
    assert "eaveY=voxelY(&view,labY-2,22)" in patch

    # Native Pallet layout: upper houses end at y=96; lab begins at y=128.
    # Roof first step reaches two source pixels behind the lab and z=height+2.
    northern_facade_bottom = projected_y(96, 0)
    lab_roof_back = projected_y(128 - 2, 20 + 2)
    assert lab_roof_back >= northern_facade_bottom

    # The former height 24 projected into the northern facade.
    assert projected_y(128 - 2, 24 + 2) < northern_facade_bottom


if __name__ == "__main__":
    test_lab_rear_roof_clears_northern_facade()
    print("Gen 1 Pallet roof clearance source check passed")
