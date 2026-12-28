package com.pokedaisy.app

import com.pokedaisy.app.adventure.StorySteps
import com.pokedaisy.app.companion.data.SaveProgress
import java.io.File
import java.nio.file.Files

object TrackReplay {
    @JvmStatic fun main(args: Array<String>) {
        for ((name, sha, expected) in args.toList().chunked(3)) {
            val game = StorySteps.of(AdventureWorld.of(sha))
            check((game != null) == expected.toBoolean())
            val temp = Files.createTempDirectory(File(System.getProperty("java.io.tmpdir")).toPath(), "track-replay").toFile()
            try {
                val devices = listOf("A","B").map { File(temp,it).apply { mkdirs() } }
                for ((i, device) in devices.withIndex()) {
                    val solo = File(device,"solo.sav").apply { writeText("solo-$i") }
                    val coop = File(device,"coop")
                    ProgressTrack.seed(solo,coop)
                    check(ProgressTrack.save(coop).readText() == "solo-$i")
                    val other = devices[1-i]
                    val before = other.walk().filter { it.isFile }.associate { it.name to it.readText() }
                    ProgressTrack.save(coop).writeText("coop-$i")
                    ProgressTrack.seed(solo,coop)
                    check(solo.readText()=="solo-$i")
                    val fresh = File(device,"boot_fresh")
                    val backup = ProgressTrack.promote(solo,coop,fresh)
                    check(fresh.exists() && backup.readText()=="solo-$i" && solo.readText()=="coop-$i")
                    ProgressTrack.promote(solo,coop,fresh,true)
                    check(solo.readText()=="solo-$i" && ProgressTrack.save(coop).readText()=="coop-$i")
                    check(before == other.walk().filter { it.isFile }.associate { it.name to it.readText() })
                }
            } finally {
                check(temp.deleteRecursively())
            }
            if (game == null) { println("$name separate-only"); continue }
            val bits = ByteArray(65536)
            val save = SaveProgress(bits,ByteArray(65536))
            val events = game.steps.map { it.id }.toSet()
            check(StorySteps.waiting(game,save,events).isEmpty())
            val id = game.pokedex
            bits[id/8]=(1 shl (id%8)).toByte()
            check(StorySteps.waiting(game,save,emptySet()).isEmpty())
            val before = bits.copyOf()
            val pending = StorySteps.waiting(game,save,events)
            check(pending.isNotEmpty()) { name }
            val have=StorySteps.reached(game,save).mapTo(mutableSetOf()) { it.id }
            for (step in pending) {
                check(!step.alone && step.id in events && have.containsAll(step.needs) && have.add(step.id))
            }
            check(before.contentEquals(bits))
            check(StorySteps.waiting(game,save,events + "unknown-step") == pending)
            for (place in pending.flatMap { it.maps }.distinct()) {
                val limit = pending.indexOfFirst { place in it.maps }
                check(StorySteps.possible(pending,place) == pending.take(limit))
            }
            for (step in pending) {
                check(step in StorySteps.waiting(game,save,events))
                for (flag in step.done) {
                    bits[flag/8] = (bits[flag/8].toInt() or (1 shl (flag%8))).toByte()
                }
                check(step !in StorySteps.waiting(game,save,events))
            }
            check(StorySteps.waiting(game,save,events).isEmpty())
            println("$name offers "+pending.size)
        }
    }
}
