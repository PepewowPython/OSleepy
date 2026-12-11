# Instalación de OSleepy (beta Linux)

## 1. Sistema compatible

- Ubuntu 22.04 LTS o superior, o Debian 12 (bookworm) o superior.
- Escritorio con sesión gráfica activa (GNOME, KDE, XFCE…).
- systemd (es el sistema de arranque por defecto en Ubuntu y Debian).

## 2. Paquetes necesarios

| Paquete | Para qué | Obligatorio |
|---|---|---|
| `python3` (≥ 3.10) | Ejecutar la aplicación | Sí |
| `python3-tk` | Interfaz gráfica (Tkinter) | Sí |
| `systemd` | Comando `systemctl poweroff` | Sí (ya viene instalado) |
| `dpkg-dev` | Herramientas para empaquetar (solo para desarrolladores) | Solo para construir el `.deb` |
| `git` | Clonar el repositorio | Opcional |
| `python3-pil` (Pillow) | Regenerar las imágenes de la mascota (`tools/render_assets.py`) | Solo para desarrolladores |

Instalación de los paquetes de ejecución:

```bash
sudo apt update
sudo apt install python3 python3-tk
```

Para construir el paquete `.deb` (desarrollo):

```bash
sudo apt install dpkg-dev git
```

## 3. Opción A — Paquete .deb (recomendada)

```bash
bash packaging/build_deb.sh      # genera dist/osleepy_0.1.0~b3_all.deb
bash packaging/install_deb.sh    # instala la app y sus dependencias (pide tu contraseña)
osleepy                          # o búscala en el menú de aplicaciones
```

`install_deb.sh` copia el paquete a una carpeta temporal antes de instalarlo. Si usas
`sudo apt install ./dist/...deb` directamente desde tu carpeta personal, la instalación
funciona igual, pero apt muestra el aviso «couldn't be accessed by user '_apt'»
(ver [SOLUCION_DE_PROBLEMAS.md](SOLUCION_DE_PROBLEMAS.md)).

Para actualizar a una versión nueva, repite los dos primeros comandos: apt sustituye la anterior.

Desinstalar:

```bash
sudo apt remove osleepy
```

## 4. Opción B — Ejecutar desde el código fuente

```bash
cd OSleepy
python3 -m osleepy              # interfaz normal
python3 -m osleepy --dry-run    # simulación: NO apaga el equipo
```

## 5. Permisos para apagar

OSleepy ejecuta `systemctl poweroff` **sin contraseña de administrador**. En Ubuntu y Debian
esto funciona para la sesión de escritorio que está activa (polkit lo permite para
usuarios locales). Si el sistema pide contraseña o devuelve un error, OSleepy mostrará
el mensaje correspondiente. **No** se debe ejecutar OSleepy con `sudo`.

## 6. Comprobar que todo funciona

```bash
python3 -m unittest                       # 52 pruebas automáticas (las de interfaz necesitan pantalla)
python3 -m osleepy --dry-run             # prueba manual sin apagar
```
