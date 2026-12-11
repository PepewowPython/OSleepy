# Revisión de seguridad — OSleepy 0.1.0b3

Objetivo de la revisión: confirmar que OSleepy **solo** puede programar y ejecutar un
**apagado** o una **suspensión**, y que no puede hacer nada más en el sistema.

> Cambio de alcance en 0.1.0b3: se añadió la suspensión por decisión del propietario del
> proyecto. Se mantiene una lista blanca cerrada de dos acciones.

## 1. Alcance permitido

| Capacidad | Permitida | Cómo se garantiza |
|---|---|---|
| Apagar el equipo | Sí | Linux: `systemctl poweroff`. Windows: `shutdown /s /t 0`. Ruta resuelta con `shutil.which` |
| Suspender el equipo | Sí | Linux: `systemctl suspend`. Windows: API `SetSuspendState` de `powrprof.dll` (sin procesos) |
| Reiniciar, hibernar, cerrar sesión | No | `ALLOWED_ACTIONS = ("poweroff", "suspend")`; cualquier otro valor lanza `unknown_action` |
| Ejecutar otro comando | No | Solo hay argumentos fijos (`LINUX_ARGS`, `WINDOWS_SHUTDOWN_ARGS`) |
| Usar un shell | No | `shell=False`; prueba `test_only_fixed_poweroff_command_is_run` |
| Leer o escribir archivos | No | Ningún módulo usa `open()` ni rutas de usuario; las imágenes van incrustadas en `images.py` |
| Acceder a la red | No | Ningún módulo importa `socket`, `urllib` o `requests` |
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
