package io.github.pepewowpython.osleepy

import android.app.admin.DevicePolicyManager
import android.content.ComponentName
import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.view.KeyEvent

/**
 * Las únicas acciones que OSleepy realiza en el móvil al terminar el temporizador:
 * pausar el audio y apagar (bloquear) la pantalla. Android no permite a una app normal
 * apagar ni suspender el teléfono.
 */
object SleepActions {

    fun perform(context: Context, state: SleepState) {
        if (state.pauseAudio) pauseAudio(context)
        if (state.lockScreen) lockScreen(context)
    }

    private fun pauseAudio(context: Context) {
        val audio = context.getSystemService(AudioManager::class.java) ?: return
        // 1) Tecla multimedia «pausa» para el reproductor activo.
        audio.dispatchMediaKeyEvent(KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_MEDIA_PAUSE))
        audio.dispatchMediaKeyEvent(KeyEvent(KeyEvent.ACTION_UP, KeyEvent.KEYCODE_MEDIA_PAUSE))
        // 2) Pedir el foco de audio: las apps que respetan las normas de Android se pausan.
        val request = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN)
            .setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC)
                    .build()
            )
            .build()
        audio.requestAudioFocus(request)
    }

    fun adminComponent(context: Context) = ComponentName(context, AdminReceiver::class.java)

    fun isAdminActive(context: Context): Boolean =
        context.getSystemService(DevicePolicyManager::class.java)?.isAdminActive(adminComponent(context)) == true

    fun removeAdmin(context: Context) {
        if (isAdminActive(context)) {
            context.getSystemService(DevicePolicyManager::class.java)?.removeActiveAdmin(adminComponent(context))
        }
    }

    private fun lockScreen(context: Context) {
        if (isAdminActive(context)) {
            context.getSystemService(DevicePolicyManager::class.java)?.lockNow()
        }
    }
}
