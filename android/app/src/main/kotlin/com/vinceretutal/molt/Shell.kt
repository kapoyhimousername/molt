package com.vinceretutal.molt

import android.content.Context
import android.net.nsd.NsdManager
import android.net.nsd.NsdServiceInfo
import android.os.Build
import android.provider.Settings
import android.util.Log
import io.github.muntashirakon.adb.AbsAdbConnectionManager
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.IOException
import java.net.InetSocketAddress
import java.net.NetworkInterface
import java.net.ServerSocket
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.KeyFactory
import java.security.KeyPairGenerator
import java.security.PrivateKey
import java.security.cert.Certificate
import java.security.cert.CertificateFactory
import java.security.cert.X509Certificate
import java.security.spec.PKCS8EncodedKeySpec
import java.util.concurrent.CountDownLatch
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread

/** The connection of the app to the ADB service of its own device, over Wireless debugging. */
class Shell(private val context: Context) {
    private val key: PrivateKey
    private val cert: X509Certificate
    @Volatile private var adb: Adb? = null
    val isConnected get() = adb?.open == true

    init {
        val keyFile = File(context.noBackupFilesDir, "adb.key")
        val certFile = File(context.noBackupFilesDir, "adb.cer")
        if (!keyFile.exists() || !certFile.exists()) {
            val pair = KeyPairGenerator.getInstance("RSA").apply { initialize(2048) }.generateKeyPair()
            certFile.writeBytes(Der.certificate(pair.public.encoded, pair.private))
            keyFile.writeBytes(pair.private.encoded)
        }
        key = KeyFactory.getInstance("RSA").generatePrivate(PKCS8EncodedKeySpec(keyFile.readBytes()))
        cert = certFile.inputStream().use { CertificateFactory.getInstance("X.509").generateCertificate(it) as X509Certificate }
    }

    /** The exchange of the six digits needs one function of Android's own TLS library, and libadb-android knows it. */
    private val pairing = object : AbsAdbConnectionManager() {
        init { api = Build.VERSION.SDK_INT }
        override fun getPrivateKey() = key
        override fun getCertificate(): Certificate = cert
        override fun getDeviceName() = "Molt"
    }

    /** Sends the six digits. Android then knows the certificate of Molt until the user revokes it. */
    fun pair(host: String, port: Int, code: String) = pairing.pair(host, port, code)

    /** Connects when Wireless debugging is on, and turns it on first when the app may do that. */
    @Synchronized
    fun reconnect(): Boolean {
        if (isConnected) return true
        if (!debugging()) {
            if (!allowWifiDebugging()) return false
        }
        // The port changes with every start of the service.
        Finder(context, "_adb-tls-connect._tcp").first(5000)?.let { if (dial(it.first, it.second)) return true }
        // Android 12 sometimes forgets to announce the port. Then the few ports that something uses are tried.
        return used().any { dial("127.0.0.1", it) }
    }

    /** Tries one port. A port of another program answers wrong or not at all, and that is no error. */
    private fun dial(host: String, port: Int): Boolean = try {
        adb = Adb.connect(host, port, key, cert)
        true
    } catch (e: Exception) {
        Log.w("Molt", "connect to $port: ${e.message}")
        false
    }

    /** Ports of this device that a program listens on, in the range that Android uses for Wireless debugging. */
    fun used(): List<Int> = (30000..60999).filter { Finder.taken(it) }.also { Log.i("Molt", "${it.size} ports in use") }

    /** Whether Wireless debugging is on. */
    fun debugging() = Settings.Global.getInt(context.contentResolver, "adb_wifi_enabled", 0) == 1

    /** Needs the permission WRITE_SECURE_SETTINGS, which the setup grants over ADB. */
    fun allowWifiDebugging(): Boolean = try {
        Settings.Global.putInt(context.contentResolver, "adb_wifi_enabled", 1)
        Thread.sleep(900)
        debugging()
    } catch (_: SecurityException) {
        false
    }

    /** What a command answered. */
    class Result(val code: Int, val out: ByteArray, val err: ByteArray)

    /** One command. The code is -1 when the connection is lost and -2 when the time is over. */
    fun exec(command: String, millis: Int): Result {
        val stream = try { open(command) } catch (e: Exception) {
            Log.w("Molt", "exec", e)
            return Result(-1, ByteArray(0), (e.message ?: e.javaClass.simpleName).toByteArray())
        }
        val whole = stream.whole(millis.toLong())
        stream.close()
        return whole
    }

    /** A command that keeps running. shell,v2 separates output, errors and the exit code. */
    fun open(command: String) = Running((adb ?: throw IOException("Not connected")).open("shell,v2,raw:$command"))

    /** The answer of the shell service: packets with a number (1 output, 2 errors, 3 exit code), a length and the data. */
    class Running(private val stream: Adb.Stream) {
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
                    runCatching { stream.write(byteArrayOf(4, 0, 0, 0, 0)) }   // no input follows, so that no command waits for it
                    var have = ByteArray(0)
                    while (exit < 0) {
                        have += stream.read() ?: break
                        var at = 0
                        while (have.size - at >= 5) {
                            val size = ByteBuffer.wrap(have, at + 1, 4).order(ByteOrder.LITTLE_ENDIAN).getInt()
                            if (have.size - at - 5 < size) break
                            when (val id = have[at].toInt()) {
                                1, 2 -> take(id - 1, have.copyOfRange(at + 5, at + 5 + size))
                                3 -> exit = have[at + 5].toInt() and 0xFF
                            }
                            at += 5 + size
                        }
                        have = have.copyOfRange(at, have.size)
                    }
                } catch (e: Exception) {
                    why = "${e.javaClass.simpleName} ${e.message}"
                }
                for (i in 0..1) { if (rest[i].size() > 0) lines[i].offer(rest[i].toByteArray()); lines[i].offer(END) }
                ended.countDown()
            }
        }

        /** Collects the data and cuts it into lines. While somebody reads line by line, the whole text is not kept, because logcat never ends. */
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

        /** Waits for the end of the command. */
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

        /** The first port that is announced, or null after this time. */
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
        companion object { fun taken(port: Int) = try { ServerSocket().use { it.bind(InetSocketAddress("127.0.0.1", port), 1) }; false } catch (_: Exception) { true } }
    }
}
