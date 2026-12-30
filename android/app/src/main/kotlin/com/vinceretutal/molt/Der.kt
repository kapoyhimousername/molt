package com.vinceretutal.molt

import java.math.BigInteger
import java.security.PrivateKey
import java.security.Signature

/** A self-signed certificate for the encrypted connection. ADB compares only its key. */
object Der {
    private fun tag(t: Int, vararg parts: ByteArray): ByteArray {
        val body = parts.fold(ByteArray(0)) { a, b -> a + b }
        val n = body.size
        val head = when { n < 128 -> byteArrayOf(n.toByte()); n < 256 -> byteArrayOf(0x81.toByte(), n.toByte()); else -> byteArrayOf(0x82.toByte(), (n shr 8).toByte(), n.toByte()) }
        return byteArrayOf(t.toByte()) + head + body
    }

    /** A certificate that signs itself, with the key of Molt. Android has no public function for that, so the bytes are written here. */
    fun certificate(publicKey: ByteArray, key: PrivateKey): ByteArray {
        val sha256rsa = tag(0x30, tag(0x06, byteArrayOf(0x2A, 0x86.toByte(), 0x48, 0x86.toByte(), 0xF7.toByte(), 0x0D, 0x01, 0x01, 0x0B)), tag(0x05))
        val name = tag(0x30, tag(0x31, tag(0x30, tag(0x06, byteArrayOf(0x55, 0x04, 0x03)), tag(0x0C, "Molt".toByteArray()))))
        val time = tag(0x30, tag(0x17, "250101000000Z".toByteArray()), tag(0x18, "20600101000000Z".toByteArray()))
        val body = tag(0x30, tag(0xA0, tag(0x02, byteArrayOf(2))), tag(0x02, BigInteger.valueOf(System.currentTimeMillis()).toByteArray()), sha256rsa, name, time, name, publicKey)
        val sign = Signature.getInstance("SHA256withRSA").run { initSign(key); update(body); sign() }
        return tag(0x30, body, sha256rsa, tag(0x03, byteArrayOf(0), sign))
    }
}
