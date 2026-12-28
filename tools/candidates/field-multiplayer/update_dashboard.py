"""Update the field and multiplayer section in the existing development dashboard."""
import argparse
from collections import Counter
from html import escape
import json
from pathlib import Path
from check_tracks import track_panel
from camera_report import camera_panel
from check_loopback import loopback_panel
from check_trials import trials_panel
from check_thor_link import link_panel
from check_device_round import panel as device_round
from check_contact import panel as contact_panel
from check_depth import panel as depth_panel
from check_receipt import receipt_panel
from check_practice import battle_panel
from check_cable_profiles import cable_panel
import re

HERE = Path(__file__).resolve().parent
PAGE = HERE.parents[1] / "scenery-dashboard/index.html"
START = "<!-- field-multiplayer begin -->"
END = "<!-- field-multiplayer end -->"
MENUS = {
    "CABLE": "Cable",
    "CLOSED": "No room",
    "DS_WIRELESS": "DS wireless",
    "LIMITED": "Limited",
    "UNKNOWN": "Unknown",
}


CSS = """    #fieldMultiplayer { margin:16px 0; padding:16px; border:1px solid var(--line); border-radius:12px }
    #fieldMultiplayer h3 { margin:18px 0 6px }
    #fieldMultiplayer .pair { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px }
    #fieldMultiplayer figure { margin:0 }
    #fieldMultiplayer figure img { width:100%; border-radius:6px; display:block; margin-top:5px }
    #fieldMultiplayer figcaption { font-size:.85rem; color:var(--muted) }
    #fieldMultiplayer .failure { color:#ff9898 }
    #fieldMultiplayer .pass { color:var(--mint) }
    #fieldMultiplayer .review { color:var(--amber) }
    #fieldMultiplayer .pending { color:var(--muted) }
    #fieldMultiplayer .matrix th:first-child { white-space:normal; min-width:9rem }
    #fieldMultiplayer p { line-height:1.5; margin:8px 0; font-size:0.925rem }
    #fieldMultiplayer summary { padding:10px 0; font-weight:650; cursor:pointer; color:var(--mint) }
    #fieldMultiplayer table { border-collapse:collapse; width:100%; font-size:0.875rem }
    #fieldMultiplayer th, #fieldMultiplayer td { padding:8px; text-align:left; border-bottom:1px solid var(--line); white-space:nowrap }
    #fieldMultiplayer thead th { position:sticky; top:0; background:#1d2b22 }
    #fieldMultiplayer .matrix { overflow:auto; max-height:420px }
    #fieldMultiplayer .hardware { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr)); gap:12px }
    #fieldMultiplayer .hardware p { padding:10px; border:1px solid var(--line); border-radius:8px }
    #fieldMultiplayer .matrix td.device { white-space:normal; min-width:9rem }
    @media (max-width:700px) {
      #fieldMultiplayer .matrix { max-height:65vh }
      #fieldMultiplayer table, #fieldMultiplayer tbody { display:block }
      #fieldMultiplayer thead { position:absolute; width:1px; height:1px; overflow:hidden; clip-path:inset(50%) }
      #fieldMultiplayer tr { display:block; margin-bottom:14px }
      #fieldMultiplayer .matrix th:first-child { display:block; position:sticky; top:0; background:#1d2b22 }
      #fieldMultiplayer .matrix td { display:grid; grid-template-columns:42% 1fr; gap:8px; white-space:normal; overflow-wrap:anywhere; padding:5px 8px }
      #fieldMultiplayer .matrix td::before { content:attr(data-label); color:var(--muted) }
    }
    #fieldMultiplayer small { color:var(--muted); overflow-wrap:anywhere }
"""


GYMS = ("seaglass", "modern-emerald")
STATES = {
    "verified": ("pass", "🟢 Verified"),
    "partial": ("review", "🟡 Partial"),
    "failed": ("failure", "🔴 Failed"),
    "development": ("pending", "🔵 In development"),
    "untested": ("pending", "⚪ Untested"),
    "na": ("pending", "➖ Not applicable"),
}


def status(value):
    tone, text = STATES[value]
    return f'<span class="{tone}">{text}</span>'


def integrity(summary):
    if summary is None:
        return "Save check · " + status("untested")
    total, intact, added = (summary[key] for key in ("before", "intact", "added"))
    if not (0 <= intact <= total and added >= 0):
        raise ValueError("Invalid file counts")
    state = "untested" if not total else "verified" if intact == total else "failed"
    return f'{status(state)} · {intact}/{total} prior save and state files unchanged · {added} new since baseline'


