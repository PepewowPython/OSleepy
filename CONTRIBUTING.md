# Cómo contribuir a OSleepy

¡Gracias por tu interés! Antes de proponer un cambio, ten en cuenta la regla principal.

## La regla principal: solo apagar

OSleepy hace **una sola cosa**: programar el apagado del equipo. Por eso **no se aceptan**
cambios que:

- Añadan otras acciones del sistema (reiniciar, suspender, cerrar sesión, ejecutar comandos…).
- Pasen texto del usuario a un comando, o usen `shell=True`, `os.system`, `eval` o `exec`.
- Lean o escriban archivos, o usen la red.
- Añadan dependencias de terceros en tiempo de ejecución.

Sí son bienvenidos: mejoras de interfaz y accesibilidad, traducciones, soporte de plataformas,
documentación, pruebas y correcciones.

## Preparar el entorno

```bash
git clone https://github.com/PepewowPython/OSleepy.git
cd OSleepy
sudo apt install python3 python3-tk python3-pil
python3 -m unittest -v
python3 -m osleepy --dry-run
```

## Antes de abrir un *pull request*

- [ ] `python3 -m unittest` pasa completo.
- [ ] Probaste tu cambio con `--dry-run`.
- [ ] Si tocaste `actions.py`, explicas por qué en el PR y sigue habiendo un único comando fijo.
- [ ] Si cambiaste la mascota, regeneraste las imágenes con `python3 tools/render_assets.py`.
- [ ] Actualizaste la documentación y la sección «Sin publicar» de `CHANGELOG.md`.
- [ ] Revisaste la lista de verificación de [docs/SEGURIDAD.md](docs/SEGURIDAD.md).

## Estilo

- Python 3.10+, solo biblioteca estándar (más Tkinter).
- Textos de la interfaz y documentación en español.
- La lógica sin efectos va en `core.py`; lo que toca el sistema, solo en `actions.py`.
- `osleepy/images.py` se genera: no lo edites a mano.

## Informar de errores

Usa la plantilla **Informe de error** de las incidencias de GitHub. Si encuentras un problema de
seguridad, descríbelo sin publicar detalles explotables y lo atenderemos con prioridad.
