"""Bloque 2 · Orquestación batch: un mini-Airflow que ejecuta el pipeline del Lab 3 como un DAG.

Tareas (cada una depende de la anterior):
  comprobar_bronze → bronze_a_silver → silver_a_gold → catalogo → informe_dia
Cada tarea tiene reintentos. Con --fallar <tarea> se simula un fallo transitorio en el
primer intento de esa tarea, para ver cómo el orquestador reintenta en lugar de rendirse.

Uso:  python scripts/07_orquestar.py [--fallar silver_a_gold] [--reintentos 2]
"""
import argparse
import subprocess
import sys
import time
from datetime import datetime

import duckdb

from comun import LAKE_LAB3, color, guardar_json, num, titulo

LAB3 = LAKE_LAB3.parent
FECHA = "2026-12-03"


def comprobar_bronze():
    carpeta = LAKE_LAB3 / "bronze" / "telemetria" / f"ingest_date={FECHA}"
    ficheros = list(carpeta.glob("hora=*/*.jsonl")) if carpeta.exists() else []
    if not ficheros:
        raise RuntimeError(f"No hay datos del {FECHA} en bronze. Ejecuta antes la Parte 3 (05_al_lago.py).")
    return f"{len(ficheros)} ficheros del {FECHA} en bronze"


def script_lab3(nombre):
    def tarea():
        r = subprocess.run([sys.executable, f"scripts/{nombre}"], cwd=LAB3, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError((r.stderr or r.stdout).strip().splitlines()[-1])
        return f"recurso-lab3/scripts/{nombre} terminó bien"
    return tarea


def informe_dia():
    con = duckdb.connect(str(LAKE_LAB3 / "catalogo.duckdb"), read_only=True)
    import os
    os.chdir(LAB3)                     # las vistas del catálogo usan rutas relativas al Lab 3
    filas = con.execute(f"""
        SELECT s.linea, t.turno, sum(f.n_alarmas) AS alarmas, sum(f.n_lecturas) AS lecturas
        FROM fact_lecturas_hora f JOIN dim_sensor s USING (sensor_id) JOIN dim_tiempo t USING (hora_id)
        WHERE t.fecha = DATE '{FECHA}' GROUP BY ALL ORDER BY alarmas DESC LIMIT 5""").fetchall()
    con.close()
    print(color(f"      Alarmas del {FECHA} por línea y turno (capa gold):", "azul"))
    for linea, turno, alarmas, lecturas in filas:
        print(f"        {linea}  {turno:<7} {num(alarmas):>6} alarmas  de {num(lecturas)} lecturas")
    return f"{len(filas)} filas en el informe"


DAG = {  # tarea: (dependencias, función)
    "comprobar_bronze": ([], comprobar_bronze),
    "bronze_a_silver": (["comprobar_bronze"], script_lab3("04_bronze_a_silver.py")),
    "silver_a_gold": (["bronze_a_silver"], script_lab3("05_silver_a_gold.py")),
    "catalogo": (["silver_a_gold"], script_lab3("06_catalogo.py")),
    "informe_dia": (["catalogo"], informe_dia),
}


def orden_topologico(dag):
    hechos, orden = set(), []
    while len(orden) < len(dag):
        for t, (deps, _) in dag.items():
            if t not in hechos and all(d in hechos for d in deps):
                orden.append(t)
                hechos.add(t)
    return orden


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fallar", choices=list(DAG), help="simula un fallo en el primer intento de esta tarea")
    ap.add_argument("--reintentos", type=int, default=2)
    args = ap.parse_args()
    if not LAKE_LAB3.exists():
        raise SystemExit("No encuentro recurso-lab3/lake junto a esta carpeta: este paso necesita el Lab 3.")

    titulo("Orquestador · DAG del pipeline batch del Lab 3")
    print("   " + "  →  ".join(orden_topologico(DAG)) + "\n")
    log, estado = [], {}
    for t in orden_topologico(DAG):
        deps, funcion = DAG[t]
        if any(estado.get(d) != "ok" for d in deps):
            estado[t] = "omitida"
            print(color(f"   ⏭  {t}: omitida (falló una dependencia)", "gris"))
            continue
        for intento in range(1, args.reintentos + 2):
            t0 = time.perf_counter()
            try:
                if args.fallar == t and intento == 1:
                    raise RuntimeError("fallo transitorio simulado (p. ej., se perdió la conexión)")
                detalle = funcion()
                dur = time.perf_counter() - t0
                estado[t] = "ok"
                print(color(f"   ✔  {t}", "verde") + f"  intento {intento} · {dur:.1f} s · {detalle}")
                log.append({"tarea": t, "intento": intento, "estado": "ok", "segundos": round(dur, 1)})
                break
            except Exception as e:  # noqa: BLE001
                dur = time.perf_counter() - t0
                log.append({"tarea": t, "intento": intento, "estado": "error", "error": str(e)})
                if intento <= args.reintentos:
                    print(color(f"   ↻  {t}: intento {intento} falló ({e}). Reintento en 2 s…", "amarillo"))
                    time.sleep(2)
                else:
                    estado[t] = "error"
                    print(color(f"   ✘  {t}: falló tras {intento} intentos ({e})", "rojo"))
    guardar_json("orquestacion.json", {"fecha_ejecucion": datetime.now().isoformat(timespec="seconds"), "log": log})
    ok = all(v == "ok" for v in estado.values())
    print("\n   Resultado del DAG:", color("completado ✓", "verde") if ok else color("con errores", "rojo"))


if __name__ == "__main__":
    main()
