package com.pokedaisy.app

import java.io.Closeable
import java.io.File
import java.net.Inet4Address
import java.net.InetAddress
import java.net.ServerSocket
import java.nio.file.Files
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread

/** Two toy cartridges swap a single marker in synthetic batteries. Every save
 * passes through the application's real cable protocol and disk transaction. */
private val loop = InetAddress.getByName("127.0.0.1") as Inet4Address

private class Peer(val host: Boolean, rom: String, val platform: Int, port: Int,
                   val fault: Boolean, root: File): LanLink.Events, CableSession.Events, Closeable {
    val ready = CountDownLatch(1)
    val end = CountDownLatch(1)
    val folder = File(root, if (host) "left" else "right").apply { mkdir() }
    val battery = File(folder,"current.sav")
    val backup = File(folder,"backup.sav")
    val marker = File(folder,"boot_fresh")
    val initial = ByteArray(if (platform == CableSession.GB) 32768 else 131072) {
        ((it * 3 + if (host) 4 else 9) % 251).toByte()
    }.also { battery.writeBytes(it) }
    val saves = CableSaves(battery, { it.copyTo(backup) }, platform) { marker.createNewFile() }
    val cable = CableSession(CableSession.Mine(rom,platform,"Trial",saves.open()),this)
    val link = LanLink(loop,8,if(host) null else loop,this,port,cable=cable)
    @Volatile var failure: String? = null
    @Volatile var good = false
    @Volatile var frame = 0
    @Volatile var staged = false
    @Volatile var problem: Throwable? = null
    override fun listening() = ready.countDown()
    override fun compare(code: String) = link.accept()
    override fun connected() {}
    override fun disconnected() {}
    override fun has(rom: String) = true
    override fun asks(rom: String) = false
    override fun name(both: ByteArray) = saves.name(both)
    override fun stage(save: ByteArray) { saves.stage(save); staged = true }
    override fun vouch() = saves.vouch()
    override fun keep() = saves.keep()
    override fun failed(reason: String) { failure = reason }
    override fun start(start: CableSession.Start) {
        thread(isDaemon=true) {
            try {
                check(start.saves[start.local].contentEquals(initial))
                val batteries = start.saves.map { it.copyOf() }
                var value = start.epochMs
                while (true) {
                    if (host && frame == 320) cable.leave()
                    val keys = cable.next((frame + if(host) 7 else 12) % 64) ?: break
                    value = value * 31L + keys[0] * 17L + keys[1]
                    if (fault && host && frame==90) value++
                    if (frame==100) {
                        val i = 0x3300
                        val temp = batteries[0][i]
                        batteries[0][i]=batteries[1][i]
                        batteries[1][i]=temp
                    }
                    frame++
                    cable.ran(frame in 101..120, { value }) { batteries.map { it.copyOf() } }
                }
                good = cable.finish()
            } catch(t: Throwable) { problem = t } finally { end.countDown() }
        }
    }
    override fun close() { link.close(); saves.close() }
}

private fun test(a:String,b:String,platform:Int,fault:Boolean) {
    val port = ServerSocket(0,1,loop).use { it.localPort }
    val root=Files.createTempDirectory("cable-trial").toFile()
    try {
        Peer(true,a,platform,port,fault,root).use { h ->
            Peer(false,b,platform,port,fault,root).use { g ->
                h.link.start()
                check(h.ready.await(3,TimeUnit.SECONDS))
                g.link.start()
                for (peer in listOf(h,g)) {
                    check(peer.end.await(15,TimeUnit.SECONDS))
                    peer.problem?.let { throw it }
                }
                if (fault) check((h.failure ?: g.failure)==CableSession.APART)
                else check(h.frame==g.frame && h.frame>=320)
                for ((peer,other) in listOf(h to g,g to h)) {
                    val expected=peer.initial.copyOf()
                    if (fault) {
                        check(!peer.marker.exists() && !peer.good)
                    } else {
                        check(peer.good && peer.failure==null && peer.marker.exists() && peer.staged)
                        check(peer.backup.readBytes().contentEquals(peer.initial))
                        expected[0x3300]=other.initial[0x3300]
                    }
                    check(peer.battery.readBytes().contentEquals(expected))
                    check(!peer.saves.pending())
                }
            }
        }
    } finally { root.deleteRecursively() }
}

fun main() {
    val carts = generateSequence(::readlnOrNull).map { it.split(" ") }.toList()
    check(carts.size==26 && carts.map { it.first() }.toSet().size==26)
    for ((key,sha,policy) in carts) {
        val ds=policy=="DS_WIRELESS"
        val availability=MultiplayerAvailability.forCart(ds,sha)
        check(availability.name==policy)
        if (ds || !availability.allows(true)) {
            println("ROUTE "+key+" "+policy)
            continue
        }
        val platform=if (key in listOf("blue-en","red-en","yellow-en","gold-en","silver-en","crystal-en")) CableSession.GB else CableSession.GBA
        for (fault in listOf(false,true)) {
            test(sha,sha,platform,fault)
            println("PASS "+key+" "+if(fault)"diverged" else "commit")
        }
    }
}
