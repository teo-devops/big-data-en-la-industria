-- Lab 5 · Parte 3 · Tabla de BRONZE en Athena (JSON en bruto, todo como texto).
-- Sustituye TU_BUCKET por el nombre de tu bucket. Ejecuta cada sentencia por separado.
CREATE DATABASE IF NOT EXISTS planta_norte;

CREATE EXTERNAL TABLE IF NOT EXISTS planta_norte.bronze_telemetria (
  sensor_id string, id_sensor string, linea string, tipo string,
  ts string, valor string, unidad string, alarma boolean, firmware string)
PARTITIONED BY (ingest_date string, hora string)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
WITH SERDEPROPERTIES ('ignore.malformed.json' = 'true')
LOCATION 's3://TU_BUCKET/bronze/telemetria/';

MSCK REPAIR TABLE planta_norte.bronze_telemetria;

SELECT count(*) AS lineas FROM planta_norte.bronze_telemetria;   -- debe dar 1.447.055
