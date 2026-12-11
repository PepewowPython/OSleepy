# Documentación técnica de OSleepy

Versión: 0.1.0b4 (beta, Linux y Android) · Licencia: MIT

## 1. Objetivo

Permitir programar el apagado o la suspensión del equipo, con una interfaz mínima y un
alcance deliberadamente reducido: **solo apagar o suspender**. No hay reinicio, hibernación,
ejecución de comandos ni configuración avanzada.

## 2. Estructura del proyecto

```
OSleepy/
├── osleepy/
│   ├── __init__.py     Versión de la aplicación
│   ├── __main__.py     Punto de entrada (--dry-run, --lang, --no-update-check, --version)
│   ├── core.py         Lógica pura: interpretar horas, estado del temporizador
│   ├── actions.py      Únicas acciones del sistema: apagar y suspender (lista blanca)
│   ├── i18n.py         Textos en español e inglés y detección del idioma
│   ├── gui.py          Interfaz gráfica minimalista con Tkinter
│   ├── updates.py      Búsqueda de versiones nuevas en GitHub Releases (única red)
│   └── images.py       Mascota y logo en PNG/base64 (generado, no editar)
├── tests/
│   ├── test_core.py        Pruebas de lógica de tiempo y límites
│   ├── test_actions.py     Pruebas del comando de apagado (con dobles de prueba)
│   ├── test_i18n.py        Traducciones y detección del idioma
│   ├── test_updates.py     Versiones, selección de release, URL segura y red simulada
│   ├── test_versions.py    Misma versión en escritorio, pyproject, Android y CHANGELOG
│   ├── test_security.py    Revisión automática de seguridad (ver SEGURIDAD.md)
│   └── test_gui.py         Flujo de la interfaz (se omite si no hay pantalla)
├── android/                App Android en Kotlin (ver docs/ANDROID.md)
│   ├── app/build.gradle.kts    Versión, SDK y firma
│   └── app/src/                Código, recursos y pruebas unitarias
├── packaging/
│   ├── osleepy.sh          Lanzador instalado en /usr/bin/osleepy
│   ├── osleepy.desktop     Entrada del menú de aplicaciones
│   ├── debian/control      Metadatos del paquete .deb
│   ├── build_deb.sh        Construye dist/*.deb
│   ├── install_deb.sh      Instala el .deb sin el aviso de _apt
│   ├── icons/hicolor/      Logo para Linux, 16–512 px y SVG (generado)
│   ├── osleepy.ico         Logo para Windows, 7 tamaños (generado)
│   └── windows_entry.py    Entrada de PyInstaller para OSleepy.exe
├── tools/
│   ├── mascot_shapes.py    Dibujo vectorial de la mascota (fuente única)
│   └── render_assets.py    Genera SVG, PNG, iconos, osleepy/images.py y recursos de Android
├── assets/                 Mascota (SVG/PNG) y captura de la interfaz
├── .github/workflows/      build.yml: pruebas, .deb, .exe, .apk y releases
├── docs/                   Documentación
├── pyproject.toml          Metadatos Python (instalación con pip, opcional)
└── README.md
```

## 3. Arquitectura

Tres capas con responsabilidades separadas:

| Capa | Módulo | Depende de | Efectos secundarios |
|---|---|---|---|
| Lógica | `core.py` | solo la biblioteca estándar | ninguno |
| Acción | `actions.py` | `subprocess`, `shutil`, `ctypes` (solo Windows) | apaga o suspende |
| Textos | `i18n.py` | `locale`, `os` | ninguno (solo lee variables de idioma) |
| Red | `updates.py` | `urllib`, `json`, `webbrowser` | consulta de releases y apertura de su página |
| Interfaz | `gui.py` | `tkinter`, `core`, `actions`, `i18n`, `updates` | ventana y temporizador de la UI |

### API de `updates.py`