def gym_panel(data):
    physical = data["physical"]
    follow = data["followUp"]
    if set(follow["profiles"]) != set(GYMS):
        raise ValueError("The follow-up only covers the two Dewford Gym profiles")
    digest = follow["apkSha256"]
    if digest and (not re.fullmatch("[0-9a-f]{64}", digest) or digest == data["apkSha256"]):
        raise ValueError("The follow-up requires its own APK SHA-256")
    hardware = follow["device"]
    tested = any(v in ("verified", "partial", "failed")
                 for run in follow["profiles"].values() for v in run.values())
    if tested or follow["saveIntegrity"] is not None:
        if not digest or not follow["date"] or hardware not in (1, 2):
            raise ValueError("Record the follow-up APK, date and Thor number before reporting results")
    pc = follow["pc"]
    fixed = pc["fixedStep"]
    timing = pc["detectorMedianUs"]
    base = []
    new = []
    for key in GYMS:
        name = escape(data["policy"][key]["name"])
        gym = physical["profiles"][key]["gym"]
        base.append(f'<p><strong>{name}</strong><br>Walking · {status(gym["walking"])}<br>'
                    f'Dialogue · {status(gym["dialogue"])}<br>'
                    f'{gym["meanFps"]:.2f} fps mean · {gym["samples"]} samples · {gym["underruns"]} audio underruns</p>')
        checks = follow["profiles"][key]
        results = [f'{mode} · Walk {status(checks["walking" + mode])}<br>'
                   f'{mode} · Dialogue {status(checks["dialogue" + mode])}' for mode in ("3D", "4D")]
        run = follow["performance"][key]
        new.append(f'<p><strong>{name}</strong><br>{"<br>".join(results)}<br>'
                   f'{run["meanFps"]:.2f} fps mean · {run["samples"]} samples · {run["minFps"]}–{run["maxFps"]} fps<br>'
                   f'{run["pssKiB"]/1024:.1f} MiB PSS · {run["underruns"]} audio underruns · {run["fatalLogEntries"]} fatal log entries</p>')
    title = " · ".join(filter(None, (escape(follow["date"] or ""), f"Thor {hardware}" if hardware else "")))
    build = f'<small>Gym retest APK SHA-256 {digest}</small>' if digest else '<small>Follow-up APK pending</small>'
    return f"""
      <h3>Dewford Gym · Dialogue fix{" · " + title if title else ""}</h3>
      <p>{escape(follow["build"])} Source {escape(follow["sourceRevision"])}.
        {escape(follow["observation"])}</p>
      <div class="hardware">{"".join(new)}</div>
      <p>After the gym retest, before FireRed · {integrity(follow["saveIntegrity"])}</p>
      <details>
        <summary>Before the fix · Dewford Gym on Thor 1 · {data["apkSha256"][:10]}</summary>
      <p>Both games ran in Normal 2D, 2D+, 3D and 4D Mode. In 3D and 4D the light followed the player while walking.
        When dialogue opened, the circle shifted away from the player and clipped the character.</p>
      <div class="hardware">{"".join(base)}</div>
      <p>After both gym sessions · {integrity(physical["gymSaveIntegrity"])}</p>
      </details>
      {build}
      <details>
        <summary>Dialogue fix on PC · {pc["detectorChecks"]} detector checks passed</summary>
        <p>Across {pc["dialoguePairs"]} dialogue comparisons at 512 × 288, the bottom {pc["dialogueRows"]} rows,
          including the full text panel, matched pixel for pixel. All {pc["nativeAndStatePairs"]} native frame and emulator state pairs matched.</p>
        <p>In the fixed-step replay, {fixed["matchingBottomRows"]}/{fixed["captures"]} captures retained the same bottom rows.
          All {fixed["unchangedWithoutDialogue"]} captures without a message matched across the full frame, including after dialogue closed.
          All {fixed["nativeAndStatePairs"]} native frame and state pairs matched.
          Draw calls and texture and mesh usage matched in {fixed["matchingResourceCounts"]} captures. GL errors · {fixed["glErrors"]}.</p>
        <p>Median detection time across {timing["shuffledBatches"]} shuffled batches was {timing["darkMask"]:.2f} µs for the dark mask
          and {timing["syntheticDialogue"]:.2f} µs with synthetic dialogue, excluding drawing.
          These checks are separate from the original PC suite totals. Untested areas include {escape(", ".join(pc["untested"]))}.</p>
      </details>"""


def device_retest(data):
    run = data["followUp"]
    fire = run["fireRed"]
    profiles = data["policy"]
    matches = run["menuMatches"]
    if matches.keys() != profiles.keys() or not all(v in (1, 2) for v in matches.values()):
        raise ValueError("Check device evidence against the full profile list")
    counts = Counter(matches.values())
    results = []
    for number, stats in fire["devices"].items():
        results.append(f'<p><strong>Thor {escape(number)} · {stats["meanFps"]:.2f} fps mean</strong><br>'
                       f'{stats["samples"]} samples · {stats["minFps"]}–{stats["maxFps"]} fps · '
                       f'{stats["pssKiB"] / 1024:.1f} MiB PSS<br>'
                       f'{stats["underruns"]} audio underruns · {stats["fatalLogEntries"]} fatal log entries<br>'
                       f'Cold library launch · {stats["coldLibraryMs"]} ms<br>'
                       f'{integrity(stats["saveIntegrity"])}</p>')
    sessions = []
    latest = []
    startup = data["startupRetest"]
    current = startup.get("liveSessions", {})
    linked = {"firered": fire, **run.get("additionalSessions", {})}
    if "firered" in run.get("additionalSessions", {}):
        raise ValueError("FireRed already has a session")
    entries = [(sessions, key, case) for key, case in linked.items()]
    entries.extend((latest, key, case) for key, case in current.items())
    for group, key, case in entries:
        if key not in profiles or set(case["devices"]) != {"1", "2"}:
            raise ValueError("Live coverage requires a registered profile and both peers")
        if group is sessions and key == "firered":
            if not case["network"].strip():
                raise ValueError("Missing FireRed session observations")
            continue
        if not case["link"].strip() or not case["observed"].strip():
            raise ValueError("Live coverage requires session observations")
        names = escape(profiles[key]["name"])
        rates = []
        for n, r in case["devices"].items():
            if r["samples"] < 1 or not 0 <= r["minFps"] <= r["meanFps"] <= r["maxFps"]:
                raise ValueError("Invalid live session frame-rate summary")
            rates.append(f'<p><strong>Thor {n} · {r["meanFps"]:.2f} fps mean</strong><br>'
                         f'{r["samples"]} samples · {r["minFps"]}–{r["maxFps"]} fps · '
                         f'{r["pssKiB"]/1024:.1f} MiB PSS<br>'
                         f'{r["underruns"]} audio underruns · {r["fatalLogEntries"]} fatal log entries<br>'
                         f'{r["intactFiles"]} earlier save and state files unchanged</p>')
        warning = f'<p class="review">🟡 {escape(case["issue"])}</p>' if case.get("issue") else ""
        group.append(f'<h3>{names} · {escape(case["link"])} · {escape(case["date"])}</h3>'
                        f'<p>{escape(case["observed"])}</p><div class="hardware">{"".join(rates)}</div>'
                        f'{warning}')
    camera_summary = ""
    if current:
        angled = overhead = 0
        for case in current.values():
            views = set()
            for device in case["devices"].values():
                tilt = "4D Mode" in device.get("modes", [])
                flat = device.get("limitation") == "4D overhead"
                if tilt and flat:
                    raise ValueError("Conflicting 4D results for the same device")
                views.add("angled" if tilt else "overhead" if flat else "unknown")
            angled += views == {"angled"}
            overhead += views == {"overhead"}
        pending = len(current) - angled - overhead
        camera_summary = f"""
      <p><strong>Paired sessions on this build · {len(current)}/{len(profiles)}</strong><br>
        {angled} with angled 4D on both Thors · {overhead} overhead on both · {pending} mixed or unverified</p>"""
    coverage = set(linked) | set(current) | set(data["thorTrials"]["sessions"])
    native = run["nativeChecks"]
    return f"""
      <p><strong>Live multiplayer tested · {len(coverage)}/{len(profiles)} profiles ({len(coverage) / len(profiles):.0%})</strong><br>
        Distinct games played on both devices across builds. Menu checks and PC replays are excluded.</p>
      <h3>First-draw build · {escape(startup["date"])} · {escape(startup["apkSha256"][:10])}</h3>
      <p>{escape(startup["deviceStatus"])}</p>
{camera_summary}
      {"".join(latest)}
      <h3>Earlier lighting build · {escape(run["date"])} · {escape(run["apkSha256"][:10])}</h3>
      <p><strong class="pass">🟢 {len(matches)}/{len(profiles)} multiplayer menus matched</strong>.
        Thor 1 checked {counts[1]} profiles and Thor 2 checked {counts[2]}. The comparison included the game title and the trade, battle, Co-op and Shared Map rows.</p>
      <p><strong>FireRed · {escape(", ".join(fire["modes"]))}</strong><br>{escape(fire["network"])}</p>
      <div class="hardware">{"".join(results)}</div>
      <p class="review">🟡 {escape(fire["review"])}</p>
      {"".join(sessions)}
      <p>Trading, linked battles and shared story progression remain untested.
        Save counts exclude preferences. New files include QA test saves, resume states and automatic backups.</p>
      <p>PC rerun · {native["visitorPaths"]} classic and {native["dsPaths"]:,} DS movement paths passed.
        The APK retained {native["sameJniExports"]} JNI exports and {native["unchangedApkEntries"]} unchanged entries.</p>"""


