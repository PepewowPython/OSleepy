<p align="center"><img src="assets/mascota.png" width="180" alt="Mascota de OSleepy: gatito gris de ojos verdes"></p>

# OSleepy

Temporizador para **programar el apagado de tu equipo**, con una interfaz minimalista
y un gatito gris de mascota que se duerme mientras espera la hora del apagado.

<p align="center"><img src="assets/captura.png" alt="Interfaz de OSleepy: programación, cuenta atrás y aviso final"></p>

> **Estado: beta 0.1.0b2 — solo Linux (Debian / Ubuntu).**
> La versión para Windows está planificada para después (ver [docs/ROADMAP.md](docs/ROADMAP.md)).

## ¿Qué hace?

- Programa un apagado **dentro de un tiempo** (`30m`, `1h30m`, `90`) o **a una hora concreta** (`23:00`).
- Muestra una cuenta atrás grande con barra de progreso y la pone en rojo durante el último minuto.
- Teclas: **Intro** programa, **Esc** cancela.
- Permite **cancelar** el apagado en cualquier momento.
- Hace **una sola cosa** en el sistema: ejecutar `systemctl poweroff`. No lee ni escribe archivos, no usa red y no puede ejecutar comandos introducidos por el usuario.

## Uso rápido

```bash
python3 -m osleepy              # abre la interfaz
python3 -m osleepy --dry-run    # simula el apagado sin apagar el equipo (para probar)
```

## Documentación

- [Instalación y paquetes necesarios](docs/INSTALACION.md)
- [Documentación técnica](docs/DOCUMENTACION_TECNICA.md)
- [Revisión de seguridad](docs/SEGURIDAD.md)
- [Hoja de ruta (Windows y mejoras)](docs/ROADMAP.md)

## Requisitos

- Ubuntu 22.04+ / Debian 12+ con escritorio y sesión gráfica.
- Python 3.10 o superior, Tkinter (`python3-tk`) y systemd.

## Limitaciones de la beta

- OSleepy debe **seguir abierto** para que el apagado se ejecute (si lo cierras, se pide confirmación y el apagado se cancela).
- Solo hay **un** apagado programado a la vez.
- Un apagado programado **no sobrevive** a un reinicio del equipo.

## Licencia

MIT (ver [LICENSE](LICENSE)).
