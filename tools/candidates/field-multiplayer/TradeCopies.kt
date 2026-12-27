package com.pokedaisy.app

import com.pokedaisy.app.companion.data.save.*
import java.io.File
import java.nio.file.Files

/** Verify a swap in two caller-supplied disposable FireRed / LeafGreen QA snapshots.
 * The inputs are read-only. All writes go to fresh copies. */
fun main(args: Array<String>) {
    require(args.size == 2)
    val inputs = args.map(::File)
    require(inputs[0].canonicalFile != inputs[1].canonicalFile)
    val original = inputs.map { it.readBytes() }
    val tmp = Files.createTempDirectory("battery-swap").toFile()
    val format = Gen3SaveFormat.FIRERED_LEAFGREEN
    val first = MonRef.Party(0)
    fun side(index: Int, bytes: ByteArray): TradeSide {
        val parsed = Gen3SaveFile.parse(bytes, format) as Gen3SaveFile.Parsed.Ok
        val code = listOf("BPRE","BPGE")[index]
        return TradeSide(code, Gen3SaveEditor(parsed.save), code)
    }
    fun identity(game: TradeSide): Pair<Int, Long> {
        val mon = checkNotNull((game.editor as Gen3SaveEditor).monAt(first))
        check(!mon.isEmpty && !mon.isBadEgg)
        return mon.species to mon.personality
    }
    try {
        val copies = original.mapIndexed { i, bytes -> File(tmp,"battery-$i.sav").apply { writeBytes(bytes) } }
        val games = original.mapIndexed(::side)
        val before = games.map(::identity)
        check(before[0] != before[1])
        Gen3Trade.swap(games[0], first, games[1], first, false, false)
        val edits = games.mapIndexed { i, game -> SaveFileEdits.Edit(File(tmp,"test-$i.gba"),original[i],game.editor.build()) }
        val result = SaveFileEdits.writeBoth(copies[0], edits[0], copies[1], edits[1]) { f ->
            f.copyTo(File(tmp, f.name + ".backup"))
        }
        check(result is SaveFileEdits.Result.Written)
        val after = copies.mapIndexed { i, f -> identity(side(i,f.readBytes())) }
        check(after == before.reversed())
        for ((i, file) in copies.withIndex()) {
            check(File(tmp, file.name + ".backup").readBytes().contentEquals(original[i]))
            check(inputs[i].readBytes().contentEquals(original[i]))
        }
        println("PASS two battery copies parsed after swap, two backups and both originals intact")
    } finally { tmp.deleteRecursively() }
}
