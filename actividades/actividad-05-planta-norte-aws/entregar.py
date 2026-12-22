"""Lab 5: comprueba las capturas y crea el PDF de la entrega.

Uso (desde la carpeta de la actividad):
  uv run python entregar.py

No ejecuta nada en AWS: el laboratorio se hace a mano en la consola del Learner Lab.
Las medidas y las reflexiones se escriben en reports/informe.md; este script no lo toca.
"""

import argparse
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ.parents[1] / "herramientas"))

from informe import ErrorEntrega, crear_pdf, resumen  # noqa: E402

REPORTS = RAIZ / "reports"
INFORME = REPORTS / "informe.md"
PDF = REPORTS / "entrega-lab5.pdf"


def capturas_que_faltan() -> list[str]:
    """Imágenes citadas en el informe que aún no existen."""
    rutas = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", INFORME.read_text(encoding="utf-8"))
    return [r for r in rutas if not (REPORTS / r).is_file()]


def main() -> int:
    parser = argparse.ArgumentParser(description="Crea el PDF de la entrega del Lab 5.")
    parser.add_argument("--solo-pdf", action="store_true", help="igual que sin opciones, como en los demás labs")
    parser.parse_args()
    try:
        faltan = [f"Captura → reports/{r}" for r in capturas_que_faltan()]
        resumen(PDF, crear_pdf(INFORME, PDF) + faltan)
    except ErrorEntrega as e:
        print(f"\n✗ {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
