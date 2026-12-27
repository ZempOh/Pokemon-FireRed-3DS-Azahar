package com.pokedaisy.app
import com.pokedaisy.app.companion.data.save.*
import java.io.File

/** Verify party identities after a two-device first-slot trade from four read-only snapshots.
 * No player names, party data, ROM contents or file paths are output. */
fun main(args: Array<String>) {
    require(args.size == 4)
    val paths = args.map(::File)
    require(paths.map { it.canonicalPath }.toSet().size==4)
    val bytes = paths.map { it.readBytes() }
    val teams = bytes.map { data ->
        val parsed = Gen3SaveFile.parse(data, Gen3SaveFormat.FIRERED_LEAFGREEN)
        val editor = Gen3SaveEditor((parsed as Gen3SaveFile.Parsed.Ok).save)
        val members = (0..5).mapNotNull { i ->
            editor.monAt(MonRef.Party(i))?.let { mon ->
                check(!mon.isEmpty && !mon.isBadEgg)
                mon.species to mon.personality
            }
        }
        check(members.size in 2..6 && members.toSet().size == members.size)
        members
    }
    val (a, b, afterA, afterB) = teams
    check(a.first()!=b.first())
    check(a.first()==afterB.first() && b.first()==afterA.first())
    check(a.drop(1)==afterA.drop(1) && b.drop(1)==afterB.drop(1))
    check(paths.indices.all { i -> paths[i].readBytes().contentEquals(bytes[i]) })
    println("PASS four snapshots parsed, first slots exchanged, all remaining party records matched by species and identity")
}
