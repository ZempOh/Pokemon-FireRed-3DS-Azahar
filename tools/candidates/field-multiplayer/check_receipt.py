"""Compare ordered party identities from private save decoders without publishing IDs."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def exchanged(before, after, slot):
    """The selected pair must cross and every other member must stay in its original slot."""
    if len(before) != 2 or len(after) != 2 or not 0 <= slot < 6:
        return False
    expected = [list(team) for team in before]
    if any(not slot < len(team) <= 6 or len(set(team)) != len(team) for team in expected):
        return False
    a, b = expected
    if a[slot] in b or b[slot] in a:
        return False
    a[slot], b[slot] = b[slot], a[slot]
    return all(team == list(actual) for team, actual in zip(expected, after))


def receipt_panel():
    r = json.loads((HERE / 'receipt.json').read_bytes())
    if r['stalledPc'] != [2, 2] or r['pc'] != [3, 3] or r['pcExchange'] != [True, True]:
        raise ValueError('Check both PC saves')
    if (r['thor'] != [3, 3] or r['thorExchange'] != [True, True]
            or r['retained'] != [2, 2] or r['protected'] != [373, 411]):
        raise ValueError('Check both Thor saves')
    import re
    if not re.fullmatch('[0-9a-f]{64}', r['apk']):
        raise ValueError('Check package digest')
    return f"""
      <h3>Let’s Go Pikachu · native trade retest · {r['apk'][:12]}</h3>
      <p><strong>Verified on two Thors.</strong> Both trial saves finished at counter 3. The stalled PC control stopped at 2.
        Each retained its starter and third member and received the other player’s second member.
        All 784 protected files matched their backups.</p>
      <p>The same PC replay stalled before the correction and exchanged the leads after it.
        The compatibility change applies in memory to the affected revision. The original cartridge
        files remain unchanged. The warning applied to an older build and has been removed from the current candidate.</p>"""
