# OSleepy para Android (beta)

## Qué hace en el móvil

Android **no permite** que una aplicación normal apague o suspenda el teléfono: eso exige permisos
de sistema o root. Por eso, en el móvil OSleepy es un **temporizador de sueño**. Al terminar:

| Opción | Qué hace | Permiso que necesita |
|---|---|---|
| **Pausar música y vídeos** | Envía la orden «pausa» al reproductor activo y toma el foco de audio, de modo que las apps que siguen las normas de Android se detienen | Ninguno |
| **Apagar la pantalla** | Apaga y bloquea la pantalla, como al pulsar el botón de encendido | Administrador de dispositivo (solo la política «bloquear pantalla») |

Puedes activar una opción o las dos. Lo demás funciona igual que en escritorio:

- Modos **Dentro de** (`30m`, `1h30m`, `90`) y **A las** (`23:00`), con atajos `15m` · `30m` · `1h` · `2h`.
- Cuenta atrás en la app **y en la notificación**, con botones **+5 min** y **Cancelar**.
- Funciona con la app cerrada y con el móvil en reposo (usa alarmas del sistema).
- Idioma **ES · EN** (por defecto, el del móvil). En el móvil, el idioma elegido **sí se guarda**.
- Gatito despierto o dormido, como en escritorio.
- **Buscar actualizaciones** (ver más abajo).

## Requisitos

- Android 8.0 (API 26) o superior.

## Instalar el APK

1. Descarga `OSleepy-<versión>.apk` desde la página de **Releases** del repositorio
   (o desde el artefacto **OSleepy-android** del workflow **Build** en la pestaña Actions).
2. Ábrelo en el móvil. Android pedirá permitir **instalar apps de origen desconocido** para el
   navegador o el gestor de archivos que uses: acéptalo solo para esta instalación.
3. Pulsa **Instalar**. Play Protect puede avisar porque la app no viene de Google Play: elige
   **Instalar de todas formas** si la descargaste de este repositorio.

> Para actualizar, instala el APK nuevo encima del anterior. Solo funciona si ambos están firmados
> con la misma clave (ver [PUBLICAR_VERSION.md](PUBLICAR_VERSION.md)). Si Android dice «La app no se
> ha instalado», desinstala la versión anterior y vuelve a intentarlo.

## Permisos, uno por uno

| Permiso | Para qué | Cuándo se pide |
|---|---|---|
| Notificaciones | Mostrar la cuenta atrás y los botones +5 min / Cancelar | Al iniciar el primer temporizador (Android 13+) |
| Alarmas exactas | Terminar a la hora exacta aunque el móvil esté en reposo | Si falta, la app muestra «Para mayor precisión, permite las alarmas…»; sin él puede retrasarse unos minutos |
| Administrador de dispositivo | Solo para **Apagar la pantalla** | Al activar esa opción |
| Internet | Solo para buscar versiones nuevas | Concedido al instalar |

OSleepy no pide ubicación, contactos, almacenamiento, micrófono ni cámara.

### Administrador de dispositivo

- La app declara **una única política**: `force-lock` (bloquear la pantalla). No puede borrar
  datos, cambiar contraseñas ni ver nada del móvil.
- Al **desactivar** «Apagar la pantalla», OSleepy retira el permiso automáticamente.
- Tras el bloqueo, algunos móviles piden el **PIN o patrón** en lugar de la huella la siguiente vez.
- Para desinstalar con el permiso activo: desactiva la opción en la app, o ve a
  **Ajustes → Seguridad → Apps de administración de dispositivos** y quita OSleepy.

## Buscar actualizaciones

- Al abrir la app se consulta, en segundo plano, la lista de releases del repositorio en GitHub.
- Si hay una versión más nueva, aparece arriba «Nueva versión X · descargar», que abre la página de
  la release en el navegador. **La app no descarga ni instala nada por su cuenta.**
- El enlace «buscar actualizaciones» del pie hace la comprobación a mano y dice si estás al día.

## Limitaciones conocidas

- No puede apagar ni suspender el teléfono (limitación de Android).
- Algunas apps de música no respetan la orden de pausa ni el foco de audio.
- Algunos fabricantes (Xiaomi, Huawei, Samsung…) cierran apps en segundo plano de forma agresiva;
  si el temporizador no termina, excluye OSleepy del ahorro de batería.
- Lo programado se pierde si el móvil se reinicia.
- Aún no se ha probado en dispositivos reales: la beta se ha compilado y probado de forma
  automática en GitHub Actions.

## Compilar el APK tú mismo

Necesitas JDK 17, el SDK de Android (o Android Studio) y Gradle 8.11:

```bash
gradle -p android testDebugUnitTest assembleRelease
# APK en android/app/build/outputs/apk/release/app-release.apk
```

Sin las variables de firma (ver [PUBLICAR_VERSION.md](PUBLICAR_VERSION.md)), el APK se firma con la
clave de depuración de tu equipo.

## Estructura del código

| Archivo | Responsabilidad |
|---|---|
| `MainActivity.kt` | Interfaz: opciones, modos, atajos, cuenta atrás, idioma y actualizaciones |
| `Schedule.kt` | Lógica pura (mismos formatos y límites que `osleepy/core.py`) |
| `SleepScheduler.kt` | Estado, alarmas exactas y notificación con cuenta atrás |
| `SleepReceiver.kt` | Recibe la alarma y los botones de la notificación |
| `SleepActions.kt` | Las únicas acciones: pausar audio y bloquear pantalla |
| `AdminReceiver.kt` | Receptor del administrador de dispositivo |
| `UpdateChecker.kt`, `Version.kt` | Consulta de releases y comparación de versiones |
| `Lang.kt` | Idioma de la app |
