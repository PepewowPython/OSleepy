<p align="center"><img src="assets/mascota.png" width="180" alt="Mascota de OSleepy: gatito gris de ojos verdes con pecho y patas blancas"></p>

<h1 align="center">OSleepy</h1>

<p align="center">
  Temporizador minimalista para <b>programar el apagado de tu equipo</b>.<br>
  Su mascota, un gatito gris, se duerme mientras espera la hora del apagado.
</p>

<p align="center">
  <img alt="Versión" src="https://img.shields.io/badge/versión-0.1.0b2_beta-5E9C76">
  <img alt="Linux" src="https://img.shields.io/badge/Linux-Ubuntu_%7C_Debian-8B8E93">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-beta_en_pruebas-8B8E93">
  <img alt="Licencia MIT" src="https://img.shields.io/badge/licencia-MIT-2E3033">
</p>

<p align="center"><img src="assets/captura.png" alt="Interfaz de OSleepy: programación, cuenta atrás y aviso del último minuto"></p>

---

## Índice

1. [Qué es OSleepy](#qué-es-osleepy)
2. [Características](#características)
3. [Instalación](#instalación)
4. [Uso rápido](#uso-rápido)
5. [Documentación](#documentación)
6. [Seguridad: solo apaga](#seguridad-solo-apaga)
7. [Estructura del proyecto](#estructura-del-proyecto)
8. [Desarrollo](#desarrollo)
9. [Estado y hoja de ruta](#estado-y-hoja-de-ruta)
10. [Contribuir](#contribuir)
11. [Licencia](#licencia)

## Qué es OSleepy

OSleepy es una aplicación de escritorio con una única función: **apagar el equipo a la hora
que elijas**. Sirve para dejar una descarga terminando, dormirte con una película o asegurarte de
que el ordenador no se queda encendido toda la noche.

Está hecha a propósito para que no pueda hacer nada más: no reinicia, no suspende, no ejecuta
comandos, no lee ni escribe archivos y no usa la red.

## Características

| | |
|---|---|
| ⏱️ **Dos modos** | *Dentro de* un tiempo (`30m`, `1h30m`, `90`) o *a las* una hora concreta (`23:00`) |
| 🐱 **Mascota** | Gatito gris de ojos verdes: despierto en reposo, dormido mientras espera |
| ⏳ **Cuenta atrás** | Tiempo restante grande, barra de progreso y hora prevista del apagado |
| 🔴 **Aviso final** | Durante el último minuto todo se pone en rojo |
| ✋ **Cancelar siempre** | Botón *Cancelar* o tecla **Esc** en cualquier momento |
| 🛡️ **Protecciones** | Mínimo 10 segundos, máximo 24 horas, confirmación al cerrar con un apagado activo |
| 🧪 **Simulación** | `--dry-run` muestra todo el proceso sin apagar el equipo |
| 🎨 **Minimalista** | Una sola columna, sin ventanas emergentes, tipografía del sistema |

## Instalación

### Linux (Ubuntu 22.04+ / Debian 12+)

```bash
git clone https://github.com/PepewowPython/OSleepy.git
cd OSleepy
bash packaging/build_deb.sh      # crea dist/osleepy_0.1.0~b2_all.deb
bash packaging/install_deb.sh    # lo instala con apt (pide tu contraseña)
```

Después búscalo en el menú de aplicaciones como **OSleepy** o ejecuta `osleepy`.

Paquetes que se instalan como dependencias: `python3` (≥ 3.10), `python3-tk` y `systemd`.
Detalles y otras opciones en [docs/INSTALACION.md](docs/INSTALACION.md).

### Windows 10/11 (beta en pruebas)

El ejecutable `OSleepy.exe` se genera automáticamente con GitHub Actions. Consulta
[docs/WINDOWS.md](docs/WINDOWS.md) para descargarlo o construirlo tú.

## Uso rápido

1. Elige **Dentro de** o **A las**.
2. Escribe el tiempo (`45m`, `1h30m`) o la hora (`23:30`).
3. Pulsa **Programar apagado** (o **Intro**).
4. El gatito se duerme y empieza la cuenta atrás. Para anularlo, pulsa **Cancelar** (o **Esc**).

> ⚠️ OSleepy debe seguir abierto para que el apagado ocurra. Guarda tu trabajo antes de la hora.

Desde la terminal:

```bash
osleepy              # abre la aplicación
osleepy --dry-run    # modo simulación: no apaga el equipo
osleepy --version
```

Guía completa: [docs/GUIA_DE_USO.md](docs/GUIA_DE_USO.md).

## Documentación

| Documento | Contenido |
|---|---|
| [Guía de uso](docs/GUIA_DE_USO.md) | Cómo programar, formatos aceptados, atajos, simulación y preguntas frecuentes |
| [Instalación](docs/INSTALACION.md) | Requisitos, paquetes, instalación con `.deb` o desde el código y desinstalación |
| [Windows](docs/WINDOWS.md) | Descargar o construir `OSleepy.exe` y avisos de SmartScreen |
| [Solución de problemas](docs/SOLUCION_DE_PROBLEMAS.md) | Mensajes de error y avisos frecuentes con su causa y su solución |
| [Documentación técnica](docs/DOCUMENTACION_TECNICA.md) | Arquitectura, módulos, interfaz, empaquetado y pruebas |
| [Revisión de seguridad](docs/SEGURIDAD.md) | Alcance permitido, amenazas, controles y lista de verificación |
| [Hoja de ruta](docs/ROADMAP.md) | Próximas versiones y mejoras previstas |
| [Registro de cambios](CHANGELOG.md) | Qué cambió en cada versión |
| [Cómo contribuir](CONTRIBUTING.md) | Reglas para proponer cambios sin ampliar el alcance |

## Seguridad: solo apaga

- La única acción del sistema es `systemctl poweroff` en Linux o `shutdown /s /t 0` en Windows,
  con argumentos fijos y **sin shell**.
- Lo que escribes solo se usa para calcular la hora y **nunca llega a la línea de comandos**.
- No necesita `sudo`: en Linux, polkit permite apagar a la sesión de escritorio activa.
- Sin red, sin archivos, sin dependencias de terceros en tiempo de ejecución.
- Las pruebas automáticas comprueban todo lo anterior en cada cambio.

Más detalles en [docs/SEGURIDAD.md](docs/SEGURIDAD.md).

## Estructura del proyecto

```
OSleepy/
├── osleepy/            Código de la aplicación
│   ├── core.py         Lógica del temporizador (sin efectos en el sistema)
│   ├── actions.py      La única acción del sistema: apagar
│   ├── gui.py          Interfaz minimalista (Tkinter)
│   └── images.py       Mascota e icono incrustados (generado)
├── tests/              Pruebas automáticas (unittest)
├── tools/              Dibujo de la mascota y generador de imágenes
├── assets/             Mascota en SVG/PNG y capturas
├── packaging/          Paquete .deb, lanzador, icono y entrada para Windows
├── .github/            Build de Windows y plantillas de incidencias
└── docs/               Documentación
```

## Desarrollo

```bash
python3 -m unittest -v           # 28 pruebas (las de interfaz se omiten sin pantalla)
python3 -m osleepy --dry-run     # ejecutar desde el código sin apagar
python3 tools/render_assets.py   # regenerar la mascota y el icono (requiere python3-pil)
bash packaging/build_deb.sh      # construir el .deb
```

## Estado y hoja de ruta

| Versión | Plataforma | Estado |
|---|---|---|
| 0.1.0b1 | Linux | Primera beta funcional |
| **0.1.0b2** | Linux | **Actual**: interfaz minimalista y mascota |
| 0.2.0 | Windows | En curso: `.exe` generado, pendiente de pruebas en Windows real |

Limitaciones actuales:

- La aplicación debe seguir abierta hasta la hora del apagado.
- Solo se puede programar un apagado a la vez.
- El apagado programado no se conserva si el equipo se reinicia.

Plan completo en [docs/ROADMAP.md](docs/ROADMAP.md).

## Contribuir

Las propuestas son bienvenidas mientras respeten la regla principal: **OSleepy solo programa
apagados**. Lee [CONTRIBUTING.md](CONTRIBUTING.md) antes de abrir un *pull request*.

## Licencia

[MIT](LICENSE).
