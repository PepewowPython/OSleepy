package io.github.pepewowpython.osleepy

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent

/** Recibe la alarma del temporizador y los botones de la notificación (+5 min, Cancelar). */
class SleepReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        when (intent.action) {
            SleepScheduler.ACTION_FIRE -> {
                val state = SleepScheduler.state(context) ?: return
                val now = System.currentTimeMillis()
                if (now + 2_000L < state.targetMs) {
                    SleepScheduler.rearm(context) // la alarma llegó antes de tiempo (p. ej. tras +5 min)
                    return
                }
                SleepActions.perform(context, state)
                SleepScheduler.complete(context, now)
            }
            SleepScheduler.ACTION_SNOOZE -> try {
                SleepScheduler.postpone(context)
            } catch (_: ScheduleException) {
                // Sin temporizador activo o se superarían las 24 h: no se hace nada.
            }
            SleepScheduler.ACTION_CANCEL -> SleepScheduler.cancel(context)
        }
    }
}
