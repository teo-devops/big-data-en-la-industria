-- =====================================================================
-- PARTE 2 · OLTP vs. OLAP en PostgreSQL (hace de Amazon RDS)
-- Ejecutar desde psql:  \i /sql/01_oltp_olap.sql   (o bloque a bloque)
-- =====================================================================
\timing on

-- ---------------------------------------------------------------------
-- 2.1 Generar ~5 millones de lecturas: 500 sensores x 1 lectura/s x ~2,8 h
--     (tarda entre 20 s y 2 min según la laptop)
-- ---------------------------------------------------------------------
TRUNCATE lectura;
INSERT INTO lectura (sensor_id, ts, valor)
SELECT
    s.sensor_id,
    timestamptz '2026-12-01 06:00:00+01' + (seg * interval '1 second'),
    CASE s.tipo
        WHEN 'temperatura' THEN 60 + random() * 30
        WHEN 'vibracion'   THEN 2 + random() * 6
        ELSE                    6 + random() * 4
    END
FROM sensor s
CROSS JOIN generate_series(0, 9999) AS seg;   -- 500 x 10 000 = 5 000 000 filas

ANALYZE lectura;
SELECT pg_size_pretty(pg_total_relation_size('lectura')) AS tamano_tabla;

-- ---------------------------------------------------------------------
-- 2.2 Carga OLTP: operaciones cortas sobre pocas filas
-- ---------------------------------------------------------------------
-- Alta de una orden de mantenimiento
INSERT INTO orden_mantenimiento (sensor_id, descripcion, tecnico)
VALUES ('S042', 'Vibración anómala en cinta transportadora', 'Marta')
RETURNING orden_id;

-- Cambio de estado (una fila, por clave primaria)
EXPLAIN ANALYZE
UPDATE orden_mantenimiento
SET estado = 'EN_CURSO', actualizada_en = now()
WHERE orden_id = 1;

-- Lectura puntual: última lectura de un sensor (SIN índice todavía)
EXPLAIN ANALYZE
SELECT * FROM lectura
WHERE sensor_id = 'S042'
ORDER BY ts DESC
LIMIT 1;

-- ---------------------------------------------------------------------
-- 2.3 Carga OLAP: agregación sobre millones de filas
-- ---------------------------------------------------------------------
EXPLAIN ANALYZE
SELECT
    se.linea_id,
    se.tipo,
    date_trunc('hour', l.ts) AS hora,
    round(avg(l.valor)::numeric, 2) AS media,
    round(max(l.valor)::numeric, 2) AS maximo,
    count(*) FILTER (WHERE l.valor > se.umbral_alarma) AS lecturas_en_alarma
FROM lectura l
JOIN sensor se USING (sensor_id)
GROUP BY se.linea_id, se.tipo, hora
ORDER BY se.linea_id, se.tipo, hora;

-- ---------------------------------------------------------------------
-- 2.4 Añadir un índice pensado para OLTP y repetir
-- ---------------------------------------------------------------------
CREATE INDEX idx_lectura_sensor_ts ON lectura (sensor_id, ts DESC);
ANALYZE lectura;

-- Repetir la lectura puntual: ¿cuánto mejora?
EXPLAIN ANALYZE
SELECT * FROM lectura
WHERE sensor_id = 'S042'
ORDER BY ts DESC
LIMIT 1;

-- Repetir la agregación: ¿mejora? ¿por qué no?
EXPLAIN ANALYZE
SELECT se.linea_id, se.tipo, date_trunc('hour', l.ts) AS hora, avg(l.valor)
FROM lectura l
JOIN sensor se USING (sensor_id)
GROUP BY se.linea_id, se.tipo, hora;

-- Coste del índice: espacio extra que paga cada escritura
SELECT pg_size_pretty(pg_relation_size('idx_lectura_sensor_ts')) AS tamano_indice;
