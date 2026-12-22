"""Ejecuta un fichero .sql sustituyendo las rutas del lago ({JSON_BRONZE}, {SILVER}, ...)."""
import re

from comun import BRONZE, DATOS, GOLD, JSON_BRONZE, PARQUET_SILVER, SILVER

RUTAS = {
    "JSON_BRONZE": JSON_BRONZE,
    "PARQUET_SILVER": PARQUET_SILVER,
    "MAESTRO": (DATOS / "maestro_sensores.csv").as_posix(),
    "BRONZE": BRONZE.as_posix(),
    "SILVER": SILVER.as_posix(),
    "SILVER_TELEMETRIA": (SILVER / "telemetria").as_posix(),
    "SILVER_CUARENTENA": (SILVER / "cuarentena" / "cuarentena.parquet").as_posix(),
    "GOLD": GOLD.as_posix(),
}


def sentencias(ruta):
    """Lee un .sql, sustituye las rutas y lo parte en sentencias (separadas por ';')."""
    texto = open(ruta, encoding="utf-8").read()
    for k, v in RUTAS.items():
        texto = texto.replace("{" + k + "}", v)
    sin_comentarios = re.sub(r"--[^\n]*", "", texto)
    return [s.strip() for s in sin_comentarios.split(";") if s.strip()]


def ejecutar(con, ruta, mostrar=False):
    for s in sentencias(ruta):
        if mostrar:
            print("\n▶ " + " ".join(s.split())[:110] + ("…" if len(s) > 110 else ""))
            rel = con.sql(s)
            if rel is not None:
                rel.show(max_rows=25)
        else:
            con.execute(s)
