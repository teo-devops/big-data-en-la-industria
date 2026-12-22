"""Parte 2 · Ejecuta consultas/10_bronze_a_silver.sql y resume lo que ha pasado."""
import shutil

from comun import BRONZE, SILVER, Cronometro, comprobar_bronze, conectar, ficheros, mb, num, tamano, titulo
from sqlrun import ejecutar

comprobar_bronze()
shutil.rmtree(SILVER, ignore_errors=True)   # cada ejecución reescribe silver desde cero
(SILVER / "cuarentena").mkdir(parents=True)
con = conectar()

titulo("Bronze → Silver: normalizar, apartar, deduplicar y escribir Parquet")
with Cronometro("Transformación completa"):
    ejecutar(con, "consultas/10_bronze_a_silver.sql")

leidas = con.execute("SELECT count(*) FROM normalizado").fetchall()[0][0]
cuar = con.execute("SELECT count(*) FROM cuarentena").fetchall()[0][0]
validas = con.execute("SELECT count(*) FROM silver").fetchall()[0][0]
print(f"\n   Lecturas leídas de bronze .... {num(leidas)}")
print(f"   Apartadas en cuarentena ...... {num(cuar)}")
print(f"   Duplicados eliminados ........ {num(leidas - cuar - validas)}")
print(f"   Lecturas válidas en silver ... {num(validas)}")
print("\n   Cuarentena por motivo:")
con.sql("SELECT motivo, count(*) AS filas FROM cuarentena GROUP BY ALL ORDER BY filas DESC").show()

print(f"   Tamaño bronze (JSON) ......... {mb(tamano(BRONZE))} en {ficheros(BRONZE, '*.jsonl')} ficheros")
print(f"   Tamaño silver (Parquet) ...... {mb(tamano(SILVER / 'telemetria'))} en {ficheros(SILVER / 'telemetria', '*.parquet')} ficheros")
print(f"   Reducción .................... {tamano(BRONZE) / tamano(SILVER / 'telemetria'):.1f}×")
print("\n   Particiones creadas (fecha / línea):")
for p in sorted((SILVER / "telemetria").glob("fecha=*/linea=*")):
    print("     ", p.relative_to(SILVER).as_posix())
print("\nSiguiente paso: python scripts/05_silver_a_gold.py")