| Función | Uso |
|---|---|
| `parse_version(texto)` | `"0.1.0b4"` → tupla comparable (alfa < beta < rc < final) |
| `fetch_releases()` | GET a la URL fija; lanza `UpdateError` ante errores de red o respuesta inválida |
| `select_update(releases, actual)` | Release más nueva (no borrador) si es mayor que la actual |
| `safe_release_url(url)` | Devuelve la URL solo si es una página de releases de este repositorio |
| `open_release_page(url)` | Abre la página en el navegador, previa validación |

La interfaz lanza la consulta en un hilo aparte y recoge el resultado en su bucle de 250 ms,
porque Tk no admite llamadas desde otros hilos.

### API de `actions.py`

| Función | Uso |
|---|---|
| `ALLOWED_ACTIONS` | `("poweroff", "suspend")`: lista blanca cerrada |
| `perform(action)` | Valida la acción y la ejecuta; lanza `ActionError(code, **params)` si falla |
| `build_command(action)` | Devuelve la lista exacta de argumentos (para pruebas y auditoría) |
| `power_off()`, `suspend()` | Atajos de `perform` |

| Acción | Linux | Windows |
|---|---|---|
| `poweroff` | `systemctl poweroff` | `shutdown.exe /s /t 0` |
| `suspend` | `systemctl suspend` | `powrprof.SetSuspendState(False, True, False)` vía `ctypes` |

### Errores traducibles

`core.ScheduleError` y `actions.ActionError` llevan un `code` (por ejemplo `too_soon` o
`command_failed`) en lugar de un texto. La interfaz lo traduce con la clave `error.<code>` de
`i18n.py`. Así la lógica no depende del idioma.

`core.py` no conoce el sistema operativo, así que se prueba sin tocar el equipo.
`actions.py` recibe su ejecutor (`runner`) y su búsqueda de ejecutables (`which`)
como parámetros, lo que permite probarlo con dobles sin apagar nada.

## 4. Interfaz y mascota

Estilo minimalista: una sola columna, sin bordes ni sombras, tipografía del sistema
(Inter, Cantarell, Ubuntu, Segoe UI, Noto Sans o DejaVu Sans, la primera disponible).

| Elemento | Color |
|---|---|
| Fondo | `#F4F3EF` |
| Texto | `#2E3033` |
| Texto secundario | `#8B8E93` |
| Acento (ojos de la mascota) | `#5E9C76` |
| Aviso del último minuto | `#D9644A` |

Dos vistas: **programación** (selector "Dentro de / A las", campo grande y botón
"Programar apagado") y **cuenta atrás** (tiempo restante, barra de progreso, hora prevista
y "Cancelar"). Los errores se muestran en línea, sin ventanas emergentes.

Vista de programación, de arriba abajo: selector de idioma (**ES · EN**), mascota, selector de
acción (**Apagar / Suspender**), selector de modo (**Dentro de / A las**), campo de texto, atajos
(`15m`, `30m`, `1h`, `2h`) y botón principal.

Vista de cuenta atrás: tiempo restante, barra de progreso, hora prevista y botones **+5 min** y
**Cancelar**. Al entrar en el último minuto, la ventana se trae al frente
(`deiconify` + `lift`) y suena la campana del sistema (`bell`) una sola vez.

La mascota es un gatito gris de ojos verdes con pecho y patas blancas. Está despierta
sin nada programado y **se duerme** (ojos cerrados y "z z") mientras espera.

El dibujo vive en `tools/mascot_shapes.py` como figuras simples (óvalos, polígonos y
líneas). `tools/render_assets.py` (requiere Pillow) lo convierte en PNG suavizado y lo
incrusta en `osleepy/images.py` en base64. Así la app no lee archivos de imagen en
tiempo de ejecución, y las figuras se ven suaves también en Linux (Tk no suaviza
las formas dibujadas en su lienzo). Para cambiar la mascota:

```bash
python3 tools/render_assets.py
```

### Idiomas

