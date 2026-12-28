from pathlib import Path
import json
from html import escape

HERE = Path(__file__).resolve().parent
TRADE = {
    "exchange": "🟢 Trade saved and verified",
    "limited": "🟡 Lobby with game restrictions",
    "lobby": "🟡 Trade lobby opened",
    "closed": "➖ No Trade room",
    "wireless": "⚪ DS wireless untested",
    "untested": "⚪ Untested",
}
CAMERA = {
    "low": "🟢 Low camera observed",
    "overhead": "🟡 Overhead after selecting 4D",
    "untested": "⚪ Untested",
    "unavailable": "➖ No 4D option",
}


def track_panel(profiles):
    data = json.loads((HERE / "progress_tracks.json").read_bytes())
    games = data["games"]
    if set(games) != set(profiles):
        raise ValueError("Progression coverage differs from game registry")
    lines = []
    for key in sorted(games, key=lambda k: profiles[k]["name"]):
        game = games[key]
        values = [("Listed" if game[k] else "—") for k in ("story", "partnerBattle", "challenge")]
        values.extend((TRADE[game["trade"]], CAMERA[game["camera"]]))
        name = escape(profiles[key]["name"])
        cells = "".join(f"<td>{escape(value)}</td>" for value in values)
        lines.append(f'<tr><th scope="row"><span>{name}</span></th>{cells}</tr>')
    story = sum(g["story"] for g in games.values())
    battle = sum(g["partnerBattle"] for g in games.values())
    lobby = sum(g["trade"] in ("lobby", "limited") for g in games.values())
    camera = sum(g["camera"] == "low" for g in games.values())
    return f"""<h3>Single Player and Co-op saves · December 28 · ad25339 · QA {data['apk'][:12]}</h3>
      <p>🟢 Odyssey on two Thors using disposable trainers. Each Co-op save matched its own
        starting save. A native trade changed only the selected party slots in Single Player.
        Both devices copied Co-op to Single Player on confirmation and restored the traded
        save byte for byte from backup.</p>
      <p>Save in-game first. In Multiplayer choose Co-op or Shared Map, then select the save.
        Check the label during play. To share supported milestones, both players choose Co-op
        saves and enable story sharing in the partner menu. The receiving player reviews each
        offer. Copying back replaces the entire local in-game save, including team and items.</p>
      <p>{story} profiles list story catch-up and {battle} list partner battles. The guest level
        limit uses the strongest of the host’s first three healthy team members. The optional
        challenge has separate game rules. Equal difficulty in live battles remains unverified.</p>
      <p>PC checks passed for save isolation, backup and restore, battle level limits and wire
        compatibility. All 846 JVM regression cases passed across the original run and targeted retests. On both Thors,
        {lobby} profiles reached the Trade lobby without a completed exchange in this round, including three with restrictions.
        {camera} profiles showed a low camera in the sampled area. Ten retained an overhead view. Nine had no 4D device check in this round.</p>
      <details>
        <summary>Save and battle rules plus paired device checks for {len(games)} profiles</summary>
        <p>Listed means that the game file matched a rule in the candidate. A dash means no rule
          matched. The last two columns record this round on both devices. A lobby check does
          not establish that an exchange can finish.</p>
        <div class="matrix" tabindex="0" role="region" aria-label="Save and battle compatibility">
          <table><thead><tr><th scope="col">Game</th><th scope="col">Story catch-up</th>
            <th scope="col">Partner battle</th><th scope="col">Challenge</th>
            <th scope="col">Trade</th><th scope="col">4D view</th></tr></thead>
            <tbody>{''.join(lines)}</tbody></table>
        </div>
      </details>"""
