"""Línea de comandos de la actividad: PYTHONPATH=src python -m paquete_actividad [ruta]."""

import argparse
import sys
from pathlib import Path

CARPETA_ACTIVIDAD = Path(__file__).resolve().parents[2]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="<Qué hace>")
    parser.add_argument("ruta", nargs="?", type=Path,
                        default=CARPETA_ACTIVIDAD / "data" / "raw" / "<archivo>")
    args = parser.parse_args(argv)
    if not args.ruta.is_file():
        print(f"ERROR: no se encuentra {args.ruta}", file=sys.stderr)
        return 1
    # Llama aquí a las funciones de lectura, limpieza y métricas.
    return 0


if __name__ == "__main__":
    sys.exit(main())
