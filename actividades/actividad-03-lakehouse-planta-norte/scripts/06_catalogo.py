"""Parte 3 · Registra las tablas del lago en un catálogo (el papel de AWS Glue Data Catalog).

El catálogo NO copia datos: guarda el nombre de cada tabla, su esquema y dónde están
sus ficheros. Cualquier motor (DuckDB aquí; Athena, Spark o Trino en AWS) lo consulta.
"""
from comun import CATALOGO, JSON_BRONZE, comprobar_silver, conectar, titulo

comprobar_silver()
CATALOGO.unlink(missing_ok=True)
con = conectar(CATALOGO)
tablas = {
    "bronze_telemetria": f"read_json('{JSON_BRONZE}', format='newline_delimited', union_by_name=true, hive_partitioning=true)",
    "silver_telemetria": "read_parquet('lake/silver/telemetria/**/*.parquet', hive_partitioning=true)",
    "silver_cuarentena": "read_parquet('lake/silver/cuarentena/*.parquet')",
    "dim_sensor": "read_parquet('lake/gold/dim_sensor.parquet')",
    "dim_tiempo": "read_parquet('lake/gold/dim_tiempo.parquet')",
    "fact_lecturas_hora": "read_parquet('lake/gold/fact_lecturas_hora.parquet')",
    "kpi_linea_hora": "read_parquet('lake/gold/kpi_linea_hora.parquet')",
}
for nombre, origen in tablas.items():
    con.execute(f"CREATE OR REPLACE VIEW {nombre} AS SELECT * FROM {origen}")

titulo("Catálogo del lago: lake/catalogo.duckdb")
con.sql("""SELECT table_name AS tabla,
                  CASE WHEN table_name LIKE 'bronze%' THEN 'bronze'
                       WHEN table_name LIKE 'silver%' THEN 'silver' ELSE 'gold' END AS zona
           FROM information_schema.tables ORDER BY zona, tabla""").show()
print("Esquema de silver_telemetria:")
con.sql("DESCRIBE silver_telemetria").select("column_name, column_type").show()
print("Siguiente paso: python scripts/07_medir.py")
