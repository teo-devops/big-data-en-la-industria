"""Ejecuta SQL contra el catálogo del lago.

Ejemplos:
  python scripts/consulta.py "SELECT * FROM kpi_linea_hora LIMIT 5"
  python scripts/consulta.py consultas/30_preguntas_negocio.sql
"""
import sys
from pathlib import Path

from comun import CATALOGO, conectar
from sqlrun import ejecutar

if not CATALOGO.exists():
    raise SystemExit("Primero crea el catálogo: python scripts/06_catalogo.py")
if len(sys.argv) < 2:
    raise SystemExit(__doc__)
con = conectar(CATALOGO)
arg = sys.argv[1]
if arg.endswith(".sql") and Path(arg).exists():
    ejecutar(con, arg, mostrar=True)
else:
    con.sql(arg).show(max_rows=40)
