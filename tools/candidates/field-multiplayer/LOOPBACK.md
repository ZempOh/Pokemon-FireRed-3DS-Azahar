# Shared Map loopback on PC

The test pairs real LanLink clients on 127.0.0.1. Its field samples are synthetic.
It does not open a ROM, a save or an Android device. It uses 26 profile identities
from the prepared menu policy test plus the alternate US Platinum revision listed
in GameTitles. Each ordered world lookup uses AdventureWorld.of. Only matching
worlds open a session. A successful run logs 70 paired sessions, with seven
field reports checked in each direction per session.

Use the QA build’s Kotlin 2.4.21 compiler and JDK 17 or newer. Put the recorded
application classes JAR first on the JVM unit-test classpath, ahead of test
classes and dependencies. Use the same JAR as a Kotlin friend path to access
internal app code. Example with a POSIX shell, using a fresh temporary directory
for OUT and an existing full QA unit-test classpath for CP:

~~~sh
set -eu
python check_loopback.py results.json "$JAR" --inputs "$OVERLAY/app/src/test/kotlin/com/pokedaisy/app/MultiplayerAvailabilityTest.kt" > "$OUT/carts"
kotlinc -jvm-target 17 -Xfriend-paths="$JAR" -classpath "$CP" FieldProfiles.kt -d "$OUT/classes"
java -cp "$OUT/classes:$CP" com.pokedaisy.app.FieldProfilesKt < "$OUT/carts" > "$OUT/run.log"
python check_loopback.py results.json "$JAR" --log "$OUT/run.log" > "$OUT/loopback.json"
~~~

On Windows use a semicolon between classpath entries. Only use the log from a
successful compiler and JVM run. Compare the reviewed output with loopback.json
before publishing. Run python -m unittest test_loopback and python update_dashboard.py
after a refresh. The four sister pairs are defined independently in the dashboard
checker and Kotlin harness so a missing pair cannot silently reduce the total.
