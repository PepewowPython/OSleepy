# Revisión de seguridad — OSleepy 0.1.0b5

Objetivo de la revisión: confirmar que OSleepy **solo** puede programar y ejecutar un
**apagado** o una **suspensión**, y que no puede hacer nada más en el sistema.

> Cambios de alcance por decisión del propietario del proyecto:
> - 0.1.0b3: se añadió la suspensión. Se mantiene una lista blanca cerrada de dos acciones.
> - 0.1.0b4: se añadió la **búsqueda de actualizaciones** (red, solo lectura) y la **app Android**
>   (secciones 8 y 9).

## 1. Alcance permitido

| Capacidad | Permitida | Cómo se garantiza |
|---|---|---|
| Apagar el equipo | Sí | Linux: `systemctl poweroff`. Windows: `shutdown /s /t 0`. Ruta resuelta con `shutil.which` |
| Suspender el equipo | Sí | Linux: `systemctl suspend`. Windows: API `SetSuspendState` de `powrprof.dll` (sin procesos) |
| Reiniciar, hibernar, cerrar sesión | No | `ALLOWED_ACTIONS = ("poweroff", "suspend")`; cualquier otro valor lanza `unknown_action` |
| Ejecutar otro comando | No | Solo hay argumentos fijos (`LINUX_ARGS`, `WINDOWS_SHUTDOWN_ARGS`) |
| Usar un shell | No | `shell=False`; prueba `test_only_fixed_poweroff_command_is_run` |
| Leer o escribir archivos | No | Ningún módulo usa `open()` ni rutas de usuario; las imágenes van incrustadas en `images.py` |
| Acceder a la red | Solo para buscar versiones | `updates.py` hace un GET a una URL fija de la API de GitHub de este repositorio; ningún otro módulo usa `urllib` ni `webbrowser` (pruebas `test_only_updates_module_uses_network` y `test_updates_only_talks_to_this_repository`) |
| Descargar o instalar actualizaciones | No | Solo se abre en el navegador la página de la release, tras comprobar que pertenece a este repositorio |
| Ejecutar código dinámico | No | Sin `eval`, `exec`, `pickle` ni `__import__` (prueba `test_security.py`) |
| Privilegios | No requiere root | No se usa `sudo`; el apagado lo autoriza polkit para la sesión activa |
| Persistencia / arranque automático | No | No se instala ningún servicio ni tarea programada |

## 2. Superficie de entrada

Las entradas del usuario son: la acción (elegida de dos opciones fijas), el idioma (de dos
opciones fijas) y dos campos de texto: duración y hora. Se validan con
expresiones regulares estrictas (`core.py`) y se convierten en `datetime`/`timedelta`.
Ese valor **nunca** llega a la línea de comandos: solo decide cuándo se llama a
`actions.perform(acción)`. La acción se valida otra vez contra la lista blanca justo antes de
ejecutarse, aunque la interfaz solo ofrezca las dos permitidas.

## 3. Amenazas consideradas

| Amenaza | Mitigación |
|---|---|
| Inyección de comandos a través de los campos | No hay concatenación de cadenas en comandos; `shell=False` |
| Secuestro del módulo por ruta de trabajo (`import osleepy` desde otra carpeta) | El lanzador instalado usa `python3 -I` y `sys.path` fijo en `/usr/lib/osleepy` |
| Apagado accidental por un valor erróneo | Antelación mínima de 10 s; confirmación al cerrar con algo programado; en el último minuto la ventana pasa al frente con sonido; botón «+5 min» |
| Acción no permitida (reiniciar, hibernar…) | Lista blanca en `actions.py`, comprobada en `perform()` y en `build_command()` |
| Uso de `ctypes` para llamar a otras funciones del sistema | `ctypes` solo puede aparecer en `actions.py` y solo llama a `SetSuspendState` (prueba `test_only_actions_module_uses_ctypes`) |
| Apagado no deseado por un proceso externo | OSleepy no expone API, socket ni archivo de control |
| Ejecución de dependencias no auditadas | Sin dependencias de terceros; solo biblioteca estándar y Tkinter |
| Bloqueo indefinido del sistema | `subprocess.run` con `timeout=60` s |
| Error de permisos que oculte el fallo | Errores de `systemctl` se muestran al usuario con su código |

## 4. Controles automáticos

Ejecutados con `python3 -m unittest`:

- `test_security.py::test_no_forbidden_constructs`: busca `shell=True`, `os.system`,
  `os.popen`, `eval(`, `exec(`, `pickle`, `__import__(`, `urlopen`, `requests.`, `socket`,
  `subprocess.Popen` en todo el paquete.
- `test_security.py::test_only_actions_module_runs_processes`: `subprocess` solo puede
  aparecer en `actions.py`.
- `test_security.py::test_actions_module_has_single_command`: exactamente una llamada a `runner`.
- `test_security.py::test_only_actions_module_uses_ctypes` y `test_actions_whitelist`.
- `test_actions.py`: los comandos ejecutados son exactamente `[systemctl, "poweroff"]`,
  `[systemctl, "suspend"]` y `[shutdown, "/s", "/t", "0"]`, con `shell=False`; la suspensión en
  Windows no lanza procesos; valores como `"reboot"` o `"poweroff; rm -rf /"` se rechazan sin
  ejecutar nada.

Nota: estas comprobaciones son una **revisión estática por texto**. Complementan, pero no
sustituyen, una revisión humana del código (ver sección 6).

