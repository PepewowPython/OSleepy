# Documentación técnica de OSleepy

Versión: 0.1.0b1 (beta, Linux) · Licencia: MIT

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
│   └── gui.py          Interfaz gráfica con Tkinter
├── tests/
│   ├── test_core.py        Pruebas de lógica de tiempo y límites
│   ├── test_actions.py     Pruebas del comando de apagado (con dobles de prueba)
│   └── test_security.py    Revisión automática de seguridad (ver SEGURIDAD.md)
├── packaging/
│   ├── osleepy.sh          Lanzador instalado en /usr/bin/osleepy
│   ├── osleepy.desktop     Entrada del menú de aplicaciones
│   ├── debian/control      Metadatos del paquete .deb
│   └── build_deb.sh        Construye dist/*.deb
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

## 4. Flujo de funcionamiento

1. El usuario elige **"Dentro de"** (duración) o **"A las"** (hora HH:MM) y pulsa **Programar**.
2. `core.parse_duration` / `core.parse_clock` calculan la fecha/hora objetivo.
3. `ShutdownTimer.schedule` valida el intervalo (mínimo 10 s, máximo 24 h) y lo guarda.
4. Cada 500 ms la interfaz consulta `is_due`. Durante el último minuto muestra un aviso en rojo.
5. Al llegar la hora:
   - Modo normal: `actions.power_off()` ejecuta `systemctl poweroff`.
   - Modo `--dry-run`: solo muestra un mensaje.
6. Si ocurre un error, se muestra en un cuadro de diálogo y no se reintenta.

## 5. Reglas de negocio

| Regla | Valor |
|---|---|
| Antelación mínima | 10 segundos |
| Antelación máxima | 24 horas |
| Formatos de duración | `90`, `45m`, `1h`, `1h30m`, `1h 30m` (hasta 99 h y 9999 min) |
| Formato de hora | `HH:MM` en 24 h; si ya pasó, se toma el día siguiente |
| Apagados simultáneos | Uno. Programar de nuevo sustituye al anterior |
| Cierre con apagado activo | Pide confirmación; si se confirma, el apagado se cancela |

## 6. Interfaz de línea de comandos

```
osleepy [--dry-run] [--version] [-h]
```

| Opción | Descripción |
|---|---|
| `--dry-run` | Simula el apagado: no ejecuta `systemctl` |
| `--version` | Muestra la versión |
| `-h` | Ayuda |

## 7. Empaquetado .deb

`packaging/build_deb.sh`:

1. Lee la versión de `osleepy/__init__.py` (p. ej. `0.1.0b1`) y la convierte a
   versión Debian (`0.1.0~b1`, para que la beta sea anterior a la 0.1.0 final).
2. Copia el paquete Python a `/usr/lib/osleepy/osleepy/`.
3. Instala el lanzador en `/usr/bin/osleepy`, el `.desktop` y la documentación en
   `/usr/share/doc/osleepy/`.
4. Genera `dist/osleepy_<versión>_all.deb` con `dpkg-deb --root-owner-group`.

Dependencias declaradas en el paquete: `python3 (>= 3.10)`, `python3-tk`, `systemd`.

## 8. Pruebas

```bash
python3 -m unittest -v        # todas las pruebas
python3 -m unittest tests.test_core -v
```

| Archivo | Qué cubre |
|---|---|
| `test_core.py` | Formatos válidos e inválidos, cambio al día siguiente, límites, cancelación, sustitución |
| `test_actions.py` | Comando exacto, `shell=False`, errores de `systemctl`, tiempo de espera |
| `test_security.py` | Ausencia de `shell=True`, `eval`, `exec`, red, `pickle`; `subprocess` solo en `actions.py` |

Pruebas no automatizadas (requieren escritorio): la interfaz gráfica y el apagado real.
Se recomienda probarlas en una máquina virtual antes de usarlas en un equipo real.

## 9. Conocidas limitaciones técnicas

- El temporizador vive en el proceso de la interfaz: si se cierra, el apagado no ocurre.
- No hay persistencia: al reiniciar, el apagado programado se pierde.
- La hora se calcula con el reloj local; un cambio manual de hora puede alterar el momento previsto.
- Sin localización: los textos están en español.