def walk_summary(run):
    walks = run["walk"]
    if walks.keys() != run["profiles"].keys():
        raise ValueError("Missing DS walk profile")
    matches = 0
    for modes in walks.values():
        if set(modes) != {"3", "4"}:
            raise ValueError("Missing DS walk mode")
        for report in modes.values():
            if (len(report["bytes"]) != 3 or len(report["pixels"]) != 2 or
                    not all(type(n) is int and n >= 0 for n in report["bytes"] + report["pixels"])):
                raise ValueError("Invalid DS walk results")
            matches += report["pixels"].count(0)
    return matches, len(walks) * 4


def return_panel(data):
    run = data["dsReturn"]
    if set(run["profiles"]) != set(data["dsReplay"]["profiles"]):
        raise ValueError("Missing DS return profile")
    host = run["hostChecks"]
    if any(type(host.get(k)) is not int or host[k] <= 0
           for k in ("classicPaths", "dsPaths", "lighting")):
        raise ValueError("Incomplete host regression counts")
    walking, total_walks = walk_summary(run)
    extended = run["extendedWalk"]
    if set(extended) != {"heartgold-en", "soulsilver-en"}:
        raise ValueError("Incomplete extended walk")
    images = snapshots = 0
    for key, modes in extended.items():
        if set(modes) != {"3", "4"}:
            raise ValueError("Missing extended walk mode")
        for case in modes.values():
            if (len(case["pixels"]) != 4 or type(case["bytes"]) is not int or case["bytes"] < 0
                    or any(type(n) is not int or n < 0 for n in case["pixels"])):
                raise ValueError("Invalid extended walk")
            images += case["pixels"].count(0)
            snapshots += case["bytes"] == 0
    results = []
    matches = [0, 0]
    remaining = []
    for key, reports in run["profiles"].items():
        if set(reports) != {"nocam3", "restore3", "restore4", "fixA3", "fixA4"}:
            raise ValueError("Missing DS return control")
        for r in reports.values():
            if (len(r["bytes"]) != 3 or len(r["pixels"]) != 2 or
                    not all(type(n) is int and n >= 0 for n in r["bytes"] + r["pixels"])):
                raise ValueError("Invalid DS return metrics")
        control = reports["nocam3"]
        if any(control["bytes"] + control["pixels"]):
            raise ValueError("DS camera-off control changed")
        lines = []
        for mode in ("3", "4"):
            before, after = (reports[label + mode] for label in ("restore", "fixA"))
            for i, case in enumerate((before, after)):
                matches[i] += case["pixels"].count(0)
            lines.append(f'{mode}D · {before["pixels"][-1]:,} → {after["pixels"][-1]:,} pixels, '
                         f'{before["bytes"][-1]} → {after["bytes"][-1]} bytes')
        walk = run["walk"][key]
        lines.append("After walking · " + " · ".join(
            f'{mode}D {walk[mode]["pixels"][-1]:,} pixels, {walk[mode]["bytes"][-1]} bytes'
            for mode in ("3", "4")))
        name = escape(data["policy"][key]["name"])
        if any(reports["fixA" + mode]["bytes"][-1] or walk[mode]["bytes"][-1] for mode in ("3", "4")):
            remaining.append(name)
        results.append(f'<p><strong>{name}</strong><br>{"<br>".join(lines)}</p>')
    memory = ("Memory differences remain at frame 120 in " + " and ".join(remaining) +
              ". Their effect on gameplay is unknown." if remaining else
              "All four memory regions matched at frame 120.")
    checks = 4 * len(results)
    return f"""
      <h3>DS camera return · {escape(run["date"])} · PC retest</h3>
      <p>Returning from 3D or 4D left the view slightly displaced. The patch restores the
        original camera offset. Both screens matched the software control in
        <strong>{matches[1]}/{checks} captures</strong> after the patch, up from {matches[0]}/{checks}.
        Checks ran 30 and 120 frames after switching back. The active 3D and 4D images also matched
        the earlier build. Disabling the camera adjustment removed the discrepancy.</p>
      <p><strong>After walking · {walking}/{total_walks} captures matched</strong><br>
        HeartGold and SoulSilver moved left in town. Platinum moved down in a bedroom.
        Each camera run used the same 24-frame direction input as the software control.</p>
      <p><strong>Longer town walk · {images}/16 images matched</strong><br>
        HeartGold and SoulSilver continued in Normal 2D after each camera test.
        We compared both screens every 120 frames while moving right, down, left and up.
        At frame 600, all four memory regions matched in {snapshots}/4 runs.
        This check covers one path in town.</p>
      <p>Differences from the software control at frame 120. Stationary results show before → after. Walking results use the patched build.</p>
      <div class="hardware">{"".join(results)}</div>
      <p class="review">🟡 {memory} These short replays do not cover cutscenes or map changes.</p>
      <p>PC checks on the camera build’s source passed for {host["classicPaths"]} classic
        and {host["dsPaths"]:,} DS multiplayer movement paths and {host["lighting"]} lighting checks.
        The tested headers matched the Android build inputs. These checks simulate partner movement offline.</p>
      <p>Incremental ARM64 QA APK · {escape(run["sourceRevision"][:7])} · {run["apkBytes"]:,} bytes ·
        signature and alignment verified · Menu tested on two Thors · gameplay checked on the separate isolated build</p>
      <small>Camera return APK SHA-256 {escape(run["apkSha256"])}</small>"""