`i18n.py` contiene un diccionario por idioma con las mismas claves (una prueba lo comprueba).
`detect_language()` mira, en orden, `LANGUAGE`, `LC_ALL`, `LC_MESSAGES` y `LANG`, y si no hay
ninguna, `locale.getlocale()` (que en Windows puede devolver nombres como `Spanish_Spain`).
Si el idioma no está soportado, usa inglés. Para añadir un idioma: añade su diccionario
completo, su código a `SUPPORTED` y su etiqueta a `LANGUAGE_NAMES`.

### Logo

El logo es el **busto del gatito** (cabeza, ojos verdes y pecho blanco) sobre fondo verde claro
`#E3EDE6`, definido en `logo_shapes()` de `tools/mascot_shapes.py`. Se genera para cada sistema
en su formato nativo:

| Sistema | Archivo | Tamaños |
|---|---|---|
| Linux | `/usr/share/icons/hicolor/*/apps/osleepy.png` y `scalable/apps/osleepy.svg` | 16, 22, 24, 32, 48, 64, 128, 256, 512 y SVG |
| Windows | `packaging/osleepy.ico`, incrustado en `OSleepy.exe` | 16, 24, 32, 48, 64, 128, 256 |
| Ventana (ambos) | `images.ICONS`, con `iconphoto` | 16 a 256 |
| Android | Icono adaptativo (fondo + busto), redondo, monocromo (iconos temáticos de Android 13+) y silueta para la notificación | mdpi a xxxhdpi |

En 32 px o menos se omiten las rayas, los brillos y la boca para que siga siendo legible.

## 5. Flujo de funcionamiento

1. El usuario elige la acción (**Apagar** / **Suspender**) y el modo (**Dentro de** / **A las**),
   escribe el valor (o usa un atajo) y pulsa el botón de programar.
2. `core.parse_duration` / `core.parse_clock` calculan la fecha/hora objetivo.
3. `ShutdownTimer.schedule` valida el intervalo (mínimo 10 s, máximo 24 h) y lo guarda.
4. Cada 250 ms la interfaz consulta `is_due`. En el último minuto trae la ventana al frente,
   suena una vez y lo muestra todo en rojo. **+5 min** llama a `ShutdownTimer.postpone`.
5. Al llegar la hora:
   - Modo normal: `actions.perform(acción)`.
   - Modo `--dry-run`: solo muestra un mensaje.
   - Tras una suspensión, al despertar se ve «El equipo se suspendió a las HH:MM».
6. Si ocurre un error, se muestra en la propia ventana y no se reintenta.

## 6. Reglas de negocio

| Regla | Valor |
|---|---|
| Antelación mínima | 10 segundos |
| Antelación máxima | 24 horas |
| Formatos de duración | `90`, `45m`, `1h`, `1h30m`, `1h 30m` (hasta 99 h y 9999 min) |
| Formato de hora | `HH:MM` en 24 h; si ya pasó, se toma el día siguiente |
| Acciones simultáneas | Una. Programar de nuevo sustituye a la anterior |
| Posponer | +5 min por pulsación, sin superar 24 h desde ahora |
| Cierre con algo programado | Pide confirmación; si se confirma, la acción se cancela |

## 7. Interfaz de línea de comandos

```
osleepy [--dry-run] [--lang es|en] [--no-update-check] [--version] [-h]
```

| Opción | Descripción |
|---|---|
| `--dry-run` | Simula la acción: no apaga ni suspende |
| `--lang es\|en` | Idioma de la interfaz (por defecto, el del sistema) |
| `--no-update-check` | No buscar versiones nuevas al abrir (el enlace manual sigue disponible) |
| `--version` | Muestra la versión |
| `-h` | Ayuda |

## 8. Empaquetado .deb

`packaging/build_deb.sh`:

1. Lee la versión de `osleepy/__init__.py` (p. ej. `0.1.0b4`) y la convierte a
   versión Debian (`0.1.0~b4`, para que la beta sea anterior a la 0.1.0 final).
2. Copia el paquete Python a `/usr/lib/osleepy/osleepy/`.
3. Instala el lanzador en `/usr/bin/osleepy`, el `.desktop`, el icono en
   `/usr/share/icons/hicolor/256x256/apps/` y la documentación en
   `/usr/share/doc/osleepy/`.
