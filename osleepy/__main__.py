"""Punto de entrada: `python3 -m osleepy [--dry-run] [--lang es|en]`."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from . import __version__, i18n


def main(argv: Sequence[str] | None = None) -> int:
    tr = i18n.Translator()
    parser = argparse.ArgumentParser(prog="osleepy", description=tr.t("cli.description"))
    parser.add_argument("--dry-run", action="store_true", help=tr.t("cli.dry_run"))
    parser.add_argument("--lang", choices=i18n.SUPPORTED, help=tr.t("cli.lang"))
    parser.add_argument("--no-update-check", action="store_true", help=tr.t("cli.no_update_check"))
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    try:
        from . import gui  # Tkinter solo se importa al abrir la interfaz.
    except ImportError:
        print(tr.t("cli.no_tk"), file=sys.stderr)
        return 1

    gui.run(dry_run=args.dry_run, language=args.lang, update_check=not args.no_update_check)
    return 0


if __name__ == "__main__":
    sys.exit(main())