def ds_panel(data):
    run = data["dsReplay"]
    games = run["profiles"]
    if set(games) != {"platinum", "heartgold-en", "soulsilver-en"}:
        raise ValueError("Incomplete DS profile set")
    panels = []
    for key, case in games.items():
        if set(case["samePixels"]) != {"3", "4"} or not all(
                isinstance(v, bool) for v in case["samePixels"].values()):
            raise ValueError("Missing DS screenshot comparison")
        if len(case["switchMs"]) != 2 or not all(
                type(v) is int and v >= 0 for v in case["switchMs"]):
            raise ValueError("Invalid DS timings")
        def counts(label):
            values = []
            for mode in ("3", "4"):
                counts = case[label][mode]
                if set(counts) != {"mainram", "swram", "itcm", "dtcm"} or not all(
                        type(n) is int and n >= 0 for n in counts.values()):
                    raise ValueError("Invalid DS memory comparison")
                values.append(str(sum(counts.values())))
            return " / ".join(values)
        times = " / ".join(f"{v/1000:.1f}" for v in case["switchMs"])
        title = escape(data["policy"][key]["name"])
        panels.append(f'<p><strong>{title}</strong><br>GPU setup in seconds · {times}<br>'
                      f'Identical direct and switched images · {sum(case["samePixels"].values())}/2<br>'
                      f'Changed bytes vs native · {counts("camera")}<br>'
                      f'Fresh process · {counts("direct")}<br>'
                      f'Native reload control · {counts("reload")}</p>')
    return f"""
      <h3>DS camera replay · PC build DS30 · {escape(run["date"])}</h3>
      <p>HeartGold and SoulSilver used a town scene. Platinum used a bedroom.
        Each test sampled 24 frames after loading. Two independent Normal 2D runs per game
        matched on both screens and in all four memory regions.</p>
      <p>Pairs show 3D first and 4D second. The same process switched from software to GPU twice.
        Separate runs enabled the GPU before loading. The native control reloaded twice without GPU rendering.</p>
      <div class="hardware">{"".join(panels)}</div>
      <p class="review">🟡 {escape(run["issue"])}</p>
      <small>Separate Windows runner · {escape(run["runnerSha256"][:12])} · No Android or wireless result</small>"""


def contour_panel(run):
    for key in ("hostPassed", "hostTotal", "mutations", "acceptedBefore", "acceptedAfter"):
        if type(run[key]) is not int or run[key] < 0:
            raise ValueError("Invalid light contour counts")
    total, trials = run["hostTotal"], run["mutations"]
    if (not total or not trials or run["hostPassed"] > total or
            max(run["acceptedBefore"], run["acceptedAfter"]) > trials or
            type(run["cleanAccepted"]) is not bool):
        raise ValueError("Incomplete light contour evidence")
    clean = "recognized" if run["cleanAccepted"] else "rejected"
    ok = run["cleanAccepted"] and run["hostPassed"] == total and not run["acceptedAfter"]
    return f"""
      <h3>GBA light contours · 3D and 4D · {escape(run["date"])}</h3>
      <p class="{'pass' if ok else 'review'}">PC lighting checks · {run["hostPassed"]}/{total}.
        The detector {clean} the original Seaglass gym opening.
        False positives on synthetic slits · before {run["acceptedBefore"]}/{trials}
        · after {run["acceptedAfter"]}/{trials}.</p>
      <p>PC gym replay · Seaglass and Modern Emerald matched 24/24 baseline images and
        10/10 state checkpoints during walking, dialogue and 3D/4D switches inside Dewford Gym.</p>
      <small>Offline mask checks · ARM64 library {escape(run["arm64LibrarySha256"][:12])}</small>"""


