# Pokédaisy progress dashboard

From the workspace root, run:

```powershell
python work/pokedaisy-build/tools/scenery_dashboard.py --port 17465
```

Open [the local dashboard](http://127.0.0.1:17465/). It refreshes every five
seconds while open. Use the search box and status filter to find a game.
Expand a cartridge to inspect its asset families, release checks, and
hash-checked scene reviews. A scene review covers only its named fixture and
build, including any recorded hold.

The dashboard reads the live ledger and checkpoint from
`work/scenery-completion`. It follows the existing batch planner for the queue.
The Thor counts use the release gate for the recorded exact candidate. The HD
scenery and HD Pokémon counts show the historical representative milestones.
Each metric shows its denominator. A documented absence is excluded from the
applicable asset denominator.

The dashboard also shows exact-build scoped sample passes separately from
complete asset coverage. It checks the independent review file hash and exact
APK identity before counting a sample. The overall percentage is a planning
estimate weighted 10% for representative HD evidence, 50% for selected asset
samples, 30% for per-profile Thor qualification, and 10% for publication.
Remaining hours are a rough range based on 0.75–1.5 hours per remaining sample
and 2–4 hours per unqualified profile. New defects can increase that range.

Record a batch and CI state with the existing checkpoint helper:

```powershell
python work/scenery-completion/checkpoint_current_android.py --owner root --active-batch "GBA grass source inventory" --next "Review exact grass fixtures" --ci-run 46487672712 --ci-status Running
```

Use `--snapshot` on the dashboard command for one machine-readable view. Use
`python work/pokedaisy-build/tools/test_scenery_dashboard.py` from the workspace
root to verify refresh, bad records, and stale APK receipt handling with
disposable files. The dashboard binds to this computer and uses the existing
release artifacts without serving them.
