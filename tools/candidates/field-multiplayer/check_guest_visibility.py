"""Compare Crystal town partner visibility with the previous PC GL renderer."""
import re
import sys
from pathlib import Path


def verify(control, proposed):
    inputs = (control / "script").read_text(encoding='ascii')
    if inputs != (Path(__file__).with_name("guest_visibility.txt")).read_text(encoding='ascii') or inputs != (proposed / "script").read_text(encoding='ascii') or "guest 24 4 10 11 1" not in inputs:
        raise ValueError("Unexpected guest input")
    logs = [(p / "out.log").read_text(encoding="utf8") for p in (control, proposed)]
    states = [re.findall(r"hash clk \d+ native \w+ state \w+ map \S+ at \S+", s) for s in logs]
    if states[0] != states[1] or len(states[0]) != 12:
        raise ValueError("Emulator state changed")
    for s in logs:
        if len(re.findall(r"shot .* gl 0\b", s)) != 12:
            raise ValueError("Incomplete GL checks")
    for name in ("init", "four", "back", "a1", "a3", "a6", "a7", "a4", "a5", "a2"):
        a, b = [(p / (name + ".raw")).read_bytes()[8:] for p in (control, proposed)]
        if len(a) != 512 * 288 * 4 or len(b) != len(a):
            raise ValueError("Unexpected frame size")
        if name != "a2":
            if a != b:
                raise ValueError("Control changed: " + name)
            continue
        def sample(x, y):
            return 4 * (512 * (287 - y) + x)
        region = [sample(x, y) for y in range(148, 165) for x in range(116, 148)]
        changed = sum(a[i] - b[i] > 40 for i in region)
        if changed < 100:
            raise ValueError("Guest body still hidden behind roof")
        print("Changed roof pixels", changed, "of", len(region))
    print("12 matching state checkpoints, 9 matching controls")


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
