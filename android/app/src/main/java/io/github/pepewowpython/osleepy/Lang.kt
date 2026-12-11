package io.github.pepewowpython.osleepy

import android.content.Context
import android.content.res.Configuration
import android.content.res.Resources
import java.util.Locale

/** Idioma de la app: el del sistema, o el elegido con ES · EN (se guarda en el móvil). */
object Lang {
    private const val PREFS = "osleepy_settings"
    private const val KEY = "lang"
    val SUPPORTED = listOf("es", "en")

    private fun saved(context: Context): String? =
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(KEY, null)
            ?.takeIf { it in SUPPORTED }

    fun effective(context: Context): String {
        saved(context)?.let { return it }
        val system = Resources.getSystem().configuration.locales[0].language
        return if (system == "es") "es" else "en"
    }

    fun set(context: Context, lang: String) {
        require(lang in SUPPORTED)
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putString(KEY, lang).apply()
    }

    fun wrap(base: Context): Context {
        val lang = saved(base) ?: return base
        val config = Configuration(base.resources.configuration)
        config.setLocale(Locale.forLanguageTag(lang))
        return base.createConfigurationContext(config)
    }
}
