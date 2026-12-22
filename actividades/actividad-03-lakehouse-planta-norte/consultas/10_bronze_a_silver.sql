-- =====================================================================
-- Parte 2 · De BRONZE a SILVER
-- Lo ejecuta: python scripts/04_bronze_a_silver.py
-- En AWS sería un job de AWS Glue (o un CREATE TABLE AS SELECT en Athena)
-- que lee s3://.../bronze y escribe Parquet particionado en s3://.../silver
-- =====================================================================

-- 1. Leer el JSON tal cual llega (schema-on-read).
--    union_by_name=true une ficheros con claves distintas (sensor_id / id_sensor).
--    hive_partitioning=true convierte las carpetas ingest_date=.../hora=... en columnas.
CREATE OR REPLACE TABLE normalizado AS
SELECT
    COALESCE(sensor_id, id_sensor)                         AS sensor_id,   -- firmware v1 usa id_sensor
    linea,
    tipo,
    CASE WHEN json_type(ts) IN ('UBIGINT', 'BIGINT')
         THEN to_timestamp(CAST(ts ->> '$' AS BIGINT))                     -- firmware v1: epoch
         ELSE CAST(ts ->> '$' AS TIMESTAMPTZ)                              -- resto: ISO 8601
    END                                                    AS ts,
    TRY_CAST(valor ->> '$' AS DOUBLE)                      AS valor,       -- número o texto -> DOUBLE
    alarma,
    ejes_mm_s,
    ingest_date,
    CAST(hora AS INTEGER)                                  AS ingest_hora
FROM read_json('{JSON_BRONZE}',
               format = 'newline_delimited',
               union_by_name = true,
               hive_partitioning = true);

-- 2. Cuarentena: lo que no se puede usar no se borra, se aparta con su motivo.
CREATE OR REPLACE TABLE cuarentena AS
SELECT *,
       CASE WHEN sensor_id IS NULL THEN 'sin sensor'
            WHEN ts        IS NULL THEN 'sin fecha'
            WHEN valor     IS NULL THEN 'valor vacío'
            WHEN valor = -999      THEN 'código de error -999'
       END AS motivo
FROM normalizado
WHERE sensor_id IS NULL OR ts IS NULL OR valor IS NULL OR valor = -999;

-- 3. Limpio y conformado: sin duplicados, con la unidad del maestro (el MES)
--    y con las columnas de partición calculadas en hora local.
CREATE OR REPLACE TABLE silver AS
SELECT DISTINCT ON (n.sensor_id, n.ts)
       n.sensor_id,
       n.linea,
       n.tipo,
       n.ts,
       n.valor,
       m.unidad,
       n.alarma,
       n.ejes_mm_s,
       CAST(timezone('Europe/Madrid', n.ts) AS DATE)       AS fecha,
       hour(timezone('Europe/Madrid', n.ts))               AS hora
FROM normalizado n
JOIN read_csv('{MAESTRO}', header = true) m USING (sensor_id)
WHERE n.sensor_id IS NOT NULL AND n.ts IS NOT NULL
  AND n.valor IS NOT NULL AND n.valor <> -999
ORDER BY n.sensor_id, n.ts, n.ingest_date, n.ingest_hora;

-- 4. Escribir Parquet comprimido y particionado por fecha y línea (estilo Hive):
--    lake/silver/telemetria/fecha=2026-12-02/linea=L2/data_0.parquet
COPY (SELECT * FROM silver)
TO '{SILVER_TELEMETRIA}'
(FORMAT PARQUET, PARTITION_BY (fecha, linea), COMPRESSION ZSTD);

COPY (SELECT * FROM cuarentena)
TO '{SILVER_CUARENTENA}'
(FORMAT PARQUET, COMPRESSION ZSTD);
