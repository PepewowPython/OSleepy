# Registro de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).
Versiones según [PEP 440](https://peps.python.org/pep-0440/) (`0.1.0b2` = beta 2 de la 0.1.0).
En Debian la beta se escribe `0.1.0~b2`.

## [Sin publicar]

### Añadido
- `packaging/install_deb.sh`: instala el `.deb` desde una carpeta temporal legible y evita el
  aviso de apt «couldn't be accessed by user '_apt'».
- Documentación ampliada: guía de uso, solución de problemas, guía de Windows, guía de
  contribución y plantillas de incidencias para GitHub.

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
