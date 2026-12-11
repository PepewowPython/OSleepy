# Cómo contribuir a OSleepy

¡Gracias por tu interés! Antes de proponer un cambio, ten en cuenta la regla principal.

## La regla principal: solo apagar o suspender

OSleepy hace **una sola cosa**: programar el apagado o la suspensión del equipo. Por eso **no se
aceptan** cambios que:

- Añadan otras acciones del sistema (reiniciar, hibernar, cerrar sesión, ejecutar comandos…)
  o amplíen `ALLOWED_ACTIONS`.
- Pasen texto del usuario a un comando, o usen `shell=True`, `os.system`, `eval` o `exec`.
- Lean o escriban archivos, o usen la red más allá de la búsqueda de versiones de `updates.py`
  (o `UpdateChecker.kt` en Android), o hagan que la app descargue o instale algo.
- En Android, pidan permisos nuevos o amplíen las políticas de `device_admin.xml`.
- Añadan dependencias de terceros en tiempo de ejecución.

Sí son bienvenidos: mejoras de interfaz y accesibilidad, **nuevos idiomas**, soporte de plataformas,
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
- [ ] Si tocaste `actions.py`, explicas por qué en el PR y la lista blanca sigue intacta.
- [ ] Si añadiste textos, existen en **todos** los idiomas de `osleepy/i18n.py` (lo comprueba `test_i18n.py`).
- [ ] Si cambiaste la mascota, regeneraste las imágenes con `python3 tools/render_assets.py`.
- [ ] Actualizaste la documentación y la sección «Sin publicar» de `CHANGELOG.md`.
- [ ] Revisaste la lista de verificación de [docs/SEGURIDAD.md](docs/SEGURIDAD.md).

## Estilo

- Python 3.10+, solo biblioteca estándar (más Tkinter).
- Textos de la interfaz siempre a través de `i18n.py` (nunca texto fijo en `gui.py`).
- Documentación en español; el resumen en inglés vive en `README.en.md`.
- La lógica sin efectos va en `core.py`; lo que toca el sistema, solo en `actions.py`; la red, solo en `updates.py`.
- Si cambias la lógica de tiempos, cámbiala igual en `android/.../Schedule.kt` (mismas reglas y códigos de error).
- Para publicar una versión, sigue [docs/PUBLICAR_VERSION.md](docs/PUBLICAR_VERSION.md).
- `osleepy/images.py` se genera: no lo edites a mano.

## Añadir un idioma

1. Copia el diccionario `"en"` de `osleepy/i18n.py` con el código nuevo (p. ej. `"fr"`) y tradúcelo.
2. Añade el código a `SUPPORTED` y su etiqueta a `LANGUAGE_NAMES`.
3. Si hace falta, añade el nombre de Windows a `_WINDOWS_NAMES` (p. ej. `"french": "fr"`).
4. Ejecuta `python3 -m unittest`.

## Informar de errores

Usa la plantilla **Informe de error** de las incidencias de GitHub. Si encuentras un problema de
seguridad, descríbelo sin publicar detalles explotables y lo atenderemos con prioridad.
