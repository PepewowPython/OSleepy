# OSleepy en Windows (beta en pruebas)

> ⚠️ La versión de Windows **aún no se ha probado en un equipo Windows real**. Pruébala antes en
> una máquina virtual o usa el modo simulación.

## Requisitos

- Windows 10 u 11 (64 bits).
- No necesita Python ni instalación: `OSleepy.exe` es un único archivo.

## Opción A: descargar el ejecutable generado por GitHub

**Lo más fácil:** descarga `OSleepy.exe` desde la página de **Releases** del repositorio.

Para una compilación más reciente que la última release:

1. Entra en la pestaña **Actions** del repositorio y abre el flujo **Build**.
2. Abre la ejecución más reciente con ✅.
3. En **Artifacts**, descarga **OSleepy-windows** (es un `.zip` con `OSleepy.exe`).

Notas:
- Para descargar artefactos hay que haber iniciado sesión en GitHub.
- GitHub borra los artefactos a los 90 días. Para lanzar un build nuevo, pulsa **Run workflow**
  (requiere permisos de escritura en el repositorio) o publica una etiqueta `v*`.

## Opción B: construirlo tú

Con Python 3.10+ instalado (marca «Add python.exe to PATH» al instalarlo):

```bat
git clone https://github.com/PepewowPython/OSleepy.git
cd OSleepy
python -m pip install pyinstaller pillow
python -m unittest
python -m PyInstaller --onefile --windowed --noconfirm --name OSleepy --icon packaging\osleepy.png --paths . packaging\windows_entry.py
```

El ejecutable queda en `dist\OSleepy.exe`.

## Primer arranque: SmartScreen

El ejecutable no está firmado digitalmente, así que Windows puede mostrar «Windows protegió su
PC». Pulsa **Más información → Ejecutar de todas formas** solo si lo obtuviste de este repositorio
o lo construiste tú.

## Cómo apaga y suspende en Windows

- **Apagar:** ejecuta `shutdown.exe /s /t 0`, con argumentos fijos y sin shell. Es el mismo
  apagado que el del menú Inicio.
- **Suspender:** llama directamente a la función `SetSuspendState` de Windows (`powrprof.dll`),
  sin lanzar ningún programa.

Ninguna de las dos necesita permisos de administrador para el usuario que ha iniciado sesión.

> ⚠️ **Hibernación:** si la hibernación está activada, Windows puede **hibernar** en lugar de
> suspender. Para que suspenda, desactívala en un `cmd` como administrador con
> `powercfg /hibernate off` (es una decisión tuya; OSleepy no la cambia).

## Probar sin apagar

Desde `cmd`, en la carpeta del ejecutable:

```bat
OSleepy.exe --dry-run
```

## Diferencias con Linux

| | Linux | Windows |
|---|---|---|
| Apagar | `systemctl poweroff` | `shutdown /s /t 0` |
| Suspender | `systemctl suspend` | API `SetSuspendState` |
| Idioma | Variables `LANGUAGE` / `LANG` | Configuración regional de Windows |
| Instalación | Paquete `.deb` | Ejecutable portable |
| Estado | Beta probada | Beta **sin probar en equipo real** |
