package com.vinceretutal.molt

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import kotlin.math.cos
import kotlin.math.sin

class TouchTest {
    private val got = ArrayList<String>()
    private val touch = Touch(1000, 2000) { got.add(it) }.apply { wanted = setOf("hold", "up", "down", "left", "right", "circle", "tick", "z", "roof") }

    private fun put(slot: Int, x: Int, y: Int, new: Boolean = false) { touch.event(3, 0x2f, slot, 0); if (new) touch.event(3, 0x39, slot + 1, 0); touch.event(3, 0x35, x, 0); touch.event(3, 0x36, y, 0) }
    private fun lift(n: Int, now: Long) { for (i in 0 until n) { touch.event(3, 0x2f, i, now); touch.event(3, 0x39, -1, now) }; touch.event(0, 0, 0, now) }

    /** Draws a line with some fingers side by side. */
    private fun draw(fingers: Int, line: List<Pair<Double, Double>>, wide: Int = 100): Long {
        var now = 0L
        line.forEachIndexed { i, (x, y) -> for (f in 0 until fingers) put(f, x.toInt() + f * wide, y.toInt(), i == 0); touch.event(0, 0, 0, now); now += 12 }
        lift(fingers, now)
        return now
    }
    private fun line(x1: Double, y1: Double, x2: Double, y2: Double, n: Int = 20) = List(n) { x1 + (x2 - x1) * it / n to y1 + (y2 - y1) * it / n }

    @Test fun twoFingersThatRest() { put(0, 300, 900, true); put(1, 450, 900, true); touch.event(0, 0, 0, 0); for (t in 0..700L step 60) touch.frame(t); lift(2, 720); assertEquals(listOf("hold"), got) }
    /** Linux does not send a value that equals the last one of the slot. */
    @Test fun aHoldAtTheSamePlace() {
        put(0, 300, 900, true); put(1, 450, 900, true); touch.event(0, 0, 0, 0); for (t in 0..700L step 60) touch.frame(t); lift(2, 720)
        for (slot in 0..1) { touch.event(3, 0x2f, slot, 1000); touch.event(3, 0x39, slot + 7, 1000); touch.frame(1010) }
        touch.event(0, 0, 0, 1020); for (t in 1020..1700L step 60) touch.frame(t); lift(2, 1720)
        assertEquals(listOf("hold", "hold"), got)
    }
    /** The clock of the helper can look between two events of one packet. */
    @Test fun aLookIntoAnUnfinishedPacket() {
        draw(2, line(100.0, 1500.0, 600.0, 1500.0)); got.clear()
        touch.event(3, 0x2f, 0, 1000); touch.event(3, 0x39, 9, 1000); touch.frame(1010); put(0, 300, 900); touch.frame(1400); put(1, 450, 900, true); touch.event(0, 0, 0, 1420)
        for (t in 1420..2100L step 60) touch.frame(t); lift(2, 2120)
        assertEquals(listOf("hold"), got)
    }
    @Test fun oneFingerIsNothing() { draw(1, line(500.0, 1500.0, 500.0, 300.0)); assertEquals(emptyList<String>(), got) }
    @Test fun scrollingWithTwoFingersIsNothing() { draw(2, line(500.0, 1500.0, 500.0, 500.0)); assertEquals(emptyList<String>(), got) }
    @Test fun zoomIsNothing() {
        for (i in 0..40) { put(0, 500 - i * 8, 900, i == 0); put(1, 520 + i * 8, 900, i == 0); touch.event(0, 0, 0, i * 12L) }
        lift(2, 600); assertEquals(emptyList<String>(), got)
    }
    @Test fun aLateFingerIsNothing() { put(0, 300, 900, true); touch.event(0, 0, 0, 0); put(1, 450, 900, true); touch.event(0, 0, 0, 500); for (t in 500..1500L step 60) touch.frame(t); lift(2, 1500); assertEquals(emptyList<String>(), got) }
    @Test fun threeFingers() {
        draw(3, line(300.0, 1500.0, 300.0, 900.0)); draw(3, line(300.0, 500.0, 300.0, 1100.0)); draw(3, line(700.0, 500.0, 200.0, 500.0)); draw(3, line(100.0, 500.0, 600.0, 500.0))
        assertEquals(listOf("up", "down", "left", "right"), got)
    }
    @Test fun shapes() {
        for (turn in listOf(1, -1)) for (start in listOf(0.0, .6, 1.9, 4.0)) { draw(2, List(60) { val a = start + turn * it * 2 * Math.PI / 58; 500 + 250 * cos(a) to 1000 + 230 * sin(a) }); }
        assertEquals(List(8) { "circle" }, got); got.clear()
        draw(2, line(300.0, 1000.0, 420.0, 1150.0) + line(420.0, 1150.0, 700.0, 800.0)); assertEquals(listOf("tick"), got); got.clear()
        draw(2, line(300.0, 800.0, 700.0, 810.0) + line(700.0, 810.0, 310.0, 1200.0) + line(310.0, 1200.0, 690.0, 1190.0)); assertEquals(listOf("z"), got); got.clear()
        draw(2, line(300.0, 1200.0, 500.0, 850.0) + line(500.0, 850.0, 700.0, 1200.0)); assertEquals(listOf("roof"), got)
    }
    @Test fun aShortLineIsNoShape() { assertNull(Shapes.name(List(20) { .5f + it * .005f to .5f })) }
    @Test fun proof() { val k = "key".toByteArray(); assertEquals(Key.sign(k, "app1"), Key.sign(k, "app1")); assert(Key.sign(k, "app1") != Key.sign(k, "helper1")) }
}
