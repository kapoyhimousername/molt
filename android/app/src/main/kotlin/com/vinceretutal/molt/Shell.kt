package com.vinceretutal.molt

import android.content.Context
import android.net.nsd.NsdManager
import android.net.nsd.NsdServiceInfo
import android.os.Build
import android.provider.Settings
import android.util.Log
import io.github.muntashirakon.adb.AbsAdbConnectionManager
import io.github.muntashirakon.adb.AdbStream
import java.io.BufferedInputStream
import java.io.ByteArrayOutputStream
import java.io.DataInputStream
import java.io.File
import java.math.BigInteger
import java.net.InetSocketAddress
import java.net.NetworkInterface
import java.net.ServerSocket
import java.security.KeyFactory
import java.security.KeyPairGenerator
import java.security.PrivateKey
import java.security.Signature
import java.security.cert.Certificate
import java.security.cert.CertificateFactory
import java.security.spec.PKCS8EncodedKeySpec
import java.util.concurrent.CountDownLatch
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread

/** The connection of the app to the ADB service of its own device, over Wireless debugging. */
class Shell(private val context: Context) : AbsAdbConnectionManager() {
    private val key: PrivateKey
    private val cert: Certificate

    init {
        api = Build.VERSION.SDK_INT
        val keyFile = File(context.noBackupFilesDir, "adb.key")
        val certFile = File(context.noBackupFilesDir, "adb.cer")
        if (!keyFile.exists() || !certFile.exists()) {
            val pair = KeyPairGenerator.getInstance("RSA").apply { initialize(2048) }.generateKeyPair()
            certFile.writeBytes(Der.certificate(pair.public.encoded, pair.private))
            keyFile.writeBytes(pair.private.encoded)
        }
        key = KeyFactory.getInstance("RSA").generatePrivate(PKCS8EncodedKeySpec(keyFile.readBytes()))
        cert = certFile.inputStream().use { CertificateFactory.getInstance("X.509").generateCertificate(it) }
    }

    override fun getPrivateKey() = key
    override fun getCertificate() = cert
    override fun getDeviceName() = "Molt"

    /** Connects when Wireless debugging is on, and turns it on first when the app may do that. */
    @Synchronized
    fun reconnect(): Boolean {
        if (isConnected) return true
        if (!debugging()) {
            if (!allowWifiDebugging()) return false
        }
        // The port changes with every start of the service.
        val found = Finder(context, "_adb-tls-connect._tcp").first(8000) ?: return false
        return try {
            connect(found.first, found.second)
        } catch (e: Exception) {
            Log.w("Molt", "connect", e)
            false
        }
    }

    fun debugging() = Settings.Global.getInt(context.contentResolver, "adb_wifi_enabled", 0) == 1

    /** Needs the permission WRITE_SECURE_SETTINGS, which the setup grants over ADB. */
    fun allowWifiDebugging(): Boolean = try {
        Settings.Global.putInt(context.contentResolver, "adb_wifi_enabled", 1)
        Thread.sleep(900)
        debugging()
    } catch (_: SecurityException) {
        false
    }

    class Result(val code: Int, val out: ByteArray, val err: ByteArray)

    /** One command. The code is -1 when the connection is lost and -2 when the time is over. */
    fun exec(command: String, millis: Int): Result {
        val stream = try { Running(openStream("shell,v2,raw:$command")) } catch (e: Exception) {
            Log.w("Molt", "exec", e)
            runCatching { disconnect() }
            return Result(-1, ByteArray(0), "${e.javaClass.simpleName} ${e.message}".toByteArray())
        }
        val whole = stream.whole(millis.toLong())
        stream.close()
        return whole
    }

    fun open(command: String) = Running(openStream("shell,v2,raw:$command"))

    /** The answer of the shell service: packets with a number (1 output, 2 errors, 3 exit code), a length and the data. */
    class Running(private val stream: AdbStream) {
        private val out = ByteArrayOutputStream()
        private val err = ByteArrayOutputStream()
        private val lines = arrayOf(LinkedBlockingQueue<ByteArray>(20000), LinkedBlockingQueue<ByteArray>(2000))
        private val rest = arrayOf(ByteArrayOutputStream(), ByteArrayOutputStream())
        private val ended = CountDownLatch(1)
        @Volatile private var exit = -1
        @Volatile private var byLine = false
        @Volatile private var why = "the stream ended early"

        init {
            thread(name = "shell", isDaemon = true) {
                try {
                    // The buffer also repairs a fault of the library, whose read() returns bytes above 127 as negative numbers.
                    val from = DataInputStream(BufferedInputStream(stream.openInputStream(), 65536))
                    while (true) {
                        val id = from.read()
                        if (id < 0) break
                        val size = Integer.reverseBytes(from.readInt())
                        val data = ByteArray(size).also { from.readFully(it) }
                        when (id) {
                            1, 2 -> take(id - 1, data)
                            3 -> { exit = data[0].toInt() and 0xFF; break }
                        }
                    }
                } catch (e: Exception) {
                    why = "${e.javaClass.simpleName} ${e.message}"
                }
                for (i in 0..1) { if (rest[i].size() > 0) lines[i].offer(rest[i].toByteArray()); lines[i].offer(END) }
                ended.countDown()
            }
        }

