"""Update the field and multiplayer section in the existing development dashboard."""
import argparse
from collections import Counter
from html import escape
import json
from pathlib import Path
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
    #fieldMultiplayer .pair { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px }
    #fieldMultiplayer figure { margin:0 }
    #fieldMultiplayer figure img { width:100%; border-radius:6px; display:block; margin-top:5px }
    #fieldMultiplayer figcaption { font-size:.85rem; color:var(--muted) }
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
    #fieldMultiplayer small { color:var(--muted); overflow-wrap:anywhere }
"""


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
    rows = []
    for key, profile in profiles.items():
        scene = data["pcScenes"].get(key)
        pending = '<td class="pending" aria-label="Untested">○</td>'
        native = '<td class="pass">Hash matched</td>' if scene else pending
        view = f'<td class="pass">{escape(scene)}</td>' if scene else pending
        tone = "review" if profile["menu"] in ("CLOSED", "LIMITED", "UNKNOWN") else ""
        menu = MENUS[profile["menu"]]
        rows.append(f'          <tr><th scope="row">{escape(profile["name"])}</th>'
                    f'<td class="{tone}">{menu}</td>{native}{pending}{view}{view}{pending}</tr>')
    return f"""{START}
    <section id="fieldMultiplayer" aria-labelledby="fieldQAHeading">
      <h2 id="fieldQAHeading">Field views and multiplayer · QA 28 candidate</h2>
      <p><strong><span class="pass">{passed} passed</span> · {failed} failed · {skipped} skipped</strong> in {len(suites)} PC test suites.
        The ARM64 QA package passed signature and code checks. Installation and live play on two Thors remain untested.</p>
      <p>In Seaglass and Modern Emerald the gym light now follows the player in 3D and 4D.
        All {checks["matchingNativeAndStatePairs"]} native frame and state comparisons matched.
        The light detector took a median {data["detectorUs"]["median"]:.2f} µs per call on PC, excluding drawing.</p>
      <p>Partner movement passed {checks["visitorPaths"]} classic and {checks["dsPaths"]:,} DS path checks.
        The menu matched all {len(profiles)} game policies, including {counts["LIMITED"]} limited, {counts["CLOSED"]} closed and {counts["UNKNOWN"]} unknown.
        A menu check does not verify a trade, battle or connection.</p>
      <details>
        <summary>View {len(profiles)} profiles and visual checks</summary>
        <p>Cells name the scene inspected on PC. ○ means untested on this candidate.
          The native hash check compares the original game frame during replay.
          Shared Map and Co-op remain selectable even where there is no trade room.</p>
        <div class="matrix" tabindex="0" role="region" aria-label="Per-game checks">
          <table><thead><tr><th>Game</th><th>Trade and battle menu</th><th>Normal 2D</th><th>2D+</th>
          <th>3D</th><th>4D Mode</th><th>Live link</th></tr></thead><tbody>
{chr(10).join(rows)}
          </tbody></table>
        </div>
        <p>The QA package skips save discovery in the normal app’s folders.
          The Android build used cached QA 27 components after Gradle stopped.
          The local QA 28 base is required to apply the source changes.</p>
        <small>APK SHA-256 {data["apkSha256"]}</small>
      </details>
      <details id="fieldShots" hidden>
        <summary>Compare the gym lighting before and after</summary>
      </details>
      <script>
        if (location.protocol === "file:") {{
          const photos = document.getElementById("fieldShots");
          for (const game of ["Seaglass", "Modern Emerald"]) {{
            for (const mode of ["3D", "4D"]) {{
              const pair = document.createElement("div");
              pair.className = "pair";
              let ready = 0;
              for (const step of ["Before", "After"]) {{
                const img = new Image();
                img.alt = game + " · " + mode + " · " + step;
                const figure = document.createElement("figure");
                const caption = document.createElement("figcaption");
                caption.textContent = img.alt;
                figure.append(img, caption);
                pair.append(figure);
                img.onload = () => {{
                  if (++ready === 2) {{
                    photos.append(pair);
                    photos.hidden = false;
                  }}
                }};
                img.src = "captures/field-multiplayer/" + game.replace(" ", "-") + "-" + mode + "-" + step + ".png";
              }}
            }}
          }}
        }}
      </script>
      <small>Verified {data["date"]} · Source {data["sourceRevision"][:10]} · QA only</small>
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
