package io.github.pepewowpython.osleepy

import android.Manifest
import android.app.Activity
import android.app.admin.DevicePolicyManager
import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.ColorStateList
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.view.View
import android.view.inputmethod.EditorInfo
import android.view.inputmethod.InputMethodManager
import android.widget.EditText
import android.widget.ImageView
import android.widget.ProgressBar
import android.widget.Switch
import android.widget.TextView
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.ZonedDateTime

class MainActivity : Activity() {

    private lateinit var cat: ImageView
    private lateinit var zzz: TextView
    private lateinit var setup: View
    private lateinit var running: View
    private lateinit var switchAudio: Switch
    private lateinit var switchScreen: Switch
    private lateinit var modeDuration: TextView
    private lateinit var modeClock: TextView
    private lateinit var entry: EditText
    private lateinit var hint: TextView
    private lateinit var notice: TextView
    private lateinit var countdown: TextView
    private lateinit var progress: ProgressBar
    private lateinit var info: TextView
    private lateinit var exactAlarmNotice: TextView
    private lateinit var updateLink: TextView
    private lateinit var updateBanner: TextView

    private var mode = MODE_DURATION
    private val values = mutableMapOf(MODE_DURATION to "30m", MODE_CLOCK to "23:00")
    private var ignoreSwitch = false
    private var checking = false
    private var update: UpdateChecker.Update? = null

    private val handler = Handler(Looper.getMainLooper())
    private val ticker = object : Runnable {
        override fun run() {
            refresh()
            handler.postDelayed(this, 500L)
        }
    }

    override fun attachBaseContext(newBase: Context) {
        super.attachBaseContext(Lang.wrap(newBase))
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        cat = findViewById(R.id.cat)
        zzz = findViewById(R.id.zzz)
        setup = findViewById(R.id.setup)
        running = findViewById(R.id.running)
        switchAudio = findViewById(R.id.switch_audio)
        switchScreen = findViewById(R.id.switch_screen)
        modeDuration = findViewById(R.id.mode_duration)
        modeClock = findViewById(R.id.mode_clock)
        entry = findViewById(R.id.entry)
        hint = findViewById(R.id.hint)
        notice = findViewById(R.id.notice)
        countdown = findViewById(R.id.countdown)
        progress = findViewById(R.id.progress)
        info = findViewById(R.id.info)
        exactAlarmNotice = findViewById(R.id.exact_alarm_notice)
        updateLink = findViewById(R.id.update_link)
        updateBanner = findViewById(R.id.update_banner)

        savedInstanceState?.let {
            mode = it.getString(KEY_MODE, MODE_DURATION) ?: MODE_DURATION
            values[MODE_DURATION] = it.getString(KEY_DURATION, values[MODE_DURATION]) ?: "30m"
            values[MODE_CLOCK] = it.getString(KEY_CLOCK, values[MODE_CLOCK]) ?: "23:00"
        }

        val settings = getSharedPreferences(PREFS_OPTIONS, MODE_PRIVATE)
        switchAudio.isChecked = settings.getBoolean(KEY_AUDIO, true)
        switchScreen.isChecked = settings.getBoolean(KEY_SCREEN, false)
        switchAudio.setOnCheckedChangeListener { _, checked ->
            settings.edit().putBoolean(KEY_AUDIO, checked).apply()
        }
        switchScreen.setOnCheckedChangeListener { _, checked ->
            if (!ignoreSwitch) onScreenSwitch(checked)
        }

        modeDuration.setOnClickListener { setMode(MODE_DURATION) }
        modeClock.setOnClickListener { setMode(MODE_CLOCK) }
        listOf(
            R.id.preset_15m to "15m",
            R.id.preset_30m to "30m",
            R.id.preset_1h to "1h",
            R.id.preset_2h to "2h",
        ).forEach { (id, value) ->
            findViewById<TextView>(id).setOnClickListener {
                setMode(MODE_DURATION)
                entry.setText(value)
                entry.setSelection(value.length)
            }
        }

        findViewById<View>(R.id.schedule_btn).setOnClickListener { schedule() }
        entry.setOnEditorActionListener { _, actionId, _ ->
            if (actionId == EditorInfo.IME_ACTION_DONE) {
                schedule()
                true
            } else {
                false
            }
        }
        findViewById<View>(R.id.snooze_btn).setOnClickListener {
            try {
                SleepScheduler.postpone(this)
            } catch (e: ScheduleException) {
                showNotice(errorText(e.code), R.color.warn)
            }
            refresh()
        }
        findViewById<View>(R.id.cancel_btn).setOnClickListener {
            SleepScheduler.cancel(this)
            showNotice(getString(R.string.notice_cancelled), R.color.muted)
            refresh()
        }

        findViewById<TextView>(R.id.lang_es).setOnClickListener { changeLanguage("es") }
        findViewById<TextView>(R.id.lang_en).setOnClickListener { changeLanguage("en") }
        paintLanguage()

        exactAlarmNotice.setOnClickListener { openExactAlarmSettings() }
        updateLink.setOnClickListener { checkUpdates(manual = true) }
        updateBanner.setOnClickListener { openUpdate() }
        findViewById<TextView>(R.id.footer_version).text = "v${BuildConfig.VERSION_NAME} · "

        paintMode()
        if (savedInstanceState == null) checkUpdates(manual = false)
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        values[mode] = entry.text.toString()
        outState.putString(KEY_MODE, mode)
        outState.putString(KEY_DURATION, values[MODE_DURATION])
        outState.putString(KEY_CLOCK, values[MODE_CLOCK])
    }

