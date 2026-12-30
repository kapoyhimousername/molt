package com.vinceretutal.molt

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ClockTest {
    @Test fun overMidnight() { assertTrue(Clock.inside("22:30-07:00", 23 * 60)); assertTrue(Clock.inside("22:30-07:00", 0)); assertFalse(Clock.inside("22:30-07:00", 7 * 60)); assertTrue(Clock.inside("09:00-10:00", 9 * 60)); assertFalse(Clock.inside("09:00-10:00", 600)) }
    @Test fun nextChange() { assertEquals(30, Clock.next("22:30-07:00", 22 * 60)); assertEquals(60, Clock.next("22:30-07:00", 6 * 60)); assertEquals(1, Clock.next("22:30-07:00", 22 * 60 + 30)) }
    @Test fun wrongTimes() { for (t in listOf("", "22:30", "25:00-01:00", "22:30-22:30", "a-b")) assertFalse(t, Clock.valid(t)); assertNull(Clock.next("x", 1)) }
    @Test fun commandsHoldOnlyKnownValues() { assertNull(Actions.command("sound", "x; reboot")); assertNull(Actions.command("rate", "60; reboot")); assertNull(Actions.command("press", "3; reboot")); assertEquals("svc wifi disable", Actions.command("wifi", "off")) }
    @Test fun theOldValue() {
        val device = mapOf("settings get global mode_ringer" to "1", "settings get global zen_mode" to "0", "cmd uimode night" to "Night mode: auto", "settings get system peak_refresh_rate" to "null", "settings get system min_refresh_rate" to "60.0")
        assertEquals("cmd audio set-ringer-mode VIBRATE", Actions.present("sound", device::get)); assertEquals("cmd notification set_dnd off", Actions.present("dnd", device::get)); assertEquals("cmd uimode night auto", Actions.present("dark", device::get))
        assertEquals("settings delete system peak_refresh_rate; settings put system min_refresh_rate 60.0", Actions.present("rate", device::get))
    }
}
