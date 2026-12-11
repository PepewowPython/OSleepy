# Registro de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).
Versiones según [PEP 440](https://peps.python.org/pep-0440/) (`0.1.0b4` = beta 4 de la 0.1.0).
En Debian la beta se escribe `0.1.0~b4`.

## [0.1.0b5] — 2026-12-11

### Añadido
- **Logo** de OSleepy: busto del gatito sobre fondo verde claro, para todos los sistemas:
  Linux (tema hicolor de 16 a 512 px y SVG), Windows (`.ico` con 7 tamaños en `OSleepy.exe`),
  icono de la ventana y Android (icono adaptativo, redondo, monocromo y de notificación).

## [0.1.0b4] — 2026-12-11

### Añadido
- **App Android (APK)**: temporizador de sueño que, al terminar, pausa la música y los vídeos y
  apaga la pantalla. Misma interfaz minimalista con el gatito, modos «Dentro de» / «A las»,
  atajos, +5 min, cuenta atrás en la notificación e idioma español/inglés.
- **Buscar actualizaciones** en escritorio y Android: consulta las releases de GitHub al abrir
  (desactivable con `--no-update-check` en escritorio) y con el enlace «buscar actualizaciones».
  Si hay una versión nueva, muestra un aviso que abre su página de descarga. No descarga ni
  instala nada por su cuenta.
- Workflow único `Build`: pruebas y compilación de `.deb`, `.exe` y `.apk`; al subir una etiqueta
  `v*` publica la release con los tres archivos.
- Prueba que obliga a que escritorio y Android tengan la misma versión.

### Cambiado
- Seguridad: OSleepy ya usa la red, solo para la consulta de versiones a una URL fija de este
  repositorio. Revisión de seguridad actualizada.

## [0.1.0b3] — 2026-12-11

### Añadido
- Acción **Suspender** (reposo de bajo consumo) además de Apagar:
  Linux `systemctl suspend`, Windows API `SetSuspendState` sin procesos externos.
- Interfaz en **español e inglés**: detecta el idioma del sistema, selector **ES · EN** y opción `--lang`.
- Atajos rápidos `15m`, `30m`, `1h` y `2h`.
- Botón **+5 min** para posponer durante la cuenta atrás.
- En el último minuto la ventana pasa al frente y suena un aviso.
- Lista blanca de acciones (`ALLOWED_ACTIONS`) y errores traducibles por código.
- `README.en.md` y pruebas nuevas (52 en total en esa versión).
- `packaging/install_deb.sh`: instala el `.deb` desde una carpeta temporal legible y evita el
  aviso de apt «couldn't be accessed by user '_apt'».
- Documentación ampliada: guía de uso, solución de problemas, guía de Windows, guía de
  contribución y plantillas de incidencias para GitHub.

### Cambiado
- El alcance pasa de «solo apagar» a «solo apagar o suspender»; revisión de seguridad actualizada.

## [0.1.0b2] — 2026-12-11

### Añadido
- Interfaz minimalista de una columna, con vistas de programación y de cuenta atrás.
- Mascota: gatito gris de ojos verdes con pecho y patas blancas, que se duerme mientras espera.
- Barra de progreso y aviso en rojo durante el último minuto.
- Atajos de teclado: Intro para programar y Esc para cancelar.
- Icono de la aplicación para el menú de Linux y para `OSleepy.exe`.
- Apagado en Windows con `shutdown /s /t 0` y flujo de GitHub Actions que genera `OSleepy.exe`.
- Pruebas automáticas de la interfaz.

### Cambiado
- Los errores se muestran dentro de la ventana, sin ventanas emergentes.

## [0.1.0b1] — 2026-12-11

### Añadido
- Primera beta para Linux (Ubuntu/Debian).
- Apagado dentro de un tiempo o a una hora concreta, con cuenta atrás y cancelación.
- Modo simulación `--dry-run`.
- Paquete `.deb`, revisión de seguridad y pruebas automáticas.
