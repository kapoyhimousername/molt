package com.vinceretutal.molt

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** The message about Circle to Search names the cause. Version 2.0.0 blamed a missing Google app in every case, also when the app was there. */
class CircleTest {
    @Test fun nothingToSayWhenItOpened() = assertEquals("", Circle.why("ok", there = true, taken = true))

    @Test fun onlyAMissingAppIsCalledMissing() {
        val said = "needs the Google app"
        assertTrue(said in Circle.why("no service", there = false, taken = false))
        for (answer in listOf("no service", "off", "java.lang.SecurityException: no")) for (taken in listOf(true, false)) assertTrue(said !in Circle.why(answer, there = true, taken = taken))
    }

    @Test fun eachCauseHasItsOwnText() {
        val all = listOf(Circle.why("no service", true, true), Circle.why("no service", true, false), Circle.why("off", true, true), Circle.why("java.lang.SecurityException: no\nat x", true, true))
        assertEquals(4, all.toSet().size)
        assertTrue(all.last().endsWith("SecurityException: no"))
        assertTrue(all.all { it.length <= 100 })            // Android cuts a toast after two lines
    }
}