## 5. Lista de verificación antes de publicar una versión

- [ ] `python3 -m unittest` pasa completo.
- [ ] Ningún cambio añade `subprocess`, red, lectura/escritura de archivos ni `eval`/`exec`.
- [ ] `ALLOWED_ACTIONS` sigue siendo exactamente `("poweroff", "suspend")`.
- [ ] `actions.py` sigue teniendo una única llamada a `runner` con argumentos fijos.
- [ ] `ctypes` solo se usa en `actions.py` para `SetSuspendState`.
- [ ] El lanzador `packaging/osleepy.sh` mantiene `-I` y la ruta fija.
- [ ] Probado con `--dry-run` en una máquina virtual.
- [ ] Probados el apagado y la suspensión reales, «+5 min» y la cancelación en una máquina virtual.
- [ ] `updates.py` y `UpdateChecker.kt` siguen apuntando solo a este repositorio y no descargan nada.
- [ ] `device_admin.xml` solo contiene `force-lock`; los permisos del manifiesto no han crecido.
- [ ] Probado el APK en un móvil real: pausa de audio, apagado de pantalla y notificación.
- [ ] Los paquetes `.deb` no incluyen `__pycache__`, claves ni datos personales.

## 6. Revisión manual pendiente

La revisión de esta beta fue hecha por el autor con la ayuda de herramientas automáticas.
Antes de una versión estable se recomienda una segunda revisión por otra persona y una
prueba en Ubuntu LTS y Debian estable, con sesiones GNOME, KDE y XFCE.

## 7. Límites de seguridad conocidos

- OSleepy confía en que polkit autorice `systemctl poweroff` y `systemctl suspend` para el usuario activo; eso
  es una decisión del sistema, no de la aplicación.
- Quien tenga acceso al escritorio ya desbloqueado puede usar OSleepy para apagar el equipo.
  Es una función de conveniencia, no un control de acceso.
- En Windows, `SetSuspendState` puede hibernar en vez de suspender si la hibernación está
  activada en el sistema; OSleepy no cambia esa configuración.
- No hay firma digital del `.deb` todavía; para distribuirlo fuera del repositorio conviene
  publicar un hash SHA-256 con cada versión.

## 8. Búsqueda de actualizaciones (escritorio y Android)

| Aspecto | Detalle |
|---|---|
| Qué se consulta | `GET https://api.github.com/repos/PepewowPython/OSleepy/releases?per_page=20` |
| Cuándo | Una vez al abrir la app (en segundo plano) y cuando el usuario pulsa «buscar actualizaciones» |
| Qué se envía | Nada propio: sin cuerpo, sin cookies, sin identificadores. Cabecera `User-Agent: OSleepy-update-check`. GitHub ve la IP, como con cualquier visita web |
| Qué se hace con la respuesta | Se lee como máximo 1 MB, se interpreta como JSON y solo se usan `tag_name`, `draft` y `html_url` |
| Qué se abre | La página de la release en el navegador, **solo si** su URL empieza por `https://github.com/PepewowPython/OSleepy/releases/`. Si no, se abre la lista de releases |
| Qué NO hace | No descarga, no instala, no ejecuta nada y no reintenta en bucle |
| Errores | Sin red o con respuesta extraña no pasa nada: en la comprobación automática no se muestra nada; en la manual, «no se pudo comprobar» |
| Desactivar | Escritorio: `osleepy --no-update-check` |

Amenazas consideradas:

| Amenaza | Mitigación |
|---|---|
| Respuesta manipulada que lleve a una web falsa | Validación estricta del prefijo de la URL |
| Respuesta enorme o malformada | Límite de 1 MB, tiempo de espera de 8 s y errores controlados |
| Rastreo del usuario | No se envían datos ni identificadores; la comprobación automática se puede desactivar |
| Instalación de código malicioso | La app nunca descarga ni ejecuta: el usuario decide qué descargar |

## 9. App Android

| Capacidad | Permitida | Cómo se garantiza |
|---|---|---|
| Pausar audio | Sí | Tecla multimedia «pausa» y petición de foco de audio (`SleepActions.kt`) |
| Apagar/bloquear la pantalla | Sí, si el usuario lo permite | `DevicePolicyManager.lockNow()` con un administrador de dispositivo que solo declara `force-lock` |
| Apagar, reiniciar o suspender el teléfono | No | Android no lo permite a apps normales; la app no lo intenta |
| Borrar datos, cambiar contraseñas | No | `device_admin.xml` solo contiene `<force-lock />` |
| Red | Solo buscar versiones | `UpdateChecker.kt`: misma URL fija y mismas validaciones que en escritorio |
| Datos personales | No | Sin permisos de ubicación, contactos, almacenamiento, micrófono ni cámara |
| Componentes expuestos | Mínimos | `SleepReceiver` no exportado; `PendingIntent` inmutables; `AdminReceiver` protegido con `BIND_DEVICE_ADMIN` |
| Copias de seguridad | No | `android:allowBackup="false"` |

Datos guardados en el móvil (privados de la app): la hora programada, las opciones elegidas y el
idioma. Al desinstalar se borran.

Firma: el APK publicado debe firmarse siempre con la misma clave, guardada como secreto del
repositorio y **nunca** en el código (ver [PUBLICAR_VERSION.md](PUBLICAR_VERSION.md)).
