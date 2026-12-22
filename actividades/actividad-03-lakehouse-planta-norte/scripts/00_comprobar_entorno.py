"""Parte 0 · Comprueba que la laptop está lista para el Lab 3."""
import platform
import shutil
import sys

from comun import RAIZ, conectar, titulo

titulo("Lab 3 · Comprobación del entorno")
ok = True

print(f"Python ............ {platform.python_version()}", end="")
if sys.version_info < (3, 9):
    print("  ✗ (se necesita 3.9 o superior)")
    ok = False
else:
    print("  ✓")

try:
    import duckdb
    print(f"DuckDB ............ {duckdb.__version__}  ✓")
    con = conectar()
    r = con.execute("SELECT 'hola, lakehouse' AS saludo").fetchall()[0][0]
    print(f"Consulta de prueba  {r}  ✓")
except Exception as e:  # noqa: BLE001
    print(f"DuckDB ............ ✗ ({e}). Ejecuta: pip install -r requirements.txt")
    ok = False

libre = shutil.disk_usage(RAIZ).free / 1e9
print(f"Disco libre ....... {libre:.1f} GB", "✓" if libre > 2 else "✗ (deja al menos 2 GB libres)")
ok = ok and libre > 2

print("\nTodo listo: continúa con la Parte 1." if ok else "\nRevisa los puntos marcados con ✗ (sección «Solución de problemas» de la guía).")
