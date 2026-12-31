package com.vinceretutal.molt

import kotlin.math.abs
import kotlin.math.hypot

/**
 * Recognizes a hold, a swipe and a drawn shape in the raw events of the touch screen.
 * One finger always belongs to the app on the screen, so every gesture needs two or three fingers.
 */
class Touch(private val maxX: Int, private val maxY: Int, private val found: (String) -> Unit) {
    /** The way of one finger. */
    private class Finger(var x: Int = -1, var y: Int = -1, var x0: Int = -1, var y0: Int = -1, var down: Boolean = false, var id: Int = -1)

    private val fingers = Array(16) { Finger() }
    private var slot = 0
    private var began = 0L
    private var most = 0
    private var over = false          // a gesture was found, or this touch cannot become one
    private var still = true
    private val path = ArrayList<Pair<Float, Float>>()
    @Volatile var wanted: Set<String> = emptySet()

    /**
     * One event of Linux: type, code and value, with its time in milliseconds.
     *
     * Linux leaves out a value that equals the last one of the same slot. A finger that lands on the column or the row of the finger before it
     * therefore comes without that value, so the old one has to stay. Molt forgot it until 2.0.1 and did not see the finger (emulator, 2027-01-01).
     * A finger counts from the end of its packet on, because its place is known only then.
     */
    @Synchronized
    fun event(type: Int, code: Int, value: Int, now: Long) {
        if (type == 3) when (code) {
            0x2f -> slot = value.coerceIn(0, 15)
            0x39 -> fingers[slot].id = value
            0x35 -> fingers[slot].x = value
            0x36 -> fingers[slot].y = value
        } else if (type == 0 && code == 0) {
            for (f in fingers) if (f.down != f.id >= 0) { f.down = f.id >= 0; f.x0 = f.x; f.y0 = f.y }
            frame(now)
        }
    }

    /** Called every few milliseconds too, because a finger that rests sends no events. */
    @Synchronized
    fun frame(now: Long) {
        val on = fingers.filter { it.down && it.x >= 0 && it.y >= 0 }
        if (on.isEmpty()) {
            if (most == 2 && !over && path.size > 8) Shapes.name(path)?.takeIf { it in wanted }?.let(found)
            most = 0; over = false; still = true; path.clear()
            return
        }
        if (most == 0) began = now
        if (on.size > most) {
            if (now - began > 350) over = true      // a finger that joins late is normal use of an app
            most = on.size
            path.clear()
            on.forEach { it.x0 = it.x; it.y0 = it.y }
        }
        if (over || on.size < 2 || on.size < most) return
        val moved = on.maxOf { hypot((it.x - it.x0) / maxX.toFloat(), (it.y - it.y0) / maxY.toFloat()) }
        if (moved > .03f) still = false
        if (on.size == 2) {
            val a = on[0]; val b = on[1]
            val apart0 = hypot((a.x0 - b.x0).toFloat(), (a.y0 - b.y0).toFloat()); val apart = hypot((a.x - b.x).toFloat(), (a.y - b.y).toFloat())
            if (abs(apart - apart0) > maxX * .14f) { over = true; return }      // two fingers that spread are a zoom
            path.add((a.x + b.x) / 2f / maxX to (a.y + b.y) / 2f / maxX)
            if (still && now - began > 550 && "hold" in wanted) { over = true; found("hold") }
        } else if (on.size == 3) {
            val dx = on.map { (it.x - it.x0) / maxX.toFloat() }; val dy = on.map { (it.y - it.y0) / maxY.toFloat() }
            val name = when { dy.all { it < -.12f } -> "up"; dy.all { it > .12f } -> "down"; dx.all { it < -.18f } -> "left"; dx.all { it > .18f } -> "right"; else -> return }
            over = true
            if (name in wanted) found(name)
        } else over = true
    }
}

/** Compares a line with a few shapes. Both are cut into the same number of points, moved to the middle and brought to the same size. */
object Shapes {
    private const val N = 48
    private fun line(vararg p: Double) = List(p.size / 2) { p[2 * it].toFloat() to p[2 * it + 1].toFloat() }
    private val circle = List(33) { val a = it * Math.PI / 16; Math.sin(a).toFloat() to -Math.cos(a).toFloat() }
    private val known: List<Pair<String, List<Pair<Float, Float>>>> = buildList {
        for (turn in 0 until 16) { val c = circle.dropLast(1); val from = c.drop(turn * 2) + c.take(turn * 2); add("circle" to from + from.first()); add("circle" to (from + from.first()).reversed()) }
        add("tick" to line(.0, .55, .35, .95, 1.0, .0)); add("tick" to line(.0, .4, .3, .8, 1.0, .0)); add("z" to line(.0, .0, 1.0, .0, .0, 1.0, 1.0, 1.0)); add("roof" to line(.0, 1.0, .5, .0, 1.0, 1.0))
    }.map { it.first to even(it.second) }

    fun name(drawn: List<Pair<Float, Float>>): String? {
        val length = drawn.zipWithNext { a, b -> hypot(a.first - b.first, a.second - b.second) }.sum()
        if (length < .45f) return null
        val d = even(drawn)
        val (name, far) = known.map { (n, k) -> n to d.zip(k) { a, b -> hypot(a.first - b.first, a.second - b.second) }.average() }.minBy { it.second }
        return name.takeIf { far < .17 }
    }

    /** Points at the same distance from each other, in a box of size 1 around the middle. */
    private fun even(p: List<Pair<Float, Float>>): List<Pair<Float, Float>> {
        val step = p.zipWithNext { a, b -> hypot(a.first - b.first, a.second - b.second) }.sum() / (N - 1)
        val out = arrayListOf(p[0])
        var last = p[0]; var have = 0f; var i = 1
        while (i < p.size && out.size < N && step > 0) {
            val d = hypot(p[i].first - last.first, p[i].second - last.second)
            if (have + d >= step) { val t = (step - have) / d; last = last.first + t * (p[i].first - last.first) to last.second + t * (p[i].second - last.second); out.add(last); have = 0f } else { have += d; last = p[i]; i++ }
        }
        while (out.size < N) out.add(p.last())
        val x = out.map { it.first }; val y = out.map { it.second }
        val size = maxOf(x.max() - x.min(), y.max() - y.min()).coerceAtLeast(1e-4f); val mx = x.average().toFloat(); val my = y.average().toFloat()
        return out.map { (it.first - mx) / size to (it.second - my) / size }
    }
}
