#!/bin/sh
# Lanzador de OSleepy. Usa -I (modo aislado): ignora PYTHONPATH y el directorio
# actual, así nunca se carga un módulo "osleepy" colocado en otra carpeta.
exec /usr/bin/python3 -I -c 'import sys; sys.path.insert(0, "/usr/lib/osleepy"); from osleepy.__main__ import main; raise SystemExit(main(sys.argv[1:]))' "$@"
