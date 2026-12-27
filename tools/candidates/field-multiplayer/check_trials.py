"""Display physical results separately for the camera and isolated-storage APKs."""
from html import escape
import re


def trials_panel(data):
    run = data["thorTrials"]
    profiles = data["policy"]
    existing = ({"firered"} | set(data["startupRetest"]["liveSessions"])
                | set(data["followUp"].get("additionalSessions", {})))
    if (run["menuApk"] != data["dsReturn"]["apkSha256"]
            or not re.fullmatch("[0-9a-f]{64}", run["apkSha256"])
            or run["menuApk"] == run["apkSha256"]):
        raise ValueError("Check build identity")
    menus = run["menuPeers"]
    if len(menus) != 15 or not set(menus) <= set(profiles) - existing or any(n != 2 for n in menus.values()):
        raise ValueError("Missing two-device camera menu evidence")
    sessions = run["sessions"]
    samples = underruns = faults = 0
    rows = []
    for key, peers in menus.items():
        title = escape(profiles[key]["name"])
        if key not in sessions:
            rows.append(f"<p>{title} · ⚪ Live session unverified</p>")
            continue
        case = sessions[key]
        pair = case["devices"]
        if set(pair) != {"1", "2"} or not case["observed"].strip():
            raise ValueError("Missing paired observation")
        rates = []
        for number in ("1", "2"):
            stat = pair[number]
            if (stat["intactFiles"] != run["protected"][number]
                    or stat["samples"] < 1 or stat["pssKiB"] <= 0
                    or not 0 < stat["minFps"] <= stat["meanFps"] <= stat["maxFps"]
                    or min(stat["underruns"], stat["fatalLogEntries"]) < 0):
                raise ValueError("Inconsistent device measurements")
            samples += stat["samples"]
            underruns += stat["underruns"]
            faults += stat["fatalLogEntries"]
            rates.append(f'Thor {number} · {stat["meanFps"]:.2f} FPS · {stat["pssKiB"]/1024:.0f} MiB PSS')
        rows.append(f'<p><strong>{title}</strong><br>{escape(case["observed"])}<br>'
                    + "<br>".join(rates) + "</p>")
    if set(sessions) - set(menus):
        raise ValueError("Unknown or duplicate trial")
    return f"""
      <h3>Two-Thor checks · {escape(run['date'])}</h3>
      <p>Camera APK {run['menuApk'][:10]} · {2*len(menus)} menu comparisons matched on two devices.
        These checks cover the game title and multiplayer options only.</p>
      <p>Isolated QA APK {run['apkSha256'][:10]} · {len(sessions)}/{len(menus)} additional Shared Map
        sessions reviewed. Each test used disposable progress. All {sum(run['protected'].values())}
        pre-existing QA save and state files retained their hashes after each recorded session.</p>
      <p>{samples:,} FPS samples · {underruns} audio underruns · {faults} fatal log entries.
        Frame rates are session means. PSS is one memory reading per device.
        These checks do not establish trade, battle or shared story support.</p>
      <div class="hardware">{''.join(rows)}</div>
      <small>Isolated APK SHA-256 {run['apkSha256']}</small>"""
