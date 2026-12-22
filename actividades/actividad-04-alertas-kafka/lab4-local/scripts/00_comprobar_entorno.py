"""Parte 0 · Comprueba el entorno y elige el modo de trabajo: Kafka real o mini-broker local.

Uso:  python scripts/00_comprobar_entorno.py           (usa Kafka si responde)
      python scripts/00_comprobar_entorno.py --local   (fuerza el modo local, sin Docker)
"""
import argparse
import platform
import sys

from comun import BOOTSTRAP, FICHERO_MODO, LAKE_LAB3, color, titulo

ap = argparse.ArgumentParser()
ap.add_argument("--local", action="store_true", help="usar el mini-broker local en vez de Kafka")
args = ap.parse_args()

titulo("Lab 4 · Comprobación del entorno")
ok = True
print(f"Python ............ {platform.python_version()}", "✓" if sys.version_info >= (3, 9) else "✗ (necesitas 3.9 o superior)")
ok &= sys.version_info >= (3, 9)
try:
    import kafka
    print(f"kafka-python ...... {kafka.__version__}  ✓")
except ImportError:
    print("kafka-python ...... ✗  Ejecuta: pip install -r requirements.txt")
    ok = False
try:
    import duckdb
    print(f"DuckDB ............ {duckdb.__version__}  ✓")
except ImportError:
    print("DuckDB ............ ✗  Ejecuta: pip install -r requirements.txt")
    ok = False
if not ok:
    raise SystemExit("\nCorrige los puntos marcados con ✗ y vuelve a ejecutar este script.")

from buslib import KafkaBus  # noqa: E402

if args.local:
    modo = "local"
    print("Modo .............. local (lo has pedido con --local)")
else:
    print(f"Broker Kafka ...... probando {BOOTSTRAP} …", end=" ", flush=True)
    if KafkaBus(BOOTSTRAP).disponible():
        modo = "kafka"
        print(color("responde ✓", "verde"))
    else:
        modo = "local"
        print(color("no responde", "amarillo"))
        print("\n   No pasa nada: trabajarás con el mini-broker local, que funciona igual.")
        print("   Si quieres usar Kafka real: arranca Docker Desktop, ejecuta «docker compose up -d»,")
        print("   espera 15 segundos y vuelve a lanzar este script.")
FICHERO_MODO.write_text(modo, encoding="utf-8")

if LAKE_LAB3.exists():
    print(f"\nLago del Lab 3 .... {LAKE_LAB3}  ✓ (el Lab 4 escribirá en su zona bronze)")
else:
    print(color("\nLago del Lab 3 .... no encontrado junto a esta carpeta.", "amarillo"))
    print("                    Coloca recurso-lab3 y lab4-local en la misma carpeta para enlazarlos;")
    print("                    si no, el Lab 4 escribirá en lab4-local/lake.")
print(color(f"\nModo de trabajo: {modo.upper()}. Todo listo: continúa con la Parte 1.", "negrita"))
