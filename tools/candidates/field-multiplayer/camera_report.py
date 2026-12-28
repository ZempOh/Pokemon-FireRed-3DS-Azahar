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
        trade = {"prior": "🟢 Earlier exchange", "pc": "🟢 PC exchange", "disabled": "➖ Cable trading disabled in game", "closed": "➖ No room"}.get(trade, "⚪ " + trade)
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
    return f"""<h3>4D camera and Co-op · {report['date']} · {report['revision']} · QA {report['apk'][:12]}</h3>
      <p>🟢 PC replay enabled the angled view on ten additional GBA revisions. All 17 town
        replays matched the earlier gameplay checksums and standard 3D frames.
        {maps:,} listed maps passed rendering checks. These checks cannot detect every visual defect.</p>
      <p>🟡 Rocket map 3.21 took 1,286 ms on the PC software renderer, including 1,277 ms to read the map. Three isolated retries took 8.4–11.1 ms.</p>
      <p>🟢 Temporary save separation, promotion and restore passed for 26 profiles.
        Synthetic story offers passed in 13 games. All 44 guest level checks passed for 11 games
        with Challenge on and off. End-to-end story sync and battle difficulty still need gameplay checks.</p>
      <p>Earlier tests recorded exchanges for {trades} profiles. Seaglass also passed on PC with two test trainers. Both saves advanced from counter 1 to 3, exchanged slot one and kept all four other party records. The final column covers only the current paired device run.</p>
      <details><summary>Per-game PC results, native trade history and current device checks</summary>
        <div class="matrix" tabindex="0" role="region" aria-label="4D and multiplayer testing">
        <table><thead><tr><th scope="col">Game</th><th scope="col">PC camera</th>
        <th scope="col">PC story</th><th scope="col">PC balance</th><th scope="col">Trade history</th>
        <th scope="col">Both Thors</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
      </details>"""
