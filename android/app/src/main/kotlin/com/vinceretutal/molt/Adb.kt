package com.vinceretutal.molt

import java.io.Closeable
import java.io.DataInputStream
import java.io.IOException
import java.io.OutputStream
import java.net.InetSocketAddress
import java.net.Socket
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.Principal
import java.security.PrivateKey
import java.security.cert.X509Certificate
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.CountDownLatch
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import javax.net.ssl.SSLContext
import javax.net.ssl.SSLSocket
import javax.net.ssl.X509ExtendedKeyManager
import javax.net.ssl.X509ExtendedTrustManager
import kotlin.concurrent.thread

/**
 * A client for the ADB service of the own device, over the encrypted connection of Wireless debugging.
 * Each packet has six numbers (command, two arguments, length, sum, inverse of the command) and then the data.
 */
class Adb private constructor(private val socket: Socket) : Closeable {
    private var from = DataInputStream(socket.getInputStream().buffered(65536))
    private var to: OutputStream = socket.getOutputStream()
    private val streams = ConcurrentHashMap<Int, Stream>()
    private val next = AtomicInteger(1)
    private var most = 4096
    @Volatile var open = true
        private set

    /** One message of the ADB protocol: command, two numbers and data. */
    private class Packet(val command: Int, val a: Int, val b: Int, val data: ByteArray)

    private fun send(command: Int, a: Int, b: Int, data: ByteArray = EMPTY, size: Int = data.size, at: Int = 0) {
        val p = ByteBuffer.allocate(24 + size).order(ByteOrder.LITTLE_ENDIAN)
        var sum = 0
        for (i in at until at + size) sum += data[i].toInt() and 0xFF
        p.putInt(command).putInt(a).putInt(b).putInt(size).putInt(sum).putInt(command.inv()).put(data, at, size)
        synchronized(streams) { to.write(p.array()); to.flush() }
    }

    /** Reads the next message, or fails when the connection ends. */
    private fun receive(): Packet {
        val head = ByteArray(24).also { from.readFully(it) }
        val h = ByteBuffer.wrap(head).order(ByteOrder.LITTLE_ENDIAN)
        val command = h.getInt(0); val size = h.getInt(12)
        if (h.getInt(20) != command.inv() || size !in 0..(16 shl 20)) throw IOException("This is no ADB service")
        return Packet(command, h.getInt(4), h.getInt(8), ByteArray(size).also { from.readFully(it) })
    }

    private fun greet(key: PrivateKey, cert: X509Certificate) {
        send(CNXN, VERSION, MOST, "host::\u0000".toByteArray())
        if (receive().command != STLS) throw IOException("Wireless debugging did not answer")
        send(STLS, 0x01000000, 0)
        val tls = context(key, cert).socketFactory.createSocket(socket, "127.0.0.1", socket.port, true) as SSLSocket
        tls.useClientMode = true
        tls.startHandshake()
        from = DataInputStream(tls.inputStream.buffered(65536)); to = tls.outputStream
        val hello = receive()                        // an unknown key ends the connection here
        if (hello.command != CNXN) throw IOException("The device refused the connection")
        most = minOf(hello.b, MOST)
        socket.soTimeout = 0
        thread(name = "adb", isDaemon = true) { try { while (true) take(receive()) } catch (_: Exception) { } finally { close() } }
    }

    private fun take(p: Packet) {
        val s = streams[p.b]
        when (p.command) {
            OKAY -> s?.run { other = p.a; accepted = true; ready.offer(true); begun.countDown() }
            WRTE -> { if (s != null) s.parts.put(p.data); send(OKAY, p.b, p.a) }
            CLSE -> { streams.remove(p.b); s?.end() }
        }
    }

    /** Opens a service such as "shell,v2,raw:id". */
    fun open(service: String): Stream {
        if (!open) throw IOException("Not connected")
        val s = Stream(next.getAndIncrement())
        streams[s.id] = s
        send(OPEN, s.id, 0, (service + "\u0000").toByteArray())
        if (!s.begun.await(20, TimeUnit.SECONDS)) { streams.remove(s.id); throw IOException("The device does not answer") }
        if (!s.accepted) throw IOException(if (open) "The device refused the command" else "The connection ended")
        return s
    }

