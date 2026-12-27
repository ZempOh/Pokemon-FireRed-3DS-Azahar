"""Compare paired fixed-step handheld field replays. No ROM or private data is bundled."""
import json
from pathlib import Path
import re
from struct import pack
import sys

BASE = "mode 3\nkeys 30 0\nshot solo3\nhash\nmode 4\nkeys 30 0\nshot solo4\nhash\nmode 3\nkeys 30 r\nkeys 15 0\nshot end3\nhash\n"
GUEST = ("guest 24 4 13 8 1\nkeys 40 0\nshot guest3\nhash\nmode 4\nkeys 30 0\nshot guest4\nhash\n"
         "mode 3\nguest -1 0 0 0 0\nkeys 30 0\nshot back3\nhash\n")


def measure(old, new):
    header = pack("<ii", 512, 288)
    if any(len(data) != 8 + 512 * 288 * 4 or not data.startswith(header) for data in (old, new)):
        raise ValueError("Bad GPU readback")
    # Ignore one code level of rounding and the renderer's internal fourth channel.
    indices = [i for i, (x, y) in enumerate(zip(old, new)) if x != y and i % 4 != 3 and abs(x - y) > 1]
    if any(new[i] > old[i] for i in indices):
        raise ValueError("Unexpected brightening")
    return len({i // 4 for i in indices})


def replay(path, scene, guest, metric):
    script = BASE + (GUEST if guest else "")
    shots = re.findall(r"shot (\w+)", script)
    folders = [path / tag for tag in ("base", "proposed")]
    inputs = [(f / "state.st").read_bytes() for f in folders]
    if not inputs[0] or inputs[0] != inputs[1]:
        raise ValueError("Different starting states")
    reports = []
    for folder in folders:
        if (folder / "script").read_text() != script:
            raise ValueError("Unexpected input")
        text = (folder / "out.log").read_text(encoding="utf8", errors="replace")
        states = re.findall(r"hash clk \d+ native \w+ state \w+ map \S+ at \S+", text)
        labels = re.findall(r"^shot (\w+):", text, re.M)
        if labels != shots or len(states) != len(shots):
            raise ValueError("Missing checkpoint")
        draws = re.findall(r"shot \w+: (calls .*? figures \d+).*? gl 0\b" if scene else
                           r"shot \w+: (2D)\b", text)
        if len(draws) != len(shots):
            raise ValueError("Unexpected renderer or GL status")
        reports.append((states, draws))
    if reports[0] != reports[1]:
        raise ValueError("Game state or draw counts changed")
    result = {}
    for label in shots:
        pair = [(folder / (label + (".raw" if scene else ".240"))).read_bytes() for folder in folders]
        if scene:
            result[label] = metric(*pair)
        elif pair[0] != pair[1] or len(pair[0]) != 240 * 160 * 4:
            raise ValueError("Fallback frame changed")
    return len(shots), result


def compare(path, scene, guest=False):
    count, result = replay(path, scene, guest, measure)
    if scene and not (result["solo4"] and (result["solo3"] or result["end3"])):
        raise ValueError("No shading change in one of the two modes")
    return {"checkpoints": count, "darkerPixels": result}


def audit(root, data):
    routes = {k: v["path"] == "scene" for k, v in data["townCamera"]["profiles"].items()}
    routes.update({k: True for k in data["gbReplay"]})
    if len(routes) != 23:
        raise ValueError("Unexpected handheld profile count")
    return {key: compare(root / (key + ("@direct" if scene else "")), scene, key == "crystal-en")
            for key, scene in routes.items()}


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1]), json.loads(Path(__file__).with_name("results.json").read_bytes())), indent=2))

def panel(data):
    from html import escape
    results = json.loads(Path(__file__).with_name("field_contact.json").read_bytes())
    scenes = {k for k, v in data["townCamera"]["profiles"].items() if v["path"] == "scene"}
    scenes.update(data["gbReplay"])
    all_games = set(data["townCamera"]["profiles"]) | set(data["gbReplay"])
    if set(results) != all_games:
        raise ValueError("Incomplete contact replay data")
    rows = []
    count = rendered = changed = 0
    for name, run in results.items():
        labels = re.findall(r"shot (\w+)", BASE + (GUEST if name == "crystal-en" else ""))
        frame = run["darkerPixels"]
        scene = name in scenes
        if run["checkpoints"] != len(labels) or set(frame) != (set(labels) if scene else set()):
            raise ValueError("Missing contact checkpoint")
        if any(type(n) is not int or n < 0 or n > 512 * 288 for n in frame.values()):
            raise ValueError("Bad contact counts")
        count += len(labels)
        changed += sum(n > 0 for n in frame.values())
        rendered += len(frame)
        label = escape(data["policy"][name]["name"])
        if scene:
            summary = f'3D {frame["solo3"]} · 4D {frame["solo4"]} · 3D after walking {frame["end3"]}'
            if name == "crystal-en":
                summary += f'<br>Partner present · 3D {frame["guest3"]} · 4D {frame["guest4"]}'
        else:
            summary = "Three native fallback images unchanged"
        rows.append(f"<p><strong>{label}</strong><br>{summary}</p>")
    return f"""
      <h3>Player and partner contact shadows · PC · 2026-12-27</h3>
      <p>{count} paired checkpoints across {len(results)} profiles matched game state, clock and position.
        The {len(scenes)} rendered profiles also matched draw counts. {changed}/{rendered} GPU images
        showed darker pixels under characters. In Better Than Better Emerald 2 the first view hid the ground
        behind a roof. Walking brought the shadow into view.</p>
      <p>The other {count-rendered} captures used the unchanged native fallback.
        DS uses a separate renderer and is outside this comparison.</p>
      <details><summary>Pixels darkened by more than one RGB level per 512 × 288 image</summary>
      <div class="hardware">{''.join(rows)}</div></details>"""
