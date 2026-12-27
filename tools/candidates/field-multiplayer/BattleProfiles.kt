package com.pokedaisy.app

import com.pokedaisy.app.adventure.AdventureSession
import com.pokedaisy.app.companion.data.*
import com.pokedaisy.app.duel.PeerDuel
import java.net.Inet4Address
import java.net.InetAddress
import java.net.ServerSocket
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/** Shared Map practice battle with synthetic party samples and real JVM transport. No emulation or game saves. */
private class Peer(val id: String, val digest: String, val host: Boolean) : LanLink.Adventure, LanLink.Events {
    val ready = CountDownLatch(1)
    val open = CountDownLatch(1)
    val compare = CountDownLatch(1)
    val closed = CountDownLatch(1)
    val world = AdventureWorld.of(digest)
    val room = AdventureRoom(host)
    val duel = PeerDuel(host)
    lateinit var code: String
    private lateinit var session: AdventureSession
    private var seq = 0L
    override fun listening() = ready.countDown()
    override fun connected() = open.countDown()
    override fun disconnected() = closed.countDown()
    override fun compare(code: String) { this.code = code; compare.countDown() }
    override fun context() = LanLinkAdventure.PROTOCOL + world
    override fun paired(sessionId: String) {
        session = AdventureSession(host, id.replace("-", "_"), world, sessionId.take(64), pair = "world")
    }
    override fun stopped() { if (::session.isInitialized) session.close() }
    override fun outgoing(): ByteArray {
        val data = LanLinkReport(++seq, null, false, session.frame(), duel.outgoing()).encode()
        return room.send(data, System.currentTimeMillis() / 1000, 0)
    }
    override fun incoming(bytes: ByteArray) {
        val data = LanLinkReport.decode(room.receive(bytes))
        check(session.receive(data.journal))
        duel.incoming(data.duel ?: ByteArray(0))
    }
}

private fun pair(host: Peer, guest: Peer, hostLeaves: Boolean) {
    val local = InetAddress.getByName("127.0.0.1") as Inet4Address
    val port = ServerSocket(0, 1, local).use { it.localPort }
    fun CountDownLatch.waitFor(label: String) = check(await(6, TimeUnit.SECONDS)) { label }
    check(host.context() == guest.context())
    LanLink(local, 8, null, host, port, host).use { a ->
        LanLink(local, 8, local, guest, port, guest).use { b ->
            a.start()
            host.ready.waitFor("listen")
            b.start()
            host.compare.waitFor("host comparison")
            guest.compare.waitFor("guest comparison")
            check(host.code == guest.code)
            a.accept()
            b.accept()
            host.open.waitFor("host connect")
            guest.open.waitFor("guest connect")
            fun until(label: String, accept: () -> Boolean) {
                val end = System.nanoTime() + 6_000_000_000L
                while (!accept()) {
                    check(System.nanoTime() < end) { label + " timeout on " + host.id }
                    Thread.sleep(5)
                }
            }
            // Most tables include 4 and 1, but the Lazarus roster starts at 10.
            val ids = activeTables.getMethod("getActiveSpeciesTypeData").invoke(null) as Map<*, *>
            val available = ids.keys.filterIsInstance<Int>().filter { it in 1..65535 }.sorted()
            val first = sample(if (4 in ids) 4 else available.first(), 10)
            val second = sample(if (1 in ids) 1 else available[1], 33)
            for (peer in listOf(host, guest)) {
                val lead = first.party.first()
                check(!peer.duel.offer(first.copy(inBattle = true)))
                check(!peer.duel.offer(first.copy(party = listOf(lead.copy(moves = emptyList())))))
                check(!peer.duel.offer(first.copy(party = listOf(lead.copy(moves = lead.moves.map { it.copy(pp = 0) })))))
                check(!peer.duel.offer(first.copy(party = emptyList())))
                check(!peer.duel.offer(first.copy(party = listOf(first.party.first().copy(hp = 0)))))
            }
            check(host.duel.offer(first))
            check(!host.duel.offer(first))
            until("invite") { guest.duel.status().invited }
            check(!guest.duel.status().offered && guest.duel.status().moves.isEmpty())
            check(guest.duel.offer(second))
            var old = 0L
            var turns = 0
            for (round in 1..2) {
                while (true) {
                    until("synchronized turn") {
                        val h = host.duel.status()
                        val g = guest.duel.status()
                        h.stamp == g.stamp && h.stamp != old &&
                            ((h.finished && g.finished) || (h.moves.isNotEmpty() && g.moves.isNotEmpty()))
                    }
                    val h = host.duel.status()
                    val g = guest.duel.status()
                    val stale = old
                    old = h.stamp
                    if (h.finished) {
                        val outcomes = listOf(h,g).map { it.summary.substringBefore(" ·") }
                        check(outcomes == listOf("Draw", "Draw") || outcomes.toSet() == setOf("You won", "Partner won")) { outcomes }
                        break
                    }
                    for (peer in listOf(host, guest)) {
                        check(!peer.duel.choose(0, stale))
                        check(peer.duel.choose(0, old))
                        check(!peer.duel.choose(0, old))
                    }
                    check(++turns <= 100)
                }
                if (round == 1) {
                    check(guest.duel.rematch(old))
                    until("rematch request") { host.duel.status().partnerRequested }
                    check(host.duel.rematch(old))
                }
            }
            check(first.party.first().hp == 20 && second.party.first().hp == 20)
            if (hostLeaves) {
                a.close()
                guest.closed.waitFor("guest notices close")
            } else {
                b.close()
                host.closed.waitFor("host notices close")
            }
            println("PASS " + host.id + " " + activeGame.name + " " + turns)
        }
    }
}

