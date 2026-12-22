-- Lab 5 · Parte 4 · Lo que llega por Kinesis → Firehose a bronze/stream/.
-- Tras lanzar el crawler «planta-stream» sobre s3://TU_BUCKET/bronze/stream/ aparece la tabla «stream»
-- (Firehose escribe en carpetas AAAA/MM/DD/HH, que el crawler ve como partition_0 … partition_3).

SELECT count(*) AS lecturas, min(ts) AS primera, max(ts) AS ultima FROM planta_norte.stream;

SELECT linea, tipo, count(*) AS lecturas, sum(CASE WHEN alarma THEN 1 ELSE 0 END) AS alarmas
FROM planta_norte.stream
GROUP BY linea, tipo ORDER BY alarmas DESC;

-- Reto: vista de alarmas por línea y turno sobre la capa gold
CREATE OR REPLACE VIEW planta_norte.v_alarmas_linea_turno AS
SELECT linea, turno, sum(n_alarmas) AS alarmas
FROM planta_norte.kpi_linea_hora
GROUP BY linea, turno;
