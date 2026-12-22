"""Utilidades compartidas por los scripts del Lab 3.

Rutas del lago de datos local. Cada carpeta equivale a un prefijo de Amazon S3:
    lake/bronze  ->  s3://planta-norte-lake/bronze
    lake/silver  ->  s3://planta-norte-lake/silver
    lake/gold    ->  s3://planta-norte-lake/gold
"""
import os
import time
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
LAKE = RAIZ / "lake"
BRONZE = LAKE / "bronze"
SILVER = LAKE / "silver"
GOLD = LAKE / "gold"
CATALOGO = LAKE / "catalogo.duckdb"   # hace el papel de AWS Glue Data Catalog

# Rutas con comodines que entiende DuckDB (como un prefijo de S3)
JSON_BRONZE = (BRONZE / "telemetria" / "**" / "*.jsonl").as_posix()
PARQUET_SILVER = (SILVER / "telemetria" / "**" / "*.parquet").as_posix()


def conectar(base=None):
    """Abre DuckDB. Sin argumento, en memoria; con CATALOGO, el catálogo persistente."""
    con = duckdb.connect(str(base) if base else ":memory:")
    con.execute("SET TimeZone = 'Europe/Madrid'")
    return con


def tamano(ruta: Path) -> int:
    """Bytes que ocupa una carpeta (o fichero) en disco."""
    ruta = Path(ruta)
    if ruta.is_file():
        return ruta.stat().st_size
    return sum(f.stat().st_size for f in ruta.rglob("*") if f.is_file())


def ficheros(ruta: Path, patron="*") -> int:
    return sum(1 for f in Path(ruta).rglob(patron) if f.is_file())


def mb(n_bytes: int) -> str:
    return f"{n_bytes / 1_000_000:,.1f} MB".replace(",", "X").replace(".", ",").replace("X", ".")


def num(n) -> str:
    return f"{n:,}".replace(",", ".")


class Cronometro:
    """with Cronometro('texto') as c: ...  ->  imprime los segundos al terminar."""

    def __init__(self, texto):
        self.texto = texto
        self.segundos = 0.0

    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.segundos = time.perf_counter() - self.t0
        print(f"   ⏱  {self.texto}: {self.segundos:.2f} s")


def titulo(texto):
    print("\n" + "=" * 70 + f"\n{texto}\n" + "=" * 70)


def comprobar_bronze():
    if not (BRONZE / "telemetria").exists():
        raise SystemExit("No encuentro lake/bronze. Ejecuta antes: python scripts/02_generar_bronze.py")


def comprobar_silver():
    if not (SILVER / "telemetria").exists():
        raise SystemExit("No encuentro lake/silver. Ejecuta antes: python scripts/04_bronze_a_silver.py")


os.chdir(RAIZ)
