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
    latest = run["pairingSha256"]
    if not re.fullmatch("[0-9a-f]{64}", latest) or latest in (run["menuApk"], run["apkSha256"]):
        raise ValueError("Missing separate pairing build")
    groups = {"isolated": "Isolated", "pairing": "Pairing"}
    counts = {k: 0 for k in groups}
    repeats = []
    samples = underruns = faults = 0
    rows = []
    for key, peers in menus.items():
        title = escape(profiles[key]["name"])
        if key not in sessions:
            rows.append(f"<p>{title} · ⚪ Live session unverified</p>")
            continue
        case = sessions[key]
        group = case["build"]
        if group not in groups:
            raise ValueError("Unknown trial build")
        counts[group] += 1
        title += " · " + groups[group]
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
    for key, case in run["retests"].items():
        if (key not in sessions or sessions[key]["build"] != "isolated"
                or len(case["launch"]) != 2 or not case["observed"].strip()
                or set(case["devices"]) != {"1", "2"}):
            raise ValueError("Incomplete pairing retest")
        peers = []
        for d in ("1", "2"):
            stat = case["devices"][d]
            if stat["intactFiles"] != run["protected"][d] or stat["samples"] < 1:
                raise ValueError("Missing retest evidence")
            peers.append(f'Thor {d} · {escape(case["launch"][int(d)-1])} · {stat["meanFps"]:.2f} FPS')
        repeats.append(f'<p><strong>{escape(profiles[key]["name"])}</strong><br>'
                       + escape(case["observed"]) + "<br>" + "<br>".join(peers) + "</p>")
    visibility = run["visibility"]
    signature = visibility["apkSha256"]
    if (not re.fullmatch("[0-9a-f]{64}", signature)
            or signature in (run["menuApk"], run["apkSha256"], latest)):
        raise ValueError("Missing distinct visibility build")
    views = []
    for key, case in visibility["sessions"].items():
        if key not in sessions or not case["observed"].strip() or set(case["devices"]) != {"1", "2"}:
            raise ValueError("Incomplete visibility run")
        names = []
        for number, peer in case["devices"].items():
            if peer["intactFiles"] != run["protected"][number] or peer["samples"] < 1:
                raise ValueError("Missing visibility evidence")
            names.append(f'Thor {number} · {peer["meanFps"]:.2f} FPS · {peer["pssKiB"]/1024:.0f} MiB PSS')
        views.append(f'<p><strong>{escape(profiles[key]["name"])}</strong><br>'
                     + escape(case["observed"]) + "<br>" + "<br>".join(names) + "</p>")
    return f"""
      <h3>Partner visibility · {escape(visibility['source'])} · earlier QA build</h3>
      <p>Outdoor 3D draws a faint partner silhouette behind scenery. On PC, the Crystal roof test
        changed 420 of 544 sampled pixels by more than 40 red levels. All 12 state checkpoints
        and nine image controls matched, including the unobstructed views, 4D and disconnect.</p>
      <div class="hardware">{''.join(views)}</div>
      <small>ARM64 · {visibility["apkBytes"]:,} bytes · SHA-256 {signature}</small>

      <h3>Two-Thor checks · {escape(run['date'])}</h3>
      <p>Camera APK {run['menuApk'][:10]} · {2*len(menus)} menu comparisons matched on two devices.
        These checks cover the game title and multiplayer options only.</p>
      <p>Isolated QA {run['apkSha256'][:10]} · {counts['isolated']} profiles. Pairing QA {latest[:10]} · {counts['pairing']} new profiles.<br>
        {len(sessions)}/{len(menus)} additional Shared Map
        sessions reviewed. Each test used disposable progress. All {sum(run['protected'].values())}
        pre-existing QA save and state files retained their hashes after each recorded session.</p>
      <p>{samples:,} FPS samples · {underruns} audio underruns · {faults} fatal log entries.
        Frame rates are session means. PSS is one memory reading per device.
        These checks do not establish trade, battle or shared story support.</p>
      <div class="hardware">{''.join(rows)}</div>
      <h3>Pairing prompt retests · {escape(run['pairingSource'])}</h3>
      <p>Repeat sessions are excluded from the distinct game count and the FPS samples above.</p>
      <div class="hardware">{''.join(repeats)}</div>
      <small>Isolated APK SHA-256 {run['apkSha256']}<br>Pairing APK SHA-256 {latest}</small>"""
