-- =====================================================================
-- Parte 3 · Preguntas de negocio sobre la estrella (capa GOLD)
-- Ejecuta: python scripts/consulta.py consultas/30_preguntas_negocio.sql
-- =====================================================================

-- P1 · Director de calidad: ¿qué línea acumula más alarmas y en qué turno?
SELECT s.linea, t.turno, sum(f.n_alarmas) AS alarmas
FROM fact_lecturas_hora f
JOIN dim_sensor s USING (sensor_id)
JOIN dim_tiempo t USING (hora_id)
GROUP BY ALL
ORDER BY alarmas DESC
LIMIT 6;

-- P2 · Mantenimiento: los 5 sensores con más alarmas, con su fabricante y firmware
SELECT s.sensor_id, s.linea, s.tipo, s.fabricante, s.firmware, sum(f.n_alarmas) AS alarmas
FROM fact_lecturas_hora f
JOIN dim_sensor s USING (sensor_id)
GROUP BY ALL
ORDER BY alarmas DESC
LIMIT 5;

-- P3 · Jefe de turno: evolución del sensor S042 el 2 de diciembre (¿se está degradando?)
SELECT t.hora, f.valor_medio, f.valor_max, f.n_alarmas
FROM fact_lecturas_hora f
JOIN dim_tiempo t USING (hora_id)
WHERE f.sensor_id = 'S042' AND t.fecha = DATE '2026-12-02'
ORDER BY t.hora;
