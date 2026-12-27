"""Validate candidate inputs and produce a clean, source-only overlay for review."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def read(path):
    return path.read_bytes().replace(b"\r\n", b"\n")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare(source, overlay):
    plan = json.loads((HERE / "manifest.json").read_bytes())
    if overlay and overlay.exists():
        raise SystemExit("Choose a new output folder. Existing files are never replaced.")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        bad = []
        for name, (expected, _) in plan["files"].items():
            path = source / name
            actual = read(path) if path.is_file() else None
            if (None if actual is None else sha(actual)) != expected:
                bad.append(name)
            if actual is not None:
                dest = root / name
                dest.parent.mkdir(exist_ok=True, parents=True)
                dest.write_bytes(actual)
        if bad:
            raise SystemExit("Incompatible source files\n" + "\n".join(bad))
        for patch, expected in plan["patches"].items():
            data = read(HERE / "patches" / patch)
            if sha(data) != expected:
                raise SystemExit(f"Patch digest mismatch for {patch}")
            subprocess.run(
                ["git", "-c", "core.autocrlf=false", "apply", "--whitespace=error", "-"],
                cwd=root, input=data, check=True,
                env=dict(os.environ, GIT_CEILING_DIRECTORIES=str(root.parent)),
            )
        changed = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
        if changed != plan["files"].keys():
            raise SystemExit("Unexpected file list")
        for name, (_, expected) in plan["files"].items():
            if sha(read(root / name)) != expected:
                raise SystemExit(f"Unexpected result for {name}")
        if overlay:
            shutil.copytree(root, overlay)
        print(f"Verified {len(changed)} files across {len(plan['patches'])} patches")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Android project root of QA candidate 28")
    parser.add_argument("--overlay", type=Path, help="Create a new directory with the changed files")
    args = parser.parse_args()
    prepare(args.source, args.overlay)
