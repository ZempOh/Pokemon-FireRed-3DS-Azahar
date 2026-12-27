# Trade transport regression

This runs the real LAN and CableSession code against two synthetic cartridges.
The fixture swaps a byte inside persistent storage. Both clients must publish
the correct local file with an intact backup. An injected state mismatch must
publish neither file. Profiles that forbid cable play and the three DS profiles
stop after a policy check. No ROMs, user saves or devices are needed.

Use a fresh working directory. Set JAR to the complete pre-D8 QA app
class archive and DEPS to its JVM test dependencies, including the Kotlin
standard library, Compose runtime and coroutines. Use Kotlin 2.4.21 and Java 17
or newer. An example for a POSIX shell follows.

~~~sh
python check_cable_profiles.py "$JAR" > cases.txt
kotlinc -jvm-target 17 -Xfriend-paths="$JAR" -cp "$JAR:$DEPS" TradeProfiles.kt -d tests.jar
java -ea -cp "tests.jar:$JAR:$DEPS" com.pokedaisy.app.TradeProfilesKt < cases.txt > cable.log
python check_cable_profiles.py "$JAR" --log cable.log > candidate.json
python -m unittest test_cable_profiles
~~~

Inspect candidate.json before replacing cable_profiles.json. No test here proves
a ROM implements a link room or that a creature transfer completed.
