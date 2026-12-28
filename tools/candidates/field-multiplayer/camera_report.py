from pathlib import Path
import json
from html import escape


def camera_panel(profiles):
    report = json.loads(Path(__file__).with_name("camera29.json").read_bytes())
    games = report["games"]
    devices = report["thor"]
    if set(games) != set(profiles) or not devices.keys() <= games.keys():
        raise ValueError("Camera QA profile mismatch")
    rows = []
    for key in sorted(games, key=lambda k: profiles[k]["name"]):
        g = games[key]
        trade = g["trade"]
        trade = {"prior": "🟢 Earlier exchange", "device": "🟢 Saved exchange on both Thors", "disabled": "➖ Cable trading disabled in game", "closed": "➖ No room"}.get(trade, "⚪ " + trade)
        camera = "🟢 Town replay" if g["town"] else "⚪ No replay"
        if g["maps"]:
            camera += f" · {g['maps']} maps"
        cells = (camera, f"🟢 {g['offers']} offers" if g["offers"] else "➖ No rule",
                 f"🟢 {g['balanceCases']} cases" if g["balanceCases"] else "➖ No rule",
                 trade, devices.get(key, "⚪ Untested"))
        values = "".join(f"<td>{escape(v)}</td>" for v in cells)
        rows.append(f'<tr><th scope="row"><span>{escape(profiles[key]["name"])}</span></th>{values}</tr>')
    maps = sum(g["maps"] for g in games.values())
    trades = sum(g["trade"] == "prior" for g in games.values())
    live = sum(g["trade"] == "device" for g in games.values())
    camera = sum("4D view" in value for value in devices.values())
    seeded = sum("Co-op seeded" in value for value in devices.values())
    return f"""<h3>4D camera and Co-op · {report['date']} · {report['revision']} · QA {report['apk'][:12]}</h3>
      <p>🟢 PC replay enabled the angled view on ten additional GBA revisions. All 17 town
        replays matched the earlier gameplay checksums and standard 3D frames.
        {maps:,} listed maps passed rendering checks. These checks cannot detect every visual defect.</p>
      <p>🟡 Rocket map 3.21 took 1,286 ms on the PC software renderer, including 1,277 ms to read the map. Three isolated retries took 8.4–11.1 ms.</p>
      <p>🟢 Temporary save separation, promotion and restore passed for 26 profiles.
        Synthetic story offers passed in 13 games. All 44 guest level checks passed for 11 games
        with Challenge on and off. End-to-end story sync and battle difficulty still need gameplay checks.</p>
      <p>🟢 Both Thors showed the low 4D view in {camera} games. Each ran 26 temporary
        save checks, 13 story offer checks and 44 battle admission cases against the installed APK.
 Each also passed 97 story and partner battle regression tests.</p>
      <p>🟢 In {seeded} campaigns, both devices opened Co-op through the menu with isolated test saves.
        All Single Player files were unchanged. Ten games matched their starting file byte for byte.
        Gold, Silver and Crystal matched all 32,768 bytes of game save memory from independent
        Single Player control runs. The 48-byte clock trailer was excluded from that comparison.</p>
      <p>🟡 Seaglass showed a large foreground truck with the player still visible.
        FireRed showed different seasons in independent sessions. Shared Map season sync was not tested here.</p>
      <p>🟢 Restored Companion QA 418eaaf1 and confirmed both devices at Home.
        All 600 and 638 protected QA saves and states matched the pretest backups.</p>
      <p>🟢 {trades + live} profiles have a completed exchange on record, including {live} in this run.
        Seaglass exchanged Pidgey and Spearow on PC and on both Thors. Both saves advanced from
        counter 1 to 3 and retained four other party records. HeartGold and SoulSilver swapped two
        distinct first-slot records with different held items. Both saves advanced from 2 to 4
        and kept the second slots intact.</p>
      <p>🟡 The first Union Room conversation timed out. Initiating from SoulSilver worked twice.
        Platinum lacks two prepared trainers. No accessible desk was found in the sampled Lazarus
        and Dragon’s Den maps. Unbound redirected both PC players to Unbound Cloud.</p>
      <details><summary>Per-game PC results, native trade history and current device checks</summary>
        <div class="matrix" tabindex="0" role="region" aria-label="4D and multiplayer testing">
        <table><thead><tr><th scope="col">Game</th><th scope="col">PC camera</th>
        <th scope="col">PC story</th><th scope="col">PC balance</th><th scope="col">Trade history</th>
        <th scope="col">Both Thors</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
      </details>"""