def section(data):
    profiles = data["policy"]
    patch = (HERE / "patches/multiplayer-preview.patch").read_text(encoding="utf8")
    cases = {name: state for state, name in re.findall(
        r"MultiplayerAvailability\.(\w+), // ([\w-]+)", patch)}
    if cases != {key: profile["menu"] for key, profile in profiles.items()}:
        raise ValueError("Menu evidence no longer matches the profile test")
    counts = Counter(cases.values())
    checks = data["nativeChecks"]
    suites = data["suites"]
    passed, failed, skipped = (sum(test[key] for test in suites.values())
                               for key in ("passed", "failed", "skipped"))
    physical = data["physical"]
    observed = physical["profiles"]
    if set(observed) != set(profiles):
        raise ValueError("Hardware menu coverage and registered profiles differ")
    headers = ("Menu policy", "Thor menu", "PC · 2D", "PC · 2D+", "PC · 3D", "PC · 4D",
               "Thor 1 · modes", "Thor 2 · modes", "Live link")
    camera = data["townCamera"]
    towns = camera["profiles"]
    if not towns.keys() <= profiles.keys() or any(
        entry["path"] not in ("scene", "fallback") for entry in towns.values()
    ):
        raise ValueError("Check town camera evidence")
    active = sum(entry["path"] == "scene" for entry in towns.values())
    startup = data["startupRetest"]
    after = startup["profiles"]
    if after.keys() != towns.keys() or any(after[k]["path"] != v["path"] for k, v in towns.items()):
        raise ValueError("Camera paths changed between baseline and retest")

    gb = data["gbReplay"]
    if set(gb) != {"blue-en", "crystal-en", "gold-en", "red-en", "silver-en", "yellow-en"} or any(
            result != {"town": 8, "indoor": 8} for result in gb.values()):
        raise ValueError("Incomplete Game Boy replay results")
    gb_checks = sum(sum(result.values()) for result in gb.values())
    movement = startup["movement"]
    if movement.keys() != after.keys():
        raise ValueError("Missing or unexpected movement profiles")
    for key, result in movement.items():
        expected = 3 if after[key]["path"] == "fallback" else 0
        if (result["checkpoints"] != 8 or not 2 <= result["positions"] <= 8
                or result["fallbackFrames"] != expected):
            raise ValueError(f"Incomplete movement check for {key}")
    samples = sum(r["checkpoints"] for r in movement.values())
    pixels = sum(r["fallbackFrames"] for r in movement.values())

    def first_ok(entry):
        return entry["figures"]["warm"] > 0 and all(
            entry["direct4D"][stage] > 0 for stage in ("initial", "recovered", "overhead")
        )

    scenes = [key for key, value in towns.items() if value["path"] == "scene"]
    cold = sum(towns[k]["figures"]["warm"] == 0 for k in scenes)
    recovered = sum(first_ok(after[k]) for k in scenes)
    camera_return = return_panel(data)
    rows = []
    for key, profile in profiles.items():
        scene = data["pcScenes"].get(key)
        result = observed[key]
        if result["observedMenu"] != profile["menu"] or not result["coopSharedMap"]:
            raise ValueError(f"Observed menu differs for {key}")
        device = str(result["menuDevice"])
        if device not in physical["devices"]:
            raise ValueError(f"Unrecognized device for {key}")
        modes = result.get("modes", {})
        concerns = set()
        cells = [MENUS[profile["menu"]], f"Thor {device} → Thor {data['followUp']['menuMatches'][key]} · both matched", "Hash matched" if scene else None,
                 None, scene, scene, ", ".join(modes.get("1", [])), ", ".join(modes.get("2", [])), result.get("link")]
        if key in data["dsReplay"]["profiles"]:
            cells[2] = "DS30 · native repeat matched"
            for column in (4, 5):
                mode = str(column - 1)
                replay = data["dsReturn"]["walk"][key][mode]
                matched = replay["pixels"].count(0)
                residual = replay["bytes"][-1]
                ram = f"{residual} bytes differ" if residual else "memory matched"
                cells[column] = f"PC walk · {matched}/2 return images matched · {ram} at frame 120"
                if residual or matched != 2:
                    concerns.add(column)
                stationary = data["dsReturn"]["profiles"][key]["fixA" + mode]
                if any(stationary["pixels"]) or stationary["bytes"][-1]:
                    concerns.add(column)
                    cells[column] += (f' · stationary {stationary["pixels"].count(0)}/2 images matched'
                                      f' · {stationary["bytes"][-1]} bytes differ at frame 120')
                if key in data["dsReturn"]["extendedWalk"]:
                    later = data["dsReturn"]["extendedWalk"][key][mode]
                    cells[column] += (f' · longer walk {later["pixels"].count(0)}/4 images matched'
                                      f' · {later["bytes"]} bytes differ at frame 600')
                    if later["bytes"] or any(later["pixels"]):
                        concerns.add(column)
        if key in gb:
            cells[2] = "Town and room · native and Expand center matched"
        latest_session = startup.get("liveSessions", {}).get(key)
        session = latest_session or data["followUp"].get("additionalSessions", {}).get(key)
        if key in towns:
            label = "Town · fallback"
            if towns[key]["path"] == "scene":
                label = "Town · figures on first draw" if first_ok(after[key]) else "Town · check figures"
                if not first_ok(after[key]):
                    concerns.update((4, 5))
            if towns[key]["path"] == "fallback":
                concerns.update((4, 5))
            for column in (4, 5):
                cells[column] = " · ".join(filter(None, (cells[column], label)))
        if session:
            for number, test in session["devices"].items():
                if number not in ("1", "2"):
                    raise ValueError("Unknown device in live session")
                column = 5 + int(number)
                modes_seen = list(test.get("modes", []))
                if test.get("limitation"):
                    concerns.add(column)
                    modes_seen.append(test["limitation"])
                cells[column] = ", ".join(modes_seen)
            build = startup if latest_session else data["followUp"]
            cells[8] = session["link"] + " · " + build["apkSha256"][:10]
            for number, test in session["devices"].items():
                if "launch" not in test:
                    continue
                method = test["launch"]
                if method not in ("Settings", "prompt after walking", "automatic prompt"):
                    raise ValueError("Unknown live link launch method")
                if method == "Settings":
                    concerns.add(8)
                cells[8] += f" · Thor {number} via {method}"
        trial = data["thorTrials"]
        if key in trial["sessions"]:
            build_key = "pairingSha256" if trial["sessions"][key]["build"] == "pairing" else "apkSha256"
            cells[8] = "Shared Map · " + trial[build_key][:10]
            for number in ("1", "2"):
                cells[5 + int(number)] = "Trial gameplay · " + str(trial["sessions"][key]["devices"][number]["meanFps"]) + " FPS"
        row = [f'<tr><th scope="row">{escape(profile["name"])}</th>']
        for i, (label, value) in enumerate(zip(headers, cells, strict=True)):
            tone = "pass" if value else "pending"
            if i == 0:
                tone = "review" if profile["menu"] in ("CLOSED", "LIMITED", "UNKNOWN") else ""
            if i == 6 and "gym" in result:
                tone = "review"
                value += " · 3D and 4D retested above"
            if i in concerns:
                tone = "review"
            if i >= 6:
                tone += " device"
            row.append(f'<td data-label="{escape(label)}" class="{tone}">{escape(value or "⚪ Untested")}</td>')
        rows.append("".join(row) + "</tr>")
    heading = "".join(f'<th scope="col">{escape(label)}</th>' for label in headers)
    hardware = []
    for number, run in physical["devices"].items():
        hardware.append(f'<p><strong>Thor {escape(number)} · {run["meanFps"]:.2f} fps mean</strong><br>'
                        f'{run["samples"]} samples · {run["minFps"]}–{run["maxFps"]} fps<br>'
                        f'{run["pssKiB"]/1024:.1f} MiB PSS · {run["underruns"]} audio underruns · {run["fatalLogEntries"]} fatal log entries<br>'
                        f'{run["intactFiles"]} prior files unchanged · {run["newFiles"]} new</p>')
    fire = observed["firered"]
    return f"""{START}
    <section id="fieldMultiplayer" aria-labelledby="fieldQAHeading">
      <h2 id="fieldQAHeading">Field views and multiplayer · QA 28 candidate</h2>
      {camera_panel(profiles)}
      {track_panel(profiles)}
      <h3>Shared Map · December 28 · 326d9b0 · QA 7c1a91aea7ff</h3>
      <p>🟢 Odyssey on both Thors. Face an adjacent partner and press A. Both saw the same snowy
        Fibernia and the raised house southeast of the Pokémon Center. PC spring and snow replays
        matched the roof shape. Both mode requests used the same fallback renderer.</p>
      <p>🟢 Save in-game before inviting a trade. Both players reached Trade even when one opened it first.
        Pair again and use the Trade Center. Exchange evidence below is from an earlier build.</p>
      <p>🟡 Across earlier Odyssey trials we checked chat, trainer card, following and a practice battle.
        Co-op assistance was unavailable. Odyssey showed session-only progress. Each player keeps
        their own save. Other games and a separate 4D camera still need verification on this build.</p>
      <h3>Odyssey 4.1.1 · December 28 · QA fd7900dcdaaf</h3>
      <p>🟢 Local LINK PLAY passed on each Thor. Keep US FireRed v1.0 in the library.
        Choose ADD A GAME → Same as Game 1 (separate save), then START LINK.
        Each trainer needs a save with access to the Trade Center. Switch players with
        L2 or R2 and use the in-game trade desk for both.</p>
      <p>🟢 Two-Thor Multiplayer → Trade also passed on this build. Both devices need
        the same Odyssey and US FireRed v1.0 files. Pair first, then use the Trade Center.
        The newer Shared Map menu can open the Trade lobby. Choose Colosseum in Battle.</p>
      <p>All three exchanges swapped Plusle and Minun while keeping both teammates.
        All six isolated saves advanced from 1 to 3. After exit the temporary game copies
        were gone. All 1,004 protected files matched after the original QA build was restored.
        Other revisions, mixed games, larger groups and story saves remain unverified.</p>
      <h3>Earlier builds · native Trade · ec258c711d47</h3>
      <p>One two-Thor trade passed and all 994 protected files matched after restoration.</p>
      <h3>Odyssey · peer check · QA aedeadcfab87</h3>
      <p>When Trade is selected, the app also checks the cartridge reported by the other player
        before the different-game prompt. That build predates the repaired Trade route.
        The Battle screen directs both players to the Colosseum and uses Battle for its reconnect hint.
        Both Thors blocked local Trade before pairing, then completed a native Colosseum battle.
        Each side replaced a fainted lead. Both showed Player B winning, returned to the lobby and
        retained all four party members in order. Each test save advanced from counter 1 to 2.
        All 922 protected files matched after restoring the previous QA build.</p>
      <p>🟢 Both Thors displayed the full ON THIS DEVICE warning for Odyssey on QA build
        6a518351cd1b. Modern Emerald retained its usual link instructions on both devices.
        All four trial saves and 958 protected files matched after testing. This check covered
        the Multiplayer menu only.</p>
      <p>🟢 December 28 · LINK PLAY setup and startup. Both Thors displayed the Odyssey
        warning on 210319fca8ad and 766d9564e223. On the latter build, choose ADD A GAME,
        then Same as Game 1 (separate save) to enable START LINK. Odyssey and Modern Emerald
        each booted on both screens of each Thor and returned to the Library. All 974 protected
        files matched after restoration. Five Kotlin tests passed.</p>
      <p>🟢 QA 940e478885db places the save number first. Both Thors showed Save 2
        even when the Modern Emerald title was shortened. All 990 protected files matched
        after restoration. This check covered setup only.</p>
      <p>🟢 December 28 · Build check for 940e478885db. All 21 patches applied to the
        matching QA sources and all 38 output files matched the manifest at commit 24a78e3.
        All eight native libraries matched graphics build 4e8b9bbd063a byte for byte.
        PC rechecks covered 72 town comparisons and 12 synthetic slope comparisons.
        The town captures did not show sloped ground under the player.</p>
      <h3>Odyssey and Modern Emerald · two-device safety check · December 28</h3>
      <p>🟢 Both aedeadcfab87 and b0ce8f6f8c40 stopped Modern Emerald Trade against Odyssey Battle
        before gameplay, with each device taking a turn as host. The newer build explains the
        Odyssey crash risk to the player who selected Trade. All four trial saves matched byte for byte
        on each run. After restoration, all 932 protected files matched in the first session and
        all 940 matched in the second.</p>
      <p>🟢 With Modern Emerald on both Thors, build b0ce8f6f8c40 allowed the native trade.
        The saved parties confirmed Mudkip and Wurmple exchanged places and each trainer kept
        their original Poochyena. Both save counters reached 4. After restoring the previous
        QA build, all 948 protected files matched their backups.</p>
      <p>With Battle selected on both devices, each build showed the different-games prompt.
        The testers cancelled there. This checks the warning only. Cross-game battles remain unverified.
        The affected Odyssey version still offers the unsafe Trade Center within Battle.</p>
      <h3>Native cable tests · updated 2026-12-28</h3>
      <p>Two Thors used isolated test saves. PC tests used two linked emulator instances.
        The parties were created for testing and do not establish story-mode compatibility.</p>
      <table><thead><tr><th>Game</th><th>PC</th><th>Thor battle</th><th>Thor trade</th></tr></thead>
      <tbody>
      <tr><th>FRLG+ 1.5.1</th><td>Prior exchange control</td>
      <td>🟡 Both leads reached 14/20 HP. Both returned after a forfeit with parties intact.</td><td>Earlier build only</td></tr>
      <tr><th>Rocket</th><td>🟢 Battle and trade</td><td>🟢 Both showed Player A winning and retained all six members</td><td>🟢 Slot two exchanged on both saves</td></tr>
      <tr><th>Fakemon</th><td>🟢 Battle and trade</td><td>🟢 Final knockout, save and lobby return. Winner panel missed. All six members retained.</td><td>🟢 Slot two exchanged on both saves</td></tr>
      <tr><th>Odyssey</th><td>🟢 Battle completed · 🟢 Two repaired exchanges passed after nine failures on the original game.</td>
      <td>🟢 Full match on aedeadcfab87. Both showed Player B winning and retained their parties.</td><td>🟢 Two local trades and one two-Thor exchange saved on fd7900dcdaaf with matching FireRed.</td></tr>
      <tr><th>Better Than Better Emerald 2</th><td>🟢 Battle and eligible trade. Pidgey was rejected at this progression.</td>
      <td>🟢 Both showed Player A winning after replacements and poison. Both returned and retained all six party members.</td><td>🟢 Cyndaquil and Sentret swapped in slot one. Both counters advanced from 1 to 3 and four teammates stayed in place.</td></tr>
      <tr><th>Modern Emerald</th><td>🟢 Two trades and one full battle after normal progression.</td><td>🟢 Both confirmed Player A won, returned to the Colosseum and retained both teams</td><td>🟢 Mudkip and Wurmple exchanged. Both Poochyena stayed with their trainers.</td></tr>
      <tr><th>Lazarus</th><td>🟡 Both instances reached the inn. All ten Centers on the surveyed route use the innkeeper script. The three legacy cable clerks occur on 17 maps outside the 125-map route. Later story access remains unknown.</td><td>⚪ No cable desk found</td><td>⚪ No cable desk found</td></tr>
      </tbody></table>
      <p>QA bcfc414ea7a3 covered Modern Emerald and the Odyssey guard. Odyssey Battle still opens. Use the current build and select Trade or two-slot LINK PLAY for exchanges. FRLG+, Rocket, Fakemon and Better Than Better Emerald 2 used ca444bc670b1. All 898 protected files matched after restoring the previous QA build on December 28. Rocket and Fakemon trades on the Thors advanced each save counter from 2 to 4 and retained the unselected pair. Rocket and Fakemon both completed PC battles with replacements and matching results.
        Both traded on PC and retained the two unselected members. Rocket showed garbled cable menu text on PC and both Thors. Its help text still identified the battle option.</p>
      <h3>3D and 4D · PC shader follow-up</h3>
      <p>On slopes the shadow edge now fades before the center. On December 28, all 72 paired PC town checkpoints
        matched byte for byte against the previous slope shader. These covered 42 rendered views
        across 13 profiles and 30 native fallback frames across ten profiles, excluding DS.
        A PC diagnostic found tilted surfaces in 41 of the 42 rendered views.
        None showed a visible footprint on those surfaces.</p>
      <p>In a separate PC control, the test renderer tilted the ground under the player in
        Modern Emerald, Lazarus and Crystal. All 12 comparisons showed softer shadows with a
        peak change of 3–4 RGB levels. Game state and draw counts matched.</p>
      <p>Both Thors switched between 3D and 4D and walked in both modes on 4e8b9bbd063a.
        Modern Emerald averaged 59.70 and 59.65 FPS over 80 samples per device.
        Lazarus averaged 59.70 and 59.66 over 48 samples per device.
        These session averages include menus. No logged fatal errors or audio underruns.
        Field checks covered towns, without isolating a steep slope. The same native library ships in bcfc414ea7a3.</p>
{link_panel()}
{contour_panel(data["lightContour"])}
{trials_panel(data)}
      <h3>QA candidate · 2026-12-27 · ca444bc670b1</h3>
      <p>Let’s Go Pikachu now uses the standard Trade flow. The signed APK retains the native
        exchange fix. Verified on both Thors. The standard pairing screen appeared without the warning.
        Pidgey and Spearow traded in slot two. Decoded saves advanced from 1 to 3 on each device
        and retained both starters and both third members. All 794 protected files matched before
        and after restoring the previous QA build. This retest covered trading only.</p>
      <p>3D and 4D foot shadows fade gradually where the ground gets steeper.
        Nine paired flat-ground replay checks passed across Modern Emerald and Crystal,
        with matching pixels and draw counts. Nine synthetic slope checks showed lighter shadows with unchanged game state and draw counts. Real terrain
        still needs visual verification on hardware.</p>
      <p>PC native link · Better Than Better Emerald 2, Fakemon, Lazarus, Odyssey and Rocket
        each reached the introduction on both peers after 1,044 frames with disposable blank saves.
        All five source hashes matched after testing. This initial check covered startup only. Later results appear in the cable table above. Modern Emerald was outside this boot check.</p>
{receipt_panel()}
      <h3>Let’s Go Pikachu · earlier native link retest · 2026-12-27</h3>
      <p><strong>Historical failure on both Thors.</strong> Preserving the starter and trading the second slot
        still left both games at the receive message. After leaving, each save retained its three original party members
        and the pre-exchange save counter of 2.</p>
      <p>On PC the same stall occurred without Wi-Fi. Each game ran 11,104 frames.
        Fourteen consecutive samples taken 320 frames apart showed the same receive screen.
        FRLG+ completed the exchange under the same test conditions.</p>
      <p><strong>Native single battle passed.</strong> Both games agreed on the winner after knockouts,
        replacements and poison. Both returned to the Colosseum and kept their parties.
        The trade retest used 9e33a3018e32 and the battle used 5ea401a1c8ff.</p>
      <p>QA 1.6.1 (22) · 24d704da66cc · Both Thors showed the affected version’s warning on the Trade row
        and before pairing. Battle remained available without the warning. All 764 prior files matched their backups.
        The exchange fix came in the subsequent build.</p>
      <h3>3D and 4D contact shadows · PC replay</h3>
      <p>A tighter shadow under each player blends into a wider soft edge. All 72 paired checks across
        23 profiles matched game state and draw counts. The effect was visible in 41 of 42 enhanced frames.
        One overhead roof hid the ground. All 30 fallback frames were identical. DS rendering was unchanged.</p>
{depth_panel(data)}
{contact_panel(data)}
{camera_return}
{loopback_panel(data)}
{cable_panel(data)}
{battle_panel(data)}
{device_retest(data)}
      <h3>GBA town cameras on PC · {escape(camera["date"])} · {escape(camera["source"])}</h3>
      <p>After warm-up, {active}/{len(towns)} profiles showed the overhead view, angled camera and return to overhead.
        The other {len(towns) - active} used the fallback path. This check only covers the scene renderer in one town per game.</p>
      <h3>First draw on PC · {escape(startup["date"])} · {escape(startup["source"])}</h3>
      <p>On the earlier build, {cold} scenes lacked characters on the first draw. The renderer now keeps
        character art queued before graphics initialization. In {recovered}/{active} scenes, characters appeared
        on the first 3D and 4D draws and after a graphics context reset.</p>
      <p>All {startup["nativeStatePairs"]} pairs of game frame and state hashes matched the baseline.
        The {startup["fallbackFrames"]} fallback frames also matched byte for byte.
        These checks used the PC runner and one town per profile.</p>
      <p><strong>PC movement · {len(movement)} GBA profiles</strong><br>
        Each town replay ran for 240 frames with the scene renderer disabled and again with
        3D → 4D → 3D selected. All {samples} paired checkpoints matched on emulator clock,
        native frame hash, game state hash and map position. All {pixels} fallback captures
        matched the native pixels byte for byte. Camera availability is reported separately.</p>
      <p><strong>PC only · {len(gb)} Game Boy and Game Boy Color profiles</strong><br>
        A separate PC runner replayed a town and a room in each game. All {gb_checks} checkpoints
        matched across native, flat Expand and voxel runs on frame hash, state hash and native RGB.
        Flat Expand preserved the center 160 × 144 pixels. Voxel output differed from flat Expand
        at every checkpoint. This comparison does not verify the Android camera or multiplayer.</p>
      <small>First-draw APK SHA-256 {escape(startup["apkSha256"])}</small>
{ds_panel(data)}
{gym_panel(data)}
      <details>
        <summary>Earlier build · {data["apkSha256"][:10]} · FireRed and PC results</summary>
      <p><strong>Original build · <span class="pass">🟢 {passed} passed</span> · {failed} failed · {skipped} skipped</strong> in {len(suites)} PC test suites.
        The signed ARM64 QA package ran on two Thors. Hardware observations are separate from the PC totals.</p>
      <h3>FireRed on two Thors · {escape(physical["date"])}</h3>
      <p>Both devices ran Normal 2D, 2D+, 3D and 4D Mode. Shared Map reached live play on both.
        {escape(fire["field"])}</p>
      <div class="hardware">{"".join(hardware)}</div>
      <p>Memory figures are single snapshots. File counts cover the save and state files checked before and after the session.
        Untested areas include {escape(", ".join(data["untested"]))}.</p>
      <h3>PC checks and menu coverage · {data["apkSha256"][:10]}</h3>
      <p>
        All {checks["matchingNativeAndStatePairs"]} native frame and state comparisons matched.
        The light detector took a median {data["detectorUs"]["median"]:.2f} µs per call on PC, excluding drawing.</p>
      <p>Partner movement passed {checks["visitorPaths"]} classic and {checks["dsPaths"]:,} DS path checks.
        The observed menus matched all {len(profiles)} game policies across the two Thors, including {counts["LIMITED"]} limited, {counts["CLOSED"]} closed and {counts["UNKNOWN"]} unknown.
        A menu check does not verify a trade, battle or connection.</p>
      </details>
      <details>
        <summary>View {len(profiles)} profiles and visual checks · both builds</summary>
        <p>The arrow shows the Thor used for the first menu check and then the retest.
          PC columns identify replay checks. Device columns include later sessions where indicated. FireRed repeated all four modes. Both gym games repeated 3D and 4D.
          The native hash check compares the original game frame during replay.
          Shared Map and Co-op remain selectable even where there is no trade room.</p>
        <div class="matrix" tabindex="0" role="region" aria-label="Per-game checks">
          <table><thead><tr><th scope="col">Game</th>{heading}</tr></thead><tbody>
{chr(10).join(rows)}
          </tbody></table>
        </div>
        <p>The QA package skips save discovery in the normal app’s folders.
          The Android build used cached QA 27 components after Gradle stopped.
          The local QA 28 base is required to apply the source changes.</p>
        <small>Original APK SHA-256 {data["apkSha256"]}</small>
      </details>
      <details id="fieldShots" hidden>
        <summary>Compare gym lighting on PC and dialogue on Thor 1</summary>
      </details>
      <script>
        if (location.protocol === "file:") {{
          const photos = document.getElementById("fieldShots");
          for (const [prefix, label] of [["", "PC"], ["Thor-", "Thor 1 dialogue"]]) {{
            for (const game of ["Seaglass", "Modern Emerald"]) {{
              for (const mode of ["3D", "4D"]) {{
                const pair = document.createElement("div");
                pair.className = "pair";
                pair.style.display = "none";
                photos.append(pair);
                let ready = 0;
                for (const step of ["Before", "After"]) {{
                  const img = new Image();
                  img.alt = label + " · " + game + " · " + mode + " · " + step;
                  const figure = document.createElement("figure");
                  const caption = document.createElement("figcaption");
                  caption.textContent = img.alt;
                  figure.append(img, caption);
                  pair.append(figure);
                  img.onload = () => {{
                    if (++ready === 2) {{
                      pair.style.removeProperty("display");
                      photos.hidden = false;
                    }}
                  }};
                  img.src = "captures/field-multiplayer/" + prefix + game.replace(" ", "-") + "-" + mode + "-" + step + ".png";
                }}
              }}
            }}
          }}
        }}
      </script>
      <small>QA only · Original {data["sourceRevision"][:10]} · Retest {data["followUp"]["sourceRevision"]}</small>
{device_round(data)}
    </section>
    {END}"""


