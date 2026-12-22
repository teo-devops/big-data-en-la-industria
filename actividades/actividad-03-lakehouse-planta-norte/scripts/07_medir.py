"""Parte 4 · Misma pregunta, tres zonas: ¿cuánto se lee y cuánto se tarda?

Pregunta del director de calidad: «Temperatura media por hora en la línea L2 el 2 de diciembre».
"""
import re
import time

from comun import BRONZE, CATALOGO, GOLD, SILVER, comprobar_silver, conectar, ficheros, mb, tamano, titulo

comprobar_silver()
con = conectar(CATALOGO)

CONSULTAS = {
    "A · Bronze (JSON, todo)": """
        SELECT hour(timezone('Europe/Madrid', ts)) AS hora, round(avg(v), 2) AS media
        FROM (SELECT CASE WHEN json_type(ts) IN ('UBIGINT','BIGINT') THEN to_timestamp(CAST(ts->>'$' AS BIGINT))
                          ELSE CAST(ts->>'$' AS TIMESTAMPTZ) END AS ts,
                     TRY_CAST(valor->>'$' AS DOUBLE) AS v, linea, tipo
              FROM bronze_telemetria)
        WHERE linea = 'L2' AND tipo = 'temperatura' AND v <> -999
          AND CAST(timezone('Europe/Madrid', ts) AS DATE) = DATE '2026-12-02'
        GROUP BY 1 ORDER BY 1""",
    "B · Silver (Parquet + poda de particiones)": """
        SELECT hora, round(avg(valor), 2) AS media
        FROM silver_telemetria
        WHERE fecha = '2026-12-02' AND linea = 'L2' AND tipo = 'temperatura'
        GROUP BY 1 ORDER BY 1""",
    "C · Gold (KPI ya agregado)": """
        SELECT hora, round(valor_medio, 2) AS media
        FROM kpi_linea_hora
        WHERE fecha = DATE '2026-12-02' AND linea = 'L2' AND tipo = 'temperatura'
        ORDER BY 1""",
}

def ficheros_leidos(sql):
    """Lee del plan de ejecución cuántos ficheros ha abierto el motor (si la versión lo informa)."""
    try:
        plan = con.execute("EXPLAIN ANALYZE " + sql).fetchall()[0][1]
        m = re.findall(r"Total Files Read: (\d+)", plan)
        return str(sum(int(x) for x in m)) if m else "n/d"
    except Exception:  # noqa: BLE001
        return "n/d"


titulo("Misma pregunta, tres formas de responderla (media de 3 ejecuciones)")
print(f"   {'Consulta':<45} {'Tiempo':>9}   {'Ficheros':>8}   {'Dif. máx. con B':>15}")
resultados = {}
for nombre, sql in CONSULTAS.items():
    resultados[nombre] = dict(con.execute(sql).fetchall())
ref = resultados["B · Silver (Parquet + poda de particiones)"]
for nombre, sql in CONSULTAS.items():
    t0 = time.perf_counter()
    for _ in range(3):
        con.execute(sql).fetchall()
    t = (time.perf_counter() - t0) / 3
    dif = max(abs(resultados[nombre][h] - ref[h]) for h in ref)
    print(f"   {nombre:<45} {t:>7.3f} s   {ficheros_leidos(sql):>8}   {dif:>15.2f}")

print(f"\n   Silver tiene {ficheros(SILVER / 'telemetria', '*.parquet')} ficheros; bronze, {ficheros(BRONZE, '*.jsonl')}.")
print("   Pregunta para el informe: ¿por qué A y C no dan exactamente lo mismo que B?")

titulo("¿Cuántos datos hay que tocar en cada caso?")
part = SILVER / "telemetria" / "fecha=2026-12-02" / "linea=L2"
print(f"   Bronze completo (JSON) ................ {mb(tamano(BRONZE))}")
print(f"   Silver completo (Parquet) ............. {mb(tamano(SILVER / 'telemetria'))}")
print(f"   Silver, solo la partición 2/12 · L2 ... {mb(tamano(part))}")
print(f"   Gold kpi_linea_hora ................... {mb(tamano(GOLD / 'kpi_linea_hora.parquet'))}")
print("\n   En Athena se paga por los datos escaneados: compara estas cifras.")
print("\n   Resultado de la consulta (gold):")
con.sql(CONSULTAS["C · Gold (KPI ya agregado)"]).show(max_rows=24)
