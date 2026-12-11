"""Punto de entrada para el ejecutable de Windows (PyInstaller).

PyInstaller no admite importaciones relativas desde el script principal,
por eso se usa este archivo y no osleepy/__main__.py directamente.
"""

import sys

from osleepy.__main__ import main

if __name__ == "__main__":
    sys.exit(main())