        private fun take(i: Int, data: ByteArray) {
            (if (i == 0) out else err).let { synchronized(it) { if (!byLine) it.write(data) } }
            var from = 0
            for (n in data.indices) if (data[n] == 10.toByte()) {
                rest[i].write(data, from, n - from)
                lines[i].offer(rest[i].toByteArray())
                rest[i].reset()
                from = n + 1
            }
            rest[i].write(data, from, data.size - from)
        }

        fun whole(millis: Long): Result {
            val over = ended.await(millis, TimeUnit.MILLISECONDS)
            return Result(if (!over) -2 else exit, synchronized(out) { out.toByteArray() }, if (over && exit == -1) why.toByteArray() else synchronized(err) { err.toByteArray() })
        }

        /** The next line of the output (1) or of the errors (2), or null at the end. */
        fun line(number: Int): ByteArray? {
            byLine = true
            val l = lines[number - 1].take()
            if (l === END) { lines[number - 1].offer(END); return null }
            return l
        }

        fun code() = exit
        fun over() = ended.count == 0L
        fun close() { runCatching { stream.close() } }

        companion object { private val END = ByteArray(0) }
    }

    /** Looks for the debugging port of this device in the network announcements. */
    class Finder(context: Context, private val type: String) {
        private val nsd = context.getSystemService(NsdManager::class.java)
        private var listener: NsdManager.DiscoveryListener? = null

        fun first(millis: Long): Pair<String, Int>? {
            val got = LinkedBlockingQueue<Pair<String, Int>>()
            start { host, port -> got.offer(host to port) }
            return got.poll(millis, TimeUnit.MILLISECONDS).also { stop() }
        }

        fun start(found: (String, Int) -> Unit) {
            listener = object : NsdManager.DiscoveryListener {
                override fun onDiscoveryStarted(type: String) {}
                override fun onDiscoveryStopped(type: String) {}
                override fun onStartDiscoveryFailed(type: String, code: Int) {}
                override fun onStopDiscoveryFailed(type: String, code: Int) {}
                override fun onServiceLost(info: NsdServiceInfo) {}
                override fun onServiceFound(info: NsdServiceInfo) {
                    @Suppress("DEPRECATION")
                    nsd.resolveService(info, object : NsdManager.ResolveListener {
                        override fun onResolveFailed(info: NsdServiceInfo, code: Int) {}
                        override fun onServiceResolved(info: NsdServiceInfo) {
                            val host = info.host?.hostAddress ?: return
                            if (mine(host) && taken(info.port)) found(host, info.port)
                        }
                    })
                }
            }.also { nsd.discoverServices(type, NsdManager.PROTOCOL_DNS_SD, it) }
        }

        fun stop() { listener?.let { runCatching { nsd.stopServiceDiscovery(it) } }; listener = null }

        /** Another device in the same network can announce the same service. */
        private fun mine(host: String) = NetworkInterface.getNetworkInterfaces().asSequence().any { n -> n.inetAddresses.asSequence().any { it.hostAddress == host } }

        /** An old announcement names a port that nothing uses any more. */
        private fun taken(port: Int) = try { ServerSocket().use { it.bind(InetSocketAddress("127.0.0.1", port), 1) }; false } catch (_: Exception) { true }
    }
}

/** A self-signed certificate for the encrypted connection. ADB compares only its key. */
private object Der {
    private fun tag(t: Int, vararg parts: ByteArray): ByteArray {
        val body = parts.fold(ByteArray(0)) { a, b -> a + b }
        val n = body.size
        val head = when { n < 128 -> byteArrayOf(n.toByte()); n < 256 -> byteArrayOf(0x81.toByte(), n.toByte()); else -> byteArrayOf(0x82.toByte(), (n shr 8).toByte(), n.toByte()) }
        return byteArrayOf(t.toByte()) + head + body
    }

    fun certificate(publicKey: ByteArray, key: PrivateKey): ByteArray {
        val sha256rsa = tag(0x30, tag(0x06, byteArrayOf(0x2A, 0x86.toByte(), 0x48, 0x86.toByte(), 0xF7.toByte(), 0x0D, 0x01, 0x01, 0x0B)), tag(0x05))
        val name = tag(0x30, tag(0x31, tag(0x30, tag(0x06, byteArrayOf(0x55, 0x04, 0x03)), tag(0x0C, "Molt".toByteArray()))))
        val time = tag(0x30, tag(0x17, "250101000000Z".toByteArray()), tag(0x18, "20600101000000Z".toByteArray()))
        val body = tag(0x30, tag(0xA0, tag(0x02, byteArrayOf(2))), tag(0x02, BigInteger.valueOf(System.currentTimeMillis()).toByteArray()), sha256rsa, name, time, name, publicKey)
        val sign = Signature.getInstance("SHA256withRSA").run { initSign(key); update(body); sign() }
        return tag(0x30, body, sha256rsa, tag(0x03, byteArrayOf(0), sign))
    }
}
