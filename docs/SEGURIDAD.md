# Revisión de seguridad — OSleepy 0.1.0b2

Objetivo de la revisión: confirmar que OSleepy **solo** puede programar y ejecutar un
apagado, y que no puede hacer nada más en el sistema.

## 1. Alcance permitido

| Capacidad | Permitida | Cómo se garantiza |
|---|---|---|
| Apagar el equipo | Sí | `systemctl poweroff`, ruta resuelta con `shutil.which` |
| Ejecutar otro comando | No | Solo existe un comando, con argumentos fijos (`POWEROFF_ARGS`) |
| Usar un shell | No | `shell=False`; prueba `test_only_fixed_poweroff_command_is_run` |
| Leer o escribir archivos | No | Ningún módulo usa `open()` ni rutas de usuario; las imágenes van incrustadas en `images.py` |
| Acceder a la red | No | Ningún módulo importa `socket`, `urllib` o `requests` |
| Ejecutar código dinámico | No | Sin `eval`, `exec`, `pickle` ni `__import__` (prueba `test_security.py`) |
| Privilegios | No requiere root | No se usa `sudo`; el apagado lo autoriza polkit para la sesión activa |
| Persistencia / arranque automático | No | No se instala ningún servicio ni tarea programada |

## 2. Superficie de entrada

La única entrada del usuario son dos campos de texto: duración y hora. Se validan con
expresiones regulares estrictas (`core.py`) y se convierten en `datetime`/`timedelta`.
Ese valor **nunca** llega a la línea de comandos: solo decide cuándo se llama a
`power_off()`, que no recibe parámetros.

## 3. Amenazas consideradas

| Amenaza | Mitigación |
|---|---|
| Inyección de comandos a través de los campos | No hay concatenación de cadenas en comandos; `shell=False` |
| Secuestro del módulo por ruta de trabajo (`import osleepy` desde otra carpeta) | El lanzador instalado usa `python3 -I` y `sys.path` fijo en `/usr/lib/osleepy` |
| Apagado accidental por un valor erróneo | Antelación mínima de 10 s; confirmación al cerrar con apagado activo; aviso en el último minuto |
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
- `test_actions.py`: el comando ejecutado es exactamente `[ruta_systemctl, "poweroff"]`
  con `shell=False` y `check=True`.

Nota: estas comprobaciones son una **revisión estática por texto**. Complementan, pero no
sustituyen, una revisión humana del código (ver sección 6).

## 5. Lista de verificación antes de publicar una versión

- [ ] `python3 -m unittest` pasa completo.
- [ ] Ningún cambio añade `subprocess`, red, lectura/escritura de archivos ni `eval`/`exec`.
- [ ] `actions.py` sigue teniendo un único comando fijo.
- [ ] El lanzador `packaging/osleepy.sh` mantiene `-I` y la ruta fija.
- [ ] Probado con `--dry-run` en una máquina virtual.
- [ ] Probado el apagado real y la cancelación en una máquina virtual.
- [ ] Los paquetes `.deb` no incluyen `__pycache__`, claves ni datos personales.

## 6. Revisión manual pendiente

La revisión de esta beta fue hecha por el autor con la ayuda de herramientas automáticas.
Antes de una versión estable se recomienda una segunda revisión por otra persona y una
prueba en Ubuntu LTS y Debian estable, con sesiones GNOME, KDE y XFCE.

## 7. Límites de seguridad conocidos

- OSleepy confía en que polkit autorice `systemctl poweroff` para el usuario activo; eso
  es una decisión del sistema, no de la aplicación.
- Quien tenga acceso al escritorio ya desbloqueado puede usar OSleepy para apagar el equipo.
  Es una función de conveniencia, no un control de acceso.
- No hay firma digital del `.deb` todavía; para distribuirlo fuera del repositorio conviene
  publicar un hash SHA-256 con cada versión.
