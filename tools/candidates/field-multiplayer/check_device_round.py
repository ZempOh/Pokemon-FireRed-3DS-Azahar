"""Render reviewed dual-device results. Do not infer native support from practice."""
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def panel(data, run=None):
    if run is None:
        run = json.loads((HERE / 'thor_depth.json').read_bytes())
    profiles = data['policy']
    builds = run['builds']
    if len(set(builds.values())) != 2 or not all(
            re.fullmatch('[0-9a-f]{64}', x) for x in builds.values()):
        raise ValueError('Separate the two QA builds')
    trades = {}
    for pair in run['trades']:
        a, b = pair['games']
        if (any(profiles[n]['menu'] != 'CABLE' for n in (a, b))
                or pair['verifiedParties'] != [3, 3]
                or pair['retained'] != [2, 2] or pair['markers'] != [True, True]):
            raise ValueError('Incomplete native trade evidence')
        for n, other in set([(a, b), (b, a)]):
            trades.setdefault(n, []).append(escape(profiles[other]['name']) +
                                             ' · ' + builds[pair['build']][:8])
    matches = run['practice']
    if not set(matches) <= set(profiles) or run['protected'] != [232, 270]:
        raise ValueError('Check profile and backup coverage')
    rows = []
    for n, policy in profiles.items():
        practice = 'Untested'
        if n in matches:
            m = matches[n]
            if (len(m['hp']) != 2 or min(m['hp']) != 0 or max(m['hp']) > 100
                    or m['turns'] not in range(1, 25) or m['peers'] != 2
                    or len(m['fps']) != 2 or not all(0 < f <= 61 for f in m['fps'])):
                raise ValueError('Incomplete match')
            practice = (f"{m['turns']} turns · {m['hp'][0]}–{m['hp'][1]} HP · "
                        f"{m['fps'][0]:.2f} / {m['fps'][1]:.2f} FPS")
        native = {'CLOSED': 'Room closed', 'DS_WIRELESS': 'DS wireless untested',
                  'LIMITED': 'Limited', 'UNKNOWN': 'Unknown'}.get(policy['menu'], 'Untested')
        if n in trades:
            native = 'Verified with ' + ', '.join(trades[n])
        rows.append(f"<tr><th scope='row'>{escape(policy['name'])}</th>"
                    f"<td data-label='Practice'>{practice}</td><td data-label='Trade'>{native}</td></tr>")
    fps = [f for m in matches.values() for f in m['fps']]
    if not fps:
        raise ValueError('No live sessions')
    return f"""
      <h3>Live results on two Thors · 2026-12-27 · QA 1.6.1 (22)</h3>
      <p><strong>{len(matches)} practice matches · {sum(m["turns"] for m in matches.values())} turns on the depth build · {len(run['trades'])} native trades across two builds</strong><br>
        Both saves in each trade contained the partner’s lead and retained the other two members.
        Fresh-start markers were present in both trial folders. The 502 protected files remained unchanged.</p>
      <p>Mean FPS per session ranged from {min(fps):.2f} to {max(fps):.2f}.
        The Lazarus guard reduced damage from 16 to 4. Odyssey switched before the incoming attack.
        Both Johto remakes completed 15 turns, including simultaneous knockouts and replacements.</p>
      <p>These practice matches use disposable parties. Platinum used one HeartGold test party member in memory.
        Radical Red and Unbound showed Magnemite in the live game despite a different prediction from
        the test reader. Scores reflect the actual games. DS wireless trades remain untested.</p>
      <p>Modern Emerald ran in 4D on Thor 1 and 3D on Thor 2. Both showed the other player outdoors.
        Across 37 samples per device there were no audio underruns. Session means include menus and battles.</p>
      <details><summary>View all {len(rows)} profiles for this round</summary>
      <p>Practice uses disposable parties. Native battles and earlier tests are listed separately.
        HP and mean FPS follow Thor 1 / Thor 2 order. Untested refers to this round only.</p>
      <div class="matrix" tabindex="0" role="region" aria-label="Live multiplayer results"><table><thead><tr><th>Profile</th><th>Practice · {builds['depth'][:8]}</th>
      <th>Native trade · partner and build</th></tr></thead><tbody>{chr(10).join(rows)}</tbody></table></div>
      <small>Depth APK {builds['depth']}<br>Earlier APK {builds['previous']}</small></details>"""
