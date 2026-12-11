package io.github.pepewowpython.osleepy

import java.time.ZonedDateTime

/** Error de programación. `code` coincide con las claves de error de la app de escritorio. */
class ScheduleException(val code: String) : Exception(code)

/** Lógica pura del temporizador (misma que osleepy/core.py en escritorio). */
object Schedule {
    const val MIN_DELAY_MS = 10_000L
    const val MAX_DELAY_MS = 24 * 60 * 60 * 1000L

    // "90" (minutos), "45m", "1h", "1h30m", "1h 30m"
    private val DURATION = Regex("""^\s*(?:(\d{1,2})\s*h\s*)?(?:(\d{1,4})\s*m?)?\s*$""", RegexOption.IGNORE_CASE)
    // "HH:MM" en 24 horas
    private val CLOCK = Regex("""^\s*(\d{1,2}):(\d{2})\s*$""")

    fun checkDelay(delayMs: Long) {
        if (delayMs < MIN_DELAY_MS) throw ScheduleException("too_soon")
        if (delayMs > MAX_DELAY_MS) throw ScheduleException("too_far")
    }

    fun parseDuration(text: String): Long {
        val match = DURATION.matchEntire(text) ?: throw ScheduleException("bad_duration")
        val hours = match.groupValues[1]
        val minutes = match.groupValues[2]
        if (hours.isEmpty() && minutes.isEmpty()) throw ScheduleException("bad_duration")
        val delay = (hours.toLongOrNull() ?: 0L) * 3_600_000L + (minutes.toLongOrNull() ?: 0L) * 60_000L
        checkDelay(delay)
        return delay
    }

    fun parseClock(text: String, now: ZonedDateTime): ZonedDateTime {
        val match = CLOCK.matchEntire(text) ?: throw ScheduleException("bad_clock")
        val hour = match.groupValues[1].toInt()
        val minute = match.groupValues[2].toInt()
        if (hour > 23 || minute > 59) throw ScheduleException("clock_range")
        var target = now.withHour(hour).withMinute(minute).withSecond(0).withNano(0)
        if (!target.isAfter(now)) target = target.plusDays(1)
        return target
    }

    fun formatRemaining(ms: Long): String {
        val total = maxOf(ms, 0L) / 1000L
        return "%02d:%02d:%02d".format(total / 3600, (total % 3600) / 60, total % 60)
    }
}
