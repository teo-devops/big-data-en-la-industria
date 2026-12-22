"""Hace desde la terminal lo que la guía hace en las consolas de Glue y Athena.

Uso (desde la carpeta de la actividad):
  uv run python consola_aws.py crawler planta-norte        lanza un crawler y espera
  uv run python consola_aws.py athena athena/03_medir.sql  ejecuta las consultas y mide
  uv run python consola_aws.py athena athena/05_reto.sql --hora 19

Guarda las salidas de Athena en reports/salidas/. Las capturas se hacen en la consola:
las consultas aparecen en Athena > Recent queries, con sus datos escaneados.
"""

import argparse
import re
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "scripts"))

from comun import bucket, cliente  # noqa: E402

SALIDAS = RAIZ / "reports" / "salidas"
USD_POR_TB = 5
MINIMO_BYTES = 10_000_000  # Athena cobra al menos 10 MB por consulta
CONSULTAS_AL_MES = 200 * 30
MAX_FILAS = 30


def sentencias(sql: str) -> list[str]:
    """Quita los comentarios (algunos llevan «;») y separa las sentencias."""
    return [s.strip() for s in re.sub(r"--.*", "", sql).split(";") if s.strip()]


def coste(bytes_leidos: int) -> float:
    return max(bytes_leidos, MINIMO_BYTES) / 1e12 * USD_POR_TB


def lanzar_crawler(nombre: str) -> None:
    glue = cliente("glue")
    glue.start_crawler(Name=nombre)
    print(f"▶ crawler {nombre} (1-2 minutos)", flush=True)
    while (crawler := glue.get_crawler(Name=nombre)["Crawler"])["State"] != "READY":
        time.sleep(5)
    ultimo = crawler["LastCrawl"]
    if ultimo["Status"] != "SUCCEEDED":
        raise SystemExit(f"✗ {ultimo['Status']}: {ultimo.get('ErrorMessage', 'sin detalle')}")
    paginas = glue.get_paginator("get_tables").paginate(DatabaseName=crawler["DatabaseName"])
    print("✓ Tablas en el catálogo:", ", ".join(t["Name"] for p in paginas for t in p["TableList"]))


def ejecutar(athena, sql: str, destino: str) -> str:
    """Ejecuta una sentencia, espera y devuelve el resultado con sus medidas."""
    qid = athena.start_query_execution(QueryString=sql, ResultConfiguration={"OutputLocation": destino})["QueryExecutionId"]
    while True:
        q = athena.get_query_execution(QueryExecutionId=qid)["QueryExecution"]
        if q["Status"]["State"] in ("SUCCEEDED", "FAILED", "CANCELLED"):
            break
        time.sleep(1)
    if q["Status"]["State"] != "SUCCEEDED":
        raise SystemExit(f"✗ {q['Status'].get('StateChangeReason', q['Status']['State'])}\n\n{sql}")
    filas = athena.get_query_results(QueryExecutionId=qid, MaxResults=MAX_FILAS + 1)["ResultSet"]["Rows"]
    lineas = [" | ".join(c.get("VarCharValue", "") for c in f.get("Data", [])) for f in filas]
    if q["StatementType"] == "DML":
        medidas = q["Statistics"]
        leidos, ms = medidas.get("DataScannedInBytes", 0), medidas.get("EngineExecutionTimeInMillis", 0)
        lineas += ["", f"Tiempo: {ms / 1000:.2f} s · Escaneado: {leidos / 1e6:.3f} MB · "
                       f"Coste: {coste(leidos):.6f} USD · {CONSULTAS_AL_MES} veces al mes: "
                       f"{coste(leidos) * CONSULTAS_AL_MES:.2f} USD"]
    return "\n".join([sql, "", *lineas])


def lanzar_consultas(fichero: Path, hora: str | None) -> None:
    nombre_bucket = bucket()
    sql = fichero.read_text(encoding="utf-8").replace("TU_BUCKET", nombre_bucket)
    if hora:
        sql = sql.replace("hora = '19'", f"hora = '{hora}'")
    athena, bloques = cliente("athena"), []
    SALIDAS.mkdir(parents=True, exist_ok=True)
    salida = SALIDAS / f"athena_{fichero.stem}.txt"
    for sentencia in sentencias(sql):
        bloques.append(ejecutar(athena, sentencia, f"s3://{nombre_bucket}/athena-resultados/"))
        print(bloques[-1], "\n" + "-" * 70, flush=True)
        salida.write_text(f"\n\n{'-' * 70}\n".join(bloques) + "\n", encoding="utf-8")
    print(f"✓ Guardado en {salida.relative_to(RAIZ)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Lanza crawlers de Glue y consultas de Athena.")
    orden = parser.add_subparsers(dest="orden", required=True)
    orden.add_parser("crawler").add_argument("nombre")
    consultas = orden.add_parser("athena")
    consultas.add_argument("fichero", type=Path)
    consultas.add_argument("--hora", help="hora UTC con datos, para las consultas del reto R2")
    args = parser.parse_args()
    if args.orden == "crawler":
        lanzar_crawler(args.nombre)
    else:
        lanzar_consultas(args.fichero, args.hora)


if __name__ == "__main__":
    main()
