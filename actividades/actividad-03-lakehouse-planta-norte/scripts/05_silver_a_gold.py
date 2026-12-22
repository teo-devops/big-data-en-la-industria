"""Parte 3 · Ejecuta consultas/20_silver_a_gold.sql: modelo en estrella en la zona GOLD."""
import shutil

from comun import GOLD, Cronometro, comprobar_silver, conectar, mb, num, tamano, titulo
from sqlrun import ejecutar

comprobar_silver()
shutil.rmtree(GOLD, ignore_errors=True)
GOLD.mkdir(parents=True)
con = conectar()

titulo("Silver → Gold: dimensiones, hechos y KPI")
with Cronometro("Construcción de la capa gold"):
    ejecutar(con, "consultas/20_silver_a_gold.sql")

for t in ["dim_sensor", "dim_tiempo", "fact_lecturas_hora", "kpi_linea_hora"]:
    n = con.execute(f"SELECT count(*) FROM {t}").fetchall()[0][0]
    print(f"   {t:<20} {num(n):>8} filas   {mb(tamano(GOLD / (t + '.parquet'))):>10}")

print("\n   Una fila de la tabla de hechos (grano: un sensor durante una hora):")
con.sql("SELECT * FROM fact_lecturas_hora WHERE sensor_id = 'S042' ORDER BY hora_id DESC LIMIT 1").show()
print("Siguiente paso: python scripts/06_catalogo.py")
