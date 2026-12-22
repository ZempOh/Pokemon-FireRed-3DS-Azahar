"""Exercise requests arriving inside the DS native scale call, using the engine's actual Kotlin."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile


def test(source):
    code = (source / "app/src/main/kotlin/com/pokedaisy/app/EmulatorEngine.kt").read_text("utf8")
    start = code.index("            val sculptWanted =")
    first = code.find("            val frameDsScale =")
    selector = code[first if first >= 0 else start:code.index("            if (voxelWanted !=", start)]
    start = code.index("                val desiredBattleDetail =")
    dispatch = code[start:code.index("                // Fast-forward", start)]
    kotlin = """
object MgbaCore {
    const val nds = true
    const val nativeDsClock = true
    const val pokemonDetail = true
    const val voxelWanted = false
    const val wideWanted = 0
    const val sculptProfile = 42
    const val voxelClimateConfig = 0
    var sculptApplied = -1
    var ndsClimateApplied = -1
    var ndsBattleDetailApplied = false
    var ndsScaleSet = -1
    @Volatile var ndsScale = 1
    var hardware = -1
    var pending = 0
    var sculpt = 0
    var detail = false
    fun pkSetSculptProfile(value: Int) { sculpt = value }
    fun pkNdsSetBattleDetail(value: Boolean) { detail = value }
    fun pkNdsSetVisualClimate(value: Int) {}
    fun pkNdsSetScale(value: Int) {
        hardware = value
        if (pending != 0) ndsScale = pending
    }
    fun frame() {
""" + selector + dispatch + """
    }
    fun verify(from: Int, to: Int) {
        ndsScaleSet = -1
        ndsScale = from
        pending = to
        frame()
        check(hardware == from)
        pending = 0
        frame()
        check(hardware == to && hardware == ndsScaleSet) { "Lost $from -> $to, GPU at $hardware" }
        check(detail == (to == 2) && (sculpt == 42) == detail)
    }
}
fun main() {
    for (from in 1..4) for (to in 1..4) MgbaCore.verify(from, to)
    println("16 DS scale transitions passed")
}
"""
    with tempfile.TemporaryDirectory() as temp:
        f = Path(temp) / "Scale.kt"
        f.write_text(kotlin, encoding="utf8")
        jars = Path(os.environ["GRADLE_USER_HOME"]) / "caches/modules-2/files-2.1"
        names = ["kotlin-compiler-embeddable-2.4.21", "kotlin-stdlib-2.4.21",
                 "kotlin-reflect-1.6.10", "kotlin-script-runtime-2.4.21",
                 "kotlinx-coroutines-core-jvm-1.11.0", "annotations-13.0"]
        deps = [str(next(jars.glob("*/*/*/*/" + name + ".jar"))) for name in names]
        java = str(Path(os.environ["JAVA_HOME"]) / "bin/java")
        subprocess.run([java, "-cp", os.pathsep.join(deps), "org.jetbrains.kotlin.cli.jvm.K2JVMCompiler",
                        "-no-stdlib", "-no-reflect", "-classpath", deps[1], "-d", temp, f], check=True)
        subprocess.run([java, "-cp", os.pathsep.join([temp, deps[1]]), "ScaleKt"], check=True)


if __name__ == "__main__":
    test(Path(sys.argv[1]))
