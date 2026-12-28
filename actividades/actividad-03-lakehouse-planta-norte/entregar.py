"""Lab 3 de principio a fin: ejecuta los scripts, rellena las medidas y crea el PDF.

Uso (desde la carpeta de la actividad):
  uv run python entregar.py              ejecuta todo y crea el PDF
  uv run python entregar.py --solo-pdf   no ejecuta nada: rehace el PDF con el informe actual

Las reflexiones las escribís vosotros en reports/informe.md; este script no las toca.
"""

import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ.parents[1] / "herramientas"))

from informe import ErrorEntrega, captura, crear_pdf, ejecutar, extraer, rellenar, resumen  # noqa: E402

REPORTS = RAIZ / "reports"
INFORME = REPORTS / "informe.md"
PDF = REPORTS / "entrega-lab3.pdf"
PASOS = [
    ("00_comprobar_entorno", ["scripts/00_comprobar_entorno.py"]),
    ("01_mapreduce", ["scripts/01_mapreduce.py"]),
    ("02_generar_bronze", ["scripts/02_generar_bronze.py"]),
    ("03_explorar_bronze", ["scripts/03_explorar_bronze.py"]),
    ("04_bronze_a_silver", ["scripts/04_bronze_a_silver.py"]),
    ("05_silver_a_gold", ["scripts/05_silver_a_gold.py"]),
    ("06_catalogo", ["scripts/06_catalogo.py"]),
    ("30_preguntas_negocio", ["scripts/consulta.py", "consultas/30_preguntas_negocio.sql"]),
    ("07_medir", ["scripts/07_medir.py"]),
]
GOLD_DEL_KIT = {"dim_sensor", "dim_tiempo", "fact_lecturas_hora", "kpi_linea_hora"}


def comprobar_gold() -> None:
    """El script 05 borra lake/gold: avisa si hay tablas propias (p. ej. el reto R3)."""
    propias = [f.name for f in (RAIZ / "lake" / "gold").glob("*") if f.stem not in GOLD_DEL_KIT]
    if propias:
        raise ErrorEntrega(f"lake/gold tiene tablas vuestras que se borrarían: {', '.join(propias)}.\n"
                           "Cópialas fuera y repite con --forzar, o usa --solo-pdf.")


def tabla_resultados(s: dict[str, str]) -> str:
    bronze, silver, medir = s["02_generar_bronze"], s["04_bronze_a_silver"], s["07_medir"]

    def consulta(letra: str) -> tuple[str, str]:
        return (extraer(rf"^\s+{letra} · .*?([\d.]+) s\s", medir).replace(".", ","),
                extraer(rf"^\s+{letra} · .*? s\s+(\S+)", medir))

    a, b, c = consulta("A"), consulta("B"), consulta("C")
    filas = [
        ("Líneas escritas en bronze", extraer(r"Líneas escritas \.+ (\S+)", bronze)),
        ("Tamaño de bronze (MB) y n.º de ficheros", extraer(r"Tamaño bronze .*?\.+ (.+)$", silver)),
        ("Lecturas en cuarentena / duplicados eliminados",
         f"{extraer(r'Apartadas en cuarentena \.+ (\S+)', silver)} / "
         f"{extraer(r'Duplicados eliminados \.+ (\S+)', silver)}"),
        ("Lecturas válidas en silver", extraer(r"Lecturas válidas en silver \.+ (\S+)", silver)),
        ("Tamaño de silver (MB) y n.º de ficheros", extraer(r"Tamaño silver .*?\.+ (.+)$", silver)),
        ("Reducción bronze → silver (×)", extraer(r"Reducción \.+ (\S+)", silver).replace(".", ",")),
        ("Tiempo de la consulta en bronze (s)", f"{a[0]} s"),
        ("Tiempo de la consulta en silver (s) y ficheros leídos", f"{b[0]} s · ficheros: {b[1]}"),
        ("Tiempo de la consulta en gold (s)", f"{c[0]} s"),
    ]
    return "\n".join(["| Medida | Mi valor |", "|---|---|", *(f"| {m} | {v} |" for m, v in filas)])


def ejecutar_lab() -> None:
    salidas = {}
    for nombre, orden in PASOS:
        print(f"▶ {nombre}", flush=True)
        salidas[nombre] = ejecutar([sys.executable, *orden], RAIZ, REPORTS / "salidas" / f"{nombre}.txt")
    imagenes = []
    for nombre in ("04_bronze_a_silver", "07_medir"):
        captura(salidas[nombre], f"python scripts/{nombre}.py", REPORTS / "capturas" / f"{nombre}.png")
        imagenes.append(f"**Script {nombre[:2]}**\n\n![Salida de {nombre}.py](capturas/{nombre}.png)")
    rellenar(INFORME, {"resultados": tabla_resultados(salidas), "capturas": "\n\n".join(imagenes)})


def main() -> int:
    parser = argparse.ArgumentParser(description="Ejecuta el Lab 3 y crea el PDF de la entrega.")
    parser.add_argument("--solo-pdf", action="store_true", help="no ejecuta los scripts")
    parser.add_argument("--forzar", action="store_true", help="regenera lake/gold aunque tenga tablas propias")
    args = parser.parse_args()
    try:
        if not args.solo_pdf:
            if not args.forzar:
                comprobar_gold()
            ejecutar_lab()
        resumen(PDF, crear_pdf(INFORME, PDF))
    except ErrorEntrega as e:
        print(f"\n✗ {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
