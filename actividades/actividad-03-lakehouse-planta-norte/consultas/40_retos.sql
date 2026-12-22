-- =====================================================================
-- Ruta reto · Escribe tú las consultas (pistas en la guía, apartado 7)
-- Ejecuta cada una con: python scripts/consulta.py "<tu SQL>"
-- o escríbelas aquí debajo y ejecuta: python scripts/consulta.py consultas/40_retos.sql
-- =====================================================================

-- R1 · ¿Cuántas lecturas venían de sensores con firmware v1 y qué habría pasado
--      en silver sin el COALESCE(sensor_id, id_sensor)?

-- R2 · ¿El problema de vibración de la línea L2 es de un turno concreto?
--      Responde con kpi_linea_hora o con la estrella.

-- R3 · Crea en gold una tabla kpi_turno (línea × fecha × turno) con la media y
--      las alarmas, y guárdala en lake/gold/kpi_turno.parquet.

-- R4 · Vuelve a escribir silver particionando por (fecha, tipo) en lugar de
--      (fecha, linea). ¿Qué consultas mejoran y cuáles empeoran?