def update(html):
    panel = section(json.loads((HERE / "results.json").read_bytes()))
    css_start, css_end = "    /* Field checks */", "    /* End field checks */"
    style = css_start + "\n" + CSS + css_end
    if css_start in html:
        html = html[:html.index(css_start)] + style + html[html.index(css_end) + len(css_end):]
    else:
        html = html.replace("  </style>", style + "\n  </style>", 1)
    if START in html:
        a, b = html.index(START), html.index(END) + len(END)
        html = html[:a] + panel + html[b:]
    else:
        if html.count("</h1>") != 1:
            raise ValueError("Dashboard heading not found")
        html = html.replace("</h1>", "</h1>\n    " + panel)
    html = html.replace("script-src 'unsafe-inline'; connect-src",
                        "script-src 'unsafe-inline'; img-src 'self' file:; connect-src")
    # Both the server view and the static Android-only view show this section.
    return html.replace('if (child.id !== "androidQA" &&', 'if (child.id !== "fieldMultiplayer" && child.id !== "androidQA" &&').replace(
        '["androidQA", "captures", "testBuild"].includes(child.id)',
        '["androidQA", "captures", "testBuild", "fieldMultiplayer"].includes(child.id)')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    old = PAGE.read_text(encoding="utf8")
    new = update(old)
    if new != old:
        if args.check:
            raise SystemExit("Dashboard needs to be refreshed")
        PAGE.write_text(new, encoding="utf8", newline="\n")
