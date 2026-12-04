"""Check a scoped host change against matched 2D/Auto/Winter captures.

The output is diagnostic evidence, not an on-device qualification receipt.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

from PIL import Image, ImageChops


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def timing(path: Path) -> float | None:
    match = re.search(r"Host emulation and render ms/frame ([0-9.]+)",
                      path.read_text(errors="replace"))
    return float(match.group(1)) if match else None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline-dir", type=Path, required=True)
    parser.add_argument("--candidate-dir", type=Path, required=True)
    parser.add_argument("--baseline-suffix", default="-fence")
    parser.add_argument("--candidate-suffix", default="-optimized")
    parser.add_argument("--expected-bbox", type=int, nargs=4, required=True)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--fixture-dir", type=Path, required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--patch", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    metadata = json.loads((args.fixture_dir / "rom.json").read_text())
    assert sha(args.rom) == metadata["rom_sha256"], "ROM identity mismatch"
    for name, expected in metadata["state_sha256"].items():
        assert sha(args.fixture_dir / name) == expected, f"fixture mismatch: {name}"
    expected = tuple(args.expected_bbox)
    records = {}
    for mode in ("2d", "auto", "winter"):
        base = args.baseline_dir / f"{mode}{args.baseline_suffix}.ppm"
        candidate = args.candidate_dir / f"{mode}{args.candidate_suffix}.ppm"
        a, b = Image.open(base).convert("RGB"), Image.open(candidate).convert("RGB")
        assert a.size == b.size == (480, 270), f"render size mismatch: {mode}"
        diff = ImageChops.difference(a, b)
        bounds = diff.getbbox()
        if mode == "2d":
            assert bounds is None, "native 2D changed"
        else:
            assert bounds is not None, f"{mode} has no visible change"
            assert expected[0] <= bounds[0] < bounds[2] <= expected[2]
            assert expected[1] <= bounds[1] < bounds[3] <= expected[3]
        records[mode] = {
            "baseline": {"path": str(base), "sha256": sha(base)},
            "candidate": {"path": str(candidate), "sha256": sha(candidate)},
            "changed_bbox": bounds,
            "changed_pixels": sum(any(channels) for channels in diff.get_flattened_data()),
            "baseline_ms_per_frame": timing(base.with_suffix(".log")),
            "candidate_ms_per_frame": timing(candidate.with_suffix(".log")),
        }
    report = {
        "scope": "host matched scene locality; Thor and release gates remain open",
        "source_commit": args.source_commit,
        "rom_sha256": sha(args.rom),
        "fixture_metadata": {"path": str(args.fixture_dir / "rom.json"),
                             "sha256": sha(args.fixture_dir / "rom.json")},
        "patch": {"path": str(args.patch), "sha256": sha(args.patch)},
        "expected_bbox": expected,
        "modes": records,
        "result": "host_scoped_pass",
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({mode: (row["changed_bbox"], row["changed_pixels"])
                      for mode, row in records.items()}))


if __name__ == "__main__":
    main()
