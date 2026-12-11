"""Punto de entrada: `python3 -m osleepy [--dry-run]`."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from . import __version__


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="osleepy", description="Programa el apagado de tu equipo."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="simula el apagado: muestra el aviso pero NO apaga el equipo",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    try:
        from . import gui  # Tkinter solo se importa al abrir la interfaz.
    except ImportError:
        print("Falta Tkinter. En Ubuntu/Debian instala: sudo apt install python3-tk", file=sys.stderr)
        return 1

    gui.run(dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
