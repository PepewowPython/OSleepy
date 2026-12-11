# Hoja de ruta

## 0.1.0b3 — Beta Linux (actual)

- Acción **Suspender** además de Apagar (Linux: `systemctl suspend`; Windows: `SetSuspendState`).
- Interfaz en **español e inglés**, con detección del idioma del sistema, selector y `--lang`.
- Atajos `15m` · `30m` · `1h` · `2h`, botón **+5 min** y ventana al frente con aviso en el último minuto.

## 0.1.0b2 — Beta Linux

- Apagado en X minutos o a una hora HH:MM, con cancelación y cuenta atrás.
- Modo `--dry-run` para pruebas.
- Paquete `.deb` para Ubuntu/Debian.

## 0.2.0 — Beta Windows (en curso)

Ya añadido: acción `shutdown /s /t 0` en `actions.py` (con prueba), entrada para PyInstaller
(`packaging/windows_entry.py`) y flujo de GitHub Actions (`.github/workflows/build-windows.yml`)
que genera `OSleepy.exe`. Falta probarlo en Windows 10/11.

Objetivo: misma funcionalidad y mismos límites de alcance en Windows 10/11.

| Tarea | Detalle |
|---|---|
| Acción de apagado | `shutdown.exe /s /t 0` con lista de argumentos fija y sin shell (mismo criterio que `actions.py`) |
| Cancelación | `shutdown.exe /a` solo mientras el apagado esté pendiente |
| Interfaz | Mismo código `core.py`; adaptar `gui.py` si hace falta (estilo nativo) |
| Empaquetado | Ejecutable con PyInstaller + instalador (Inno Setup o MSI) |
| Permisos | Comprobar si `shutdown /s` requiere privilegios en Windows 11 y documentarlo |
| Seguridad | Repetir `docs/SEGURIDAD.md` para la rama Windows y ampliar `test_security.py` |
| Pruebas | Máquina virtual Windows 10 y 11 |

## Mejoras posteriores (sin fecha)

- Persistencia: programar con un temporizador de usuario de systemd (`systemd-run --user --on-calendar`)
  para que el apagado no dependa de tener la aplicación abierta.
- Icono en la bandeja del sistema con la cuenta atrás.
- Firma digital de los paquetes y publicación de sumas SHA-256.
- Recordar el idioma elegido entre sesiones (requiere un archivo de configuración: revisar antes
  en `SEGURIDAD.md`).
- Más idiomas (portugués, francés…).
