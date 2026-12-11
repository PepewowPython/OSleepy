<p align="center"><img src="assets/mascota.png" width="180" alt="Mascota de OSleepy: gatito gris de ojos verdes con pecho y patas blancas"></p>

<h1 align="center">OSleepy</h1>

<p align="center">
  Temporizador minimalista para <b>apagar o suspender tu equipo</b> a la hora que elijas,<br>
  y temporizador de sueño para <b>Android</b> que pausa la música y apaga la pantalla.<br>
  Su mascota, un gatito gris, se duerme mientras espera.<br>
  <a href="README.en.md">English version</a>
</p>

<p align="center">
  <img alt="Versión" src="https://img.shields.io/badge/versión-0.1.0b5_beta-5E9C76">
  <img alt="Linux" src="https://img.shields.io/badge/Linux-Ubuntu_%7C_Debian-8B8E93">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-beta_en_pruebas-8B8E93">
  <img alt="Android" src="https://img.shields.io/badge/Android-8.0+_APK-8B8E93">
  <img alt="Idiomas" src="https://img.shields.io/badge/idiomas-español_%7C_English-8B8E93">
  <img alt="Licencia MIT" src="https://img.shields.io/badge/licencia-MIT-2E3033">
</p>

<p align="center"><img src="assets/captura.png" alt="Interfaz de OSleepy en español e inglés: programar apagado, programar suspensión, cuenta atrás y aviso final"></p>

---

## Índice

