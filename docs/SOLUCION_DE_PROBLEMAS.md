# Solución de problemas

## Instalación en Linux

### `Notice: Download is performed unsandboxed as root ... couldn't be accessed by user '_apt'`

**No es un error**: el paquete se instala bien.

- **Causa:** `apt` lee los paquetes locales con su usuario sin privilegios `_apt`. Si el `.deb`
  está dentro de tu carpeta personal (que en Ubuntu tiene permisos `750`), `_apt` no puede
  leerlo y `apt` lo lee como root.
- **Solución:** instala con el script incluido, que copia el paquete a una carpeta temporal
  legible antes de instalarlo:

  ```bash
  bash packaging/install_deb.sh
  ```

  O, a mano:

  ```bash
  cp dist/osleepy_*_all.deb /tmp/ && sudo apt install /tmp/osleepy_*_all.deb
  ```

### `sudo: Authentication failed, try again.`

La contraseña se escribió mal. Vuelve a escribirla; mientras la escribes no se ve nada en pantalla.

### `E: Unsupported file ./dist/... given on commandline`

Falta `./` o la ruta es incorrecta. Usa `sudo apt install ./dist/osleepy_0.1.0~b3_all.deb` o el
script `packaging/install_deb.sh`.

### OSleepy no aparece en el menú de aplicaciones

Cierra la sesión y vuelve a entrar, o ejecuta `osleepy` desde una terminal. Comprueba que está
instalado con `dpkg -s osleepy`.

## Al abrir la aplicación

### `Falta Tkinter. En Ubuntu/Debian instala: sudo apt install python3-tk`

Estás ejecutando OSleepy desde el código sin la interfaz gráfica de Python. Instálala:

```bash
sudo apt install python3-tk
```

(Si instalas con el `.deb`, se instala sola.)

### La ventana no se abre al ejecutar por SSH o en un servidor

OSleepy necesita un escritorio. No funciona en sesiones sin pantalla.

## Al llegar la hora

### `El sistema rechazó la acción (código 1). Comprueba que tu sesión esté activa.`

polkit no ha autorizado el apagado o la suspensión. Suele pasar si:

- Hay **otros usuarios con sesión iniciada** en el equipo. polkit pide entonces contraseña de administrador.
- La sesión no es local ni está activa (escritorio remoto, pantalla bloqueada por otro usuario…).

Prueba a ejecutar `systemctl poweroff` (o `systemctl suspend`) en una terminal: si te pide
contraseña, el problema es de la configuración de polkit del sistema, no de OSleepy.

### No se suspende, o el equipo se despierta enseguida

- Prueba `systemctl suspend` en una terminal. Si tampoco funciona, es un problema del equipo
  o del controlador (BIOS/UEFI, tarjeta gráfica), no de OSleepy.
- Algunos dispositivos USB (ratones, teclados inalámbricos) despiertan el equipo al instante.
- En Windows, si hiberna en lugar de suspender, ver [WINDOWS.md](WINDOWS.md).

### `Windows no pudo suspender el equipo.`

Windows rechazó la suspensión, por ejemplo porque el equipo no la admite o una directiva la
bloquea. Comprueba con **Inicio → Encendido → Suspender** que funciona a mano.

### `No se encontró 'systemctl'. OSleepy necesita systemd.`

Tu distribución no usa systemd. Esta beta solo es compatible con sistemas basados en systemd
(Ubuntu, Debian y derivadas).

### La interfaz sale en otro idioma

OSleepy usa el idioma del sistema y, si no es español ni inglés, inglés. Cámbialo con **ES · EN**
o ábrelo con `osleepy --lang es`.

### El equipo no se apagó

- ¿Cerraste OSleepy? El apagado se cancela al cerrar.
- ¿Estaba en modo simulación (`--dry-run`)? Lo indica el pie de la ventana.
- ¿Apareció un mensaje en rojo? Búscalo en esta página.
- Alguna aplicación con cambios sin guardar puede retrasar o bloquear el apagado.

## Windows

### «Windows protegió su PC» (SmartScreen)

`OSleepy.exe` todavía no está firmado digitalmente. Pulsa **Más información → Ejecutar de todas
formas** solo si lo descargaste de este repositorio. Ver [WINDOWS.md](WINDOWS.md).

### El antivirus marca `OSleepy.exe`

Los ejecutables creados con PyInstaller a veces dan falsos positivos. Puedes construir el `.exe`
tú mismo desde el código ([WINDOWS.md](WINDOWS.md)) y comprobarlo.

## ¿No está tu problema?

Abre una incidencia en GitHub con la plantilla «Informe de error». Incluye tu sistema, la versión
(`osleepy --version`) y el mensaje exacto.
