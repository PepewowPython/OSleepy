# Documentación técnica de OSleepy

Versión: 0.1.0b2 (beta, Linux) · Licencia: MIT

## 1. Objetivo

Permitir programar el apagado del equipo, con una interfaz mínima y un alcance
deliberadamente reducido: **solo apagar**. No hay reinicio, suspensión, ejecución de
comandos ni configuración avanzada.

## 2. Estructura del proyecto

```
OSleepy/
├── osleepy/
│   ├── __init__.py     Versión de la aplicación
│   ├── __main__.py     Punto de entrada (argumentos, --dry-run, --version)
│   ├── core.py         Lógica pura: interpretar horas, estado del temporizador
│   ├── actions.py      Única acción del sistema: systemctl poweroff
│   ├── gui.py          Interfaz gráfica minimalista con Tkinter
│   └── images.py       Mascota e icono en PNG/base64 (generado, no editar)
├── tests/
│   ├── test_core.py        Pruebas de lógica de tiempo y límites
│   ├── test_actions.py     Pruebas del comando de apagado (con dobles de prueba)
│   ├── test_security.py    Revisión automática de seguridad (ver SEGURIDAD.md)
│   └── test_gui.py         Flujo de la interfaz (se omite si no hay pantalla)
├── packaging/
│   ├── osleepy.sh          Lanzador instalado en /usr/bin/osleepy
│   ├── osleepy.desktop     Entrada del menú de aplicaciones
│   ├── debian/control      Metadatos del paquete .deb
│   ├── build_deb.sh        Construye dist/*.deb
│   ├── install_deb.sh      Instala el .deb sin el aviso de _apt
│   ├── osleepy.png         Icono (generado)
│   └── windows_entry.py    Entrada de PyInstaller para OSleepy.exe
├── tools/
│   ├── mascot_shapes.py    Dibujo vectorial de la mascota (fuente única)
│   └── render_assets.py    Genera SVG, PNG, icono y osleepy/images.py
├── assets/                 Mascota (SVG/PNG) y captura de la interfaz
├── .github/workflows/      Construcción de OSleepy.exe en Windows
├── docs/                   Documentación
├── pyproject.toml          Metadatos Python (instalación con pip, opcional)
└── README.md
```

## 3. Arquitectura

Tres capas con responsabilidades separadas:

| Capa | Módulo | Depende de | Efectos secundarios |
|---|---|---|---|
| Lógica | `core.py` | solo la biblioteca estándar | ninguno |
| Acción | `actions.py` | `subprocess`, `shutil` | ejecuta `systemctl poweroff` |
| Interfaz | `gui.py` | `tkinter`, `core`, `actions` | ventana y temporizador de la UI |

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

La mascota es un gatito gris de ojos verdes con pecho y patas blancas. Está despierta
sin apagado programado y **se duerme** (ojos cerrados y "z z") mientras espera.

El dibujo vive en `tools/mascot_shapes.py` como figuras simples (óvalos, polígonos y
líneas). `tools/render_assets.py` (requiere Pillow) lo convierte en PNG suavizado y lo
incrusta en `osleepy/images.py` en base64. Así la app no lee archivos de imagen en
tiempo de ejecución, y las figuras se ven suaves también en Linux (Tk no suaviza
las formas dibujadas en su lienzo). Para cambiar la mascota:

```bash
python3 tools/render_assets.py
```

## 5. Flujo de funcionamiento

1. El usuario elige **"Dentro de"** (duración) o **"A las"** (hora HH:MM) y pulsa **Programar**.
2. `core.parse_duration` / `core.parse_clock` calculan la fecha/hora objetivo.
3. `ShutdownTimer.schedule` valida el intervalo (mínimo 10 s, máximo 24 h) y lo guarda.
4. Cada 500 ms la interfaz consulta `is_due`. Durante el último minuto muestra un aviso en rojo.
5. Al llegar la hora:
   - Modo normal: `actions.power_off()` ejecuta `systemctl poweroff`.
   - Modo `--dry-run`: solo muestra un mensaje.
6. Si ocurre un error, se muestra en la propia ventana y no se reintenta.

## 6. Reglas de negocio

| Regla | Valor |
|---|---|
| Antelación mínima | 10 segundos |
| Antelación máxima | 24 horas |
| Formatos de duración | `90`, `45m`, `1h`, `1h30m`, `1h 30m` (hasta 99 h y 9999 min) |
| Formato de hora | `HH:MM` en 24 h; si ya pasó, se toma el día siguiente |
| Apagados simultáneos | Uno. Programar de nuevo sustituye al anterior |
| Cierre con apagado activo | Pide confirmación; si se confirma, el apagado se cancela |

## 7. Interfaz de línea de comandos

```
osleepy [--dry-run] [--version] [-h]
```

| Opción | Descripción |
|---|---|
| `--dry-run` | Simula el apagado: no ejecuta `systemctl` |
| `--version` | Muestra la versión |
| `-h` | Ayuda |

## 8. Empaquetado .deb

`packaging/build_deb.sh`:

1. Lee la versión de `osleepy/__init__.py` (p. ej. `0.1.0b2`) y la convierte a
   versión Debian (`0.1.0~b2`, para que la beta sea anterior a la 0.1.0 final).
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
| `test_core.py` | Formatos válidos e inválidos, cambio al día siguiente, límites, cancelación, sustitución |
| `test_actions.py` | Comando exacto, `shell=False`, errores de `systemctl`, tiempo de espera |
| `test_gui.py` | Programar, cancelar, modo hora, errores en línea y `--dry-run` sin apagar |
| `test_security.py` | Ausencia de `shell=True`, `eval`, `exec`, red, `pickle`; `subprocess` solo en `actions.py` |

Prueba no automatizada: el apagado real.
Se recomienda probarlas en una máquina virtual antes de usarlas en un equipo real.

## 10. Limitaciones técnicas

- El temporizador vive en el proceso de la interfaz: si se cierra, el apagado no ocurre.
- No hay persistencia: al reiniciar, el apagado programado se pierde.
- La hora se calcula con el reloj local; un cambio manual de hora puede alterar el momento previsto.
- Sin localización: los textos están en español.