4. Genera `dist/osleepy_<versión>_all.deb` con `dpkg-deb --root-owner-group`.

Dependencias declaradas en el paquete: `python3 (>= 3.10)`, `python3-tk`, `systemd`.

## 9. Pruebas

```bash
python3 -m unittest -v        # todas las pruebas
python3 -m unittest tests.test_core -v
```

| Archivo | Qué cubre |
|---|---|
| `test_core.py` | Formatos, cambio al día siguiente, límites, cancelación, posponer y códigos de error |
| `test_actions.py` | Comandos exactos de apagar y suspender, `shell=False`, API de Windows sin procesos, lista blanca, errores |
| `test_i18n.py` | Mismas claves y marcadores en cada idioma, textos de cada error y acción, detección del idioma |
| `test_updates.py` | Orden de versiones, release más nueva, borradores, URLs ajenas, GET sin datos, errores y límite de tamaño |
| `test_versions.py` | Misma versión en `__init__.py`, `pyproject.toml`, Android y `CHANGELOG.md` |
| `test_gui.py` | Programar, cancelar, modo hora, suspender, +5 min, atajos, idioma, errores, `--dry-run` y aviso de versión nueva |
| `test_security.py` | Sin `shell=True`, `eval`, `exec` ni `pickle`; `subprocess` y `ctypes` solo en `actions.py`; red solo en `updates.py` y solo hacia este repositorio; lista blanca |

Android (`gradle -p android testDebugUnitTest`): `ScheduleTest` (formatos, límites y códigos de
error iguales a escritorio) y `UpdateCheckerTest` (orden de versiones, selección y URLs).

Pruebas no automatizadas: el apagado y la suspensión reales.
Se recomienda probarlas en una máquina virtual antes de usarlas en un equipo real.

## 10. Limitaciones técnicas

- El temporizador vive en el proceso de la interfaz: si se cierra, la acción no ocurre.
- No hay persistencia: al reiniciar se pierde lo programado, y el idioma elegido no se guarda.
- La hora se calcula con el reloj local; un cambio manual de hora puede alterar el momento previsto.
- Idiomas disponibles: español e inglés.

## 11. App Android

Proyecto Kotlin sin dependencias externas (solo el SDK de Android), en `android/`.
Detalles de uso, permisos y estructura en [ANDROID.md](ANDROID.md).

| Pieza | Cómo funciona |
|---|---|
| Programación | `SleepScheduler` guarda el estado y arma `AlarmManager.setExactAndAllowWhileIdle` (o la versión inexacta si falta el permiso de alarmas exactas) |
| Cuenta atrás | En la app, refresco cada 500 ms; en la notificación, cronómetro del sistema en cuenta atrás (`setChronometerCountDown`), sin servicio en segundo plano |
| Fin del temporizador | `SleepReceiver` ejecuta `SleepActions` (pausa de audio y `lockNow`) y publica «Buenas noches» |
| Idioma | `Lang` envuelve el contexto con el idioma guardado (`attachBaseContext`) |
| Versión | `versionName` igual a la de escritorio; `versionCode` aumenta en cada release |

## 12. Integración continua y releases

`.github/workflows/build.yml` se ejecuta en cada `push`, *pull request* o a mano:

| Trabajo | Sistema | Resultado |
|---|---|---|
| `linux` | Ubuntu | Pruebas Python y `osleepy_<versión>_all.deb` |
| `windows` | Windows | Pruebas Python y `OSleepy.exe` (PyInstaller) |
| `android` | Ubuntu + JDK 17 + Gradle 8.11 | Pruebas unitarias y `OSleepy-<versión>.apk` |
| `release` | Ubuntu | Solo con etiquetas `v*`: crea la release (pre-release) con los tres archivos y las notas del CHANGELOG |

Proceso completo en [PUBLICAR_VERSION.md](PUBLICAR_VERSION.md).