    override fun onResume() {
        super.onResume()
        // Si el usuario no concedió el permiso de pantalla, desmarcar la opción.
        if (switchScreen.isChecked && !SleepActions.isAdminActive(this)) {
            setScreenSwitch(false)
        }
        exactAlarmNotice.visibility = if (SleepScheduler.canScheduleExact(this)) View.GONE else View.VISIBLE
        SleepScheduler.takeDoneAt(this)?.let {
            showNotice(getString(R.string.notice_done, SleepScheduler.formatTime(it)), R.color.muted)
        }
        handler.post(ticker)
    }

    override fun onPause() {
        handler.removeCallbacks(ticker)
        super.onPause()
    }

    // --- programación --------------------------------------------------------

    private fun schedule() {
        values[mode] = entry.text.toString()
        val pauseAudio = switchAudio.isChecked
        val lockScreen = switchScreen.isChecked && SleepActions.isAdminActive(this)
        if (!pauseAudio && !lockScreen) {
            showNotice(getString(R.string.notice_nothing_selected), R.color.warn)
            return
        }
        val now = ZonedDateTime.now()
        val nowMs = now.toInstant().toEpochMilli()
        try {
            val targetMs = if (mode == MODE_DURATION) {
                nowMs + Schedule.parseDuration(values[MODE_DURATION] ?: "")
            } else {
                Schedule.parseClock(values[MODE_CLOCK] ?: "", now).toInstant().toEpochMilli()
            }
            SleepScheduler.schedule(this, targetMs, nowMs, pauseAudio, lockScreen)
        } catch (e: ScheduleException) {
            showNotice(errorText(e.code), R.color.warn)
            return
        }
        showNotice("", R.color.warn)
        hideKeyboard()
        requestNotificationPermission()
        refresh()
    }

    private fun refresh() {
        val state = SleepScheduler.state(this)
        if (state == null) {
            setup.visibility = View.VISIBLE
            running.visibility = View.GONE
            cat.setImageResource(R.drawable.cat_awake)
            zzz.visibility = View.GONE
            return
        }
        setup.visibility = View.GONE
        running.visibility = View.VISIBLE
        cat.setImageResource(R.drawable.cat_asleep)
        zzz.visibility = View.VISIBLE

        val now = System.currentTimeMillis()
        val remaining = maxOf(0L, state.targetMs - now)
        val warning = remaining <= WARNING_MS
        val color = getColor(if (warning) R.color.warn else R.color.accent)
        countdown.text = Schedule.formatRemaining(remaining)
        countdown.setTextColor(getColor(if (warning) R.color.warn else R.color.fg))
        val total = maxOf(1L, state.targetMs - state.scheduledAtMs)
        progress.progress = ((remaining.toDouble() / total) * 1000).toInt().coerceIn(0, 1000)
        progress.progressTintList = ColorStateList.valueOf(color)
        info.setTextColor(getColor(if (warning) R.color.warn else R.color.muted))
        info.text = if (warning) {
            getString(R.string.warn_soon)
        } else {
            val time = SleepScheduler.formatTime(state.targetMs)
            val targetDay = Instant.ofEpochMilli(state.targetMs).atZone(ZoneId.systemDefault()).toLocalDate()
            val shown = if (targetDay != LocalDate.now()) getString(R.string.info_tomorrow, time) else time
            getString(R.string.info_at, shown)
        }
    }

    private fun setMode(newMode: String) {
        if (newMode == mode) return
        values[mode] = entry.text.toString()
        mode = newMode
        paintMode()
        showNotice("", R.color.warn)
    }

    private fun paintMode() {
        paintSegment(modeDuration, mode == MODE_DURATION)
        paintSegment(modeClock, mode == MODE_CLOCK)
        val value = values[mode] ?: ""
        entry.setText(value)
        entry.setSelection(value.length)
        hint.setText(if (mode == MODE_DURATION) R.string.hint_duration else R.string.hint_clock)
    }