1. [Qué es OSleepy](#qué-es-osleepy)
2. [Características](#características)
3. [Instalación](#instalación)
4. [Uso rápido](#uso-rápido)
5. [Documentación](#documentación)
6. [Seguridad: solo apaga o suspende](#seguridad-solo-apaga-o-suspende)
7. [Estructura del proyecto](#estructura-del-proyecto)
8. [Desarrollo](#desarrollo)
9. [Estado y hoja de ruta](#estado-y-hoja-de-ruta)
10. [Contribuir](#contribuir)
11. [Licencia](#licencia)

## Qué es OSleepy

OSleepy es una aplicación de escritorio con una función clara: **apagar o suspender el equipo
a la hora que elijas**. Sirve para dejar una descarga terminando, dormirte con una película o
asegurarte de que el ordenador no se queda encendido toda la noche.

- **Apagar** cierra todo y desconecta el equipo.
- **Suspender** lo deja en reposo con el mínimo consumo y la sesión guardada en memoria.
  Al pulsar una tecla o el botón de encendido, vuelves a donde estabas.

Está hecha a propósito para que no pueda hacer nada más: no reinicia, no ejecuta comandos y no
lee ni escribe archivos. Su única conexión a internet es para **buscar versiones nuevas** en este
repositorio, y nunca descarga ni instala nada por su cuenta.

En **Android**, donde una app no puede apagar el teléfono, OSleepy es un temporizador de sueño:
al terminar pausa la música y los vídeos y apaga la pantalla. Ver [docs/ANDROID.md](docs/ANDROID.md).

## Características

| | |
|---|---|
| ⏻ **Dos acciones** | **Apagar** o **Suspender** (reposo de bajo consumo) |
| ⏱️ **Dos modos** | *Dentro de* un tiempo (`30m`, `1h30m`, `90`) o *a las* una hora concreta (`23:00`) |
| ⚡ **Atajos rápidos** | Botones `15m`, `30m`, `1h` y `2h` |
| 🌍 **Español e inglés** | Detecta el idioma del sistema y se cambia con un clic (ES · EN) |
| 🐱 **Mascota** | Gatito gris de ojos verdes: despierto en reposo, dormido mientras espera |
| ⏳ **Cuenta atrás** | Tiempo restante grande, barra de progreso y hora prevista del apagado |
| 🔔 **Aviso final** | En el último minuto la ventana pasa al frente, suena un aviso y todo se pone en rojo |
| ⏩ **Posponer** | Botón **+5 min** durante la cuenta atrás |
| ✋ **Cancelar siempre** | Botón *Cancelar* o tecla **Esc** en cualquier momento |
| 🛡️ **Protecciones** | Mínimo 10 segundos, máximo 24 horas, confirmación al cerrar con un apagado activo |
| 🧪 **Simulación** | `--dry-run` muestra todo el proceso sin apagar el equipo |
| 🔄 **Actualizaciones** | Avisa de versiones nuevas publicadas en GitHub y abre su página de descarga |
| 📱 **Android** | APK con temporizador de sueño: pausa el audio y apaga la pantalla |
| 🎨 **Minimalista** | Una sola columna, sin ventanas emergentes, tipografía del sistema |

## Instalación

### Descargas

Las versiones publicadas están en la página de **[Releases](https://github.com/PepewowPython/OSleepy/releases)**,
con el `.deb` para Linux, el `.exe` para Windows y el `.apk` para Android.

### Linux (Ubuntu 22.04+ / Debian 12+)

```bash
git clone https://github.com/PepewowPython/OSleepy.git
cd OSleepy
bash packaging/build_deb.sh      # crea dist/osleepy_0.1.0~b5_all.deb
bash packaging/install_deb.sh    # lo instala con apt (pide tu contraseña)
```

Después búscalo en el menú de aplicaciones como **OSleepy** o ejecuta `osleepy`.

Paquetes que se instalan como dependencias: `python3` (≥ 3.10), `python3-tk` y `systemd`.
Detalles y otras opciones en [docs/INSTALACION.md](docs/INSTALACION.md).

### Windows 10/11 (beta en pruebas)

El ejecutable `OSleepy.exe` se genera automáticamente con GitHub Actions. Consulta
[docs/WINDOWS.md](docs/WINDOWS.md) para descargarlo o construirlo tú.

### Android 8.0+ (beta)

Descarga `OSleepy-<versión>.apk` desde Releases e instálalo permitiendo «orígenes desconocidos».
Detalles, permisos y limitaciones en [docs/ANDROID.md](docs/ANDROID.md).

## Uso rápido

1. Elige **Apagar** o **Suspender**.
2. Elige **Dentro de** o **A las**.
3. Escribe el tiempo (`45m`, `1h30m`) o la hora (`23:30`), o pulsa un atajo (`15m` … `2h`).
4. Pulsa **Programar apagado** / **Programar suspensión** (o **Intro**).
5. El gatito se duerme y empieza la cuenta atrás. Usa **+5 min** para posponer o **Cancelar** (**Esc**).

> ⚠️ OSleepy debe seguir abierto hasta la hora programada. Guarda tu trabajo antes de apagar.

Desde la terminal:

```bash
osleepy              # abre la aplicación
osleepy --dry-run    # modo simulación: no apaga ni suspende
osleepy --lang en    # forzar el idioma (es | en)
osleepy --no-update-check   # no buscar versiones nuevas al abrir
osleepy --version
```

Guía completa: [docs/GUIA_DE_USO.md](docs/GUIA_DE_USO.md).

## Documentación

| Documento | Contenido |
|---|---|
| [Guía de uso](docs/GUIA_DE_USO.md) | Apagar o suspender, formatos, atajos, idioma, simulación y preguntas frecuentes |
| [English README](README.en.md) | Resumen del proyecto en inglés |
| [Instalación](docs/INSTALACION.md) | Requisitos, paquetes, instalación con `.deb` o desde el código y desinstalación |
| [Windows](docs/WINDOWS.md) | Descargar o construir `OSleepy.exe` y avisos de SmartScreen |
| [Android](docs/ANDROID.md) | Qué hace en el móvil, instalar el APK, permisos y limitaciones |
| [Publicar una versión](docs/PUBLICAR_VERSION.md) | Números de versión, releases automáticas y clave de firma de Android |
| [Solución de problemas](docs/SOLUCION_DE_PROBLEMAS.md) | Mensajes de error y avisos frecuentes con su causa y su solución |
| [Documentación técnica](docs/DOCUMENTACION_TECNICA.md) | Arquitectura, módulos, interfaz, empaquetado y pruebas |
| [Revisión de seguridad](docs/SEGURIDAD.md) | Alcance permitido, amenazas, controles y lista de verificación |
| [Hoja de ruta](docs/ROADMAP.md) | Próximas versiones y mejoras previstas |
| [Registro de cambios](CHANGELOG.md) | Qué cambió en cada versión |
| [Cómo contribuir](CONTRIBUTING.md) | Reglas para proponer cambios sin ampliar el alcance |

## Seguridad: solo apaga o suspende

- Lista blanca cerrada con **dos acciones** en escritorio:

  | | Linux | Windows |
  |---|---|---|
  | Apagar | `systemctl poweroff` | `shutdown /s /t 0` |
  | Suspender | `systemctl suspend` | API `SetSuspendState` (sin procesos externos) |

- Argumentos fijos y **sin shell**.
- Lo que escribes solo se usa para calcular la hora y **nunca llega a la línea de comandos**.
- No necesita `sudo`: en Linux, polkit permite apagar a la sesión de escritorio activa.
- En Android, solo pausa el audio y bloquea la pantalla (administrador de dispositivo con una única política).
- Red: solo una consulta de lectura a las releases de este repositorio. Sin descargas automáticas
  ni datos personales. Se desactiva con `--no-update-check`.
- Sin archivos ni dependencias de terceros en tiempo de ejecución.
- Las pruebas automáticas comprueban todo lo anterior en cada cambio.

Más detalles en [docs/SEGURIDAD.md](docs/SEGURIDAD.md).

## Estructura del proyecto

```
OSleepy/
├── osleepy/            Código de la aplicación
│   ├── core.py         Lógica del temporizador (sin efectos en el sistema)
│   ├── actions.py      Las únicas acciones del sistema: apagar y suspender
│   ├── i18n.py         Textos en español e inglés y detección del idioma
│   ├── gui.py          Interfaz minimalista (Tkinter)
│   ├── updates.py      Búsqueda de versiones nuevas en GitHub Releases
│   └── images.py       Mascota y logo incrustados (generado)
├── android/            App Android (Kotlin) y sus pruebas
├── tests/              Pruebas automáticas (unittest)
├── tools/              Dibujo de la mascota y generador de imágenes
├── assets/             Mascota en SVG/PNG y capturas
├── packaging/          Paquete .deb, lanzador, icono y entrada para Windows
├── .github/            Workflow Build (.deb, .exe, .apk y releases) y plantillas
└── docs/               Documentación
```

## Desarrollo

```bash
python3 -m unittest -v           # 72 pruebas (las de interfaz se omiten sin pantalla)
python3 -m osleepy --dry-run     # ejecutar desde el código sin apagar
python3 tools/render_assets.py   # regenerar la mascota y el icono (requiere python3-pil)
bash packaging/build_deb.sh      # construir el .deb
gradle -p android testDebugUnitTest assembleRelease   # pruebas y APK de Android (JDK 17 + SDK)
```

Cada `push` ejecuta el workflow **Build** en GitHub, que prueba y compila las tres plataformas.
Para publicar una versión, sigue [docs/PUBLICAR_VERSION.md](docs/PUBLICAR_VERSION.md).

## Estado y hoja de ruta

| Versión | Plataforma | Estado |
|---|---|---|
| 0.1.0b1 | Linux | Primera beta funcional |
| 0.1.0b2 | Linux | Interfaz minimalista y mascota |
| 0.1.0b3 | Linux | Suspender, español/inglés, atajos, +5 min y aviso al frente |
| 0.1.0b4 | Linux · Android | App Android (APK) y búsqueda de actualizaciones |
| **0.1.0b5** | Linux · Windows · Android | **Actual**: logo del gatito en todos los sistemas |
| 0.2.0 | Windows | En curso: `.exe` generado, pendiente de pruebas en Windows real |

Limitaciones actuales:

- La aplicación debe seguir abierta hasta la hora del apagado.
- Solo se puede programar una acción a la vez.
- La acción programada no se conserva si el equipo se reinicia.
- El idioma elegido con el selector no se guarda: al abrir, se usa el del sistema (o `--lang`).

Plan completo en [docs/ROADMAP.md](docs/ROADMAP.md).

## Contribuir

Las propuestas son bienvenidas mientras respeten la regla principal: **OSleepy solo programa
apagados y suspensiones**. Lee [CONTRIBUTING.md](CONTRIBUTING.md) antes de abrir un *pull request*.

## Licencia

[MIT](LICENSE).