    inner class Stream internal constructor(internal val id: Int) : Closeable {
        internal val begun = CountDownLatch(1)
        internal val ready = LinkedBlockingQueue<Boolean>()
        internal val parts = LinkedBlockingQueue<ByteArray>()
        @Volatile internal var accepted = false
        @Volatile internal var other = 0
        @Volatile private var over = false

        internal fun end() { over = true; parts.put(EMPTY); ready.offer(false); begun.countDown() }

        /** The next part of the answer, or null at the end. */
        fun read(): ByteArray? { while (true) { val p = parts.take(); if (p !== EMPTY) { if (p.isEmpty()) continue; return p }; parts.put(EMPTY); return null } }

        /** Sends data and waits for the OKAY of the other side. Without the wait, the service closes the stream. */
        fun write(data: ByteArray) {
            var at = 0
            while (at < data.size) {
                if (over || ready.poll(20, TimeUnit.SECONDS) != true) throw IOException("The command ended")
                val n = minOf(most, data.size - at)
                send(WRTE, id, other, data, n, at)
                at += n
            }
        }

        override fun close() { if (!over) { end(); streams.remove(id); runCatching { send(CLSE, id, other) } } }
    }

    override fun close() {
        if (!open) return
        open = false
        runCatching { socket.close() }
        streams.values.forEach { it.end() }
        streams.clear()
    }

    companion object {
        private const val CNXN = 0x4E584E43
        private const val STLS = 0x534C5453
        private const val OPEN = 0x4E45504F
        private const val OKAY = 0x59414B4F
        private const val WRTE = 0x45545257
        private const val CLSE = 0x45534C43
        private const val VERSION = 0x01000001
        private const val MOST = 256 * 1024
        private val EMPTY = ByteArray(0)

        /** Opens the encrypted connection. The service asks for the certificate that the pairing made known. */
        fun connect(host: String, port: Int, key: PrivateKey, cert: X509Certificate): Adb {
            val s = Socket().apply { tcpNoDelay = true; soTimeout = 4000; connect(InetSocketAddress(host, port), 3000) }
            try { return Adb(s).also { it.greet(key, cert) } } catch (e: Exception) { runCatching { s.close() }; throw e }
        }

        /** The device knows Molt by its key from the pairing. The device itself has no name to check, and it is this device. */
        private fun context(key: PrivateKey, cert: X509Certificate): SSLContext {
            val mine = object : X509ExtendedKeyManager() {
                override fun getClientAliases(type: String?, issuers: Array<out Principal>?) = arrayOf("molt")
                override fun chooseClientAlias(types: Array<out String>?, issuers: Array<out Principal>?, s: Socket?) = "molt"
                override fun getServerAliases(type: String?, issuers: Array<out Principal>?): Array<String>? = null
                override fun chooseServerAlias(type: String?, issuers: Array<out Principal>?, s: Socket?): String? = null
                override fun getCertificateChain(alias: String?) = arrayOf(cert)
                override fun getPrivateKey(alias: String?) = key
            }
            @Suppress("CustomX509TrustManager", "TrustAllX509TrustManager")
            val any = object : X509ExtendedTrustManager() {
                override fun checkClientTrusted(c: Array<out X509Certificate>?, t: String?) {}
                override fun checkClientTrusted(c: Array<out X509Certificate>?, t: String?, s: Socket?) {}
                override fun checkClientTrusted(c: Array<out X509Certificate>?, t: String?, e: javax.net.ssl.SSLEngine?) {}
                override fun checkServerTrusted(c: Array<out X509Certificate>?, t: String?) {}
                override fun checkServerTrusted(c: Array<out X509Certificate>?, t: String?, s: Socket?) {}
                override fun checkServerTrusted(c: Array<out X509Certificate>?, t: String?, e: javax.net.ssl.SSLEngine?) {}
                override fun getAcceptedIssuers() = emptyArray<X509Certificate>()
            }
            return SSLContext.getInstance("TLSv1.3").apply { init(arrayOf(mine), arrayOf(any), null) }
        }
    }
}