// The packaged pre-D8 JAR excludes Kotlin module metadata for top-level declarations.
private val activeTables = Class.forName("com.pokedaisy.app.companion.data.ActiveTablesKt")
private var activeGame: GameKind
    get() = activeTables.getMethod("getActiveGame").invoke(null) as GameKind
    set(value) { activeTables.getMethod("setActiveGame", GameKind::class.java).invoke(null, value) }

private fun sample(species: Int, move: Int): SnapshotView =
    SnapshotView(connected = true, game = activeGame, party = listOf(
        MonView(species, "Local", 5, 20, 20, "", emptyList(), null,
            moves = listOf(MoveView("Local", "", 35, 35, id = move)))
    ))

private fun game(key: String) = when (key) {
    "firered", "leafgreen-en", "frlgplus", "ash-gray", "fakemon", "letsgo", "rocket" -> GameKind.FIRERED
    "classic", "better-emerald-2", "modern-emerald" -> GameKind.EMERALD
    "dragonsden" -> GameKind.TEAM_ROCKET
    "seaglass" -> GameKind.EMERALD_SEAGLASS
    "radical" -> GameKind.RADICAL_RED
    "platinum-rev0" -> GameKind.PLATINUM
    else -> GameKind.valueOf(key.removeSuffix("-en").uppercase())
}

fun main() {
    val origin = PeerDuel::class.java.protectionDomain.codeSource.location
    check(origin == LanLink::class.java.protectionDomain.codeSource.location)
    check(origin == activeTables.protectionDomain.codeSource.location)
    val carts = System.`in`.bufferedReader().readLines().associate {
        val parts = it.split(" ")
        val menu = MultiplayerAvailability.forCart(parts[2] == "DS_WIRELESS", parts[1])
        check(menu.name == parts[2] && menu.allows(cable = false))
        parts[0] to parts[1]
    }
    check(carts.size == 27 && carts.values.toSet().size == 27)
    for ((key, digest) in carts) {
        activeGame = game(key)
        pair(Peer(key, digest, true), Peer(key, digest, false), key.length % 2 == 0)
    }
}
