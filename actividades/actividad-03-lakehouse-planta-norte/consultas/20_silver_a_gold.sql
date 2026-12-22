-- =====================================================================
-- Parte 3 · De SILVER a GOLD: modelo en estrella
-- Lo ejecuta: python scripts/05_silver_a_gold.py
-- Grano de la tabla de hechos: UN SENSOR durante UNA HORA
-- =====================================================================

-- Dimensión sensor (viene del maestro del MES)
CREATE OR REPLACE TABLE dim_sensor AS
SELECT sensor_id, linea, tipo, unidad, umbral_alarma, fabricante, firmware,
       CAST(fecha_alta AS DATE) AS fecha_alta
FROM read_csv('{MAESTRO}', header = true);

-- Dimensión tiempo: una fila por hora, con atributos útiles para negocio (turno)
CREATE OR REPLACE TABLE dim_tiempo AS
WITH horas AS (
    SELECT DISTINCT fecha, hora
    FROM read_parquet('{PARQUET_SILVER}', hive_partitioning = true)
)
SELECT CAST(strftime(fecha, '%Y%m%d') AS INTEGER) * 100 + hora   AS hora_id,   -- p. ej. 2026120214
       fecha,
       hora,
       dayname(fecha)                                             AS dia_semana,
       CASE WHEN hora BETWEEN 6 AND 13  THEN 'mañana'
            WHEN hora BETWEEN 14 AND 21 THEN 'tarde'
            ELSE 'noche' END                                      AS turno
FROM horas;

-- Tabla de hechos: medidas agregadas por sensor y hora
CREATE OR REPLACE TABLE fact_lecturas_hora AS
SELECT sensor_id,
       CAST(strftime(fecha, '%Y%m%d') AS INTEGER) * 100 + hora    AS hora_id,
       count(*)                                                   AS n_lecturas,
       round(avg(valor), 3)                                       AS valor_medio,
       min(valor)                                                 AS valor_min,
       max(valor)                                                 AS valor_max,
       count(*) FILTER (WHERE alarma)                             AS n_alarmas
FROM read_parquet('{PARQUET_SILVER}', hive_partitioning = true)
GROUP BY ALL;

-- Tabla agregada para el cuadro de mando del director de calidad
CREATE OR REPLACE TABLE kpi_linea_hora AS
SELECT s.linea, s.tipo, t.fecha, t.hora, t.turno,
       round(avg(f.valor_medio), 3) AS valor_medio,
       sum(f.n_alarmas)             AS n_alarmas
FROM fact_lecturas_hora f
JOIN dim_sensor s USING (sensor_id)
JOIN dim_tiempo t USING (hora_id)
GROUP BY ALL;

COPY dim_sensor         TO '{GOLD}/dim_sensor.parquet'         (FORMAT PARQUET);
COPY dim_tiempo         TO '{GOLD}/dim_tiempo.parquet'         (FORMAT PARQUET);
COPY fact_lecturas_hora TO '{GOLD}/fact_lecturas_hora.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
COPY kpi_linea_hora     TO '{GOLD}/kpi_linea_hora.parquet'     (FORMAT PARQUET);
