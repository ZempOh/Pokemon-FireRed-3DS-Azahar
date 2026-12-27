# Practice battle regression

The harness connects two LanLink peers to localhost for each registered game
identity and uses PeerDuel in the normal AdventureRoom message flow. It uses
synthetic, one-member teams, with legal move IDs in the selected tables.
Profiles with custom runtime tables use the indicated base GameKind. This is
a check of the protocol and practice rules. Reading real parties, emulator
battles, link rooms, co-op challenges and real trades need separate evidence.

Prepare the profile list from the same overlay used by the Shared Map loopback.
Use Kotlin 2.4.21, JVM 17 or later, and the module's unit test dependencies.
Put the production pre-D8 JAR first in CP, ahead of test classes, and use it
as the Kotlin friend module. In a new temporary directory OUT, run the
following from this folder (POSIX paths, use a semicolon on Windows).

~~~sh
python check_practice.py results.json --inputs "$OVERLAY/app/src/test/kotlin/com/pokedaisy/app/MultiplayerAvailabilityTest.kt" > "$OUT/carts"
kotlinc -jvm-target 17 -Xfriend-paths="$JAR" -classpath "$CP" BattleProfiles.kt -d "$OUT/classes"
java -cp "$OUT/classes:$CP" com.pokedaisy.app.BattleProfilesKt < "$OUT/carts" > "$OUT/practice.log"
python check_practice.py results.json --jar "$JAR" --log "$OUT/practice.log" > "$OUT/practice.json"
~~~

Only publish the reviewed JSON after the JVM exits successfully. A record
requires a completed match and a mutually accepted rematch in which the
players agree on the result. The turn count covers both matches. Replace
practice.json with the new result, then run python -m unittest test_practice
and python update_dashboard.py. Compare the earlier build separately, since
retests do not increase the number of distinct games.