    private fun paintSegment(view: TextView, active: Boolean) {
        view.setTextColor(getColor(if (active) R.color.fg else R.color.muted))
        view.setBackgroundResource(if (active) R.drawable.segment_selected else 0)
    }

    // --- pantalla (administrador de dispositivo) -----------------------------

    private fun onScreenSwitch(checked: Boolean) {
        getSharedPreferences(PREFS_OPTIONS, MODE_PRIVATE).edit().putBoolean(KEY_SCREEN, checked).apply()
        if (checked && !SleepActions.isAdminActive(this)) {
            val intent = Intent(DevicePolicyManager.ACTION_ADD_DEVICE_ADMIN)
                .putExtra(DevicePolicyManager.EXTRA_DEVICE_ADMIN, SleepActions.adminComponent(this))
                .putExtra(DevicePolicyManager.EXTRA_ADD_EXPLANATION, getString(R.string.admin_explanation))
            startActivity(intent)
        } else if (!checked) {
            // Al desactivar la opción se retira el permiso: así la app se desinstala sin pasos extra.
            SleepActions.removeAdmin(this)
        }
    }

    private fun setScreenSwitch(checked: Boolean) {
        ignoreSwitch = true
        switchScreen.isChecked = checked
        ignoreSwitch = false
        getSharedPreferences(PREFS_OPTIONS, MODE_PRIVATE).edit().putBoolean(KEY_SCREEN, checked).apply()
    }

    // --- idioma ----------------------------------------------------------------

    private fun changeLanguage(lang: String) {
        if (lang == Lang.effective(this)) return
        values[mode] = entry.text.toString()
        Lang.set(this, lang)
        SleepScheduler.showNotification(this)
        recreate()
    }

    private fun paintLanguage() {
        val lang = Lang.effective(this)
        paintSegment(findViewById(R.id.lang_es), lang == "es")
        paintSegment(findViewById(R.id.lang_en), lang == "en")
    }

    // --- actualizaciones -------------------------------------------------------

    private fun checkUpdates(manual: Boolean) {
        if (checking) return
        checking = true
        updateLink.setText(R.string.update_checking)
        Thread {
            val result = runCatching { UpdateChecker.check(BuildConfig.VERSION_NAME) }
            runOnUiThread {
                checking = false
                if (isFinishing || isDestroyed) return@runOnUiThread
                val found = result.getOrNull()
                when {
                    found != null -> {
                        update = found
                        updateBanner.text = getString(R.string.update_available, found.version)
                        updateBanner.visibility = View.VISIBLE
                        updateLink.setText(R.string.update_check)
                    }
                    result.isFailure && manual -> updateLink.setText(R.string.update_error)
                    manual -> updateLink.setText(R.string.update_latest)
                    else -> updateLink.setText(R.string.update_check)
                }
            }
        }.start()
    }

    private fun openUpdate() {
        val target = update ?: return
        openUrl(UpdateChecker.safeUrl(target.url))
    }

    private fun openUrl(url: String) {
        try {
            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
        } catch (_: ActivityNotFoundException) {
            // Sin navegador: no se puede abrir la página.
        }
    }

    // --- utilidades ------------------------------------------------------------

    private fun openExactAlarmSettings() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            try {
                startActivity(
                    Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM, Uri.parse("package:$packageName"))
                )
            } catch (_: ActivityNotFoundException) {
            }
        }
    }

    private fun requestNotificationPermission() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
            checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
        ) {
            requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), REQUEST_NOTIFICATIONS)
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == REQUEST_NOTIFICATIONS) SleepScheduler.showNotification(this)
    }

    private fun hideKeyboard() {
        getSystemService(InputMethodManager::class.java)?.hideSoftInputFromWindow(entry.windowToken, 0)
        entry.clearFocus()
    }

    private fun showNotice(text: String, colorRes: Int) {
        notice.text = text
        notice.setTextColor(getColor(colorRes))
    }

    private fun errorText(code: String): String = getString(
        when (code) {
            "bad_duration" -> R.string.error_bad_duration
            "bad_clock" -> R.string.error_bad_clock
            "clock_range" -> R.string.error_clock_range
            "too_soon" -> R.string.error_too_soon
            "too_far" -> R.string.error_too_far
            else -> R.string.error_not_active
        }
    )

    companion object {
        private const val MODE_DURATION = "duration"
        private const val MODE_CLOCK = "clock"
        private const val KEY_MODE = "mode"
        private const val KEY_DURATION = "duration_value"
        private const val KEY_CLOCK = "clock_value"
        private const val PREFS_OPTIONS = "osleepy_options"
        private const val KEY_AUDIO = "pause_audio"
        private const val KEY_SCREEN = "lock_screen"
        private const val WARNING_MS = 60_000L
        private const val REQUEST_NOTIFICATIONS = 1
    }
}
