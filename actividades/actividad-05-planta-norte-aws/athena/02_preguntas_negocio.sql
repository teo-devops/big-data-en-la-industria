-- Lab 5 · Parte 3 · Las preguntas de negocio del Lab 3, ahora en Athena sobre las tablas del crawler.
-- Anota en cada una los «Data scanned» que muestra Athena.

-- P1 · ¿Qué línea acumula más alarmas y en qué turno?
SELECT s.linea, t.turno, sum(f.n_alarmas) AS alarmas
FROM planta_norte.fact_lecturas_hora f
JOIN planta_norte.dim_sensor s ON f.sensor_id = s.sensor_id
JOIN planta_norte.dim_tiempo t ON f.hora_id = t.hora_id
GROUP BY s.linea, t.turno
ORDER BY alarmas DESC
LIMIT 6;

-- P2 · Los 5 sensores con más alarmas
SELECT s.sensor_id, s.linea, s.tipo, s.fabricante, s.firmware, sum(f.n_alarmas) AS alarmas
FROM planta_norte.fact_lecturas_hora f
JOIN planta_norte.dim_sensor s ON f.sensor_id = s.sensor_id
GROUP BY s.sensor_id, s.linea, s.tipo, s.fabricante, s.firmware
ORDER BY alarmas DESC
LIMIT 5;

-- P3 · Evolución del sensor S042 el 2 de diciembre
SELECT t.hora, f.valor_medio, f.valor_max, f.n_alarmas
FROM planta_norte.fact_lecturas_hora f
JOIN planta_norte.dim_tiempo t ON f.hora_id = t.hora_id
WHERE f.sensor_id = 'S042' AND t.fecha = DATE '2026-12-02'
ORDER BY t.hora;
