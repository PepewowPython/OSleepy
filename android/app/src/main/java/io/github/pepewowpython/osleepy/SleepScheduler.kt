package io.github.pepewowpython.osleepy

import android.app.AlarmManager
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.graphics.drawable.Icon
import android.os.Build
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter

data class SleepState(
    val targetMs: Long,
    val scheduledAtMs: Long,
    val pauseAudio: Boolean,
    val lockScreen: Boolean,
)

/**
 * Programa el temporizador con AlarmManager: funciona con la app cerrada y con el móvil
 * en reposo. La cuenta atrás se muestra en una notificación con cronómetro.
 */
object SleepScheduler {
    const val SNOOZE_MS = 5 * 60 * 1000L
    const val ACTION_FIRE = "io.github.pepewowpython.osleepy.FIRE"
    const val ACTION_SNOOZE = "io.github.pepewowpython.osleepy.SNOOZE"
    const val ACTION_CANCEL = "io.github.pepewowpython.osleepy.CANCEL"
    private const val PREFS = "osleepy_state"
    private const val CHANNEL_ID = "timer"
    private const val NOTIFICATION_ID = 1
    private const val DONE_NOTIFICATION_ID = 2
    private val TIME = DateTimeFormatter.ofPattern("HH:mm")

    private fun prefs(context: Context) = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    fun formatTime(ms: Long): String = TIME.format(Instant.ofEpochMilli(ms).atZone(ZoneId.systemDefault()))

    fun state(context: Context): SleepState? {
        val p = prefs(context)
        val target = p.getLong("target", 0L)
        if (target == 0L) return null
        return SleepState(target, p.getLong("scheduled_at", target), p.getBoolean("audio", true), p.getBoolean("screen", false))
    }

    fun schedule(context: Context, targetMs: Long, nowMs: Long, pauseAudio: Boolean, lockScreen: Boolean) {
        Schedule.checkDelay(targetMs - nowMs)
        prefs(context).edit()
            .putLong("target", targetMs)
            .putLong("scheduled_at", nowMs)
            .putBoolean("audio", pauseAudio)
            .putBoolean("screen", lockScreen)
            .remove("done_at")
            .apply()
        arm(context, targetMs)
        showNotification(context)
    }

    fun postpone(context: Context, nowMs: Long = System.currentTimeMillis()) {
        val current = state(context) ?: throw ScheduleException("not_active")
        val newTarget = maxOf(current.targetMs, nowMs) + SNOOZE_MS
        if (newTarget - nowMs > Schedule.MAX_DELAY_MS) throw ScheduleException("too_far")
        prefs(context).edit().putLong("target", newTarget).apply()
        arm(context, newTarget)
        showNotification(context)
    }

    fun cancel(context: Context) {
        context.getSystemService(AlarmManager::class.java)?.cancel(receiverIntent(context, ACTION_FIRE, 1))
        prefs(context).edit().remove("target").remove("scheduled_at").apply()
        context.getSystemService(NotificationManager::class.java)?.cancel(NOTIFICATION_ID)
    }

    /** Llamado por SleepReceiver tras ejecutar las acciones. */
    fun complete(context: Context, nowMs: Long) {
        cancel(context)
        prefs(context).edit().putLong("done_at", nowMs).apply()
        val localized = Lang.wrap(context)
        ensureChannel(context, localized)
        val notification = Notification.Builder(context, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_notification)
            .setContentTitle(localized.getString(R.string.notification_done_title))
            .setContentText(localized.getString(R.string.notification_done_text))
            .setContentIntent(openApp(context))
            .setAutoCancel(true)
            .build()
        context.getSystemService(NotificationManager::class.java)?.notify(DONE_NOTIFICATION_ID, notification)
    }

    /** Hora de la última vez que terminó el temporizador (y la borra). */
    fun takeDoneAt(context: Context): Long? {
        val p = prefs(context)
        val done = p.getLong("done_at", 0L)
        if (done == 0L) return null
        p.edit().remove("done_at").apply()
        return done
    }

    fun canScheduleExact(context: Context): Boolean =
        Build.VERSION.SDK_INT < Build.VERSION_CODES.S ||
            context.getSystemService(AlarmManager::class.java)?.canScheduleExactAlarms() == true

    fun rearm(context: Context) {
        state(context)?.let { arm(context, it.targetMs) }
    }

    private fun arm(context: Context, targetMs: Long) {
        val alarms = context.getSystemService(AlarmManager::class.java) ?: return
        val intent = receiverIntent(context, ACTION_FIRE, 1)
        if (canScheduleExact(context)) {
            alarms.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, targetMs, intent)
        } else {
            alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, targetMs, intent)
        }
    }

    private fun receiverIntent(context: Context, action: String, requestCode: Int): PendingIntent =
        PendingIntent.getBroadcast(
            context,
            requestCode,
            Intent(context, SleepReceiver::class.java).setAction(action),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT,
        )

    private fun openApp(context: Context): PendingIntent =
        PendingIntent.getActivity(
            context,
            0,
            Intent(context, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT,
        )

    private fun ensureChannel(context: Context, localized: Context) {
        val channel = NotificationChannel(
            CHANNEL_ID,
            localized.getString(R.string.notification_channel),
            NotificationManager.IMPORTANCE_LOW,
        )
        context.getSystemService(NotificationManager::class.java)?.createNotificationChannel(channel)
    }

    fun showNotification(context: Context) {
        val current = state(context) ?: return
        val localized = Lang.wrap(context)
        ensureChannel(context, localized)
        val noIcon: Icon? = null
        val notification = Notification.Builder(context, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_notification)
            .setContentTitle(localized.getString(R.string.app_name))
            .setContentText(localized.getString(R.string.notification_running, formatTime(current.targetMs)))
            .setWhen(current.targetMs)
            .setShowWhen(true)
            .setUsesChronometer(true)
            .setChronometerCountDown(true)
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setContentIntent(openApp(context))
            .addAction(
                Notification.Action.Builder(
                    noIcon,
                    localized.getString(R.string.button_snooze),
                    receiverIntent(context, ACTION_SNOOZE, 2),
                ).build()
            )
            .addAction(
                Notification.Action.Builder(
                    noIcon,
                    localized.getString(R.string.button_cancel),
                    receiverIntent(context, ACTION_CANCEL, 3),
                ).build()
            )
            .build()
        context.getSystemService(NotificationManager::class.java)?.notify(NOTIFICATION_ID, notification)
    }
}
