<p align="center"><img src="assets/mascota.png" width="180" alt="OSleepy mascot: a grey kitten with green eyes and a white chest and paws"></p>

<h1 align="center">OSleepy</h1>

<p align="center">
  A minimalist timer to <b>shut down or put your computer to sleep</b> at the time you choose,<br>
  and an <b>Android</b> sleep timer that pauses music and turns off the screen.<br>
  Its mascot, a grey kitten, falls asleep while it waits.<br>
  <a href="README.md">Versión en español</a>
</p>

<p align="center"><img src="assets/captura.png" alt="OSleepy in Spanish and English: schedule shutdown, schedule sleep, countdown and final warning"></p>

> **Status: beta 0.1.0b5.** Linux (Ubuntu/Debian) is the main platform. The Windows build is
> generated automatically but has not been tested on a real Windows machine yet.
> The full documentation is in Spanish ([docs/](docs/)); this page is an English summary.

## Features

- **Two actions:** **Shut down**, or **Sleep** (low-power suspend that keeps your session in memory).
- **Two modes:** *In* a duration (`30m`, `1h30m`, `90`) or *At* a time of day (`23:00`, 24-hour).
- **Quick presets:** `15m`, `30m`, `1h`, `2h`.
- **Countdown** with a progress bar and the scheduled time.
- **+5 min** button to postpone, **Cancel** button (or **Esc**) at any time.
- **Final warning:** in the last minute the window comes to the front, beeps once and turns red.
- **English and Spanish:** follows the system language; switch with **ES · EN** or `--lang`.
- **Safety limits:** at least 10 seconds ahead, at most 24 hours; asks before closing with something scheduled.
- **Simulation mode:** `--dry-run` shows everything without shutting down or sleeping.
- **Update check:** tells you when a newer version is published on GitHub Releases and opens its
  page. It never downloads or installs anything by itself (`--no-update-check` to disable).

## Downloads

Published versions are on the **[Releases](https://github.com/PepewowPython/OSleepy/releases)** page:
`.deb` for Linux, `.exe` for Windows and `.apk` for Android.

## Install on Linux (Ubuntu 22.04+ / Debian 12+)

```bash
git clone https://github.com/PepewowPython/OSleepy.git
cd OSleepy
bash packaging/build_deb.sh      # builds dist/osleepy_0.1.0~b5_all.deb
bash packaging/install_deb.sh    # installs it with apt (asks for your password)
```

Then open **OSleepy** from the applications menu, or run:

```bash
osleepy              # open the app
osleepy --lang en    # force English
osleepy --dry-run    # simulation: never shuts down or sleeps
```

Dependencies (installed automatically): `python3` (≥ 3.10), `python3-tk`, `systemd`.

## Windows 10/11 (beta, untested)

`OSleepy.exe` is built by GitHub Actions (workflow **Build**, artifact
**OSleepy-windows**) and attached to each release. It is not code-signed yet, so SmartScreen may warn you.
See [docs/WINDOWS.md](docs/WINDOWS.md) (Spanish).

Note: if hibernation is enabled, Windows may hibernate instead of sleeping.

## Android 8.0+ (beta)

Android does not let regular apps shut down or suspend the phone, so on mobile OSleepy is a
**sleep timer**: when it ends it pauses music and videos and turns off the screen (using the
device-admin "lock screen" policy only). Same modes, presets, +5 min, ES/EN and kitten; the
countdown also shows in the notification. Install `OSleepy-<version>.apk` from Releases.
See [docs/ANDROID.md](docs/ANDROID.md) (Spanish).

## Security: it can only shut down or sleep

| | Linux | Windows |
|---|---|---|
| Shut down | `systemctl poweroff` | `shutdown /s /t 0` |
| Sleep | `systemctl suspend` | `SetSuspendState` API (no external process) |

- Closed allow-list of two actions; anything else is rejected before running.
- Fixed arguments, no shell; your input is only used to compute the time.
- No `sudo`, no file access, no third-party runtime dependencies.
- Network: a single read-only request to this repository's GitHub releases. No personal data.
- Automated tests check all of the above. Details: [docs/SEGURIDAD.md](docs/SEGURIDAD.md).

## Limitations

- OSleepy must stay open until the scheduled time.
- Only one action can be scheduled at a time, and it is not kept after a reboot.
- The language picked in the app is not remembered between sessions.

## Development

```bash
python3 -m unittest -v           # 72 tests (GUI tests are skipped without a display)
python3 -m osleepy --dry-run
python3 tools/render_assets.py   # regenerate mascot images (needs python3-pil)
```

Want to add a language? See "Añadir un idioma" in [CONTRIBUTING.md](CONTRIBUTING.md): copy the
`"en"` dictionary in `osleepy/i18n.py`, translate it and add its code to `SUPPORTED`.

## License

[MIT](LICENSE).
