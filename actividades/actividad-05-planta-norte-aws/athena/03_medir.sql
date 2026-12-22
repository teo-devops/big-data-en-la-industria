-- Lab 5 · Parte 3 · Misma pregunta en las tres zonas (la del script 07 del Lab 3):
-- «Temperatura media por hora en la línea L2 el 2 de diciembre». Anota tiempo y datos escaneados.

-- A · BRONZE (JSON, lee todo)
SELECT hour(at_timezone(t, 'Europe/Madrid')) AS hora, round(avg(v), 2) AS media
FROM (SELECT CASE WHEN regexp_like(ts, '^[0-9]+$') THEN from_unixtime(CAST(ts AS bigint))
                  ELSE from_iso8601_timestamp(ts) END AS t,
             TRY_CAST(valor AS double) AS v, linea, tipo
      FROM planta_norte.bronze_telemetria)
WHERE linea = 'L2' AND tipo = 'temperatura' AND v <> -999
  AND CAST(at_timezone(t, 'Europe/Madrid') AS date) = DATE '2026-12-02'
GROUP BY 1 ORDER BY 1;

-- B · SILVER (Parquet + poda de particiones)
SELECT hora, round(avg(valor), 2) AS media
FROM planta_norte.telemetria
WHERE fecha = '2026-12-02' AND linea = 'L2' AND tipo = 'temperatura'
GROUP BY 1 ORDER BY 1;

-- C · GOLD (KPI ya agregado)
SELECT hora, round(valor_medio, 2) AS media
FROM planta_norte.kpi_linea_hora
WHERE fecha = DATE '2026-12-02' AND linea = 'L2' AND tipo = 'temperatura'
ORDER BY 1;
