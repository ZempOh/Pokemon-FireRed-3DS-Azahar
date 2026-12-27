"""Keep live device observations distinct from simulated link tests."""
from datetime import date
import json
from pathlib import Path
import re


def link_panel(run=None):
    if run is None:
        run = json.loads(Path(__file__).with_name("thor_link.json").read_bytes())
    builds = run["builds"]
    if len(set(builds.values())) != 3 or not all(
            re.fullmatch("[0-9a-f]{64}", key) for key in builds.values()):
        raise ValueError("Expected three distinct APK fingerprints")
    red, trade, match = run["red"], run["trade"], run["colosseum"]
    if (red["turns"] != [7, 7] or red["hp"] != [[2, 0], [0, 2]]
            or red["disconnectNotice"] is not True):
        raise ValueError("Check Red practice results")
    if (trade["games"] != ["firered", "leafgreen-en"]
            or trade["saveCounters"] != [[2, 4], [2, 4]]
            or trade["partySize"] != [3, 3] or trade["swappedLeads"] != [True, True]
            or trade["unchangedOthers"] != [2, 2]):
        raise ValueError("Incomplete reciprocal trade")
    if match["remainingHP"] != [3, 0] or any(match[k] != [True, True] for k in
            ("leadFromTrade", "returned", "partyPreserved", "trialMarkerOnly")):
        raise ValueError("Incomplete Colosseum evidence")
    peers = run["modernEmerald"]
    if ([p["mode"] for p in peers] != ["4D", "3D"] or any(
            p["samples"] < 1 or not 0 < p["meanFps"] <= 61 or p["underruns"] != 0
            or p["emptyPartyNotice"] is not True for p in peers)
            or len(run["protected"]) != 2 or min(run["protected"]) < 1):
        raise ValueError("Check both devices")
    fps = " · ".join(f'{p["mode"]} {p["meanFps"]:.2f} FPS ({int(p["samples"])} samples)'
                     for p in peers)
    return f"""
      <h3>Two Thors · live battles and trade · {date.fromisoformat(run["date"])}</h3>
      <p><strong>FireRed and LeafGreen · native single battle · {builds["colosseum"][:12]}</strong><br>
        Both opened with their traded leads. FireRed finished with 3 HP and LeafGreen with 0.
        Both returned to the Colosseum and retained their parties. Fresh-start markers stayed in trial storage.</p>
      <p><strong>Modern Emerald · Shared Map · same APK</strong><br>
        {fps}. No audio underruns. Both players saw the empty-party explanation when inviting.
        No match started in this test. All {sum(run["protected"])} protected save and state files matched their backups.</p>
      <p><strong>FireRed and LeafGreen · native trade · {builds["trade"][:12]}</strong><br>
        The leads exchanged places and the other two members on each side stayed unchanged.
        Both save counters advanced from 2 to 4. The trial folder was read-only during this trade,
        so fresh-start handling was checked separately in the battle above.</p>
      <p><strong>Red · practice · {builds["practiceLink"][:12]}</strong><br>
        Disposable parties completed two seven-turn matches. Remaining HP was 2–0 then 0–2.
        The peer saw a disconnect notice. Other profiles still need live battle and trade checks where supported.</p>"""
