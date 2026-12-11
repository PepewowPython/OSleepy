package io.github.pepewowpython.osleepy

import org.junit.Assert.assertEquals
import org.junit.Assert.fail
import org.junit.Test
import java.time.ZoneId
import java.time.ZonedDateTime

class ScheduleTest {
    private val now = ZonedDateTime.of(2026, 1, 10, 20, 0, 0, 0, ZoneId.of("UTC"))

    private fun assertCode(code: String, block: () -> Unit) {
        try {
            block()
            fail("se esperaba $code")
        } catch (e: ScheduleException) {
            assertEquals(code, e.code)
        }
    }

    @Test
    fun durations() {
        assertEquals(90 * 60_000L, Schedule.parseDuration("90"))
        assertEquals(45 * 60_000L, Schedule.parseDuration("45m"))
        assertEquals(3_600_000L, Schedule.parseDuration("1h"))
        assertEquals(90 * 60_000L, Schedule.parseDuration("1h30m"))
        assertEquals(90 * 60_000L, Schedule.parseDuration("1h 30m"))
        assertEquals(2 * 3_600_000L, Schedule.parseDuration("2H"))
    }

    @Test
    fun invalidDurations() {
        for (text in listOf("", " ", "h", "abc", "1.5h", "-5", "10s", "99999")) {
            assertCode("bad_duration") { Schedule.parseDuration(text) }
        }
        assertCode("too_soon") { Schedule.parseDuration("0") }
        assertCode("too_far") { Schedule.parseDuration("25h") }
    }

    @Test
    fun clock() {
        assertEquals(now.withHour(23).withMinute(30), Schedule.parseClock("23:30", now))
        assertEquals(now.plusDays(1).withHour(8), Schedule.parseClock("08:00", now))
        assertEquals(now.plusDays(1), Schedule.parseClock("20:00", now))
        assertCode("bad_clock") { Schedule.parseClock("7pm", now) }
        assertCode("clock_range") { Schedule.parseClock("24:00", now) }
    }

    @Test
    fun format() {
        assertEquals("01:02:03", Schedule.formatRemaining(3_723_000L))
        assertEquals("00:00:00", Schedule.formatRemaining(-5L))
    }
}
