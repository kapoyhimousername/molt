package com.vinceretutal.molt

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.fail
import org.junit.Test
import java.io.DataInputStream
import java.net.InetAddress
import java.net.ServerSocket
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.KeyPairGenerator
import java.security.KeyStore
import java.security.cert.CertificateFactory
import java.security.cert.X509Certificate
import javax.net.ssl.KeyManagerFactory
import javax.net.ssl.SSLContext
import javax.net.ssl.SSLSocket
import kotlin.concurrent.thread

/** The client against a small ADB service that answers at once, so that the answer and the end of a command arrive together. */
class AdbTest {
    private val pair = KeyPairGenerator.getInstance("RSA").apply { initialize(2048) }.generateKeyPair()
    private val key = pair.private
    private val cert = CertificateFactory.getInstance("X.509").generateCertificate(Der.certificate(pair.public.encoded, key).inputStream()) as X509Certificate
    private val store = KeyStore.getInstance("PKCS12").apply { load(null, null); setKeyEntry("molt", key, CharArray(0), arrayOf(cert)) }

    private fun packet(command: String, a: Int, b: Int, data: ByteArray = ByteArray(0)): ByteArray {
        val c = ByteBuffer.wrap(command.toByteArray()).order(ByteOrder.LITTLE_ENDIAN).getInt()
        return ByteBuffer.allocate(24 + data.size).order(ByteOrder.LITTLE_ENDIAN).putInt(c).putInt(a).putInt(b).putInt(data.size).putInt(data.sumOf { it.toInt() and 0xFF }).putInt(c.inv()).put(data).array()
    }
    private class Got(val command: String, val a: Int, val b: Int, val data: ByteArray)
    private fun DataInputStream.packet(): Got { val h = ByteArray(24).also { readFully(it) }; val b = ByteBuffer.wrap(h).order(ByteOrder.LITTLE_ENDIAN); return Got(String(h, 0, 4), b.getInt(4), b.getInt(8), ByteArray(b.getInt(12)).also { readFully(it) }) }

    private fun service(answer: (String) -> ByteArray?): Int {
        val server = ServerSocket(0, 5, InetAddress.getByName("127.0.0.1"))
        thread(isDaemon = true) {
            val s = server.accept()
            val first = DataInputStream(s.getInputStream())
            assertEquals("CNXN", first.packet().command)
            s.getOutputStream().write(packet("STLS", 0x01000000, 0))
            assertEquals("STLS", first.packet().command)
            val keys = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm()).apply { init(store, CharArray(0)) }
            val tls = SSLContext.getInstance("TLSv1.3").apply { init(keys.keyManagers, null, null) }.socketFactory.createSocket(s, null, s.port, true) as SSLSocket
            tls.useClientMode = false
            val from = DataInputStream(tls.inputStream); val to = tls.outputStream
            to.write(packet("CNXN", 0x01000001, 65536, "device::".toByteArray()))
            while (true) {
                val p = runCatching { from.packet() }.getOrNull() ?: break
                if (p.command != "OPEN") continue
                val said = answer(String(p.data).trimEnd('\u0000'))
                to.write(if (said == null) packet("CLSE", 0, p.a) else packet("OKAY", 9, p.a) + (if (said.isEmpty()) said else packet("WRTE", 9, p.a, said)) + packet("CLSE", 9, p.a))
                to.flush()
            }
        }
        return server.localPort
    }

    @Test(timeout = 60000) fun theEndArrivesWithTheAnswer() {
        val big = ByteArray(200_000) { it.toByte() }
        val adb = Adb.connect("127.0.0.1", service { if (it == "none") null else if (it == "empty") ByteArray(0) else big }, key, cert)
        repeat(300) { val s = adb.open("shell"); assertArrayEquals(big, s.read()); assertNull(s.read()); assertNull(s.read()) }
        assertNull(adb.open("empty").read())
        try { adb.open("none"); fail() } catch (e: java.io.IOException) { assertEquals("The device refused the command", e.message) }
        adb.close()
        try { adb.open("shell"); fail() } catch (_: java.io.IOException) { }
    }
}
