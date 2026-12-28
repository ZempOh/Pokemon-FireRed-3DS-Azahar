# Camera29 regression probes

Use the full Track28 QA development checkout, including the Gen 1 through 4
TagGen test fixtures. These probes are separate from the app and need the
Kotlin test classpath. Compile TrackReplay as a friend of the main Kotlin
module, then compile ProfileProbe with Java 11 or later against those classes
and the app test classes. Run from an empty writable QA directory.

Pass six arguments per profile to ProfileProbe, repeating for each game.

1. Profile key
2. Lowercase SHA-1 of the local game file
3. Read-only local game path
4. CRC32 for log identification
5. Expected rule class, TagGen1 through TagGen4 or none
6. Expected story support, true or false

Verify the game digests independently before launching. On Android package
only the probes, test fixtures and test dependencies into a DEX runner. Load
production classes from the signed candidate APK. Use a new disposable working
directory. The runner exits with an error if a check fails.

TrackReplay uses synthetic files for each player and temporary flags. It
checks seeding, preservation, promotion, restore, prerequisites, map exclusions
and repeated offers. ProfileProbe uses synthetic parties with the selected
game rules and checks both Challenge settings. It rejects writes to the host
and modifications to guest records. It cannot establish battle difficulty,
wireless reliability or the outcome of a live campaign.
