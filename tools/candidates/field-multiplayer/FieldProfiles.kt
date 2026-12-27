package com.pokedaisy.app

import com.pokedaisy.app.adventure.AdventureSession
import java.net.Inet4Address
import java.net.InetAddress
import java.net.ServerSocket
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/** Loopback transport coverage, with synthetic field coordinates. No emulation or game saves. */
private class Peer(val id: String, val digest: String, val host: Boolean) : LanLink.Adventure, LanLink.Events {
    val ready = CountDownLatch(1)
    val open = CountDownLatch(1)
    val compare = CountDownLatch(1)
    val closed = CountDownLatch(1)
    val world = AdventureWorld.of(digest)
    val room = AdventureRoom(host)
    lateinit var code: String
    private lateinit var session: AdventureSession
    @Volatile var stage = 0
    @Volatile var last: LanLinkReport? = null
    override fun listening() = ready.countDown()
    override fun connected() = open.countDown()
    override fun disconnected() = closed.countDown()
    override fun compare(code: String) { this.code = code; compare.countDown() }
    override fun context() = LanLinkAdventure.PROTOCOL + world
    override fun paired(sessionId: String) {
        session = AdventureSession(host, id.replace("-", "_"), world, sessionId.take(64), pair = "world")
    }
    override fun stopped() { if (::session.isInitialized) session.close() }
    fun point(step: Int): LanLinkPosition? {
        if (step == 4 || step == 5) return null
        val inside = step == 3 || (step == 2 && host)
        return checkNotNull(LanLinkPosition.field(1, if (inside) 6 else 3,
            (if (host) 5 else 11) + step, if (host) 4 else 8,
            if (inside) "House" else "Town", if (host) 4 else 3))
    }
    override fun outgoing(): ByteArray {
        val n = stage
        val data = LanLinkReport(n.toLong() + 1, point(n), n == 4, session.frame()).encode()
        return room.send(data, System.currentTimeMillis() / 1000, 0)
    }
    override fun incoming(bytes: ByteArray) {
        val data = LanLinkReport.decode(room.receive(bytes))
        check(session.receive(data.journal))
        last = data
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
            for (step in 0..6) {
                host.stage = step
                guest.stage = step
                val end = System.nanoTime() + 4_000_000_000L
                fun Peer.received(other: Peer): Boolean {
                    val data = last ?: return false
                    if (data.sample != step + 1L) return false
                    check(data.inBattle == (step == 4))
                    check(data.position == other.point(step))
                    if (data.position != null) check(data.position.sameMap(checkNotNull(point(step))) == (step != 2))
                    return true
                }
                while (!host.received(guest) || !guest.received(host)) {
                    check(System.nanoTime() < end) { "report timeout at stage $step" }
                    Thread.sleep(8)
                }
            }
            if (hostLeaves) {
                a.close()
                guest.closed.waitFor("guest notices close")
            } else {
                b.close()
                host.closed.waitFor("host notices close")
            }
        }
    }
    println("PASS " + host.id + " " + guest.id + " " + if (hostLeaves) "host" else "guest")
}

fun main() {
    val carts = System.`in`.bufferedReader().readLines().associate {
        val parts = it.split(" ")
        val menu = MultiplayerAvailability.forCart(parts[2] == "DS_WIRELESS", parts[1])
        check(menu.name == parts[2] && menu.allows(cable = false))
        parts[0] to parts[1]
    }
    check(carts.size == 27 && carts.values.toSet().size == 27)
    val sisters = listOf("firered" to "leafgreen-en", "blue-en" to "red-en", "gold-en" to "silver-en", "heartgold-en" to "soulsilver-en")
    for ((x, a) in carts) for ((y, b) in carts) {
        val matched = x == y || sisters.any { (l, r) -> (l == x && r == y) || (l == y && r == x) }
        check((AdventureWorld.of(a) == AdventureWorld.of(b)) == matched) { "world $x $y" }
    }
    println("WORLDS " + carts.size * carts.size)
    for ((x, a) in carts) for ((y, b) in carts) {
        if (AdventureWorld.of(a) != AdventureWorld.of(b)) continue
        for (leave in listOf(true, false)) pair(Peer(x, a, true), Peer(y, b, false), leave)
    }
}
