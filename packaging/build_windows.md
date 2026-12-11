# Construir OSleepy.exe en Windows

Con Python 3.10+ instalado en Windows (marcar "Add python.exe to PATH"):

```bat
python -m pip install pyinstaller
python -m unittest
python -m PyInstaller --onefile --windowed --noconfirm --name OSleepy --paths . packaging\windows_entry.py
```

El ejecutable queda en `dist\OSleepy.exe`.

Alternativa sin Windows local: ejecutar el flujo de GitHub Actions
`.github/workflows/build-windows.yml` (botón "Run workflow") y descargar el artefacto `OSleepy-windows`.
