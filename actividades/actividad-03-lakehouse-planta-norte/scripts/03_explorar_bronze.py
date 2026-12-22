"""Parte 1 · Explora la zona BRONZE antes de transformarla: ¿qué ha llegado realmente?"""
from comun import JSON_BRONZE, comprobar_bronze, conectar, titulo

comprobar_bronze()
con = conectar()
LEER = f"""read_json('{JSON_BRONZE}', format='newline_delimited',
                     union_by_name=true, hive_partitioning=true)"""

titulo("1 · Esquema inferido al leer (schema-on-read)")
con.sql(f"DESCRIBE SELECT * FROM {LEER}").select("column_name, column_type").show(max_rows=20)
print("Fíjate: hay dos columnas de sensor (sensor_id e id_sensor) y ts / valor son de tipo JSON.")

titulo("2 · ¿Cuántas lecturas y de qué forma llegan?")
con.sql(f"""
SELECT CASE WHEN id_sensor IS NOT NULL THEN 'firmware v1 (id_sensor)' ELSE 'firmware v2 (sensor_id)' END AS formato,
       json_type(ts)    AS tipo_ts,
       json_type(valor) AS tipo_valor,
       count(*)         AS lecturas
FROM {LEER} GROUP BY ALL ORDER BY lecturas DESC""").show()

titulo("3 · Problemas de calidad (veracidad)")
con.sql(f"""
WITH b AS (SELECT COALESCE(sensor_id, id_sensor) AS sensor_id, ts::VARCHAR AS ts, valor::VARCHAR AS valor,
                  ingest_date, hora FROM {LEER})
SELECT 'duplicados (mismo sensor y ts)'        AS problema, count(*) - count(DISTINCT (sensor_id, ts)) AS filas FROM b
UNION ALL SELECT 'valor = -999 (código de error)', count(*) FILTER (WHERE valor = '-999') FROM b
UNION ALL SELECT 'valor vacío (null)',            count(*) FILTER (WHERE valor IS NULL OR valor = 'null') FROM b
""").show()

titulo("4 · Cinco lecturas al azar, tal cual llegaron")
con.sql(f"SELECT sensor_id, id_sensor, tipo, ts, valor, alarma, ingest_date, hora FROM {LEER} USING SAMPLE 5 ROWS").show()
print("\nSiguiente paso: python scripts/04_bronze_a_silver.py")
